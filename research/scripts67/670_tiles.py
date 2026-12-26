#!/usr/bin/env python3
"""Round 67: blind figure tiles (prereg section Test 1, visibility tags).

  python3 670_tiles.py   -> var/round67/sheets/p1_NN.png, p2_NN.png ; data67/tile_key.json
Tiles: figure box + 15% margin, rotated head-up, random 4-letter code, random order (seed 6701).
Pass 2 = seeded 20% (seed 6702) with fresh codes.
"""
import json
import math
import random
import string
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

OUT = G.BASE / "var" / "round67" / "sheets"
OUT.mkdir(parents=True, exist_ok=True)
TILE = 300
COLS, ROWS = 4, 3


def codes(n, rng, used):
    out = []
    while len(out) < n:
        c = "".join(rng.choice(string.ascii_uppercase) for _ in range(4))
        if c not in used:
            used.add(c)
            out.append(c)
    return out


def tile(f, ims):
    if f["image"] not in ims:
        ims.clear()
        ims[f["image"]] = Image.open(G.SRC / f["image"]).convert("RGB")
    im = ims[f["image"]]
    x0, y0, x1, y1 = f["box"]
    bx, by = (x0 + x1) / 2, (y0 + y1) / 2
    half = max(x1 - x0, y1 - y0) * 0.5 * 1.15 * 1.42
    sq = im.crop((int(bx - half), int(by - half), int(bx + half), int(by + half)))
    hx, hy = f["head"]
    cx, cy = f["body"]
    rot = math.degrees(math.atan2(hx - cx, -(hy - cy)))
    sq = sq.rotate(rot, resample=Image.BICUBIC, fillcolor=(128, 128, 128))
    w = sq.size[0]
    inner = w / 1.42
    m = (w - inner) / 2
    sq = sq.crop((int(m), int(m), int(w - m), int(w - m)))
    sq.thumbnail((TILE, TILE))
    return sq


def main():
    figs = G.figures()
    rng = random.Random(6701)
    used = set()
    order = sorted(figs, key=lambda _: rng.random())
    c1 = codes(len(order), rng, used)
    rng2 = random.Random(6702)
    p2 = rng2.sample(order, round(0.2 * len(order)))
    p2 = sorted(p2, key=lambda _: rng2.random())
    c2 = codes(len(p2), rng2, used)
    key = {"pass1": {c: f["fid"] for c, f in zip(c1, order)}, "pass2": {c: f["fid"] for c, f in zip(c2, p2)}}
    json.dump(key, open(G.DATA / "tile_key.json", "w"), indent=1)
    font = ImageFont.load_default(size=22)
    for tag, fl, cl in (("p1", order, c1), ("p2", p2, c2)):
        # render tiles grouped by image for speed, then place in sheet order
        tiles, ims = {}, {}
        for f in sorted(fl, key=lambda f: f["image"]):
            tiles[f["fid"]] = tile(f, ims)
        per = COLS * ROWS
        for s in range(0, len(fl), per):
            sheet = Image.new("RGB", (COLS * (TILE + 20), ROWS * (TILE + 50)), (255, 255, 255))
            d = ImageDraw.Draw(sheet)
            for k, (f, c) in enumerate(zip(fl[s:s + per], cl[s:s + per])):
                X, Y = (k % COLS) * (TILE + 20) + 10, (k // COLS) * (TILE + 50) + 36
                t = tiles[f["fid"]]
                sheet.paste(t, (X + (TILE - t.size[0]) // 2, Y + (TILE - t.size[1]) // 2))
                d.text((X, Y - 32), c, fill=(0, 0, 0), font=font)
            sheet.save(OUT / f"{tag}_{s // per:02d}.png")
    print(len(order), len(p2))


if __name__ == "__main__":
    main()
