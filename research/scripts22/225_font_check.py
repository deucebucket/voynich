#!/usr/bin/env python3
"""Check the font file: it loads, every class has a PUA codepoint and an outline, and the
automatic transcription of a few lines renders with it.  Writes results22/font_check.json and
results22/font_demo.png (each line: the page image above, the same line set in the font below)."""
import json
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
import common22 as C

DEMO = [("f8v", 5), ("f20v", 4), ("f75r", 4), ("f103r", 4)]     # (page, number of lines); pages not in the run are skipped


def main():
    ttf = C.RESULTS / "voynich_glyphs.ttf"
    f = TTFont(str(ttf))
    cmap = f.getBestCmap()
    gj = json.loads((C.RESULTS / "glyphs.json").read_text())
    glyf = f["glyf"]
    empty = [c["id"] for c in gj["classes"] if glyf[c["id"]].numberOfContours == 0]
    missing = [c["id"] for c in gj["classes"] if int(c["codepoint"][2:], 16) not in cmap]
    tr = json.loads((C.RESULTS / "transcription_auto.json").read_text())
    pages = {p["page"]: p for p in tr["pages"]}
    font = ImageFont.truetype(str(ttf), 44)
    rows = []
    for page, n in DEMO:
        if page not in pages:
            continue
        dark = np.load(C.BASE / "results17" / "cache" / "dark" / f"{page}.npz")["d"]
        for ln in pages[page]["lines"][:n]:
            x0 = min(w["x0"] for w in ln["words"]) - 10
            x1 = max(w["x1"] for w in ln["words"]) + 10
            cy, xh = ln["cy"], ln["xh"]
            crop = 255 - np.clip(dark[int(cy - 2.2 * xh):int(cy + 1.6 * xh), max(0, x0):x1].astype(int) * 2, 0, 255).astype(np.uint8)
            im = Image.new("L", (max(crop.shape[1], 200), 70), 255)
            ImageDraw.Draw(im).text((8, 4), ln["text"], font=font, fill=0)
            r = np.asarray(im)
            w = max(crop.shape[1], r.shape[1])
            pad = lambda a: np.pad(a, ((0, 0), (0, w - a.shape[1])), constant_values=255)
            rows += [pad(crop), pad(r), np.full((6, w), 180, np.uint8)]
    if rows:
        w = max(a.shape[1] for a in rows)
        cv2.imwrite(str(C.RESULTS / "font_demo.png"), np.vstack([np.pad(a, ((0, 0), (0, w - a.shape[1])), constant_values=255) for a in rows]))
    res = dict(font=ttf.name, n_glyphs_in_font=len(f.getGlyphOrder()), n_classes=len(gj["classes"]), n_pua_codepoints=sum(0xE000 <= c <= 0xF8FF for c in cmap),
               classes_without_outline=empty, classes_without_codepoint=missing, units_per_em=f["head"].unitsPerEm,
               demo_lines=len(rows) // 3, bytes=ttf.stat().st_size)
    C.dump(C.RESULTS / "font_check.json", res)
    print(res)


if __name__ == "__main__":
    main()
