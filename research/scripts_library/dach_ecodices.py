"""e-codices (IIIF v2) harvester: collection tree -> per-manuscript metadata cache.
Stores trimmed metadata (not the 150 KB manifest) in data_library/_cache/dach/ecodices/.
Resumable. Run: python3 scripts_library/dach_ecodices.py"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache/dach/ecodices"
C.mkdir(parents=True, exist_ok=True)
root = liblib.get_json("https://www.e-codices.unifr.ch/metadata/iiif/collection.json")
ids = []
for col in root["collections"]:
    cid = col["@id"].replace("e-codices.ch", "www.e-codices.unifr.ch")
    f = C / ("col_" + cid.rsplit("/", 1)[1])
    if f.exists():
        c = json.loads(f.read_text())
    else:
        c = liblib.get_json(cid); f.write_text(json.dumps(c))
    for m in c.get("manifests", []):
        ids.append(m["@id"])
print(len(ids), "manifests", flush=True)
for i, u in enumerate(ids):
    key = u.split("/iiif/")[1].split("/")[0]
    f = C / (key + ".json")
    if f.exists(): continue
    try:
        d = liblib.get_json(u.replace("e-codices.ch", "www.e-codices.unifr.ch"), timeout=90)
    except Exception as e:
        print("ERR", key, e, flush=True); continue
    out = {"id": key, "manifest": u, "label": d.get("label"), "metadata": d.get("metadata"),
           "description": d.get("description"), "license": d.get("license"),
           "related": d.get("related"), "nimg": sum(len(s.get("canvases", [])) for s in d.get("sequences", []))}
    f.write_text(json.dumps(out, ensure_ascii=False))
    if i % 100 == 0: print(i, key, flush=True)
