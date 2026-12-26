#!/usr/bin/env python3
"""Cut every mark from the plate pages of Hudd (1911) as black-on-transparent PNG + traced SVG.

Input: 600 dpi grey renders of the plate pages (pdftoppm -r 600 -gray -png -f P -l P vol7.pdf dir/p).
Plates 160..246 are a 5x9 grid of circles at ~561 px pitch (an affine lattice is fitted per page because the
scans are slightly rotated/sheared); plate 150 (irregular: seals, vesicas, shields) is cut by seed components.
The circle outline is erased (an annulus about the fitted circle), number labels dropped, and small
satellites (stars/crosses above a mark) are kept with the mark below.  Numbers are sequential across plates.
Usage: extract_plates.py <renders_dir> <out_marks_dir> <out_qa.json>"""
import sys, json, pathlib
import cv2, numpy as np

R_DIR, OUT, QA = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
PITCH, RAD = 561.0, 272.0
PLATES = [(160, 34), (170, 79), (180, 124), (190, 169), (200, 214), (206, 259), (212, 304),
          (218, 349), (230, 394), (246, 439)]          # pdf page -> first Hudd number on that plate

def fit_lattice(ink):
    n, l, st, c = cv2.connectedComponentsWithStats(ink, connectivity=8)
    cs = np.array([(x + w / 2, y + h / 2) for x, y, w, h, a in st[1:] if 400 < w < 570 and 400 < h < 900 and abs(w - h) < 45])
    b = cs.min(0); u = np.array([PITCH, 0.]); v = np.array([0., PITCH])
    for _ in range(8):
        ij = np.round(np.linalg.solve(np.array([u, v]).T, (cs - b).T).T)
        sol, *_ = np.linalg.lstsq(np.c_[np.ones(len(ij)), ij], cs, rcond=None)
        b, u, v = sol[0], sol[1], sol[2]
    return b, u, v, len(cs)

TH = np.linspace(0, 2 * np.pi, 360, endpoint=False)
def find_ring(mask, cx, cy, R0):
    h, w = mask.shape; best = (0, cx, cy, R0)
    for r in range(int(R0) - 14, int(R0) + 15, 3):
        for dx in range(-9, 10, 9):
            for dy in range(-9, 10, 9):
                xs = (cx + dx + r * np.cos(TH)).astype(int); ys = (cy + dy + r * np.sin(TH)).astype(int)
                ok = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h)
                if ok.sum() < 300: continue
                # thin ring: ink within +-3 px counts
                f = np.mean([mask[np.clip(ys + k, 0, h - 1), np.clip(xs + j, 0, w - 1)][ok].max() if False else 0 for k in (0,) for j in (0,)]) if False else \
                    (mask[ys[ok], xs[ok]] | mask[np.clip(ys[ok] + 3, 0, h - 1), xs[ok]] | mask[np.clip(ys[ok] - 3, 0, h - 1), xs[ok]] |
                     mask[ys[ok], np.clip(xs[ok] + 3, 0, w - 1)] | mask[ys[ok], np.clip(xs[ok] - 3, 0, w - 1)]).mean()
                if f > best[0]: best = (f, cx + dx, cy + dy, r)
    return best

def strip_ring(mask, cx, cy, R0, ringink=None):
    f, x, y, r = find_ring(ringink if ringink is not None else mask, cx, cy, R0)
    if f < 0.80: return mask, False
    h, w = mask.shape; yy, xx = np.ogrid[:h, :w]; d = np.hypot(xx - x, yy - y)
    band = (d > r - 20) & (d < r + 20)
    out = mask.copy(); out[band] = 0
    n, l, st, _ = cv2.connectedComponentsWithStats(out, connectivity=8)
    for k in range(1, n):
        m = l == k
        if d[m].min() > r - 24 and max(st[k, 2], st[k, 3]) > 110: out[m] = 0      # leftover ring arcs
    return out, True

def save_mark(mask, name):
    ys, xs = np.nonzero(mask)
    if len(ys) == 0: return False
    pad = 12
    m = mask[max(ys.min() - pad, 0):ys.max() + pad + 1, max(xs.min() - pad, 0):xs.max() + pad + 1] * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    png = np.zeros(m.shape + (4,), np.uint8); png[:, :, 3] = m
    cv2.imwrite(str(OUT / f"{name}.png"), png, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    d = []
    for c in cs:
        if len(c) < 12: continue
        ap = cv2.approxPolyDP(c, 1.6, True)[:, 0, :]
        d.append("M" + "L".join(f"{p[0]},{p[1]}" for p in ap) + "Z")
    H, W = m.shape
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
        f'<path fill="#000" fill-rule="evenodd" d="{"".join(d)}"/></svg>\n')
    return True

qa = {}
for page, first in PLATES:
    g = cv2.imread(str(R_DIR / f"p-{page}.png"), 0)
    ink = (g < (190 if page == 180 else 150)).astype(np.uint8)
    b, u, v, ncirc = fit_lattice(ink); Mi = np.linalg.inv(np.array([u, v]).T)
    n, l, st, cen = cv2.connectedComponentsWithStats(ink, connectivity=8)
    items = {}; netpix = {}
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if a < 6 or y > 5300: continue
        if w > 620 or h > 620:       # touching circles form one network component: split it pixel-wise by lattice cell
            if page == 180 and y < 400: continue     # scan-edge bar
            ys_, xs_ = np.nonzero(l[y:y + h, x:x + w] == k)
            ys_ += y; xs_ += x
            F = Mi @ (np.c_[xs_, ys_].T - b[:, None]); ci = np.round(F[0]).astype(int); cj = np.round(F[1]).astype(int)
            for cj_, ci_ in set(zip(cj.tolist(), ci.tolist())):
                if 0 <= ci_ <= 4 and 0 <= cj_ <= 8:
                    sel = (cj == cj_) & (ci == ci_); netpix.setdefault((cj_, ci_), []).append((ys_[sel], xs_[sel]))
            continue
        fi, fj = Mi @ (cen[k] - b); i, j = int(round(fi)), int(round(fj)); di, dj = fi - i, fj - j
        if h < 70 and w < 110 and a < 1500:
            if np.hypot(di, dj) * PITCH > 290 and dj > 0.05: continue               # number label
            if dj < -0.40:
                if abs(di) < 0.14: j += 1                                            # star/cross above the mark below
                else: continue
        if not (0 <= i <= 4 and 0 <= j <= 8): continue
        items.setdefault((j, i), []).append(k)
    for key in netpix: items.setdefault(key, [])
    cells = sorted(c for c, v_ in items.items() if sum(st[q][4] for q in v_) + sum(len(p_[0]) for p_ in netpix.get(c, [])) > 2500)
    for idx, (j, i) in enumerate(cells):
        no = first + idx
        cxy = b + u * i + v * j
        x0, y0 = max(int(cxy[0]) - 380, 0), max(int(cxy[1]) - 380, 0); x1, y1 = int(cxy[0]) + 380, int(cxy[1]) + 380
        win = l[y0:y1, x0:x1]
        mask = np.isin(win, items[(j, i)]).astype(np.uint8)
        for ys_, xs_ in netpix.get((j, i), []):
            sel = (ys_ >= y0) & (ys_ < y1) & (xs_ >= x0) & (xs_ < x1); mask[ys_[sel] - y0, xs_[sel] - x0] = 1
        ringink = (g[y0:y1, x0:x1] < 205).astype(np.uint8)
        mask, ringed = strip_ring(mask, cxy[0] - x0, cxy[1] - y0, RAD, ringink)
        nn, ll, ss, cc = cv2.connectedComponentsWithStats(mask, connectivity=8)       # stray number-label digits, lower left
        for q in range(1, nn):
            dxq, dyq = cc[q][0] - (cxy[0] - x0), cc[q][1] - (cxy[1] - y0)
            if ss[q][3] < 70 and ss[q][2] < 110 and ss[q][4] < 1500 and dxq < -0.35 * RAD and dyq > 0.45 * RAD and np.hypot(dxq, dyq) > 0.75 * RAD:
                mask[ll == q] = 0
        save_mark(mask, str(no))
        qa[str(no)] = {"plate_pdf_page": page, "row": int(j), "col": int(i), "ring_removed": bool(ringed)}
    print(page, "circles", ncirc, "cells", len(cells), "->", first, first + len(cells) - 1, flush=True)
    qa[f"page{page}"] = {"cells": len(cells), "expected": 45}

# ---- plate 150: irregular, seed components ----
g = cv2.imread(str(R_DIR / "p-150.png"), 0)
ink = (g < 150).astype(np.uint8); ink[5350:] = 0
n, l, st, cen = cv2.connectedComponentsWithStats(ink, connectivity=8)
rings = [k for k in range(1, n) if (480 <= st[k][2] <= 620 and 480 <= st[k][3] <= 620) or (st[k][3] >= 700 and 300 < st[k][2] <= 620 and st[k][3] < 1500)]
def inside_box(k, q):
    x, y, w, h, _ = st[k]; X, Y, W, H, _ = st[q]
    return X <= x and Y <= y and x + w <= X + W and y + h <= Y + H
others = [k for k in range(1, n) if k not in rings and max(st[k][2], st[k][3]) >= 300 and st[k][4] > 15000
          and not any(inside_box(k, q) for q in rings)]
bigs = rings + others
# Layout of plate 150 (seals/vesicas break the grid): top-left of each seed bbox, in label order
LAYOUT = [(385, 266), (940, 338), (1495, 338), (2062, 266), (2624, 334),                 # a-e
          (385, 968), (943, 977), (1503, 979), (2067, 978), (2601, 955),                 # 1-5
          (945, 1550), (1506, 1538), (2071, 1619),                                       # 6-8
          (387, 2024), (950, 2257), (1505, 2257), (2065, 2252), (2623, 2005),            # 9-13
          (393, 2849), (953, 2892), (1509, 2821), (2071, 2887), (2629, 2887),            # 14-18
          (400, 3461), (949, 3457), (1510, 3443), (2073, 3463), (2626, 3444),            # 19-23
          (462, 4236), (955, 4176), (1569, 4240), (2125, 4213), (2709, 4232),            # 24-28
          (421, 4736), (957, 4821), (1514, 4826), (2070, 4819), (2633, 4821)]            # 29-33
order = []
for (lx, ly) in LAYOUT:
    order.append(min(bigs, key=lambda k: np.hypot(st[k][0] - lx, st[k][1] - ly)))
assert len(set(order)) == 38, "plate 150 seed mapping not unique"
bigs = list(order)
print("plate150 seeds", len(order))
assign = {k: [k] for k in bigs}
for k in range(1, n):
    if k in assign: continue
    x, y, w, h, a = st[k]
    if a < 6: continue
    cx, cy = cen[k]; small = h < 70 and w < 110 and a < 1500; best = None
    for q in bigs:
        bx, by, bw, bh, _ = st[q]; ex, ey = bx + bw / 2, by + bh / 2
        inside = ((cx - ex) / (bw / 2)) ** 2 + ((cy - ey) / (bh / 2)) ** 2 < 1.0
        d = 0 if inside else np.hypot(max(bx - cx, 0, cx - bx - bw), max(by - cy, 0, cy - by - bh))
        if best is None or d < best[0]: best = (d, q, inside)
    d, q, inside = best; bx, by, bw, bh, _ = st[q]
    if inside: assign[q].append(k); continue
    if not small:
        if d < 60: assign[q].append(k)
        continue
    if cy < by + bh * 0.25 and abs(cx - (bx + bw / 2)) < bw * 0.2 and d < 120: assign[q].append(k)   # star above
labels = list("abcde") + [str(i) for i in range(1, 34)]
for name, k in zip(labels, order):
    mask = np.isin(l, assign[k]).astype(np.uint8)
    x, y, w, h, a = st[k]; ringed = False
    if 480 < w < 620 and 480 < h < 650:          # ring (+ a star above it): centre from the bottom edge
        mask, ringed = strip_ring(mask, x + w / 2, y + h - w / 2, w / 2 - 3, (g < 205).astype(np.uint8))
    save_mark(mask, name)
    qa[name] = {"plate_pdf_page": 150, "ring_removed": bool(ringed), "bbox": [int(x), int(y), int(w), int(h)]}
qa["page150"] = {"cells": len(order), "expected": 38}
QA.write_text(json.dumps(qa, indent=1))
