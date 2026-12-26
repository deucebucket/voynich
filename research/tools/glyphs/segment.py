"""Line -> words -> glyph candidates.

Words:   empty stretches of the x-height band wider than word_gap * x-height split words.
Glyphs:  connected ink components of a word; components stacked over one another (dots, accents,
         detached plumes) are merged into one candidate.  Inside a candidate, valleys of the column
         profile that are at most cut_max stroke widths deep are recorded as possible cuts, each
         with a confidence (1 - valley depth / lower neighbouring peak).  A gap between two
         components is a boundary with confidence 1.  Cuts are NOT applied here: `split` applies
         a chosen subset, and resegment.py decides which ones.

A glyph candidate is a dict:
    page, line, word, k        position (k = order inside the word)
    x0, y0, x1, y1             bounding box in the deskewed page (x1, y1 exclusive)
    patch                      uint8 darkness inside the box, 0 outside the candidate's own ink
    top                        row of the box top relative to the local line centre (px, negative = above)
    xh                         x-height used for normalisation (page median), xh_line (this line)
    cuts                       [(column inside the box, confidence)]
    bl, br                     confidence of the left / right boundary (1.0 = white gap)
"""
import numpy as np
import cv2

DEFAULTS = dict(
    asc=0.9, desc=0.65,         # line crop: this many pitches above / below the line centre
    thr_rel=0.40, thr_min=0.07, thr_max=0.30, thr_weak=0.8,   # ink threshold from the line's own darkness
    min_speck=0.02,             # components smaller than this * xh^2 px are dropped
    word_gap=0.40,              # word gap in x-heights
    stack_overlap=0.5,          # components overlapping in x by this share of the narrower one are one glyph
    cut_max=1.6,                # valley depth (in stroke widths) up to which a cut is a candidate
    min_piece=0.30,             # minimum piece width in x-heights
    straighten=True,            # follow a curved / sloping baseline
)


def hysteresis_ink(crop, hi, lo, min_area):
    weak = (crop > lo).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(weak, 8)
    strong = np.zeros(n, bool)
    strong[np.unique(lab[crop > hi])] = True
    strong &= st[:, cv2.CC_STAT_AREA] >= min_area
    strong[0] = False
    return strong[lab]


def runs(mask1d):
    d = np.diff(np.concatenate([[0], mask1d.astype(np.int8), [0]]))
    return list(zip(np.nonzero(d == 1)[0].tolist(), np.nonzero(d == -1)[0].tolist()))


def _xheight(ink, cy, p):
    """(centre row, x-height) from the row profile of the ink near the nominal centre."""
    r0, r1 = int(max(0, cy - 0.5 * p)), int(min(ink.shape[0], cy + 0.5 * p))
    prof = ink[r0:r1].sum(1).astype(float)
    if prof.size < 4 or prof.max() <= 0:
        return cy, 0.45 * p
    k = max(1, int(0.04 * p))
    prof = np.convolve(prof, np.ones(2 * k + 1) / (2 * k + 1), "same")
    m = int(np.argmax(prof))
    above = prof >= 0.5 * prof[m]
    a = m
    while a > 0 and above[a - 1]:
        a -= 1
    b = m
    while b < len(prof) - 1 and above[b + 1]:
        b += 1
    xh = float(np.clip(b - a + 1, 0.2 * p, 0.7 * p))
    return r0 + (a + b + 1) / 2.0, xh


def _straighten(crop, ink, cy, xh, x0, x1):
    """Per-column vertical shift that puts the densest x-height band on row cy everywhere.
    Returns (crop, ink, shift per column)."""
    W = ink.shape[1]
    win, step = int(max(8, 6 * xh)), int(max(4, 2 * xh))
    h = int(round(xh))
    s = int(round(0.8 * xh))
    xs, offs, wts = [], [], []
    for a in range(int(max(0, x0)), int(min(W, x1)), step):
        b = min(W, a + win)
        r0 = int(cy - xh / 2 - s)
        r1 = int(cy + xh / 2 + s)
        if r0 < 0 or r1 > ink.shape[0] or b - a < 4:
            continue
        prof = ink[r0:r1, a:b].sum(1).astype(float)
        if prof.sum() < 3 * xh:
            continue
        w = np.convolve(prof, np.ones(h), "valid")
        o = int(np.argmax(w))
        xs.append((a + b) / 2.0)
        offs.append(o - s)
        wts.append(w[o])
    shift = np.zeros(W, int)
    if len(xs) >= 4:
        xs_, offs_ = np.array(xs), np.array(offs, float)
        deg = 2 if len(xs) >= 8 else 1
        co = np.polyfit(xs_, offs_, deg)
        res = offs_ - np.polyval(co, xs_)
        keep = np.abs(res) <= max(2.0, 2.5 * np.median(np.abs(res)))
        if keep.sum() >= deg + 2:
            co = np.polyfit(xs_[keep], offs_[keep], deg)
        shift = np.clip(np.round(np.polyval(co, np.arange(W))), -s, s).astype(int)
    if not shift.any():
        return crop, ink, shift
    c2, i2 = np.zeros_like(crop), np.zeros_like(ink)
    for v in np.unique(shift):
        cols = shift == v
        c2[:, cols] = np.roll(crop[:, cols], -v, axis=0)
        i2[:, cols] = np.roll(ink[:, cols], -v, axis=0)
        if v > 0:
            c2[-v:, cols] = 0
            i2[-v:, cols] = False
        elif v < 0:
            c2[:-v, cols] = 0
            i2[:-v, cols] = False
    return c2, i2, shift


def _stroke_width(ink, cy, xh):
    r0, r1 = int(max(0, cy - xh / 2)), int(cy + xh / 2) + 1
    ls = []
    for row in ink[r0:r1]:
        ls += [b - a for a, b in runs(row)]
    return float(np.median(ls)) if ls else max(1.0, 0.12 * xh)


def find_cuts(mask, sw, xh, P):
    """Candidate cut columns of one candidate: [(column, confidence)]."""
    w = mask.shape[1]
    mp = max(2, int(round(P["min_piece"] * xh)))
    if w < 2 * mp or P["cut_max"] <= 0:
        return []
    v = mask.sum(0).astype(float)
    vs = np.convolve(v, np.ones(3) / 3.0, "same") if w >= 5 else v
    lim = P["cut_max"] * sw
    cand = []
    for a, b in runs(vs <= lim):
        a2, b2 = max(a, mp), min(b, w - mp)
        if b2 <= a2:
            continue
        seg = vs[a2:b2]
        lo = seg.min()
        idx = np.nonzero(seg <= lo + 1e-9)[0]
        cand.append((a2 + int(idx[len(idx) // 2]), lo))
        # a long shallow stretch may hide several joins: add further minima a piece width apart
        for x in range(a2 + mp, b2 - mp, mp):
            if vs[x] <= vs[max(a2, x - 2):x + 3].min() + 1e-9:
                cand.append((x, vs[x]))
    cand.sort(key=lambda t: t[1])
    kept = []
    for x, lo in cand:
        if all(abs(x - k[0]) >= mp for k in kept):
            kept.append((x, lo))
    kept.sort()
    out = []
    edges = [0] + [k[0] for k in kept] + [w]
    for i, (x, lo) in enumerate(kept):
        pl = v[edges[i]:x].max() if x > edges[i] else lo
        pr = v[x:edges[i + 2]].max() if edges[i + 2] > x else lo
        conf = float(np.clip(1.0 - lo / max(min(pl, pr), 1e-6), 0.0, 0.99))
        out.append((int(x), round(conf, 3)))
    return out


def line_ink(dark, line, P):
    """Crop, ink mask and x-height of one line: dict(crop, ink, cy, xh, thr, r0, c0) or None."""
    p, cy0 = float(line["pitch"]), float(line["cy"])
    H, W = dark.shape
    r0, r1 = int(max(0, cy0 - P["asc"] * p)), int(min(H, cy0 + P["desc"] * p))
    c0, c1 = int(max(0, line["x0"] - 0.6 * p)), int(min(W, line["x1"] + 0.6 * p))
    if r1 - r0 < 6 or c1 - c0 < 6:
        return None
    crop = dark[r0:r1, c0:c1]
    cy = cy0 - r0
    b0, b1 = int(max(0, cy - 0.25 * p)), int(cy + 0.25 * p)
    band = crop[b0:b1]
    top = np.percentile(band, 99.5) / 255.0 if band.size else 0.3
    thr = float(np.clip(P["thr_rel"] * top, P["thr_min"], P["thr_max"]))
    sm = cv2.GaussianBlur(crop, (0, 0), 1.0) if p >= 30 else crop
    ink = hysteresis_ink(sm, thr * 255, P["thr_weak"] * thr * 255, 2)
    cy, xh = _xheight(ink, cy, p)
    return dict(crop=crop, ink=ink, cy=cy, xh=xh, thr=thr, r0=r0, c0=c0)


def segment_line(dark, line, P=None, page=None, line_id=None, pre=None, xh=None):
    """All glyph candidates of one line, plus the line's word boxes.  pre: result of line_ink;
    xh: x-height to use instead of this line's own estimate."""
    P = dict(DEFAULTS, **(P or {}))
    pre = pre or line_ink(dark, line, P)
    if pre is None:
        return None
    crop, ink, cy, thr, r0, c0 = pre["crop"], pre["ink"], pre["cy"], pre["thr"], pre["r0"], pre["c0"]
    xh = xh or pre["xh"]
    min_area = max(3, int(P["min_speck"] * xh * xh))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    ok = st[:, cv2.CC_STAT_AREA] >= min_area
    ok[0] = False
    ink = ok[lab]
    shift = np.zeros(ink.shape[1], int)
    if P["straighten"]:
        crop, ink, shift = _straighten(crop, ink, cy, xh, line["x0"] - c0, line["x1"] - c0)
    sw = _stroke_width(ink, cy, xh)
    t0, t1 = int(round(cy - xh / 2)), int(round(cy + xh / 2)) + 1
    col = ink[max(0, t0):t1].sum(0) >= max(1, int(round(0.08 * xh)))
    rs = [(a, b) for a, b in runs(col) if b - a >= max(2, int(0.1 * xh))]
    if not rs:
        return None
    g = max(2, int(round(P["word_gap"] * xh)))
    words = [list(rs[0])]
    for a, b in rs[1:]:
        if a - words[-1][1] >= g:
            words.append([a, b])
        else:
            words[-1][1] = b
    words = [w for w in words if w[1] - w[0] >= 0.25 * xh]
    if not words:
        return None
    n, lab, st, cen = cv2.connectedComponentsWithStats(ink.astype(np.uint8), 8)
    Hc = ink.shape[0]
    comps = [[] for _ in words]
    wmid = np.array([(a + b) / 2.0 for a, b in words])
    for i in range(1, n):
        x, y, w, h, a = st[i]
        inband = (y < t1) and (y + h > t0)
        if not inband and (y <= 0 or y + h >= Hc):
            continue                                   # reaches in from the line above / below
        if h >= 0.97 * Hc:
            continue                                   # rule or drawing stroke through the whole crop
        cx = cen[i][0]
        d = [0 if a_ - 0.3 * xh <= cx <= b_ + 0.3 * xh else min(abs(cx - a_), abs(cx - b_)) for a_, b_ in words]
        wi = int(np.argmin(d))
        if d[wi] > 0:
            continue
        comps[wi].append(dict(i=i, x=int(x), y=int(y), w=int(w), h=int(h), cy=float(cen[i][1]), inband=inband))
    glyphs, wboxes = [], []
    for wi, cl in enumerate(comps):
        base = sorted([c for c in cl if c["inband"]], key=lambda c: c["x"])
        groups = []
        for c in base:
            if groups:
                gx0, gx1 = groups[-1]["x0"], groups[-1]["x1"]
                ov = min(gx1, c["x"] + c["w"]) - max(gx0, c["x"])
                if ov >= P["stack_overlap"] * min(gx1 - gx0, c["w"]):
                    groups[-1]["ids"].append(c["i"])
                    groups[-1]["x1"] = max(gx1, c["x"] + c["w"])
                    continue
            groups.append(dict(ids=[c["i"]], x0=c["x"], x1=c["x"] + c["w"]))
        for c in cl:
            if c["inband"]:
                continue
            best, bov = None, 0
            for gr in groups:
                ov = min(gr["x1"], c["x"] + c["w"]) - max(gr["x0"], c["x"])
                if ov > bov:
                    best, bov = gr, ov
            if best is not None and bov >= P["stack_overlap"] * c["w"] and cy - 2.0 * xh <= c["cy"] <= cy + 1.6 * xh:
                best["ids"].append(c["i"])
            elif abs(c["cy"] - cy) <= 1.0 * xh:
                groups.append(dict(ids=[c["i"]], x0=c["x"], x1=c["x"] + c["w"]))
        groups.sort(key=lambda gr: gr["x0"])
        k = 0
        for gr in groups:
            ids = gr["ids"]
            xs0 = min(st[i][0] for i in ids)
            ys0 = min(st[i][1] for i in ids)
            xs1 = max(st[i][0] + st[i][2] for i in ids)
            ys1 = max(st[i][1] + st[i][3] for i in ids)
            m = np.isin(lab[ys0:ys1, xs0:xs1], ids)
            patch = np.where(m, crop[ys0:ys1, xs0:xs1], 0).astype(np.uint8)
            xm = (xs0 + xs1) // 2
            sh = int(shift[min(xm, len(shift) - 1)])
            glyphs.append(dict(page=page, line=line_id, word=wi, k=k, x0=int(xs0 + c0), x1=int(xs1 + c0),
                               y0=int(ys0 + r0 + sh), y1=int(ys1 + r0 + sh), patch=patch,
                               top=float(ys0 - cy), xh=float(xh), xh_line=float(xh), sw=float(sw),
                               cuts=find_cuts(m, sw, xh, P), bl=1.0, br=1.0))
            k += 1
        wboxes.append([int(words[wi][0] + c0), int(words[wi][1] + c0)])
    return dict(id=line_id, cy=float(cy + r0), xh=float(xh), sw=float(sw), thr=thr, words=wboxes, glyphs=glyphs)


def split(g, cut_cols):
    """Apply a subset of a candidate's cuts.  Returns the pieces (left to right), each a glyph
    candidate with its boundary confidences; empty pieces are dropped."""
    if not cut_cols:
        return [g]
    conf = dict(g["cuts"])
    cols = sorted(cut_cols)
    edges = [0] + cols + [g["patch"].shape[1]]
    out = []
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        sub = g["patch"][:, a:b]
        rows = np.nonzero(sub.any(1))[0]
        colsn = np.nonzero(sub.any(0))[0]
        if rows.size == 0:
            continue
        ra, rb = rows[0], rows[-1] + 1
        ca, cb = colsn[0], colsn[-1] + 1
        q = dict(g)
        q.update(patch=sub[ra:rb, ca:cb], x0=g["x0"] + a + int(ca), x1=g["x0"] + a + int(cb),
                 y0=g["y0"] + int(ra), y1=g["y0"] + int(rb), top=g["top"] + float(ra),
                 cuts=[(c - a - int(ca), cf) for c, cf in g["cuts"] if a + ca < c < a + cb and c not in cols],
                 bl=g["bl"] if i == 0 else conf.get(a, 0.5), br=g["br"] if i == len(edges) - 2 else conf.get(b, 0.5))
        out.append(q)
    return out


def segment_page(dark, lines, P=None, page=None):
    """All lines of a page.  The x-height is estimated per line; a line whose estimate is within
    35% of the page median uses the page median (steadier), any other line keeps its own (a page
    may mix type sizes).  Every glyph's normalisation x-height is the one its line used."""
    P = dict(DEFAULTS, **(P or {}))
    pres = [line_ink(dark, ln, P) for ln in lines]
    xs = [q["xh"] for q in pres if q is not None]
    if not xs:
        return []
    med = float(np.median(xs))
    out = []
    for i, (ln, q) in enumerate(zip(lines, pres)):
        if q is None:
            continue
        xh = med if abs(q["xh"] - med) <= 0.35 * med else q["xh"]
        r = segment_line(dark, ln, P, page=page, line_id=ln.get("id", i), pre=q, xh=xh)
        if r is not None:
            out.append(r)
    return out
