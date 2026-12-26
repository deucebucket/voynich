"""v2 synthetic training / test tiles (extends v1 synth.py; everything seeded).

New in v2:
- Quill model for the pen family: a broad nib at a per-tile angle (20-50 deg); stroke width =
  w_body x (r + (1 - r) |sin(theta - nib)|) with r = thin/thick ratio 0.35-0.7, so width follows
  stroke direction, as with a cut quill.
- Known pen direction cues, per stroke: ink pooled at the landing (width x 1.15-1.35 and darker over
  the first 6-10 %), pen-load fading along the stroke (opacity 1 -> 0.75-0.95), lift flick (taper)
  at the end in 50 % of strokes. Strokes are rendered one by one (multiplicative ink), so crossings
  are darker where two strokes overlap; the order at crossings is NOT simulated (multiplicative
  overlap is symmetric) and is stated as such.
- "font" family: words of font v3 glyphs (library/.../font/071cf0...ttf, 146,356 bytes, chars a-z and
  the private-use glyphs), set like the v1 master family (truth = skeleton of the glyph at 4x).
- Conditions: clean, faded, paint (paint OVER or UNDER the ink at random), drawings, ghost
  (show-through / offset: a mirrored, blurred, faint copy of other text, never part of the truth),
  and mixed (two of these).
Targets per tile: ink mask (alpha >= 0.35), centreline band (truth polylines rasterised, dilated to
3 px), junction heat (discs r = 3 px), plus the truth strokes with direction.
"""
import io
import math
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

from .. import synth as S1, skeleton as SK
from ..metrics import resample_xy

TILE_W, TILE_H = S1.TILE_W, S1.TILE_H
import os
_FONT_REL = "library/manuscripts/voynich/font/071cf099641ab94d608b3b8dff32a99506f66c30111ecdaabd45b8a465610f3e.ttf"
# library/ is not in git: repo root first, then $VOYNICH_ROOT (e.g. the main checkout when run from a worktree)
FONT_V3 = next((p for p in [Path(__file__).resolve().parents[3] / _FONT_REL,
                            Path(os.environ.get("VOYNICH_ROOT", "/nonexistent")) / _FONT_REL] if p.exists()),
               Path(__file__).resolve().parents[3] / _FONT_REL)
CONDITIONS = ("clean", "faded", "paint", "drawings", "ghost", "mixed")


def font_masters(path=FONT_V3, size=150):
    """Font v3 glyphs as master-style images (270 x 280 float, baseline at row ~200)."""
    from fontTools.ttLib import TTFont
    cm = TTFont(str(path)).getBestCmap()
    cps = [c for c in sorted(cm) if (97 <= c <= 122) or (57344 <= c <= 57400)]
    f = ImageFont.truetype(str(path), size)

    def draw(ch):
        im = Image.new("L", (280, 270), 0)
        ImageDraw.Draw(im).text((40, 200), ch, font=f, fill=255, anchor="ls")
        return np.asarray(im, np.float32) / 255
    notdef = draw(chr(0x10FFFD)) > 0.5                    # an unmapped code point renders the .notdef box
    out = {}
    for c in cps:
        a = draw(chr(c))
        b = a > 0.5
        if a.sum() < 200 or a[:, :2].any() or a[:, -2:].any():
            continue
        if notdef.any() and (b == notdef).mean() > 0.995:
            continue                                      # .notdef box
        ys, xs = np.nonzero(b)
        half_w = float(cv2.distanceTransform(b.astype(np.uint8), cv2.DIST_L2, 5).max())
        ncomp = cv2.connectedComponents(b.astype(np.uint8))[0] - 1
        if half_w > 0.2 * (max(np.ptp(ys), np.ptp(xs)) + 1) or ncomp > 4:
            continue                                      # filled blobs / speckled pictures, not pen glyphs
        out[f"font{c}"] = a
    return out


def nib_widths(pts, base, nib, ratio):
    d = np.gradient(pts, axis=0)
    th = np.arctan2(d[:, 1], d[:, 0])
    return base * (ratio + (1 - ratio) * np.abs(np.sin(th - nib)))


def render_one(s, shape, ss=S1.SS):
    """Coverage alpha of one stroke on its bounding patch (4x supersampled discs). -> (alpha, y0, x0)."""
    H, W = shape
    q = resample_xy(s["pts"], 0.5)
    w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(s["w"])), s["w"])
    m = float(w.max()) / 2 + 3
    x0 = int(max(0, math.floor(q[:, 0].min() - m))); x1 = int(min(W, math.ceil(q[:, 0].max() + m)))
    y0 = int(max(0, math.floor(q[:, 1].min() - m))); y1 = int(min(H, math.ceil(q[:, 1].max() + m)))
    if x1 <= x0 or y1 <= y0:
        return None
    big = np.zeros(((y1 - y0) * ss, (x1 - x0) * ss), np.uint8)
    for (x, y), ww in zip(q, w):
        cv2.circle(big, (int(round((x - x0) * ss * 16)), int(round((y - y0) * ss * 16))), max(1, int(round(ww / 2 * ss * 16))),
                   255, -1, lineType=cv2.LINE_8, shift=4)
    a = cv2.resize(big.astype(np.float32) / 255, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    return a, y0, x0, q


def ink_layer(strokes, shape, rng, opacity_rng=(0.8, 1.0)):
    """Multiplicative ink transmission layer T (1 = no ink) from strokes rendered one by one, with pooling
    at the landing and pen-load fading along each stroke (direction-dependent darkness)."""
    H, W = shape
    T = np.ones(shape, np.float32)
    amax = np.zeros(shape, np.float32)
    for s in strokes:
        r = render_one(s, shape)
        if r is None:
            continue
        a, y0, x0, q = r
        op0 = rng.uniform(*opacity_rng)
        if s.get("dir") in ("forward", "backward") and s["cls"] == "text":
            # along-stroke opacity: pooled start, fading toward the lift
            yy, xx = np.mgrid[y0:y0 + a.shape[0], x0:x0 + a.shape[1]]
            qq = q if s["dir"] == "forward" else q[::-1]
            t = np.linspace(0, 1, len(qq))
            # nearest centreline sample per pixel (coarse, via subsampled points)
            sub = qq[::2]; ts = t[::2]
            d2 = (xx[..., None] - sub[None, None, :, 0]) ** 2 + (yy[..., None] - sub[None, None, :, 1]) ** 2
            tp = ts[np.argmin(d2, -1)]
            fade = rng.uniform(0.75, 0.95)
            pool = 1.0 + 0.18 * np.clip(1 - tp / 0.1, 0, 1)
            op = op0 * (1 - (1 - fade) * tp) * pool
        else:
            op = op0
        T[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] *= 1 - np.clip(a * op, 0, 1)
        amax[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = np.maximum(amax[y0:y0 + a.shape[0], x0:x0 + a.shape[1]], a)
    return T, amax


def quill_pen_strokes(rng, cys, xh, base_w, cross_prob=0.35):
    nib = math.radians(rng.uniform(20, 50))
    ratio = rng.uniform(0.35, 0.7)
    strokes = []
    for k, cy in enumerate(cys):
        nxt = cys[k + 1] if k + 1 < len(cys) else None
        for s in S1.pen_line(rng, 15, TILE_W - 15, cy, xh, base_w, k + 1, nxt, cross_prob=cross_prob):
            prof = s["w"] / max(np.median(s["w"]), 1e-6)                     # v1 taper profile (lift flicks)
            w = nib_widths(s["pts"], np.median(s["w"]) * 1.25, nib, ratio) * prof
            if s.get("dir") == "forward":
                k0 = max(2, len(w) // 12); w[:k0] *= rng.uniform(1.15, 1.35)
            elif s.get("dir") == "backward":
                k0 = max(2, len(w) // 12); w[-k0:] *= rng.uniform(1.15, 1.35)
            elif rng.random() < 0.6 and not s.get("closed"):
                # give some untapered strokes a direction through pooling only
                s["dir"] = "forward" if rng.random() < 0.5 else "backward"
                k0 = max(2, len(w) // 12)
                if s["dir"] == "forward":
                    w[:k0] *= rng.uniform(1.15, 1.35)
                else:
                    w[-k0:] *= rng.uniform(1.15, 1.35)
            s["w"] = np.maximum(w, 1.2)
            strokes.append(s)
    return strokes, dict(nib=nib, ratio=ratio)


def paint_wash(rng, bgs, shape):
    H, W = shape
    col = np.asarray(bgs["paint"][int(rng.integers(0, len(bgs["paint"])))], np.float32)
    nz = cv2.GaussianBlur(rng.normal(0, 1, shape).astype(np.float32), (0, 0), 30)
    nz = (nz - nz.min()) / (np.ptp(nz) + 1e-6)
    fine = cv2.GaussianBlur(rng.normal(0, 1, shape).astype(np.float32), (0, 0), 1.5)
    patch = np.zeros(shape, np.uint8)
    for _ in range(int(rng.integers(1, 4))):
        c = np.array([rng.uniform(0, W), rng.uniform(0, H)])
        ang = np.sort(rng.uniform(0, 2 * math.pi, 9))
        rad = rng.uniform(40, 160) * rng.uniform(0.6, 1.0, 9)
        poly = np.stack([c[0] + rad * np.cos(ang), c[1] + rad * np.sin(ang)], 1).astype(np.int32)
        cv2.fillPoly(patch, [poly], 1)
    pf = cv2.GaussianBlur(patch.astype(np.float32), (0, 0), 1.2)
    rim = pf * (1 - cv2.GaussianBlur(cv2.erode(patch, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2.0))
    beta = pf * (rng.uniform(0.35, 0.75) + 0.25 * nz + 0.06 * fine / (fine.std() + 1e-6)) + rim * rng.uniform(0.15, 0.4)
    if rng.random() < 0.3:                                  # thin painted strokes (coloured outlines, stems)
        for _ in range(int(rng.integers(1, 4))):
            p0 = np.array([rng.uniform(0, W), rng.uniform(0, H)]); ang = rng.uniform(0, 2 * math.pi)
            p1 = p0 + rng.uniform(80, 300) * np.array([math.cos(ang), math.sin(ang)])
            m = np.zeros(shape, np.uint8)
            cv2.line(m, tuple(int(v) for v in p0), tuple(int(v) for v in p1), 1, int(rng.integers(3, 9)))
            beta = np.maximum(beta, cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8) * rng.uniform(0.4, 0.8))
    return col * rng.uniform(0.75, 1.0), np.clip(beta, 0, 0.92).astype(np.float32)


def finish(img, rng):
    img = cv2.GaussianBlur(img, (0, 0), rng.uniform(0.4, 0.8))
    img = img + rng.normal(0, rng.uniform(1.0, 3.0), img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, "JPEG", quality=int(rng.integers(80, 95)))
    return np.asarray(Image.open(io.BytesIO(buf.getvalue())).convert("RGB"))


def make_tile(rng, family, condition, bgs, ink_ratio, masters=None, fonts=None):
    shape = (TILE_H, TILE_W)
    bg = bgs["clean"][int(rng.integers(0, len(bgs["clean"])))]["img"].astype(np.float32)
    if rng.random() < 0.5:
        bg = bg[:, ::-1]
    if rng.random() < 0.5:
        bg = bg[::-1]
    conds = {condition}
    if condition == "mixed":
        conds = set(rng.choice(["faded", "paint", "drawings", "ghost"], 2, replace=False))
    pitch = rng.uniform(62, 86)
    xh = pitch * rng.uniform(0.27, 0.35)
    base_w = rng.uniform(3.5, 7.0)
    cys = [40 + pitch * 0.5 + k * pitch for k in range(4) if 40 + pitch * 0.5 + k * pitch < TILE_H - 20]
    lines = [dict(id=str(k + 1), cy=float(cy), pitch=float(pitch), x0=10.0, x1=TILE_W - 10.0) for k, cy in enumerate(cys)]
    juncs_extra, alpha_glyph = [], None
    meta = {}
    if family == "pen":
        strokes, meta = quill_pen_strokes(rng, cys, xh, base_w)
    else:
        pool = masters if family == "master" else fonts
        names = sorted(pool)
        strokes, patches = [], []
        sc_rng = (0.58, 0.7) if family == "master" else (0.36, 0.5)
        for k, cy in enumerate(cys):
            st, jn, pa = S1.master_line(rng, pool, names, 15, TILE_W - 15, cy + 0.5 * xh * 1.2, k + 1, scale_rng=sc_rng)
            strokes += st; juncs_extra += jn; patches += pa
        alpha_glyph = S1.alpha_from_patches(patches, shape)
    if "drawings" in conds:
        strokes += S1.drawing_curves(rng, int(rng.integers(2, 4)), base_w)
    opacity_rng = (0.25, 0.5) if "faded" in conds else (0.75, 1.0)
    pen = [s for s in strokes if family == "pen" or s["cls"] == "drawing"]
    T, amax = ink_layer(pen, shape, rng, opacity_rng)
    if alpha_glyph is not None:
        op = rng.uniform(*opacity_rng)
        T = T * (1 - alpha_glyph * op)
        amax = np.maximum(amax, alpha_glyph)
    a_eff = 1 - T                                           # effective ink coverage x opacity
    if "faded" in conds:
        nz = cv2.GaussianBlur(rng.normal(0, 1, shape).astype(np.float32), (0, 0), 3.0)
        nz = (nz - nz.mean()) / (nz.std() + 1e-6)
        drop = rng.uniform(0.3, 0.7)
        a_eff = a_eff * np.clip(1 - drop * (nz > 0.6) * 0.85 - drop * 0.3 * (nz > 0.0), 0.05, 1)
    ratio = np.asarray(ink_ratio, np.float32) * rng.uniform(0.85, 1.15, 3).astype(np.float32)
    img = bg.copy()
    ghost = None
    if "ghost" in conds:
        gs, _ = quill_pen_strokes(rng, [c + rng.uniform(-20, 20) for c in cys], xh, base_w, cross_prob=0)
        gT, _ = ink_layer(gs, shape, rng, (1.0, 1.0))
        ghost = cv2.GaussianBlur((1 - gT)[:, ::-1], (0, 0), rng.uniform(1.0, 2.5)) * rng.uniform(0.08, 0.22)
        img = img * (1 - ghost[..., None] * (1 - ratio[None, None, :]))
    wash = paint_wash(rng, bgs, shape) if "paint" in conds else None
    paint_over = rng.random() < 0.5
    if wash is not None and not paint_over:
        col, beta = wash
        img = img * (1 - beta[..., None]) + col[None, None, :] * beta[..., None]
    img = img * (1 - a_eff[..., None] * (1 - ratio[None, None, :]))
    if wash is not None and paint_over:
        col, beta = wash
        img = img * (1 - beta[..., None]) + col[None, None, :] * beta[..., None]
    img = finish(img, rng)
    # targets
    gt_mask = a_eff > 0.35 * (0.6 if "faded" in conds else 1.0)
    polys = [s["pts"] for s in strokes]
    centre = np.zeros(shape, np.uint8)
    for p in polys:
        q = resample_xy(p, 0.5)
        if len(q) >= 2:
            cv2.polylines(centre, [np.round(q * 4).astype(np.int32).reshape(-1, 1, 2)], False, 1, 1, shift=2)
    centre = cv2.dilate(centre, np.ones((3, 3), np.uint8)) & cv2.dilate(gt_mask.astype(np.uint8), np.ones((5, 5), np.uint8))
    if family == "pen":
        junc = S1.junctions_from_strokes(strokes, shape)
    else:
        jd = any(s["cls"] == "drawing" for s in strokes)
        junc = list(juncs_extra) + (S1.junctions_from_strokes(strokes, shape, require_cls="drawing") if jd else [])
    jheat = np.zeros(shape, np.uint8)
    for (x, y) in junc:
        if 0 <= x < TILE_W and 0 <= y < TILE_H:
            cv2.circle(jheat, (int(round(x)), int(round(y))), 3, 1, -1)
    return dict(img=img, strokes=strokes, junctions=junc, lines=lines, gt_mask=gt_mask, centre=centre.astype(bool),
                jheat=jheat.astype(bool), family=family, condition=condition, conds=sorted(conds), base_w=base_w, xh=xh,
                pitch=pitch, paint_over=bool(paint_over) if wash is not None else None, **meta)
