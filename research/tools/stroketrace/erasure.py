"""Erasure finder: faint strokes in the vellum tone (scraped, washed or faded writing).

Inverted luminance, divided by a local vellum estimate (closing wider than a stroke, then a wide
median: lighting, stains and the vellum tone go), then contrast-stretched over the vellum pixels only
(the plainly visible ink is masked and drawn dim), mixed with a difference of Gaussians (1.5 / 12 px)
so thin strokes win over broad smears. Bright = darker than the vellum around it.
"""
import numpy as np, cv2

INK_T = 0.55   # inverted-flattened value above which a pixel is plain visible ink

def page_mask(gray):
    """The vellum page (margins included): not the white or dark photo background, not the outer 8 px."""
    small = cv2.resize(gray, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(small, (0, 0), 4)
    dark_t, _ = cv2.threshold(sm.astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    m = ((sm > min(dark_t, 110)) & (sm < 238)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    # pad first: OpenCV's closing treats the border as foreground and would grow the page to the frame
    m = cv2.morphologyEx(np.pad(m, 20), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))[20:-20, 20:-20]
    ff = np.pad(m, 1).copy(); h, w = ff.shape
    cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 1)
    m = m | (1 - ff[1:-1, 1:-1])                               # holes filled
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    return cv2.resize(m, (gray.shape[1], gray.shape[0]), interpolation=cv2.INTER_NEAREST) > 0


def erasure(rgb, return_parts=False):
    """Erasure finder: inverted luminance, local background flattened, contrast stretched over the
    vellum tones only (visible ink masked), plus a little local contrast, so faint strokes stand out."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    pm = page_mask(gray)
    g8 = np.clip(gray, 0, 255).astype(np.uint8)
    # vellum estimate: closing wider than a stroke (removes ink), then a wide median (removes texture)
    bg = cv2.morphologyEx(g8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    bg = cv2.medianBlur(cv2.resize(bg, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), 15)
    bg = cv2.resize(bg, (gray.shape[1], gray.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    inv = 1.0 - np.clip(gray / np.maximum(bg, 1.0), 0, 1)     # 0 = clean vellum, up = darker than vellum
    ink = cv2.dilate((inv > INK_T).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    vel = pm & ~ink
    smooth = cv2.GaussianBlur(inv, (0, 0), 1.5)
    local = smooth - cv2.GaussianBlur(inv, (0, 0), 12.0)
    s = vel[::3, ::3]
    a, b = np.percentile(smooth[::3, ::3][s], [50, 99.3])
    c, d = np.percentile(local[::3, ::3][s], [50, 99.3])
    e = 0.4 * np.clip((smooth - a) / max(b - a, 1e-6), 0, 1) + 0.6 * np.clip((local - c) / max(d - c, 1e-6), 0, 1)
    e = np.clip(e, 0, 1) ** 0.9
    out = (e * 255).astype(np.uint8)
    out[ink & pm] = 70                                          # visible ink: dim, for orientation
    out[~pm] = 0
    if return_parts:
        return out, dict(page=pm, ink=ink, vellum=vel)
    return out
