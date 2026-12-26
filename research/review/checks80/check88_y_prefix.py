#!/usr/bin/env python3
"""Review 3 check, round 88: is the 'family mass not conserved' result sensitive to the prefix set?
Round 88 uses PFX = {s, d, t, o, sh}. Line-first words are y-initial 15% of the time against 3.6% mid-line
(round 86 table), and y is not in PFX. For the stems round 88 finds depleted at line start (chedy, edy,
kedy, chol ...) count every line-start word that ENDS in the stem (any added front material), full corpus.
Unmatched expectation N * m(family) is used (no length matching), so read ratios, not exact values.
"""
import os, sys, pathlib, importlib.util, collections
BASE = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("l88", BASE / "scripts88" / "880_lib.py")
L = importlib.util.module_from_spec(spec); sys.modules["l88"] = L; spec.loader.exec_module(L)
v = L.voynich_corp()
lines = L.lines_of(v, None)
LS = [v.words[ix[0]] for ix in lines]
MID = [v.words[i] for ix in lines for i in ix[1:-1]]
N, Mn = len(LS), len(MID)
lc, mc = collections.Counter(LS), collections.Counter(MID)
PFX = set(L.PFX_V)
first = collections.Counter(w[0] for w in LS); firstm = collections.Counter(w[0] for w in MID)
print("N line starts", N, "mid", Mn, "| y-initial: line start %.3f mid %.3f" % (first["y"] / N, firstm["y"] / Mn))
stems = [tuple(s.split(".")) for s in ("ch.e.d.y", "e.d.y", "k.e.d.y", "ch.o.l", "ch.e.y", "k.a.i.i.n", "k.e.e.y", "a.i.i.n", "a.i.n", "a.r")]
print("%-10s %7s %7s | %7s %7s %7s | %7s %7s" % ("stem", "LS fam", "E fam", "LS y+X", "mid y+X", "LS any+X", "E any+X", "ratio"))
for X in stems:
    fam = lambda c: c[X] + sum(c[(u,) + X] for u in PFX)
    anyx = lambda c: sum(n for w, n in c.items() if len(w) >= len(X) and w[-len(X):] == X)
    e_f, e_any = N * fam(mc) / Mn, N * anyx(mc) / Mn
    print("%-10s %7d %7.1f | %7d %7d %7d | %7.1f %7.2f" % ("".join(X), fam(lc), e_f, lc[("y",) + X], mc[("y",) + X], anyx(lc), e_any, anyx(lc) / e_any if e_any else float("nan")))
print("\nfirst unit: line-start share, mid share, ratio (units with >= 30 line starts)")
for u, n in first.most_common():
    if n >= 30:
        print("  %-4s %.3f %.3f %5.2f%s" % (u, n / N, firstm[u] / Mn, (n / N) / (firstm[u] / Mn) if firstm[u] else float("inf"), "  (in PFX)" if u in PFX else ""))

print("\nfamily with the prefix set extended: PFX + y, and for ch-initial stems the merged units dch/tch/sch (lib10 writes d+ch as one unit 'dch')")
print("%-8s | %-28s | %-28s | ratio r88-family -> extended" % ("stem", "line start: bare pfx y merged", "mid: bare pfx y merged"))
MERGE = {"d": "dch", "t": "tch", "s": "sch"}
for X in [tuple(s.split(".")) for s in ("ch.e.d.y", "ch.o.l", "ch.e.y", "ch.o.r", "ch.d.y", "ch.e.o.l", "ch.e.e.y")]:
    def parts(c):
        bare = c[X]; pf = sum(c[(u,) + X] for u in PFX); y = c[("y",) + X]
        mg = sum(c[(m,) + X[1:]] for m in MERGE.values())
        return bare, pf, y, mg
    a, b = parts(lc), parts(mc)
    r0 = (a[0] + a[1]) / (N * (b[0] + b[1]) / Mn)
    r1 = sum(a) / (N * sum(b) / Mn)
    print("%-8s | %-28s | %-28s | %.2f -> %.2f" % ("".join(X), a, b, r0, r1))
