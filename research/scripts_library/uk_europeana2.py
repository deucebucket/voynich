"""Europeana targeted queries (seals, merchant, ledgers, almanacs...) 1350-1450; demo key, ~25 calls."""
import sys, json, urllib.parse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
OUT = liblib.BASE / "data_library/_cache/uk_europeana2.json"
res = {}
def run(query, extra=(), pages=2, tag=""):
    cursor = "*"; n = 0
    while cursor and n < pages:
        q = [("wskey", "api2demo"), ("query", query), ("rows", "100"), ("profile", "standard"), ("cursor", cursor),
             ("qf", "YEAR:[1350 TO 1450]"), ("reusability", "open")] + list(extra)
        try: d = liblib.get_json("https://api.europeana.eu/record/v2/search.json?" + urllib.parse.urlencode(q))
        except Exception as e: print("ERR", query, e); return
        for i in d.get("items", []):
            i["_q"] = query; res[i["id"]] = i
        print(tag, query, d.get("totalResults"), len(res), flush=True)
        cursor = d.get("nextCursor"); n += 1
        if not d.get("items"): break
PAS = [("qf", 'DATA_PROVIDER:"The Portable Antiquities Scheme"')]
for t in ["seal matrix", "seal", "signet", "merchant", "mark", "ring", "mount"]:
    run(t, PAS, 2, "PAS")
UK = [("qf", 'COUNTRY:"united kingdom"')]
for t in ["manuscript", "almanac", "calendar", "astronomical", "astrology", "herbal", "recipe", "medical", "account", "charter", "deed", "seal", "table", "psalter", "book of hours", "vellum", "folio"]:
    run(t, UK + [("qf", "-DATA_PROVIDER:\"The Portable Antiquities Scheme\"")], 1, "UK")
for t in ["almanac", "calendar", "astronomi", "kalender", "handskrift", "manuscript", "account", "seal", "sigill", "fragment", "pergament", "medicin", "recept"]:
    run(t, [("qf", "COUNTRY:(sweden OR denmark OR finland OR norway OR iceland)")], 1, "NORD")
OUT.write_text(json.dumps(list(res.values())))
