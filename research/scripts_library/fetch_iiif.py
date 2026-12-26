#!/usr/bin/env python3
"""Re-download library items listed in data_library/catalog.csv from their IIIF manifests.

Resumable and polite (>= 1 s between requests per host, generic User-Agent, no
bypass of challenges: a blocked host is logged and skipped).

  python3 scripts_library/fetch_iiif.py --list                       # summary
  python3 scripts_library/fetch_iiif.py --id us-xyz --manifest-only  # store manifest json
  python3 scripts_library/fetch_iiif.py --id us-xyz --images 1-20    # canvases 1..20, reduced size
  python3 scripts_library/fetch_iiif.py --need b_jupiter --manifest-only --limit 50
  python3 scripts_library/fetch_iiif.py --region URL OUT.png         # one IIIF region URL

Bulk images go to library/ (git-ignored); manifests to data_library/manifests/.
Images are fetched only where the catalog licence column is not empty/restricted
(CC0, PDM, CC BY*, "public"); pass --force-licence to override for private
research viewing (not for redistribution). State is kept in library/_state.json
so reruns skip finished items.
"""
import argparse, csv, json, pathlib, sys, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib as L

CAT = L.BASE / "data_library" / "catalog.csv"
MAN = L.BASE / "data_library" / "manifests"
LIB = L.BASE / "library"
STATE = LIB / "_state.json"
OPEN = re.compile(r"cc0|public domain|pdm|cc[- ]by|open|no known|publicdomain", re.I)


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save_state(s):
    LIB.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(s, indent=1))


def canvases(m):
    """Yield (label, image_service_or_url) for v2 and v3 manifests."""
    if "sequences" in m:  # v2
        for c in m["sequences"][0]["canvases"]:
            im = c["images"][0]["resource"]
            svc = im.get("service", {}).get("@id") or im.get("@id")
            yield c.get("label", ""), svc, bool(im.get("service"))
    else:  # v3
        for c in m.get("items", []):
            try:
                body = c["items"][0]["items"][0]["body"]
            except (KeyError, IndexError):
                continue
            svc = None
            for s in body.get("service", []) if isinstance(body.get("service"), list) else []:
                svc = s.get("@id") or s.get("id")
            lab = c.get("label", "")
            if isinstance(lab, dict):
                lab = next(iter(lab.values()), [""])[0]
            yield lab, svc or body.get("id"), bool(svc)


def fetch_manifest(row):
    dst = MAN / f"{row['id']}.json"
    if dst.exists():
        return json.loads(dst.read_text())
    txt = L.get(row["iiif_manifest"], accept="application/json")
    MAN.mkdir(parents=True, exist_ok=True)
    dst.write_text(txt)
    return json.loads(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--id"); ap.add_argument("--need"); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--manifest-only", action="store_true")
    ap.add_argument("--images", help="canvas range e.g. 1-20")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--force-licence", action="store_true")
    ap.add_argument("--region", nargs=2, metavar=("URL", "OUT"))
    a = ap.parse_args()
    if a.region:
        pathlib.Path(a.region[1]).write_bytes(L.get(a.region[0], binary=True)); return
    rows = list(csv.DictReader(open(CAT, encoding="utf-8")))
    if a.list:
        from collections import Counter
        print(len(rows), "rows"); print(Counter(r["needs"].split(",")[0] for r in rows).most_common()); return
    sel = [r for r in rows if r["iiif_manifest"] and (not a.id or r["id"] == a.id)
           and (not a.need or a.need in r["needs"].split(","))]
    if a.limit: sel = sel[: a.limit]
    st = load_state()
    for r in sel:
        key = r["id"]
        try:
            m = fetch_manifest(r)
        except L.Blocked as e:
            print("BLOCKED", key, e); st[key] = {"blocked": str(e)}; continue
        except Exception as e:
            print("ERR", key, e); continue
        print("manifest", key, len(list(canvases(m))), "canvases")
        if a.manifest_only or not a.images:
            continue
        if not (OPEN.search(r["licence"]) or a.force_licence):
            print("  licence not open, skipping images:", r["licence"]); continue
        lo, hi = (int(x) for x in a.images.split("-"))
        out = LIB / key; out.mkdir(parents=True, exist_ok=True)
        for i, (lab, svc, is_svc) in enumerate(canvases(m), 1):
            if i < lo or i > hi: continue
            dst = out / f"{i:04d}.jpg"
            if dst.exists(): continue
            url = f"{svc}/full/{a.width},/0/default.jpg" if is_svc else svc
            try:
                dst.write_bytes(L.get(url, binary=True))
            except L.Blocked as e:
                print("  BLOCKED", e); break
            except Exception as e:
                print("  ERR", i, e)
        st[key] = {"images": a.images}
        save_state(st)
    save_state(st)


if __name__ == "__main__":
    main()
