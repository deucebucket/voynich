#!/usr/bin/env python3
"""Round 43 sensitivity (disclosed deviation): R2 split by whether the bigram has a rare word. 1000 shuffles, pooled null."""
import sys, json, random, collections, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib; R = importlib.import_module("430_rings")
rng = random.Random(4303); N = 1000
prim = R.mk(False); wheels = [m[0] for m in prim]; rings = [m[2] for m in prim]; lens = [len(r) for r in rings]
pool = [t for r in rings for t in r]; top = R.top30(prim); rare = set(pool) - top
def f(rg):
    g = collections.defaultdict(set)
    for w, ws in zip(wheels, rg):
        for i in range(len(ws) - 1): g[tuple(ws[i:i+2])].add(w)
    sh = [k for k, v in g.items() if len(v) > 1]
    return (sum(1 for k in sh if k[0] in top and k[1] in top), sum(1 for k in sh if (k[0] in rare) or (k[1] in rare)), sum(1 for k in sh if k[0] in rare and k[1] in rare))
ob = f(rings); nl = np.array([f(R.deal(pool, lens, rng)) for _ in range(N)], float)
res = {n: dict(obs=ob[i], null_mean=round(nl[:, i].mean(), 2), null_sd=round(nl[:, i].std(), 2), p_ge=round((1 + (nl[:, i] >= ob[i]).sum()) / (1 + N), 4)) for i, n in enumerate(["both_top30", "any_rare", "both_rare"])}
json.dump(res, open(R.RES / "r2split.json", "w"), indent=1); print(res)
