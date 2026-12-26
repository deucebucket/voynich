#!/usr/bin/env python3
"""Round 65 T0: crops of every gap between neighbouring rosettes on 0158 (prereg scripts65/PREREG65_ROSETTES.md)."""
import pathlib, json
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results65" / "crops"; OUT.mkdir(parents=True, exist_ok=True)
IMG = BASE / "library/manuscripts/voynich/source/0158-85v-and-86r-foldout.jpg"
# approximate rosette centres (fraction of image), ZL circle numbers; read off the 1400 px view
C = {1: (0.236, 0.191), 4: (0.554, 0.167), 7: (0.821, 0.187),
     2: (0.236, 0.506), 5: (0.543, 0.506), 8: (0.821, 0.498),
     3: (0.243, 0.787), 6: (0.536, 0.794), 9: (0.821, 0.802)}
CELL = {1: (0, 0), 2: (0, 1), 3: (0, 2), 4: (1, 0), 5: (1, 1), 6: (1, 2), 7: (2, 0), 8: (2, 1), 9: (2, 2)}
def pairs():
    out = []
    for a in range(1, 10):
        for b in range(a + 1, 10):
            dx, dy = abs(CELL[a][0] - CELL[b][0]), abs(CELL[a][1] - CELL[b][1])
            if max(dx, dy) == 1: out.append((a, b, "orth" if dx + dy == 1 else "diag"))
    return out
if __name__ == "__main__":
    im = Image.open(IMG); W, H = im.size
    meta = []
    for a, b, kind in pairs():
        (xa, ya), (xb, yb) = C[a], C[b]
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        hw = max(abs(xa - xb), 0.12) / 2 + 0.06; hh = max(abs(ya - yb), 0.12) / 2 + 0.06
        if kind == "orth":
            if abs(xa - xb) > abs(ya - yb): hw, hh = abs(xa - xb) / 2, 0.16
            else: hw, hh = 0.17, abs(ya - yb) / 2
        else: hw, hh = 0.16, 0.16
        box = [max(0, mx - hw), max(0, my - hh), min(1, mx + hw), min(1, my + hh)]
        px = [int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)]
        c = im.crop(px); c.thumbnail((1800, 1800))
        fn = f"gap_{a}-{b}_{kind}.jpg"; c.save(OUT / fn, quality=88)
        meta.append({"pair": [a, b], "kind": kind, "box": [round(v, 3) for v in box], "file": fn})
    json.dump(meta, open(OUT / "index.json", "w"), indent=1)
    print(len(meta), "crops")
