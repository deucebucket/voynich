"""us group: NLM Digital Collections (public Blacklight JSON) items with start year 1200-1560.
Step 1 lists all; step 2 fetches per-item JSON for manuscripts and keyword-matched printed books."""
import json, sys, pathlib, re, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library" / "_cache"
LST = C / "us_nlm_list.jsonl"; DET = C / "us_nlm_items.jsonl"
KW = re.compile(r"astrolog|astronom|calendar|kalend|almanac|zodiac|ephemer|sphaera|sphere|computus|bloodlett|phlebotom|herbal|herbarium|regimen|urine|uroscop|recipe|leechbook|medic|aphorism|practica|canon|secret|cirurg|surger|anatom|fasciculus|compost|prognostic|planet|ysagog|isagog|tabul|tables", re.I)
if not LST.exists():
    out = []
    page = 1
    while True:
        u = "https://collections.nlm.nih.gov/catalog.json?" + urllib.parse.urlencode(
            {"q": "", "per_page": 100, "page": page, "range[drepX.yearStartInt][begin]": 1200, "range[drepX.yearStartInt][end]": 1560})
        d = liblib.get_json(u)
        for x in d["data"]:
            out.append({"id": x["id"], "title": x["attributes"]["title"]})
        print("list", page, len(out), flush=True)
        if not d["meta"]["pages"].get("next_page"):
            break
        page += 1
    LST.write_text("\n".join(json.dumps(o) for o in out))
items = [json.loads(l) for l in open(LST)]
done = set()
if DET.exists():
    done = {json.loads(l)["id"] for l in open(DET)}
with open(DET, "a") as f:
    for it in items:
        if it["id"] in done:
            continue
        # fetch all manuscripts: unknown from list, so fetch if keyword or short -> fetch all (1216 reqs max)
        try:
            r = liblib.get_json("https://collections.nlm.nih.gov/catalog/" + urllib.parse.quote(it["id"], safe=":") + ".json")
            a = r["data"]["attributes"]
            rec = {"id": it["id"], "title": it["title"], "attrs": {k: (v["attributes"]["value"] if isinstance(v, dict) and "attributes" in v else v) for k, v in a.items()}}
        except Exception as e:
            rec = {"id": it["id"], "title": it["title"], "error": repr(e)[:100]}
        f.write(json.dumps(rec) + "\n"); f.flush()
