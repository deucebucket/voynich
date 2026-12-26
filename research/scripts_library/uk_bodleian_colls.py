"""Bodleian: list IIIF collections (from /collections/ page) and their manifest labels."""
import sys, re, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache"
html = liblib.get("https://digital.bodleian.ox.ac.uk/collections/")
slugs = sorted(set(re.findall(r'href="/collections/([a-z0-9-]+)/"', html)))
print(len(slugs))
out = {}
for s in slugs:
    try:
        d = liblib.get_json(f"https://iiif.bodleian.ox.ac.uk/iiif/collection/{s}")
        out[s] = [(m["@id"], m.get("label")) for m in d.get("manifests", [])]
        print(s, len(out[s]))
    except Exception as e:
        print(s, "ERR", e)
(C / "uk_bodleian_colls.json").write_text(json.dumps(out))
