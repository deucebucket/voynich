"""Example crops with overlays (stroke trace, endpoint, word blobs, next word's first glyph)."""
import numpy as np
import cv2
from . import config as C, pagegeom as G, measure as M


def gray_crop(label, path, geo_page, theta, ty):
    """Colour crop of the deskewed page for one line (re-reads the read-only image)."""
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    H, W = img.shape[:2]
    c, s = np.cos(theta), np.sin(theta)
    Mx = np.array([[c, s, 0.0], [-s, c, ty]], np.float32)
    rot = cv2.warpAffine(img, Mx, (W + int(abs(H * s)) + 4, H + int(abs(W * s)) + 6), flags=cv2.INTER_LINEAR)
    return rot


def draw(crop_bgr, rec, g, scale=2, title=None, hit=None):
    """Draw the overlay on a BGR crop (crop coordinates as in rec)."""
    im = cv2.resize(crop_bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    p, cy = g["p"], g["cy"]
    S = lambda v: int(round(v * scale))
    yb0, yb1 = S(cy - C.BODY_HALF * p), S(cy + C.BODY_HALF * p)
    for i, (a, b) in enumerate(rec.get("blobs", [])):
        cv2.rectangle(im, (S(a), yb0), (S(b), yb1), (200, 120, 0), 1)
    if "g2" in rec:
        a, b = rec["g2"]
        cv2.rectangle(im, (S(a - C.TOL_PX), yb0 - 4), (S(b + C.TOL_PX), yb1 + 4), (0, 160, 0), 2)
    st = rec.get("stroke")
    if st:
        yt = S(st["y_top"]) - 6
        cv2.line(im, (S(st["leg"]), yt), (S(st["xr"]), yt), (0, 0, 255), 2)
        cv2.line(im, (S(st["xr"]), yt), (S(st["xr"]), S(cy + 0.5 * p)), (0, 0, 255), 1)
        cv2.line(im, (S(st["leg"]), yt), (S(st["leg"]), yt + 10), (0, 0, 255), 2)
    if title:
        cv2.rectangle(im, (0, 0), (im.shape[1], 24), (255, 255, 255), -1)
        cv2.putText(im, title, (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    return im


def dark_to_bgr(crop):
    v = 255 - crop
    return cv2.cvtColor(v, cv2.COLOR_GRAY2BGR)
