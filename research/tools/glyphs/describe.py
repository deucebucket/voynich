"""Glyph candidate -> normalised image -> feature vector.

Normalisation keeps what distinguishes letters of one script: size relative to the x-height and
vertical position relative to the line.  The x-height is scaled to XH_PX pixels, the line centre
is put on row CY_ROW of a SIZE x SIZE canvas, and the glyph is centred horizontally.

Features (CPU, numpy only):
    HOG       9 unsigned orientation bins on a grid of 4 px cells, L2-normalised per glyph
    pixels    the image at half resolution, unit norm
    geometry  width, height, top and bottom relative to the line (in x-heights)
"""
import numpy as np
import cv2

SIZE, XH_PX, CY_ROW = 56, 16.0, 32
CONFIG = dict(
    vcentre="line",   # "line": the line centre sits on row CY_ROW (print, steady baselines);
                      # "ink": the glyph's own ink centroid sits on the middle row, and the
                      # position on the line is carried only by the geometry features (wandering
                      # handwritten baselines)
    w_geom=0.5,       # weight of the geometry features (in x-heights)
)


def normalise(g):
    """SIZE x SIZE uint8 image of one glyph candidate."""
    s = XH_PX / max(g["xh"], 1.0)
    patch = g["patch"]
    h, w = patch.shape
    nh, nw = max(1, int(round(h * s))), max(1, int(round(w * s)))
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR
    im = cv2.resize(patch, (nw, nh), interpolation=interp)
    out = np.zeros((SIZE, SIZE), np.uint8)
    if CONFIG["vcentre"] == "ink":
        rows = im.astype(np.float32).sum(1)
        y0 = int(round(SIZE / 2.0 - float((rows * np.arange(nh)).sum() / max(rows.sum(), 1e-6))))
    else:
        y0 = int(round(CY_ROW + g["top"] * s))
    x0 = (SIZE - nw) // 2
    ya, yb = max(0, y0), min(SIZE, y0 + nh)
    xa, xb = max(0, x0), min(SIZE, x0 + nw)
    if yb > ya and xb > xa:
        out[ya:yb, xa:xb] = im[ya - y0:yb - y0, xa - x0:xb - x0]
    return out


def geometry(g):
    xh = max(g["xh"], 1.0)
    h, w = g["patch"].shape
    return np.array([w / xh, h / xh, g["top"] / xh, (g["top"] + h) / xh], np.float32)


def hog(imgs, cell=4):
    """imgs (N, SIZE, SIZE) float32 0..1 -> (N, (SIZE/cell)^2 * 9) HOG, L2-normalised per glyph
    (clipped at 0.2 and renormalised, so one heavy stroke does not swamp the rest)."""
    N = imgs.shape[0]
    gx = np.zeros_like(imgs)
    gy = np.zeros_like(imgs)
    gx[:, :, 1:-1] = imgs[:, :, 2:] - imgs[:, :, :-2]
    gy[:, 1:-1, :] = imgs[:, 2:, :] - imgs[:, :-2, :]
    mag = np.hypot(gx, gy)
    ang = np.mod(np.arctan2(gy, gx), np.pi) / np.pi * 9.0
    lo = np.floor(ang).astype(np.int64) % 9
    frac = ang - np.floor(ang)
    hi = (lo + 1) % 9
    nc = SIZE // cell
    cells = np.zeros((N, nc, nc, 9), np.float32)
    for b in range(9):
        wgt = mag * ((lo == b) * (1 - frac) + (hi == b) * frac)
        cells[..., b] = wgt.reshape(N, nc, cell, nc, cell).sum((2, 4))
    # soften cell borders: a one-pixel shift should not move all the weight to the next cell
    sm = cells.copy()
    sm[:, 1:] += 0.5 * cells[:, :-1]
    sm[:, :-1] += 0.5 * cells[:, 1:]
    cells = sm.copy()
    cells[:, :, 1:] += 0.5 * sm[:, :, :-1]
    cells[:, :, :-1] += 0.5 * sm[:, :, 1:]
    v = cells.reshape(N, -1)
    v /= np.sqrt((v ** 2).sum(1, keepdims=True) + 1e-6)
    v = np.minimum(v, 0.2)
    v /= np.sqrt((v ** 2).sum(1, keepdims=True) + 1e-6)
    return v


def features(imgs, geom, w_pix=1.0, w_geom=None):
    """Feature matrix from normalised images (N, SIZE, SIZE) uint8 and geometry (N, 4).
    The HOG part and the pixel part each have unit norm; geometry is in x-heights * w_geom."""
    w_geom = CONFIG["w_geom"] if w_geom is None else w_geom
    out = []
    for a in range(0, len(imgs), 4096):
        x = imgs[a:a + 4096].astype(np.float32) / 255.0
        n = len(x)
        x = np.stack([cv2.GaussianBlur(i, (0, 0), 0.8) for i in x])
        h = hog(x)
        pix = x.reshape(n, SIZE // 2, 2, SIZE // 2, 2).mean((2, 4)).reshape(n, -1)
        pix = pix / (np.linalg.norm(pix, axis=1, keepdims=True) + 1e-6) * w_pix
        out.append(np.hstack([h, pix, geom[a:a + 4096] * w_geom]))
    return np.vstack(out).astype(np.float32) if out else np.zeros((0, (SIZE // 4) ** 2 * 9 + (SIZE // 2) ** 2 + 4), np.float32)


def describe(glyphs):
    """(images uint8 (N, SIZE, SIZE), feature matrix) for a list of glyph candidates."""
    imgs = np.stack([normalise(g) for g in glyphs]) if glyphs else np.zeros((0, SIZE, SIZE), np.uint8)
    geom = np.stack([geometry(g) for g in glyphs]) if glyphs else np.zeros((0, 4), np.float32)
    return imgs, features(imgs, geom)
