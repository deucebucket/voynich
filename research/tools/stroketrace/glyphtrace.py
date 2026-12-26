"""Glyph master retracer: many registered instances of one glyph -> one clean, complete, smooth outline.

Generic (no manuscript-specific code).  Input: bool ink masks of the instances, already registered to a common
frame (any size; the caller's canvas), the pen width to draw with, and a tolerance in pixels.  Built for the
failure modes of mean-mask masters: faint hairlines that fall below a mean threshold, crossbars that lose
contact with their stems, hook and plume tips cut short, joins in runs of small strokes that break, and loops
that stay half drawn.

Steps
  1. Support: S = share of instances with ink within `tol` px (dilated masks).  A stroke that most instances
     have is kept even if it is a faint hairline in each one, because support counts presence, not darkness.
  2. Centreline: skeleton of S >= `support` (default 0.6) with the instances' loops (holes of their mean ink)
     carved out, opened by 1 px; the loops are also kept open in the drawing.  Short spurs (free end, length
     < `spur` px) are pruned.  Closed loops of the support region stay closed, so loops are drawn whole.
  3. Joins: a free end within `join` px of another stroke, where the instances' mean ink along the bridging
     segment is >= 0.25, is joined to it (broken joins and stems that stop short of a crossbar are closed).
     Free ends are then extended along their tangent while support stays >= `support` (hook and plume tips).
  4. Smoothing: every centreline path is resampled at 1 px and smoothed (Gaussian, sigma `smooth` px) with its
     junction and end points held fixed, then fitted as Catmull-Rom cubic Beziers.
  5. Residual recovery: consensus ink (instances' mean >= 0.5) still not reached by the drawn strokes is a lost
     stroke (a short tail, a hook folded into a join, the curl of a small glyph); each piece >= `residual` x pen^2
     px adds its own centreline, bridged to the nearest stroke, and the glyph is drawn again.
  6. Drawing: every path is stroked at a constant pen width (round caps and joins) at `ss` x supersampling.
     Returns the hi-res bitmap; the caller vectorises it (potrace) so the outline is the union of smooth
     constant-width strokes.

CPU only, numpy + OpenCV.
"""
import numpy as np
import cv2


def _disk(r):
    r = max(1, int(round(r)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def thin(mask):
    """Zhang-Suen thinning (vectorised)."""
    img = np.pad(mask.astype(np.uint8), 1)
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = img
            p2, p3, p4 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:]
            p5, p6, p7 = P[2:, 2:], P[2:, 1:-1], P[2:, :-2]
            p8, p9 = P[1:-1, :-2], P[:-2, :-2]
            c = P[1:-1, 1:-1]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(x.astype(np.int32) for x in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int32) for i in range(8))
            if step == 0:
                m = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                m = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rem = (c == 1) & (B >= 2) & (B <= 6) & (A == 1) & m
            if rem.any():
                img = img.copy()
                img[1:-1, 1:-1][rem] = 0
                changed = True
    return img[1:-1, 1:-1].astype(bool)


_NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def _neighbours(sk, y, x):
    H, W = sk.shape
    return [(y + dy, x + dx) for dy, dx in _NB if 0 <= y + dy < H and 0 <= x + dx < W and sk[y + dy, x + dx]]


def graph(sk):
    """skeleton -> list of pixel paths [(y, x) ...] between nodes (ends / junctions), plus closed loops.
    Each non-node pixel is walked once (a path never revisits a pixel), so thick spots cannot make a walk wander."""
    sk = sk.copy()
    deg = np.zeros(sk.shape, np.int32)
    ys, xs = np.nonzero(sk)
    for y, x in zip(ys, xs):
        deg[y, x] = len(_neighbours(sk, y, x))
    node = sk & (deg != 2)
    used = np.zeros(sk.shape, bool)
    paths = []
    for y, x in zip(*np.nonzero(node)):
        for n in _neighbours(sk, y, x):
            if node[n]:
                if (n, (y, x)) not in {(p[0], p[-1]) for p in paths if len(p) == 2}:
                    paths.append([(y, x), n])
                continue
            if used[n]:
                continue
            path = [(y, x), n]
            seen = {(y, x), n}
            used[n] = True
            cur = n
            while True:
                nxt = [p for p in _neighbours(sk, *cur) if p not in seen and (node[p] or not used[p])]
                if not nxt:
                    break
                nn = [p for p in nxt if node[p]]
                cur = nn[0] if nn and len(path) > 1 and not [p for p in nxt if not node[p]] else nxt[0]
                path.append(cur)
                seen.add(cur)
                if node[cur]:
                    break
                used[cur] = True
            paths.append(path)
    rest = sk & ~used & ~node
    while rest.any():
        y, x = map(int, np.argwhere(rest)[0])
        path = [(y, x)]
        seen = {(y, x)}
        cur = (y, x)
        while True:
            nxt = [p for p in _neighbours(sk, *cur) if rest[p] and p not in seen]
            if not nxt:
                break
            cur = nxt[0]
            path.append(cur)
            seen.add(cur)
        for q in path:
            rest[q] = False
        if len(path) >= 4:
            path.append(path[0])
            paths.append(path)
    return paths, node, deg


def prune(sk, spur):
    """remove free-end branches shorter than spur px (repeated twice)."""
    for _ in range(2):
        paths, node, deg = graph(sk)
        removed = False
        for p in paths:
            a, b = p[0], p[-1]
            if a == b:
                continue
            free_a, free_b = deg[a] <= 1, deg[b] <= 1
            if (free_a ^ free_b) and len(p) < spur:
                for q in (p[1:] if not free_a else p[:-1]):
                    if free_a or q != a:
                        sk[q] = False
                removed = True
        if not removed:
            break
        sk = thin(sk)
    return sk


def _tangent(path, k=6):
    p = np.array(path[: min(len(path), k + 1)], float)
    if len(p) < 2:
        return np.zeros(2)
    v = p[0] - p[-1]
    n = np.hypot(*v)
    return v / n if n else v


def joins(sk, mean, join, min_ink=0.25):
    """bridge free ends to nearby strokes when the instances' mean ink supports the bridge."""
    paths, node, deg = graph(sk)
    ends = [(p[0], p) for p in paths if deg[p[0]] <= 1] + [(p[-1], p[::-1]) for p in paths if deg[p[-1]] <= 1 and p[0] != p[-1]]
    out = sk.copy()
    ys, xs = np.nonzero(sk)
    pts = np.stack([ys, xs], 1)
    for (ey, ex), path in ends:
        own = set(path[: max(3, int(2 * join))])
        d = np.hypot(pts[:, 0] - ey, pts[:, 1] - ex)
        cand = [(dd, tuple(q)) for dd, q in zip(d, pts) if 2 < dd <= join and tuple(q) not in own]
        if not cand:
            continue
        dd, (qy, qx) = min(cand)
        n = int(np.ceil(dd)) + 1
        line_y = np.linspace(ey, qy, n)
        line_x = np.linspace(ex, qx, n)
        ink = mean[np.round(line_y).astype(int), np.round(line_x).astype(int)]
        if ink.min() >= min_ink:
            cv2.line(out.view(np.uint8), (int(ex), int(ey)), (int(qx), int(qy)), 1, 1)
    return thin(out)


def extend(sk, S, support, max_len):
    """grow free ends along their tangent while the support stays >= support (tips cut short)."""
    paths, node, deg = graph(sk)
    out = sk.copy()
    H, W = sk.shape
    for p in paths:
        for path in (p, p[::-1]):
            e = path[0]
            if deg[e] > 1 or p[0] == p[-1]:
                continue
            t = _tangent(path)
            y, x = float(e[0]), float(e[1])
            for _ in range(int(max_len)):
                y, x = y + t[0], x + t[1]
                iy, ix = int(round(y)), int(round(x))
                if not (0 <= iy < H and 0 <= ix < W) or S[iy, ix] < support:
                    break
                out[iy, ix] = True
    return thin(out)


def smooth_path(path, sigma):
    p = np.array(path, float)[:, ::-1]                    # (x, y)
    if len(p) < 3:
        return p
    closed = tuple(path[0]) == tuple(path[-1])
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    if L < 2:
        return p
    n = max(3, int(L) + 1)
    u = np.linspace(0, L, n)
    q = np.stack([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])], 1)
    k = int(3 * sigma)
    if k < 1:
        return q
    x = np.arange(-k, k + 1)
    w = np.exp(-x * x / (2 * sigma * sigma))
    w /= w.sum()
    if closed:
        qq = np.concatenate([q[-k - 1:-1], q, q[1:k + 1]])
        r = np.stack([np.convolve(qq[:, i], w, mode="valid") for i in range(2)], 1)
        return r
    qq = np.concatenate([np.repeat(q[:1], k, 0), q, np.repeat(q[-1:], k, 0)])
    r = np.stack([np.convolve(qq[:, i], w, mode="valid") for i in range(2)], 1)
    # hold the ends (junctions / tips) fixed, blend into the smoothed body
    m = min(len(r), 2 * k)
    for i in range(min(m, len(r) // 2)):
        a = 1.0 - i / max(1, m)
        r[i] = a * q[i] + (1 - a) * r[i]
        r[-1 - i] = a * q[-1 - i] + (1 - a) * r[-1 - i]
    return r


def catmull_rom(p, step=0.25):
    """dense samples of the Catmull-Rom cubic through the points of p (x, y)."""
    if len(p) < 3:
        return p
    p = p[:: max(1, len(p) // 60)] if len(p) > 120 else p
    P = np.concatenate([p[:1], p, p[-1:]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.arange(0, 1, step):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)


def loop_holes(shape, min_area):
    """enclosed background regions of a binary shape (its loops), union mask."""
    inv = (~shape.astype(bool)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    H, W = shape.shape
    out = np.zeros(shape.shape, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w >= W or y + h >= H or a < min_area:
            continue
        out |= lab == i
    return out


def short_strokes(sk, reg, pen):
    """a short fat stroke (a minim, a dot-like tick) thins to a stub or a tiny zigzag.  For every component of the
    support region whose skeleton is shorter than 60% of its own long axis minus the pen, the skeleton is
    replaced by the principal-axis segment of the component (length = axis - pen, so round caps restore it)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(reg.astype(np.uint8), connectivity=8)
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
        if L > 4 * pen or w[0] > 0.5 * w[1]:
            continue                                   # long strokes and round blobs keep their skeleton
        if (sk & comp).sum() >= 0.6 * max(1.0, L - pen):
            continue
        out[comp] = False
        half = max(1.0, (L - pen) / 2)
        c = mu + d * (proj.max() + proj.min()) / 2
        a, b = c - d * half, c + d * half
        cv2.line(out.view(np.uint8), (int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1]))), 1, 1)
    return out


def retrace(aligned, pen, tol=3, support=0.6, spur=None, join=None, smooth=2.0, ss=8, extend_px=None, mean=None, S=None,
            residual=0.4):
    """aligned: list of bool masks in one frame; pen: stroke width (px).  -> dict(bitmap (ss x), mask (1 x), paths)."""
    A = np.stack([a > 0.5 for a in aligned])
    if S is None:
        S = np.mean([cv2.dilate(a.astype(np.uint8), _disk(tol)) > 0 for a in A], 0)
    if mean is None:
        mean = A.mean(0)
    spur = spur if spur is not None else max(4, 0.6 * pen)
    join = join if join is not None else max(4, 1.6 * pen)
    extend_px = extend_px if extend_px is not None else 2 * tol
    # loops of the instances (holes of their mean ink): carved out of the support region before thinning, so the
    # centreline runs round the loop instead of through it, and kept open in the drawing (a loop is never drawn shut)
    hole = loop_holes(mean >= 0.5, min_area=max(4.0, 0.25 * pen * pen))
    reg = S >= support
    reg &= ~(cv2.dilate(hole.astype(np.uint8), _disk(1)) > 0)
    reg = cv2.morphologyEx(reg.astype(np.uint8), cv2.MORPH_OPEN, _disk(1)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(reg.astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 3 * pen * pen:
            reg[lab == i] = False
    sk = thin(reg)
    sk = prune(sk, spur)
    sk = short_strokes(sk, reg, pen)
    sk = joins(sk, cv2.GaussianBlur(mean.astype(np.float32), (0, 0), 1.0), join)
    sk = extend(sk, S, support, extend_px)
    H, W = sk.shape
    big, smooth_paths = _draw(sk, pen, smooth, ss, hole)
    small = cv2.resize(big.astype(np.float32) / 255.0, (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    # residual recovery: consensus ink (mean >= 0.5) that the drawn strokes do not reach is a stroke the centreline
    # lost (a short tail, a hook folded into a thick join, the curl of a small glyph).  Each residual piece with at
    # least `residual` x pen^2 px adds its own centreline, bridged to the nearest drawn stroke, and the glyph is drawn
    # again.
    recovered = 0
    core = (mean >= 0.5) & ~hole
    res = core & ~(cv2.dilate(small.astype(np.uint8), _disk(max(2, 0.4 * pen))) > 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats(res.astype(np.uint8), connectivity=8)
    add = sk.copy()
    ys, xs = np.nonzero(sk)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < residual * pen * pen:
            continue
        comp = lab == i
        csk = thin(cv2.dilate(comp.astype(np.uint8), _disk(1)) > 0) & comp
        if not csk.any():
            continue
        cy, cx = np.nonzero(csk)
        if len(ys):
            d = (ys[:, None] - cy[None, :]) ** 2 + (xs[:, None] - cx[None, :]) ** 2
            k = np.unravel_index(np.argmin(d), d.shape)
            if np.sqrt(d[k]) <= 2.5 * pen:
                cv2.line(add.view(np.uint8), (int(xs[k[0]]), int(ys[k[0]])), (int(cx[k[1]]), int(cy[k[1]])), 1, 1)
        add |= csk
        recovered += 1
    if recovered:
        sk = prune(thin(add), spur)
        big, smooth_paths = _draw(sk, pen, smooth, ss, hole)
        small = cv2.resize(big.astype(np.float32) / 255.0, (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    return dict(bitmap=big >= 128, mask=small, paths=smooth_paths, skeleton=sk, support=S, recovered=recovered)


def _draw(sk, pen, smooth, ss, hole):
    paths, _, _ = graph(sk)
    H, W = sk.shape
    big = np.zeros((H * ss, W * ss), np.uint8)
    r = max(1, int(round(pen * ss / 2)))
    smooth_paths = []
    for p in paths:
        if len(p) < 2:
            continue
        q = smooth_path(p, smooth)
        c = catmull_rom(q) if len(q) >= 3 else q
        smooth_paths.append(c)
        pts = np.round((c + 0.5) * ss).astype(np.int32)
        cv2.polylines(big, [pts], False, 255, thickness=2 * r, lineType=cv2.LINE_AA)
        for e in (pts[0], pts[-1]):
            cv2.circle(big, tuple(int(v) for v in e), r, 255, -1, lineType=cv2.LINE_AA)
    for y, x in zip(*np.nonzero(sk)):
        if len(_neighbours(sk, y, x)) == 0:
            cv2.circle(big, (int((x + 0.5) * ss), int((y + 0.5) * ss)), r, 255, -1, lineType=cv2.LINE_AA)
    if hole.any():
        hb = cv2.resize(hole.astype(np.uint8), (W * ss, H * ss), interpolation=cv2.INTER_NEAREST)
        hb = cv2.GaussianBlur(hb.astype(np.float32), (0, 0), ss / 2.0) >= 0.5
        big[hb] = 0
    return big, smooth_paths


def vectorise(bitmap, alphamax=1.0, opttolerance=0.2, turdsize=8):
    """bool bitmap -> list of closed contours, each a list of cubic segments (start, [(c1, c2, end) ...]) in bitmap px.
    Uses the `potrace` Python module (pure-Python port); corner segments become straight cubics."""
    import potrace
    bm = potrace.Bitmap(~bitmap.astype(bool))          # this module traces the False pixels as ink
    plist = bm.trace(turdsize=turdsize, alphamax=alphamax, opticurve=True, opttolerance=opttolerance)
    out = []
    for curve in plist:
        start = (curve.start_point.x, curve.start_point.y)
        segs = []
        cur = start
        for s in curve.segments:
            if s.is_corner:
                c, e = (s.c.x, s.c.y), (s.end_point.x, s.end_point.y)
                segs.append((cur, cur, c))
                segs.append((c, c, e))
                cur = e
            else:
                segs.append(((s.c1.x, s.c1.y), (s.c2.x, s.c2.y), (s.end_point.x, s.end_point.y)))
                cur = segs[-1][2]
        out.append((start, segs))
    return out
