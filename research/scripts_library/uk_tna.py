"""TNA Discovery API (open, no key): catalogue records describing merchant's marks / seal designs and accounts 1350-1450 (finding aids)."""
import sys, json, urllib.parse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
OUT = liblib.BASE / "data_library/_cache/uk_tna.json"
res = {}
for q in ["merchant's mark", "merchants mark seal", "seal design merchant", "mark of the merchant", "merchant mark", "customs accounts", "ledger merchant", "account book", "inventory goods chattels", "almanac", "calendar astronomical"]:
    page = 1
    while page <= 4:
        p = {"sps.searchQuery": q, "sps.dateFrom": "1350-01-01", "sps.dateTo": "1450-12-31", "sps.resultsPageSize": 100, "sps.page": page}
        try: d = liblib.get_json("https://discovery.nationalarchives.gov.uk/API/search/records?" + urllib.parse.urlencode(p))
        except Exception as e: print("ERR", q, e); break
        for r in d["records"]: r["_q"] = q; res[r["id"]] = r
        print(q, d.get("count"), page, len(res), flush=True)
        if page * 100 >= d.get("count", 0): break
        page += 1
OUT.write_text(json.dumps(list(res.values())))
