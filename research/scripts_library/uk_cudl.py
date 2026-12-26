"""Cambridge Digital Library IIIF: collection listings (open /iiif/collection/<id>) + manifest metadata, cached/resumable."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache"
META = C / "uk_cudl_meta.jsonl"
done = set()
if META.exists():
    for l in META.open(): done.add(json.loads(l)["id"])
ids = {}
for coll in ["medievalmedicalrecipes", "medieval", "astronomy", "science", "medicine", "scientificmanuscripts", "englishmanuscripts"]:
    try: d = liblib.get_json(f"https://cudl.lib.cam.ac.uk/iiif/collection/{coll}")
    except Exception as e: print("coll", coll, "ERR", e); continue
    for m in d.get("manifests", []):
        ids.setdefault(m["@id"], []).append(coll)
    print(coll, len(d.get("manifests", [])), flush=True)
mx = int(sys.argv[1]) if len(sys.argv) > 1 else 10**9
n = 0
with META.open("a") as f:
    for mid, colls in ids.items():
        if mid in done: continue
        if n >= mx: break
        try: d = liblib.get_json(mid.replace("http://", "https://"), timeout=120)
        except Exception as e: print("ERR", mid, e); continue
        md = {}
        for m in d.get("metadata", []):
            v = m.get("value")
            if isinstance(v, list): v = " | ".join(str(x.get("@value", x)) if isinstance(x, dict) else str(x) for x in v)
            md[m.get("label")] = re.sub(r"<[^>]+>", "", str(v)).strip()[:400]
        f.write(json.dumps({"id": mid, "colls": colls, "label": d.get("label"), "md": md, "attribution": re.sub(r"<[^>]+>", "", d.get("attribution") or "")[:400],
                            "pages": len(d.get("sequences", [{}])[0].get("canvases", []))}) + "\n"); f.flush()
        n += 1
        if n % 25 == 0: print(n, flush=True)
