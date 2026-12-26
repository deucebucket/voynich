#!/usr/bin/env python3
"""Segment Rziha's masons'-mark plates (Mittheilungen der k.k. Central-Commission, N.F. 7 and 9,
1881/1883; the plates of "Studien ueber Steinmetz-Zeichen") into single marks.

Stage 1 (this file, function segment): page image -> list of marks (mask, bbox, OCR'd label number).
Stage 2 lives in 322_masons_build.py (writes svg/png/index/sets).
Needs: pdftoppm (poppler), tesseract, numpy, opencv.  Large inputs go under var/masons/ (gitignored).
"""
import cv2, numpy as np, subprocess, re, sys, json, pathlib

INK = 65
OPEN = 5
BASE = pathlib.Path(__file__).resolve().parent.parent
VAR = BASE / "var" / "masons"

def load(path):
    g = cv2.imread(str(path), 0)
    small = cv2.resize(g, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.medianBlur(small, 31), (g.shape[1], g.shape[0]))
    d = cv2.subtract(bg, g)
    return g, (d > 45).astype(np.uint8)

def ocr(img, psm, wl=None):
    p = VAR / "_o.png"
    cv2.imwrite(str(p), img)
    cmd = ["tesseract", str(p), "-", "--psm", str(psm)]
    if wl: cmd += ["-c", "tessedit_char_whitelist=" + wl]
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()

def segment(path, small_dim=34, merge=14):
    g, m = load(path)
    H, W = m.shape
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    comps = [i for i in range(1, n) if st[i][4] > 25]
    big = [i for i in comps if max(st[i][2], st[i][3]) >= small_dim]
    small = [i for i in comps if i not in set(big)]
    # drop page-edge junk / title text band: title is top ~ 12% ; handled by caller via y0
    # merge big comps into marks
    bigmask = np.isin(lab, big).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*merge+1, 2*merge+1))
    dil = cv2.dilate(bigmask, k)
    nn, l2, s2, _ = cv2.connectedComponentsWithStats(dil, 8)
    marks = []
    for j in range(1, nn):
        x, y, w, h, a = s2[j]
        sel = (l2 == j) & (bigmask > 0)
        ys, xs = np.nonzero(sel)
        if len(xs) < 150: continue
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        marks.append(dict(bbox=[int(x0), int(y0), int(x1), int(y1)], mask=(m[y0:y1+1, x0:x1+1] * sel[y0:y1+1, x0:x1+1]).astype(np.uint8)))
    return g, m, marks, [tuple(st[i][:4]) for i in small]


def rows_of(items, key, gap=110):
    items = sorted(items, key=key)
    rows, cur = [], []
    for it in items:
        if cur and key(it) - key(cur[-1]) > gap:
            rows.append(cur); cur = []
        cur.append(it)
    if cur: rows.append(cur)
    return rows

def plate(path, y_min=190, reach=470, small_dim=34, merge=14):
    """One plate page -> (gray, labels, marks).  Marks = ink clusters (merge radius `merge`); clusters that
    share the same printed number above them (dashed / split marks) are merged."""
    g = cv2.imread(str(path), 0)
    small = cv2.resize(g, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.medianBlur(small, 31), (g.shape[1], g.shape[0]))
    dd = cv2.subtract(bg, g)
    m = (dd > INK).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (OPEN, OPEN)))  # strips thin construction guides
    # --- printed numbers (faint): low threshold, digit-sized comps merged horizontally
    ml = (dd > 22).astype(np.uint8)
    nL, labL, stL, _ = cv2.connectedComponentsWithStats(ml, 8)
    lm = np.zeros_like(m)
    for i in range(1, nL):
        x, y, w, h, a = stL[i]
        if 8 <= h <= 30 and 2 <= w <= 28 and a >= 12 and y > y_min - 60: lm[y:y+h, x:x+w] = 1
    lm = cv2.dilate(lm, cv2.getStructuringElement(cv2.MORPH_RECT, (25, 7)))
    nl, ll, sl, _ = cv2.connectedComponentsWithStats(lm, 8)
    labels = []
    for j in range(1, nl):
        x, y, w, h, a = sl[j]
        if not (40 <= w <= 140 and 14 <= h <= 32) or y < y_min - 40: continue
        crop = g[max(0, y-6):y+h+6, max(0, x-6):x+w+6]
        crop = cv2.copyMakeBorder(cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), 20, 20, 20, 20, cv2.BORDER_REPLICATE)
        t = re.sub(r"\D", "", ocr(crop, 7, "0123456789."))
        labels.append(dict(cx=int(x + w/2), cy=int(y + h/2), text=t))
    nums = [int(l['text']) for l in labels if len(l['text']) >= 2]
    med = float(np.median(nums)) if nums else 0
    labels = [l for l in labels if len(l['text']) >= 2 and abs(int(l['text']) - med) <= 40]
    # --- mark clusters
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    big = [i for i in range(1, n) if st[i][4] > 25 and max(st[i][2], st[i][3]) >= small_dim and st[i][1] > y_min - 20]
    bm = np.isin(lab, big).astype(np.uint8)
    dil = cv2.dilate(bm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*merge+1, 2*merge+1)))
    nn, l2, s2, _ = cv2.connectedComponentsWithStats(dil, 8)
    cl = []
    for j in range(1, nn):
        sel = (l2 == j) & (bm > 0)
        ys, xs = np.nonzero(sel)
        if len(xs) < 80: continue
        x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
        if max(x1-x0, y1-y0) > 600 or max(x1-x0, y1-y0) < 40 or (y1-y0 <= 50 and y1 < 330): continue
        cl.append(dict(bbox=[x0, y0, x1, y1], sel=(x0, y0, sel[y0:y1+1, x0:x1+1])))
    # merge small fragments (dashes, dotted pieces) into the nearest cluster when the gap is < 90 px
    def gap(a, b):
        dx = max(0, max(a['bbox'][0], b['bbox'][0]) - min(a['bbox'][2], b['bbox'][2]))
        dy = max(0, max(a['bbox'][1], b['bbox'][1]) - min(a['bbox'][3], b['bbox'][3]))
        return (dx*dx + dy*dy) ** .5
    def dim(k): return max(k['bbox'][2]-k['bbox'][0], k['bbox'][3]-k['bbox'][1])
    changed = True
    while changed:
        changed = False
        for k in sorted(cl, key=dim):
            if dim(k) >= 110: break
            others = [o for o in cl if o is not k]
            if not others: break
            o = min(others, key=lambda o: gap(k, o))
            if gap(k, o) < 90:
                o['parts'] = o.get('parts', [o['sel']]) + k.get('parts', [k['sel']])
                o['bbox'] = [min(o['bbox'][0], k['bbox'][0]), min(o['bbox'][1], k['bbox'][1]), max(o['bbox'][2], k['bbox'][2]), max(o['bbox'][3], k['bbox'][3])]
                cl.remove(k); changed = True; break
    marks = []
    for k in cl:
        x0, y0, x1, y1 = k['bbox']
        mk = np.zeros((y1-y0+1, x1-x0+1), np.uint8)
        for a, b, selm in k.get('parts', [k['sel']]):
            mk[b-y0:b-y0+selm.shape[0], a-x0:a-x0+selm.shape[1]] |= (m[b:b+selm.shape[0], a:a+selm.shape[1]] * selm).astype(np.uint8)
        marks.append(dict(bbox=[x0, y0, x1, y1], mask=mk, label=None, nfrag=len(k.get('parts', [0]))))
    # printed number: each label goes to at most one mark (nearest, label above / left-above of the mark)
    cand = []
    for mi, k in enumerate(marks):
        x0, y0, x1, y1 = k['bbox']
        for li, l in enumerate(labels):
            if l['cy'] > y0 + 60 or y0 - l['cy'] > reach: continue
            dx = 0 if x0 <= l['cx'] <= x1 else min(abs(l['cx'] - x0), abs(l['cx'] - x1))
            if dx > 330: continue
            cand.append((max(0, y0 - l['cy']) + 2*dx, mi, li))
    usedm, usedl = set(), set()
    for c, mi, li in sorted(cand):
        if mi in usedm or li in usedl: continue
        marks[mi]['label'] = labels[li]; usedm.add(mi); usedl.add(li)
    marks.sort(key=lambda k: (round(k['bbox'][1] / 330), k['bbox'][0]))
    return g, labels, marks

def title_of(g, labels):
    top = min([l['cy'] for l in labels], default=400)
    crop = g[100:max(150, top-30), 100:g.shape[1]-100]
    return ocr(crop, 6).replace("\n", " ").strip()
