#!/usr/bin/env python3
"""Round 35 step 2: image crops for every boxed odd-glyph occurrence, plus a reference sample of
ordinary bench gallows (cth ckh cph cfh) and paragraph-first-line gallows (p f, a few k t).

Odd glyphs: cut from the page image (results35/locations.json boxes, read by eye with
scripts35/351_locate.py), darkness map with a local background, ink components belonging to the box
kept, rotated upright where the box record has 'rot' (ring text), then size-normalised (ink box
scaled to fit, aspect kept) on a 96 x 96 canvas.
Reference sample: round-28 full-resolution gallows crops (results28/gallows_crops.npz, gallows_meta.json),
re-thresholded and normalised the same way.
Writes results35/crops.npz (ids, norm 96x96 float, view 160x160 uint8 for sheets) and results35/crops_meta.json.
"""
import json
import random

import cv2
import numpy as np
from PIL import Image

import common35 as C

Image.MAX_IMAGE_PIXELS = None
REF_N = {"cth": 10, "ckh": 10, "cph": 16, "cfh": 16}
REF_FIRST = {"p": 12, "f": 12, "k": 5, "t": 5}
VIEW = 160


def view_img(gray_or_dark, mask=None, dark=False):
    """160 x 160 display tile: ink box (with a small margin) scaled to fit, dark ink on white."""
    d = gray_or_dark.astype(np.float32)
    if not dark:
        d = 255 - d
    m = mask if mask is not None else d > 0.4 * d.max()
    ys, xs = np.nonzero(m)
    if len(ys):
        mg = 4
        d = d[max(0, ys.min() - mg):ys.max() + mg + 1, max(0, xs.min() - mg):xs.max() + mg + 1]
    d = d - np.percentile(d, 5)
    d = np.clip(d / max(1e-3, np.percentile(d, 99.5)), 0, 1)
    h, w = d.shape
    s = (VIEW - 8) / max(h, w)
    r = cv2.resize(d, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
    out = np.zeros((VIEW, VIEW), np.float32)
    y0, x0 = (VIEW - r.shape[0]) // 2, (VIEW - r.shape[1]) // 2
    out[y0:y0 + r.shape[0], x0:x0 + r.shape[1]] = r
    return (255 - out * 255).astype(np.uint8)


def rotate(a, deg, fill):
    if not deg:
        return a
    h, w = a.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    c, s = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * s + w * c), int(h * c + w * s)
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=fill)


def odd_crop(rec):
    x0, y0, x1, y1 = rec["box"]
    pad = 40
    im = Image.open(C.IMG / rec["img"]).convert("L")
    X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
    g = np.asarray(im.crop((X0, Y0, x1 + pad, y1 + pad)), np.float32)
    d, ink = C.ink_mask(g)
    ink = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    bx0, by0, bx1, by1 = x0 - X0 - 3, y0 - Y0 - 3, x1 - X0 + 3, y1 - Y0 + 3
    inbox = np.zeros_like(ink, bool)
    inbox[max(0, by0):by1, max(0, bx0):bx1] = True
    keep = np.zeros_like(ink, bool)
    for i in range(1, n):
        comp = lab == i
        a = comp.sum()
        if a < 12:
            continue
        if (comp & inbox).sum() >= 0.5 * a:
            keep |= comp
    keep &= inbox
    dk = np.where(keep, d, 0)
    rot = rec.get("rot", 0)
    if rot:
        keep = rotate(keep.astype(np.uint8), rot, 0) > 0
        dk = rotate(dk.astype(np.float32), rot, 0)
    return C.normalise(keep), view_img(dk * 255, keep, dark=True)


def isolate(m):
    """keep the gallows: the tallest ink component crossing the crop's central column, plus pieces
    lying mostly inside its horizontal extent (pen-lifted loops, the c / h of a bench); neighbours
    outside its extent and other lines are dropped."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    W = m.shape[1]
    cand = [i for i in range(1, n) if st[i, 0] <= W * 0.6 and st[i, 0] + st[i, 2] >= W * 0.4]
    if not cand:
        return m
    b = max(cand, key=lambda i: st[i, 3])
    x0, x1, y0, y1 = st[b, 0], st[b, 0] + st[b, 2], st[b, 1], st[b, 1] + st[b, 3]
    keep = lab == b
    for i in range(1, n):
        if i == b or st[i, 4] < 10:
            continue
        cx0, cw, cy0, ch = st[i, 0], st[i, 2], st[i, 1], st[i, 3]
        ov = max(0, min(cx0 + cw, x1) - max(cx0, x0))
        if ov >= 0.6 * cw and cy0 + ch / 2 >= y0 - 2 and cy0 + ch / 2 <= y1 + 2:
            keep |= lab == i
    return keep


def main():
    occ = {o["id"]: o for o in json.loads((C.R35 / "occurrences.json").read_text())["occurrences"]}
    loc = json.loads(C.LOC.read_text())
    ids, norm, views, meta = [], [], [], []
    for oid, rec in sorted(loc.items()):
        if rec["conf"] == "none" or oid not in occ:
            continue
        o = occ[oid]
        nm, vw = odd_crop(rec)
        if nm.sum() < 5:
            print("empty crop", oid)
            continue
        ids.append(oid); norm.append(nm); views.append(vw)
        meta.append(dict(id=oid, source="odd", code=o["code"], kind=o["kind"], label=o["code"], page=o["page"],
                         locus=o["locus"], line_type=o["line_type"], para_first=o["para_first"],
                         line_initial=o["line_initial"], in_bench=o["in_bench"], unit=o["unit"],
                         unit_index=o["unit_index"], word_index=o["word_index"], zl_word=o["zl_word"],
                         rf_word=o["rf_word"], gc_word=o["gc_word"], img=rec["img"], box=rec["box"],
                         conf=rec["conf"], note=rec.get("note", ""), rot=rec.get("rot", 0)))
    # reference sample
    g = json.loads((C.BASE / "results28" / "gallows_meta.json").read_text())["records"]
    imgs = np.load(C.BASE / "results28" / "gallows_crops.npz")["imgs"]
    rng = random.Random(C.SEED)
    pick = []
    for u, n in REF_N.items():
        pool = [r for r in g if r["unit"] == u]
        pick.append((n, rng.sample(pool, len(pool))))
    for u, n in REF_FIRST.items():
        pool = [r for r in g if r["unit"] == u and r["par_first_line"]]
        pick.append((n, rng.sample(pool, len(pool))))
    labels = {}
    for fn in ("eye_labels_tuning.txt", "eye_labels_heldout.txt"):
        for ln in open(C.BASE / "results28" / fn):
            if ln.strip() and not ln.startswith("#"):
                labels[int(ln.split()[0])] = ln.split()[1]
    chosen = []
    for n, pool in pick:   # first n in seeded order that pass: not eye-labelled unreadable, tall, not a smudge
        k = 0
        for r in pool:
            if k >= n:
                break
            if labels.get(r["id"]) == "U":
                continue
            a = imgs[r["id"]].astype(np.float32)
            v = a[a > 0]
            thr = max(0.35 * np.percentile(v, 99), 25) if v.size else 60
            m = isolate(cv2.morphologyEx((a > thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0)
            ys, xs = np.nonzero(m)
            if not len(ys) or ys.max() - ys.min() < 0.45 * a.shape[0]:
                continue
            if m.sum() > 0.45 * (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1):
                continue
            chosen.append(r); k += 1
    for r in chosen:
        a = imgs[r["id"]].astype(np.float32)
        v = a[a > 0]
        thr = max(0.35 * np.percentile(v, 99), 25) if v.size else 60
        m = cv2.morphologyEx((a > thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
        m = isolate(m)
        rid = f"ref:{r['unit']}:{r['page']}:{r['line']}:{r['id']}"
        ids.append(rid); norm.append(C.normalise(m)); views.append(view_img(a, m, dark=True))
        meta.append(dict(id=rid, source="ref", code=None, label=r["unit"], page=r["page"], locus=r["line"],
                         para_first=r["par_first_line"], line_initial=r["pos"] == 0 and r["word_i"] == 0,
                         in_bench=r["unit"] in ("cth", "ckh", "cph", "cfh"), unit=r["unit"], zl_word=r["word"],
                         r28_id=r["id"]))
    np.savez_compressed(C.R35 / "crops.npz", ids=np.array(ids), norm=np.array(norm, np.float32),
                        views=np.array(views, np.uint8))
    C.dump(C.R35 / "crops_meta.json", dict(note="scripts35/352_crops.py", n=len(ids),
                                           n_odd=sum(m["source"] == "odd" for m in meta), records=meta))
    print(len(ids), "crops;", sum(m["source"] == "odd" for m in meta), "odd-glyph occurrences")


if __name__ == "__main__":
    main()
