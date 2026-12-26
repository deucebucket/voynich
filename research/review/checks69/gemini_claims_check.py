#!/usr/bin/env python3
"""Review 69-79: check the corpus-level claims of docs/review/gemini_audit_2026-11-21.html
against corpus 10b.  Read-only; prints to stdout.  Run: python3 review/checks69/gemini_claims_check.py"""
import json, pathlib, collections
BASE = pathlib.Path(__file__).resolve().parent.parent.parent
d = json.load(open(BASE / "data10" / "corpora10b.json"))["corpora"]
C = collections.Counter
for view in ("voynich_all", "voynich_running"):
    v = d[view]["tokens"]
    print("==", view, len(v), "tokens")
    pages = {}
    for t in v:
        pages.setdefault(t["pg"], (t["se"], t["cu"], t["hd"]))
    print(" pages", len(pages))
    print(" hand x currier (pages):", sorted(C((h, c) for s, c, h in pages.values()).items(), key=str))
    print(" hand x section (pages):")
    hs = C((h, s) for s, c, h in pages.values())
    for k in sorted(hs, key=str): print("   ", k, hs[k])
    print(" section pages:", sorted(C(s for s, c, h in pages.values()).items(), key=str))
    print(" section tokens:", sorted(C(t["se"] for t in v).items(), key=str))
    print(" section x currier pages:", sorted(C((s, c) for s, c, h in pages.values()).items(), key=str))
v = d["voynich_all"]["tokens"]
tot = C(); ini = C(); fin = C()
for t in v:
    u = t["u"]
    for i, g in enumerate(u):
        tot[g] += 1
        if i == 0: ini[g] += 1
        if i == len(u) - 1: fin[g] += 1
print("glyph tokens", sum(tot.values()), "units", len(tot))
for g in ["qo", "q", "dch", "sh", "ch"]:
    print(f"  {g}: n {tot[g]} initial {ini[g]/max(tot[g],1):.3f}")
for g in ["n", "m", "g", "y", "r"]:
    print(f"  {g}: n {tot[g]} final {fin[g]/max(tot[g],1):.3f}")
wc = C((t["w"], t["cu"]) for t in v)
for w in ["chedy", "qokeedy", "shedy"]:
    print(" ", w, "A", wc[(w, "A")], "B", wc[(w, "B")], "None", wc[(w, None)])
