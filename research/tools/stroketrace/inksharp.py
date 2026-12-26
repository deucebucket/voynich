# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Red-free high-contrast view and an ink-only mask that rejects paper folds and shadows.

Owner's reference filter (Drive, tracer_reference_filter_example.png, 2026-11-26): a high-contrast monochrome
view (red-free / blue-green channel, local CLAHE, light sharpening) makes thin iron-gall strokes crisp, but also
sharpens creases, gutter folds and vellum shadows. Two outputs:

redfree_view(rgb): mean of the green and blue channels (iron-gall brown ink against yellowed vellum differs most
  there), divided by a vellum estimate wider than a stroke (uneven light and stains removed), CLAHE clip 2.5 on
  16 x 16 tiles, unsharp 1.5 px. uint8, ink dark.

ink_only(rgb): ink and paint outlines only.
  1. Stroke-scale contrast: black top-hat of the flattened red-free image with a disc about two strokes wide.
     Broad dark ramps (shadows, gutter darkening, folds 20-100+ px wide) carry little contrast at this scale.
  2. Hysteresis on that contrast in units of its own robust noise (median + k * MAD inside the page):
     seeds at k_hi, growth at k_lo.
  3. Fold / crease rejection per connected component: a component is dropped when it is long (major axis
     > fold_len x stroke), thin and straight (thickness < fold_thick x stroke, line-fit residual < 1.5 px per
     100 px), and soft-edged (its contrast at stroke scale is a small share of its contrast at four times that
     scale), i.e. a crease or fold ridge rather than a pen or brush line. Straight sharp lines (ruling, drawn
     outlines) are kept.
  Returns a bool mask (True = ink).
"""
import cv2
import numpy as np

from . import enhance

SP = 6.0


def _flat_redfree(rgb, sp=SP):
    gb = rgb[..., 1:].astype(np.float32).mean(-1)
    return np.clip(gb / enhance.background(gb, sp), 0, 1.25)


def redfree_view(rgb, sp=SP):
    fg = _flat_redfree(rgb, sp)
    g8 = np.clip(fg * 0.8 * 255, 0, 255).astype(np.uint8)
    cl = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(16, 16)).apply(g8).astype(np.float32)
    bl = cv2.GaussianBlur(cl, (0, 0), 1.5)
    return np.clip(cl + 1.0 * (cl - bl), 0, 255).astype(np.uint8)


def _tophat(fg, k):
    k = enhance._odd(k)
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(fg.astype(np.float32), cv2.MORPH_CLOSE, se) - fg.astype(np.float32)


def ink_only(rgb, sp=SP, k_hi=6.0, k_lo=3.0, fold_len=12.0, fold_thick=0.8, soft=0.45, return_parts=False):
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    page = enhance.page_region(gray)
    fg = _flat_redfree(rgb, sp)
    th = _tophat(fg, 2.2 * sp)
    s = th[page][:: max(1, int(page.sum()) // 400000)]
    med = float(np.median(s))
    mad = float(np.median(np.abs(s - med))) * 1.4826 + 1e-6
    z = (th - med) / mad
    strong = (z >= k_hi) & page
    weak = ((z >= k_lo) & page).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(weak, connectivity=8)
    if n <= 1:
        return weak.astype(bool)
    keep = np.zeros(n, bool)
    keep[np.unique(lab[strong])] = True
    keep[0] = False
    keep &= st[:, cv2.CC_STAT_AREA] >= 1.2 * sp * sp
    th_big = _tophat(fg, 8.8 * sp)
    dropped = []
    for i in np.flatnonzero(keep):
        x, y, w, h, area = st[i]
        if max(w, h) < fold_len * sp:
            continue
        ys, xs = np.nonzero(lab[y:y + h, x:x + w] == i)
        pts = np.stack([xs, ys], 1).astype(np.float32)
        mu = pts.mean(0)
        _, sv, vt = np.linalg.svd(pts - mu, full_matrices=False)
        length = 4.0 * sv[0] / np.sqrt(len(pts))          # ~ full extent along the main axis
        resid = sv[1] / np.sqrt(len(pts))                  # sd across the axis
        thick = area / max(length, 1.0)
        if length < fold_len * sp or thick > fold_thick * sp * 2.0 or resid > 1.5 * max(length, 1.0) / 100.0 + thick:
            continue
        sel = lab[y:y + h, x:x + w] == i
        c_small = float(th[y:y + h, x:x + w][sel].mean())
        c_big = float(th_big[y:y + h, x:x + w][sel].mean()) + 1e-6
        if c_small / c_big < soft:
            keep[i] = False
            dropped.append(int(i))
    m = keep[lab]
    if return_parts:
        return m, dict(n_components=int(keep.sum()), dropped_as_fold=len(dropped), noise_mad=mad)
    return m
