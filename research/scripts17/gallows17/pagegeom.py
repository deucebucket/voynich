"""Page geometry: detected text rows (ghost16), their mapping to transcription lines, and the
full-resolution deskewed darkness map of a page (cached as uint8).

Mapping rule.  A page is used only if (a) every transcription line on it is paragraph text and
(b) the detector finds exactly as many rows as the transcription has lines.  Round 16 used one
detector setting; here a page may also qualify under another setting of GRID, but then it must
pass a check the count cannot fake: image word-blob counts must rank with transcription word
counts across its lines (Spearman >= MAP_RHO) and do so better than either one-line shift."""
import numpy as np
import cv2
from . import config as C
from ghost16 import pages as gpages, prep as gprep, lines as glines


def page_table():
    return {label: path for label, (order, fol, side, path) in gpages.simple_pages().items()}


GRID = [(0.40, 130)] + [(rh, mr) for rh in (0.15, 0.25, 0.40, 0.55) for mr in (60, 130, 200) if (rh, mr) != (0.40, 130)]


def candidates(label, path, n_lines):
    """Round-16 line detection (cached half-resolution prep) under each detector setting of GRID.
    Returns [(setting, det, spans)] for the settings whose row count equals the transcription's
    line count; the round-16 default setting (0.40, 130) comes first when it qualifies."""
    P = gprep.prep_page(label, path)
    out, seen = [], set()
    for rh, mr in GRID:
        det = glines.detect_lines(P, rel_height=rh, min_run_w=mr)
        if det is None or det["n"] != n_lines:
            continue
        key = tuple(np.round(det["centers"]).astype(int))
        if key in seen:
            continue
        seen.add(key)
        _, spans = glines.line_map(P, det)
        out.append(((rh, mr), det, spans))
    return out


def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return None
    ra = np.argsort(np.argsort(a, kind="stable"), kind="stable").astype(float)
    rb = np.argsort(np.argsort(b, kind="stable"), kind="stable").astype(float)
    # average ranks for ties
    for v, r in ((a, ra), (b, rb)):
        for u in np.unique(v):
            m = v == u
            r[m] = r[m].mean()
    return float(np.corrcoef(ra, rb)[0, 1])


def mapping_score(n_blobs, n_words):
    """Evidence that row k is transcription line k: Spearman of image word-blob counts against
    transcription word counts, and the same after shifting the rows by one line either way."""
    nb, nw = np.asarray(n_blobs, float), np.asarray(n_words, float)
    rho = spearman(nb, nw)
    sh = [spearman(nb[1:], nw[:-1]), spearman(nb[:-1], nw[1:])] if len(nb) >= 5 else [None, None]
    return dict(rho=rho, rho_shift=sh, n=len(nb))


def darkness_full(label, path):
    """Deskewed full-resolution pen-stroke darkness (uint8, 255 = black on parchment) and the
    vertical offset ty of the rotation.  Row of a line centre = 2 * centre_half + ty."""
    f = C.CACHE / "dark" / f"{label}.npz"
    if f.exists():
        z = np.load(f)
        return z["d"], float(z["ty"]), float(z["theta"])
    raise FileNotFoundError(f)


def darkness_for(label, path, theta):
    """Cached darkness for this deskew angle (rebuilt if the cache holds another angle)."""
    try:
        d, ty, th = darkness_full(label, path)
        if abs(th - theta) < 1e-6:
            return d, ty
    except FileNotFoundError:
        pass
    d, ty, _ = build_darkness(label, path, theta)
    return d, ty


def build_darkness(label, path, theta, cache=True):
    g = gprep.load_gray(path, scale=1.0)
    H, W = g.shape
    c, s = np.cos(theta), np.sin(theta)
    ty = max(0.0, W * s) + 2
    M = np.array([[c, s, 0.0], [-s, c, ty]], np.float32)       # x' = xc + ys ; y' = -xs + yc + ty
    g = cv2.warpAffine(g, M, (W + int(abs(H * s)) + 4, H + int(abs(W * s)) + 6), flags=cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    d = darkness_of(g)
    if cache:
        (C.CACHE / "dark").mkdir(parents=True, exist_ok=True)
        np.savez_compressed(C.CACHE / "dark" / f"{label}.npz", d=d, ty=ty, theta=theta)
    return d, ty, theta


def darkness_of(gray):
    """uint8 darkness: 255 * (background - gray) / background, background by grey closing."""
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 0.7)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (C.CLOSE_K, C.CLOSE_K))
    bg = np.maximum(cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, k), (0, 0), 4), 1.0)
    d = np.clip((bg - g) / bg, 0, 1)
    d[bg < 60] = 0                                             # outside the page
    return np.round(d * 255).astype(np.uint8)


def line_geometry(det, spans, row, ty):
    """Full-resolution geometry of detected row `row` in the deskewed page:
    dict(cy, p, x0, x1) -- centre row, line pitch, and x-range of the row's text."""
    th = det["theta"]
    c, s = np.cos(th), np.sin(th)
    cen = det["centers"][row]
    sp = spans[row]
    if sp is None:
        return None
    xs = []
    for x in sp:
        y = (cen + x * s) / c                                  # half-res image row of the line at x
        xs.append(2.0 * (x * c + y * s))
    cs = det["centers"]
    gaps = [cs[i + 1] - cs[i] for i in (row - 1, row) if 0 <= i < len(cs) - 1]
    local = min(gaps) if gaps else det["pitch"]
    p = 2.0 * (local if 0.7 * det["pitch"] <= local <= 1.3 * det["pitch"] else det["pitch"])
    return dict(cy=2.0 * cen + ty, p=float(p), x0=float(xs[0]), x1=float(xs[1]),
                top=bool(row == 0 or cs[row] - cs[row - 1] > 1.8 * det["pitch"]))
