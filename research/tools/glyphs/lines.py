"""Text-line detection from the image alone.

All sizes are relative to the typical glyph height of the page (median height of ink components),
so the same code runs on a 600 px thumbnail and on a 4000 px scan.

detect(dark) -> dict(theta, pitch, glyph_h, lines=[dict(cy, pitch, x0, x1)])   (theta-rotated frame)
deskew_and_detect(dark) -> (rotated darkness, the same dict with theta folded in)
"""
import numpy as np
import cv2
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from . import imageprep


def _stats(mask):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    return n, lab, st


def glyph_height(ink):
    """Median height of ink components that are not specks (area-weighted towards real glyphs)."""
    n, lab, st = _stats(ink)
    h, a = st[1:, cv2.CC_STAT_HEIGHT], st[1:, cv2.CC_STAT_AREA]
    w = st[1:, cv2.CC_STAT_WIDTH]
    lim = max(ink.shape) / 15.0
    ok = (a >= 6) & (h >= 3) & (h <= lim) & (w <= lim)
    if ok.sum() < 5:
        return None
    h, a = h[ok].astype(float), a[ok].astype(float)
    o = np.argsort(h)
    cw = np.cumsum(a[o])
    return float(h[o][np.searchsorted(cw, 0.5 * cw[-1])])   # ink-weighted median: specks do not count


def textish(ink, gh, min_run=4.0):
    """Text-like ink: glyph-sized components that sit in dense horizontal runs (run-length
    smoothing).  Drops long drawing outlines, rules, and isolated specks."""
    n, lab, st = _stats(ink)
    h, w, a = st[:, cv2.CC_STAT_HEIGHT], st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_AREA]
    ok = (h >= 0.25 * gh) & (h <= 3.5 * gh) & (w <= 8 * gh) & (a >= 4)
    ok[0] = False
    g = ok[lab].astype(np.uint8)
    kx = max(3, int(round(1.6 * gh))) | 1
    ky = max(1, int(round(0.25 * gh))) | 1
    sm = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((ky, kx), np.uint8))
    sm = cv2.morphologyEx(sm, cv2.MORPH_OPEN, np.ones((max(1, int(0.35 * gh)) | 1, max(3, int(gh)) | 1), np.uint8))
    n, lab2, st2 = _stats(sm)
    h2, w2 = st2[:, cv2.CC_STAT_HEIGHT], st2[:, cv2.CC_STAT_WIDTH]
    ok2 = (w2 >= min_run * gh) & (w2 >= 2.0 * h2)
    ok2[0] = False
    d = max(3, int(0.5 * gh)) | 1
    run = cv2.dilate(ok2[lab2].astype(np.uint8), np.ones((d, d), np.uint8))
    return (g & run).astype(bool)


def _profile(ys, xs, theta, sigma):
    yr = ys * np.cos(theta) - xs * np.sin(theta)
    lo = int(np.floor(yr.min())) - 5
    p = np.bincount((yr - lo).astype(int), minlength=int(yr.max() - lo) + 6).astype(float)
    return gaussian_filter1d(p, sigma), lo


def detect(dark, rel_height=0.30, min_run=4.0, max_skew_deg=2.5, ink_thr=None, fixed_theta=None):
    """Lines of a darkness map.  Returns None if the page has too little text."""
    thr = ink_thr if ink_thr is not None else imageprep.ink_threshold(dark)
    ink = dark > thr * 255
    gh = glyph_height(ink)
    if gh is None:
        return None
    t = textish(ink, gh, min_run)
    ys, xs = np.nonzero(t)
    if len(ys) < 200:
        return None
    sigma = max(1.0, 0.12 * gh)
    thetas = [fixed_theta] if fixed_theta is not None else np.deg2rad(np.arange(-max_skew_deg, max_skew_deg + 1e-9, 0.25))
    best = None
    for th in thetas:
        p, lo = _profile(ys, xs, th, sigma)
        sc = float(np.var(np.diff(p)))
        if best is None or sc > best[0]:
            best = (sc, th, p, lo)
    _, th, p, lo = best
    ac = np.correlate(p - p.mean(), p - p.mean(), "full")[len(p) - 1:]
    lag = np.arange(len(ac))
    seg = (lag >= 1.1 * gh) & (lag <= 5.0 * gh)
    pitch = float(lag[seg][np.argmax(ac[seg])]) if seg.any() else 2.0 * gh
    top = np.percentile(p[p > 0], 90) if (p > 0).any() else 1.0
    pk, _ = find_peaks(p, distance=max(3, int(0.55 * pitch)), height=rel_height * top, prominence=0.10 * top)
    yr = ys * np.cos(th) - xs * np.sin(th)
    xr = xs * np.cos(th) + ys * np.sin(th)
    out = []
    cs = (pk + lo).astype(float)
    for i, c in enumerate(cs):
        m = np.abs(yr - c) <= 0.45 * pitch
        if m.sum() < 20:
            continue
        x0, x1 = np.percentile(xr[m], [0.5, 99.5])
        gaps = [cs[j + 1] - cs[j] for j in (i - 1, i) if 0 <= j < len(cs) - 1]
        local = min(gaps) if gaps else pitch
        lp = local if 0.7 * pitch <= local <= 1.3 * pitch else pitch
        out.append(dict(cy=float(c), pitch=float(lp), x0=float(x0), x1=float(x1)))
    return dict(theta=float(th), pitch=pitch, glyph_h=gh, ink_thr=thr, lines=out)


def deskew_and_detect(dark, **kw):
    """Rotate the page so the lines are horizontal, then detect again in the rotated frame."""
    d0 = detect(dark, **kw)
    if d0 is None:
        return dark, None
    rot = imageprep.rotate(dark, d0["theta"]) if abs(d0["theta"]) > 1e-4 else dark
    d1 = detect(rot, fixed_theta=0.0, **kw)
    if d1 is None:
        return rot, None
    d1["theta"] = d0["theta"]
    for i, l in enumerate(d1["lines"]):
        l["id"] = i
    return rot, d1
