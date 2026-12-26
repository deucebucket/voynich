"""Round 113 addenda A and B: shared shape code. Glyph/word rendering with font v3, skeleton canvases, chamfer distance.

All shapes are binary masks -> skeleton -> placed on a canvas. d(A, B) = symmetric mean distance between skeleton
points (canvas pixels). Pure numpy/OpenCV; deterministic.
"""
import json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

import lib113 as L

FONT = L.BASE / "results95/font_v3/fonts/VoynichWorkshop/VoynichWorkshop.ttf"
MAPPING = L.BASE / "results95/font_v3/mapping.json"


def skeleton(m):
    m = m.astype(bool)
    if not m.any():
        return m
    from tools.stroketrace import skeleton as S
    return S.thin(m).astype(bool)


def crop_box(m):
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return m[:0, :0]
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def place(m, h=48, w=None, maxw=192):
    """Binary mask -> skeleton canvas of height h (aspect kept; width capped at maxw), left-aligned.
    Skeletonised after scaling, so stroke width does not matter."""
    m = crop_box(m)
    if m.size == 0:
        return np.zeros((h, w or h), bool)
    s = (h - 2) / m.shape[0]
    if m.shape[1] * s > maxw - 2:
        s = (maxw - 2) / m.shape[1]
    nh, nw = max(1, int(round(m.shape[0] * s))), max(1, int(round(m.shape[1] * s)))
    r = cv2.resize(m.astype(np.uint8) * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 96
    W = w or (nw + 2)
    c = np.zeros((h, max(W, nw + 2)), bool)
    c[1:1 + nh, 1:1 + nw] = r
    return skeleton(c)


def dt(c):
    return cv2.distanceTransform((~c).astype(np.uint8), cv2.DIST_L2, 5) if c.any() else np.full(c.shape, 1e3, np.float32)


def chamfer(a, b, dta=None, dtb=None):
    """Symmetric chamfer between two skeleton canvases of the same shape."""
    if not a.any() or not b.any():
        return 1e3
    dta = dt(a) if dta is None else dta
    dtb = dt(b) if dtb is None else dtb
    return 0.5 * (float(dtb[a].mean()) + float(dta[b].mean()))


def transforms(m):
    """The 8 rotations/mirrorings of a mask: (name, mask)."""
    out = []
    for k in range(4):
        r = np.rot90(m, k)
        out.append((f"rot{90 * k}", r))
        out.append((f"rot{90 * k}m", r[:, ::-1]))
    return out


# ------------------------------------------------------------------ font v3
def glyph_table():
    g = json.loads(MAPPING.read_text())["glyphs"]
    out = []
    for x in g:
        cps = [p for p in x["pua"] if p.startswith("U+E")]
        cp = cps[0] if cps else x["pua"][0]
        out.append(dict(name=x["glyph"], kind=x["kind"], eva=x["eva_input"], ch=chr(int(cp[2:], 16))))
    return out


def render_text(s, size=96, pad=8):
    """Text rendered with font v3 (raqm shaping, so EVA ligatures form) as a binary mask."""
    f = ImageFont.truetype(str(FONT), size, layout_engine=ImageFont.Layout.RAQM)
    l, t, r, b = f.getbbox(s)
    im = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad - l, pad - t), s, font=f, fill=255)
    return crop_box(np.asarray(im) > 127)


def glyph_canvases(h=48):
    """[(name, kind, eva, canvas, dt)] for every font v3 glyph, each on an h x h... (width as rendered)."""
    out = []
    for g in glyph_table():
        try:
            m = render_text(g["ch"])
        except Exception:
            continue
        if m.size == 0 or not m.any():
            continue
        out.append((g["name"], g["kind"], g["eva"], m))
    return out


_GLYPH_CACHE = {}


def _prep_glyphs(glyphs, h=48, maxw=192):
    key = (id(glyphs), h, maxw)
    if key not in _GLYPH_CACHE:
        prepped = []
        for name, kind, eva, gm in glyphs:
            b = place(gm, h, maxw=maxw)
            if not b.any():
                continue
            B = np.zeros((h, maxw), bool)
            bw = min(b.shape[1], maxw)
            B[:, :bw] = b[:, :bw]
            by, bx = np.nonzero(B)
            prepped.append((name, by, bx, dt(B)))
        _GLYPH_CACHE[key] = prepped
    return _GLYPH_CACHE[key]


def best_glyph(comp_mask, glyphs, h=48):
    """Least chamfer of a component against every glyph (both scaled to height h, same canvas width).
    Returns (d, glyph name). Mathematically identical to per-pair chamfer, with cached glyph skeletons & DTs."""
    maxw = 192
    a = place(comp_mask, h, maxw=maxw)
    if not a.any():
        return (1e3, None)
    A = np.zeros((h, maxw), bool)
    aw = min(a.shape[1], maxw)
    A[:, :aw] = a[:, :aw]
    ay, ax = np.nonzero(A)
    dta = dt(A)
    best_d, best_name = 1e3, None
    for name, by, bx, dtb in _prep_glyphs(glyphs, h, maxw):
        d = 0.5 * (float(dtb[ay, ax].mean()) + float(dta[by, bx].mean()))
        if d < best_d:
            best_d, best_name = d, name
    return (best_d, best_name)


def window_score(obj_canvas, ref_canvas, step=4):
    """Least chamfer of an object canvas (h x w) against every w-wide window of a reference canvas (h x W)."""
    h, w = obj_canvas.shape
    W = ref_canvas.shape[1]
    if not obj_canvas.any():
        return 1e3, 0
    dto = dt(obj_canvas)
    if W <= w:
        R = np.zeros((h, w), bool)
        R[:, :W] = ref_canvas
        return chamfer(obj_canvas, R, dto, None), 0
    best = (1e3, 0)
    dtr_full = dt(ref_canvas)
    for x in range(0, W - w + 1, step):
        R = ref_canvas[:, x:x + w]
        if not R.any():
            continue
        d1 = float(dtr_full[:, x:x + w][obj_canvas].mean())        # object -> reference (window of the full map)
        d2 = float(dto[R].mean())                                  # reference window -> object
        d = 0.5 * (d1 + d2)
        if d < best[0]:
            best = (d, x)
    return best
