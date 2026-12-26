#!/usr/bin/env python3
"""Lean CPU training loop for the kraken network (replaces `ketos train`, see REPORT46 Deviations).

    var/ocr-models/kraken/venv/bin/python scripts46/463b_train_loop.py voy|ctl|null0|null1|null2 [--threads N]

Why: under the shared machine's load (15-45 on 16 cores) `ketos train` took 2 h 07 min for one
epoch, because every epoch re-runs kraken's centre-line normalisation and augmentation on every
line.  Here the normalisation is run ONCE per line (kraken's own ImageInputTransforms, height 96,
pad 16, valid_norm=True -- exactly what ketos applies to bbox/path lines) and cached; the network is
kraken's TorchVGSLModel built from the same VGSL spec as 463_train.py, trained with kraken's CTC
criterion (sum reduction, log_softmax over classes) and saved with kraken's own writer, so
464_evaluate.py loads it with kraken.models.load_models unchanged.

Fixed: AdamW lr 1e-3, batch 1 (ketos default), gradient clip 1.0, light augmentation (random contrast/brightness
x[0.8,1.2] / +-0.1 and random horizontal stretch x[0.9,1.1]), validation character accuracy after
every epoch, early stopping lag 10, min 15, max 40 epochs, seed 20261121 (+ run offset).
Resumable: var/round46/models/<run>/state.pt is written after every epoch.
"""
import json
import math
import os
import random
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common46 as C
from kraken.lib.dataset import ImageInputTransforms
from kraken.lib.codec import PytorchCodec
from kraken.lib.ctc_decoder import greedy_decoder
from kraken.models import create_model
from kraken.models.writers import write_models

SPEC = ("[1,96,0,1 Cr3,13,32 Do0.1,2 Mp2,2 Cr3,13,32 Do0.1,2 Mp2,2 Cr3,9,64 Do0.1,2 Mp2,1 "
        "Cr3,9,64 Do0.1,2 S1(1x0)1,3 Lbx200 Do0.1,2 Lbx200 Do0.1,2 Lbx200 Do]")
MAX_EPOCHS, MIN_EPOCHS, LAG, BATCH, LR = 40, 15, 10, 1, 1e-3   # batch 1 = ketos default (8 gave 8x fewer updates and stalled)
PAD = 16


def cache_for(paths):
    """kraken-normalised tensors (uint8, H x W), cached per line name in var/round46/cache/."""
    cd = C.VAR / "cache"
    cd.mkdir(parents=True, exist_ok=True)
    ts = ImageInputTransforms(1, 96, 0, 1, (PAD, 0), valid_norm=True)
    out = {}
    for p in paths:
        nm = os.path.basename(p)[:-4]
        f = cd / f"{nm}.npy"
        if (cd / f"{nm}.failed").exists():
            continue
        if f.exists():
            out[nm] = np.load(f)
            continue
        try:
            t = ts(Image.open(os.path.realpath(p)))[0].numpy()    # (H, W) float 0..1, ink = 1 (inverted)
        except ValueError:                                        # kraken's dewarp fails; ketos drops such lines too
            (cd / f"{nm}.failed").write_text("dewarp failed\n")
            continue
        a = np.round(t * 255).astype(np.uint8)
        np.save(f, a)
        out[nm] = a
    return out


def load_set(lst):
    paths = [l for l in open(lst).read().split()]
    labs = [open(p[:-4] + ".gt.txt").read().strip() for p in paths]
    return paths, labs


def batches(items, rng, shuffle=True):
    idx = list(range(len(items)))
    if shuffle:
        rng.shuffle(idx)
    for i in range(0, len(idx), BATCH):
        yield [items[j] for j in idx[i:i + BATCH]]


def make_batch(group, imgs, codec, augment, rng):
    xs = []
    for nm, lab in group:
        x = torch.from_numpy(imgs[nm].astype(np.float32) / 255.0)
        if augment:
            x = (x * rng.uniform(0.8, 1.2) + rng.uniform(-0.1, 0.1)).clamp(0, 1)
            s = rng.uniform(0.9, 1.1)
            x = F.interpolate(x[None, None], size=(x.shape[0], max(8, int(x.shape[1] * s))), mode="bilinear",
                              align_corners=False)[0, 0]
        xs.append(x)
    W = max(x.shape[1] for x in xs)
    b = torch.zeros(len(xs), 1, 96, W)
    for i, x in enumerate(xs):
        b[i, 0, :, :x.shape[1]] = x
    lens = torch.tensor([x.shape[1] for x in xs])
    tg = [torch.tensor([l for c in lab for l in codec.c2l.get(c, [])]) for _, lab in group]
    return b, lens, torch.cat(tg), torch.tensor([len(t) for t in tg])


def evaluate(net, items, imgs, codec):
    net.eval()
    e = n = 0
    with torch.no_grad():
        for group in batches(items, None, shuffle=False):
            b, lens, _, _ = make_batch(group, imgs, codec, False, None)
            o, olens = net.nn(b, lens)
            probs = o.softmax(1).squeeze(2).numpy()
            for k, (nm, lab) in enumerate(group):
                dec = codec.decode(greedy_decoder(probs[k:k + 1], olens[k:k + 1].numpy())[0])
                h = "".join(c for c, *_ in dec)
                e += C.lev(h, lab)
                n += len(lab)
    net.train()
    return 1 - e / max(1, n)


def main():
    run = sys.argv[1]
    threads = int(sys.argv[sys.argv.index("--threads") + 1]) if "--threads" in sys.argv else 4
    torch.set_num_threads(threads)
    off = {"voy": 0, "ctl": 1, "null0": 10, "null1": 11, "null2": 12}[run]
    torch.manual_seed(C.SEED + off)
    rng = random.Random(C.SEED + off)
    sp = C.VAR / "splits"
    pre = {"voy": "voy", "ctl": "ctl"}.get(run, run)
    tr_p, tr_l = load_set(sp / f"{pre}_train.lst")
    va_p, va_l = load_set(sp / f"{pre}_val.lst")
    t0 = time.time()
    imgs = cache_for(tr_p + va_p)
    tr = [(os.path.basename(p)[:-4], l) for p, l in zip(tr_p, tr_l) if os.path.basename(p)[:-4] in imgs]
    va = [(os.path.basename(p)[:-4], l) for p, l in zip(va_p, va_l) if os.path.basename(p)[:-4] in imgs]
    out = C.VAR / "models" / run
    out.mkdir(parents=True, exist_ok=True)
    log = open(C.VAR / "models" / f"{run}.loop.log", "a")
    log.write(f"cache ready {time.time() - t0:.0f}s, train {len(tr)}, val {len(va)}\n"); log.flush()

    alphabet = sorted(set("".join(tr_l)))
    codec = PytorchCodec(alphabet)
    net = create_model("TorchVGSLModel", model_type=["recognition"], vgsl=f"[{SPEC[1:-1]} O1c{codec.max_label + 1}]")
    net.init_weights()
    net.add_codec(codec)
    net.seg_type = "bbox"
    net.one_channel_mode = "L"
    crit = torch.nn.CTCLoss(reduction="sum", zero_infinity=True)
    opt = torch.optim.AdamW(net.nn.parameters(), lr=LR)
    state_f = out / "state.pt"
    hist, best, best_ep, ep0 = [], -1.0, -1, 0
    if state_f.exists():
        st = torch.load(state_f, weights_only=False)
        net.nn.load_state_dict(st["net"]); opt.load_state_dict(st["opt"])
        hist, best, best_ep, ep0 = st["hist"], st["best"], st["best_ep"], st["epoch"] + 1
        rng.setstate(st["rng"]); torch.set_rng_state(st["torch_rng"])
        log.write(f"resumed at epoch {ep0}\n"); log.flush()
    net.nn.train()
    for ep in range(ep0, MAX_EPOCHS):
        t1, tot, nb = time.time(), 0.0, 0
        for group in batches(tr, rng):
            b, lens, tg, tl = make_batch(group, imgs, codec, True, rng)
            o, olens = net.nn(b, lens)
            lp = o.log_softmax(1).squeeze(2).permute(2, 0, 1)
            loss = crit(lp, tg, olens, tl)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.nn.parameters(), 1.0)
            opt.step()
            tot += float(loss.detach()); nb += 1
            if nb % 200 == 0:
                log.write(json.dumps(dict(epoch=ep, step=nb, run_loss=tot / nb, secs=time.time() - t1)) + "\n"); log.flush()
        acc = evaluate(net, va, imgs, codec)
        hist.append(dict(epoch=ep, loss=tot / max(1, nb), val_acc=acc, secs=time.time() - t1))
        if acc > best:
            best, best_ep = acc, ep
            net.user_metadata["accuracy"] = [[ep, acc]]
            for old in out.glob("best_model.*"):
                old.unlink()
            write_models([net], str(out / "best_model.safetensors"))
        torch.save(dict(net=net.nn.state_dict(), opt=opt.state_dict(), hist=hist, best=best, best_ep=best_ep, epoch=ep,
                        rng=rng.getstate(), torch_rng=torch.get_rng_state()), state_f)
        log.write(json.dumps(hist[-1]) + "\n"); log.flush()
        if ep + 1 >= MIN_EPOCHS and ep - best_ep >= LAG:
            break
    C.dump(C.RESULTS / f"train_{run}.json", dict(run=run, spec=SPEC, alphabet=[C.unit_name(c) for c in alphabet],
                                                 best_val_acc=best, best_epoch=best_ep, epochs_run=len(hist), history=hist,
                                                 n_train=len(tr), n_val=len(va)))
    log.write("DONE\n"); log.close()
    print(run, "best", best, "epoch", best_ep)


if __name__ == "__main__":
    main()
