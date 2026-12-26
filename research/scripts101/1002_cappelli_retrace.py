#!/usr/bin/env python3
"""Round 101: re-trace the 8 Cappelli signs whose first trace (scripts45/450_build_refsets.py) lost a superscript stroke.

The round-101 check (data101/verification/cappelli_verify.json) found that the crop box of these signs cut off the
mark printed ABOVE the letter (bar, tilde, hook), which is the abbreviation sign itself. Example: pXXXI_04,
Cappelli p. XXXI '= esse' (two e's each under a small hooked stroke). This script cuts them again from the same
Internet Archive page images (lexiconabbreviat00capp, page/nNN_w1600.jpg, 1734 x 3077 px, the pixel space of
crop_box_px):

  * every ink component that overlaps the original box is kept whole (so a descender cut by the box comes back);
  * every component that lies entirely inside a region extending the box UP (and a little sideways and down)
    and does not touch that region's border is added (the superscript marks);
  * components touching the region border are neighbours and are dropped.

Output: data101/cappelli_retrace/svg/<id>.svg, png/<id>.png, sheet.png (page crop | old trace | new trace), and
index.json. The old SVGs in data45/ are not overwritten; 1001_provenance.py points the Lab items at the new files.
Downloads go to var/sources/cappelli/ (gitignored); they are read as data only.
"""
import json
import pathlib
import subprocess
import sys
import urllib.request

import cv2
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts45"))
from lib45 import mask_to_path, svg_wrap  # noqa: E402

CAP_ID = "lexiconabbreviat00capp"
CACHE = BASE / "var" / "sources" / "cappelli"
OUT = BASE / "data101" / "cappelli_retrace"
UA = "research-symbol-library/1.0"

# id -> (page image n, original crop box [x, y, w, h], extension up, side, down in px)
SIGNS = {
    "pXXVI_15": (31, [482, 1834, 83, 77], 50, 14, 40),
    "pXXVII_01": (32, [389, 534, 79, 96], 50, 14, 20),
    "pXXVII_03": (32, [389, 840, 74, 52], 45, 14, 20),
    "pXXXI_04": (36, [133, 980, 99, 47], 65, 14, 20),
    "pXXXIII_07": (38, [108, 2156, 67, 100], 50, 14, 20),
    "pXXXV_06": (40, [353, 1334, 97, 61], 50, 14, 20),
    "pXXXV_08": (40, [165, 2249, 80, 76], 70, 14, 20),
    "pXXXV_09": (40, [280, 2252, 76, 81], 50, 14, 20),
}


def page(n):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"capp_n{n}.jpg"
    if not f.exists():
        req = urllib.request.Request(f"https://archive.org/download/{CAP_ID}/page/n{n}_w1600.jpg", headers={"User-Agent": UA})
        f.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return cv2.imread(str(f), 0)


def cut(im, box, up, side, down):
    x, y, w, h = box
    H, W = im.shape
    _, b = cv2.threshold(im, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    nc, lab, st, _ = cv2.connectedComponentsWithStats(b)
    rx0, ry0, rx1, ry1 = max(0, x - side), max(0, y - up), min(W, x + w + side), min(H, y + h + down)
    keep = np.zeros_like(b)
    kept = []
    for i in range(1, nc):
        cx, cy, cw, ch, a = st[i]
        if a < 12:
            continue
        overlaps = cx < x + w and cx + cw > x and cy < y + h and cy + ch > y
        inside = cx > rx0 and cy > ry0 and cx + cw < rx1 and cy + ch < ry1
        if overlaps and (cw > 3 * (w + 2 * side) or ch > 3 * (h + up + down)):
            continue  # a rule or a long neighbouring stroke running through the box
        if overlaps or inside:
            keep[lab == i] = 255
            kept.append([int(cx), int(cy), int(cw), int(ch), "box" if overlaps else "above/near"])
    ys, xs = np.where(keep > 0)
    bb = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]
    return keep[bb[1]:bb[1] + bb[3], bb[0]:bb[0] + bb[2]], bb, kept


def main():
    (OUT / "svg").mkdir(parents=True, exist_ok=True)
    (OUT / "png").mkdir(parents=True, exist_ok=True)
    recs, tiles = [], []
    for sid, (n, box, up, side, down) in SIGNS.items():
        im = page(n)
        m, bb, kept = cut(im, box, up, side, down)
        mm = cv2.dilate(m, np.ones((2, 2), np.uint8))
        svg = svg_wrap(mask_to_path(mm, eps=0.8))
        (OUT / "svg" / f"{sid}.svg").write_text(svg)
        cv2.imwrite(str(OUT / "png" / f"{sid}.png"), 255 - mm)
        recs.append({"id": f"cappelli_abbrev_signs.{sid}", "archive_page_n": n, "old_crop_box_px": box, "new_bbox_px": bb,
                     "components": kept, "svg": f"svg/{sid}.svg", "png": f"png/{sid}.png",
                     "page_url": f"https://archive.org/details/{CAP_ID}/page/n{n}"})
        # contact tile: page crop | old trace | new trace
        x, y, w, h = bb
        crop = im[max(0, y - 20):y + h + 20, max(0, x - 20):x + w + 20]
        tile = []
        for p in (None, BASE / "data45/cappelli_abbrev_signs/svg" / f"{sid}.svg", OUT / "svg" / f"{sid}.svg"):
            if p is None:
                t = cv2.resize(crop, (200, int(200 * crop.shape[0] / crop.shape[1])))
                t = cv2.copyMakeBorder(t, 0, max(0, 200 - t.shape[0]), 0, 0, cv2.BORDER_CONSTANT, value=255)[:200]
            else:
                png = OUT / f"_tmp_{sid}.png"
                subprocess.run(["magick", "-background", "white", "-density", "72", str(p), "-resize", "200x200", "-flatten",
                                str(png)], check=True)
                t = cv2.imread(str(png), 0)
                png.unlink()
                t = cv2.copyMakeBorder(t, 0, 200 - t.shape[0], 0, 200 - t.shape[1], cv2.BORDER_CONSTANT, value=255)
            tile.append(cv2.copyMakeBorder(t, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=160))
        row = np.hstack(tile)
        row = cv2.copyMakeBorder(row, 24, 0, 0, 0, cv2.BORDER_CONSTANT, value=255)
        cv2.putText(row, f"{sid}: page | old trace | new trace", (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.55, 0, 1)
        tiles.append(row)
    cv2.imwrite(str(OUT / "sheet.png"), np.vstack(tiles))
    (OUT / "index.json").write_text(json.dumps({"built_by": "scripts101/1002_cappelli_retrace.py", "source": f"archive.org {CAP_ID}",
                                                "licence": "public domain (Cappelli d. 1949; 1901 print); tracing CC0",
                                                "items": recs}, indent=1) + "\n")
    print(f"{len(recs)} re-traced -> {OUT.relative_to(BASE)}")


if __name__ == "__main__":
    main()
