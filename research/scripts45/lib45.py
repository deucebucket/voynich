"""Round 45 shared helpers: SVG rasteriser (PyMuPDF), SVG-box fitting, contour tracing, round-27 shape metric loader."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
D45 = BASE / "data45"

def load271():
    spec = importlib.util.spec_from_file_location("s271", BASE / "scripts27/271_shape_sheet.py")
    m = importlib.util.module_from_spec(spec); sys.modules["s271"] = m; spec.loader.exec_module(m); return m

def raster_svg(svg_text, size=220):
    """-> uint8 grey array, ink dark (0) on white (255), square canvas `size`."""
    import fitz
    doc = fitz.open(stream=svg_text.encode("utf-8"), filetype="svg")
    pg = doc[0]; r = pg.rect
    z = size / max(r.width, r.height)
    pix = pg.get_pixmap(matrix=fitz.Matrix(z, z), alpha=True)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 4)
    ink = a[:, :, 3].astype(np.float32) / 255.0                     # ink = opaque
    g = (255 * (1 - ink)).astype(np.uint8)
    out = np.full((size, size), 255, np.uint8); out[:g.shape[0], :g.shape[1]] = g[:size, :size]
    return out

def svg_wrap(path_d, extra="", fill_rule="evenodd"):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="128" height="128">'
            '<path d="%s" fill="#000" fill-rule="%s"%s/></svg>' % (path_d, fill_rule, extra))

def mask_to_path(mask, box=1000, fit=800, eps=0.7):
    """binary mask -> path d (evenodd) fitted into a box x box frame, glyph centred and scaled to `fit`."""
    m = (mask > 0).astype(np.uint8) * 255
    ys, xs = np.where(m > 0)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape; s = fit / max(h, w); ox = (box - w * s) / 2; oy = (box - h * s) / 2
    cs, hier = cv2.findContours(np.pad(m, 1), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    parts = []
    for c in cs:
        c = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float) - 1
        if len(c) < 3: continue
        pts = [(ox + x * s, oy + y * s) for x, y in c]
        parts.append("M" + " L".join("%.1f %.1f" % p for p in pts) + "Z")
    return " ".join(parts)
