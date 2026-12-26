#!/usr/bin/env python3
"""Round 64 step 1: merge the by-eye inventories (data64/inventory_<panel>.json) into figure records with geometry;
rotated head-up crops (results64/crops/<fid>.png); verification overlays (results64/overlay/<panel>.jpg).
Ring = the inventory's ring band; angle clockwise from 12 o'clock; position index = rank by angle in the ring.
Posture is computed from geometry: angle between (body->head) and the outward radial direction:
<= 45 deg upright, >= 135 inverted, else sideways."""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib64 import *

RING_ORDER = {"outer": 0, "middle": 1, "inner": 2}

def angdiff(a, b):
    return abs((a - b + 180) % 360 - 180)

def main():
    figs = []
    (OUT / "crops").mkdir(exist_ok=True); (OUT / "overlay").mkdir(exist_ok=True)
    f = ImageFont.load_default(size=40)
    for p, d in PANEL.items():
        inv = json.load(open(DAT / f"inventory_{p}.json"))
        cx, cy = inv["centre"]
        im = Image.open(SRC / d["image"]).convert("RGB")
        rows = []
        ed = json.load(open(OUT / "inventory_edits.json"))["ring_relabel"]
        for g in inv["figures"]:
            if p in ed["panels"] and g["ring"] == "outer" and math.hypot(g["body"][0] - cx, g["body"][1] - cy) <= ed["radius_px"]:
                g["ring"] = "middle"
        for k, g in enumerate(inv["figures"]):
            bx, by = g["body"]; hx, hy = g["head"]
            ang, rad = polar(cx, cy, bx, by)
            # posture
            out_dir = math.degrees(math.atan2(bx - cx, -(by - cy)))
            head_dir = math.degrees(math.atan2(hx - bx, -(hy - by)))
            dev = angdiff(out_dir, head_dir)
            post = "upright" if dev <= 45 else ("inverted" if dev >= 135 else "sideways")
            rows.append(dict(panel=p, sign=d["sign"], ring=g["ring"], angle=round(ang, 2), rad=round(rad, 1),
                             head=g["head"], body=g["body"], box=g["box"], star=g.get("star"), star_box=g.get("star_box"),
                             posture=post, head_dev=round(dev, 1), inv_note=g.get("note", "")))
        rings = sorted({r["ring"] for r in rows}, key=lambda r: RING_ORDER[r])
        for rg in rings:
            R = sorted([r for r in rows if r["ring"] == rg], key=lambda r: r["angle"])
            for i, r in enumerate(R):
                r["pos"] = i; r["ring_n"] = len(R)
                r["fid"] = f"{p}_{rg[0]}{i:02d}"
        # ring radius check: mean radius per ring
        for rg in rings:
            rr = [r["rad"] for r in rows if r["ring"] == rg]
            print(p, rg, len(rr), "mean rad", round(sum(rr) / len(rr)), "min", round(min(rr)), "max", round(max(rr)))
        figs += rows
        # crops (a red ring marks the head of the figure to describe, a cyan cross its star)
        for r in rows:
            x0, y0, x1, y1 = r["box"]
            pts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
            if r["star_box"]:
                a0, b0, a1, b1 = r["star_box"]; pts += [(a0, b0), (a1, b0), (a0, b1), (a1, b1)]
            bx, by = r["body"]; hx, hy = r["head"]
            half = int(max(math.hypot(px - bx, py - by) for px, py in pts) * 1.08) + 20
            ox, oy = int(bx - half), int(by - half)
            sq = im.crop((ox, oy, int(bx + half), int(by + half))); dm = ImageDraw.Draw(sq)
            rr = 115; dm.ellipse([hx - ox - rr, hy - oy - rr, hx - ox + rr, hy - oy + rr], outline=(230, 0, 0), width=5)
            if r["star"]:
                sx, sy = r["star"][0] - ox, r["star"][1] - oy
                dm.line([sx - 30, sy, sx + 30, sy], fill=(0, 200, 230), width=6); dm.line([sx, sy - 30, sx, sy + 30], fill=(0, 200, 230), width=6)
            rot = math.degrees(math.atan2(hx - bx, -(hy - by)))  # head direction, clockwise from up
            sq = sq.rotate(rot, resample=Image.BICUBIC, fillcolor=(128, 128, 128))  # PIL rotates counter-clockwise
            sq.thumbnail((420, 420)); sq.save(OUT / "crops" / f"{r['fid']}.png")
        dr = ImageDraw.Draw(im)
        for r in rows:
            col = {"outer": (255, 0, 0), "middle": (0, 160, 0), "inner": (0, 0, 255)}[r["ring"]]
            dr.rectangle(r["box"], outline=col, width=6)
            dr.line([*r["body"], *r["head"]], fill=col, width=6)
            if r["star"]:
                dr.line([*r["body"], *r["star"]], fill=(255, 140, 0), width=4)
            dr.text((r["box"][0], r["box"][1] - 44), r["fid"].split("_")[1], fill=col, font=f)
        dr.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(255, 0, 255))
        Rm = max(r["rad"] for r in rows) * 1.3
        c = im.crop((int(max(0, cx - Rm)), int(max(0, cy - Rm)), int(min(im.size[0], cx + Rm)), int(min(im.size[1], cy + Rm))))
        c.thumbnail((1500, 1500)); c.save(OUT / "overlay" / f"{p}.jpg", quality=85)
    json.dump(figs, open(OUT / "figures_geom.json", "w"), indent=1)
    print("figures", len(figs))

if __name__ == "__main__":
    main()
