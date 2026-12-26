"""print group: HathiTrust Bib API (volumes/brief) lookups by OCLC/LCCN for the scholarly reference works. Web UI/Data API are challenged; this endpoint is not."""
import sys, json, pathlib, ast
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib, print_scholarly
CACHE = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
res = {}
def ids(v):
    if not v: return []
    if isinstance(v, str):
        try: v = ast.literal_eval(v) if v.startswith("[") else [v]
        except Exception: v = [v]
    return [str(x).strip() for x in v][:2]
for i in print_scholarly.SCHOLARLY:
    p = CACHE / "meta" / (i + ".json")
    if not p.exists(): continue
    m = json.loads(p.read_text())
    got = None
    for typ, key in (("oclc", "oclc-id"), ("lccn", "lccn")):
        for v in ids(m.get(key)):
            try:
                d = liblib.get_json(f"https://catalog.hathitrust.org/api/volumes/brief/{typ}/{v.replace(' ', '')}.json", timeout=30, retries=1)
            except Exception as e:
                got = {"query": f"{typ}/{v}", "error": str(e)}; break
            got = {"query": f"{typ}/{v}", "records": {k: {"recordURL": r.get("recordURL"), "titles": r.get("titles"), "publishDates": r.get("publishDates")} for k, r in d.get("records", {}).items()},
                   "items": [{"htid": it.get("htid"), "rights": it.get("usRightsString"), "orig": it.get("orig"), "enumcron": it.get("enumcron")} for it in d.get("items", [])]}
            if got["items"]: break
        if got and got.get("items"): break
    res[i] = got
    print(i, (got or {}).get("query"), len((got or {}).get("items", [])), flush=True)
OUT.write_text(json.dumps(res, indent=1))
