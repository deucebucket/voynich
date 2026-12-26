"""Wikidata SPARQL (official endpoint, CC0): manuscripts with inception 1350-1450, collection, inventory no., IIIF manifest (P6108), genre.
Writes data_library/finding_aids/wikidata_mss_1350_1450.csv (one row per item)."""
import json, csv, pathlib, subprocess, sys
BASE = pathlib.Path(__file__).resolve().parent.parent
q = open(sys.argv[1]).read()
out = subprocess.run(["curl", "-s", "-m", "170", "-A", "library-research-fetch/1.0 (research; polite)", "-G", "https://query.wikidata.org/sparql", "--data-urlencode", "query=" + q, "-H", "Accept: application/sparql-results+json"], capture_output=True).stdout
b = json.loads(out)["results"]["bindings"]
items = {}
for r in b:
    qid = r["item"]["value"].rsplit("/", 1)[1]
    it = items.setdefault(qid, dict(qid=qid, label=r["itemLabel"]["value"], inception=set(), collection=set(), inventory=set(), manifest=set(), genre=set()))
    it["inception"].add(r["inc"]["value"][:10])
    for k, f in (("collection", "collLabel"), ("inventory", "inv"), ("manifest", "manifest"), ("genre", "genreLabel")):
        if f in r: it[k].add(r[f]["value"])
with open(BASE / "data_library/finding_aids/wikidata_mss_1350_1450.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["qid", "label", "inception", "collection", "inventory", "manifest", "genre"]); w.writeheader()
    for it in items.values(): w.writerow({k: (" | ".join(sorted(v)) if isinstance(v, set) else v) for k, v in it.items()})
print(len(b), "bindings", len(items), "items")
