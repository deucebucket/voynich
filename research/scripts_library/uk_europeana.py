"""Europeana (public demo key api2demo, used sparingly) -> raw records 1350-1450 for UK/Nordic countries."""
import sys, json, urllib.parse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
OUT = liblib.BASE / "data_library/_cache/uk_europeana.json"
res = {}
for country in ["united kingdom", "sweden", "finland", "denmark", "norway", "ireland", "iceland"]:
    for query in ["*"]:
        cursor = "*"; n = 0
        while cursor and n < 6:
            q = [("wskey", "api2demo"), ("query", query), ("rows", "100"), ("profile", "standard"), ("cursor", cursor),
                 ("qf", "YEAR:[1350 TO 1450]"), ("qf", f'COUNTRY:"{country}"'), ("reusability", "open")]
            try: d = liblib.get_json("https://api.europeana.eu/record/v2/search.json?" + urllib.parse.urlencode(q))
            except Exception as e: print("ERR", country, e); break
            for i in d.get("items", []): res[i["id"]] = i
            print(country, d.get("totalResults"), len(res), flush=True)
            cursor = d.get("nextCursor"); n += 1
            if not d.get("items"): break
OUT.write_text(json.dumps(list(res.values())))
