#!/usr/bin/env python3
"""Review check, round 61d: recompute controls, P1 (within-hand perm) and judge-level stats from
results61d/answers_J*.tsv + key.json.  Read-only; writes nothing."""
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parents[3]
R = B / "results61d"
K = json.load(open(R / "key.json")); items = K["items"]
ans = {}
for j in ("J1", "J2", "J3"):
    d = {}
    for l in open(R / f"answers_{j}.tsv"):
        q = l.rstrip("\n").split("\t")
        if len(q) >= 2: d[q[0].strip().upper()] = q[1].strip().lower()
    ans[j] = d
for it in items:
    v = [ans[j].get(it["code"]) for j in ans]
    it["ny"] = sum(a == "yes" for a in v); it["Y"] = int(it["ny"] >= 2)
    it["nu"] = sum(a == "unsure" for a in v)
def rate(g): xs = [it["Y"] for it in items if it["group"] == g]; return sum(xs), len(xs)
for g in ("comp_d", "comp_o", "null", "fp", "kt"): print(g, rate(g))
real = [it for it in items if it["group"] in ("fp", "kt")]
y = np.array([it["Y"] for it in real], float); g = np.array([it["group"] == "fp" for it in real]); h = np.array([it["hand"] for it in real])
D = y[g].mean() - y[~g].mean()
rng = np.random.default_rng(61420); Ds = []
idx = [np.nonzero(h == s)[0] for s in np.unique(h)]
for t in range(10000):
    gg = g.copy()
    for ix in idx: gg[ix] = gg[ix][rng.permutation(len(ix))]
    Ds.append(y[gg].mean() - y[~gg].mean())
Ds = np.array(Ds); print("P1 D %.4f p1 %.4f z %.2f" % (D, (1 + (Ds >= D - 1e-12).sum()) / 10001, (D - Ds.mean()) / Ds.std()))
# power at the observed rates: if f/p rate were p_true, how often p<0.01 with n=150 vs kt 0.06?
pw = {}
r2 = np.random.default_rng(1)
crit = np.quantile(Ds, 0.99)
for pt in (0.10, 0.15, 0.20, 0.30, 0.50):
    hits = 0
    for s in range(2000):
        a = r2.random(150) < pt; b = r2.random(150) < 0.06
        hits += (a.mean() - b.mean()) > crit
    pw[pt] = hits / 2000
print("power at alpha .01 (approx, binomial, fixed null crit %.3f)" % crit, pw)
# page clustering of f/p yes
fpy = [it for it in real if it["group"] == "fp" and it["Y"]]
print("f/p yes pages", Counter(it["page"] for it in fpy))
print("f/p yes native_hw aspect (w/h)", [round(it["native_hw"][1] / it["native_hw"][0], 2) for it in fpy])
kty = [it for it in real if it["group"] == "kt" and it["Y"]]
print("k/t yes aspect", [round(it["native_hw"][1] / it["native_hw"][0], 2) for it in kty])
asp = lambda grp: np.array([it["native_hw"][1] / it["native_hw"][0] for it in real if it["group"] == grp])
print("median aspect fp %.2f kt %.2f" % (np.median(asp("fp")), np.median(asp("kt"))))
# P1 restricted to compact crops (aspect <= 1.0) to drop crops carrying neighbours
comp = [it for it in real if it["native_hw"][1] / it["native_hw"][0] <= 1.0]
for grp in ("fp", "kt"):
    xs = [it["Y"] for it in comp if it["group"] == grp]; print("compact", grp, sum(xs), len(xs))
# composite rendering darkness vs real: mean cell ink level
c = np.load(R / "cells.npz"); cells, codes = c["cells"], list(c["codes"])
ix = {cc: i for i, cc in enumerate(codes)}
def ink(g):
    v = []
    for it in items:
        if it["group"] != g: continue
        a = 255 - cells[ix[it["code"]]].astype(float); m = a > 40
        v.append(a[m].mean() if m.any() else 0)
    return np.median(v)
print("median ink level (255-grey) comp_d %.0f comp_o %.0f null %.0f fp %.0f kt %.0f" % tuple(ink(g) for g in ("comp_d", "comp_o", "null", "fp", "kt")))
# majority on d-composites that are 'unsure' heavy
print("comp_d votes", Counter(it["ny"] for it in items if it["group"] == "comp_d"))
