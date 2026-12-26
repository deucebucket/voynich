#!/usr/bin/env python3
"""Round 33 step 2: the leg-spur ("nub") detector of PREREG33 "Measurement" 1, and its validation (step 2).

    python3 scripts33/332_spur_detector.py tune      # score the tuning half (results33/eye_labels.txt)
    python3 scripts33/332_spur_detector.py heldout   # score the held-out half with the frozen PARAMS

Method: binarise as round 28 (scripts28/282 thresholds), find the legs as round 28 does (columns covered
in the lower part of the tallest component), Zhang-Suen skeleton, remove the skeleton inside each leg band,
and keep as spurs the remaining skeleton pieces that (a) touch a leg band, (b) attach below the loop zone
and above the foot, (c) have length 3-25% of leg height, (d) do not reach the other leg (crossbar), the
loop zone, or the crop border, and (e) are not the bench stroke (a near-horizontal piece joined to ink
beyond the legs on both sides).  Records side, relative height (0 top of leg - 1 bottom), length, angle.
"""
import collections
import sys

import cv2
import numpy as np

import common33 as C

PARAMS = dict(thr_rel=0.35, thr_min=25, speck=0.02, low_frac=0.45, stem_cov=0.60,
              loop_zone=0.40, foot=0.92, min_len=0.03, max_len=0.25, band=1.0, min_out=2.0)
TUNING_LOG = [
    "start: prereg length 3-25%; loop zone = top 30% of the leg; foot = bottom 8%; band = 1.0 stroke width either side of the leg line",
    "min_out: a spur must reach at least 1.5 stroke widths from the leg centre line (skeleton end-wobble at the leg edge otherwise counts)",
    "grid on the tuning half (tp/fp/fn of 5 eye nubs, 97 eye-clean): loop_zone 0.30/0.40/0.45 x min_out 1.5/2.0/2.5 -> tp 0 in every cell, fp 13..2",
    "why: the 5 eye nubs are bumps about one stroke width high (6-7 px legs); the skeleton puts no branch on them, or a branch shorter than 3% of the leg",
    "tried a second route (mode tune-edge): per-row leg edge extent minus its running median, bump >= k stroke widths: k 0.5..1.5 x zone 0.2/0.3 -> tp 2-3 of 5 but fp 57-89 of 97 (precision <= 0.05); rejected",
    "FROZEN at loop_zone 0.40, min_out 2.0 (fewest false positives, tp 0) before the held-out half was scored",
]


def zhang_suen(img):
    """img: uint8 0/1.  Returns the 1-pixel skeleton (numpy Zhang-Suen)."""
    I = np.pad(img.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            P2, P3, P4 = I[:-2, 1:-1], I[:-2, 2:], I[1:-1, 2:]
            P5, P6, P7 = I[2:, 2:], I[2:, 1:-1], I[2:, :-2]
            P8, P9 = I[1:-1, :-2], I[:-2, :-2]
            nb = [P2, P3, P4, P5, P6, P7, P8, P9]
            B = sum(n.astype(int) for n in nb)
            seq = nb + [P2]
            A = sum(((seq[k] == 0) & (seq[k + 1] == 1)).astype(int) for k in range(8))
            if step == 0:
                c1, c2 = P2 * P4 * P6, P4 * P6 * P8
            else:
                c1, c2 = P2 * P4 * P8, P2 * P6 * P8
            core = I[1:-1, 1:-1]
            m = (core == 1) & (B >= 2) & (B <= 6) & (A == 1) & (c1 == 0) & (c2 == 0)
            if m.any():
                core[m] = 0
                changed = True
        if not changed:
            return I[1:-1, 1:-1]


def binarise(c, P):
    cb = cv2.GaussianBlur(c, (5, 5), 0)
    otsu, _ = cv2.threshold(cb, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    thr = max(otsu, P["thr_rel"] * float(np.percentile(cb, 99)), P["thr_min"])
    ink = (cb > thr).astype(np.uint8)
    return cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))


def legs_of(ink, P):
    """tallest component and its legs: list of (line fn y->x, stroke width, y_top, y_bot)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    if n < 2:
        return None, []
    H = ink.shape[0]
    cand = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= P["speck"] * H * H / 16.0]
    if not cand:
        return None, []
    g = max(cand, key=lambda i: (st[i, cv2.CC_STAT_HEIGHT], st[i, cv2.CC_STAT_AREA]))
    x, y, w, h = (int(st[g, k]) for k in (cv2.CC_STAT_LEFT, cv2.CC_STAT_TOP, cv2.CC_STAT_WIDTH, cv2.CC_STAT_HEIGHT))
    M = (lab == g).astype(np.uint8)
    y0l = y + int((1 - P["low_frac"]) * h)
    cov = M[y0l:y + h, x:x + w].mean(0)
    cols = np.where(cov >= P["stem_cov"])[0]
    if len(cols) == 0:
        return M, []
    groups, cur = [], [cols[0]]
    for q in cols[1:]:
        if q - cur[-1] <= 2:
            cur.append(q)
        else:
            groups.append(cur)
            cur = [q]
    groups.append(cur)
    groups = [gr for gr in groups if len(gr) <= 0.5 * w][:2]
    legs = []
    for gr in groups:
        c0, c1 = x + gr[0], x + gr[-1]
        yy, cc = [], []
        for row in range(y0l, y + h):
            seg = np.where(M[row, max(0, c0 - 2):c1 + 3])[0]
            if len(seg):
                yy.append(row)
                cc.append(max(0, c0 - 2) + (seg[0] + seg[-1]) / 2.0)
        if len(yy) >= 4:
            b_, a_ = np.polyfit(yy, cc, 1)
            b_ = float(np.clip(b_, -0.5, 0.5))
        else:
            b_, a_ = 0.0, (c0 + c1) / 2.0
        line = (lambda a, b: (lambda yv: a + b * yv))(a_, b_)
        sw = max(2.0, float(len(gr)))
        # leg extent: rows where ink lies on the line
        rows = [r for r in range(y, y + h) if M[r, int(np.clip(round(line(r)), 0, M.shape[1] - 1))]]
        legs.append(dict(line=line, sw=sw, top=y, bot=max(rows) if rows else y + h, x=float(line(y + h / 2))))
    return M, legs


def detect(c, P=PARAMS):
    ink = binarise(c, P)
    M, legs = legs_of(ink, P)
    if not legs:
        return dict(ok=False, spurs=[])
    sk = zhang_suen(ink)
    Hc, Wc = ink.shape
    yg, xg = np.mgrid[0:Hc, 0:Wc]
    band = np.zeros_like(ink, bool)
    for L in legs:
        band |= (np.abs(xg - L["line"](yg)) <= P["band"] * L["sw"]) & (yg >= L["top"]) & (yg <= L["bot"])
    rest = (sk.astype(bool) & ~band).astype(np.uint8)
    n, lab = cv2.connectedComponents(rest, connectivity=8)
    bandd = cv2.dilate(band.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    spurs = []
    for q in range(1, n):
        yy, xx = np.nonzero(lab == q)
        touch = bandd[yy, xx]
        if not touch.any():
            continue
        # which leg it attaches to
        ay, ax = yy[touch].mean(), xx[touch].mean()
        Ls = sorted(legs, key=lambda L: abs(ax - L["line"](ay)))
        L = Ls[0]
        hleg = max(1.0, L["bot"] - L["top"])
        rel = (ay - L["top"]) / hleg
        length = len(yy) / hleg
        dx = xx - L["line"](yy)
        out = float(np.max(np.abs(dx))) / L["sw"]
        why = None
        if rel < P["loop_zone"]:
            why = "loop zone"
        elif rel > P["foot"]:
            why = "foot"
        elif length < P["min_len"]:
            why = "short"
        elif length > P["max_len"]:
            why = "long"
        elif out < P["min_out"]:
            why = "edge wobble"
        elif yy.min() <= 0 or xx.min() <= 0 or yy.max() >= Hc - 1 or xx.max() >= Wc - 1:
            why = "border"
        elif len(legs) == 2 and bandd[yy, xx].sum() and any(
                abs(np.median(xx) - L2["line"](ay)) < abs(np.median(xx) - L["line"](ay)) for L2 in Ls[1:]):
            why = "crossbar"
        if why is None and len(legs) == 2:
            lo, hi = sorted(Lg["line"](ay) for Lg in legs)
            if lo < np.median(xx) < hi and (xx.max() - xx.min()) > 0.5 * (hi - lo):
                why = "crossbar"
        side = "L" if np.median(dx) < 0 else "R"
        if why is None:
            # bench: near-horizontal piece; reject when ink continues beyond it on the far side (joined c-strokes)
            ang = np.degrees(np.arctan2(np.ptp(yy), max(1, np.ptp(xx))))
            far = int(xx.min()) - 2 if side == "L" else int(xx.max()) + 2
            if ang < 25 and 0 <= far < Wc and ink[int(np.clip(yy.mean(), 0, Hc - 1)), far]:
                why = "bench"
        rec = dict(side=side, rel=float(rel), length=float(length), out=out,
                   angle=float(np.degrees(np.arctan2(np.ptp(yy), max(1, np.ptp(xx))))), leg=legs.index(L), why=why)
        spurs.append(rec)
    keep = [s for s in spurs if s["why"] is None]
    return dict(ok=True, n_legs=len(legs), spurs=keep, rejected=collections.Counter(s["why"] for s in spurs if s["why"]))


def score(ids, eye, recs):
    tp = fp = fn = tn = 0
    rows = []
    for i in ids:
        nub, side, hts = eye[i][:3]
        if nub == "U":
            continue
        d = detect(C.full_crop(recs[i]))
        pred = bool(d["spurs"])
        truth = nub == "Y"
        tp += truth and pred
        fp += (not truth) and pred
        fn += truth and not pred
        tn += (not truth) and not pred
        rows.append(dict(id=i, eye=nub, eye_side=side, eye_h=hts, pred=pred,
                         spurs=[{k: s[k] for k in ("side", "rel", "length", "angle")} for s in d["spurs"]]))
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    return dict(n=len(rows), tp=tp, fp=fp, fn=fn, tn=tn, precision=prec, recall=rec,
                eye_positive=tp + fn, detector_positive=tp + fp, rows=rows)


def edge_bumps(c, k, lz, ft=0.92, win=0.3, P=PARAMS):
    """second route tried during tuning (rejected): per-row outward extent of the leg ink on each free side,
    minus its running median; a bump is a run of rows >= k stroke widths above it, no longer than 25% of the leg."""
    from scipy.ndimage import median_filter
    ink = binarise(c, P)
    M, legs = legs_of(ink, P)
    out = []
    if not legs:
        return out
    xs = sorted(L["line"]((L["top"] + L["bot"]) / 2) for L in legs)
    for L in legs:
        h = L["bot"] - L["top"]
        rows = np.arange(L["top"], L["bot"] + 1)
        ext = {"L": [], "R": []}
        for r in rows:
            cx = int(round(L["line"](r)))
            if not (0 <= cx < ink.shape[1]) or not ink[r, cx]:
                ext["L"].append(0); ext["R"].append(0)
                continue
            a = cx
            while a - 1 >= 0 and ink[r, a - 1]:
                a -= 1
            b = cx
            while b + 1 < ink.shape[1] and ink[r, b + 1]:
                b += 1
            ext["L"].append(cx - a); ext["R"].append(b - cx)
        for side in "LR":
            if len(legs) == 2 and ((side == "R" and L["line"](L["top"]) < max(xs) - 1) or (side == "L" and L["line"](L["top"]) > min(xs) + 1)):
                continue
            e = np.array(ext[side], float)
            ex = (e - median_filter(e, size=max(3, int(win * h) | 1), mode="nearest")) / L["sw"]
            rel = (rows - L["top"]) / max(1, h)
            idx = np.where((ex >= k) & (rel >= lz) & (rel <= ft))[0]
            if len(idx):
                for ru in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
                    if len(ru) <= 0.25 * h:
                        out.append((side, float(rel[ru].mean()), float(ex[ru].max())))
    return out


def main():
    mode = sys.argv[1]
    if mode == "tune-edge":
        recs, eye = C.records(), C.read_eye()
        samp = __import__("json").loads((C.R33 / "eye_sample.json").read_text())
        grid = []
        for k in (0.5, 0.75, 1.0, 1.5):
            for lz in (0.2, 0.3):
                tp = fp = fn = 0
                for i in samp["tuning"]:
                    if eye[i][0] == "U":
                        continue
                    p, t = bool(edge_bumps(C.full_crop(recs[i]), k, lz)), eye[i][0] == "Y"
                    tp += t and p; fp += (not t) and p; fn += t and not p
                grid.append(dict(k=k, zone=lz, tp=tp, fp=fp, fn=fn))
                print(grid[-1])
        C.dump(C.R33 / "validation_tune_edge_route.json", dict(note="rejected tuning route; see TUNING_LOG", grid=grid))
        return
    recs = C.records()
    eye = C.read_eye()
    samp = __import__("json").loads((C.R33 / "eye_sample.json").read_text())
    res = score(samp["tuning" if mode == "tune" else "heldout"], eye, recs)
    res.update(params=PARAMS, tuning_log=TUNING_LOG,
               thresholds=dict(precision=0.8, recall=0.7),
               passed=bool(res["precision"] is not None and res["recall"] is not None
                           and res["precision"] >= 0.8 and res["recall"] >= 0.7))
    C.dump(C.R33 / f"validation_{mode}.json", res)
    print({k: v for k, v in res.items() if k not in ("rows", "params", "tuning_log")})
    for r in res["rows"]:
        if r["pred"] or r["eye"] == "Y":
            print(r)


if __name__ == "__main__":
    main()
