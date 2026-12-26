"""Image -> darkness map.

darkness = (background - gray) / background, background by grey closing (removes pen strokes)
followed by a blur.  Result is uint8, 255 = black ink on the local background, 0 = background.
"""
import numpy as np
import cv2
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def load_gray(path, scale=1.0, crop=None):
    """Luminance as float32 0..255.  crop = (x0, y0, x1, y1) in source pixels, applied first."""
    im = Image.open(path).convert("L")
    if crop is not None:
        im = im.crop(tuple(int(v) for v in crop))
    g = np.asarray(im, dtype=np.float32)
    if scale != 1.0:
        interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
        g = cv2.resize(g, None, fx=scale, fy=scale, interpolation=interp)
    return g


def auto_close_k(shape):
    """Closing kernel: about 1% of the short side, between 15 and 41 px, odd."""
    k = int(np.clip(min(shape) / 100.0, 15, 41))
    return k | 1


def darkness(gray, close_k=None, min_background=60):
    """uint8 darkness map.  Pixels whose background is darker than min_background (outside the
    page, black scanner bed) are set to 0."""
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 0.7)
    k = close_k or auto_close_k(g.shape)
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    bg = np.maximum(cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, se), (0, 0), k / 6.0), 1.0)
    d = np.clip((bg - g) / bg, 0, 1)
    d[bg < min_background] = 0
    return np.round(d * 255).astype(np.uint8)


def rotate(img, theta):
    """Rotate so that text lines at angle theta (radians, as found by lines.detect) become
    horizontal.  Returns the rotated image (same dtype, canvas enlarged)."""
    H, W = img.shape
    c, s = np.cos(theta), np.sin(theta)
    ty = max(0.0, W * s) + 2
    tx = max(0.0, -H * s) + 2
    M = np.array([[c, s, tx], [-s, c, ty]], np.float32)
    return cv2.warpAffine(img, M, (W + int(abs(H * s)) + 4, H + int(abs(W * s)) + 6),
                          flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def ink_threshold(dark, rel=0.40, lo=0.07, hi=0.30):
    """Global ink threshold (0..1): rel * the 99.5th percentile darkness, clipped to [lo, hi]."""
    v = dark[dark > 0]
    top = np.percentile(v, 99.5) / 255.0 if v.size else 0.3
    return float(np.clip(rel * top, lo, hi))
