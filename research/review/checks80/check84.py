#!/usr/bin/env python3
"""Review 3 spot check, round 84 (30 of the 100 label permutations, 1 thread).
Reproduces pooled JS excess for the edge configuration and the core, and R.
Extra: entropy of each component (pooled), so the excess can be read per bit of component entropy.
"""
import os, sys, pathlib, math, collections
os.environ["OMP_NUM_THREADS"] = "1"
BASE = pathlib.Path(__file__).resolve().parents[2]
for s in ("scripts84", "scripts75"):
    sys.path.insert(0, str(BASE / s))
import common84 as C
import common75 as C75


def H(counter):
    n = sum(counter.values())
    return -sum(v / n * math.log2(v / n) for v in counter.values())


voy = C75.voynich()
for name, dec in (("D74 single-glyph edges", C.dec74),):
    toks = C.decorate(voy, dec)
    r = C.component_analysis(toks, seeds=C.NULL_SEEDS[:30])
    print(name, "tokens", r["n_tokens"], "blocks", r["n_blocks"])
    for k in ("I", "F", "IF", "C", "W"):
        s = r["js_" + k]
        h = H(collections.Counter(t[k] for t in toks))
        print("  %-3s JS %.4f null %.4f excess %.4f z %+.1f | entropy %.2f bits | excess/entropy %.4f" % (
            k, s["obs"], s["null_mean"], s["excess"], s["z"], h, s["excess"] / h))
    print("  R = %.2f  S_core %.2f S_edges %.2f" % (r["R"], r["S_core"], r["S_edges"]))
