#!/usr/bin/env python3
"""Per-scribe output heads (prereg component HEADS) on top of a finished run.

    TRAIN_THREADS=2 python3 scripts108/1085_heads.py <run>

For each ZL hand with >= 100 training-pool lines: copy the output layer, freeze everything else,
fine-tune 5 epochs on that hand's training lines (lr 3e-4, the run's augmentation and loss).  The page's
ZL hand selects the head at reading time (shared head otherwise).  Writes VAR/models/<run>/heads.pt and
results108/heads_<run>.json with validation CER with and without heads (kept only if it improves; the
decision is recorded, the file is written either way).
"""
import collections
import copy
import json
import os
import random
import sys

import numpy as np
import torch

import common108 as C
import crnn108 as N

tr = __import__("1082_train")


def main():
    run = sys.argv[1]
    torch.set_num_threads(int(os.environ.get("TRAIN_THREADS", "2")))
    c = tr.cfg_of(run)
    rng = random.Random(C.SEED + 77)
    torch.manual_seed(C.SEED + 77)
    model, alphabet, _ = N.load(C.VAR / "models" / run / "best.pt")
    L = tr.lines108()
    train, val = tr.data(run, c, L, alphabet)
    hand = {r["name"]: r["hand"] for r in L}
    c2l = {ch: i + 1 for i, ch in enumerate(alphabet)}
    l2c = {i: ch for ch, i in c2l.items()}
    aug = N.aug_v2 if c["aug"] == "v2" else N.aug_light
    by = collections.defaultdict(list)
    for it in train:
        by[hand[it[0]]].append(it)
    hands = sorted(h for h, v in by.items() if len(v) >= 100)
    for p in model.parameters():
        p.requires_grad_(False)
    model.eval()                     # shared weights frozen, batch-norm statistics frozen too
    log = []
    for h in hands:
        head = copy.deepcopy(model.out)
        for p in head.parameters():
            p.requires_grad_(True)
        model.heads[h] = head
        opt = torch.optim.AdamW(head.parameters(), lr=3e-4)
        for ep in range(5):
            order = list(range(len(by[h])))
            rng.shuffle(order)
            tot = 0.0
            for i in order:
                _, a, lab, _ = by[h][i]
                x = torch.from_numpy(np.ascontiguousarray(aug(a.astype(np.float32), rng), dtype=np.float32))[None, None]
                tg = torch.tensor([c2l[ch] for ch in lab if ch in c2l])
                if len(tg) == 0:
                    continue
                loss = N.loss_fn(model(x, head=h), tg, c["smooth"], c["norm"])
                opt.zero_grad(); loss.backward(); opt.step()
                tot += float(loss)
            log.append(dict(hand=h, epoch=ep, loss=tot / len(order)))
            print(log[-1], flush=True)
    model.eval()

    def val_cer(use):
        e = n = 0
        with torch.no_grad():
            for nm, a, lab, _ in val:
                pr = model(torch.from_numpy(a.astype(np.float32))[None, None],
                           head=hand[nm] if use else None).softmax(2)[0].numpy()
                hyp = "".join(l2c[l] for l, *_ in N.greedy(pr))
                e += C.lev(hyp, lab); n += len(lab)
        return e / n
    without, with_ = val_cer(False), val_cer(True)
    N.save(model, alphabet, C.VAR / "models" / run / "heads.pt", dict(run=run, hands=hands))
    C.dump(C.RESULTS / f"heads_{run}.json", dict(run=run, hands=hands, lines={h: len(by[h]) for h in hands},
                                                  log=log, val_cer_without=without, val_cer_with=with_,
                                                  kept=with_ < without))
    print("val without", without, "with", with_)


if __name__ == "__main__":
    main()
