"""Wellcome Collection catalogue API -> raw works cache (open IIIF)."""
import sys, json, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
B = "https://api.wellcomecollection.org/catalogue/v2/works"
OUT = liblib.BASE / "data_library/_cache/uk_wellcome.json"
INC = "identifiers,items,production,languages,genres,notes,subjects,contributors"
def pages(p):
    url = B + "?" + urllib.parse.urlencode({**p, "pageSize": 100, "include": INC})
    while url:
        try: d = liblib.get_json(url)
        except Exception as e: print("ERR", p, e); return
        yield d
        url = d.get("nextPage")
seen = {}
qs = ["14th century", "15th century", "fourteenth century", "fifteenth century", "medieval", "Latin manuscript", "Middle English", "vellum", "almanac", "calendar",
      "astrological", "astrology", "recipes", "herbal", "uroscopy", "bloodletting", "phlebotomy", "tables", "computus", "treatise", "Hippocrates", "Gilbertus", "Sloane", "account",
      "charter", "Arabic", "Hebrew", "Persian", "Ethiopic", "Syriac", "Greek", "German", "French", "Italian", "Dutch", "Welsh", "Gaelic", "Old Norse", "Icelandic", "Swedish",
      "zodiac", "planets", "Western Manuscripts", "MS.", "A.D. 14", "A.D. 13", "A.D. 15", "1400", "1450", "1350", "1375", "1425"]
for q in qs:
    for p in ({"query": q, "workType": "h"},):
        for d in pages(p):
            for r in d["results"]: seen[r["id"]] = r
            print(q, d.get("totalResults"), len(seen), flush=True)
OUT.write_text(json.dumps(list(seen.values())))
