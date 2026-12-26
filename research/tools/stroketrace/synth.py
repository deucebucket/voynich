"""Synthetic validation tiles: known strokes rendered onto real page backgrounds.

Two stroke families:
- "pen": pseudo-handwriting from pen paths (parametric glyph templates with random jitter, slant,
  scale; round pen whose width tapers at chosen ends). Centrelines, junctions, line membership and
  pen direction are exact by construction.
- "master": glyph master images (binary shapes) set as words on text lines; the ground-truth
  centreline is the skeleton of the master traced at 4x resolution (a proxy, stated as such).

Conditions:
- clean:    background windows without ink or paint;
- faded:    ink opacity 0.25-0.5 with blotchy drop-outs (gaps along strokes);
- paint:    a translucent wash of a real paint colour (sampled from painted areas) over the ink, with
            a smooth coverage field (0.15-0.8) and fine texture;
- drawings: clean background plus long, wider "drawing outline" curves crossing the text lines.

Rendering: 4x supersampled coverage -> area downsample -> multiplicative ink model
(out = bg * (1 - a * (1 - ratio))), optical blur, sensor noise, JPEG round trip.
Everything is seeded.
"""
import io
import math

import numpy as np
import cv2
from PIL import Image

from . import enhance, skeleton as S

TILE_W, TILE_H = 420, 300
SS = 4


# ------------------------------------------------------------------ backgrounds
def harvest_backgrounds(page_paths, n_clean=60, n_paint=60, seed=0, stroke_px=6.0):
    """Random TILE windows from page interiors without ink or paint, real paint colours, ink/vellum ratio."""
    rng = np.random.default_rng(seed)
    clean, paint, inkcols = [], [], []
    per = lambda n: n // len(page_paths) + 1
    for path in page_paths:
        rgb = np.asarray(Image.open(path).convert("RGB"))
        H, W = rgb.shape[:2]
        sm = cv2.resize(rgb, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(sm, cv2.COLOR_RGB2GRAY).astype(np.float32)
        mask = enhance.page_region(g)
        dark = 1 - g / enhance.background(g, stroke_px / 2)
        rlab = cv2.cvtColor(sm.astype(np.float32) / 255, cv2.COLOR_RGB2Lab)
        sel = mask[::8, ::8]
        rmed = np.median(rlab[::8, ::8][sel].reshape(-1, 3), 0)
        rchroma = np.hypot(rlab[..., 1] - rmed[1], rlab[..., 2] - rmed[2])
        inkish = (dark > 0.2) & (rchroma < 14)
        strong = mask & (dark > 0.35) & (rchroma < 14)
        vel = mask & (dark < 0.05) & (rchroma < 6)
        if strong.sum() > 200 and vel.sum() > 1000:
            inkcols.append(np.median(sm[strong], 0) / np.maximum(np.median(sm[vel], 0), 1))
        got_c, got_p = 0, per(n_paint)
        th, tw = TILE_H // 2, TILE_W // 2
        for _ in range(600):
            if got_c >= per(n_clean) and got_p >= per(n_paint):
                break
            y = int(rng.integers(0, H // 2 - th)); x = int(rng.integers(0, W // 2 - tw))
            if not mask[y:y + th, x:x + tw].all():
                continue
            ink_frac = inkish[y:y + th, x:x + tw].mean()
            paint_frac = (rchroma[y:y + th, x:x + tw] > 12).mean()
            win = rgb[2 * y:2 * y + TILE_H, 2 * x:2 * x + TILE_W].copy()
            if ink_frac < 0.003 and paint_frac < 0.05 and got_c < per(n_clean):
                clean.append(dict(img=win, src=str(path), xy=(2 * x, 2 * y))); got_c += 1
        # real paint colours: strongly chromatic pixels away from outlines
        pm = (mask & (rchroma > 15) & (dark < 0.3)).astype(np.uint8)
        pm = cv2.erode(pm, np.ones((5, 5), np.uint8)) > 0
        if pm.sum() > 500:
            ys, xs = np.nonzero(pm)
            pick = rng.choice(len(ys), min(400, len(ys)), replace=False)
            for i in pick:
                paint.append(sm[ys[i], xs[i]].astype(np.float32))
    ink_ratio = np.median(np.array(inkcols), 0) if inkcols else np.array([0.45, 0.42, 0.38])
    return clean, paint, ink_ratio


# ------------------------------------------------------------------ pen glyph templates
def _bez(p, n=40):
    p = np.asarray(p, float)
    t = np.linspace(0, 1, n)[:, None]
    if len(p) == 4:
        return ((1 - t) ** 3) * p[0] + 3 * ((1 - t) ** 2) * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]
    if len(p) == 3:
        return ((1 - t) ** 2) * p[0] + 2 * (1 - t) * t * p[1] + t * t * p[2]
    return (1 - t) * p[0] + t * p[1]


def _ellipse(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=60):
    t = np.linspace(a0, a1, n)
    return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)


# glyph templates in x-height units: x right, y down, baseline y=1, x-height top y=0.
def _templates():
    T = {}
    T["o"] = lambda r: [_ellipse(0.42, 0.5, 0.36 + r(0.05), 0.48 + r(0.04), -math.pi / 2, 1.5 * math.pi)]
    T["c"] = lambda r: [_ellipse(0.4, 0.5, 0.34, 0.47, -0.3 * math.pi, -1.65 * math.pi, 40)[::-1]]
    T["i"] = lambda r: [_bez([(0.15, 0.05), (0.12 + r(0.05), 0.5), (0.15, 0.95)], 20)]
    T["e"] = lambda r: [_ellipse(0.35, 0.55, 0.3, 0.42, 1.5 * math.pi, 0.4 * math.pi + 2 * math.pi, 40)[::-1],
                        _bez([(0.3, -0.05), (0.42, 0.25)], 10)]
    T["l"] = lambda r: [_bez([(0.25, -1.1 + r(0.1)), (0.2, 0.0), (0.2 + r(0.05), 0.95)], 40),
                        _bez([(0.2, 0.95), (0.45, 1.05), (0.65, 0.75)], 16)]
    T["y"] = lambda r: [_ellipse(0.42, 0.45, 0.32, 0.42, -0.9 * math.pi, 0.5 * math.pi, 36),
                        _bez([(0.74, 0.45), (0.8, 1.2), (0.5 + r(0.1), 1.75), (0.1, 1.6)], 40)]
    T["q"] = lambda r: [_bez([(0.1, 0.3), (0.5, -0.2), (0.75, 0.6), (0.25, 0.95)], 30),
                        _bez([(0.6, 0.55), (0.55, 1.2), (0.5 + r(0.1), 1.8)], 30)]
    T["t"] = lambda r: [_bez([(0.25, -1.0), (0.22, 0.0), (0.25, 1.0)], 40),
                        _bez([(0.75, -1.0), (0.72, 0.0), (0.75, 1.0)], 40),
                        np.vstack([_bez([(-0.1, 0.3), (0.2, -0.6), (0.6, -0.6), (1.1, 0.3)], 40)])]
    T["k"] = lambda r: [_bez([(0.3, -1.1), (0.28, 0.0), (0.3, 1.0)], 40),
                        _ellipse(0.62, -0.1, 0.33, 0.28, math.pi, 2.9 * math.pi, 50)]
    T["d"] = lambda r: [_ellipse(0.38, 0.55, 0.32, 0.42, 0, 2 * math.pi, 50),
                        _bez([(0.7, 0.5), (0.85, -0.6), (0.3, -0.9), (0.1, -0.4)], 40)]
    T["r"] = lambda r: [_bez([(0.15, 0.1), (0.1, 0.6), (0.2, 1.0)], 20),
                        _bez([(0.15, 0.25), (0.5, -0.2), (0.75, 0.3)], 20)]
    T["n"] = lambda r: [_bez([(0.1, 0.1), (0.15, 0.6), (0.25, 1.0)], 20),
                        _bez([(0.25, 1.0), (0.6, 0.6), (0.6, -0.3), (0.95, -0.2)], 30)]
    return T


TEMPL = _templates()
WIDTHS = {"o": 0.85, "c": 0.75, "i": 0.35, "e": 0.7, "l": 0.75, "y": 0.9, "q": 0.85, "t": 1.15, "k": 1.0, "d": 0.85,
          "r": 0.8, "n": 1.0}
FREQ = {"o": 5, "c": 3, "i": 5, "e": 4, "l": 2, "y": 3, "q": 1.5, "t": 1, "k": 1, "d": 2, "r": 2, "n": 2}


def _width_profile(n, base, taper_start, taper_end, rng):
    w = np.full(n, base, float)
    w *= 1 + 0.08 * np.sin(np.linspace(0, rng.uniform(2, 6), n) + rng.uniform(0, 6))
    k = max(3, n // 5)
    if taper_end:
        w[-k:] *= np.linspace(1.0, 0.35, k)
    if taper_start:
        w[:k] *= np.linspace(0.35, 1.0, k)
    return w


def pen_line(rng, x0, x1, cy, xh, base_w, line_id, next_cy=None, cross_prob=0.0):
    """One text line of pen glyphs. -> list of strokes dict(pts (N,2 xy), w (N), line, glyph, cls, dir, taper)."""
    keys = list(TEMPL)
    pr = np.array([FREQ[k] for k in keys], float)
    pr /= pr.sum()
    x = x0 + rng.uniform(0, 10)
    out = []
    gi = 0
    slant = rng.uniform(-0.12, 0.08)
    while True:
        wl = int(rng.integers(2, 6))
        word = [keys[i] for i in rng.choice(len(keys), wl, p=pr)]
        total = sum(WIDTHS[g] for g in word) * xh * 1.15
        if x + total > x1:
            break
        for g in word:
            sc = xh * rng.uniform(0.92, 1.08)
            r = lambda s: rng.uniform(-s, s)
            parts = TEMPL[g](r)
            base_y = cy - 0.5 * xh
            for si, p in enumerate(parts):
                q = p.copy()
                q[:, 0] = x + q[:, 0] * sc + (q[:, 1] - 0.5) * sc * slant
                q[:, 1] = base_y + q[:, 1] * sc
                q += rng.normal(0, 0.25, q.shape)
                q = cv2.GaussianBlur(q.reshape(-1, 1, 2).astype(np.float32), (1, 5), 0).reshape(-1, 2) if len(q) > 6 else q
                n = len(q)
                closed = g == "o" and si == 0
                tap_end = (not closed) and rng.random() < 0.5
                tap_start = (not closed) and (not tap_end) and rng.random() < 0.15
                w = _width_profile(n, base_w * rng.uniform(0.85, 1.15), tap_start, tap_end, rng)
                d = "forward" if tap_end and not tap_start else ("backward" if tap_start and not tap_end else None)
                out.append(dict(pts=q, w=w, line=line_id, glyph=f"{line_id}.{gi}", cls="text", dir=d, closed=closed))
            # interline join: extend a descender into the next line's x-height zone
            if next_cy is not None and g in ("y", "q", "l") and rng.random() < cross_prob:
                last = out[-1]
                tip = last["pts"][-1]
                tgt = np.array([tip[0] + rng.uniform(-0.6, 0.4) * xh, next_cy - rng.uniform(0.0, 0.3) * xh])
                ext = _bez([tip, (tip + tgt) / 2 + rng.normal(0, 2, 2), tgt], max(12, int(np.hypot(*(tgt - tip)) / 2)))
                last["pts"] = np.vstack([last["pts"], ext[1:]])
                last["w"] = _width_profile(len(last["pts"]), float(np.median(last["w"])), False, True, rng)
                last["dir"] = "forward"
                last["cross_to"] = line_id + 1
            x += WIDTHS[g] * sc + rng.uniform(0.05, 0.2) * xh
            gi += 1
        x += rng.uniform(0.6, 1.1) * xh
    return out


def drawing_curves(rng, n, base_w):
    out = []
    for _ in range(n):
        p0 = np.array([rng.uniform(-40, TILE_W + 40), rng.uniform(-40, TILE_H + 40)])
        ang = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(250, 520)
        p3 = p0 + L * np.array([math.cos(ang), math.sin(ang)])
        c1 = p0 + rng.normal(0, 90, 2)
        c2 = p3 + rng.normal(0, 90, 2)
        q = _bez([p0, c1, c2, p3], int(L / 2))
        w = np.full(len(q), base_w * rng.uniform(1.1, 1.6))
        out.append(dict(pts=q, w=w, line=None, glyph=None, cls="drawing", dir=None, closed=False))
    return out


def render_strokes(strokes, shape):
    """Coverage alpha (float 0..1) at tile resolution from 4x supersampled round-pen discs."""
    H, W = shape
    big = np.zeros((H * SS, W * SS), np.uint8)
    for s in strokes:
        q = metrics_resample(s["pts"], 0.5)
        w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(s["w"])), s["w"])
        for (x, y), ww in zip(q, w):
            cv2.circle(big, (int(round(x * SS * 16)), int(round(y * SS * 16))), max(1, int(round(ww / 2 * SS * 16))), 255, -1,
                       lineType=cv2.LINE_8, shift=4)
    return cv2.resize(big.astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)


def metrics_resample(pts, step):
    from .metrics import resample_xy
    return resample_xy(pts, step)


def composite(bg, alpha, ink_ratio, rng, opacity=1.0, dropout=0.0, wash=None):
    a = alpha * opacity
    if dropout > 0:
        nz = cv2.GaussianBlur(rng.normal(0, 1, alpha.shape).astype(np.float32), (0, 0), 3.0)
        nz = (nz - nz.mean()) / (nz.std() + 1e-6)
        a = a * np.clip(1 - dropout * (nz > 0.6) * 0.85 - dropout * 0.3 * (nz > 0.0), 0.05, 1)
    var = cv2.GaussianBlur(rng.normal(0, 1, alpha.shape).astype(np.float32), (0, 0), 6.0)
    a = a * np.clip(0.9 + 0.5 * var / (var.std() + 1e-6) * 0.15, 0.6, 1.1)
    img = bg.astype(np.float32) * (1 - a[..., None] * (1 - np.asarray(ink_ratio, np.float32)[None, None, :]))
    if wash is not None:
        col, beta = wash
        img = img * (1 - beta[..., None]) + col[None, None, :] * beta[..., None]
    img = cv2.GaussianBlur(img, (0, 0), 0.6)
    img += rng.normal(0, 2.0, img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, "JPEG", quality=88)
    return np.asarray(Image.open(io.BytesIO(buf.getvalue())).convert("RGB"))


def junctions_from_strokes(strokes, shape, require_cls=None):
    """Exact-geometry GT junctions: crossings and touches between different strokes, and self-crossings.

    A contact is where two centreline points of different strokes (or far-apart points of one stroke)
    are closer than half the sum of their widths; contacts are clustered (radius 8 px) to one point."""
    pts, ws, sid, arc = [], [], [], []
    for k, s in enumerate(strokes):
        q = metrics_resample(s["pts"], 1.0)
        w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(s["w"])), s["w"])
        pts.append(q); ws.append(w); sid.append(np.full(len(q), k)); arc.append(np.arange(len(q)))
    if not pts:
        return []
    P = np.concatenate(pts); Wd = np.concatenate(ws); I = np.concatenate(sid); A = np.concatenate(arc)
    inside = (P[:, 0] >= 0) & (P[:, 0] < shape[1]) & (P[:, 1] >= 0) & (P[:, 1] < shape[0])
    P, Wd, I, A = P[inside], Wd[inside], I[inside], A[inside]
    from scipy.spatial import cKDTree
    tr = cKDTree(P)
    pairs = tr.query_pairs(r=float(Wd.max()) if len(Wd) else 1.0, output_type="ndarray")
    hits = []
    for i, j in pairs:
        d = np.hypot(*(P[i] - P[j]))
        if d > 0.5 * (Wd[i] + Wd[j]) * 0.9:
            continue
        if require_cls and require_cls not in (strokes[I[i]].get("cls"), strokes[I[j]].get("cls")):
            continue
        if I[i] == I[j]:
            if abs(A[i] - A[j]) < 3 * max(Wd[i], Wd[j]) + 6:
                continue
            s = strokes[I[i]]
            if s.get("closed") and (min(A[i], A[j]) < 4 * Wd[i] and abs(A[i] - A[j]) > len(pts[I[i]]) - 4 * Wd[i] - 6):
                continue     # closure of a closed loop is not a junction
        hits.append((P[i] + P[j]) / 2)
    if not hits:
        return []
    H = np.array(hits)
    lab = -np.ones(len(H), int)
    c = 0
    for i in range(len(H)):
        if lab[i] >= 0:
            continue
        stack = [i]; lab[i] = c
        while stack:
            u = stack.pop()
            for v in np.nonzero((lab < 0) & (np.hypot(*(H - H[u]).T) < 8))[0]:
                lab[v] = c; stack.append(v)
        c += 1
    return [tuple(H[lab == k].mean(0)) for k in range(c)]


# ------------------------------------------------------------------ master glyph family
def master_strokes(shape_img, scale):
    """GT centreline of one master glyph: thin at 4x, prune spurs, chain, scale back. -> list of (N,2 xy)."""
    big = cv2.resize(shape_img.astype(np.float32), None, fx=4 * scale, fy=4 * scale, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), 2.0) > 0.5
    sk = S.thin(big)
    nodes, edges = S.graph(sk)
    dt = cv2.distanceTransform(big.astype(np.uint8), cv2.DIST_L2, 5)
    edges = S.prune(nodes, edges, 2 * dt, factor=1.3, min_px=12)
    chains, _ = S.strokes(nodes, edges, max_turn=45)
    junc = S.junction_points(nodes, edges)
    polys = [S.smooth(c["path"], 9)[:, ::-1] / 4.0 for c in chains if S.path_len(c["path"]) > 16]
    return polys, [(x / 4.0, y / 4.0) for (y, x) in junc], (big.astype(np.float32))


def master_line(rng, masters, names, x0, x1, base_row, line_id, scale_rng=(0.58, 0.7)):
    """Words of master glyphs along one line. -> (strokes, junctions, list of (alpha patch, ox, oy))."""
    strokes, juncs, patches = [], [], []
    x = x0 + rng.uniform(0, 10)
    gi = 0
    while True:
        wl = int(rng.integers(2, 6))
        word = [names[i] for i in rng.integers(0, len(names), wl)]
        sc = rng.uniform(*scale_rng)
        placed = []
        xx = x
        for g in word:
            m = masters[g]
            cols = np.nonzero(m.max(0) > 0.5)[0]
            c0, c1 = int(cols.min()) - 1, int(cols.max()) + 2
            placed.append((g, c0, c1, xx))
            xx += (c1 - c0) * sc + rng.uniform(-1, 3)
        if xx > x1:
            break
        for g, c0, c1, gx in placed:
            m = masters[g]
            polys, jn, _ = master_strokes(m[:, c0:c1], sc)
            oy = base_row - 200 * sc               # canvas baseline row ~200
            for p in polys:
                q = p.copy(); q[:, 0] += gx; q[:, 1] += oy
                strokes.append(dict(pts=q, w=np.full(len(q), 5.0), line=line_id, glyph=f"{line_id}.{gi}", cls="text",
                                    dir=None, closed=False))
            for (jx, jy) in jn:
                juncs.append((jx + gx, jy + oy))
            patch = cv2.resize(m[:, c0:c1].astype(np.float32), None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
            patches.append((patch, gx, oy))
            gi += 1
        x = xx + rng.uniform(10, 20)
    return strokes, juncs, patches


def alpha_from_patches(patches, shape):
    a = np.zeros(shape, np.float32)
    H, W = shape
    for patch, gx, oy in patches:
        ox, oyi = int(round(gx)), int(round(oy))
        ph, pw = patch.shape
        y0, x0 = max(0, oyi), max(0, ox)
        y1, x1 = min(H, oyi + ph), min(W, ox + pw)
        if y1 <= y0 or x1 <= x0:
            continue
        a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], patch[y0 - oyi:y1 - oyi, x0 - ox:x1 - ox])
    return np.clip(a, 0, 1)


# ------------------------------------------------------------------ tile
def make_tile(rng, family, condition, bgs, ink_ratio, masters=None):
    bg_pool = bgs["clean"]
    bg = bg_pool[int(rng.integers(0, len(bg_pool)))]["img"]
    if rng.random() < 0.5:
        bg = bg[:, ::-1]
    pitch = rng.uniform(66, 84)
    xh = pitch * rng.uniform(0.28, 0.34)
    base_w = rng.uniform(4.0, 7.0)
    cys = [40 + pitch * 0.5 + k * pitch for k in range(4) if 40 + pitch * 0.5 + k * pitch < TILE_H - 20]
    lines = [dict(id=str(k + 1), cy=float(cy), pitch=float(pitch), x0=10.0, x1=TILE_W - 10.0) for k, cy in enumerate(cys)]
    strokes, juncs_extra = [], []
    alpha_extra = None
    if family == "pen":
        for k, cy in enumerate(cys):
            nxt = cys[k + 1] if k + 1 < len(cys) else None
            strokes += pen_line(rng, 15, TILE_W - 15, cy, xh, base_w, k + 1, nxt, cross_prob=0.35)
    else:
        names = sorted(masters)
        patches = []
        for k, cy in enumerate(cys):
            st, jn, pa = master_line(rng, masters, names, 15, TILE_W - 15, cy + 0.5 * xh * 1.2, k + 1)
            strokes += st; juncs_extra += jn; patches += pa
        alpha_extra = alpha_from_patches(patches, (TILE_H, TILE_W))
    if condition == "drawings":
        strokes += drawing_curves(rng, int(rng.integers(2, 4)), base_w)
    pen = [s for s in strokes if family == "pen" or s["cls"] == "drawing"]
    alpha = render_strokes(pen, (TILE_H, TILE_W)) if pen else np.zeros((TILE_H, TILE_W), np.float32)
    if alpha_extra is not None:
        alpha = np.maximum(alpha, alpha_extra)
    opacity, dropout, wash = 1.0, 0.0, None
    if condition == "faded":
        opacity, dropout = rng.uniform(0.25, 0.5), rng.uniform(0.3, 0.7)
    else:
        opacity = rng.uniform(0.75, 1.0)
    if condition == "paint":
        col = np.asarray(bgs["paint"][int(rng.integers(0, len(bgs["paint"])))], np.float32)
        nz = cv2.GaussianBlur(rng.normal(0, 1, (TILE_H, TILE_W)).astype(np.float32), (0, 0), 30)
        nz = (nz - nz.min()) / (np.ptp(nz) + 1e-6)
        fine = cv2.GaussianBlur(rng.normal(0, 1, (TILE_H, TILE_W)).astype(np.float32), (0, 0), 1.5)
        beta = 0.15 + nz * rng.uniform(0.4, 0.65) + 0.05 * fine / (fine.std() + 1e-6)
        # sharp-edged paint patches with a darker rim (pigment pooling at the edge of a brushed area)
        patch = np.zeros((TILE_H, TILE_W), np.uint8)
        for _ in range(int(rng.integers(1, 4))):
            c = np.array([rng.uniform(0, TILE_W), rng.uniform(0, TILE_H)])
            ang = np.sort(rng.uniform(0, 2 * math.pi, 9))
            rad = rng.uniform(40, 140) * rng.uniform(0.6, 1.0, 9)
            poly = np.stack([c[0] + rad * np.cos(ang), c[1] + rad * np.sin(ang)], 1).astype(np.int32)
            cv2.fillPoly(patch, [poly], 1)
        pf = cv2.GaussianBlur(patch.astype(np.float32), (0, 0), 1.2)
        rim = pf * (1 - cv2.GaussianBlur(cv2.erode(patch, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2.0))
        beta = beta * 0.6 + pf * rng.uniform(0.25, 0.5) + rim * rng.uniform(0.2, 0.4)
        wash = (col * rng.uniform(0.75, 1.0), np.clip(beta, 0, 0.9).astype(np.float32))
    img = composite(bg, alpha, ink_ratio * (1.0 if condition != "paint" else 1.0), rng, opacity, dropout, wash)
    if family == "pen":
        junc = junctions_from_strokes(strokes, (TILE_H, TILE_W))
    else:
        jd = any(s["cls"] == "drawing" for s in strokes)
        junc = list(juncs_extra) + (junctions_from_strokes(strokes, (TILE_H, TILE_W), require_cls="drawing") if jd else [])
    gt_mask = alpha * opacity > 0.35
    return dict(img=img, strokes=strokes, junctions=junc, lines=lines, gt_mask=gt_mask, family=family,
                condition=condition, base_w=base_w, xh=xh, pitch=pitch)
