#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Stage 8: example crops with overlays -> results17/examples/.
Red: traced top structure (leg to right endpoint) and the endpoint's vertical.  Blue boxes: word
blobs.  Green box: the next word's first glyph +- tolerance (the pre-registered target)."""
import sys, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import cv2
from gallows17 import config as C, pagegeom as G, overlay as O, stats as S

_ROT = {}


def rotated(page):
    if page not in _ROT:
        _ROT.clear()
        z = np.load(C.CACHE / "dark" / f"{page}.npz")
        _ROT[page] = O.gray_crop(page, G.page_table()[page], None, float(z["theta"]), float(z["ty"]))
    return _ROT[page]


def render(r, title, name, width_p=9.0):
    g = r["geo"]
    rot = rotated(r["page"])
    c1 = int(min(g["c1"], g["c0"] + max(width_p * g["p"], (r["stroke"]["xr"] if r.get("stroke") else 0) + 2.5 * g["p"])))
    crop = rot[int(g["r0"]):int(g["r1"]), int(g["c0"]):c1].copy()
    im = O.draw(crop, r, g, scale=2, title=title)
    cv2.imwrite(str(C.EXAMPLES / name), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return name


def main():
    C.EXAMPLES.mkdir(parents=True, exist_ok=True)
    recs = {r["line_id"]: r for r in json.loads((C.RESULTS / "measure.json").read_text())["records"]}
    prim = json.loads((C.RESULTS / "primary.json").read_text())
    index = []
    P = prim["paragraphs"]
    hits = [p for p in P if p["hit"]]
    longest = sorted([p for p in P if not p["hit"]], key=lambda p: -p["length"])[:8]
    ordinary = [p for p in P if not p["hit"] and p["length"] < 1.0][:4]
    for kind, group in (("hit", hits), ("miss_extended", longest), ("miss_ordinary", ordinary)):
        for p in group:
            r = recs[p["line_id"]]
            t = f'{p["line_id"]}  {kind.replace("_", " ")}  length {p["length"]:.2f} lh  end: {p["end_form"]}  lands: {p["landing"]}'
            index.append(dict(file=render(r, t, f'{kind}_{p["line_id"].replace(":", "_")}.jpg'), line_id=p["line_id"], kind=kind,
                              landing=p["landing"], length=p["length"]))
    # the hand-labelled validation case
    if "f20v:1" in recs and recs["f20v:1"].get("stroke"):
        r = recs["f20v:1"]
        index.append(dict(file=render(r, "f20v:1  validation case (Owner's hooked crop): stretched loop, endpoint over the o", "validation_f20v_1.jpg"),
                          line_id="f20v:1", kind="validation"))
    # crossings
    cr = json.loads((C.RESULTS / "crossing.json").read_text())
    seen = set()
    for e in cr["through_neighbour"]:
        if e["line_id"] in seen or len(seen) >= 5:
            continue
        seen.add(e["line_id"])
        r = recs[e["line_id"]]
        index.append(dict(file=render(r, f'{e["line_id"]}  classified crossed: {e["sym"]} ({e["where"]}), {e["zone"]}', f'crossing_{e["line_id"].replace(":", "_")}.jpg'),
                          line_id=e["line_id"], kind="crossing", glyph=e["sym"]))
    # tallest ascenders
    for trow in cr["tallest"][:3]:
        r = recs[trow["line_id"]]
        index.append(dict(file=render(r, f'{trow["line_id"]}  tall ascender: {trow["rel_h"]}x the page median for {trow["type"]}', f'tall_{trow["line_id"].replace(":", "_")}.jpg'),
                          line_id=trow["line_id"], kind="tall"))
    # Owner's crops, where the matcher found a page
    f = C.RESULTS / "located_crops.json"
    if f.exists():
        loc = json.loads(f.read_text())
        for name, d in loc.items():
            if name == "missing":
                continue
            b = d["box_full_res"]
            img = cv2.imread(str(C.BASE / "library" / "manuscripts" / "voynich" / "source" / d["file"]), cv2.IMREAD_COLOR)
            pad = 160
            y0, y1, x0, x1 = max(0, b["y"] - pad), b["y"] + b["h"] + pad, max(0, b["x"] - pad * 2), b["x"] + b["w"] + pad * 3
            crop = img[y0:y1, x0:x1].copy()
            cv2.rectangle(crop, (b["x"] - x0, b["y"] - y0), (b["x"] - x0 + b["w"], b["y"] - y0 + b["h"]), (0, 0, 255), 2)
            crop = cv2.resize(crop, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
            cv2.rectangle(crop, (0, 0), (crop.shape[1], 24), (255, 255, 255), -1)
            cv2.putText(crop, f'{name}: best match {d["best_page"]} (score {d["score"]:.2f}, {"confident" if d["confident"] else "NOT confident"})',
                        (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
            out = f'owner_{name.replace(".png", "")}_{d["best_page"]}.jpg'
            cv2.imwrite(str(C.EXAMPLES / out), crop, [cv2.IMWRITE_JPEG_QUALITY, 90])
            index.append(dict(file=out, kind="owner crop", page=d["best_page"], score=d["score"], confident=d["confident"]))
    # split gallows found by the detector
    f = C.RESULTS / "split_gallows.json"
    if f.exists():
        for c in json.loads(f.read_text())["cases"]:
            d = c["detector"]
            if not d.get("attempted") or not d.get("stroke_traced"):
                continue
            page, g = d["page"], d["geo"]
            rot = O.gray_crop(page, G.page_table()[page], None, d["theta"], d["ty"])
            crop = rot[int(g["r0"]):int(g["r1"]), int(g["c0"]):int(min(g["c1"], g["c0"] + 9 * g["p"]))].copy()
            if d.get("xr") is not None:
                cv2.line(crop, (int(d["xr"]), 0), (int(d["xr"]), crop.shape[0]), (0, 0, 255), 1)
                cv2.line(crop, (int(d["leg"]), 0), (int(d["leg"]), 12), (0, 0, 255), 2)
            crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            cv2.rectangle(crop, (0, 0), (crop.shape[1], 24), (255, 255, 255), -1)
            cv2.putText(crop, f'{c["locus"]} split gallows: {c.get("reading", "")}  detector endpoint on right half: {d.get("endpoint_on_right_half")}',
                        (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
            out = f'split_{c["locus"].replace(".", "_")}.jpg'
            cv2.imwrite(str(C.EXAMPLES / out), crop, [cv2.IMWRITE_JPEG_QUALITY, 90])
            index.append(dict(file=out, kind="split gallows", locus=c["locus"]))
    (C.EXAMPLES / "index.json").write_text(json.dumps(index, indent=1))
    print(len(index), "examples", dict(collections.Counter(i["kind"] for i in index)))


if __name__ == "__main__":
    main()
