"""Round 116 segmenter: glyph segmentation of one line from its own ink (prereg section 2).

Pipeline per line (all in the line frame; strip raster at lib116.RES_PX px per 0.1 pitch):
  features   per column c of the own-ink strip:
             gap   pen-lift: width of the empty-column run c sits in (capped at 0.1 p) / 0.1 p          (a)
             ink   own-ink pixel count in the core band, / line median, capped 3, / 3                    (a)
             cross distinct strokes crossing the column (capped 4) / 4                                   (a)
             comp  1 if no connected ink component spans the column (a pen-lift between touching parts)  (a)
             vert  max verticality |dy|/ds of stroke segments in the column's core band                  (a)
             end   stroke end points within +-0.04 p, capped 2, / 2                                      (a)
             ctc   distance to the nearest non-blank CTC peak (v2, v1 averaged), / 0.2 p, capped 1       (b)
             asc   1 inside the x span of a tall stroke rising above baseline - 1.7 x-height (gallows guard, d)
  candidates gap centres + local minima of a weight-free proxy (ink + cross/2 - comp - end/3) + comp columns
  templates  font v3 masters of the line's hand at the line's x-height (3 scales), normalised correlation with the
             segment's ink image on a common baseline-anchored grid (c); benches, gallows, plume = single
             templates (d)
  DP         over candidate cuts: sum of cut costs w.f(c) + b (interior cuts), segment costs
             tm*(1 - ncc) + wp*|log(width / template width)| + seg; ink-free spans are skipped at no cost
Nothing here reads a transcription.
"""
import math

import numpy as np

import lib116 as L

FEATS = ["gap", "ink", "cross", "comp", "vert", "end", "ctc", "asc"]
W0 = dict(gap=-3.0, ink=1.0, cross=0.5, comp=-1.0, vert=0.6, end=-0.4, ctc=0.8, asc=1.0, bias=0.0,
          tm=3.0, wp=0.6, seg=0.8, beta=12.0, rare=0.06)
PX_P = L.RES_PX * 10          # strip px per pitch
XH_D = 12                     # descriptor x-height (px)
D_TOP, D_BOT, D_W = 2.6, 1.3, 6.0   # descriptor rows above / below baseline and width, in x-heights
DS = 3                        # descriptor downsample
PLACEHOLDER = {"u", "w", "z", "at211", "at212", "at213", "at214", "b", "h", "j"}
COMMON = {"a", "d", "e", "f", "g", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "y", "lig_ch", "lig_sh",
          "lig_cth", "lig_ckh", "lig_cph", "lig_cfh", "para_f", "para_k", "para_p", "para_t", "f_flatbar", "f_hook",
          "p_flatbar", "p_hook", "t_flatbar", "t_hook"}


# ------------------------------------------------------------------ templates
class Templates:
    """per-hand template bank as descriptor matrix: rows = (key, scale)."""

    def __init__(self, hand):
        import cv2
        self.keys, self.rows, self.widths, self.rare = [], [], [], []
        svgs = L.template_svgs(hand)
        H = int(round((D_TOP + D_BOT) * XH_D))
        Wd = int(round(D_W * XH_D))
        for k, f in sorted(svgs.items()):
            if k in PLACEHOLDER:
                continue
            for sc in (0.85, 1.0, 1.15):
                ppu = XH_D / 400.0 * sc
                r = L.svg_raster(f, ppu)
                if r is None:
                    continue
                im, ux0, uy0 = r
                canvas = np.zeros((H, Wd), np.float32)
                top = int(round((uy0 - 2550) * ppu + D_TOP * XH_D)) - 1
                ys, xs = np.nonzero(im > 0.3)
                if not len(xs):
                    continue
                w_ink = xs.max() - xs.min() + 1
                left = int(round(Wd / 2 - (xs.min() + xs.max()) / 2))
                _paste(canvas, im, top, left)
                self.keys.append(k)
                self.rows.append(_desc(canvas))
                self.widths.append(w_ink / XH_D)        # template ink width in x-heights
                self.rare.append(k not in COMMON)
        self.M = np.stack(self.rows)
        self.widths = np.array(self.widths)
        self.rare = np.array(self.rare)
        self.ukeys = sorted(set(self.keys))
        self.kidx = np.array([self.ukeys.index(k) for k in self.keys])
        _ = cv2


def _paste(canvas, im, top, left):
    H, W = canvas.shape
    h, w = im.shape
    y0, x0 = max(0, top), max(0, left)
    y1, x1 = min(H, top + h), min(W, left + w)
    if y1 > y0 and x1 > x0:
        canvas[y0:y1, x0:x1] = np.maximum(canvas[y0:y1, x0:x1], im[y0 - top:y1 - top, x0 - left:x1 - left])


def _desc(canvas):
    import cv2
    b = cv2.GaussianBlur(canvas, (0, 0), 1.6)
    H, W = b.shape
    d = cv2.resize(b, (W // DS, H // DS), interpolation=cv2.INTER_AREA).ravel()
    d = d - d.mean()
    return d / (np.linalg.norm(d) + 1e-6)


# ------------------------------------------------------------------ line preparation
def line_geometry(img, k, y0, cy, p):
    """baseline row and x-height (strip px) from the own-ink row profile of the core band."""
    rows = (np.arange(img.shape[0]) / k + y0 - cy) / p
    prof = img.sum(1) * ((rows >= L.CORE[0]) & (rows <= L.CORE[1]))
    if prof.max() <= 0:
        return int(round((0.15 * p + cy - y0) * k)), 0.3 * PX_P
    band = np.nonzero(prof >= 0.5 * prof.max())[0]
    base = int(band.max())
    xh = float(np.clip(band.max() - band.min() + 1, 0.2 * PX_P, 0.4 * PX_P))
    return base, xh


def prepare(line, strokes, peaks=None, synth=None):
    """per-line features, candidates and the segment table. strokes: own strokes (frame coords).
    synth: (img, x0) for raster-only input (positive control): no strokes, no CTC."""
    import cv2
    p, cy = line["p"], line["cy"]
    if synth is None:
        if not strokes:
            return None
        allx = np.concatenate([s["Q"][:, 0] for s in strokes])
        x0, x1 = allx.min() - 0.3 * p, allx.max() + 0.3 * p
        img, lab, k, y0 = L.ink_strip(strokes, line, x0, x1)
    else:
        img, x0 = synth
        k = PX_P / p
        y0 = cy + L.STRIP[0] * p
        lab = cv2.connectedComponents((img > 0.3).astype(np.uint8))[1]
    H, Wc = img.shape
    base, xh = line_geometry(img, k, y0, cy, p)
    rows = (np.arange(H) / k + y0 - cy) / p
    core = (rows >= L.CORE[0]) & (rows <= L.CORE[1])
    inkb = img > 0.3
    colink = inkb.sum(0)
    coreink = inkb[core].sum(0).astype(float)
    nz = coreink[coreink > 0]
    med = float(np.median(nz)) if len(nz) else 1.0
    F = np.zeros((len(FEATS), Wc), np.float32)
    # gap: width of the empty run
    empty = colink == 0
    gapw = np.zeros(Wc)
    c = 0
    while c < Wc:
        if empty[c]:
            d = c
            while d + 1 < Wc and empty[d + 1]:
                d += 1
            gapw[c:d + 1] = d - c + 1
            c = d + 1
        else:
            c += 1
    F[0] = np.minimum(1, gapw / (0.1 * PX_P))
    F[1] = np.minimum(3, coreink / max(med, 1)) / 3
    # cross: distinct stroke labels per column
    cross = np.zeros(Wc)
    for c in range(Wc):
        u = np.unique(lab[:, c])
        cross[c] = (u > 0).sum()
    F[2] = np.minimum(4, cross) / 4
    # comp: no connected component spans the column
    ncomp, cl = cv2.connectedComponents(inkb.astype(np.uint8))
    span = np.zeros(Wc + 1)
    for i in range(1, ncomp):
        xs = np.nonzero((cl == i).any(0))[0]
        if len(xs) and xs.max() - xs.min() >= 4:
            span[xs.min() + 2] += 1
            span[xs.max() - 1] -= 1
    F[3] = ((np.cumsum(span)[:Wc] <= 0) & ~empty).astype(np.float32)
    # vert / end / asc from strokes
    vert = np.zeros(Wc)
    endh = np.zeros(Wc)
    asc = np.zeros(Wc)
    tall = base - 1.7 * xh
    if strokes:
        for s in strokes:
            Q = (s["Q"] - [x0, y0]) * k
            if len(Q) >= 2:
                d = np.diff(Q, axis=0)
                ds = np.hypot(d[:, 0], d[:, 1]) + 1e-6
                mid = (Q[1:] + Q[:-1]) / 2
                v = np.abs(d[:, 1]) / ds
                cc = np.clip(np.round(mid[:, 0]).astype(int), 0, Wc - 1)
                rr = np.clip(np.round(mid[:, 1]).astype(int), 0, H - 1)
                ok = core[rr]
                np.maximum.at(vert, cc[ok], v[ok])
            for e in (Q[0], Q[-1]):
                ce = int(np.clip(round(e[0]), 0, Wc - 1))
                endh[max(0, ce - 2):ce + 3] += 1
            if Q[:, 1].min() < tall:
                up = Q[Q[:, 1] < base - 1.2 * xh]
                if len(up):
                    a_, b_ = int(up[:, 0].min()) + 1, int(up[:, 0].max())
                    asc[max(0, a_):max(0, b_)] = 1
    F[4] = vert
    F[5] = np.minimum(2, endh) / 2
    # ctc
    if peaks and (peaks.get("v2") or peaks.get("v1")):
        cols = np.arange(Wc)
        ds_ = []
        for src in ("v2", "v1"):
            pk = np.array(peaks.get(src) or [])
            if len(pk):
                pc = (pk - x0) * k
                ds_.append(np.min(np.abs(cols[:, None] - pc[None, :]), 1))
        F[6] = np.minimum(1, np.mean(ds_, 0) / (0.2 * PX_P)) if ds_ else 0.5
        F[6] = 1 - F[6]      # high = on a peak (bad cut); weight > 0 penalises
    else:
        F[6] = 0.5
    F[7] = asc * (1 - F[3])
    # candidates
    cand = set()
    c = 0
    while c < Wc:
        if empty[c]:
            d = c
            while d + 1 < Wc and empty[d + 1]:
                d += 1
            cand.add((c + d) // 2)
            c = d + 1
        else:
            c += 1
    proxy = F[1] + F[2] / 2 - F[3] - F[5] / 3
    sm = np.convolve(proxy, np.ones(3) / 3, mode="same")
    for c in range(2, Wc - 2):
        if colink[c] > 0 and sm[c] <= sm[c - 2:c + 3].min() + 1e-6:
            cand.add(c)
    for c in np.nonzero(F[3] > 0)[0][::2]:
        cand.add(int(c))
    cand = sorted(cand)
    # thin: keep at most one candidate per 2 px inside ink (the lowest proxy)
    th = []
    for c in cand:
        if th and c - th[-1] < 2 and not empty[c] and not empty[th[-1]]:
            if sm[c] < sm[th[-1]]:
                th[-1] = c
            continue
        th.append(c)
    cand = np.array(th, int)
    return dict(img=img, inkb=inkb, k=k, x0=x0, y0=y0, base=base, xh=xh, F=F, cand=cand, colink=colink,
                Wc=Wc, p=p)


def seg_descriptor(P, a, b):
    """descriptor of the ink in columns [a, b) on the baseline-anchored grid; None if no ink."""
    import cv2
    sub = P["img"][:, a:b]
    cols = np.nonzero((sub > 0.3).any(0))[0]
    if not len(cols):
        return None, 0
    sub = sub[:, cols.min():cols.max() + 1]
    s = XH_D / P["xh"]
    h, w = sub.shape
    nh, nw = max(1, int(round(h * s))), max(1, int(round(w * s)))
    r = cv2.resize(sub, (nw, nh), interpolation=cv2.INTER_AREA)
    H = int(round((D_TOP + D_BOT) * XH_D))
    Wd = int(round(D_W * XH_D))
    canvas = np.zeros((H, Wd), np.float32)
    top = int(round(D_TOP * XH_D - P["base"] * s))
    left = int(round(Wd / 2 - nw / 2))
    _paste(canvas, r, top, left)
    return _desc(canvas), w / P["xh"]


def segment_table(P, T, maxw_p=1.8):
    """all candidate segments (i < j) with ink-trimmed width <= maxw_p pitches: template scores."""
    cand, colink = P["cand"], P["colink"]
    cum = np.concatenate([[0], np.cumsum(colink)])
    first_ink = np.full(P["Wc"] + 1, -1)
    nxt = -1
    for c in range(P["Wc"] - 1, -1, -1):
        if colink[c] > 0:
            nxt = c
        first_ink[c] = nxt
    last_ink = np.full(P["Wc"] + 1, -1)
    prv = -1
    for c in range(P["Wc"]):
        if colink[c] > 0:
            prv = c
        last_ink[c + 1] = prv
    maxw = maxw_p * PX_P
    segs, descs, cache = [], [], {}
    n = len(cand)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = cand[i], cand[j]
            ink = cum[b] - cum[a]
            if ink < 3:
                segs.append((i, j, None, None, 0.0))
                continue
            ia = first_ink[a]
            ib = last_ink[b]
            if ia < 0 or ib < ia:
                segs.append((i, j, None, None, 0.0))
                continue
            if ib - ia + 1 > maxw:
                break
            key = (a, b)
            if key not in cache:
                d, wx = seg_descriptor(P, a, b)
                cache[key] = len(descs)
                descs.append(d)
            segs.append((i, j, int(ia), int(ib), float(ink)))
    D = np.stack(descs) if descs else np.zeros((0, T.M.shape[1]))
    S = D @ T.M.T if len(D) else np.zeros((0, len(T.keys)))
    return segs, cache, S


def type_scores(S, T, rare_pen):
    """per descriptor: per unique key, max over scales of NCC minus the rare-type penalty."""
    adj = S - rare_pen * T.rare[None, :]
    out = np.full((S.shape[0], len(T.ukeys)), -1.0)
    for u in range(len(T.ukeys)):
        m = T.kidx == u
        out[:, u] = adj[:, m].max(1)
    tw = np.zeros((S.shape[0], len(T.ukeys)))
    for u in range(len(T.ukeys)):
        m = np.nonzero(T.kidx == u)[0]
        tw[:, u] = T.widths[m[adj[:, m].argmax(1)]]
    return out, tw


def run_dp(P, T, segs, cache, S, w, use_ctc=True):
    """DP over candidate cuts; returns list of segment dicts (strip columns)."""
    F = P["F"].copy()
    if not use_ctc:
        F[6] = 0.5
    wv = np.array([w[f] for f in FEATS])
    cutc = wv @ F + w["bias"]
    cand = P["cand"]
    n = len(cand)
    ts, tw = type_scores(S, T, w["rare"]) if len(S) else (np.zeros((0, len(T.ukeys))), None)
    best = ts.max(1) if len(ts) else np.zeros(0)
    barg = ts.argmax(1) if len(ts) else np.zeros(0, int)
    INF = 1e18
    Dp = np.full(n, INF)
    Bk = np.full(n, -1)
    Bs = [None] * n
    Dp[0] = 0.0
    for (i, j, ia, ib, ink) in segs:
        if Dp[i] >= INF:
            continue
        cc = cutc[cand[j]] if j < n - 1 else 0.0
        if ia is None:
            c = Dp[i] + cc
            info = None
        else:
            di = cache[(cand[i], cand[j])]
            u = barg[di]
            width = (ib - ia + 1) / P["xh"]
            c = (Dp[i] + w["tm"] * (1 - best[di]) + w["wp"] * abs(math.log(max(width, 0.05) / max(tw[di, u], 0.05)))
                 + w["seg"] + cc)
            info = (ia, ib, di)
        if c < Dp[j]:
            Dp[j], Bk[j], Bs[j] = c, i, info
    out = []
    j = n - 1
    while j > 0 and Bk[j] >= 0:
        i = Bk[j]
        if Bs[j] is not None:
            ia, ib, di = Bs[j]
            row = ts[di]
            order = np.argsort(-row)[:3]
            e = np.exp(w["beta"] * (row - row.max()))
            ptype = float(e[order[0]] / e.sum())
            cl = 1 / (1 + math.exp(min(30, cutc[cand[i]]))) if i > 0 else 1.0
            cr = 1 / (1 + math.exp(min(30, cutc[cand[j]]))) if j < n - 1 else 1.0
            out.append(dict(a=int(cand[i]), b=int(cand[j]), ia=ia, ib=ib, type=T.ukeys[order[0]],
                            top3=[T.ukeys[o] for o in order], ncc=float(row[order[0]]), ptype=ptype,
                            cut=[round(cl, 3), round(cr, 3)], conf=round(ptype * math.sqrt(cl * cr), 4)))
        j = i
    return out[::-1]


def to_frame_x(P, col):
    return P["x0"] + col / P["k"]


def seg_polygon(P, s):
    """convex hull (frame coords) of the segment's ink pixels in columns [a, b)."""
    import cv2
    sub = P["inkb"][:, s["a"]:s["b"]]
    ys, xs = np.nonzero(sub)
    if len(xs) < 3:
        return None
    pts = np.stack([xs + s["a"], ys], 1).astype(np.int32)
    h = cv2.convexHull(pts)[:, 0, :].astype(float)
    if len(h) > 24:
        h = h[np.linspace(0, len(h) - 1, 24).astype(int)]
    return np.stack([P["x0"] + (h[:, 0] + 0.5) / P["k"], P["y0"] + (h[:, 1] + 0.5) / P["k"]], 1)
