"""Register the MIRRORED partner page onto a host page.

All transforms are 3x3 matrices mapping left-right-flipped partner pixel coordinates to host
pixel coordinates.  Steps: (1) page-mask centroid init, (2) global translation by masked FFT
cross-correlation of band-passed darkness at 1/2 of working resolution, (3) +-3 px touch-up at working resolution.
The same procedure is applied to decoy (wrong-leaf) partners, so any bias of the search
(e.g. locking onto the line pitch) is present in the null too.
"""
import numpy as np
import cv2
from . import config as C


def flip(P):
    """Mirror a prepped page left-right (what you would see through the leaf / in an offset)."""
    return {k: np.ascontiguousarray(v[:, ::-1]) for k, v in P.items()}


def warp(x, M, shape, nearest=False):
    flag = cv2.INTER_NEAREST if nearest else cv2.INTER_LINEAR
    src = x.astype(np.uint8) if x.dtype == bool else x
    out = cv2.warpAffine(src, M[:2].astype(np.float64), (shape[1], shape[0]), flags=flag,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return out.astype(bool) if x.dtype == bool else out


def translation(tx, ty):
    M = np.eye(3)
    M[0, 2], M[1, 2] = tx, ty
    return M


def host_signal(P):
    """Host darkness with its own strong ink removed (what a ghost would have to live in)."""
    k = np.ones((2 * C.INK_DILATE + 1,) * 2, np.uint8)
    own = cv2.dilate(P["ink"].astype(np.uint8), k).astype(bool)
    x = P["d_fine"] + np.clip(P["d_coarse"], -0.2, 1) - cv2.GaussianBlur(
        np.clip(P["d_coarse"], -0.2, 1), (0, 0), 20)
    v = P["mask"] & ~own
    return np.where(v, x, 0).astype(np.float32), v


def partner_signal(P):
    x = P["d_fine"] + np.clip(P["d_coarse"], -0.2, 1) - cv2.GaussianBlur(
        np.clip(P["d_coarse"], -0.2, 1), (0, 0), 20)
    x = cv2.GaussianBlur(x, (0, 0), C.PARTNER_BLUR)
    return np.where(P["mask"], x, 0).astype(np.float32), P["mask"]


def xcorr_peak(a, va, s, vs, max_dy, max_dx):
    """Best integer shift d=(dy,dx) such that a(x) ~ s(x-d); returns (dy, dx, peak, psr)."""
    H = max(a.shape[0], s.shape[0]) + max_dy
    W = max(a.shape[1], s.shape[1]) + max_dx
    H, W = cv2.getOptimalDFTSize(H), cv2.getOptimalDFTSize(W)
    na, ns = max(1, va.sum()), max(1, vs.sum())
    a0 = np.where(va, a - a[va].mean() if na > 1 else 0, 0)
    s0 = np.where(vs, s - s[vs].mean() if ns > 1 else 0, 0)
    f = lambda x: np.fft.rfft2(x, (H, W))
    num = np.fft.irfft2(f(a0) * np.conj(f(s0)), (H, W))
    den = np.fft.irfft2(f(va.astype(np.float32)) * np.conj(f(vs.astype(np.float32))), (H, W))
    c = num / np.maximum(den, 0.3 * den.max())
    ys = np.r_[0:max_dy + 1, H - max_dy:H]
    xs = np.r_[0:max_dx + 1, W - max_dx:W]
    win = c[np.ix_(ys, xs)]
    i, j = np.unravel_index(np.argmax(win), win.shape)
    med = np.median(win)
    mad = np.median(np.abs(win - med)) * 1.4826 + 1e-12
    dy = ys[i] if ys[i] <= max_dy else ys[i] - H
    dx = xs[j] if xs[j] <= max_dx else xs[j] - W
    return int(dy), int(dx), float(win[i, j]), float((win[i, j] - med) / mad)


def mask_init(Pa, Pbf):
    """Translation that puts the flipped partner's page centroid on the host's."""
    ya, xa = np.nonzero(Pa["mask"][::8, ::8])
    yb, xb = np.nonzero(Pbf["mask"][::8, ::8])
    return translation(8 * (xa.mean() - xb.mean()), 8 * (ya.mean() - yb.mean()))


def register(Pa, Pbf, M0=None, win=C.SEARCH_WIN, sig_a=None, sig_b=None):
    """Pbf must already be flipped.  Returns (M, info).  Translation only: block-wise affine
    refinement was tried and dropped (block peaks were noise at real ghost contrast; true leaf
    pairs showed no systematic rotation beyond about +-4 px across the page)."""
    shape = Pa["mask"].shape
    M = mask_init(Pa, Pbf) if M0 is None else M0.copy()
    a, va = sig_a if sig_a is not None else host_signal(Pa)
    s, vs = sig_b if sig_b is not None else partner_signal(Pbf)
    r = lambda x: np.ascontiguousarray(x[::2, ::2])
    # pass 1: wide search at half of working resolution
    sw, vsw = warp(s, M, shape), warp(vs, M, shape, nearest=True)
    dy, dx, pk, psr = xcorr_peak(r(cv2.blur(a, (2, 2))), r(va), r(cv2.blur(sw, (2, 2))), r(vsw),
                                 int(win[0] * shape[0] / 2), int(win[1] * shape[1] / 2))
    M = translation(2 * dx, 2 * dy) @ M
    # pass 2: +-3 px at working resolution on the central part of the page
    sw, vsw = warp(s, M, shape), warp(vs, M, shape, nearest=True)
    cy, cx = slice(shape[0] // 8, 7 * shape[0] // 8), slice(shape[1] // 8, 7 * shape[1] // 8)
    dy2, dx2, _, _ = xcorr_peak(a[cy, cx], va[cy, cx], sw[cy, cx], vsw[cy, cx], 3, 3)
    M = translation(dx2, dy2) @ M
    return M, {"shift": [2 * dx + dx2, 2 * dy + dy2], "psr": psr, "M": M[:2].tolist()}
