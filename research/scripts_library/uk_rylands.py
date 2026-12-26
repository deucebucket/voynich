"""John Rylands (University of Manchester) Luna open search JSON -> medieval collection records."""
import sys, json, urllib.parse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
OUT = liblib.BASE / "data_library/_cache/uk_rylands.json"
res = {}
for lc, q in [("", "almanac"), ("", "astronomical tables"), ("Man4MedievalVC~4~4", "calendar"), ("Man4MedievalVC~4~4", "14th century"), ("Man4MedievalVC~4~4", "15th century"), ("Man4MedievalVC~4~4", "medical"), ("Man4MedievalVC~4~4", "account"), ("Man4MedievalVC~4~4", "astrolog"), ("Man4MedievalVC~4~4", "recipe"), ("Man4MedievalVC~4~4", "herbal"), ("Man4MedievalVC~4~4", "Middle English"), ("Man4MedievalVC~4~4", "tables")]:
    os_ = 0
    while True:
        p = {"q": q, "pgs": 10, "os": os_}
        if lc: p["lc"] = lc
        try: d = liblib.get_json("https://luna.manchester.ac.uk/luna/servlet/as/search?" + urllib.parse.urlencode(p), timeout=90)
        except Exception as e: print("ERR", e); break
        for r in d["results"]:
            r["_q"] = q; r["_lc"] = lc; res[r["id"]] = r
        print(lc, q, d["totalResults"], os_, len(res), flush=True)
        os_ += 10
        if os_ >= int(d["totalResults"]) or os_ >= 1200 or not d["results"]: break
        if os_ % 100 == 0: OUT.write_text(json.dumps(list(res.values())))
OUT.write_text(json.dumps(list(res.values())))
