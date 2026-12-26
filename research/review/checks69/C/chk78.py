#!/usr/bin/env python3
"""Review check, round 78: reproduce RING/LABEL F_o D with lib78.paired_test (pages), then
(a) a combined 'o or qo' initial feature (does the label o-excess survive once qo->o is netted out?),
(b) o-initial among words that are NOT qo-initial, (c) the hands/sections of the 8 RING pages,
(d) ZL-order opener count 45/79.  Read-only."""
import sys, collections
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(B / "scripts78"))
import lib78 as L
units = L.load_units()
lay = np.array([u["lay"] for u in units]); pg = np.array([u["pg"] for u in units])
for X in ("RING", "LABEL"):
    r = L.paired_test(units, lay, pg, X, "F_o", n_perm=2000)
    print(X, "F_o D %.3f pages %d pos %d p_sign %.4f p_perm %.4f" % (r["D"], r["n_blocks"], r["n_pos"], r["p_sign"], r["p_perm"]))
    if X == "RING":
        rp = [b["block"] for b in r["blocks"]]
        print("  ring pages", rp, "hands", {p: sorted({u["hd"] for u in units if u["pg"] == p}) for p in rp},
              "sections", {p: sorted({u["se"] for u in units if u["pg"] == p}) for p in rp})
# combined feature: first unit o OR qo
st = L.unit_stats(units)
st2 = dict(st); st2["F_o"] = st["F_o"] + st["F_qo"]
st3 = dict(st)  # o-initial rate among non-qo words: numerator F_o, denominator n - F_qo
st3["n"] = st["n"] - st["F_qo"]
for X in ("RING", "LABEL"):
    r = L.paired_test(units, lay, pg, X, "F_o", stats=st2, n_perm=2000)
    print(X, "F_(o|qo) D %.3f pages %d pos %d p %.4f" % (r["D"], r["n_blocks"], r["n_pos"], r["p"]))
    r = L.paired_test(units, lay, pg, X, "F_o", stats=st3, n_perm=2000)
    print(X, "F_o among non-qo words D %.3f pages %d pos %d p %.4f" % (r["D"], r["n_blocks"], r["n_pos"], r["p"]))
# label pages by section
r = L.paired_test(units, lay, pg, "LABEL", "F_o", n_perm=200)
sec = collections.Counter(sorted({u["se"] for u in units if u["pg"] == b["block"]})[0] for b in r["blocks"])
print("LABEL pages by section", dict(sec))
# ZL opener count
rings = [u for u in units if u["lay"] == "RING" and len(u["words"]) >= 5 and u["ln"] not in L.EXCLUDED_RINGS]
O = sum(L.f_otok(u["words"][0]) for u in rings); E = sum(np.mean([L.f_otok(w) for w in u["words"]]) for u in rings)
print("ZL openers O %d of %d, E %.1f" % (O, len(rings), E))
