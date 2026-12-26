#!/usr/bin/env python3
"""Round 78 step 1 (prereg section B.1): polar unrolls of every diagram that carries ZL circle text, for the
by-eye reading of ring bands and drawn markers recorded in data78/ring_bands.json.

    python3 scripts78/781_ring_geometry.py            # writes results78/unrolls/<diagram>.png + diagrams.json
Rows = radius (px of the source image, increasing downward), columns = angle clockwise from 12 o'clock."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
import lib78 as G

W39 = json.load(open(G.BASE / "results39/wheels.json"))
# ZL page -> round-39 wheel key (round 64: 0127 wheel is ZL f70v2 Pisces, 0131 left wheel is ZL f72v3 Leo, etc.)
ZOD = {"f70v2": "f70v1", "f70v1": "f70v2", "f71r": "f71r", "f71v": "f71v", "f72r1": "f72r1", "f72r2": "f72r2",
       "f72r3": "f72r3", "f72v3": "f72v1", "f72v2": "f72v2", "f72v1": "f72v3", "f73r": "f73r", "f73v": "f73v"}
ROS_IMG = "0158-85v-and-86r-foldout.jpg"
# rosette ZL circle line -> rosette cell (round 65 RING_CIRCLE); centres as fractions (round 65 CENTRE)
ROS_RING = {2: 1, 20: 4, 35: 7, 47: 2, 62: 5, 87: 8, 94: 3, 122: 6, 133: 9}
ROS_C = {1: (0.236, 0.191), 4: (0.554, 0.167), 7: (0.821, 0.187), 2: (0.236, 0.506), 5: (0.543, 0.506),
         8: (0.821, 0.498), 3: (0.243, 0.787), 6: (0.536, 0.794), 9: (0.821, 0.802)}


def diagrams():
    out = {}
    for pg in ["f57v", "f67r1", "f68r1", "f68r2", "f68r3", "f68v1", "f68v2", "f68v3", "f69r", "f69v", "f70r1", "f70r2"]:
        w = W39[pg]
        out[pg] = dict(page=pg, image=w["file"], centre=list(w["centre_full"]), src="results39 " + pg)
    for pg, k in ZOD.items():
        w = W39[k]
        out[pg] = dict(page=pg, image=w["file"], centre=list(w["centre_full"]), src="results39 " + k)
    # f85r2 / f86v4 on 0156, centres read by eye off a 1000 px view (x7.754), refined in ring_bands.json
    out["f85r2"] = dict(page="f85r2", image="0156-85r-part-86v-part-part-of-85-86-foldout.jpg", centre=[1822, 1745], src="eye 0156 left")
    out["f86v4"] = dict(page="f86v4", image="0156-85r-part-86v-part-part-of-85-86-foldout.jpg", centre=[4187, 1721], src="eye 0156 middle")
    Wd, Hd = 7925, 7268
    for ln, cell in ROS_RING.items():
        fx, fy = ROS_C[cell]
        out[f"fRos-{cell}"] = dict(page="fRos", image=ROS_IMG, centre=[fx * Wd, fy * Hd], src=f"round65 CENTRE cell {cell}")
    return out


def render(d, r0, r1, path, dr=2.0):
    im = G.load_gray(d["image"])
    P, rr = G.unroll(im, d["centre"][0], d["centre"][1], r0, r1, dr=dr)
    P = np.nan_to_num(P, nan=0.0)
    img = Image.fromarray(P.clip(0, 255).astype(np.uint8)).convert("RGB")
    pad = 60
    can = Image.new("RGB", (img.width + 2 * pad, img.height + 30), "white")
    can.paste(img, (pad, 30))
    dw = ImageDraw.Draw(can)
    for r in range(int(np.ceil(r0 / 50) * 50), int(r1), 50):
        y = 30 + int((r - r0) / dr)
        dw.line([(pad - 8, y), (pad, y)], fill="red")
        dw.line([(pad + img.width, y), (pad + img.width + 8, y)], fill="red")
        if r % 100 == 0:
            dw.text((2, y - 6), str(r), fill="red")
            dw.text((pad + img.width + 10, y - 6), str(r), fill="red")
    for a in range(0, 360, 15):
        x = pad + int(a / 0.25)
        dw.line([(x, 18), (x, 30)], fill="blue")
        if a % 30 == 0:
            dw.text((x + 2, 2), str(a), fill="blue")
    can.save(path)


if __name__ == "__main__":
    out = G.RES / "unrolls"; out.mkdir(exist_ok=True)
    D = diagrams()
    only = sys.argv[1:]
    # centre refinement (sharpest concentric profile), on the half-resolution image
    for k, d in D.items():
        if only and k not in only:
            continue
        im = G.load_gray(d["image"])[::2, ::2]
        r0, r1 = (40, 330) if k.startswith("fRos") else (150, 700)
        x, y, s = G.refine_centre(im, d["centre"][0] / 2, d["centre"][1] / 2, r0, r1, span=100, steps=(10, 3, 1))
        d["centre_start"] = d["centre"]
        d["centre"] = [float(2 * x), float(2 * y)]
        d["centre_score"] = s
    if not only:
        json.dump(D, open(G.RES / "diagrams.json", "w"), indent=1)
    for k, d in D.items():
        if only and k not in only:
            continue
        if k.startswith("fRos"):
            render(d, 60, 700, out / f"{k}.png", dr=1.0)
        else:
            render(d, 150, 1450, out / f"{k}.png", dr=2.0)
        print(k)
