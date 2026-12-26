#!/usr/bin/env python3
"""Round 36 T2 recurring-template listing with enough permutations for Holm
(deviation D2: with 1,000 permutations the Holm floor is m/1001, so with m >= 10
candidate signatures no template could ever reach 0.01).  Slot-marginal null within page,
20,000 permutations; candidates = signatures with >= 5 observed lines.  Descriptive
(the T2 gate stays the 1,000-permutation entropy test in 361).
Writes results36/templates.json."""
import sys, pathlib
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

N = 20000
VARIANTS = {"T2_last": ("last", C.SIG_PRIMARY, 4), "T2_first": ("first", C.SIG_PRIMARY, 4),
            "T2A1_last": ("last", C.SIG_A1, 5), "T2A1_first": ("first", C.SIG_A1, 5)}


def run(args):
    name, cell, var = args
    kind, sig, nmin = VARIANTS[var]
    lines = C.cells_for(name, C.corpora()[name])[cell]
    cmap = C.class_map(lines, kind)
    inv = {v: k for k, v in cmap.items()}
    sel = [(pg, l) for pg, l in lines if len(l) >= nmin]
    pidx = [i for _, i in sig]
    S = np.array([[cmap.get(C.word_class(l[i], kind), 7) for i in pidx] for _, l in sel])
    page, _ = C.enc([pg for pg, _ in sel])
    mult = 8 ** np.arange(len(pidx) - 1, -1, -1)
    nsig = 8 ** len(pidx)
    obs = np.bincount(S @ mult, minlength=nsig)
    cand = np.where(obs >= 5)[0]
    ge = np.zeros(len(cand), dtype=np.int64)
    sm = np.zeros(len(cand))
    rng = np.random.default_rng(C.SEED + 2)
    for _ in range(N):
        M = np.empty_like(S)
        for j in range(S.shape[1]):
            M[:, j] = S[C.within_group_perm(page, rng), j]
        cnt = np.bincount(M @ mult, minlength=nsig)[cand]
        ge += cnt >= obs[cand]
        sm += cnt
    ps = (1 + ge) / (N + 1)
    adj = C.holm(ps.tolist()) if len(ps) else []
    out = []
    keys = S @ mult
    for s, p, pa, mu in zip(cand, ps, adj, sm / N):
        if pa >= C.ALPHA:
            continue
        x, digits = int(s), []
        for _ in pidx:
            digits.append(x % 8)
            x //= 8
        lab = [inv.get(d, "other") for d in digits[::-1]]
        ex = [f"{l[0]['ln']}: " + " ".join(t["w"] for t in l)
              for (pg, l), k in zip(sel, keys) if k == s][:3]
        out.append({"template": dict(zip([n for n, _ in sig], lab)), "count": int(obs[s]),
                    "null_mean": float(mu), "coverage": float(obs[s] / len(sel)),
                    "p": float(p), "p_holm": float(pa), "examples": ex})
    out.sort(key=lambda d: -d["count"])
    return name, cell, var, {"n_lines": len(sel), "n_candidates": int(len(cand)),
                             "templates": out,
                             "coverage": float(sum(t["count"] for t in out) / len(sel))}


def main():
    corp = C.corpora()
    jobs = []
    for name in ("voynich", "sim", "litany", "timm", "bede", "italian"):
        for cell in C.cells_for(name, corp[name]):
            for var in VARIANTS:
                jobs.append((name, cell, var))
    res = {}
    with Pool(14) as pool:
        for name, cell, var, r in pool.imap_unordered(run, jobs):
            res.setdefault(name, {}).setdefault(cell, {})[var] = r
            print(name, cell, var, r["n_candidates"], len(r["templates"]),
                  round(r["coverage"], 3), flush=True)
    res["_meta"] = {"n_perm": N, "seed": C.SEED + 2}
    C.dump(res, "templates.json")


if __name__ == "__main__":
    main()
