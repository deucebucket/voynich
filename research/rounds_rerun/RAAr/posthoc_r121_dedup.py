#!/usr/bin/env python3
"""POST HOC (not preregistered, no verdict weight): R121 per hand with the page-order defect removed.

INV-R121 (prereg gate) failed: the R121 function (scripts150 eval_r121_leaf_turn) appends a page to `order`
again for every leading token until the page's first word of length >= 2 (the test is `pg not in pg_words`, a
defaultdict filled only by such words), so its stratum page lists, and hence its permutation null, depend on
within-page word order.  This script reruns the copy with that one line changed (`seen` set) on ZL / IT / RF
and checks that the shuffled-Voynich invariance then holds.  -> results_aar/posthoc_r121_dedup.json
"""
import json, pathlib, sys, math
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aar_run as A
import r121draws as R

src = pathlib.Path(R.__file__).read_text()
fixed = src.replace("def eval_r121_leaf_turn_draws(", "def eval_r121_dedup(")
fixed = fixed.replace("        if pg not in pg_words:\n            order.append(pg)",
                      "        if pg not in _seen:\n            _seen.add(pg)\n            order.append(pg)")
fixed = fixed.replace("    order = []\n", "    order = []\n    _seen = set()\n", 1)
assert "_seen.add(pg)" in fixed
ns = {"__file__": R.__file__, "__name__": "r121_dedup"}
exec(compile(fixed, "r121_dedup", "exec"), ns)
f = ns["eval_r121_dedup"]
out = {}
for tid in A.TIDS:
    V = A.voynich(tid)
    out[tid] = {}
    for h in A.HANDS:
        toks = V.subset(V.hand_pages(h))
        r = f(toks, 1000, 150)
        inv = []
        if tid == "zl":
            for s in range(30):
                t = A.folio_order(A.control_tokens("voynich_shuffled", toks, s))
                inv.append(f(t, 1000, 150)["turn_whole"] == r["turn_whole"])
        out[tid][h] = {k: r[k] for k in R.SUMMARY}
        out[tid][h]["null_sd_over_mean"] = float(np.std(r["_null_turn"]) / np.mean(r["_null_turn"]))
        out[tid][h]["inv_identical_30"] = sum(inv) if inv else None
    e = np.array([out[tid][h]["turn_whole"] - 1 for h in A.HANDS]); se = np.array([out[tid][h]["null_sd_over_mean"] for h in A.HANDS])
    w = 1 / se ** 2; eb = float((w * e).sum() / w.sum()); Q = float((w * (e - eb) ** 2).sum())
    out[tid]["heterogeneity"] = {"Q": Q, "p_parametric": math.exp(-Q / 2)}
(HERE.parents[1] / "results_aar" / "posthoc_r121_dedup.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
