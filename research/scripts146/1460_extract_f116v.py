#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 146 (#123b): Extract clean single-glyph exemplars from f116v (same-codex 15th-c. cursiva/bastarda)."""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = main_root()
WT = code_root()
OUT = WT / "results146"
CROP_DIR = OUT / "f116v_crops"
CROP_DIR.mkdir(parents=True, exist_ok=True)


def main():
    # 1. Verify data45 PNG format (important: RGBA vs grayscale!)
    for name in [
        "cappelli_abbrev_signs",
        "gothic_textura_fonts",
        "gothic_fraktur_fonts",
        "neumes_square_greciliae",
        "neumes_adiastematic",
    ]:
        d = ROOT / "data45" / name
        pngs = sorted(d.rglob("*.png"))
        if not pngs:
            print(f"  data45/{name:26s}: NO PNGs (contents: {[x.name for x in d.iterdir()]})")
            continue
        im = cv2.imread(str(pngs[0]), cv2.IMREAD_UNCHANGED)
        print(f"  data45/{name:26s}: n={len(pngs):3d}, shape={im.shape}, min={im.min()}, max={im.max()}, rel={pngs[0].relative_to(d)}")

    # 2. Load native f116v scan and crop the 4-line top text block
    img = cv2.imread(str(ROOT / "library/manuscripts/voynich/source/0206-f116v.jpg"))
    roi = img[155:620, 610:2370]
    cv2.imwrite(str(OUT / "f116v_lines_native.jpg"), roi, [int(cv2.IMWRITE_JPEG_QUALITY), 92])

    # Local parchment-background subtraction
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    bg = cv2.medianBlur(gray, 51)
    diff = bg.astype(np.float32) - gray.astype(np.float32)
    mask = (diff > 22).astype(np.uint8)

    # 4 text lines on f116v (carefully bounding out upper right wormholes/tape & left blotch)
    line_bands = [
        ("L1", 10, 105, 5, 720),
        ("L2", 150, 260, 25, 1735),
        ("L3", 255, 345, 20, 1250),
        ("L4", 355, 455, 20, 1080),
    ]
    crops = []
    for lname, y0, y1, x0, x1 in line_bands:
        sub = mask[y0:y1, x0:x1].copy()
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(sub, connectivity=8)
        boxes = []
        for k in range(1, n2):
            bx, by, bw, bh, area = st2[k]
            if area < 40 or area > 3500:
                continue
            if bh < 15 or bw < 7 or bh > 88 or bw > 58:
                continue
            fill = area / max(1, bw * bh)
            if fill > 0.65:
                continue
            boxes.append((bx, by, bw, bh, area, k))
        boxes.sort(key=lambda b: b[0])
        for bx, by, bw, bh, area, k in boxes:
            comp_m = (lab2[by:by + bh, bx:bx + bw] == k).astype(np.uint8)
            cid = f"f116v_{lname}_{len(crops):03d}"
            crops.append({
                "id": cid,
                "line": lname,
                "x": int(x0 + bx),
                "y": int(y0 + by),
                "w": int(bw),
                "h": int(bh),
                "area": int(area),
                "mask": comp_m,
            })

    print(f"Extracted {len(crops)} clean single-component f116v glyphs across 4 lines.")
    cols = 12
    rows = (len(crops) + cols - 1) // cols
    tw, th = 72, 86
    sheet = Image.new("RGB", (cols * tw, max(1, rows) * th), (250, 248, 244))
    draw = ImageDraw.Draw(sheet)
    meta = []
    for idx, c in enumerate(crops):
        cid = c["id"]
        lname = c["line"]
        p = CROP_DIR / f"{cid}.png"
        cv2.imwrite(str(p), (c["mask"] * 255).astype(np.uint8))
        meta.append({k: v for k, v in c.items() if k != "mask"} | {"file": p.name})
        rr, cc = divmod(idx, cols)
        x0p, y0p = cc * tw, rr * th
        mh, mw = c["mask"].shape
        sc = 54.0 / max(mh, mw, 1)
        nh, nw = max(1, int(round(mh * sc))), max(1, int(round(mw * sc)))
        rz = cv2.resize(c["mask"], (nw, nh), interpolation=cv2.INTER_AREA)
        rgb = np.full((56, 56, 3), 255, dtype=np.uint8)
        oy, ox = (56 - nh) // 2, (56 - nw) // 2
        rgb[oy:oy + nh, ox:ox + nw][rz > 0.25] = (20, 20, 20)
        sheet.paste(Image.fromarray(rgb), (x0p + 8, y0p + 20))
        draw.text((x0p + 6, y0p + 4), f"{lname}:{idx}", fill=(40, 40, 40))
        draw.rectangle([x0p + 2, y0p + 2, x0p + tw - 3, y0p + th - 3], outline=(200, 195, 185))
    sheet.save(OUT / "f116v_extracted_glyphs_sheet.jpg", quality=92)
    with open(OUT / "f116v_glyphs_meta.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Saved {OUT / 'f116v_extracted_glyphs_sheet.jpg'}")


if __name__ == "__main__":
    main()
