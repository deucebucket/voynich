#!/usr/bin/env python3
"""Round 28 step 2: the left-element / loop-count feature of a gallows crop (PREREG28 section "The feature").

    python3 scripts28/282_feature.py tune      # score the tuning sample only (eye_labels_tuning.txt)
    python3 scripts28/282_feature.py heldout   # score the held-out sample with the frozen PARAMS
    python3 scripts28/282_feature.py all       # measure every crop -> results28/features.json

PARAMS below are the frozen values (changed only while looking at the tuning sample; the history of
the changes is in TUNING_LOG).
"""
import collections
import json
import sys

import numpy as np
import cv2

import common28 as C

PARAMS = dict(thr_rel=0.35, thr_min=25, speck=0.02, low_frac=0.45, stem_cov=0.60, hole_min=0.6,
              none_px=4.0, none_ext=1.5, upper=0.70, bar_angle=30.0, bar_ratio=0.35, bar_drop=0.15,
              hole_zone=0.6, loop_off=0.5, near=1.5, bar_dev=0.06, bar_vext=2.5)
TUNING_LOG = [
    "start: the prereg values",
    "threshold: 5x5 Gaussian blur, then max(Otsu, thr_rel*p99, thr_min) (speckle on faint pages filled the holes)",
    "hole_min 1.5 -> 0.6 sw^2 (the small left loop of t was missed); holes counted only in the upper hole_zone of the component; slant-aware stem line",
    "left element = the biggest ink piece (any component) left of the stem line in the upper zone that comes within near*sw of the stem (detached bars count); bar/hook by the column-centre line of that piece: slope < bar_angle, max deviation from a straight line < bar_dev*h, and vertical extent of its far 30% < bar_vext*sw (a hook turns down at its far end); replaces the PCA axis ratio, which a thick short stub fails",
    "near 2.5 and 4.0 tried: no change on the tuning sample; kept 1.5.  FROZEN here (tuning kappa4 0.655, 37 readable crops) before the held-out sample was scored",
]
CLASSES = ("none", "bar", "hook", "loop")


def measure(c, P=PARAMS, geom_only=False):
    """c: darkness crop (uint8, 255 = ink).  Returns dict(left, loops, legs, ...) or dict(left=None) if no stem."""
    cb = cv2.GaussianBlur(c, (5, 5), 0)
    otsu, _ = cv2.threshold(cb, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    thr = max(otsu, P["thr_rel"] * float(np.percentile(cb, 99)), P["thr_min"])
    ink = (cb > thr).astype(np.uint8)
    ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    if n < 2:
        return dict(left=None, why="no ink")
    H = c.shape[0]
    minpx = P["speck"] * H * H / 16.0
    cand = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= minpx]
    if not cand:
        return dict(left=None, why="no ink")
    g = max(cand, key=lambda i: (st[i, cv2.CC_STAT_HEIGHT], st[i, cv2.CC_STAT_AREA]))
    x, y, w, h = (int(st[g, k]) for k in (cv2.CC_STAT_LEFT, cv2.CC_STAT_TOP, cv2.CC_STAT_WIDTH, cv2.CC_STAT_HEIGHT))
    M = (lab == g).astype(np.uint8)
    lo = M[y + int((1 - P["low_frac"]) * h):y + h, x:x + w]
    cov = lo.mean(0) if lo.size else np.zeros(w)
    cols = np.where(cov >= P["stem_cov"])[0]
    if len(cols) == 0:
        return dict(left=None, why="no stem")
    groups, cur = [], [cols[0]]
    for q in cols[1:]:
        if q - cur[-1] <= 2:
            cur.append(q)
        else:
            groups.append(cur)
            cur = [q]
    groups.append(cur)
    groups = [gr for gr in groups if len(gr) <= 0.5 * w]
    if not groups:
        return dict(left=None, why="no stem")
    # slant-aware stem lines: per row of the lower part, the centre of the ink run touching each stem group
    def stem_line(gr):
        c0, c1 = x + gr[0], x + gr[-1]
        yy, cc = [], []
        for row in range(y + int((1 - P["low_frac"]) * h), y + h):
            r = M[row]
            seg = np.where(r[max(0, c0 - 2):c1 + 3])[0]
            if len(seg):
                yy.append(row)
                cc.append(max(0, c0 - 2) + (seg[0] + seg[-1]) / 2.0)
        if len(yy) >= 4:
            b_, a_ = np.polyfit(yy, cc, 1)
            b_ = float(np.clip(b_, -0.5, 0.5))
        else:
            b_, a_ = 0.0, (c0 + c1) / 2.0 - 0.0
            a_ = (c0 + c1) / 2.0
        return lambda yv: a_ + b_ * yv
    sw = max(2.0, float(len(groups[0])))
    legs = len(groups)
    s1 = stem_line(groups[0])
    s2 = stem_line(groups[1]) if legs >= 2 else None
    if geom_only:
        return dict(s1=s1, sw=sw, y=y, h=h)
    ytop = y + P["hole_zone"] * h
    cnts, hier = cv2.findContours(M, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    holes = []
    if hier is not None:
        for k, hh in enumerate(hier[0]):
            if hh[3] >= 0:
                a = cv2.contourArea(cnts[k])
                if a >= P["hole_min"] * sw * sw:
                    mm = cv2.moments(cnts[k])
                    if mm["m00"] > 0 and mm["m01"] / mm["m00"] < ytop:
                        holes.append((mm["m10"] / mm["m00"], mm["m01"] / mm["m00"], a))
    if s2 is None:
        left_loop = any(hx - s1(hy) < P["loop_off"] * sw for hx, hy, a in holes)
    else:
        left_loop = any(hx < s2(hy) - sw for hx, hy, a in holes)
    # left element: ink (any component, so a detached stroke counts) left of the stem in the upper zone,
    # in pieces that come within near*sw of the stem line; the biggest such piece
    Hc, Wc = ink.shape
    yg, xg = np.mgrid[0:Hc, 0:Wc]
    zone = (yg >= max(0, y - int(0.1 * h))) & (yg < y + int(P["upper"] * h)) & ((xg - s1(yg)) < -sw)
    L = (ink.astype(bool) & zone).astype(np.uint8)
    nl, ll, stl, _ = cv2.connectedComponentsWithStats(L, connectivity=8)
    best, bestn = None, 0
    for q in range(1, nl):
        yq, xq = np.nonzero(ll == q)
        gap = float(np.min(s1(yq) - sw - xq))
        if gap <= P["near"] * sw and len(xq) > bestn:
            best, bestn = (yq, xq), len(xq)
    ly, lx = (best[0].astype(float), best[1].astype(float)) if best else (np.zeros(0), np.zeros(0))
    sel = np.zeros(1, bool) if best is None else np.ones(len(lx), bool)
    out = dict(loops=len(holes), legs=legs, sw=sw, h=h, n_left=int(sel.sum()))
    if left_loop:
        out["left"] = "loop"
        return out
    if len(lx) < P["none_px"] * sw * sw or (lx.max() - lx.min() + 1) < P["none_ext"] * sw:
        out["left"] = "none"
        return out
    # centre line of the element: mean row per column
    xs_u = np.unique(lx)
    cy_ = np.array([ly[lx == u].mean() for u in xs_u])
    ext = float(xs_u.max() - xs_u.min() + 1)
    k_ = max(1, int(round(0.3 * len(xs_u))))
    left_part = ly[lx <= xs_u[min(k_, len(xs_u) - 1)]]
    vext = float(left_part.max() - left_part.min() + 1) / sw       # vertical extent of the far end, in stroke widths
    if len(xs_u) >= 3:
        co = np.polyfit(xs_u, cy_, 1)
        dev = float(np.max(np.abs(cy_ - np.polyval(co, xs_u))) / h)
        ang = float(abs(np.degrees(np.arctan(co[0]))))
    else:
        dev, ang = 0.0, 0.0
    out.update(angle=ang, dev=dev, vext=vext, ext=ext / sw)
    out["left"] = "bar" if (ang < P["bar_angle"] and dev < P["bar_dev"] and vext < P["bar_vext"]) else "hook"
    return out


def erase_left(c, P=PARAMS):
    """copy of the crop with everything left of the left stem (minus one stroke width) in the upper zone set to
    background: the synthetic 'hook removed' edit of the PREREG28 controls.  None if no stem."""
    g = measure(c, P, geom_only=True)
    if g.get("left", 1) is None:
        return None
    Hc, Wc = c.shape
    yg, xg = np.mgrid[0:Hc, 0:Wc]
    zone = (yg < g["y"] + int(P["upper"] * g["h"])) & ((xg - g["s1"](yg)) < -0.6 * g["sw"])
    out = c.copy()
    out[zone] = 0
    return out


def read_labels(name):
    lab = {}
    for line in (C.R28 / name).read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        i, le, lp = line.split()
        lab[int(i)] = (le, lp)
    return lab


def kappa(pairs, classes):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in classes) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else None


def score(lab, recs):
    pairs, loops, rows = [], [], []
    for i, (le, lp) in lab.items():
        if le == "U":
            continue
        m = measure(C.full_crop(recs[i]))
        f = m["left"] or "none"
        pairs.append((le, f))
        if lp != "U":
            loops.append((lp, str(min(m.get("loops", 0), 2)) if m["left"] else "0"))
        rows.append(dict(id=i, unit=recs[i]["unit"], eye=le, feat=f, eye_loops=lp, feat_loops=m.get("loops"),
                         **{k: m[k] for k in ("angle", "dev", "vext", "ext", "legs") if k in m}))
    conf = collections.Counter(pairs)
    binm = {}
    for cl in CLASSES:
        tp = sum(1 for a, b in pairs if a == cl and b == cl)
        fp = sum(1 for a, b in pairs if a != cl and b == cl)
        fn = sum(1 for a, b in pairs if a == cl and b != cl)
        binm[cl] = dict(n_eye=tp + fn, precision=tp / (tp + fp) if tp + fp else None, recall=tp / (tp + fn) if tp + fn else None)
    # binary "left element present" (bar/hook/loop vs none) and "bar vs hook" among eye bar/hook
    pres = [(a != "none", b != "none") for a, b in pairs]
    tp = sum(a and b for a, b in pres); fp = sum((not a) and b for a, b in pres); fn = sum(a and not b for a, b in pres)
    return dict(n=len(pairs), accuracy=sum(a == b for a, b in pairs) / len(pairs), kappa4=kappa(pairs, CLASSES),
                confusion={f"{a}->{b}": v for (a, b), v in sorted(conf.items())}, per_class=binm,
                present=dict(precision=tp / (tp + fp) if tp + fp else None, recall=tp / (tp + fn) if tp + fn else None),
                loops=dict(n=len(loops), accuracy=sum(a == b for a, b in loops) / len(loops) if loops else None,
                           confusion={f"{a}->{b}": v for (a, b), v in sorted(collections.Counter(loops).items())}),
                rows=rows)


def main():
    mode = sys.argv[1]
    recs = C.records()
    if mode in ("tune", "heldout"):
        lab = read_labels("eye_labels_tuning.txt" if mode == "tune" else "eye_labels_heldout.txt")
        res = score(lab, recs)
        res["params"] = PARAMS
        res["tuning_log"] = TUNING_LOG
        C.dump(C.R28 / f"feature_validation_{mode}.json", res)
        print({k: v for k, v in res.items() if k not in ("rows",)})
        if mode == "tune":
            for r in res["rows"]:
                if r["eye"] != r["feat"] or r["eye_loops"] != str(r["feat_loops"]):
                    print(r)
    else:
        out = []
        for r in recs:
            m = measure(C.full_crop(r))
            out.append(dict(id=r["id"], **m))
        C.dump(C.R28 / "features.json", dict(params=PARAMS, records=out))
        print(collections.Counter(o["left"] for o in out))


if __name__ == "__main__":
    main()
