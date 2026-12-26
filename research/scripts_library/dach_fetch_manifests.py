"""Store small (<300 KB) IIIF manifests for catalogued dach rows under data_library/manifests/<id>.json. Resumable."""
import sys, csv, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
M = liblib.BASE / "data_library/manifests"; M.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(liblib.BASE / "data_library/_parts/dach.csv", encoding="utf-8")))
lim = int(sys.argv[1]) if len(sys.argv) > 1 else 10**9
n = 0
for r in rows:
    u = r["iiif_manifest"]
    if not u or not (set(r["needs"].split(",")) - {"d_rum"}): continue   # priority rows only (anything beyond d_rum)
    f = M / (r["id"] + ".json")
    if f.exists(): continue
    if n >= lim: break
    try: t = liblib.get(u, accept="application/json", timeout=90)
    except Exception as e: print("ERR", r["id"], e, flush=True); continue
    n += 1
    if len(t.encode()) > 300_000: print("too big", r["id"], len(t)); (M / (r["id"] + ".skip")).write_text(str(len(t))); continue
    f.write_text(t)
    if n % 50 == 0: print(n, flush=True)
