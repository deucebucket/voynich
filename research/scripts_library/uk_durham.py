"""Durham University IIIF (trifle): recurse selected manuscript collections, cache manifest metadata. Resumable."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache"
LIST = C / "uk_durham_list.json"; META = C / "uk_durham_meta.jsonl"
ROOTS = {"Cathedral Library manuscript books": "t2c7m01bk68j", "Hunter": "t2c8623hx722", "Cosin manuscripts": "t1c08612n52t",
         "Additional Manuscripts": "t1c6108vb245", "Old University Manuscripts": "t2cj9602060q"}
B = "https://iiif.durham.ac.uk/manifests/trifle/collection/32150/"
def walk(url, trail, out, depth=0):
    if depth > 4: return
    d = liblib.get_json(url)
    for m in d.get("manifests", []): out.append((m["@id"], m.get("label"), " / ".join(trail)))
    for c in d.get("collections", []):
        walk(c["@id"], trail + [c.get("label", "")], out, depth + 1)
if not LIST.exists():
    out = []
    for n, u in ROOTS.items():
        k = len(out)
        try: walk(B + u, [n], out)
        except Exception as e: print("ERR", n, e)
        print(n, len(out) - k, flush=True)
    LIST.write_text(json.dumps(out))
lst = json.loads(LIST.read_text())
done = set()
if META.exists():
    for l in META.open(): done.add(json.loads(l)["id"])
mx = int(sys.argv[1]) if len(sys.argv) > 1 else 10**9
n = 0
with META.open("a") as f:
    for mid, label, trail in lst:
        if mid in done: continue
        if n >= mx: break
        try: d = liblib.get_json(mid, timeout=90)
        except Exception as e: print("ERR", mid, e); continue
        md = {}
        for m in d.get("metadata", []):
            v = m.get("value")
            if isinstance(v, list): v = " | ".join(str(x.get("@value", x)) if isinstance(x, dict) else str(x) for x in v)
            md[m.get("label")] = re.sub(r"<[^>]+>", "", str(v))[:500]
        f.write(json.dumps({"id": mid, "label": label, "trail": trail, "description": d.get("description"), "md": md, "license": d.get("license"),
                            "attribution": d.get("attribution"), "pages": len(d.get("sequences", [{}])[0].get("canvases", [])), "related": d.get("related")}) + "\n"); f.flush()
        n += 1
        if n % 50 == 0: print(n, flush=True)
