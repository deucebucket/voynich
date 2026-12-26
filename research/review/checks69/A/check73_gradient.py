#!/usr/bin/env python3
"""Review check, round 73. Reruns H1/H2 (2,000 perms, 200 boots) with the published functions,
and two extra diagnostics: (a) H1 on the image measure with n-final and l/r-final lines as the
'class' instead of m/g (is the image gradient specific to the m/g class or general to some end
glyphs?), (b) per-line glyph width w vs class (wide final glyph artefact). Writes nothing."""
import os, sys, pathlib, collections
os.environ["OMP_NUM_THREADS"] = "1"
WT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WT / "scripts73"))
import common73 as M
import numpy as np
voy, rows = M.voynich()
recs, _ = M.image_recs()
pg = [x["pg"] for x in recs]
cls = np.array([x["cls"] for x in recs])
gap = np.array([x["gap"] for x in recs])
yG = (cls == "G").astype(float)
r, _ = M.gradient(-gap, yG, pg, 2000, 7301, 200, np.arange(len(recs)))
print("H1 rerun", len(recs), {k: (round(r[k], 3) if isinstance(r[k], float) else r[k]) for k in ("z", "p_one", "OR_per_third", "P_by_third", "OR_ci95")})
E = [x for x in rows if x["eligible"]]
pre = np.array([x["pre"] for x in E]); yt = np.array([x["cls"] == "G" for x in E], float)
r2, _ = M.gradient(pre, yt, [x["pg"] for x in E], 2000, 7302, 200, np.array([x["k"] for x in E]))
print("H2 rerun", len(E), {k: (round(r2[k], 3) if isinstance(r2[k], float) else r2[k]) for k in ("z", "p_one", "OR_per_third", "P_by_third", "OR_ci95")})
byln = {x["ln"]: x for x in rows}
last = np.array([voy[byln[x["ln"]]["idx"][-1]]["u"][-1] for x in recs])
for u in ("m", "g", "n", "y", "l", "r", "s"):
    yy = (last == u).astype(float)
    if yy.sum() < 15:
        continue
    rr, _ = M.gradient(-gap, yy, pg, 2000, 7400, 0, np.arange(len(recs)))
    print("image gradient, class = last unit", u, "n", int(yy.sum()), "z %+.2f OR %.2f" % (rr["z"], rr["OR_per_third"]))
w = np.array([x["w"] for x in recs])
wn = w / np.array([np.median(w[np.array(pg) == p]) for p in pg])
print("per-line glyph width / page median: G %.3f  Y %.3f  O %.3f" % tuple(wn[cls == c].mean() for c in ("G", "Y", "O")))
