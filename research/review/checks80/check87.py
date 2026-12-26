#!/usr/bin/env python3
"""Review 3 spot check, round 87: tail (exit stroke) of line-final m/g against other line-final glyphs,
recomputed from the stored final-glyph records (results87/final_glyphs.pkl is not in git; rebuild with
scripts87/870_build.py). AUC = P(tail_mg > tail_other), ties 0.5."""
import os, sys, pathlib
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts87"))
import common87 as C
recs = [r for r in C.load_records() if C.WMIN <= (r["box"][2] - r["box"][0]) / r["xh"] <= C.WMAX]
lf = [r for r in recs if r["line_final"]]
tail = lambda r: C.extent(r)[2] / r["xh"]
a = np.array([tail(r) for r in lf if r["unit"] in ("m", "g")]); b = np.array([tail(r) for r in lf if r["unit"] not in ("m", "g")])
gt = (a[:, None] > b[None, :]).mean() + 0.5 * (a[:, None] == b[None, :]).mean()
print("records kept", len(recs), "line-final", len(lf), "m/g", len(a), "other", len(b))
print("median tail (x-heights): m/g %.3f other %.3f   AUC m/g vs other %.3f" % (np.median(a), np.median(b), gt))
for u in ("m", "g", "n", "y", "r", "l"):
    v = [tail(r) for r in lf if r["unit"] == u]
    print("  %s n %3d median %.3f" % (u, len(v), np.median(v)))
