# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Validate data26/prior_research_by_page.json: vocab, citations, page ids."""
import json, pathlib, sys, collections
B = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(B / "data26/prior_research_by_page.json"))
pages = {json.loads(l)["page_id"] for l in open(B / "data/eva_words.jsonl")} | {"f85v+86r"}
bad = []
for e in d["entries"]:
    if e["status"] not in d["status_vocab"]: bad.append((e["id"], "status"))
    if not (e["source_url"] or e["source_local"] or e["author"] == "owner"): bad.append((e["id"], "no citation"))
    if e["page"] is not None and e["page"] not in pages: bad.append((e["id"], "unknown page " + e["page"]))
    if e["scope"] == "page" and e["page"] is None: bad.append((e["id"], "scope/page"))
    if not e.get("claim"): bad.append((e["id"], "empty claim"))
ids = [e["id"] for e in d["entries"]]
assert len(ids) == len(set(ids))
print(len(ids), "entries;", "problems:", bad or "none")
print(collections.Counter(e["scope"] for e in d["entries"]), "no workshop_page:", sum(1 for e in d["entries"] if e["page"] and not e["workshop_page"]))
sys.exit(1 if bad else 0)
