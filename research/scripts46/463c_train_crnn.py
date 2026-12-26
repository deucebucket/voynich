#!/usr/bin/env python3
"""Train one round-46 recognizer (crnn46.CRNN), CPU only, resumable.

    var/ocr-models/kraken/venv/bin/python scripts46/463c_train_crnn.py voy|ctl|null0|null1|null2

Same rule for every run: AdamW lr 1e-3, batch 1, gradient-norm clip 5, augmentation (contrast
x[0.8,1.2], brightness +-0.1, horizontal stretch x[0.9,1.1]), validation character accuracy after
every epoch, early stopping lag 10, min 15, max 60 epochs, seed 20261121 + run offset.  The
validation set only picks the best epoch; the test pages are never touched here.
Writes var/round46/models_crnn/<run>/{best.pt,state.pt}, <run>.log, results46/train_<run>.json.
"""
import json
import os
import random
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common46 as C
import crnn46 as N

MAX_EPOCHS, MIN_EPOCHS, LAG, LR, CLIP = 60, 15, 10, 1e-3, 5.0
OUT = C.VAR / "models_crnn"


def load_list(lst, kind, meta):
    items = []
    for p in open(lst).read().split():
        nm = os.path.basename(p)[:-4]
        lab = open(p[:-4] + ".gt.txt").read().strip()
        try:
            a, _ = N.cached(nm, kind, meta.get(nm))
        except Exception as e:                      # unreadable line: dropped, counted
            print("skip", nm, e, file=sys.stderr)
            continue
        items.append((nm, torch.from_numpy(a), lab))
    return items


def accuracy(model, items, c2l, l2c):
    model.eval()
    e = n = 0
    with torch.no_grad():
        for _, x, lab in items:
            pr = model(x[None, None]).softmax(2)[0].numpy()
            h = "".join(l2c[l] for l, *_ in N.greedy(pr))
            e += C.lev(h, lab)
            n += len(lab)
    model.train()
    return 1 - e / max(1, n)


def main():
    run = sys.argv[1]
    torch.set_num_threads(1)
    off = {"voy": 0, "ctl": 1, "null0": 10, "null1": 11, "null2": 12}[run]
    torch.manual_seed(C.SEED + off)
    rng = random.Random(C.SEED + off)
    kind = "ctl" if run == "ctl" else "voy"
    meta = {l["name"]: l for l in json.loads((C.RESULTS / "lines46.json").read_text())["lines"]}
    sp = C.VAR / "splits"
    tr = load_list(sp / f"{run}_train.lst", kind, meta)
    va = load_list(sp / f"{run}_val.lst", kind, meta)
    alphabet = sorted(set("".join(l for _, _, l in tr)))
    c2l = {c: i + 1 for i, c in enumerate(alphabet)}
    l2c = {i: c for c, i in c2l.items()}
    model = N.CRNN(len(alphabet) + 1)
    opt = torch.optim.AdamW(model.parameters(), lr=LR)
    crit = torch.nn.CTCLoss(reduction="sum", zero_infinity=True)
    out = OUT / run
    out.mkdir(parents=True, exist_ok=True)
    log = open(OUT / f"{run}.log", "a")
    log.write(f"train {len(tr)} val {len(va)} alphabet {len(alphabet)}\n"); log.flush()
    hist, best, best_ep, ep0 = [], -1.0, -1, 0
    st_f = out / "state.pt"
    if st_f.exists():
        st = torch.load(st_f, weights_only=False)
        model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"])
        hist, best, best_ep, ep0 = st["hist"], st["best"], st["best_ep"], st["epoch"] + 1
        rng.setstate(st["rng"]); torch.set_rng_state(st["trng"])
        log.write(f"resumed at epoch {ep0}\n"); log.flush()
    model.train()
    for ep in range(ep0, MAX_EPOCHS):
        t0, tot, nb = time.time(), 0.0, 0
        order = list(range(len(tr)))
        rng.shuffle(order)
        for i in order:
            _, x, lab = tr[i]
            x = (x * rng.uniform(0.8, 1.2) + rng.uniform(-0.1, 0.1)).clamp(0, 1)
            s = rng.uniform(0.9, 1.1)
            x = F.interpolate(x[None, None], size=(N.H, max(8, int(x.shape[1] * s))), mode="bilinear", align_corners=False)
            tg = torch.tensor([c2l[c] for c in lab if c in c2l])
            lp = model(x).log_softmax(2).permute(1, 0, 2)
            loss = crit(lp, tg, torch.tensor([lp.shape[0]]), torch.tensor([len(tg)]))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), CLIP)
            opt.step()
            tot += float(loss.detach()) / max(1, len(tg)); nb += 1
            if nb % 250 == 0:
                log.write(json.dumps(dict(epoch=ep, step=nb, nats_per_char=tot / nb)) + "\n"); log.flush()
        acc = accuracy(model, va, c2l, l2c)
        hist.append(dict(epoch=ep, nats_per_char=tot / max(1, nb), val_acc=acc, secs=time.time() - t0))
        if acc > best:
            best, best_ep = acc, ep
            N.save(model, alphabet, out / "best.pt", dict(epoch=ep, val_acc=acc, run=run))
        torch.save(dict(model=model.state_dict(), opt=opt.state_dict(), hist=hist, best=best, best_ep=best_ep, epoch=ep,
                        rng=rng.getstate(), trng=torch.get_rng_state()), st_f)
        log.write(json.dumps(hist[-1]) + "\n"); log.flush()
        if ep + 1 >= MIN_EPOCHS and ep - best_ep >= LAG:
            break
    C.dump(C.RESULTS / f"train_{run}.json", dict(run=run, model="crnn46.CRNN", alphabet=[C.unit_name(c) for c in alphabet],
                                                 best_val_acc=best, best_epoch=best_ep, epochs_run=len(hist), history=hist,
                                                 n_train=len(tr), n_val=len(va)))
    log.write("DONE\n"); log.close()


if __name__ == "__main__":
    main()
