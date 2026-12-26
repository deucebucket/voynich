#!/usr/bin/env python3
"""Round 104 step 3: two-sample label-permutation test of overall distance D on equal-N page
halves (30 halves each; deviation 1 from the prereg: unpaired, because the control skeletons do
not pair page by page with Voynich).  usage: 1043_perm.py  (reads results104/scales.json and the
grids; best setting per family and text from distance D on the full-corpus means).
-> results104/perm.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import sys, pathlib, json, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import lib104 as X
L = X.L
NPERM = 5000


def Dstat(ga, gb, scale):
    d = {m: (np.nanmean(ga[:, i]) - np.nanmean(gb[:, i])) / scale[m] for i, m in enumerate(X.PANEL)}
    return X.distance(d)[0]


def perm_p(ga, gb, scale, seed=1043):
    obs = Dstat(ga, gb, scale)
    allv = np.vstack([ga, gb])
    n = len(ga)
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(NPERM):
        p = rng.permutation(len(allv))
        if Dstat(allv[p[:n]], allv[p[n:]], scale) >= obs - 1e-12:
            ge += 1
    return obs, (1 + ge) / (NPERM + 1)


def vec(p):
    return [p[m] for m in X.PANEL]


def group(tokens_fn):
    return np.array([vec(X.panel(tokens_fn(i))) for i in range(30)])


def half_of(tokens, i):
    a, _ = X.half_ranks(tokens, 104100 + i)
    return X.subset_by_page_rank(tokens, a)


def main():
    sc = json.load(open(X.RES / "scales.json"))
    scale = sc["scale"]
    v = X.voynich()
    gv = np.array([vec(h["A"]) for h in sc["halves"]])
    gvB = np.array([vec(h["B"]) for h in sc["halves"]])
    out = {}
    # sanity: Voynich A halves vs B halves
    out["voynich_A_vs_B"] = dict(zip(("D", "p"), perm_p(gv, gvB, scale)))
    cases = {}
    for text in ("bede", "dante"):
        plain, lang = X.source(text)
        cases[f"{text}_plain"] = lambda i, plain=plain: half_of(plain, i)
        grid = X.load_grid(text)
        best = {}
        for name, g in grid.items():
            z = X.zvec(g["mean"], sc["voynich"], scale)
            dd = X.distance(z)[0]
            f = g["setting"]["family"]
            if f not in best or dd < best[f][0]:
                best[f] = (dd, name, g["setting"]["spec"])
        for f, (dd, name, spec) in best.items():
            cases[f"{text}:{f}:{name}"] = lambda i, plain=plain, spec=spec, lang=lang: half_of(
                X.encipher(plain, spec, 1050000 + i, lang), i)
    enc, _ = L.substitution_encrypt(X.source("bede")[0], seed=1)
    cases["encrypted_bede"] = lambda i: half_of(enc, i)
    sh = L.shuffle_tokens(v, "within_page", 20261117)
    cases["shuffled_voynich"] = lambda i: half_of(sh, i)
    for k, fn in cases.items():
        g = group(fn)
        o, p = perm_p(g, gv, scale)
        out[k] = {"D": o, "p": p}
        print(k, round(o, 2), p, flush=True)
    X.jdump(out, X.RES / "perm.json")

if __name__ == "__main__":
    main()
