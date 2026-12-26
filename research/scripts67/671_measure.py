#!/usr/bin/env python3
"""Round 67 Test 1 measurement (prereg: Geometry, Measure, negative-control placements).

  python3 671_measure.py  -> results67/patches.json, var/round67/patch_arrays.npz,
                             results67/patches_random.json (30 random-placement seeds 6740-6769)
"""
import json
import random
import sys
from collections import defaultdict

import numpy as np
from PIL import Image

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

VAR = G.BASE / "var" / "round67"
VAR.mkdir(parents=True, exist_ok=True)


def lab_at(img, x, y):
    H, W = img.shape[:2]
    xi = np.rint(x).astype(int)
    yi = np.rint(y).astype(int)
    inside = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
    if inside.mean() < 0.9:
        return None
    xi = np.clip(xi, 0, W - 1)
    yi = np.clip(yi, 0, H - 1)
    return G.srgb_to_lab(img[yi, xi])


def vellum(img, f):
    T, u, v, h = G.geometry(f)
    bx, by = f["body"]
    r = 0.75 * h
    H, W = img.shape[:2]
    x0, x1 = int(max(0, bx - r)), int(min(W, bx + r))
    y0, y1 = int(max(0, by - r)), int(min(H, by + r))
    win = img[y0:y1:2, x0:x1:2].reshape(-1, 3)
    if len(win) < 50:
        return None
    return float(np.percentile(G.srgb_to_lab(win)[:, 0], 90))


def haze(lab, Lv):
    L = lab[..., 0]
    C = np.hypot(lab[..., 1], lab[..., 2])
    ink = L < Lv - 45
    paint = C >= 14
    hz = ~ink & ~paint
    out = {"ink_share": float(ink.mean()), "haze_px_share": float(hz.mean())}
    out["haze"] = float(np.clip(Lv - L[hz], 0, 45).mean()) if hz.mean() >= 0.3 else None
    return out


def inside_box(pt, b, grow=0.10):
    w, hgt = b[2] - b[0], b[3] - b[1]
    return (b[0] - grow * w <= pt[0] <= b[2] + grow * w) and (b[1] - grow * hgt <= pt[1] <= b[3] + grow * hgt)


def patch_rect(f, c):
    x, y = G.sample_coords(f, c)
    return [x.min(), y.min(), x.max(), y.max()]


def overlaps(r, b):
    return not (r[2] < b[0] or r[0] > b[2] or r[3] < b[1] or r[1] > b[3])


def bg_centre(f, region, boxes, W, H):
    cands = []
    for sgn in (+1, -1):
        c = G.patch_centre(f, region, sgn * G.BG_SHIFT)
        if not (0 <= c[0] < W and 0 <= c[1] < H):
            continue
        if any(inside_box(c, b) for b in boxes):
            continue
        r = patch_rect(f, c)
        cands.append((sum(overlaps(r, b) for b in boxes), -sgn, c))
    if not cands:
        return None
    return sorted(cands, key=lambda t: (t[0], t[1]))[0][2]


def measure(img, f, boxes, keep=False):
    H, W = img.shape[:2]
    Lv = vellum(img, f)
    rec = {"fid": f["fid"], "Lv": Lv, "h": G.geometry(f)[3], "regions": {}}
    arrays = {}
    if Lv is None:
        return rec, arrays
    for reg in G.REGIONS:
        c = G.patch_centre(f, reg)
        lab = lab_at(img, *G.sample_coords(f, c))
        r = {"fig": haze(lab, Lv) if lab is not None else None}
        bc = bg_centre(f, reg, boxes, W, H)
        blab = lab_at(img, *G.sample_coords(f, bc)) if bc is not None else None
        r["bg"] = haze(blab, Lv) if blab is not None else None
        if r["fig"] and r["bg"] and r["fig"]["haze"] is not None and r["bg"]["haze"] is not None:
            r["D"] = r["fig"]["haze"] - r["bg"]["haze"]
            r["D_ink"] = r["fig"]["ink_share"] - r["bg"]["ink_share"]
        else:
            r["D"] = None
            r["D_ink"] = None
        rec["regions"][reg] = r
        if keep and reg in ("pelvis", "chest") and lab is not None:
            arrays[f"{f['fid']}|{reg}"] = lab.astype(np.float32)
            if r["bg"]:
                arrays[f"{f['fid']}|{reg}|bghaze"] = np.array([r["bg"]["haze"] if r["bg"]["haze"] is not None else np.nan])
    return rec, arrays


def translated(f, dx, dy):
    g = dict(f)
    g["box"] = [f["box"][0] + dx, f["box"][1] + dy, f["box"][2] + dx, f["box"][3] + dy]
    g["head"] = [f["head"][0] + dx, f["head"][1] + dy]
    g["body"] = [f["body"][0] + dx, f["body"][1] + dy]
    return g


def main():
    figs = G.figures()
    by_img = defaultdict(list)
    for f in figs:
        by_img[f["image"]].append(f)
    recs, arrays = [], {}
    rand = {s: [] for s in range(6740, 6770)}
    for name in sorted(by_img):
        img = np.asarray(Image.open(G.SRC / name).convert("RGB"))
        H, W = img.shape[:2]
        fl = by_img[name]
        boxes = [f["box"] for f in fl]
        for f in fl:
            rec, arr = measure(img, f, boxes, keep=True)
            rec.update({"section": f["section"], "page": f["page"], "image": name})
            recs.append(rec)
            arrays.update(arr)
        # negative control: random placements (seeded per seed and image)
        for s in rand:
            rng = random.Random(f"{s}|{name}")
            for f in fl:
                bw, bh = f["box"][2] - f["box"][0], f["box"][3] - f["box"][1]
                ok = None
                for _ in range(200):
                    nx0 = rng.uniform(0.1 * W, 0.9 * W - bw)
                    ny0 = rng.uniform(0.1 * H, 0.9 * H - bh)
                    g = translated(f, nx0 - f["box"][0], ny0 - f["box"][1])
                    grown = [[b[0] - 0.1 * (b[2] - b[0]), b[1] - 0.1 * (b[3] - b[1]),
                              b[2] + 0.1 * (b[2] - b[0]), b[3] + 0.1 * (b[3] - b[1])] for b in boxes]
                    if not any(overlaps(g["box"], b) for b in grown):
                        ok = g
                        break
                if ok is None:
                    continue
                rec, _ = measure(img, ok, boxes)
                rand[s].append({"fid": f["fid"], "D": {k: v["D"] for k, v in rec["regions"].items()},
                                "raw": {k: (v["fig"]["haze"] if v["fig"] else None) for k, v in rec["regions"].items()}})
        print(name, len(fl), flush=True)
    json.dump(recs, open(G.RES / "patches.json", "w"), indent=0)
    json.dump({str(k): v for k, v in rand.items()}, open(G.RES / "patches_random.json", "w"))
    np.savez_compressed(VAR / "patch_arrays.npz", **arrays)
    print(len(recs))


if __name__ == "__main__":
    main()
