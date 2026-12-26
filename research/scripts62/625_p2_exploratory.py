#!/usr/bin/env python3
"""Round 62, EXPLORATORY (not preregistered, not in the verdict): is the per-section P2
'larger before smaller' in herbal and pharmaceutical lines just the paragraph-initial gallows?
Re-runs P2 per section (a) dropping paragraph-initial words, (b) dropping paragraph-first lines.
Writes results62/p2_exploratory.json."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common62 as C  # noqa: E402
L = C.L

v = C.voynich()
first_lines = set()
for t in v:
    if t.get("pi"):
        first_lines.add(t["ln"])
out = {}
variants = {
    "all_words": lambda t: True,
    "no_paragraph_initial_word": lambda t: not t.get("pi"),
    "no_paragraph_first_line": lambda t: t["ln"] not in first_lines,
}
for vn, keep in variants.items():
    fn = (lambda keep: lambda t: C.tier_voynich(t) if keep(t) else 0)(keep)
    out[vn] = {}
    for s in ("herbal", "pharmaceutical", "stars", "biological", "recipe_like"):
        sc = (lambda t: t["se"] in C.RECIPE_SECTIONS) if s == "recipe_like" else (lambda t, s=s: t["se"] == s)
        r = C.p2(v, fn, scope=sc, n_perm=2000)
        out[vn][s] = {k: r.get(k) for k in ("n_lines", "desc", "asc", "S", "z", "p_one_sided")}
        print(vn, s, out[vn][s], flush=True)
C.dump("p2_exploratory.json", out)
