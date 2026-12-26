#!/usr/bin/env python3
"""Review check, round 77. Usage: python3 check77.py SANDBOX_DIR (same sandbox as check74.py;
common77/common74/lm44 are copied there so no cache is written under results*/).
1) reproduce N=2000 observed cell means of biological_B and herbal_A (same RNG order as analysis77)
2) from the published plant-control JSON: share of the null variance of Delta that is draw noise
   (null uses 10 draws per pseudo-cell, observed 200), assuming null mean ~ 0."""
import os, sys, shutil, pathlib, json, random, math
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
WT = pathlib.Path(__file__).resolve().parents[3]
SB = pathlib.Path(sys.argv[1])
for d in ("scripts42",):
    if not (SB / d).exists(): os.symlink(WT / d, SB / d)
(SB / "scripts77").mkdir(exist_ok=True)
for f in ("common77.py", "analysis77.py"):
    shutil.copy(WT / "scripts77" / f, SB / "scripts77" / f)
sys.path.insert(0, str(SB / "scripts77"))
import common77 as C, analysis77 as A
import numpy as np
# 2) from JSON first (cheap)
for N in (2000, 5000):
    d = json.load(open(WT / "results77" / f"controls_plant_N{N}.json"))
    cm = d["cell_metrics"]
    for m in ("prefix", "mg"):
        row = d["pairs"]["stars_B|herbal_A"]["metrics"][m]
        null_sd = abs(row["delta"] / row["z"])
        draw_sd = math.sqrt((cm["stars_B"][m]["sd"] ** 2 + cm["herbal_A"][m]["sd"] ** 2) / 10)
        perm_sd = math.sqrt(max(null_sd ** 2 - draw_sd ** 2, 0))
        print("plant N=%d %s: delta %.3f z %.2f null sd~%.4f draw-noise sd %.4f (share %.0f%%) -> z with matched draws ~%.2f" % (
            N, m, row["delta"], row["z"], null_sd, draw_sd, 100 * draw_sd ** 2 / null_sd ** 2, row["delta"] / perm_sd if perm_sd else float('nan')))
    print("  n_tests", d["n_tests"], "Holm first threshold z %.2f" % (abs(__import__('statistics').NormalDist().inv_cdf(0.05 / d["n_tests"] / 2))))
# 1) reproduce cell means
units = C.voynich_units()
labels = [u["cell"] for u in units]
ctoks = C.cells_from_units(units, labels)
N = 2000
names = sorted(k for k, v in ctoks.items() if len(v) >= C.MIN_CELL_FACTOR * N and k != "other")
print("cells N=2000:", names)
rng = random.Random(7701 + N)
pub = json.load(open(WT / "results77" / "voynich_N2000_b2.json"))["cell_metrics"]
for k in names[:2]:
    dr = C.draw_metrics(C.Cell(ctoks[k]), N, 200, rng)
    for m in ("hapax", "h2", "wlen", "f1", "mg"):
        print("  %s %s reproduced %.4f published %.4f" % (k, m, np.nanmean([x[m] for x in dr]), pub[k][m]["mean"]))
