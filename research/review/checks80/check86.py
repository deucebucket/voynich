#!/usr/bin/env python3
"""Review 3 spot check, round 86 (400 permutations instead of 2,000; 3 reference draws instead of 10).
Gap-junction G/P/W z against matched within-line junctions and matched breaks, and the D_wl swap test.
Extra: where in the line the after-gap segment starts in the image is not used; see REVIEW section 5, test 2.
"""
import os, sys, pathlib
os.environ["OMP_NUM_THREADS"] = "1"
BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts86"))
import common86 as C
voy = C.K.with_par(C.K.voynich())
gaps, gstats = C.gap_map(voy)
r = C.analyse(voy, gaps, n_perm=400, seed=8601, n_ref=3, n_swap=200, n_swap_perm=40, n_draw=200, edge=False)
print("n gap", r["n_gap"], "n wl", r["n_wl"], "n brk", r["n_brk"])
for m in C.MEASURES:
    print("%s gap z %+.2f | matched within-line %+.2f | matched break %+.2f | D_wl z %+.2f p %.3f" % (
        m, r["gap"][m]["z"], r["wl_ref"][m]["z_mean"], r["brk_ref"][m]["z_mean"], r["D_wl"][m]["z"], r["D_wl"][m]["p"]))
