"""print group: fetch IA item metadata for selected ids (cached, polite) and IIIF manifests for priority ids (<300 KB)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib, print_select, print_scholarly
CACHE = pathlib.Path(sys.argv[1]); MAN = liblib.BASE / "data_library/manifests"
(CACHE / "meta").mkdir(parents=True, exist_ok=True); MAN.mkdir(parents=True, exist_ok=True)
pr, ms = print_select.select()
ids = [i for _, i, _, _ in pr] + [i for _, i, _, _ in ms] + list(print_scholarly.SCHOLARLY)
KEEP = ["identifier","title","creator","date","language","publisher","licenseurl","rights","possible-copyright-status","oclc-id","lccn","imagecount","collection","description","subject","call_number","source","scanningcenter","sponsor","contributor","ocr","mediatype"]
for n, i in enumerate(ids):
    p = CACHE / "meta" / (i.replace("/", "_") + ".json")
    if p.exists(): continue
    try:
        d = liblib.get_json("https://archive.org/metadata/" + i, timeout=25, retries=1)
        m = d.get("metadata", {}); out = {k: m.get(k) for k in KEEP}
        out["files_djvutxt"] = [f["name"] for f in d.get("files", []) if f["name"].endswith("_djvu.txt")][:1]
        out["item_size"] = d.get("item_size"); out["server"] = d.get("server")
    except Exception as e:
        out = {"error": str(e)}
    p.write_text(json.dumps(out))
    if n % 25 == 0: print(n, len(ids), flush=True)
# manifests: incunabula (<=1500) printed, plus scholarly
want = [i for y, i, _, _ in pr if y <= 1500] + list(print_scholarly.SCHOLARLY)
for k, i in enumerate(want):
    p = MAN / f"print-ia-{i.replace('/', '_')}.json"
    if p.exists(): continue
    try:
        txt = liblib.get("https://iiif.archive.org/iiif/" + i + "/manifest.json", accept="application/json", timeout=25, retries=1)
        if len(txt.encode()) < 300_000:
            p.write_text(txt)
        else:
            (CACHE / "meta" / (i + ".bigmanifest")).write_text(str(len(txt)))
    except Exception as e:
        (CACHE / "meta" / (i + ".manerr")).write_text(str(e))
    if k % 25 == 0: print("man", k, len(want), flush=True)
print("done")
