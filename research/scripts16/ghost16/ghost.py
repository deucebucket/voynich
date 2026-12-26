"""Ghost statistics for a registered (host, mirrored partner) pair.

Fine scale  : host fine darkness outside the host's own strong ink, regressed on the partner's
              blurred fine darkness.  alpha_fine = share of the partner's stroke darkness that
              appears on the host; r_fine = correlation.
Coarse scale: same for the broad (paint / stain) darkness.
Per line    : coverage  = share of the line band (own ink excluded) lying under partner ink
              excess    = mean host darkness under partner ink minus mean elsewhere in the band
              density   = coverage * excess   (mean ghost darkness per band pixel)
Ink overlap : share of the host's STRONG ink lying on partner ink, against a null of the partner
              slid sideways along the rows (tests "a retoucher traced ghosts").
"""
import numpy as np
import cv2
from . import config as C
from .register import warp


def _corr(a, s):
    a = a - a.mean()
    s = s - s.mean()
    vs = float((s * s).mean())
    va = float((a * a).mean())
    cov = float((a * s).mean())
    if vs <= 0 or va <= 0:
        return 0.0, 0.0
    return cov / np.sqrt(va * vs), cov / vs


def warped_partner(Pa, Pbf, M):
    shape = Pa["mask"].shape
    return {
        "s_fine": cv2.GaussianBlur(warp(Pbf["d_fine"], M, shape), (0, 0), C.PARTNER_BLUR),
        "s_coarse": warp(Pbf["d_coarse"], M, shape),
        "mask": warp(Pbf["mask"], M, shape, nearest=True),
        "ink": warp(Pbf["ink"], M, shape, nearest=True),
    }


def own_ink_halo(Pa):
    k = np.ones((2 * C.INK_DILATE + 1,) * 2, np.uint8)
    return cv2.dilate(Pa["ink"].astype(np.uint8), k).astype(bool)


def pair_stats(Pa, W):
    """Page-level ghost statistics.  W = warped_partner(...)."""
    V = Pa["mask"] & W["mask"] & ~own_ink_halo(Pa)
    out = {"n_valid": int(V.sum())}
    if out["n_valid"] < 5000:
        return dict(out, r_fine=0.0, alpha_fine=0.0, r_coarse=0.0, alpha_coarse=0.0,
                    partner_ink_cover=0.0, excess_fine=0.0)
    a, s = Pa["d_fine"][V], W["s_fine"][V]
    out["r_fine"], out["alpha_fine"] = _corr(a, s)
    under = s > C.T_INK * 0.6
    out["partner_ink_cover"] = float(under.mean())
    out["excess_fine"] = float(a[under].mean() - a[~under].mean()) if under.any() and (~under).any() else 0.0
    Vc = (Pa["mask"] & W["mask"])[::4, ::4]
    ac, sc = Pa["d_coarse"][::4, ::4][Vc], W["s_coarse"][::4, ::4][Vc]
    out["r_coarse"], out["alpha_coarse"] = _corr(ac, sc)
    return out


def line_stats(Pa, W, line_map, n_lines, alpha_fine=0.0, alpha_coarse=0.0):
    """Per-line ghost measures.  line_map: int32 image, -1 = no line, else 0-based line number."""
    V = Pa["mask"] & W["mask"] & ~own_ink_halo(Pa) & (line_map >= 0)
    lm = line_map[V]
    a, s = Pa["d_fine"][V], W["s_fine"][V]
    sc = np.clip(W["s_coarse"][V], 0, 1)
    under = s > C.T_INK * 0.6
    n = np.bincount(lm, minlength=n_lines).astype(float)
    nu = np.bincount(lm, weights=under, minlength=n_lines)
    su = np.bincount(lm, weights=a * under, minlength=n_lines)
    so = np.bincount(lm, weights=a * ~under, minlength=n_lines)
    ms = np.bincount(lm, weights=s, minlength=n_lines)
    mc = np.bincount(lm, weights=sc, minlength=n_lines)
    rows = []
    for i in range(n_lines):
        if n[i] < 200:
            rows.append(None)
            continue
        cov = nu[i] / n[i]
        ex = (su[i] / nu[i] - so[i] / (n[i] - nu[i])) if 20 <= nu[i] < n[i] - 20 else 0.0
        rows.append({"n": int(n[i]), "coverage": float(cov), "excess": float(ex),
                     "density": float(cov * ex),
                     "pred_fine": float(alpha_fine * ms[i] / n[i]),
                     "pred_coarse": float(alpha_coarse * mc[i] / n[i])})
    return rows


def ink_overlap(Pa, W, n_shifts=40, rng=None):
    """Share of host strong ink on partner ink vs partner slid along x (rows kept)."""
    rng = rng or np.random.default_rng(C.SEED)
    strong = Pa["d_fine"] > 2 * C.T_INK          # pen-strength ink only: show-through never gets this dark
    host = strong & W["mask"]
    nh = int(host.sum())
    if nh < 500:
        return {"n_host_ink": nh, "overlap": 0.0, "null_mean": 0.0, "null_sd": 0.0, "z": 0.0, "ratio": 1.0}
    pk = cv2.dilate(W["ink"].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    obs = float((host & pk).sum() / nh)
    null = []
    for _ in range(n_shifts):
        dx = int(rng.integers(15, 150)) * (1 if rng.random() < 0.5 else -1)
        sh = np.roll(pk, dx, axis=1)
        mk = np.roll(W["mask"], dx, axis=1)
        h = strong & W["mask"] & mk
        null.append(float((h & sh).sum() / max(1, h.sum())))
    mu, sd = float(np.mean(null)), float(np.std(null) + 1e-9)
    return {"n_host_ink": nh, "overlap": obs, "null_mean": mu, "null_sd": sd,
            "z": (obs - mu) / sd, "ratio": obs / mu if mu > 0 else 1.0}
