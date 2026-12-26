#!/usr/bin/env python3
"""Interline joins on the text-only pages with own line detection (issue #181; replaces the automatic-geometry census in
interline_joins.py, whose line boxes are wrong on pages with drawings).  Exploratory, CPU.

Pages: f66r, f76r (illustration type T, image in the library).  Ink = darkness above the page background (blur 25),
threshold max(0.45 x p99.7, 25), green / blue paint dropped.  Lines: the row profile of the ink inside the text block (the
columns holding most of the ink), smoothed, peaks one pitch apart (pitch from the autocorrelation).  For each consecutive pair
of detected lines, a JOIN is a strict connected component (area 40-2500) with ink in both core bands (+-0.15 pitch around each
line centre) and >= 10 bridging pixels in the rows between them.  Types: VERTICAL / DIAGONAL by the bridge's principal axis
(28 deg from vertical); 'loop_upper' / 'loop_lower' = a closed hole (>= 12 px) in the component's part inside that core band
near the bridge -- NOT USED: the test fired on neighbouring letters in every tile (fields are null); whether a stem ends in a loop is
judged by eye on the sheet.
All joins are listed on a contact sheet and classified by eye there (the JSON carries the automatic type; 'eye' is added by hand).
Usage: python3 tools/glyphs/interline_text_pages.py run|sheet
"""
import json, math, sys, re, glob
from pathlib import Path
import numpy as np, cv2
BASE = Path(__file__).resolve().parent.parent.parent
CANON = BASE / "results30" / "canon"
SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
PAGES = ["f66r", "f76r"]       # f1r dropped: the line detector fails on its layout (pitch / columns)
cv2.setNumThreads(2)


def load_ink(page):
    fn = sorted(glob.glob(str(SRC / f"*-{page}.jpg")))[0]
    im = cv2.imread(fn); gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    r, g, b = [im[:, :, i].astype(np.int16) for i in (2, 1, 0)]
    d = np.clip(cv2.GaussianBlur(gray, (0, 0), 25) - gray, 0, None); d[(g > r + 8) | (b > r + 4)] = 0
    return im, d


def lines_of(d):
    thr = max(0.45 * np.percentile(d, 99.7), 25.0)
    ink = cv2.morphologyEx((d > thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    colp = ink.sum(0).astype(float); colp = cv2.GaussianBlur(colp.reshape(1, -1), (0, 0), 15).ravel()
    W = len(colp); lo, hi = int(.12 * W), int(.88 * W)
    xs = np.nonzero(colp[lo:hi] > 0.35 * colp[lo:hi].max())[0] + lo; x0, x1 = int(xs.min()), int(xs.max())
    rowp = ink[:, x0:x1].sum(1).astype(float); sm = cv2.GaussianBlur(rowp.reshape(-1, 1), (0, 0), 5).ravel()
    ac = np.correlate(sm - sm.mean(), sm - sm.mean(), "full")[len(sm) - 1:]
    pitch = int(np.argmax(ac[30:140]) + 30)
    cy = []
    for y in range(3, len(sm) - 3):
        if sm[y] == sm[max(0, y - int(pitch * .6)):y + int(pitch * .6)].max() and sm[y] > 0.35 * np.percentile(sm, 99):
            cy.append(y)
    return thr, ink, (x0, x1), pitch, cy


def stage_run():
    out = []; stats = {}
    for page in PAGES:
        im, d = load_ink(page); thr, ink, (x0, x1), pitch, cy = lines_of(d)
        pairs = [(a, b) for a, b in zip(cy, cy[1:]) if 0.75 * pitch <= b - a <= 1.5 * pitch]
        stats[page] = dict(pitch=pitch, n_lines=len(cy), n_pairs=len(pairs), text_cols=[x0, x1])
        n, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
        core = int(0.15 * pitch)
        for a, b in pairs:
            ids = set(np.unique(lab[a - core:a + core, x0:x1])) & set(np.unique(lab[b - core:b + core, x0:x1])) - {0}
            for i in ids:
                if not (40 <= st[i, cv2.CC_STAT_AREA] <= 2500):
                    continue
                m = lab == i
                ga, gb = int(a + core + 0.1 * pitch), int(b - core - 0.1 * pitch)
                ys, xs = np.nonzero(m[ga:gb])
                if len(ys) < 10:
                    continue
                pts = np.stack([xs, ys], 1).astype(float); pts -= pts.mean(0)
                w_, v_ = np.linalg.eigh(np.cov(pts.T)); ax = v_[:, 1]
                ang = math.degrees(math.atan2(abs(ax[0]), abs(ax[1]))); bx = float(xs.mean())
                def hole(c):
                    sub = m[c - core - 2:c + core + 2, max(0, int(bx) - 28):int(bx) + 28].astype(np.uint8)
                    if not sub.any(): return False
                    fl = cv2.floodFill(np.pad(1 - sub, 1).copy(), None, (0, 0), 2)[1][1:-1, 1:-1]
                    return bool((fl == 1).sum() >= 12)
                lu = ll = None            # the hole test fired on neighbouring letters in every tile: dropped, loops are judged by eye
                typ = "DIAGONAL" if ang >= 28 else "VERTICAL"
                out.append(dict(page=page, upper_cy=a, lower_cy=b, x=round(bx, 1), type=typ, angle=round(ang, 1), loop_upper=lu, loop_lower=ll,
                                area=int(st[i, cv2.CC_STAT_AREA]),
                                bridge_px=int(len(ys)), comp_bbox=[int(st[i, 0]), int(st[i, 1]), int(st[i, 2]), int(st[i, 3])]))
        print(page, stats[page], sum(1 for o in out if o["page"] == page), flush=True)
    (CANON / "interline_text_pages.json").write_text(json.dumps(dict(method=__doc__, pages=stats, joins=out), indent=1))


def stage_sheet():
    D = json.loads((CANON / "interline_text_pages.json").read_text()); tiles = []
    for k, o in enumerate(D["joins"]):
        im = cv2.imread(sorted(glob.glob(str(SRC / f"*-{o['page']}.jpg")))[0]); x, y, w, h = o["comp_bbox"]
        cx = int(x + o["x"] * 0 + w / 2); pitch = D["pages"][o["page"]]["pitch"]
        c = im[max(0, o["upper_cy"] - int(.6 * pitch)):o["lower_cy"] + int(.6 * pitch), max(0, cx - 70):cx + 70].copy()
        c = cv2.resize(c, None, fx=2.2, fy=2.2, interpolation=cv2.INTER_CUBIC)
        col = (0, 0, 255) if o["type"] == "VERTICAL" else (200, 0, 0)
        cv2.putText(c, f"#{k + 1} {o['page']} {o['type'][:4]}", (2, 14), cv2.FONT_HERSHEY_SIMPLEX, .45, col, 1)
        tiles.append(c)
    H = max(t.shape[0] for t in tiles); W = max(t.shape[1] for t in tiles); cols = 6
    pad = lambda t: np.pad(t, ((0, H - t.shape[0]), (0, W - t.shape[1]), (0, 0)), constant_values=255)
    rr = [np.hstack([pad(t) for t in tiles[i:i + cols]] + [np.full((H, W, 3), 255, np.uint8)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    cv2.imwrite(str(CANON / "interline_joins.png"), np.vstack(rr)); print(len(tiles), "tiles")


if __name__ == "__main__":
    globals()["stage_" + sys.argv[1]]()
