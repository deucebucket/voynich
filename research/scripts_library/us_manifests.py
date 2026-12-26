"""us group: verify (and store when < 300 KB) IIIF manifests for the highest-priority us.csv rows.
Reads data_library/_parts/us.csv, writes data_library/manifests/<id>.json and data_library/_cache/us_manifest_check.jsonl."""
import csv, json, sys, pathlib, urllib.parse, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
P = liblib.BASE / "data_library"
CHK = P / "_cache" / "us_manifest_check.jsonl"
MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 300
rows = list(csv.DictReader(open(P / "_parts" / "us.csv", encoding="utf-8")))
done = {}
if CHK.exists():
    for l in open(CHK):
        d = json.loads(l); done[d["id"]] = d


def prio(r):
    nd = set(r["needs"].split(","))
    s = 0
    s += 4 * ("b_jupiter" in nd) + 3 * ("a_numeral4" in nd) + 2 * ("c_merchant" in nd) + ("t2_herbal" in nd or "t2_recipe" in nd or "t2_table" in nd)
    s += 2 if r["period"] == "pre1450" else 0
    s += 2 if "Dated" in r["date_basis"] else 0
    return -s


cand = [r for r in rows if r["iiif_manifest"].startswith("http") and r["period"] in ("pre1450",)]
cand.sort(key=prio)
# spread over hosts: keep order but cap per host
per = collections.Counter(); sel = []
for r in cand:
    h = urllib.parse.urlparse(r["iiif_manifest"]).netloc
    if per[h] >= 120:
        continue
    per[h] += 1; sel.append(r)
    if len(sel) >= MAX:
        break
(P / "manifests").mkdir(exist_ok=True)
with open(CHK, "a") as f:
    for r in sel:
        if r["id"] in done:
            continue
        u = r["iiif_manifest"].split()[0]
        d = {"id": r["id"], "url": u}
        try:
            try:
                raw = liblib.get(u, accept="application/json", timeout=45, retries=1)
            except Exception as e1:
                if "406" not in repr(e1):
                    raise
                raw = liblib.get(u, timeout=45, retries=1)
            j = json.loads(raw)
            ctx = json.dumps(j.get("@context", ""))
            d["ok"] = True
            d["version"] = "v3" if "presentation/3" in ctx else ("v2" if "presentation/2" in ctx else "unknown")
            d["size"] = len(raw)
            lic = j.get("license") or j.get("rights") or ""
            d["license"] = lic if isinstance(lic, str) else json.dumps(lic)[:120]
            att = j.get("attribution") or j.get("requiredStatement") or ""
            d["attribution"] = (att if isinstance(att, str) else json.dumps(att))[:200]
            seqs = j.get("sequences")
            d["canvases"] = len(seqs[0]["canvases"]) if seqs else len(j.get("items", []))
            if len(raw) < 300_000:
                (P / "manifests" / (r["id"] + ".json")).write_text(raw, encoding="utf-8")
                d["stored"] = True
        except liblib.Blocked as e:
            d["ok"] = False; d["err"] = "blocked: " + str(e)[:80]
        except Exception as e:
            d["ok"] = False; d["err"] = repr(e)[:100]
        f.write(json.dumps(d) + "\n"); f.flush()
        print(r["id"], d.get("ok"), d.get("version"), d.get("size"), d.get("err", ""), flush=True)
