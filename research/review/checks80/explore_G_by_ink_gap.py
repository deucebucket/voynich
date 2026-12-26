#!/usr/bin/env python3
"""Review 3 EXPLORATORY check (not preregistered; a pilot for proposal 1 in REVIEW_80_94.md).

Question: is the within-line glyph dependence across a word space (round 70 / 86 measure G = MI between the
last unit of a word and the first unit of the next) a function of how WIDE the ink gap is? If G lives in
narrow gaps and is absent at wide in-line spaces, then 'closure' at line breaks (K42) and at drawing gaps
(round 86) could be a distance effect (loosely spaced parts of one writing unit), not a unit of composition.

Data: round 81 junction records (90 pages, aligner trained without spaces), certain spaces S only,
drawing gaps D apart. G z against a within-page permutation of the right-hand units inside the subset
(300 permutations). Subsets: ink-gap terciles of S (anchored, and all measured).
"""
import os, sys, pathlib, importlib.util, collections, math
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
BASE = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r81", BASE / "scripts81" / "811_ink_gaps.py")
R = importlib.util.module_from_spec(spec); sys.modules["r81"] = R; spec.loader.exec_module(R)
lines, st = R.voynich_lines()
m = R.train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in lines])
labels, _ = m.class_labels()
recs = R.build_junctions(lines, m, labels)


def mi(x, y):
    n = len(x)
    cxy = collections.Counter(zip(x, y)); cx = collections.Counter(x); cy = collections.Counter(y)
    return sum(c / n * math.log2(c * n / (cx[a] * cy[b])) for (a, b), c in cxy.items())


def gz(rs, nperm=300, seed=81):
    rng = np.random.default_rng(seed)
    x = [r["left"] for r in rs]; y = np.array([r["right"] for r in rs], dtype=object)
    pages = collections.defaultdict(list)
    for i, r in enumerate(rs):
        pages[r["page"]].append(i)
    obs = mi(x, list(y)); null = []
    for _ in range(nperm):
        yy = y.copy()
        for idx in pages.values():
            idx = np.array(idx); yy[idx] = y[rng.permutation(idx)]
        null.append(mi(x, list(yy)))
    null = np.array(null)
    return len(rs), obs, null.mean(), (obs - null.mean()) / null.std(ddof=1)


for name, pool in (("anchored", [r for r in recs if r["anch"]]), ("all measured", recs)):
    S = [r for r in pool if r["lab"] == "S" and not r["joined"]]
    g = np.array([r["g"] for r in S]); q = np.quantile(g, [1 / 3, 2 / 3])
    print("== %s: certain spaces S n %d, ink-gap tercile cuts %.2f / %.2f piece widths" % (name, len(S), q[0], q[1]))
    for tag, sel in (("narrow third", g <= q[0]), ("middle third", (g > q[0]) & (g <= q[1])), ("wide third", g > q[1]), ("all S", g > -9)):
        n, o, mu, z = gz([r for r, s in zip(S, sel) if s])
        print("   %-13s n %5d  median gap %.2f  G %.3f  null %.3f  z %+.1f" % (tag, n, float(np.median(g[sel])), o, mu, z))
    for lab in ("U", "D"):
        rs = [r for r in pool if r["lab"] == lab and not r["joined"]]
        if len(rs) >= 100:
            n, o, mu, z = gz(rs)
            print("   %-13s n %5d  median gap %.2f  G %.3f  null %.3f  z %+.1f" % ("label " + lab, n, float(np.median([r["g"] for r in rs])), o, mu, z))

# ---- robustness: gap residualised on the flanking glyphs (kerning / glyph-shape control), anchored S
print("\n== anchored S, gap residual after removing the median gap of the left unit and of the right unit (shape / kerning control)")
S = [r for r in recs if r["anch"] and r["lab"] == "S" and not r["joined"]]
g = np.array([r["g"] for r in S])
ml = collections.defaultdict(list); mr = collections.defaultdict(list)
for r in S:
    ml[r["left"]].append(r["g"]); mr[r["right"]].append(r["g"])
med = float(np.median(g))
res = np.array([r["g"] - np.median(ml[r["left"]]) - np.median(mr[r["right"]]) + med for r in S])
q = np.quantile(res, [1 / 3, 2 / 3])
for tag, sel in (("narrow third", res <= q[0]), ("middle third", (res > q[0]) & (res <= q[1])), ("wide third", res > q[1])):
    n, o, mu, z = gz([r for r, s in zip(S, sel) if s])
    print("   %-13s n %5d  median raw gap %.2f  G %.3f  null %.3f  z %+.1f" % (tag, n, float(np.median(g[sel])), o, mu, z))
# ---- and by position of the junction in the line (first / last third), to see that this is not line position
print("== anchored S by position of the junction in the line (j / line length): early, middle, late")
bykey = collections.Counter(r["key"] for r in recs)
jmax = collections.defaultdict(int)
for r in recs:
    jmax[r["key"]] = max(jmax[r["key"]], r["j"])
pos = np.array([r["j"] / max(1, jmax[r["key"]]) for r in S])
for tag, sel in (("early", pos < 1 / 3), ("middle", (pos >= 1 / 3) & (pos < 2 / 3)), ("late", pos >= 2 / 3)):
    n, o, mu, z = gz([r for r, s in zip(S, sel) if s])
    print("   %-13s n %5d  median gap %.2f  G %.3f  null %.3f  z %+.1f" % (tag, n, float(np.median(g[sel])), o, mu, z))
