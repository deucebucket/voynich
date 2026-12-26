"""us group: Library of Congress collection listing JSON (/collections/<slug>/?fo=json; /search is disallowed by robots so unused).
Crawl-delay 5 s honoured. Cache: data_library/_cache/us_loc.jsonl"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
liblib.MIN_GAP = 5.2
OUT = liblib.BASE / "data_library/_cache/us_loc.jsonl"
COLL = ["law-library-medieval-and-renaissance-manuscript-books-to-1600", "hebraic-manuscripts", "hebrew-incunabula-and-sixteenth-century-books", "tenth-to-sixteenth-century-liturgical-chants"]
with open(OUT, "w") as f:
    for c in COLL:
        p = 1
        while True:
            try:
                d = liblib.get_json(f"https://www.loc.gov/collections/{c}/?fo=json&c=100&sp={p}")
            except Exception as e:
                print(c, p, "ERR", e); break
            for r in d.get("results", []):
                r["_coll"] = c
                f.write(json.dumps(r) + "\n")
            print(c, p, d["pagination"].get("total"), len(d.get("results", [])), flush=True)
            if not d["pagination"].get("next"):
                break
            p += 1
