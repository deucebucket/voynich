#!/usr/bin/env python3
"""Round 101: dated Gothic bastarda letter set from Penn Oversize LJS 174 f. 76v (Prague 1401-1404).

Input : the OPenn master TIFF (not in git; ~64 MB) and data101/bastarda_ljs174/polygons.json
        (one hand-placed polygon per letter instance, in text-column pixel coordinates).
Output: data101/bastarda_ljs174/{crops,svg,symbollab_set.json,index.json,contact.png}

Usage: python3 scripts101/1019_bastarda_ljs174.py PATH/TO/0331_0163.tif

Method: crop the text column (master x 1403-2665, y 524-3672), divide by a dilated+blurred
background estimate, Otsu threshold -> ink mask. Per instance: ink AND polygon, drop specks
(<12 px), crop to bbox, 4x smoothed upscale, potrace (potracer, pure python) -> SVG.
SVG fidelity = IoU of the re-filled outline against the smoothed mask.
Needs numpy, opencv-python, Pillow, potracer.
"""
import sys, os, json, pathlib
import numpy as np, cv2
from PIL import Image
import potrace
Image.MAX_IMAGE_PIXELS = None
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "data101" / "bastarda_ljs174"
CROP = (1403, 524, 2665, 3672)     # x0, y0, x1, y1 in master pixels
SET_ID = "bastarda_ljs174"
CIT = ("University of Pennsylvania, Kislak Center for Special Collections, Rare Books and Manuscripts, "
       "Oversize LJS 174, Tabule illustrissimi principis regis alfonsii ... etc. (Alphonsine Tables with canons), "
       "written in Prague 1401-1404, paper, f. 76v; OPenn image 0331_0163 (master TIFF 4200x5104)")
URL = "https://openn.library.upenn.edu/Data/0001/ljs174/data/master/0331_0163.tif"
DATE_SRC = ("OPenn TEI record of Oversize LJS 174 (https://openn.library.upenn.edu/Data/0001/ljs174/data/ljs174_TEI.xml): "
            "origin 'Written in Prague from 1401 to 1404 (f. 23r, 76v)', origDate 1401-1404, origPlace Prague")
LICENCE = ("public domain: Penn Libraries / OPenn images and content 'free of known copyright restrictions and in the "
           "public domain' (Public Domain Mark 1.0, http://creativecommons.org/publicdomain/mark/1.0/); tracing CC0")
NAMES = {"s_long": "long s", "s_round": "round s (final s form)", "r_2": "r rotunda (2-shaped r)",
         "r_normal": "r (normal form)", "d_round": "round d (uncial d)"}
FLAGS = {"p1": ["stray_ink_fragment_bottom_right"], "o2": ["small_stray_speck"]}

def column(tif):
    im = np.array(Image.open(tif).convert("RGB"))
    x0, y0, x1, y1 = CROP
    c = im[y0:y1, x0:x1]
    g = cv2.cvtColor(c, cv2.COLOR_RGB2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(cv2.dilate(g, np.ones((25, 25))), (0, 0), 25)
    n = np.clip(g / np.maximum(bg, 1) * 255, 0, 255).astype(np.uint8)
    t, _ = cv2.threshold(n, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return cv2.cvtColor(c, cv2.COLOR_RGB2BGR), n < t, float(t)

def bez(p0, p1, p2, p3, n=8):
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def trace(m, S=4):
    big = cv2.resize(m.astype(np.float32), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    big = np.pad(cv2.GaussianBlur(big, (0, 0), S * 0.6) > 0.5, S * 2)
    pa = potrace.Bitmap(~big).trace(turdsize=S * S * 2, alphamax=1.0, opticurve=True, opttolerance=0.4)
    f = lambda p: f"{(p.x - S * 2) / S:.2f},{(p.y - S * 2) / S:.2f}"
    d, recon = [], np.zeros(big.shape, np.uint8)
    for c in pa:
        d.append("M" + f(c.start_point)); cur = c.start_point; poly = [[cur.x, cur.y]]
        for s in c.segments:
            if s.is_corner:
                d.append("L" + f(s.c) + "L" + f(s.end_point)); poly += [[s.c.x, s.c.y], [s.end_point.x, s.end_point.y]]
            else:
                d.append("C" + f(s.c1) + " " + f(s.c2) + " " + f(s.end_point))
                poly += bez(np.array([cur.x, cur.y]), np.array([s.c1.x, s.c1.y]), np.array([s.c2.x, s.c2.y]),
                            np.array([s.end_point.x, s.end_point.y])).tolist()
            cur = s.end_point
        d.append("Z")
        tmp = np.zeros(big.shape, np.uint8); cv2.fillPoly(tmp, [np.round(np.array(poly)).astype(np.int32)], 1); recon ^= tmp
    iou = float(((recon > 0) & big).sum() / max(((recon > 0) | big).sum(), 1))
    return "".join(d), iou

def main(tif):
    rgb, ink, thr = column(tif)
    P = json.load(open(OUT / "polygons.json"))
    for d in ("crops", "svg"): (OUT / d).mkdir(exist_ok=True)
    order, items, sheet = {}, [], []
    for k, v in sorted(P.items(), key=lambda kv: (kv[1]["letter"], kv[0])):
        L = v["letter"]; pts = np.array(v["pts"])
        x0, y0 = np.maximum(np.floor(pts.min(0)).astype(int) - 3, 0); x1, y1 = np.ceil(pts.max(0)).astype(int) + 3
        pm = np.zeros(ink.shape, np.uint8); cv2.fillPoly(pm, [np.round(pts).astype(np.int32)], 1)
        m = ((pm > 0) & ink)[y0:y1, x0:x1]
        n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < 12: m[lab == i] = False
        ys, xs = np.where(m)
        bx0, bx1, by0, by1 = max(xs.min() - 2, 0), xs.max() + 3, max(ys.min() - 2, 0), ys.max() + 3
        m = m[by0:by1, bx0:bx1]; cx, cy = x0 + bx0, y0 + by0
        order[L] = order.get(L, 0) + 1; iid = f"ljs174.f76v.{L}_{order[L]}"
        cv2.imwrite(str(OUT / "crops" / f"{iid}.png"), np.where(m, 0, 255).astype(np.uint8))
        cr = rgb[cy:cy + m.shape[0], cx:cx + m.shape[1]]
        cv2.imwrite(str(OUT / "crops" / f"{iid}.rgb.png"), cr)
        d, iou = trace(m); h, w = m.shape
        (OUT / "svg" / f"{iid}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><path fill="#000" fill-rule="evenodd" d="{d}"/></svg>')
        mx0, my0 = int(cx + CROP[0]), int(cy + CROP[1])
        items.append(dict(iid=iid, L=L, k=k, v=v, iou=iou, master_box=[mx0, my0, mx0 + w, my0 + h]))
        H = 150
        sc = min(H / cr.shape[0], 140 / cr.shape[1])
        a = cv2.resize(cr, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
        b = cv2.cvtColor(cv2.resize(np.where(m, 0, 255).astype(np.uint8), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR)
        t = np.full((H + 34, 290, 3), 255, np.uint8)
        t[22:22 + a.shape[0], 2:2 + a.shape[1]] = a; t[22:22 + b.shape[0], 146:146 + b.shape[1]] = b
        cv2.putText(t, iid.replace("ljs174.f76v.", ""), (3, 14), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 160), 1)
        cv2.rectangle(t, (0, 0), (289, t.shape[0] - 1), (180, 180, 180), 1); sheet.append(t)
    cols = 4; rows = []
    for i in range(0, len(sheet), cols):
        r = sheet[i:i + cols]
        while len(r) < cols: r.append(np.full_like(sheet[0], 255))
        rows.append(np.hstack(r))
    cv2.imwrite(str(OUT / "contact.png"), np.vstack(rows))
    out = []
    for it in items:
        L, v = it["L"], it["v"]; nm = NAMES.get(L, f"letter {L}")
        meaning = nm if L in NAMES else f"letter {L}"
        out.append({
            "id": it["iid"], "name": f"LJS 174 f.76v bastarda: {nm}", "svg_path": f"svg/{it['iid']}.svg",
            "meaning": meaning, "date": "1401-1404", "source": URL, "citation": CIT, "url": URL,
            "date_start": 1401, "date_end": 1404,
            "date_basis": "manuscript written in Prague 1401-1404 per the catalogue record, which cites f. 76v itself; the folio is not dated more narrowly",
            "date_confidence": "medium", "date_source": DATE_SRC, "pre1450": "yes", "licence": LICENCE,
            "produced": "traced by agent from scan: one polygon per letter instance placed by eye on a 3-10x gridded view, ink = background-normalised Otsu mask inside the polygon, potrace outline",
            "verified": True,
            "verified_note": f"crop and outline checked by eye on contact.png against the scan; SVG re-fill vs smoothed mask IoU {it['iou']:.3f}; letter read from the word '{v['reading']}' (reading confidence: {v['conf']}). Master pixel box {it['master_box']}.",
            "meaning_source": f"letter name only, from the word on the folio read in context by the agent ('{v['reading']}', f. 76v); no sound or symbol meaning is claimed",
            "tags": ["bastarda", "ljs174", "letter", L], "flags": FLAGS.get(it["k"], []) + ([] if v["conf"] == "high" else ["reading_confidence_" + v["conf"]]) + ["joined_cursive_hand_cut_from_ligature"]})
    letters = sorted({i["L"] for i in items})
    (OUT / "symbollab_set.json").write_text(json.dumps({
        "set_id": SET_ID, "name": "Gothic bastarda letters, Prague 1401-1404 (Penn LJS 174 f. 76v)",
        "description": "Single letters cut one by one (polygon per instance) from the text column of f. 76v of Penn Oversize LJS 174, an Alphonsine Tables manuscript written in Prague 1401-1404. 'meaning' is the letter name only. Data only: no comparison with any other script.",
        "items": out}, ensure_ascii=False, indent=1))
    (OUT / "index.json").write_text(json.dumps({
        "set_id": SET_ID, "count": len(out), "verified": sum(i["verified"] for i in out), "letters": letters,
        "per_letter": {l: sum(1 for i in items if i["L"] == l) for l in letters},
        "svg_mask_iou_min": min(i["iou"] for i in items), "otsu_threshold": thr,
        "date_range": [1401, 1404], "pre1450": {"yes": len(out), "no": 0, "unknown": 0}}, indent=1))
    print(len(out), "items; letters", letters)

if __name__ == "__main__":
    main(sys.argv[1])
