#!/usr/bin/env python3
"""Round 39 helper: ruled-circle detection by angular coherence of ink at each radius.

Not a general detector: it is given an approximate centre and outer radius (picked by eye on a thumbnail), refines the
centre by maximising the sharpness of the coherence profile, and returns radii of narrow coherent peaks.
"""
import numpy as np, cv2
from scipy import ndimage as ndi

WORK_R = 420  # working radius in px

def load_crop(path, cx, cy, R, pad=1.3):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    H, W = im.shape[:2]
    h = int(R*pad)
    x0, y0 = int(cx-h), int(cy-h)
    canvas = np.full((2*h, 2*h, 3), 255, np.uint8)
    sx0, sy0 = max(x0, 0), max(y0, 0); sx1, sy1 = min(x0+2*h, W), min(y0+2*h, H)
    canvas[sy0-y0:sy1-y0, sx0-x0:sx1-x0] = im[sy0:sy1, sx0:sx1]
    sc = WORK_R/R
    crop = cv2.resize(canvas, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    return crop, sc, (x0, y0)

def ink_map(crop):
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(g, (0, 0), 25)
    d = (bg-g)/np.maximum(bg, 1)
    d = cv2.GaussianBlur(d, (0, 0), 0.8)
    thr = max(0.06, np.percentile(d, 90))
    return (d > thr).astype(np.float32), d

def polar(img, c, rmax, nth=1440):
    th = np.linspace(0, 2*np.pi, nth, endpoint=False)
    r = np.arange(0, rmax)
    X = c[0]+np.outer(r, np.cos(th)); Y = c[1]+np.outer(r, np.sin(th))
    return cv2.remap(img, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)

def coherence(ink, c, rmax, nth=720):
    P = polar(ink, c, rmax, nth)                      # (r, theta)
    # allow +-1 px jitter radially
    Pm = np.maximum(np.maximum(P, np.roll(P, 1, 0)), np.roll(P, -1, 0))
    # an arc counts if ink exists at that radius for >=3 consecutive theta bins (reject specks)
    k = ndi.maximum_filter1d(Pm, 9, axis=1) > 0.5
    k = k & (ndi.uniform_filter1d(Pm, 9, axis=1) > 0.15)
    return k.mean(1), k

def narrow(c, w=9):
    return c-ndi.uniform_filter1d(c, 2*w+1)

def refine_centre(ink, c0, rmin, rmax, span=40, step=4):
    best = (-1, c0)
    cands = [(c0[0]+dx, c0[1]+dy) for dx in range(-span, span+1, step) for dy in range(-span, span+1, step)]
    for it in range(2):
        for c in cands:
            co, _ = coherence(ink, c, rmax, 360)
            n = narrow(co)[rmin:rmax]
            s = float(np.sum(np.clip(n, 0, None)**2))
            if s > best[0]: best = (s, c)
        c0 = best[1]; span = step*2; step = 1
        cands = [(c0[0]+dx, c0[1]+dy) for dx in range(-span, span+1, step) for dy in range(-span, span+1, step)]
    return best[1], best[0]

def find_rings(ink, c, rmin, rmax, thr=0.18):
    co, _ = coherence(ink, c, rmax, 1440)
    n = narrow(co)
    pk = []
    for r in range(rmin, rmax-1):
        if n[r] >= thr and n[r] >= n[r-1] and n[r] >= n[r+1]:
            if pk and r-pk[-1][0] < 6:
                if n[r] > pk[-1][1]: pk[-1] = (r, n[r], co[r])
            else:
                pk.append((r, n[r], co[r]))
    return pk, co, n

def fit_circle_pts(pts):
    pts = np.asarray(pts, float)
    A = np.c_[2*pts[:, 0], 2*pts[:, 1], np.ones(len(pts))]
    b = (pts**2).sum(1)
    s = np.linalg.lstsq(A, b, rcond=None)[0]
    cx, cy = s[0], s[1]; r = np.sqrt(s[2]+cx**2+cy**2)
    return cx, cy, r

def strip_image(crop, c, rmax, nth=1500, rmin=0):
    """unwrapped strip: x = angle (cw from +x), y = radius (outer at bottom? no: outer at TOP like results26); ticks every 20 px"""
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    th = np.linspace(0, 2*np.pi, nth, endpoint=False)
    r = np.arange(rmin, rmax)
    X = c[0]+np.outer(r, np.cos(th)); Y = c[1]+np.outer(r, np.sin(th))
    P = cv2.remap(g, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderValue=255)
    P = P[::-1]                                   # outer edge at top
    # local contrast stretch
    P = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(4, 8)).apply(P)
    out = cv2.cvtColor(P, cv2.COLOR_GRAY2BGR)
    pad = np.full((out.shape[0], 46, 3), 255, np.uint8)
    for rr in range(((rmin+19)//20)*20, rmax, 20):
        y = rmax-1-rr
        col = (0, 0, 200) if rr % 100 == 0 else (160, 160, 160)
        cv2.line(out, (0, y), (out.shape[1]-1, y), col, 1 if rr % 100 else 1)
        cv2.putText(pad, str(rr), (2, y+4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, col, 1)
    return np.concatenate([pad, out], 1)

# ---- percentile-ridge method (preferred): ruled lines persist over most angles, text does not ----
def ridge_polar(gray, c, rmax, nth=720):
    th = np.linspace(0, 2*np.pi, nth, endpoint=False)
    r = np.arange(0, rmax)
    X = c[0]+np.outer(r, np.cos(th)); Y = c[1]+np.outer(r, np.sin(th))
    P = cv2.remap(gray, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderValue=255)
    return ndi.uniform_filter1d(P, 9, axis=0)-P

def ridge_profile(gray, c, rmax, q=65, nth=720):
    R = ridge_polar(gray, c, rmax, nth)
    return np.percentile(R, q, axis=1)

def centre_refine_ridge(gray, c0, rmin, rmax, span=30, step=5, q=65):
    best = (-1, c0)
    for it in range(3):
        for dx in range(-span, span+1, step):
            for dy in range(-span, span+1, step):
                c = (c0[0]+dx, c0[1]+dy)
                pr = ridge_profile(gray, c, rmax, q, 360)[rmin:rmax]
                s = float(np.sum(np.clip(pr-1.0, 0, None)**2))
                if s > best[0]: best = (s, c)
        c0 = best[1]; span = step; step = max(1, step//2 if step > 2 else 1)
    return best[1], best[0]

def peaks(prof, rmin, thr=3.0, sep=5):
    out = []
    for i in range(max(rmin, 1), len(prof)-1):
        if prof[i] > prof[i-1] and prof[i] >= prof[i+1] and prof[i] > thr:
            if out and i-out[-1][0] < sep:
                if prof[i] > out[-1][1]: out[-1] = (i, float(prof[i]))
            else: out.append((i, float(prof[i])))
    return out

# ---- DP ring scan: robust to faint dashed lines and small centre error ----
def dp_scan(gray, c, rlo, rhi, halfw, nth=1440, step=2, seed=0, ksm=5, cap=6.0, lam=2.0):
    """For window centres r0 in [rlo, rhi] (step px), best path (|dr|<=1 per angular step) of ridge score within r0 +- halfw.
    Returns r0 array, mean path score, null mean score (columns circularly shifted independently), and paths (r per theta)."""
    th = np.linspace(0, 2*np.pi, nth, endpoint=False)
    rr = np.arange(0, rhi+halfw+2)
    X = c[0]+np.outer(rr, np.cos(th)); Y = c[1]+np.outer(rr, np.sin(th))
    P = cv2.remap(gray, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderValue=255)
    Rg = np.clip(ndi.uniform_filter1d(P, 2*ksm+1, axis=0)-P, 0, cap)
    rng = np.random.default_rng(seed)
    Rn = np.empty_like(Rg)
    for j in range(nth): Rn[:, j] = np.roll(Rg[:, j], int(rng.integers(0, len(rr))))   # break radial coherence only
    r0s = np.arange(rlo, rhi+1, step)
    def run(M):
        W = 2*halfw+1
        idx = r0s[:, None]-halfw+np.arange(W)[None, :]               # (nwin, W)
        sc = np.zeros(len(r0s)); cur = M[idx, 0]; back = np.zeros((nth, len(r0s), W), np.int8)
        for j in range(1, nth):
            pad = np.pad(cur, ((0, 0), (1, 1)), constant_values=-1e9)
            cand = np.stack([pad[:, :-2], pad[:, 1:-1], pad[:, 2:]], 0)
            cand[0] -= lam; cand[2] -= lam
            b = cand.argmax(0); cur = cand.max(0)+M[idx, j]; back[j] = b.astype(np.int8)-1
        return cur, back, idx
    cur, back, idx = run(Rg)
    cn, _, _ = run(Rn)
    best = cur.max(1)/nth; nul = cn.max(1)/nth
    return r0s, best, nul, (cur, back, idx)

def dp_path(state, k):
    """Backtrack the best path for window index k. Returns radius (work px, abs) per theta bin."""
    cur, back, idx = state
    nth = back.shape[0]
    j = int(np.argmax(cur[k])); path = np.zeros(nth, int)
    for t in range(nth-1, -1, -1):
        path[t] = idx[k, j]
        j = j+int(back[t, k, j]) if t > 0 else j
        j = min(max(j, 0), idx.shape[1]-1)
    return path

def fit_path_circle(path, c, nth, trim=0.2, iters=4):
    th = np.linspace(0, 2*np.pi, nth, endpoint=False)
    pts = np.c_[c[0]+path*np.cos(th), c[1]+path*np.sin(th)]
    keep = np.ones(len(pts), bool)
    for _ in range(iters):
        cx, cy, r = fit_circle_pts(pts[keep])
        res = np.abs(np.hypot(pts[:, 0]-cx, pts[:, 1]-cy)-r)
        thr = np.quantile(res, 1-trim)
        keep = res <= thr
    return cx, cy, r, float(np.sqrt(np.mean(res[keep]**2)))
