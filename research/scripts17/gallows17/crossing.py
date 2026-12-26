"""Does the stroke pass above, touch, or cross through each glyph under it?

Stroke = the near-horizontal part of the traced ascender (hmask).  Glyph ink = every other ink
pixel in the glyph's columns.  For each column the stroke occupies:
    below-gap  = rows of parchment between the stroke's lower edge and the first other ink beneath
    above-run  = other ink directly on top of the stroke's upper edge (contiguous run, px)
crossed  : above-run >= CROSS_ABOVE_PX and below-gap <= CROSS_TOUCH_PX on >= CROSS_MIN_COLS columns
touched  : below-gap <= CROSS_TOUCH_PX on >= CROSS_MIN_COLS columns (nothing sticking out above)
above    : otherwise (median below-gap reported)
none     : the stroke covers less than CROSS_COVER of the glyph's width
"""
import numpy as np
from . import config as C


def classify(ink, hmask, cy, p, xa, xb):
    xa, xb = int(round(xa)), int(round(xb))
    if xb <= xa:
        return dict(cls="none")
    bot = int(round(cy + 0.45 * p))
    cols = [x for x in range(max(0, xa), min(ink.shape[1], xb)) if hmask[:, x].any()]
    if len(cols) < max(2, C.CROSS_COVER * (xb - xa)):
        return dict(cls="none", cover=len(cols) / (xb - xa))
    other = ink & ~hmask
    n_touch = n_cross = 0
    gaps, rows = [], []
    for x in cols:
        r = np.nonzero(hmask[:, x])[0]
        t, b = int(r.min()), int(r.max())
        below = np.nonzero(other[b + 1:bot, x])[0]
        gap = int(below[0]) if below.size else 10 ** 6
        up = 0
        while t - 1 - up >= 0 and other[t - 1 - up, x]:
            up += 1
        gaps.append(gap)
        rows.append((t + b) / 2.0)
        if gap <= C.CROSS_TOUCH_PX:
            n_touch += 1
            if up >= C.CROSS_ABOVE_PX:
                n_cross += 1
    finite = [g for g in gaps if g < 10 ** 6]
    out = dict(cover=len(cols) / (xb - xa), gap=float(np.median(finite)) if finite else None,
               n_touch=n_touch, n_cross=n_cross, y=float(np.mean(rows)))
    # where on the glyph the stroke sits: share of the glyph's height below the stroke
    gy = np.nonzero(other[:bot, max(0, xa):xb].any(1))[0]
    if gy.size:
        top, base = float(gy.min()), float(cy + C.BODY_HALF * p)
        out["rel_height"] = float((base - out["y"]) / max(1.0, base - top))   # 1 = at the glyph's top
    if n_cross >= C.CROSS_MIN_COLS:
        out["cls"] = "crossed"
        rh = out.get("rel_height", 0.5)
        out["where"] = "top" if rh >= 0.85 else ("stem" if n_cross <= 0.14 * p else "loop")
    elif n_touch >= C.CROSS_MIN_COLS:
        out["cls"] = "touched"
    else:
        out["cls"] = "above"
    return out
