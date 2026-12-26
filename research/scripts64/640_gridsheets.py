#!/usr/bin/env python3
"""Round 64 step 1a: gridded quadrant views of each wheel (full-resolution pixel coordinates labelled) for the by-eye
figure inventory. Output: results64/grid/<panel>_<q>.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib64 import *

R = {"f70v2": 1420, "f70v1": 1250, "f71r": 1300, "f71v": 1150, "f72r1": 1150, "f72r2": 1200, "f72r3": 1200,
     "f72v3": 1250, "f72v2": 1150, "f72v1": 1200, "f73r": 1350, "f73v": 1300}

def main():
    C = centres(); (OUT / "grid").mkdir(exist_ok=True)
    f = ImageFont.load_default(size=26)
    for p, d in PANEL.items():
        im = Image.open(SRC / d["image"]).convert("RGB")
        cx, cy = map(int, C[p]); r = R[p]
        W, H = im.size
        dr = ImageDraw.Draw(im)
        for x in range((max(0, cx - r) // 100) * 100, min(W, cx + r), 100):
            dr.line([x, 0, x, H], fill=(0, 150, 255) if x % 500 else (0, 0, 255), width=2 if x % 500 else 4)
        for y in range((max(0, cy - r) // 100) * 100, min(H, cy + r), 100):
            dr.line([0, y, W, y], fill=(0, 150, 255) if y % 500 else (0, 0, 255), width=2 if y % 500 else 4)
        for x in range((max(0, cx - r) // 100) * 100, min(W, cx + r), 100):
            for y in range((max(0, cy - r) // 100) * 100, min(H, cy + r), 200):
                if x % 200 == 0:
                    dr.text((x + 3, y + 3), f"{x},{y}", fill=(200, 0, 0), font=f)
        for q, (x0, y0) in enumerate([(cx - r, cy - r), (cx - 60, cy - r), (cx - r, cy - 60), (cx - 60, cy - 60)]):
            box = (max(0, x0), max(0, y0), min(W, x0 + r + 60), min(H, y0 + r + 60))
            c = im.crop(box); c.thumbnail((1250, 1250))
            c.save(OUT / "grid" / f"{p}_{'NW NE SW SE'.split()[q]}.jpg", quality=88)

if __name__ == "__main__":
    main()
