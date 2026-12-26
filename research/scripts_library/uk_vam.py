"""V&A collections API v2: seals / seal matrices / merchant marks / manuscripts, 1300-1500."""
import sys, json, urllib.parse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
OUT = liblib.BASE / "data_library/_cache/uk_vam.json"
res = {}
for q in ["seal matrix", "seal", "merchant's mark", "merchant mark", "signet", "brass rubbing", "manuscript", "almanac", "calendar", "astrolabe", "book of hours", "charter", "ledger"]:
    page = 1
    while page <= 4:
        p = {"q": q, "year_made_from": 1300, "year_made_to": 1500, "page_size": 100, "page": page}
        try: d = liblib.get_json("https://api.vam.ac.uk/v2/objects/search?" + urllib.parse.urlencode(p))
        except Exception as e: print("ERR", q, e); break
        for r in d["records"]: r["_q"] = q; res[r["systemNumber"]] = r
        print(q, d["info"]["record_count"], len(res), flush=True)
        if page >= d["info"]["pages"]: break
        page += 1
OUT.write_text(json.dumps(list(res.values())))
