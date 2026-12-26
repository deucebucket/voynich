#!/usr/bin/env python3
"""Review check, round 76. Writes nothing under results*/ (common76 only mkdirs results76, which exists).
1) Dante held-out wl and Voynich EVAL wl / yardstick -> z (reported -6.2)
2) F1 of the reported Italian plain K=7 partition (reported 0.000), its d_last (1.000), and
   a PARTIAL last-letter fix (final letter from the separate alphabet with probability p):
   does F1 pass through Voynich's 0.855? (the round tested only the two extremes)
3) between-text spread of wl inside one language (Bede vs Caesar; Dante halves) vs s_m."""
import os, sys, pathlib, random, json
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import numpy as np
WT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WT / "scripts76"))
import common76 as C
voy = C.voynich_tokens()
H = C.halves(voy)
ev = H["eval"]; n = len(ev)
wl_v = np.mean([len(t["u"]) for t in ev])
cal = json.load(open(WT / "results76" / "calibration.json"))
print("Voynich EVAL tokens", n, "wl %.3f" % wl_v)
dante = C.text_halves("italian_dante")["eval"][:n]
print("Dante held-out wl %.3f" % np.mean([len(w) for w in dante]))
for nm in ("latin_bede", "latin_caesar", "italian_dante"):
    th = C.text_halves(nm)
    print("  %s wl fit-half %.3f eval-half %.3f" % (nm, np.mean([len(w) for w in th["fit"]]), np.mean([len(w) for w in th["eval"]])))
groups = "bfu dpryz els agv t hmnoqx cij".split()
key = {ch: i for i, g in enumerate(groups) for ch in g}
def sq(w, p, rng):
    u = [f"k{key.get(ch, 0)}" for ch in w]
    if p > 0 and rng.random() < p:
        u[-1] = "L" + w[-1]
    return u
for p in (0.0, 0.25, 0.5, 0.6, 0.7, 0.8, 1.0):
    rng = random.Random(7600)
    words = [sq(w, p, rng) for w in dante]
    t, _ = C.text_from_units(words)
    print("Italian K=7 partition, final letter separate with p=%.2f: F1 %.3f" % (p, np.mean(C.f1_folds(t))))
