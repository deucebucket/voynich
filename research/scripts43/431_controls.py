#!/usr/bin/env python3
"""Round 43 controls for part A (positive: planted runs / openers; negative: shuffle false-positive rate)."""
import sys, json, random, collections, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib; R = importlib.import_module("430_rings")
rng = random.Random(4301)
prim = R.mk(False)
wheels = [m[0] for m in prim]; rings0 = [list(m[2]) for m in prim]; lens = [len(r) for r in rings0]
pool = [t for r in rings0 for t in r]; rare = set(pool) - R.top30(prim)
NN = 300
def nullstats(pl, rare_):
    out = collections.defaultdict(list)
    for _ in range(NN):
        s = R.stats(R.deal(pl, lens, rng), wheels, lens, pl, rare_)
        for k, v in s.items(): out[k].append(v)
    return out
def pval(null, k, v): a = np.array(null[k]); return (1 + (a >= v).sum()) / (1 + len(a))
nul = nullstats(pool, rare)
res = {"NN": NN}
# positive: planted forward run, planted reversed run
fw = rv = 0; fwL = []; rvL = []
for i in range(20):
    rg = [r[:] for r in rings0]
    a = rng.choice([x for x in range(len(rg)) if len(rg[x]) >= 12]); run = rg[a][3:9]
    b = rng.choice([x for x in range(len(rg)) if wheels[x] != wheels[a] and len(rg[x]) >= 12])
    rg[b][2:8] = run
    s = R.stats(rg, wheels, lens, pool, rare); fwL.append(s["Lmax"]); fw += s["Lmax"] >= 6 and pval(nul, "Lmax", s["Lmax"]) < 0.005
    rg = [r[:] for r in rings0]; rg[b][2:8] = run[::-1]
    s = R.stats(rg, wheels, lens, pool, rare); rvL.append(s["RvMax"]); rv += s["RvMax"] >= 6 and pval(nul, "RvMax", s["RvMax"]) < 0.005
res["planted_forward_pass_of_20"] = int(fw); res["planted_reversed_pass_of_20"] = int(rv)
res["planted_forward_Lmax"] = fwL; res["planted_reversed_RvMax"] = rvL
# positive: openers
import re
nz = [m for m in prim if m[0] not in R.ZOD]
rg = [list(m[2]) for m in nz]
for r in rg: r[0] = "otedy" if rng.random() < 0.5 else "okal"
class M: pass
meta = [(m[0], m[1], r) for m, r in zip(nz, rg)]
o = R.openers(meta, 5000, rng, "open"); res["planted_openers_nonzodiac"] = {k: o["nonzodiac"][k] for k in ("n", "otok", "null_mean", "p")}
# negative: shuffle replicates
fp = collections.Counter(); NR = 100
for _ in range(NR):
    d = R.deal(pool, lens, rng); s = R.stats(d, wheels, lens, pool, rare)
    for k in ("S1", "R2", "RvMax"):
        if pval(nul, k, s[k]) < 0.01: fp[k] += 1
res["negative_fp_rate_p_lt_0.01"] = {k: fp[k] / NR for k in ("S1", "R2", "RvMax")}
json.dump(res, open(R.RES / "controls.json", "w"), indent=1); print(res)
