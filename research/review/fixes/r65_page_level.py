#!/usr/bin/env python3
"""Review spot-check for round 65 T3: o-initial share of the nine rosette rings vs other rings, with PAGES (not rings)
as the unit. Usage: python3 r65_page_level.py <repo_root>   (reads data/eva_words.jsonl; writes nothing)"""
import json, sys, collections
root = sys.argv[1]
RC = {2, 20, 35, 47, 62, 87, 94, 122, 133}
rings = collections.OrderedDict()
for l in open(f"{root}/data/eva_words.jsonl"):
    d = json.loads(l)
    if d["line_type"] == "circle": rings.setdefault((d["page_id"], d["line_id"]), []).append(d["word"])
osh = lambda rs: sum(w.startswith("o") for r in rs for w in r) / sum(len(r) for r in rs)
R = [ws for (pg, lid), ws in rings.items() if pg == "fRos" and int(lid.split(":")[1]) in RC]
pages = collections.defaultdict(list)
for (pg, lid), ws in rings.items():
    if pg != "fRos" and len(ws) >= 5: pages[pg].append(ws)
r = osh(R); per = {p: (round(osh(v), 3), len(v), sum(map(len, v))) for p, v in pages.items()}
ge = [p for p, v in per.items() if v[0] >= r]
print("rosette o-share", round(r, 3), "words", sum(map(len, R)), "| other rings", sum(len(v) for v in pages.values()), "on", len(pages), "pages, pooled", round(osh([w for v in pages.values() for w in v]), 3))
print("pages with o-share >= rosette page:", ge, "-> page-level rank p =", round((1 + len(ge)) / (1 + len(pages)), 3))
print(sorted(per.items(), key=lambda kv: -kv[1][0])[:8])
