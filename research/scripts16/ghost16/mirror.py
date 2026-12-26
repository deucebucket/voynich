"""Issue #84 (mirror-master hypothesis) measurements on the text ink.

shading axis  : stroke width as a function of stroke direction, w(theta) = a + b cos(2(theta - theta_thick)).
                Angles are in the usual maths sense (0 = horizontal, 90 = vertical, 45 = '/', 135 = '\\').
                Mirroring a page left-right sends theta_thick to 180 - theta_thick.
taper         : along near-horizontal strokes, does the stroke get thinner / lighter to the right?
margins       : raggedness (MAD about a straight line) of the left and of the right ends of the text lines.
"""
import numpy as np
import cv2
from . import config as C, lines as Ln


def text_ink_fullres(gray, P):
    """Full-resolution ink darkness restricted to the text-like regions found at working resolution."""
    g = cv2.GaussianBlur(gray, (0, 0), 0.8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))
    bg = np.maximum(cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, k), (0, 0), 6), 1.0)
    d = np.clip((bg - g) / bg, 0, 1)
    t = Ln.textish(P["ink"], P["mask"]).astype(np.uint8)
    t = cv2.dilate(t, np.ones((5, 5), np.uint8))
    t = cv2.resize(t, (gray.shape[1], gray.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)
    return d, (d > 0.20) & t


def ridge_samples(d, ink):
    """One sample per stroke-centre pixel: direction (deg, maths sense), width (px), darkness, x, component id."""
    dt = cv2.distanceTransform(ink.astype(np.uint8), cv2.DIST_L2, 5)
    ridge = ink & (dt >= cv2.dilate(dt, np.ones((3, 3), np.uint8)) - 1e-6) & (dt >= 1.5)
    s = cv2.GaussianBlur(d, (0, 0), 1.5)
    gx, gy = cv2.Sobel(s, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(s, cv2.CV_32F, 0, 1, ksize=3)
    jxx, jyy, jxy = (cv2.GaussianBlur(x, (0, 0), 3) for x in (gx * gx, gy * gy, gx * gy))
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-9)
    grad_dir = 0.5 * np.arctan2(2 * jxy, jxx - jyy)            # dominant gradient direction, image coords
    stroke_img = grad_dir + np.pi / 2                          # stroke runs across the gradient
    theta = np.rad2deg(-stroke_img) % 180.0                    # flip y -> maths convention
    n, lab = cv2.connectedComponents(ink.astype(np.uint8), connectivity=8)
    sel = ridge & (coh > 0.5)
    ys, xs = np.nonzero(sel)
    return {"theta": theta[sel], "w": 2 * dt[sel], "dark": d[sel], "x": xs.astype(np.float32),
            "comp": lab[sel]}


def fit_axis(theta, w):
    t = np.deg2rad(2 * theta)
    X = np.c_[np.ones(len(t)), np.cos(t), np.sin(t)]
    b, *_ = np.linalg.lstsq(X, w, rcond=None)
    return float(np.rad2deg(0.5 * np.arctan2(b[2], b[1])) % 180), float(np.hypot(b[1], b[2])), float(b[0])


def shading_axis(S, n_boot=200, seed=C.SEED):
    """theta_thick with a component-level bootstrap (circular sd on the doubled angle)."""
    if len(S["theta"]) < 300:
        return None
    th, amp, base = fit_axis(S["theta"], S["w"])
    rng = np.random.default_rng(seed)
    ids, inv = np.unique(S["comp"], return_inverse=True)
    order = np.argsort(inv, kind="stable")
    bounds = np.r_[0, np.cumsum(np.bincount(inv))]
    boots = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(ids), len(ids))
        idx = np.concatenate([order[bounds[i]:bounds[i + 1]] for i in pick])
        boots.append(fit_axis(S["theta"][idx], S["w"][idx])[0])
    z = np.exp(2j * np.deg2rad(np.array(boots)))
    R = abs(z.mean())
    return {"theta_thick": th, "amplitude_px": amp, "mean_width_px": base, "relative_amplitude": amp / base,
            "boot_sd_deg": float(np.rad2deg(np.sqrt(-2 * np.log(max(R, 1e-9))) / 2)), "n_samples": int(len(S["w"])),
            "n_components": int(len(ids))}


def taper(S):
    """Near-horizontal strokes: per component, slope of width and of darkness against x (per px, relative)."""
    hz = (S["theta"] < 25) | (S["theta"] > 155)
    comp, x, w, dk = S["comp"][hz], S["x"][hz], S["w"][hz], S["dark"][hz]
    o = np.argsort(comp, kind="stable")
    comp, x, w, dk = comp[o], x[o], w[o], dk[o]
    ids, start, cnt = np.unique(comp, return_index=True, return_counts=True)
    sw, sd = [], []
    for s, c in zip(start, cnt):
        if c < 10:
            continue
        xx = x[s:s + c]
        if xx.max() - xx.min() < 12:
            continue
        xc = xx - xx.mean()
        den = float((xc * xc).sum())
        sw.append(float((xc * w[s:s + c]).sum() / den / w[s:s + c].mean()))
        sd.append(float((xc * dk[s:s + c]).sum() / den / dk[s:s + c].mean()))
    if len(sw) < 30:
        return None
    sw, sd = np.array(sw), np.array(sd)
    se = lambda v: float(v.std(ddof=1) / np.sqrt(len(v)))
    return {"n_strokes": int(len(sw)), "width_slope_mean": float(sw.mean()), "width_slope_se": se(sw),
            "share_thinner_to_right": float((sw < 0).mean()),
            "dark_slope_mean": float(sd.mean()), "dark_slope_se": se(sd),
            "share_lighter_to_right": float((sd < 0).mean())}


def margins(det, spans):
    """Raggedness of the left and right line ends: MAD about a straight (skew-tolerant) line, px at working res."""
    ok = [(c, s) for c, s in zip(det["centers"], spans) if s is not None]
    if len(ok) < 6:
        return None
    y = np.array([c for c, _ in ok])
    L = np.array([s[0] for _, s in ok])
    Rr = np.array([s[1] for _, s in ok])

    def rag(e, side):
        # the straight edge is the envelope: fit through the outermost half of the lines
        keep = e <= np.median(e) if side == "L" else e >= np.median(e)
        cf = np.polyfit(y[keep], e[keep], 1) if keep.sum() >= 3 else [0, np.median(e)]
        res = e - np.polyval(cf, y)
        return float(np.median(np.abs(res))), float(np.mean(np.abs(res) > 0.15 * (np.median(Rr) - np.median(L))))
    ml, il = rag(L, "L")
    mr, ir = rag(Rr, "R")
    return {"n_lines": len(ok), "mad_left_px": ml, "mad_right_px": mr,
            "log_ratio_right_over_left": float(np.log((mr + 1.0) / (ml + 1.0))),
            "share_lines_short_at_left": il, "share_lines_short_at_right": ir}
