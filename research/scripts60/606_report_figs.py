#!/usr/bin/env python3
"""Round 60 contact sheet: the 20 neighbour pairs closest to a Hudd mark (T4 score), plus the f76v pair as a last row.
Columns: object A crop, object B crop, composite in the best geometry, best mark in the best orientation (round-45 raster).
Writes results60/top20_pairs.png and results60/top20_pairs.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib60 import BASE, OUT, GEOMS, crop_mask, mark_mask, composite, orient

ORI = ["r0", "r90", "r180", "r270", "m0", "m90", "m180", "m270"]
T = 170

def font(sz):
    for f in ["/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if Path(f).exists(): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

def tile(im):
    im = im.convert("RGB"); z = min(T / im.width, T / im.height)
    im = im.resize((max(1, int(im.width * z)), max(1, int(im.height * z))), Image.LANCZOS)
    t = Image.new("RGB", (T, T), "white"); t.paste(im, ((T - im.width) // 2, (T - im.height) // 2)); return t

def mimg(m): return Image.fromarray(np.where(m, 0, 255).astype(np.uint8))

def main():
    Z = np.load(OUT / "shape_dist.npz"); S, C = Z["S"], Z["C"]; ids = list(Z["ids"]); marks = list(Z["marks"])
    obs = [tuple(map(int, x)) for x in Z["obs"]]
    f76 = tuple(sorted((ids.index("f76v_05"), ids.index("f76v_06"))))
    sc = [(float(S[i, j].min()), i, j) for i, j in obs if tuple(sorted((i, j))) != f76]
    sc.sort(); rows = sc[:20] + [(float(S[f76].min()), f76[0], f76[1])]
    F = font(15); W = 4 * (T + 8) + 330; H = len(rows) * (T + 8) + 40
    out = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(out)
    dr.text((8, 8), "Round 60: 20 neighbour pairs closest to a Hudd mark (round-45 metric), last row f76v_05 + f76v_06. A | B | composite | mark", fill="black", font=F)
    meta = []
    for r, (d, i, j) in enumerate(rows):
        g = int(S[i, j].argmin()); col = int(C[i, j, g]); mi, o = divmod(col, 8)
        A = crop_mask(BASE / "data56/objects/crops" / (ids[i] + ".png")); Bm = crop_mask(BASE / "data56/objects/crops" / (ids[j] + ".png"))
        y = 36 + r * (T + 8)
        ims = [Image.open(BASE / "data56/objects/crops" / (ids[i] + ".png")), Image.open(BASE / "data56/objects/crops" / (ids[j] + ".png")),
               mimg(composite(A, Bm, GEOMS[g])), mimg(orient(mark_mask(marks[mi]), o))]
        for c, im in enumerate(ims): out.paste(tile(im), (8 + c * (T + 8), y))
        lab = "%s%s + %s\n%s\nHudd %s %s\ndistance %.3f" % ("#%d  " % (r + 1) if r < 20 else "f76v  ", ids[i], ids[j], GEOMS[g], marks[mi], ORI[o], d)
        dr.multiline_text((8 + 4 * (T + 8), y + 10), lab, fill="black", font=F, spacing=4)
        meta.append(dict(rank=r + 1 if r < 20 else None, a=ids[i], b=ids[j], geometry=GEOMS[g], mark=marks[mi], orientation=ORI[o], distance=d))
    out.save(OUT / "top20_pairs.png"); json.dump(meta, open(OUT / "top20_pairs.json", "w"), indent=1)
    print(json.dumps(meta, indent=0))

if __name__ == "__main__":
    main()
