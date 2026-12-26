#!/usr/bin/env python3
"""C1 positive control: the v2 network and training rule on round 46's Lima print lines.
Scores the `ctl` run on round 46's 19 held-out columns (209 lines) against the silver labels, with a
2,000 column-block bootstrap CI.  Pass: CER <= 0.15.  Writes results108/control108.json."""
import os

import numpy as np
import torch

import common108 as C
import crnn108 as N

tr = __import__("1082_train")
torch.set_num_threads(int(os.environ.get("EVAL_THREADS", "2")))


def main():
    model, alpha, _ = N.load(C.VAR / "models" / "ctl" / "best.pt")
    l2c = {i + 1: c for i, c in enumerate(alpha)}
    import crnn46 as N46
    N46.CACHE = C.DATA_ROOT / "var" / "round46" / "cache64"
    N46.SILVER = C.DATA_ROOT / "var" / "ocr-models" / "work" / "train" / "silver"
    rows = []
    for p in open(C.DATA_ROOT / "var" / "round46" / "splits" / "ctl_test.lst").read().split():
        nm = os.path.basename(p)[:-4]
        lab = open(p[:-4] + ".gt.txt").read().strip()
        a, _ = N46.cached(nm, "ctl")
        with torch.no_grad():
            pr = model(torch.from_numpy(a)[None, None]).softmax(2)[0].numpy()
        rows.append((nm.rsplit("_", 1)[0], "".join(l2c[l] for l, *_ in N.greedy(pr)), lab))
    cols = sorted({r[0] for r in rows})
    E = np.array([sum(C.lev(h, r) for c, h, r in rows if c == col) for col in cols], float)
    Nn = np.array([sum(len(r) for c, h, r in rows if c == col) for col in cols], float)
    rng = np.random.default_rng(C.SEED)
    bs = []
    for _ in range(2000):
        i = rng.integers(0, len(cols), len(cols))
        bs.append(E[i].sum() / Nn[i].sum())
    cer = float(E.sum() / Nn.sum())
    g = C.cer([(h, r) for _, h, r in rows], nospace=True)[2]
    res = dict(lines=len(rows), columns=len(cols), cer=cer, ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
               cer_glyph_only=g, rule="CER <= 0.15", passed=cer <= 0.15, round46_cer=0.057)
    C.dump(C.RESULTS / "control108.json", res)
    print(res)


if __name__ == "__main__":
    main()
