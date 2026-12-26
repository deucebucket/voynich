#!/usr/bin/env python3
"""Review 3 check, round 87: is the m/g room gradient a final-glyph WIDTH effect (not a tail effect)?
Round 87 shows the tail (thin exit stroke) is equal across classes, and that the gap to the final glyph's
LEFT edge has no gradient (OR 0.97). If the raw gradient only reflects how far the last glyph's own box
reaches to the right, then ANY wide final glyph should 'lean tight' on the raw gap.
Tests on the measured set S (same thirds machinery, common73.gradient; 2,000 perms, 300 page boots):
  1. y = final glyph box wider than the S median (class ignored), raw gap and left-edge gap;
  2. the same within non-m/g lines only;
  3. y = m/g, raw gap, restricted to lines whose final glyph is wide / narrow.
"""
import os, sys, pathlib, importlib.util
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts87"))
spec = importlib.util.spec_from_file_location("g87", BASE / "scripts87" / "872_gradient.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
C = G.C
S, all73 = G.keep_S()
pg = np.array([x["pg"] for x in S]); cls = np.array([x["cls"] for x in S]); unit = np.array([x["rec"]["unit"] for x in S])
width = np.array([(x["rec"]["box"][2] - x["rec"]["box"][0]) / x["rec"]["xh"] for x in S])
gv = C.gap_variants(S, all73)
order = np.arange(len(S))
wide = (width > np.median(width)).astype(float)
print("S lines", len(S), "| median final-glyph width (x-heights) by unit:", {u: round(float(np.median(width[unit == u])), 2) for u in ("m", "g", "n", "y", "r", "l")})


def show(tag, gap, y, sel=None, seed=1):
    sel = np.ones(len(S), bool) if sel is None else sel
    r, _ = G.grad(gap[sel], y[sel], pg[sel], order[sel], seed, 2000, 300)
    print("%-58s n %3d  P by third %s  z %+.2f  OR %.2f (%.2f-%.2f)" % (tag, r["n_lines"], [round(p, 3) for p in r["P_by_third"]], r["z"], r["OR_per_third"], *r["OR_ci95"]))


G_ = (cls == "G").astype(float)
show("m/g vs rest, raw gap (report: OR 1.34)", gv["raw"], G_, seed=11)
show("m/g vs rest, left-edge gap (report: OR 0.97)", gv["left"], G_, seed=12)
show("WIDE final glyph vs narrow, raw gap", gv["raw"], wide, seed=13)
show("WIDE final glyph vs narrow, left-edge gap", gv["left"], wide, seed=14)
show("WIDE vs narrow, raw gap, non-m/g lines only", gv["raw"], wide, cls != "G", seed=15)
show("m/g vs rest, raw gap, wide-final lines only", gv["raw"], G_, wide == 1, seed=16)
show("m/g vs rest, raw gap, narrow-final lines only", gv["raw"], G_, wide == 0, seed=17)
