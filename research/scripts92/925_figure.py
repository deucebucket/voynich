#!/usr/bin/env python3
"""Round 92 figure: results92/twins.png.  One row per twin pair (Voynich core and extended, master level, clean; crop-level
twins with a real-crop example), plus the Latin positive control (Liberation Sans).  Columns: A, B, A transformed, overlay
(A transformed red, B blue, both black where they agree)."""
import json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib92 as L

C = 120


def fit(mask, size=C - 16):
    m = np.asarray(mask) > 0
    ys, xs = np.nonzero(m)
    out = np.zeros((C, C), bool)
    if not len(ys): return out
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8) * 255
    h, w = m.shape; s = size / max(h, w)
    r = cv2.resize(m, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA) > 90
    y0, x0 = (C - r.shape[0]) // 2, (C - r.shape[1]) // 2
    out[y0:y0 + r.shape[0], x0:x0 + r.shape[1]] = r
    return out


def tidx(transform):
    mir = transform.startswith("mirror"); ang = int(transform.split("rot")[1])
    return L.TRANSFORMS.index((1 if mir else 0, ang))


def panel(m, color=(0, 0, 0)):
    im = np.full((C, C, 3), 255, np.uint8); im[m] = color; return im


def overlay(a, b):
    im = np.full((C, C, 3), 255, np.uint8)
    im[a & ~b] = (220, 40, 40); im[b & ~a] = (40, 80, 220); im[a & b] = (0, 0, 0); return im


def main():
    tw = json.loads((L.OUT / "twins.json").read_text()); cr = json.loads((L.OUT / "crops.json").read_text())
    tx = json.loads((L.OUT / "text.json").read_text())
    vm = {g["name"]: g for g in L.voynich_masters()}
    z = np.load(L.OUT / "crops.npz")
    status = {frozenset((t["a"], t["b"])): t["status"] for t in tx["twins"]}
    rows = []
    for scope in ("core", "extended"):
        seen = set()
        for r in tw["voynich"]["clean"][scope]["twins"]:
            key = frozenset((r["a"], r["b"]))
            if scope == "extended" and any(frozenset((q["a"], q["b"])) == key for q in tw["voynich"]["clean"]["core"]["twins"]): continue
            sa, sb = L.prep(vm[r["a"]]["mask"]), L.prep(vm[r["b"]]["mask"])
            st = status.get(frozenset((L.label(r["a"]), L.label(r["b"]))), "") if scope == "core" else "extended set; tiers %s / %s" % (vm[r["a"]]["tier"], vm[r["b"]]["tier"])
            rows.append(("%s: %s vs %s" % (scope, L.label(r["a"]), L.label(r["b"])), "%s is %s %s  ratio %.2f  %s" % (L.label(r["b"]), L.label(r["a"]), r["words"], r["ratio"], st), sa, sb, r["transform"]))
    for r in cr["clean"]["twins"]:
        a, b = r["a"], r["b"]
        rows.append(("crops: %s vs %s" % (a, b), "crop-median: %s is %s %s  ratio %.2f  TI %.2f" % (b, a, r["words"], r["ratio"], r["TI"]), L.prep(z[a][0]), L.prep(z[b][0]), r["transform"]))
    lat = L.latin_sets()["latin_lower_LiberationSans-Regular"]
    ctl = json.loads((L.OUT / "controls.json").read_text())["G1"]["clean"]["inventories"]["latin_lower_LiberationSans-Regular"]["twins"]
    for r in ctl[:6]:
        sa = lat[1][lat[0].index(r["a"])]; sb = lat[1][lat[0].index(r["b"])]
        rows.append(("control Latin: %s vs %s" % (r["a"], r["b"]), "%s is %s %s  ratio %.2f" % (r["b"], r["a"], r["words"], r["ratio"]), sa, sb, r["transform"]))
    W = 4 * C + 760; H = len(rows) * (C + 8) + 40
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    try: font = ImageFont.truetype(L.S.font_for("LiberationSans-Regular.ttf"), 15)
    except Exception: font = ImageFont.load_default()
    d.text((8, 8), "Round 92: rotation / mirror twins (A | B | A transformed | overlay: red = A transformed only, blue = B only, black = both)", fill="black", font=font)
    y = 36
    for title, sub, sa, sb, tr in rows:
        ta = L.transform(sa, tidx(tr))
        A, B, TA = fit(sa), fit(sb), fit(ta)
        strip = np.hstack([panel(A), panel(B), panel(TA, (200, 30, 30)), overlay(TA, B)])
        img.paste(Image.fromarray(strip), (0, y))
        d.rectangle([0, y, 4 * C - 1, y + C - 1], outline=(200, 200, 200))
        d.text((4 * C + 10, y + 30), title, fill="black", font=font); d.text((4 * C + 10, y + 54), sub, fill=(60, 60, 60), font=font)
        y += C + 8
    img.save(L.OUT / "twins.png", optimize=True)
    print("rows", len(rows))


if __name__ == "__main__":
    main()
