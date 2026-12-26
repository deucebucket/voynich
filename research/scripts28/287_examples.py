#!/usr/bin/env python3
"""Round 28 step 7: example sheet results28/hook_examples.png.
Rows: eye-labelled crops per letter and left-element class (mapped pages); crops per v101 code for ZL f and p;
the f66r column gallows; the four tall gallows of f66v line 1.  Every tile is a full-resolution crop."""
import json

import cv2
import numpy as np

import common28 as C
import importlib.util

spec = importlib.util.spec_from_file_location("F", C.BASE / "scripts28" / "282_feature.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
SRC = C.BASE / "library" / "manuscripts" / "voynich" / "source"
T = 120          # tile size
N = 6            # tiles per row


def tile_from_dark(c, cap):
    c = 255 - c
    h, w = c.shape
    s = (T - 4) / max(h, w)
    c = cv2.resize(c, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    t = np.full((T + 14, T), 255, np.uint8)
    t[14 + (T - c.shape[0]) // 2:14 + (T - c.shape[0]) // 2 + c.shape[0], (T - c.shape[1]) // 2:(T - c.shape[1]) // 2 + c.shape[1]] = c
    cv2.putText(t, cap, (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.33, 0, 1)
    return t


def tile_from_page(img, box, cap):
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    return tile_from_dark(255 - g, cap)


def row(label, tiles):
    tiles = tiles[:N] + [np.full((T + 14, T), 255, np.uint8)] * (N - len(tiles[:N]))
    lab = np.full((T + 14, 210), 255, np.uint8)
    for k, part in enumerate(label.split("|")):
        cv2.putText(lab, part, (4, 30 + 18 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.42, 0, 1)
    return np.hstack([lab] + [np.pad(t, ((0, 0), (0, 4)), constant_values=255) for t in tiles])


def main():
    recs = C.records()
    eye = {}
    for name in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        eye.update(F.read_labels(name))
    rows = []
    for let in ("p", "f", "t", "k"):
        for cl in F.CLASSES:
            ids = [i for i, (le, lp) in sorted(eye.items()) if le == cl and recs[i]["unit"] == let]
            if ids:
                rows.append(row(f"EVA {let}|eye: {cl}|n={len(ids)} in sample", [tile_from_dark(C.full_crop(recs[i]), f"{recs[i]['line']}") for i in ids]))
    feats = {f["id"]: f for f in json.loads((C.R28 / "features.json").read_text())["records"]}
    vm = json.loads((C.R28 / "v101_vs_image.json").read_text())["matched"]
    for let, codes in (("f", ("f", "u", "w")), ("p", ("g", "j"))):
        for code in codes:
            # crops whose feature found a stem and whose tallest component fills most of the crop (fewer misaligned crops)
            ids = [m["id"] for m in vm if m["letter"] == let and m["code"] == code and m["feat"] is not None
                   and feats[m["id"]].get("h", 0) >= 0.6 * (recs[m["id"]]["crop_box"][3] - recs[m["id"]]["crop_box"][1])][:N]
            if ids:
                rows.append(row(f"EVA {let}|v101 '{code}'|(first {len(ids)} clean crops)", [tile_from_dark(C.full_crop(recs[i]), recs[i]["line"]) for i in ids]))
    f66r = json.loads((C.R28 / "f66r_column_shapes.json").read_text())["symbols"]
    img = cv2.imread(str(SRC / "0119-f66r.jpg"))
    g = [s for s in f66r if s["eye"]]
    rows.append(row("f66r margin column|gallows, ZL/v101|eye shape below", [tile_from_page(img, s["box"], f"L{s['line']} {s['zl']}/{s['v101']} {s['eye']['left']}") for s in g[:N]]))
    if len(g) > N:
        rows.append(row("f66r column (cont.)", [tile_from_page(img, s["box"], f"L{s['line']} {s['zl']}/{s['v101']} {s['eye']['left']}") for s in g[N:]]))
    img2 = cv2.imread(str(SRC / "0120-f66v.jpg"))
    # f66v line 1, the four tall gallows (boxes by eye on 0120-f66v.jpg, 2997 x 3769)
    b66v = [((1040, 330, 1180, 490), "okeodof f/u bar"), ((1480, 330, 1620, 490), "ychoopy p/j"),
            ((1630, 330, 1770, 490), "opch p/j"), ((2120, 330, 2260, 490), "sheefy f/u bar")]
    rows.append(row("f66v line 1|ZL/v101", [tile_from_page(img2, b, cap) for b, cap in b66v]))
    sheet = np.vstack(rows)
    cv2.imwrite(str(C.R28 / "hook_examples.png"), sheet)
    print(sheet.shape)


if __name__ == "__main__":
    main()
