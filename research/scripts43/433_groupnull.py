#!/usr/bin/env python3
"""Round 43 sensitivity (a deviation, disclosed): R2/S1/S2 with the shuffle done within wheel group
(zodiac wheels; non-zodiac wheels), so shared common vocabulary of the zodiac section is part of the null."""
import sys, json, random, collections, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib; R = importlib.import_module("430_rings")
rng = random.Random(4302); N = 1000
prim = R.mk(False); wheels = [m[0] for m in prim]; rings = [m[2] for m in prim]; lens = [len(r) for r in rings]
grp = ["z" if w in R.ZOD else "n" for w in wheels]
pool_all = [t for r in rings for t in r]; rare = set(pool_all) - R.top30(prim)
def deal_g():
    out = [None] * len(rings)
    for g in "zn":
        ix = [i for i in range(len(rings)) if grp[i] == g]; p = [t for i in ix for t in rings[i]]; rng.shuffle(p); k = 0
        for i in ix: out[i] = p[k:k + lens[i]]; k += lens[i]
    return out
obs = R.stats(rings, wheels, lens, pool_all, rare, full=False)
nul = collections.defaultdict(list)
for _ in range(N):
    s = R.stats(deal_g(), wheels, lens, pool_all, rare, full=False)
    for k, v in s.items(): nul[k].append(v)
res = {}
for k in obs:
    a = np.array(nul[k], float); res[k] = dict(obs=obs[k], null_mean=round(a.mean(), 2), null_sd=round(a.std(), 2), z=round((obs[k]-a.mean())/(a.std() or 1e-9), 2), p_ge=round((1+(a>=obs[k]).sum())/(1+N), 4), p_le=round((1+(a<=obs[k]).sum())/(1+N), 4))
json.dump(res, open(R.RES / "groupnull.json", "w"), indent=1); print(res)
