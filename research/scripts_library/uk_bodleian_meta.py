"""Bodleian IIIF manifests -> small metadata records (cached, resumable). Usage: uk_bodleian_meta.py [maxN]"""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache"
META = C / "uk_bodleian_meta.jsonl"
done = set()
if META.exists():
    for l in META.open():
        done.add(json.loads(l)["id"])
colls = json.load(open(C / "uk_bodleian_colls.json"))
order = ["digby", "ashmole", "selden", "laud", "early-manuscripts-at-oxford", "hamilton", "marshall", "ouseley", "canonici", "douce",
         "western-medieval-manuscripts", "manuscripts-from-german-speaking-lands", "mainz-charterhouse-manuscripts", "medieval-and-renaissance-manuscript-illumination", "incunabula"]
mx = int(sys.argv[1]) if len(sys.argv) > 1 else 10**9
n = 0
seenid = set()
with META.open("a") as out:
    for c in order:
        for mid, label in colls.get(c, []):
            if mid in done or mid in seenid: continue
            seenid.add(mid)
            if n >= mx: sys.exit()
            try: d = liblib.get_json(mid, timeout=90)
            except Exception as e:
                print("ERR", mid, e); continue
            md = {}
            for m in d.get("metadata", []):
                k = m.get("label"); v = m.get("value")
                if isinstance(v, list): v = " | ".join(str(x.get("@value", x)) if isinstance(x, dict) else str(x) for x in v)
                md[k] = re.sub(r"<[^>]+>", "", str(v))[:600]
            rec = {"id": mid, "coll": c, "label": d.get("label"), "description": d.get("description"), "navDate": d.get("navDate"),
                   "md": md, "attribution": re.sub(r"<[^>]+>", "", str(d.get("attribution", ""))), "size": 0,
                   "pages": len(d.get("sequences", [{}])[0].get("canvases", []))}
            out.write(json.dumps(rec) + "\n"); out.flush(); n += 1
            if n % 50 == 0: print(n, c, flush=True)
