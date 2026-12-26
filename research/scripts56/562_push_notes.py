"""Round 56: pin one workshop note per catalogued object (agent API, 127.0.0.1:8461, bearer var/workshop-sync.token).

Idempotent: ids of created notes are kept in data56/objects/workshop_notes.json and never re-posted.
The note region is the object's box (rect) on the page image the workshop serves (its sha256 from the API).
  python3 scripts56/562_push_notes.py [--dry-run]
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import require  # noqa: E402  (portability: no hard-coded paths)
import sys, json, pathlib, urllib.request, urllib.error

BASE = pathlib.Path(__file__).resolve().parent.parent
API = require("workshop_url")
OUT = BASE / "data56" / "objects"
LOG = OUT / "workshop_notes.json"


def call(method, path, token, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read() or b"null")


def main():
    dry = "--dry-run" in sys.argv
    token = (BASE / "var" / "workshop-sync.token").read_text().strip()
    idx = json.load(open(OUT / "index.json"))
    done = json.load(open(LOG)) if LOG.exists() else {}
    sha = {}
    n_new = 0
    for e in idx["entries"]:
        if e["id"] in done:
            continue
        if e["page"] not in sha:
            sha[e["page"]] = call("GET", f"/api/manuscripts/voynich/pages/{e['page']}", token)["image"]["sha256"]
        x0, y0, x1, y1 = e["bbox"]
        parts = [p for p in e["mark_parts"] if p != "none"]
        body = (f"[drawn object {e['id']}] {e['type'].replace('_', ' ')}: {e.get('subtype', '')}. {e.get('description', '').rstrip('.')}."
                f" Holder: {e.get('holder')}, hand ({'viewer side'}): {e.get('hand')}. Colour: {', '.join(e.get('colour') or [])}."
                f" Mark-part tags (round 41 vocabulary, by eye, no meaning): {', '.join(parts) or 'none'}. Round 56, data56/objects.")
        tags = ["drawn object", e["type"].replace("_", " "), str(e.get("subtype", ""))[:40]] + [f"part: {p}" for p in parts]
        note = {"kind": "note", "body": body, "tags": [t for t in tags if t],
                "region": {"image": sha[e["page"]], "shape": {"type": "rect", "x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}}}
        if dry:
            print(e["id"], json.dumps(note)[:200]); continue
        try:
            r = call("POST", f"/api/manuscripts/voynich/pages/{e['page']}/annotations", token, note)
        except urllib.error.HTTPError as err:
            print("FAILED", e["id"], err.code, err.read()[:300]); continue
        done[e["id"]] = r["id"]; n_new += 1
        if n_new % 50 == 0:
            json.dump(done, open(LOG, "w"), indent=1)
    if not dry:
        json.dump(done, open(LOG, "w"), indent=1, sort_keys=True)
    print(f"new notes {n_new}, total {len(done)}")


if __name__ == "__main__":
    main()
