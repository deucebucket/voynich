"""Image -> ink probability -> mask -> centreline strokes with width profiles.

trace_image() is the whole per-image pipeline (any crop or page). Coordinates are image pixels,
points are stored (x, y) in the output, (y, x) inside.
"""
import math

import numpy as np
import cv2

from . import enhance, skeleton as S

DEFAULTS = dict(
    stroke_px=6.0,        # typical stroke width at the image resolution
    t_hi=0.70,            # hysteresis: seed pixels (picked on synthetic train tiles for the learned fusion)
    t_lo=0.40,            # hysteresis: grow pixels (faded ink attached to seeds)
    min_area_w2=1.2,      # drop components smaller than this x stroke_px^2
    hole_w2=0.5,          # fill holes smaller than this x stroke_px^2
    spur_factor=1.6,
    bridge_gap_w=2.6,
    bridge_gap_px=16,
    bridge_angle=40.0,
    bridge_min_p=0.12,
    max_turn=45.0,
    min_stroke_px=4.0,    # drop strokes shorter than this (after pruning)
    taper_ratio=0.72,     # end width / body width below this = tapered end
    speck_len=10.0,       # isolated strokes shorter than this ...
    speck_p=0.75,         # ... with mean ink probability below this are dropped
)


def ch_free(ch, edges, deg):
    """True if the chain touches no junction (an isolated fragment)."""
    return all(deg[edges[k]["a"]] <= 2 and deg[edges[k]["b"]] <= 2 for k in ch["edges"])


def ink_mask(p, prm):
    sp = prm["stroke_px"]
    strong = (p >= prm["t_hi"]).astype(np.uint8)
    weak = (p >= prm["t_lo"]).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(weak, connectivity=8)
    if n <= 1:
        return weak.astype(bool)
    has = np.zeros(n, bool)
    has[np.unique(lab[strong > 0])] = True
    has[0] = False
    has &= st[:, cv2.CC_STAT_AREA] >= prm["min_area_w2"] * sp * sp
    m = has[lab]
    # fill pinholes (they would become tiny skeleton loops)
    inv = (~m).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    small = np.zeros(n, bool)
    small[1:] = st[1:, cv2.CC_STAT_AREA] < prm["hole_w2"] * sp * sp
    m |= small[lab] & (inv > 0)
    # light smoothing of the outline (reduces spurs)
    m = cv2.medianBlur(m.astype(np.uint8) * 255, 3) > 0
    return m


def catmull_bezier(pts):
    """Polyline (N,2 xy) -> SVG path 'd' of cubic Beziers through every point (Catmull-Rom, tension 0.5)."""
    if len(pts) == 1:
        x, y = pts[0]
        return f"M{x:.1f} {y:.1f}"
    if len(pts) == 2:
        return f"M{pts[0][0]:.1f} {pts[0][1]:.1f}L{pts[1][0]:.1f} {pts[1][1]:.1f}"
    P = np.vstack([pts[0], pts, pts[-1]])
    d = [f"M{P[1][0]:.1f} {P[1][1]:.1f}"]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = p1 + (p2 - p0) / 6.0
        c2 = p2 - (p3 - p1) / 6.0
        d.append(f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    return "".join(d)


def direction_estimate(widths, free_start, free_end, ratio):
    """Pen direction from end tapers. Only free ends (not at a junction) are judged.

    A tapered end (width falls to < ratio x body width over its last ~15%) is read as the pen lift;
    the other end, if blunt, as the landing. Returns 'forward' (start -> end), 'backward' or
    'not determinable'."""
    n = len(widths)
    if n < 12 or not (free_start and free_end):
        return "not determinable", None
    k = max(3, n // 7)
    body = float(np.median(widths[k:-k])) if n > 2 * k + 2 else float(np.median(widths))
    if body <= 0:
        return "not determinable", None
    a = float(np.mean(widths[1:k])) / body
    b = float(np.mean(widths[-k:-1])) / body
    ta, tb = a < ratio, b < ratio
    if tb and not ta and a >= 0.9:
        return "forward", round(b, 2)
    if ta and not tb and b >= 0.9:
        return "backward", round(a, 2)
    return "not determinable", None


def trace_image(rgb, prm=None, model=None, mask=None, keep_maps=False, prob=None):
    """prob: optional precomputed ink probability (skips the enhancement ensemble)."""
    prm = dict(DEFAULTS, **(prm or {}))
    sp = prm["stroke_px"]
    if prob is None:
        p, aux = enhance.ink_probability(rgb, sp, model=model, mask=mask, return_all=True)
    else:
        p, aux = prob.astype(np.float32), {}
    m = ink_mask(p, prm)
    dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    width = np.maximum(2.0 * dt - 1.0, 1.0) * m
    sk = S.thin(m)
    nodes, edges = S.graph(sk)
    edges = S.prune(nodes, edges, width, factor=prm["spur_factor"])
    edges, nb = S.bridge(nodes, edges, p, np.maximum(width, 1.0), max_gap_w=prm["bridge_gap_w"],
                         max_gap_px=prm["bridge_gap_px"], max_angle=prm["bridge_angle"],
                         min_mean_p=prm["bridge_min_p"])
    deg = S._degree(nodes, edges)
    chains, _ = S.strokes(nodes, edges, max_turn=prm["max_turn"])
    H, W = m.shape
    out = []
    for ci, ch in enumerate(chains):
        path = ch["path"]
        L = S.path_len(path)
        if L < prm["min_stroke_px"]:
            continue
        if L < prm["speck_len"] and ch_free(ch, edges, deg) and float(p[path[:, 0].astype(int), path[:, 1].astype(int)].mean()) < prm["speck_p"]:
            continue                       # isolated short faint fragment: vellum texture / speck
        rs = S.resample(S.smooth(path, 5), 1.0)
        iy = np.clip(rs[:, 0].round().astype(int), 0, H - 1)
        ix = np.clip(rs[:, 1].round().astype(int), 0, W - 1)
        w = width[iy, ix]
        w = np.where(w > 0, w, np.maximum(1.0, np.median(w[w > 0]) if (w > 0).any() else 1.0))
        pr = p[iy, ix]
        e0, e1 = edges[ch["edges"][0]], edges[ch["edges"][-1]]
        # which node is at the chain start / end
        a0 = e0["a"] if np.array_equal(e0["path"][0], path[0].astype(np.int32)) else e0["b"]
        a1 = e1["b"] if np.array_equal(e1["path"][-1], path[-1].astype(np.int32)) else e1["a"]
        free0, free1 = deg[a0] == 1, deg[a1] == 1
        closed = bool(np.hypot(*(path[0] - path[-1])) < 1.5 and L > 6)
        direc, tap = direction_estimate(w, free0, free1, prm["taper_ratio"])
        simp = S.simplify(rs, 0.7)
        # widths at the simplified points
        sy = np.clip(simp[:, 0].round().astype(int), 0, H - 1)
        sx = np.clip(simp[:, 1].round().astype(int), 0, W - 1)
        sw = width[sy, sx]
        sw = np.where(sw > 0, sw, float(np.median(w)))
        out.append(dict(
            pts=simp[:, ::-1].astype(np.float32),           # (x, y)
            w=sw.astype(np.float32),
            dense=rs[:, ::-1].astype(np.float32),           # 1 px resampled centreline (x, y)
            dense_w=w.astype(np.float32),
            length=round(L, 1),
            mean_w=round(float(np.median(w)), 2),
            mean_p=round(float(pr.mean()), 3),
            min_p=round(float(np.percentile(pr, 10)), 3),
            bridged=bool(ch["bridged"]),
            free_ends=[bool(free0), bool(free1)],
            closed=closed,
            nodes=[int(a0), int(a1)],
            direction=direc, taper=tap,
        ))
    # connected ink components over strokes (strokes sharing a node)
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for st in out:
        a, b = st["nodes"]
        parent[find(a)] = find(b)
    for e in edges:                      # nodes linked through edges whose strokes were dropped as too short
        parent[find(e["a"])] = find(e["b"])
    for st in out:
        st["comp"] = int(find(st["nodes"][0]))
    junc = S.junction_points(nodes, edges)
    res = dict(strokes=out, junctions=[(x, y) for (y, x) in junc], n_bridges=nb, shape=(H, W))
    if keep_maps:
        res.update(prob=p, mask=m, skel=sk, width=width, aux=aux)
    return res
