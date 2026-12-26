"""Round 101: segment one Briquet (1907) plate page into numbered facsimiles.

Rules (documented in data100/watermarks_briquet_1350_1450/README.md):
- labels: rows of 1-5 bold digits (55-115 px high at 600 dpi) below each facsimile, OCR'd with tesseract (digits only);
- the running head (top 5.5% of the page) is ignored;
- removed as not part of the mark: free-standing chain lines (tall thin components), Briquet's laid-line scale
  (comb: a vertical stroke with >= 6 short ticks), and vertical stacks of small dashes/dots (twin wires, dotted chain lines);
  chain lines that touch or cross the mark are kept as Briquet drew them;
- every remaining component is grouped (dilation) and assigned to the label just below it."""
import cv2
import numpy as np
from plate101 import ocr_digits


def find_labels(g, ink):
    H, W = ink.shape
    n, l, st, cen = cv2.connectedComponentsWithStats(ink, connectivity=8)
    dig = [k for k in range(1, n) if 55 <= st[k, 3] <= 115 and 12 <= st[k, 2] <= 85
           and st[k, 4] / (st[k, 2] * st[k, 3]) > 0.28 and st[k, 1] > 0.055 * H]
    dig.sort(key=lambda k: (st[k, 0]))
    groups = []
    used = set()
    for k in dig:
        if k in used:
            continue
        grp = [k]; used.add(k)
        while True:
            last = grp[-1]
            nxt = [q for q in dig if q not in used and 0 <= st[q, 0] - (st[last, 0] + st[last, 2]) <= 40
                   and abs((st[q, 1] + st[q, 3]) - (st[last, 1] + st[last, 3])) <= 18 and abs(st[q, 3] - st[last, 3]) <= 25]
            if not nxt:
                break
            q = min(nxt, key=lambda q: st[q, 0]); grp.append(q); used.add(q)
        groups.append(grp)
    labels = []
    for grp in groups:
        x0 = min(st[q, 0] for q in grp); y0 = min(st[q, 1] for q in grp)
        x1 = max(st[q, 0] + st[q, 2] for q in grp); y1 = max(st[q, 1] + st[q, 3] for q in grp)
        if len(grp) > 6:
            continue
        crop = g[max(y0 - 25, 0):y1 + 25, max(x0 - 25, 0):x1 + 25]
        crop = cv2.resize(crop, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        txt = ocr_digits(crop)
        labels.append({"comps": grp, "bbox": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)], "ocr": txt,
                       "ndig": len(grp)})
    return labels, (n, l, st, cen)


def is_comb(m):
    """A chain line with a row of short ticks on it (Briquet's laid-line scale, twin-wire marks):
    one long vertical stroke plus >= 6 small pieces once that stroke is taken away."""
    m = m.astype(np.uint8)
    line = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((150, 1), np.uint8))
    if line.sum() < 0.5 * m.shape[0]:
        return False
    rest = m & (1 - cv2.dilate(line, np.ones((3, 7), np.uint8)))
    n, l, st, _ = cv2.connectedComponentsWithStats(rest, connectivity=8)
    pieces = [k for k in range(1, n) if st[k, 4] >= 15]
    if len(pieces) < 6:
        return False
    return all(st[k, 4] < 1500 and st[k, 3] < 60 for k in pieces)


def segment(g, ink, valid_numbers=None):
    H, W = ink.shape
    labels, (n, l, st, cen) = find_labels(g, ink)
    lab_comp = {q for L in labels for q in L["comps"]}
    good = []
    for L in labels:
        if not L["ocr"]:
            continue
        num = int(L["ocr"])
        if len(L["ocr"]) != L["ndig"]:
            L["flag"] = "digit_count_mismatch"
            continue
        if valid_numbers is not None and num not in valid_numbers:
            L["flag"] = "outside_page_range"
            continue
        L["no"] = num
        good.append(L)
    keep = np.ones(n, bool); keep[0] = False
    why = {}
    small = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if k in lab_comp or y + h < 0.055 * H or a < 12:
            keep[k] = False; continue
        if h >= 250 and w <= max(90, 0.07 * h):
            keep[k] = False; why[k] = "chain_or_scale"; continue
        if h >= 250 and w <= 240 and is_comb(l[y:y + h, x:x + w] == k):
            keep[k] = False; why[k] = "chain_or_scale"; continue
        if max(w, h) < 110:
            small.append(k)
    sc = np.array([cen[k] for k in small]) if small else np.zeros((0, 2))
    for i, k in enumerate(small):
        dx = np.abs(sc[:, 0] - sc[i, 0]); dy = np.abs(sc[:, 1] - sc[i, 1])
        if ((dx < 30) & (dy < 450)).sum() - 1 >= 5:
            keep[k] = False; why[k] = "dash_stack"
    clean = keep[l].astype(np.uint8)
    blob = cv2.dilate(clean, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    bn, bl, bst, bcen = cv2.connectedComponentsWithStats(blob, connectivity=8)
    assign = {}
    orphans = []
    for b in range(1, bn):
        x, y, w, h, a = bst[b]
        bot = y + h
        best = None
        for i, L in enumerate(good):
            lx, ly, lw, lh = L["bbox"]
            lcx = lx + lw / 2
            if ly < bot - 60 or not (x - 200 <= lcx <= x + w + 200):
                continue
            gap = ly - bot
            if gap > 450:
                continue
            dx = 0 if x <= lcx <= x + w else min(abs(lcx - x), abs(lcx - x - w))
            dxc = abs(lcx - (x + w / 2))
            score = gap + 1.5 * dx + 0.3 * dxc
            if best is None or score < best[0]:
                best = (score, i)
        if best is None:
            orphans.append([int(x), int(y), int(w), int(h)])
            continue
        assign.setdefault(best[1], []).append(b)
    out = []
    for i, bs in assign.items():
        L = good[i]
        m = (np.isin(bl, bs) & (clean > 0)).astype(np.uint8)
        ys, xs = np.nonzero(m)
        if len(ys) < 400:
            continue
        out.append({"no": L["no"], "label_bbox": L["bbox"], "mask_bbox": [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)],
                    "mask": m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], "n_blobs": len(bs)})
    removed = {"chain_or_scale": sum(1 for v in why.values() if v == "chain_or_scale"),
               "dash_stack": sum(1 for v in why.values() if v == "dash_stack")}
    return out, labels, orphans, removed
