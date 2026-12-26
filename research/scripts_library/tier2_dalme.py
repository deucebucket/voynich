"""DALME public API (dalme.org/api/public/sources/) + data.dalme.org transcriptions.
Catalogue all public records; fetch transcriptions (line breaks preserved) for records dated <=1460 (or all with
transcriptions if --all). Polite, resumable via data_library/_cache/dalme/."""
import sys, json, pathlib, re, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache/dalme"; C.mkdir(parents=True, exist_ok=True)
OUT = liblib.BASE / "data_library/texts/dalme_inventories"; OUT.mkdir(parents=True, exist_ok=True)

def listing():
    f = C / "list.json"
    if f.exists(): return json.loads(f.read_text())
    res, p = [], 1
    while True:
        d = liblib.get_json(f"https://dalme.org/api/public/sources/?page={p}")
        res += d["results"]
        print("list page", p, len(res), d["count"], flush=True)
        if not d.get("next"): break
        p = d["next"]
    f.write_text(json.dumps(res)); return res

def year(r):
    m = re.findall(r"\b(1[0-9]{3})\b", (r.get("full_date") or "") + " " + (r.get("date") or ""))
    return int(m[0]) if m else None

def record(rid):
    f = C / f"rec_{rid}.json"
    if f.exists(): return json.loads(f.read_text())
    html = liblib.get(f"https://dalme.org/collections/records/{rid}/")
    m = re.search(r'<script id="source-data" type="application/json">(.*?)</script>', html, re.S)
    d = json.loads(m.group(1)); f.write_text(json.dumps(d)); return d

def transcript(tid):
    f = C / f"tr_{tid}.json"
    if f.exists(): return json.loads(f.read_text())
    d = liblib.get_json(f"https://data.dalme.org/transcriptions/{tid}/?format=json")
    f.write_text(json.dumps(d)); return d

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "both"   # records | trans | both
    allrecs = listing()
    sel = [r for r in allrecs if r.get("has_transcriptions") and (year(r) is None or year(r) <= 1460)]
    print("records", len(allrecs), "selected", len(sel), mode, flush=True)
    if mode in ("records", "both"):
        for i, r in enumerate(sel):
            try: record(r["id"])
            except liblib.Blocked as e: print("BLOCKED", e); break
            except Exception as e: print("ERR", r["id"], e)
            if i % 50 == 0: print("rec", i, len(sel), flush=True)
    if mode in ("trans", "both"):
        import time as _t, os
        while True:
            todo = 0
            for r in (reversed(sel) if os.environ.get("REV") else sel):
                f = C / f"rec_{r['id']}.json"
                if not f.exists(): todo += 1; continue
                for fo in json.loads(f.read_text()).get("folios", []):
                    t = fo.get("transcriptionId")
                    if t and not (C / f"tr_{t}.json").exists():
                        try: transcript(t)
                        except liblib.Blocked as e: print("BLOCKED", e); sys.exit(1)
                        except Exception as e: print("ERR", t, e)
            print("trans pass done; records not yet cached:", todo, flush=True)
            if todo == 0 or mode == "both": break
            _t.sleep(60)
