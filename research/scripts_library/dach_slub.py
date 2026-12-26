"""SLUB Dresden (sachsen.digital) OAI-PMH id lists + IIIF v2 manifest metadata cache. Resumable."""
import sys, json, pathlib, re, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache/dach/slub"; C.mkdir(parents=True, exist_ok=True)
# priority order: medieval sets first, the big mixed "manuscripts" set last (6000+ manifests, mostly modern)
SETS = ["projekt-deutschsprachige-mittelalterliche-handschriften", "project-non-german-medieval-manuscripts",
        "15th-century-prints", "project-greek-manuscripts", "project-italian-manuscripts", "manuscripts"]
LIMIT = {"history-of-sciences": 0}
def ids_for(s):
    f = C / f"ids_{s}.json"
    if f.exists(): return json.loads(f.read_text())
    ids = []; url = "https://sachsen.digital/oai?verb=ListRecords&metadataPrefix=oai_dc&set=" + s
    while url:
        t = liblib.get(url)
        ids += re.findall(r"<identifier>oai:de:slub-dresden:db:id-(\d+)</identifier>", t)
        m = re.search(r"<resumptionToken[^>]*>([^<]+)<", t)
        url = "https://sachsen.digital/oai?verb=ListRecords&resumptionToken=" + urllib.parse.quote(m.group(1)) if m else None
    f.write_text(json.dumps(ids)); return ids
allids = {}
for s in SETS:
    if LIMIT.get(s) == 0: continue
    ids = ids_for(s); print(s, len(ids), flush=True)
    for i in ids: allids.setdefault(i, []).append(s)
(C / "idsets.json").write_text(json.dumps(allids))
for n, (i, ss) in enumerate(allids.items()):
    f = C / f"{i}.json"
    if f.exists(): continue
    try: d = liblib.get_json(f"https://iiif.slub-dresden.de/iiif/2/{i}/manifest.json", timeout=90)
    except Exception as e: print("ERR", i, e, flush=True); continue
    out = {"id": i, "sets": ss, "manifest": d.get("@id"), "label": d.get("label"), "metadata": d.get("metadata"),
           "license": d.get("license"), "attribution": d.get("attribution"), "related": d.get("related"),
           "nimg": sum(len(s.get("canvases", [])) for s in d.get("sequences", []))}
    f.write_text(json.dumps(out, ensure_ascii=False))
    if n % 100 == 0: print(n, i, flush=True)
