"""Pen-stroke glyph model: a filled glyph shape -> smooth centreline strokes -> the shape drawn again with a calibrated pen.

Generic (no manuscript-specific code).  Built for traced font glyphs that are filled blobs: uneven stroke weight,
clotted crossings, knots at joins, lumpy bars.  The shape is reduced to what a scribe draws (a few long pen strokes)
and drawn again with one pen, so every stroke has the pen's width and every curve is smooth.

centrelines(mask, src_pen)
  1. the shape's loops (enclosed background) are recorded; they must stay open when the glyph is drawn again;
  2. skeleton (Zhang-Suen) of the lightly smoothed shape; free-end spurs shorter than `spur` are pruned;
  3. junctions: skeleton nodes of degree >= 3 within `merge` px are one junction (its centroid);  path pixels
     within `trim` px of a junction are dropped (the skeleton bends there because of the blob around the join);
  4. strokes: at every junction the arriving path ends are paired by tangent continuity (a stroke that runs
     straight through a crossing or a T is one pen stroke); unpaired ends stop at the junction centroid;
  5. fit: each stroke is a smoothing cubic B-spline (scipy splprep) with as few knots as the smoothing allows
     (s = n * sigma^2), junction ends pinned; closed strokes are periodic.  Short fat pieces whose skeleton
     collapsed (a minim, a tick) are replaced by their principal axis.

render(strokes, nib, shape)  the strokes swept by an elliptical nib (constant pen when the nib is round):
  semi-axis a along the nib angle phi, b across it; the width of a stroke moving in direction theta is
  2 sqrt(a^2 sin^2(theta - phi) + b^2 cos^2(theta - phi)), so w_thin = 2b (strokes along phi), w_thick = 2a.

aesthetics(mask, strokes, pen) metrics of the drawn glyph: curvature roughness, width spread vs the pen, blob area,
  node count.

CPU only, numpy + OpenCV + scipy.
"""
import numpy as np
import cv2

from .glyphtrace import thin, graph, prune, loop_holes, _disk


# ------------------------------------------------------------------ centrelines
def _simple_skeleton(sk):
    """drop staircase pixels: a skeleton pixel with >= 3 neighbours whose neighbours stay 8-connected to each other
    without it is redundant (Zhang-Suen leaves such L-corners; they read as false junctions)."""
    sk = sk.copy()
    H, W = sk.shape
    changed = True
    while changed:
        changed = False
        ys, xs = np.nonzero(sk)
        for y, x in zip(ys, xs):
            if y == 0 or x == 0 or y == H - 1 or x == W - 1:
                continue
            win = sk[y - 1:y + 2, x - 1:x + 2].copy()
            win[1, 1] = False
            if win.sum() < 2:
                continue
            n, _ = cv2.connectedComponents(win.astype(np.uint8), connectivity=8)
            if n - 1 == 1:
                sk[y, x] = False
                changed = True
    return sk


def _clusters(sk, deg, merge):
    """junction pixels (degree >= 3) grouped within `merge` px -> label image, centroids."""
    J = (sk & (deg >= 3)).astype(np.uint8)
    if not J.any():
        return np.zeros(sk.shape, np.int32), {}
    Jd = cv2.dilate(J, _disk(max(1, merge / 2)))
    n, lab = cv2.connectedComponents(Jd, connectivity=8)
    cents = {}
    for i in range(1, n):
        ys, xs = np.nonzero((lab == i) & (J > 0))
        if len(xs):
            cents[i] = np.array([xs.mean(), ys.mean()])
    lab = lab * (J > 0)
    return lab, cents


def _tangent_out(p, k):
    """direction leaving the start of polyline p (x, y), from its first ~k px."""
    if len(p) < 2:
        return np.zeros(2)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    j = int(np.searchsorted(s, min(k, s[-1])))
    j = max(1, min(j, len(p) - 1))
    v = p[j] - p[0]
    n = np.hypot(*v)
    return v / n if n else v


def _short_fat(mask, sk, pen):
    """components whose skeleton is much shorter than their long axis: replace by the principal axis."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    out = sk.copy()
    for i in range(1, n):
        comp = lab == i
        ys, xs = np.nonzero(comp)
        if len(xs) < 6:
            continue
        P = np.stack([xs, ys], 1).astype(float)
        mu = P.mean(0)
        w, v = np.linalg.eigh(np.cov((P - mu).T))
        d = v[:, 1]
        proj = (P - mu) @ d
        L = proj.max() - proj.min()
        if L > 3.5 * pen or (sk & comp).sum() >= 0.6 * max(1.0, L - pen):
            continue
        out[comp] = False
        half = max(0.5, (L - pen) / 2)
        c = mu + d * (proj.max() + proj.min()) / 2
        a, b = c - d * half, c + d * half
        cv2.line(out.view(np.uint8), (int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1]))), 1, 1)
    return out


def open_blobs(m, src_pen, spur):
    """a filled loop: a region much wider than the shape's stroke (distance to the edge >= 1.2 strokes) that holds no
    junction of the pruned skeleton (a crossing or a clotted join is left alone) gets its loop back: a hole of radius
    (depth - 0.9 stroke) at the deepest point.  -> (mask, number of loops opened)."""
    dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    deep = dt >= 1.2 * src_pen
    if not deep.any():
        return m, 0
    sk = prune(thin(m), spur)
    _, _, deg = graph(sk)
    junc = sk & (deg >= 3)
    n, lab = cv2.connectedComponents(deep.astype(np.uint8), connectivity=8)
    out = m.copy()
    opened = 0
    for i in range(1, n):
        comp = lab == i
        near = cv2.dilate(comp.astype(np.uint8), _disk(max(1, 0.8 * src_pen))) > 0
        if (junc & near).any():
            continue
        d = np.where(comp, dt, 0)
        y, x = np.unravel_index(int(np.argmax(d)), d.shape)
        r = float(d[y, x]) - 0.9 * src_pen
        if r < 0.3 * src_pen:
            continue
        cv2.circle(out.view(np.uint8), (int(x), int(y)), int(round(r)), 0, -1)
        opened += 1
    return out, opened


def centrelines(mask, src_pen, spur=None, merge=None, trim=None, sigma=None, pair_deg=40.0, presmooth=True, blob_loops=False):
    """mask: bool shape (y down).  src_pen: the shape's own typical stroke width (px).
    blob_loops: reopen filled loops (open_blobs) before tracing.
    -> dict(strokes=[dict(pts (N x 2, x y), closed, pinned=(bool, bool))], holes=bool mask, opened)."""
    m = mask.astype(bool)
    if presmooth:
        # the shape's own loops survive the smoothing (a small loop would otherwise be blurred shut)
        own_holes = loop_holes(m, min_area=max(4.0, 0.05 * src_pen * src_pen))
        r = max(1.0, 0.12 * src_pen)
        m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), r) >= 0.5
        m &= ~own_holes
    spur = spur if spur is not None else 0.35 * src_pen
    merge = merge if merge is not None else 0.7 * src_pen
    trim = trim if trim is not None else 0.6 * src_pen
    sigma = sigma if sigma is not None else 0.12 * src_pen
    opened = 0
    if blob_loops:
        m, opened = open_blobs(m, src_pen, max(spur, 0.9 * src_pen))
    holes = loop_holes(m, min_area=max(4.0, 0.15 * src_pen * src_pen))
    sk = _simple_skeleton(thin(m))
    sk = prune(sk, spur)
    sk = _short_fat(m, sk, src_pen)
    sk = _simple_skeleton(thin(sk))
    paths, node, deg = graph(sk)
    lab, cents = _clusters(sk, deg, merge)
    # paths as float (x, y); ends attached to a junction get trimmed and end at the centroid
    segs = []
    for p in paths:
        if len(p) < 2:
            continue
        P = np.array([(x, y) for y, x in p], float)
        closed = tuple(p[0]) == tuple(p[-1]) and len(p) > 3
        ja = int(lab[p[0]]) if lab[p[0]] else 0
        jb = int(lab[p[-1]]) if lab[p[-1]] else 0
        if closed and ja == 0:
            segs.append(dict(P=P, ja=0, jb=0, closed=True))
            continue
        if ja and jb and ja == jb and len(P) < 2.5 * merge:
            continue                                     # a tiny loop inside a junction blob
        keep = np.ones(len(P), bool)
        if ja:
            keep &= np.hypot(*(P - cents[ja]).T) > trim
        if jb:
            keep &= np.hypot(*(P - cents[jb]).T) > trim
        Q = P[keep] if keep.sum() >= 2 else P[[len(P) // 2]]
        if ja:
            Q = np.vstack([cents[ja], Q])
        if jb:
            Q = np.vstack([Q, cents[jb]])
        if len(Q) < 2:
            continue
        segs.append(dict(P=Q, ja=ja, jb=jb, closed=False))
    # chain through junctions by tangent continuity
    ends = {}
    for i, s in enumerate(segs):
        if s["closed"]:
            continue
        for side, j in (("a", s["ja"]), ("b", s["jb"])):
            if j:
                ends.setdefault(j, []).append((i, side))
    k_tan = 2.0 * src_pen
    link = {}
    cos_lim = np.cos(np.deg2rad(pair_deg))
    for j, lst in ends.items():
        if len(lst) < 2:
            continue
        dirs = []
        for i, side in lst:
            P = segs[i]["P"] if side == "a" else segs[i]["P"][::-1]
            dirs.append(_tangent_out(P, k_tan))
        cand = []
        for u in range(len(lst)):
            for v in range(u + 1, len(lst)):
                if lst[u][0] == lst[v][0] and len(lst) > 2:
                    continue
                c = -float(dirs[u] @ dirs[v])          # 1 = straight through
                if c >= cos_lim:
                    cand.append((c, u, v))
        used = set()
        for c, u, v in sorted(cand, reverse=True):
            if u in used or v in used:
                continue
            used |= {u, v}
            link[lst[u]] = lst[v]
            link[lst[v]] = lst[u]
    strokes = []
    seen = set()
    for i, s in enumerate(segs):
        if i in seen:
            continue
        if s["closed"]:
            seen.add(i)
            strokes.append(dict(P=s["P"], closed=True, pin=(False, False)))
            continue
        # walk to one free end of the chain
        start, side = i, "a"
        guard = 0
        while (start, side) in link and guard < 50:
            nxt = link[(start, side)]
            if nxt[0] == i:
                break
            start, side = nxt[0], ("b" if nxt[1] == "a" else "a")
            guard += 1
            if start == i:
                break
        # walk forward from (start, side)
        cur, entry = start, side
        pts = []
        closed = False
        guard = 0
        pin_a = bool(segs[cur]["ja"] if entry == "a" else segs[cur]["jb"])
        while guard < 50:
            guard += 1
            seen.add(cur)
            P = segs[cur]["P"] if entry == "a" else segs[cur]["P"][::-1]
            pts.append(P if not pts else P[1:])
            out_side = "b" if entry == "a" else "a"
            if (cur, out_side) in link:
                nxt, nside = link[(cur, out_side)]
                if nxt in seen:
                    closed = nxt == start
                    break
                cur, entry = nxt, nside
            else:
                break
        last = segs[cur]
        pin_b = bool(last["jb"] if entry == "a" else last["ja"])
        strokes.append(dict(P=np.vstack(pts), closed=closed, pin=(pin_a and not closed, pin_b and not closed)))
    fitted = [fit_stroke(s["P"], s["closed"], s["pin"], sigma * (1.5 if s["closed"] else 1.0)) for s in strokes]
    fitted = [f for f in fitted if f is not None]
    return dict(strokes=fitted, holes=holes, sigma=sigma, opened=opened)


def fit_stroke(P, closed, pin, sigma, step=1.0):
    """smoothing cubic spline through a polyline; pinned ends weighted to stay put. -> dict(pts, closed, knots)."""
    from scipy.interpolate import splprep, splev
    P = np.asarray(P, float)
    if len(P) >= 2:
        d = np.hypot(*np.diff(P, axis=0).T)
        P = P[np.concatenate([[True], d > 1e-6])]
    if len(P) < 2:
        return dict(pts=P, closed=False, knots=0, pin=pin) if len(P) else None
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    L = s[-1]
    if L < 3 or len(P) < 5:
        n = max(2, int(L / step) + 1)
        u = np.linspace(0, L, n)
        Q = np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)
        return dict(pts=Q, closed=False, knots=0, pin=pin)
    n = max(5, int(L / step) + 1)
    u = np.linspace(0, L, n)
    Q = np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)
    if closed:
        Q = Q[:-1] if np.hypot(*(Q[0] - Q[-1])) < 1e-6 else Q
        Q = np.vstack([Q, Q[:1]])
    w = np.ones(len(Q))
    if not closed:
        k = min(len(Q) // 4, 3)
        if pin[0]:
            w[:max(1, k)] = 20.0
        if pin[1]:
            w[-max(1, k):] = 20.0
    try:
        tck, _ = splprep([Q[:, 0], Q[:, 1]], w=w, s=len(Q) * sigma * sigma, per=1 if closed else 0, k=3, quiet=2)
    except Exception:
        return dict(pts=Q, closed=closed, knots=len(Q), pin=pin)
    m = max(8, int(L / step) * 2)
    x, y = splev(np.linspace(0, 1, m), tck)
    pts = np.stack([x, y], 1)
    return dict(pts=pts, closed=closed, knots=int(len(tck[0]) - 2 * 3 - (0 if closed else 2)) + 2, pin=pin, tck=tck)


# ------------------------------------------------------------------ drawing
def nib_polygon(a, b, phi, n=24):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    e = np.stack([a * np.cos(t), b * np.sin(t)], 1)
    c, s = np.cos(phi), np.sin(phi)
    R = np.array([[c, -s], [s, c]])
    return e @ R.T


def render(strokes, nib, shape, ss=1, holes=None, extra=None):
    """strokes: list of dict(pts (x, y)).  nib: dict(w_thin, w_thick, phi (radians, y-down image frame)) in px.
    -> uint8 image (255 = ink) at ss x."""
    H, W = shape
    img = np.zeros((H * ss, W * ss), np.uint8)
    a, b = nib["w_thick"] / 2.0 * ss, nib["w_thin"] / 2.0 * ss
    poly = nib_polygon(a, b, nib["phi"])
    step = max(0.5, 0.25 * min(a, b))
    for st in strokes + (extra or []):
        P = np.asarray(st["pts"], float) * ss
        if len(P) == 0:
            continue
        if len(P) > 1:
            s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
            n = max(2, int(s[-1] / step) + 1)
            u = np.linspace(0, s[-1], n)
            P = np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)
        # light smoothing (2 samples = 2% of the x-height) so coordinate rounding (0.1 unit) and polyline vertices do
        # not read as curvature sign changes; real curves (radius >= 10% of the x-height) are unchanged
        from scipy.ndimage import gaussian_filter1d
        mode = "wrap" if st.get("closed") else "nearest"
        P = np.stack([gaussian_filter1d(P[:, 0], 2.0, mode=mode), gaussian_filter1d(P[:, 1], 2.0, mode=mode)], 1)
        prev = None
        for p in P:
            q = poly + p
            if prev is not None:
                hull = cv2.convexHull(np.round(np.vstack([q, prev]) * 4).astype(np.int32))
                cv2.fillConvexPoly(img, hull, 255, lineType=cv2.LINE_AA, shift=2)
            else:
                cv2.fillConvexPoly(img, np.round(q * 4).astype(np.int32), 255, lineType=cv2.LINE_AA, shift=2)
            prev = q
    return img


def nib_width(nib, theta):
    a, b = nib["w_thick"] / 2.0, nib["w_thin"] / 2.0
    d = theta - nib["phi"]
    return 2 * np.sqrt(a * a * np.sin(d) ** 2 + b * b * np.cos(d) ** 2)


# ------------------------------------------------------------------ metrics
def curvature_roughness(strokes, xh):
    """RMS of d(kappa)/ds along the strokes, in x-height units (kappa * xh, s / xh); plus the count of curvature
    sign changes per x-height of stroke (wiggles).  Ends (5% of each stroke) are left out."""
    vals, wig, total = [], 0, 0.0
    for st in strokes:
        P = np.asarray(st["pts"], float)
        if len(P) < 8:
            continue
        ds = np.hypot(*np.diff(P, axis=0).T)
        L = ds.sum()
        if L < 0.1 * xh:
            continue
        # uniform arc-length resampling (1% of the x-height) first, so rounding of stored coordinates and uneven
        # sample spacing do not read as curvature noise
        s = np.concatenate([[0], np.cumsum(ds)])
        u = np.arange(0, L, max(0.5, 0.01 * xh))
        if len(u) < 8:
            continue
        P = np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)
        # light smoothing (2 samples = 2% of the x-height) so coordinate rounding (0.1 unit) and polyline vertices do
        # not read as curvature sign changes; real curves (radius >= 10% of the x-height) are unchanged
        from scipy.ndimage import gaussian_filter1d
        mode = "wrap" if st.get("closed") else "nearest"
        P = np.stack([gaussian_filter1d(P[:, 0], 2.0, mode=mode), gaussian_filter1d(P[:, 1], 2.0, mode=mode)], 1)
        total += L
        x, y = P[:, 0], P[:, 1]
        dx, dy = np.gradient(x), np.gradient(y)
        ddx, ddy = np.gradient(dx), np.gradient(dy)
        sp = np.hypot(dx, dy) + 1e-9
        k = (dx * ddy - dy * ddx) / sp ** 3
        dk = np.gradient(k) / sp
        n = len(P)
        cut = max(1, int(0.05 * n))
        core_k, core_dk = k[cut:-cut], dk[cut:-cut]
        vals.append(core_dk * xh * xh)
        sig = np.sign(core_k[np.abs(core_k) * xh > 0.5])
        wig += int(np.sum(sig[1:] != sig[:-1])) if len(sig) > 1 else 0
    if not vals:
        return dict(roughness=0.0, wiggles_per_xh=0.0)
    v = np.concatenate(vals)
    return dict(roughness=round(float(np.sqrt(np.mean(v * v))), 2), wiggles_per_xh=round(wig / max(total / xh, 1e-6), 3))


def width_stats(ink, pen):
    """stroke widths of a drawn glyph (2 x distance transform on its skeleton, away from ends and joins)
    -> median / pen, coefficient of variation, blob area (ink deeper than 0.8 pen from the edge = wider than
    1.6 pens, in pen^2 units)."""
    m = ink.astype(bool)
    if not m.any():
        return dict(width_ratio=None, width_cv=None, blob_area=0.0)
    dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    sk = thin(m)
    nb = cv2.filter2D(sk.astype(np.float32), -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - sk
    special = sk & ((nb == 1) | (nb >= 3))
    bad = cv2.dilate(special.astype(np.uint8), _disk(max(1, pen))) > 0
    v = 2 * dt[sk & ~bad]
    if v.size < 5:
        v = 2 * dt[sk]
    blob = float((dt > 0.8 * pen).sum()) / (pen * pen)
    return dict(width_ratio=round(float(np.median(v)) / pen, 3) if v.size else None,
                width_cv=round(float(np.std(v) / max(np.mean(v), 1e-6)), 3) if v.size else None,
                blob_area=round(blob, 3))


def holes_kept(src_holes, ink, keep=0.4):
    """share of each source loop that is still open in the drawn glyph -> list of floats."""
    out = []
    n, lab = cv2.connectedComponents(src_holes.astype(np.uint8), connectivity=4)
    for i in range(1, n):
        h = lab == i
        out.append(float((h & ~ink.astype(bool)).sum() / max(1, h.sum())))
    return out
