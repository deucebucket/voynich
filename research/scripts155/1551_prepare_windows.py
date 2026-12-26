#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 155 (Wave-4b Proposal N): lock label-anchored windows for the 10 cross-folio repeating Pharma labels.

Label centres (full-resolution pixels of the Beinecke JPGs in library/manuscripts/voynich/source/) were located by
matching the ZL label ORDER on each panel to the visible label sequence (reading the ink, never looking at
any similarity score) and are LOCKED here before any similarity statistic is computed.

Window = 700 x 700 px centred on the label centre (clipped to the image).  Writes results155/windows_155.json and a
verification contact sheet results155/windows_contact_sheet.jpg (red cross = locked label centre).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)
import json
import pathlib

from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = 300_000_000
ROOT = main_root()
WT = code_root()
SRC = ROOT / "library/manuscripts/voynich/source"
OUT = WT / "results155"
OUT.mkdir(parents=True, exist_ok=True)
WIN = 700

# (label word, ZL locus, panel page, scan file, centre x, centre y)
ITEMS = [
    ("otoky", "f88r:5", "f88r", "0161-f88r.jpg", 1780, 445),
    ("otoky", "f99v:9", "f99v", "0176-f99v.jpg", 2387, 202),
    ("otaly", "f88r:6", "f88r", "0161-f88r.jpg", 2130, 455),
    ("otaly", "f99v:6", "f99v", "0176-f99v.jpg", 1834, 161),
    ("otaldy", "f88r:12", "f88r", "0161-f88r.jpg", 600, 1365),
    ("otaldy", "f101v:2", "f101v", "0179-101v-part.jpg", 1295, 226),
    ("otoldy", "f89r1:4", "f89r1", "0162-88v-and-89r.jpg", 4160, 425),
    ("otoldy", "f99r:14", "f99r", "0175-f99r.jpg", 2030, 630),
    ("otoldy", "f99v:2", "f99v", "0176-f99v.jpg", 890, 242),
    ("okol", "f88r:15", "f88r", "0161-f88r.jpg", 1350, 1300),
    ("okol", "f89r2:10", "f89r2", "0162-88v-and-89r.jpg", 6410, 1290),
    ("okol", "f101v:10", "f101v", "0179-101v-part.jpg", 920, 895),
    ("okol", "f102v2:7", "f102v2", "0182-102v-part-2.jpg", 2510, 560),
    ("chor", "f99v:28", "f99v", "0176-f99v.jpg", 1261, 1734),
    ("chor", "f102v2:4", "f102v2", "0182-102v-part-2.jpg", 1220, 600),
    ("dar", "f99r:35", "f99r", "0175-f99r.jpg", 985, 1775),
    ("dar", "f99v:5", "f99v", "0176-f99v.jpg", 1390, 346),
    ("okaiin", "f88v:14", "f88v", "0162-88v-and-89r.jpg", 2580, 1285),
    ("okaiin", "f89r1:14", "f89r1", "0162-88v-and-89r.jpg", 4550, 1450),
    ("otor", "f88r:24", "f88r", "0161-f88r.jpg", 800, 2425),
    ("otor", "f99v:3", "f99v", "0176-f99v.jpg", 992, 250),
    ("otory", "f89v2:11", "f89v2", "0163-89v-part.jpg", 706, 1656),
    ("otory", "f102v2:8", "f102v2", "0182-102v-part-2.jpg", 2610, 555),
]


def window(W, H, cx, cy):
    x0 = max(0, min(W - WIN, cx - WIN // 2))
    y0 = max(0, min(H - WIN, cy - WIN // 2))
    return [x0, y0, x0 + WIN, y0 + WIN]


def main():
    recs, tiles = [], []
    cache = {}
    for i, (w, locus, page, fn, cx, cy) in enumerate(ITEMS):
        if fn not in cache:
            cache[fn] = Image.open(SRC / fn).convert("RGB")
        im = cache[fn]
        box = window(im.width, im.height, cx, cy)
        recs.append(dict(idx=i, label=w, locus=locus, page=page, scan=fn, cx=cx, cy=cy, box=box))
        t = im.crop(tuple(box)).resize((330, 330), Image.LANCZOS)
        d = ImageDraw.Draw(t)
        px, py = int((cx - box[0]) * 330 / WIN), int((cy - box[1]) * 330 / WIN)
        d.line([(px - 8, py), (px + 8, py)], fill=(255, 0, 0), width=2)
        d.line([(px, py - 8), (px, py + 8)], fill=(255, 0, 0), width=2)
        d.rectangle([0, 0, 190, 14], fill=(255, 255, 255))
        d.text((2, 1), f"{i:02d} {w} {locus}", fill=(0, 0, 0))
        tiles.append(t)
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 330, rows * 330), (255, 255, 255))
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % cols) * 330, (k // cols) * 330))
    sheet.save(OUT / "windows_contact_sheet.jpg", quality=88)
    (OUT / "windows_155.json").write_text(json.dumps(dict(window_px=WIN, items=recs), indent=1))
    print("wrote", len(recs), "windows")


if __name__ == "__main__":
    main()
