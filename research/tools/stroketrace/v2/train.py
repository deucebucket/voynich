"""Train the v2 U-Net on synthetic shards (CPU, resumable, checkpointed, logged).

python3 -m tools.stroketrace.v2.train --data DIR --out DIR [--steps 5000] [--batch 12] [--patch 128]

- Loads train_*.npz / val_*.npz shards from gendata.py; input features are computed once per tile and
  cached (feat_*.npy, float16).
- Loss: BCE(ink) + BCE(centre, pos_weight 3) + 0.5 x soft-Dice(centre) + BCE(junction, pos_weight 8).
- Augmentation: flips, 90 deg rotations, scale 0.8-1.25, brightness/contrast jitter on the flattened
  channels, small a*/b* shifts.
- Every --ckpt steps: OUT/last.pt (model, optimiser, step); every --val steps: validation pixel F1 of
  ink and centre band on all val tiles -> OUT/best.pt by ink F1 + centre F1. Log: OUT/train.log.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import cv2

from . import unet as U


def load_split(data, split):
    files = sorted(Path(data).glob(f"{split}_[0-9][0-9][0-9].npz"))
    X, Y = [], []
    for f in files:
        cache = f.with_name(f.stem + "_feat.npy")
        d = np.load(f)
        n = len(d["img"])
        H, W = d["img"].shape[1:3]
        unpack = lambda k: np.unpackbits(d[k], axis=-1)[..., :W].astype(bool)
        m, c, j = unpack("mask"), unpack("centre"), unpack("jheat")
        if cache.exists():
            feats = np.load(cache)
        else:
            feats = np.stack([U.features(im) for im in d["img"]]).astype(np.float16)
            np.save(cache, feats)
        for i in range(n):
            X.append(feats[i]); Y.append(np.stack([m[i], c[i], j[i]]).astype(np.uint8))
    return X, Y


def sample_batch(X, Y, rng, B, P):
    xb, yb = [], []
    for _ in range(B):
        i = int(rng.integers(len(X)))
        x, y = X[i].astype(np.float32), Y[i]
        s = rng.uniform(0.8, 1.25)
        if abs(s - 1) > 0.03:
            x = np.stack([cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR) for c in x])
            y = np.stack([cv2.resize(c, (x.shape[2], x.shape[1]), interpolation=cv2.INTER_NEAREST) for c in y])
        H, W = x.shape[1:]
        y0 = int(rng.integers(0, max(1, H - P))); x0 = int(rng.integers(0, max(1, W - P)))
        x = x[:, y0:y0 + P, x0:x0 + P]; y = y[:, y0:y0 + P, x0:x0 + P]
        if x.shape[1] < P or x.shape[2] < P:
            ph, pw = P - x.shape[1], P - x.shape[2]
            x = np.pad(x, ((0, 0), (0, ph), (0, pw)), mode="reflect"); y = np.pad(y, ((0, 0), (0, ph), (0, pw)))
        k = int(rng.integers(4))
        x = np.rot90(x, k, (1, 2)); y = np.rot90(y, k, (1, 2))
        if rng.random() < 0.5:
            x = x[:, :, ::-1]; y = y[:, :, ::-1]
        x = x.copy()
        x[:3] = np.clip((x[:3] - 1.0) * rng.uniform(0.8, 1.25) + 1.0 + rng.uniform(-0.05, 0.05), 0, 1.5)
        x[3:] += rng.normal(0, 0.08, (2, 1, 1)).astype(np.float32)
        xb.append(x); yb.append(y.copy())
    return np.stack(xb).astype(np.float32), np.stack(yb).astype(np.float32)


def loss_fn(logits, y, torch):
    F = torch.nn.functional
    l_ink = F.binary_cross_entropy_with_logits(logits[:, 0], y[:, 0])
    l_c = F.binary_cross_entropy_with_logits(logits[:, 1], y[:, 1], pos_weight=torch.tensor(3.0))
    p = torch.sigmoid(logits[:, 1])
    dice = 1 - (2 * (p * y[:, 1]).sum() + 1) / (p.sum() + y[:, 1].sum() + 1)
    l_j = F.binary_cross_entropy_with_logits(logits[:, 2], y[:, 2], pos_weight=torch.tensor(8.0))
    return l_ink + l_c + 0.5 * dice + l_j


def validate(model, Xv, Yv, torch):
    tp = np.zeros(3); fp = np.zeros(3); fn = np.zeros(3)
    model.eval()
    with torch.no_grad():
        for x, y in zip(Xv, Yv):
            x = x.astype(np.float32)
            H, W = x.shape[1:]
            ph, pw = (-H) % 8, (-W) % 8
            t = torch.from_numpy(np.pad(x, ((0, 0), (0, ph), (0, pw)), mode="reflect"))[None]
            p = torch.sigmoid(model(t))[0, :, :H, :W].numpy() > 0.5
            g = y.astype(bool)
            tp += (p & g).sum((1, 2)); fp += (p & ~g).sum((1, 2)); fn += (~p & g).sum((1, 2))
    model.train()
    f1 = 2 * tp / np.maximum(2 * tp + fp + fn, 1)
    return dict(ink_f1=float(f1[0]), centre_f1=float(f1[1]), junc_f1=float(f1[2]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--steps", type=int, default=5000); ap.add_argument("--batch", type=int, default=12)
    ap.add_argument("--patch", type=int, default=128); ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--ckpt", type=int, default=100); ap.add_argument("--val", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(argv)
    import torch
    torch.set_num_threads(2)
    torch.manual_seed(a.seed)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    log = open(out / "train.log", "a")

    def say(*m):
        s = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in m)
        print(s, flush=True); log.write(s + "\n"); log.flush()
    X, Y = load_split(a.data, "train")
    Xv, Yv = load_split(a.data, "val")
    say("train tiles", len(X), "val tiles", len(Xv))
    model = U.build()
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.steps, pct_start=0.1)
    step, best = 0, -1.0
    if (out / "last.pt").exists():
        ck = torch.load(out / "last.pt", map_location="cpu", weights_only=True)
        model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
        step, best = ck["step"], ck.get("best", -1.0)
        say("resumed at step", step)
    rng = np.random.default_rng([a.seed, step])
    model.train()
    t0, run = time.time(), 0.0
    while step < a.steps:
        xb, yb = sample_batch(X, Y, rng, a.batch, a.patch)
        logits = model(torch.from_numpy(xb))
        loss = loss_fn(logits, torch.from_numpy(yb), torch)
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        step += 1
        run = 0.98 * run + 0.02 * float(loss) if run else float(loss)
        if step % 50 == 0:
            say(f"step {step} loss {run:.4f} lr {sched.get_last_lr()[0]:.2e} {(time.time() - t0) / 50:.2f}s/step")
            t0 = time.time()
        if step % a.val == 0 or step == a.steps:
            v = validate(model, Xv, Yv, torch)
            score = v["ink_f1"] + v["centre_f1"]
            say("val", json.dumps(v))
            if score > best:
                best = score
                torch.save({"model": model.state_dict(), "step": step, "val": v}, out / "best.pt")
                say("new best", round(best, 4))
        if step % a.ckpt == 0 or step == a.steps:
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "step": step,
                        "best": best}, out / "last.tmp")
            (out / "last.tmp").rename(out / "last.pt")
    say("DONE", step)
    (out / "DONE").write_text(str(step))


if __name__ == "__main__":
    main()
