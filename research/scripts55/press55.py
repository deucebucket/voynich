"""Round 55 (issue #84, traced press-copy): shared image measurements.

Reuses round 16's preprocessing (scripts16/ghost16) so definitions match:
    prep.prep_from_gray, mirror.text_ink_fullres, mirror.ridge_samples, mirror.shading_axis.
New here: Zhang-Suen skeleton, stroke segments, width modulation (M1), end taper (M2),
edge spread (M3), darkness modulation (M4), slant, simulated tracing / transfer, and the
band-passed facing-page offset detector (T3).  No meanings anywhere.
"""
import sys, pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts16"))
import numpy as np
import cv2
from PIL import Image
from ghost16 import config as C, prep, mirror as Mi, pages as PG, pipeline as PL  # noqa: E402  (caps threads)

Image.MAX_IMAGE_PIXELS = None
RESULTS = BASE / "results55"
SEED = 20261121
N_SAMPLE = 48
MIN_SEG = 15        # px, shortest stroke segment kept
END_EXCL = 3        # px excluded at each segment end for M1/M4
TAPER_WIN = 4       # px window at a free end for M2


# ---------------------------------------------------------------- pages
def text_pages():
    sp = PG.simple_pages()
    T = PG.transcription()
    return [l for l in sp if l in T and sum(x["line_type"] == "paragraph" for x in T[l]) >= 6 and l != "f116v"]


def sample_pages():
    tp = text_pages()
    rng = np.random.default_rng(SEED)
    return sorted([tp[i] for i in rng.choice(len(tp), N_SAMPLE, replace=False)], key=tp.index)


def load_full(label):
    return np.asarray(Image.open(PL.page_table()[label]).convert("L"), dtype=np.float32)


# ---------------------------------------------------------------- skeleton
def _nbrs(b):
    p = np.pad(b, 1)
    H, W = b.shape
    s = lambda dy, dx: p[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
    # P2..P9 clockwise from north
    return [s(-1, 0), s(-1, 1), s(0, 1), s(1, 1), s(1, 0), s(1, -1), s(0, -1), s(-1, -1)]


def zhang_suen(mask):
    """1-px skeleton of a boolean mask (Zhang & Suen 1984), vectorised."""
    b = mask.astype(np.uint8).copy()
    while True:
        changed = False
        for step in (0, 1):
            P = _nbrs(b)
            Bn = sum(P)
            seq = P + [P[0]]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.uint8) for i in range(8))
            P2, P3, P4, P5, P6, P7, P8, P9 = P
            if step == 0:
                c = (P2 * P4 * P6 == 0) & (P4 * P6 * P8 == 0)
            else:
                c = (P2 * P4 * P8 == 0) & (P2 * P6 * P8 == 0)
            rm = (b == 1) & (Bn >= 2) & (Bn <= 6) & (A == 1) & c
            if rm.any():
                b[rm] = 0
                changed = True
        if not changed:
            return b.astype(bool)


def nbr_count(b):
    k = np.ones((3, 3), np.float32)
    k[1, 1] = 0
    return cv2.filter2D(b.astype(np.float32), -1, k, borderType=cv2.BORDER_CONSTANT).round().astype(np.int32)


# ---------------------------------------------------------------- stroke measurements
def stroke_measures(d, ink, keep_segments=False):
    """M1-M4 on one page.  d = full-res darkness (0..1), ink = text ink mask."""
    ys, xs = np.nonzero(ink)
    if len(ys) < 2000:
        return None
    y0, y1 = max(ys.min() - 10, 0), min(ys.max() + 11, ink.shape[0])
    x0, x1 = max(xs.min() - 10, 0), min(xs.max() + 11, ink.shape[1])
    ink, d = ink[y0:y1, x0:x1], d[y0:y1, x0:x1]
    ink8 = ink.astype(np.uint8)
    dt = cv2.distanceTransform(ink8, cv2.DIST_L2, 5)
    sk = zhang_suen(ink)
    nc = nbr_count(sk)
    free_end = sk & (nc == 1)
    junc = sk & (nc >= 3)
    seg = sk & ~cv2.dilate(junc.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    n, lab = cv2.connectedComponents(seg.astype(np.uint8), connectivity=8)
    width = 2.0 * dt
    dsm = cv2.GaussianBlur(d, (0, 0), 0.7)
    # segment-internal ends (pixels with <= 1 neighbour inside the cut skeleton)
    seg_end = seg & (nbr_count(seg) <= 1)
    dist_end = cv2.distanceTransform((~seg_end).astype(np.uint8), cv2.DIST_L2, 5)
    L = lab[seg]
    cnt = np.bincount(L, minlength=n)
    good = cnt >= MIN_SEG
    good[0] = False
    interior = seg & (dist_end > END_EXCL)
    Li = lab[interior]
    wi, di = width[interior], dsm[interior]
    ci = np.bincount(Li, minlength=n).astype(float)
    sw, sw2 = np.bincount(Li, wi, n), np.bincount(Li, wi * wi, n)
    sd_, sd2 = np.bincount(Li, di, n), np.bincount(Li, di * di, n)
    ok = good & (ci >= 6)
    mw = sw[ok] / ci[ok]
    cv_w = np.sqrt(np.maximum(sw2[ok] / ci[ok] - mw ** 2, 0)) / np.maximum(mw, 1e-6)
    md = sd_[ok] / ci[ok]
    cv_d = np.sqrt(np.maximum(sd2[ok] / ci[ok] - md ** 2, 0)) / np.maximum(md, 1e-6)
    # per-segment median width (all segment pixels)
    order = np.argsort(L, kind="stable")
    Ls, Ws = L[order], width[seg][order]
    starts = np.r_[0, np.cumsum(np.bincount(Ls, minlength=n))]
    med_w = np.zeros(n)
    for i in np.nonzero(good)[0]:
        med_w[i] = np.median(Ws[starts[i]:starts[i + 1]])
    # M2: free ends that sit on a kept segment
    tap = []
    eys, exs = np.nonzero(free_end & seg)
    r = TAPER_WIN
    for ey, ex in zip(eys, exs):
        li = lab[ey, ex]
        if not good[li] or med_w[li] <= 0:
            continue
        yy0, xx0 = max(ey - r, 0), max(ex - r, 0)
        win_l = lab[yy0:ey + r + 1, xx0:ex + r + 1]
        gy, gx = np.mgrid[yy0:yy0 + win_l.shape[0], xx0:xx0 + win_l.shape[1]]
        m = (win_l == li) & ((gy - ey) ** 2 + (gx - ex) ** 2 <= r * r)
        tap.append(float(width[yy0:ey + r + 1, xx0:ex + r + 1][m].mean() / med_w[li]))
    tap = np.array(tap)
    # M3: edge spread
    bnd = ink & ~cv2.erode(ink8, np.ones((3, 3), np.uint8)).astype(bool)
    gx = cv2.Sobel(dsm, cv2.CV_32F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(dsm, cv2.CV_32F, 0, 1, ksize=3) / 8.0
    gm = np.hypot(gx, gy)
    pk = cv2.dilate(d, np.ones((7, 7), np.uint8))
    sel = bnd & (gm > 0.005)
    spread = 0.5 * pk[sel] / gm[sel]
    out = {"n_segments": int(ok.sum()), "n_free_ends": int(len(tap)),
           "M1_width_cv": float(np.median(cv_w)) if len(cv_w) else None,
           "M2_end_taper": float(np.median(tap)) if len(tap) >= 30 else None,
           "M3_edge_spread_px": float(np.median(spread)) if len(spread) else None,
           "M4_dark_cv": float(np.median(cv_d)) if len(cv_d) else None,
           "median_seg_width_px": float(np.median(med_w[good])) if good.any() else None,
           "median_skel_dark": float(np.median(dsm[sk]))}
    if keep_segments:
        out["_seg_cv_w"], out["_seg_cv_d"], out["_taper"] = cv_w, cv_d, tap
        out["_spread"] = spread[:: max(1, len(spread) // 20000)]
    out["_skeleton_box"] = (y0, x0, sk)
    return out


def ink_and_d(gray):
    P = prep.prep_from_gray(cv2.resize(gray, None, fx=C.SCALE, fy=C.SCALE, interpolation=cv2.INTER_AREA))
    d, ink = Mi.text_ink_fullres(gray, P)
    return d, ink


def background(gray):
    g = cv2.GaussianBlur(gray, (0, 0), 0.8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))
    return np.maximum(cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, k), (0, 0), 6), 1.0)


def sim_trace(gray, d, ink, meas):
    """Constant-width, constant-darkness redraw of the page's own skeleton (simulated tracing)."""
    y0, x0, sk = meas["_skeleton_box"]
    S = np.zeros(gray.shape, np.uint8)
    S[y0:y0 + sk.shape[0], x0:x0 + sk.shape[1]] = sk
    w0 = meas["median_seg_width_px"]
    rad = max(1, int(round(w0 / 2)))
    disk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rad + 1, 2 * rad + 1))
    D = cv2.dilate(S, disk).astype(np.float32) * float(np.median(d[ink]))
    D = cv2.GaussianBlur(D, (0, 0), 0.8)
    bg = background(gray)
    region = cv2.dilate(ink.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    out = gray.copy()
    out[region] = (bg * (1 - D))[region]
    return out


def slant(S):
    th = S["theta"]
    m = (th >= 55) & (th <= 125)
    if m.sum() < 200:
        return None
    return float(90.0 - th[m].mean()), int(m.sum())


def page_record(gray, keep_segments=False, want_skeleton=False):
    d, ink = ink_and_d(gray)
    M = stroke_measures(d, ink, keep_segments=keep_segments)
    S = Mi.ridge_samples(d, ink)
    ax = Mi.shading_axis(S, n_boot=50)
    sl = slant(S)
    rec = {"stroke": M, "axis": ax, "slant_deg": sl[0] if sl else None, "n_slant": sl[1] if sl else 0}
    return rec, d, ink


def strip_private(m):
    return {k: v for k, v in m.items() if not k.startswith("_")} if m else None


# ---------------------------------------------------------------- T3 offset detector
def dog(x, s1=1.0, s2=6.0):
    return cv2.GaussianBlur(x, (0, 0), s1) - cv2.GaussianBlur(x, (0, 0), s2)


def host_sig(P):
    k = np.ones((2 * C.INK_DILATE + 1,) * 2, np.uint8)
    own = cv2.dilate(P["ink"].astype(np.uint8), k).astype(bool)
    v = P["mask"] & ~own
    x = dog(np.where(v, P["d_fine"], 0).astype(np.float32))
    x = np.where(v, x, 0)
    hi = np.percentile(np.abs(x[v]), 99.5) if v.any() else 1
    return np.clip(x, -hi, hi).astype(np.float32), v


def partner_sig(Pf):
    x = cv2.GaussianBlur(Pf["d_fine"], (0, 0), C.PARTNER_BLUR)
    x = dog(x)
    m = Pf["mask"]
    x = np.where(m, x, 0)
    sd = x[m].std() if m.any() else 1
    return (x / max(sd, 1e-9)).astype(np.float32), m


def ncc_search(a, va, s, vs, M0, shape, win=C.SEARCH_WIN):
    """Peak masked correlation over translations (search at working resolution)."""
    from ghost16 import register as R
    sw = R.warp(s, M0, shape)
    vsw = R.warp(vs, M0, shape, nearest=True)
    dy, dx, pk, psr = R.xcorr_peak(a, va, sw, vsw, int(win[0] * shape[0]), int(win[1] * shape[1]))
    # normalise the peak: covariance per overlap pixel / host sd (partner already unit sd)
    sda = float(a[va].std()) + 1e-9
    return pk / sda, (dx, dy), psr
