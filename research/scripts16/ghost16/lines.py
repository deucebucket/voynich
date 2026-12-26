"""Text-line detection from the image alone (horizontal projection of text-like ink)."""
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from . import config as C


def textish(ink, mask=None, min_run_w=C.LINE_MIN_RUN):
    """Text-like ink: glyph-sized components that sit in dense horizontal runs.
    Step 1 drops long drawing outlines and specks by component size.  Step 2 smears the survivors
    sideways (run-length smoothing) and keeps only smears shaped like a piece of a text line."""
    ink = ink.astype(np.uint8)
    if mask is not None:
        ink = ink & cv2.erode(mask.astype(np.uint8), np.ones((61, 61), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    h, w, area = st[:, cv2.CC_STAT_HEIGHT], st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_AREA]
    ok = (h >= 4) & (h <= 45) & (w >= 3) & (w <= 110) & (area >= 8) & (area <= 1200)
    ok[0] = False
    g = ok[lab].astype(np.uint8)
    sm = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((5, 31), np.uint8))
    sm = cv2.morphologyEx(sm, cv2.MORPH_OPEN, np.ones((7, 21), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(sm, 8)
    h, w = st[:, cv2.CC_STAT_HEIGHT], st[:, cv2.CC_STAT_WIDTH]
    ok = (w >= min_run_w) & (h >= 9) & (w >= 2.0 * h)
    ok[0] = False
    run = cv2.dilate(ok[lab].astype(np.uint8), np.ones((9, 9), np.uint8))
    return (g & run).astype(bool)


def _profile(ys, xs, theta, H, sigma=2.5):
    yr = ys * np.cos(theta) - xs * np.sin(theta)
    lo = int(np.floor(yr.min())) - 5
    p = np.bincount((yr - lo).astype(int), minlength=int(yr.max() - lo) + 6).astype(float)
    return gaussian_filter1d(p, sigma), lo


def detect_lines(P, rel_height=C.LINE_REL_HEIGHT, min_run_w=C.LINE_MIN_RUN):
    """Returns dict(theta, pitch, centers (rotated-y), n) or None if the page has too little text."""
    t = textish(P["ink"], P["mask"], min_run_w)
    ys, xs = np.nonzero(t)
    if len(ys) < 1500:
        return None
    H = P["ink"].shape[0]
    best = None
    for th in np.deg2rad(np.arange(-2.5, 2.51, 0.25)):
        p, lo = _profile(ys, xs, th, H)
        sc = float(np.var(np.diff(p)))
        if best is None or sc > best[0]:
            best = (sc, th, p, lo)
    _, th, p, lo = best
    ac = np.correlate(p - p.mean(), p - p.mean(), "full")[len(p) - 1:]
    lag = np.arange(len(ac))
    seg = (lag >= 18) & (lag <= 80)
    pitch = int(lag[seg][np.argmax(ac[seg])]) if seg.any() and len(ac) > 80 else 38
    top = np.percentile(p[p > 0], 90) if (p > 0).any() else 1.0
    pk, _ = find_peaks(p, distance=max(8, int(0.55 * pitch)), height=rel_height * top,
                       prominence=0.10 * top)
    return {"theta": float(th), "pitch": pitch, "centers": (pk + lo).astype(float).tolist(),
            "heights": p[pk].tolist(), "n": int(len(pk))}


def line_map(P, det, half=0.45):
    """int32 image: index of the detected line whose band contains the pixel, else -1.
    Bands are limited in x to the span of that line's text-like ink (padded)."""
    H, W = P["ink"].shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yr = yy * np.cos(det["theta"]) - xx * np.sin(det["theta"])
    c = np.array(det["centers"])
    hb = half * det["pitch"]
    out = np.full((H, W), -1, np.int32)
    t = textish(P["ink"], P["mask"])
    spans = []
    for i, ci in enumerate(c):
        band = np.abs(yr - ci) <= hb
        tx = xx[band & t]
        if tx.size < 30:
            spans.append(None)
            continue
        x0, x1 = np.percentile(tx, [1, 99])
        spans.append((float(x0), float(x1)))
        out[band & (xx >= x0 - 15) & (xx <= x1 + 15)] = i
    return out, spans
