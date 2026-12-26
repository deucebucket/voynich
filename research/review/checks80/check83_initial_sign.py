#!/usr/bin/env python3
"""Review 3 spot check, round 83.
(1) Reproduce the FIT-selected setting of each arm on held-out: F1 and edge lock-in at p 0.75 and 1.0.
(2) Review test: round 83's 'split p' conclusion is about a FINAL-ONLY positional sign. Edge lock-in
    I(unit; first/interior/last)/H(position) also counts word-INITIAL lock-in (Voynich qo, ch, sh ...).
    Add a separate initial alphabet (the key written from a second set of K signs) in a fraction q of
    words of >= 2 units, keep the final sign at p = 0.75, and read F1 / edge / h2 again.
Reads results83/verdict.json, lines.json, calibration.json. No results file is written.
"""
import os, sys, pathlib, json, importlib.util
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
BASE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts83"))
import common83 as K
C = K.C
spec = importlib.util.spec_from_file_location("l83", BASE / "scripts83" / "833_lines.py")
l83 = importlib.util.module_from_spec(spec); spec.loader.exec_module(l83)
l83.setup()
V = K.jload(K.RES / "verdict.json"); LN = K.jload(K.RES / "lines.json")
tv = C.text_from_tokens(l83._W["H"]["eval"])
print("Voynich EVAL  F1 %.3f  edge %.3f  h2 %.3f" % (np.mean(C.f1_folds(tv)), C.edge_lockin(tv.sym, tv.lens), C.h2(tv.sym)))


def with_initial(t, Kk, key_of_sym, q, seed=83):
    """first unit of a fraction q of words (len >= 2) written from a separate initial alphabet."""
    sym = t.sym.copy()
    starts = np.cumsum(t.lens) - t.lens
    rng = np.random.default_rng(seed)
    pick = (rng.random(len(t.lens)) < q) & (t.lens >= 2)
    off = int(sym.max()) + 1
    sym[starts[pick]] = off + sym[starts[pick]]
    _, sym = np.unique(sym, return_inverse=True)
    return C.Text(sym, t.lens, t.wid)


for arm in K.ARMS:
    v = V["arms"][arm]["voynich"]
    g = [x for x in LN["groups"] if x["target"] == "voynich" and x["arm"] == arm and x["variant"] == v["variant"]
         and x["mode"] == v["mode"]][0]
    s = g["search"][v["family"]]
    S = l83.src(arm, "eval")
    for p in (0.75, 1.0):
        t = S.squeeze(np.asarray(s["key"]), v["K"], p, v["variant"], v["mode"])
        print(arm, v["variant"], v["mode"], "K", v["K"], "p %.2f q 0.00  F1 %.3f  edge %.3f  h2 %.3f" % (
            p, np.mean(C.f1_folds(t)), C.edge_lockin(t.sym, t.lens), C.h2(t.sym)))
    t = S.squeeze(np.asarray(s["key"]), v["K"], 0.75, v["variant"], v["mode"])
    for q in (0.25, 0.4, 0.5, 0.6, 0.75, 1.0):
        t2 = with_initial(t, v["K"], None, q)
        print(arm, "  final p 0.75 + initial sign q %.2f  F1 %.3f  edge %.3f  h2 %.3f" % (
            q, np.mean(C.f1_folds(t2)), C.edge_lockin(t2.sym, t2.lens), C.h2(t2.sym)))
