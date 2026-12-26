"""Image -> normalised darkness maps.

    gray      luminance at working resolution (float32, 0..255)
    d_fine    (bg_fine - gray) / bg_fine, >= 0: pen strokes only (text, drawing outlines)
    d_coarse  (level - bg_fine) / level, signed: paint, stains, broad show-through blobs
    mask      page (non-black-background) mask, eroded
    ink       d_fine > T_INK (strong ink on this side)
"""
import numpy as np
import cv2
from PIL import Image
from . import config as C

Image.MAX_IMAGE_PIXELS = None


def load_gray(path, scale=C.SCALE):
    im = Image.open(path).convert("L")
    g = np.asarray(im, dtype=np.float32)
    if scale != 1.0:
        g = cv2.resize(g, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return g


def page_mask(g):
    sm = cv2.GaussianBlur(g, (0, 0), 3)
    m = (sm > 70).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        m = (lab == k).astype(np.uint8)
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    return m.astype(bool)


def masked_blur(x, m, sigma):
    """Gaussian blur of x using only pixels where m is true."""
    mf = m.astype(np.float32)
    num = cv2.GaussianBlur(x * mf, (0, 0), sigma)
    den = cv2.GaussianBlur(mf, (0, 0), sigma)
    return num / np.maximum(den, 1e-3)


def prep_from_gray(g):
    g = cv2.GaussianBlur(g, (0, 0), 0.6)
    mask = page_mask(g)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (C.CLOSE_K, C.CLOSE_K))
    bg = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, k), (0, 0), 3)
    bg = np.maximum(bg, 1.0)
    d_fine = np.clip((bg - g) / bg, 0, 1).astype(np.float32)
    level = np.maximum(masked_blur(bg, mask, C.COARSE_SIGMA), 1.0)
    d_coarse = np.clip((level - bg) / level, -0.5, 1).astype(np.float32)
    d_fine[~mask] = 0
    d_coarse[~mask] = 0
    return {"d_fine": d_fine, "d_coarse": d_coarse, "mask": mask, "ink": d_fine > C.T_INK}


def prep_page(label, path, use_cache=True):
    """Cached preprocessing of one page image (cache is uint8/int8-quantised)."""
    C.PREP_CACHE.mkdir(parents=True, exist_ok=True)
    f = C.PREP_CACHE / f"{label}.npz"
    if use_cache and f.exists():
        z = np.load(f)
        d_fine = z["f"].astype(np.float32) / 255.0
        d_coarse = z["c"].astype(np.float32) / 200.0
        mask = z["m"].astype(bool)
        return {"d_fine": d_fine, "d_coarse": d_coarse, "mask": mask, "ink": d_fine > C.T_INK}
    P = prep_from_gray(load_gray(path))
    if use_cache:
        np.savez_compressed(
            f, f=np.round(P["d_fine"] * 255).astype(np.uint8),
            c=np.clip(np.round(P["d_coarse"] * 200), -127, 127).astype(np.int8),
            m=P["mask"].astype(np.uint8))
        return prep_page(label, path)      # reload so cached and fresh runs are bit-identical
    return P
