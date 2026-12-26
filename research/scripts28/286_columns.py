#!/usr/bin/env python3
"""Round 28 step 6 (descriptive only): the single-symbol column of f66r.

Every symbol is cropped at full resolution from the page image (boxes placed by eye from the page;
listed below with the ZL locus they belong to), shown with its ZL and v101 readings, and given a
shape class: for gallows, left element (none / bar / hook / loop, by eye, and by the round-28 feature)
and loop count; for other symbols, the ZL reading.  Repeats are then counted by ZL letter and by shape.
Writes results28/f66r_column_shapes.png/.json.  (f49v, f75v, f76r were not done: see REPORT28.)
"""
import collections
import importlib.util
import json
import sys

import cv2
import numpy as np

import common28 as C
import common_ivtff as I

spec = importlib.util.spec_from_file_location("F", C.BASE / "scripts28" / "282_feature.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
SRC = C.BASE / "library" / "manuscripts" / "voynich" / "source"

# f66r margin column: ZL line -> (y centre, x0, x1, half height) in 0119-f66r.jpg (2793 x 3707), and the
# shape of each gallows by eye (left element, loops, legs)
F66R = {16: 370, 17: 430, 18: 480, 19: 550, 20: 610, 21: 665, 22: 745, 23: 795, 24: 850, 25: 885, 26: 990, 27: 1055,
        28: 1120, 29: 1240, 30: 1300, 31: 1370, 32: 1440, 33: 1525, 34: 1610, 35: 1670, 36: 1735, 37: 1800, 38: 1870,
        39: 1940, 40: 2010, 41: 2075, 42: 2125, 43: 2175, 44: 2230, 45: 2310, 46: 2380, 47: 2440, 48: 2510, 49: 2590}
# by eye from the full-resolution crops (round-28 labeller): (left element, loops, legs)
EYE_F66R = {23: ("hook", 1, 1), 30: ("bar", 1, 1), 31: ("hook", 1, 1), 36: ("bar", 1, 1),
            40: ("loop", 2, 2), 45: ("loop", 2, 2), 48: ("loop", 2, 1)}


def xr(y):
    return (245, 385) if y < 1650 else (275, 405) if y < 2100 else (305, 435)


def gray_to_dark(c):
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
    bg = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)).astype(float)
    return (np.clip((bg - g) / np.maximum(bg, 1), 0, 1) * 255).astype(np.uint8)


def column(page_img, page, centres, xfun, eye, half=55):
    im = cv2.imread(str(SRC / page_img))
    zl = I.read_ivtff(C.BASE / I.SRC / "ZL3b-n.txt")
    gc = I.read_ivtff(C.BASE / I.SRC / "GC2a-n.txt")
    recs, tiles = [], []
    for ln, yc in centres.items():
        x0, x1 = xfun(yc)
        y0, y1 = yc - half, yc + half
        crop = im[y0:y1, x0:x1]
        z = zl.get(f"{page}.{ln}", ("", ""))[1]
        g = gc.get(f"{page}.{ln}", ("", ""))[1]
        e = eye.get(ln)
        m = F.measure(gray_to_dark(crop)) if e else {}
        shape = f"gallows {e[2]}leg/{e[1]}loop/{e[0]}" if e else f"non-gallows '{z}'"
        recs.append(dict(line=ln, zl=z, v101=g, box=[x0, y0, x1, y1], eye=dict(left=e[0], loops=e[1], legs=e[2]) if e else None,
                         feature=dict(left=m.get("left"), loops=m.get("loops"), legs=m.get("legs")) if e else None, shape=shape))
        t = cv2.resize(crop, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC)
        lab = np.full((34, t.shape[1], 3), 255, np.uint8)
        cv2.putText(lab, f"L{ln} ZL:{z} v101:{g}", (2, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        if e:
            cv2.putText(lab, f"{e[0]} {e[1]}lp {e[2]}leg", (2, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 160), 1)
        tiles.append(np.vstack([lab, t]))
    hmax = max(t.shape[0] for t in tiles)
    wmax = max(t.shape[1] for t in tiles)
    tiles = [cv2.copyMakeBorder(t, 0, hmax - t.shape[0], 0, wmax - t.shape[1] + 4, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
    while len(tiles) % 9:
        tiles.append(np.full_like(tiles[0], 255))
    sheet = np.vstack([np.hstack(tiles[i:i + 9]) for i in range(0, len(tiles), 9)])
    cv2.imwrite(str(C.R28 / f"{page}_column_shapes.png"), sheet)

    def repeats(keys):
        c = collections.Counter(keys)
        adj = sum(1 for a, b in zip(keys, keys[1:]) if a == b)
        return dict(n_symbols=len(keys), n_distinct=len(c), n_repeated_types=sum(1 for v in c.values() if v > 1),
                    n_tokens_in_repeats=sum(v for v in c.values() if v > 1), adjacent_repeats=adj, counts=dict(c.most_common()))
    gal = [r for r in recs if r["eye"]]
    out = dict(page=page, image=page_img, n=len(recs), symbols=recs,
               repeats_by_zl=repeats([r["zl"] for r in recs]), repeats_by_shape=repeats([r["shape"] if r["eye"] else r["zl"] for r in recs]),
               repeats_by_v101=repeats([r["v101"] for r in recs]),
               gallows_only=dict(by_zl=repeats([r["zl"] for r in gal]), by_shape=repeats([r["shape"] for r in gal]), by_v101=repeats([r["v101"] for r in gal])),
               note="descriptive only; boxes placed by eye; shape classes of gallows by eye (feature value shown alongside; the feature failed validation, PREREG28)")
    C.dump(C.R28 / f"{page}_column_shapes.json", out)
    return out


def main():
    o = column("0119-f66r.jpg", "f66r", F66R, xr, EYE_F66R)
    print(json.dumps({k: v for k, v in o.items() if k.startswith("repeats") or k == "gallows_only"}, indent=0)[:3000])


if __name__ == "__main__":
    main()
