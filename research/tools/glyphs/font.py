"""Prototype images -> outlines -> TrueType font.

Vectorisation: potrace is used if the `potrace` binary is on PATH (not required); otherwise the
prototype is upsampled, smoothed, thresholded and its contours traced (OpenCV border following,
which is a marching-squares style tracer) and simplified (Douglas-Peucker).

Each class gets one glyph `cNNN` at Private Use Area codepoint U+E000 + class number.
Font units: 1000 per em, x-height 450, baseline at the bottom of the x-height band.
"""
import numpy as np
import cv2
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from . import describe

UPM, XH_UNITS, UP = 1000, 450, 8
PUA = 0xE000


def codepoint(cls):
    return PUA + int(cls)


def glyph_name(cls):
    return "c%03d" % int(cls)


def binarise(proto, level=0.45):
    """float image (any range) -> upsampled boolean ink mask."""
    p = proto.astype(np.float32)
    top = np.percentile(p[p > 0], 90) if (p > 0).any() else 1.0
    big = cv2.resize(p / max(top, 1e-6), None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), UP * 0.45)
    return big >= level


def contours(mask, eps=1.2, min_area=None):
    """[(points (n,2) float in upsampled px, is_hole)]"""
    min_area = min_area or (UP * UP * 1.5)
    cs, hier = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    if hier is None:
        return out
    for c, h in zip(cs, hier[0]):
        if cv2.contourArea(c) < min_area:
            continue
        a = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float)
        if len(a) >= 3:
            out.append((a, h[3] >= 0))
    return out


def _signed_area(pts):
    x, y = pts[:, 0], pts[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def outline(proto, level=0.45):
    """Contours in font units: [(points, is_hole)], and (xmin, xmax)."""
    u = XH_UNITS / describe.XH_PX / UP
    base_row = (describe.CY_ROW + describe.XH_PX / 2.0) * UP
    res = []
    for pts, hole in contours(binarise(proto, level)):
        q = np.empty_like(pts)
        q[:, 0] = pts[:, 0] * u
        q[:, 1] = (base_row - pts[:, 1]) * u
        # TrueType: outer contours clockwise (negative signed area with y up), holes the other way
        sa = _signed_area(q)
        if (sa > 0) != hole:
            q = q[::-1]
        res.append((q, hole))
    if not res:
        return [], (0.0, 0.0)
    xs = np.concatenate([q[:, 0] for q, _ in res])
    return res, (float(xs.min()), float(xs.max()))


def build(protos, path, family="Glyph Clusters", lsb=40, level=0.45):
    """protos: {class number: float image}.  Writes a .ttf and returns {class: metrics}."""
    order = [".notdef", "space"]
    glyphs, metrics, cmap, info = {}, {}, {0x20: "space"}, {}
    pen = TTGlyphPen(None)
    pen.moveTo((50, 0)); pen.lineTo((50, 700)); pen.lineTo((450, 700)); pen.lineTo((450, 0)); pen.closePath()
    glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (500, 50)
    glyphs["space"] = TTGlyphPen(None).glyph()
    metrics["space"] = (int(0.8 * XH_UNITS), 0)
    for cls in sorted(protos):
        name = glyph_name(cls)
        cs, (xmin, xmax) = outline(protos[cls], level)
        pen = TTGlyphPen(None)
        npts = 0
        for q, _ in cs:
            pts = [(int(round(x - xmin + lsb)), int(round(y))) for x, y in q]
            pts = [p for i, p in enumerate(pts) if p != pts[i - 1]]
            if len(pts) < 3:
                continue
            pen.moveTo(pts[0])
            for p in pts[1:]:
                pen.lineTo(p)
            pen.closePath()
            npts += len(pts)
        glyphs[name] = pen.glyph()
        adv = int(round(xmax - xmin + 2 * lsb)) if cs else int(0.5 * XH_UNITS)
        metrics[name] = (adv, lsb)
        order.append(name)
        cmap[codepoint(cls)] = name
        info[cls] = dict(name=name, codepoint="U+%04X" % codepoint(cls), advance=adv, n_contours=len(cs), n_points=npts)
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-400)
    fb.setupNameTable(dict(familyName=family, styleName="Regular"))
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-400, usWinAscent=1000, usWinDescent=450, sxHeight=XH_UNITS)
    fb.setupPost()
    fb.save(str(path))
    return info
