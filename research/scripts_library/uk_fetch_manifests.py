"""Store small (<300 KB) IIIF manifests for uk rows (Wellcome, V&A, Luna/Rylands, Edinburgh). Resumable; skips oversize."""
import sys, csv, json, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
M = liblib.BASE / "data_library/manifests"; M.mkdir(parents=True, exist_ok=True)
SKIP = M.parent / "_cache/uk_manifest_skip.json"
skip = set(json.loads(SKIP.read_text())) if SKIP.exists() else set()
HOSTS = ("iiif.wellcomecollection.org", "iiif.vam.ac.uk", "luna.manchester.ac.uk", "images.is.ed.ac.uk")
for r in csv.DictReader(open(liblib.BASE / "data_library/_parts/uk.csv")):
    u = r["iiif_manifest"]
    if not u or urllib.parse.urlparse(u).netloc not in HOSTS: continue
    f = M / f"{r['id']}.json"
    if f.exists() or r["id"] in skip: continue
    try: txt = liblib.get(u, accept="application/json", timeout=90)
    except Exception as e:
        print("ERR", r["id"], e); skip.add(r["id"]); continue
    if len(txt.encode()) > 300_000:
        skip.add(r["id"]); print("big", r["id"], len(txt)); continue
    try: json.loads(txt)
    except Exception: skip.add(r["id"]); continue
    f.write_text(txt)
    SKIP.write_text(json.dumps(sorted(skip)))
SKIP.write_text(json.dumps(sorted(skip)))
