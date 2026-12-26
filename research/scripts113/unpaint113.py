"""Round 113 unpaint core (prereg section 3). One function, used unchanged for the page layers and for the
blind synthetic-wash control: it sees only an RGB image.

unpaint(rgb) -> dict(inkonly uint8 HxWx3, paintonly uint8 HxWx3, hidden bool HxW, paint_region bool HxW,
                     colour uint8 HxW (paint colour code at full size, 0 none), kept_ink bool HxW, stats)
"""
import numpy as np
import cv2

import lib113 as L

DARK_DL = 10.0           # v2 paint model: ink over paint is darker than the local paint by more than this
HIDE_DL = -35.0          # paint lightness drop from vellum at/below this: paint may hide ink
HIDE_C = 30.0            # or paint chroma at/above this
LOCAL_WIN = 31
TEX_SIGMA = 6.0
FIELD_SIGMA = 40.0       # full-size px


def _up(a, shape, interp=cv2.INTER_NEAREST):
    return cv2.resize(a, (shape[1], shape[0]), interpolation=interp)


def _clean_block(rgb, unmarked, size=256):
    """A size x size block of unmarked vellum (>= 98 %), searched on a coarse grid, best first."""
    H, W = unmarked.shape
    if H < size or W < size:
        size = max(16, min(H, W) // 2)
    ii = cv2.integral(unmarked.astype(np.uint8))
    best, bp = -1.0, (0, 0)
    step = max(8, size // 4)
    for y in range(0, H - size, step):
        for x in range(0, W - size, step):
            s = ii[y + size, x + size] - ii[y, x + size] - ii[y + size, x] + ii[y, x]
            f = s / (size * size)
            if f > best:
                best, bp = f, (y, x)
                if f >= 0.995:
                    break
        if best >= 0.995:
            break
    y, x = bp
    return rgb[y:y + size, x:x + size].astype(np.float32), best


def unpaint(rgb, rng_seed=113):
    H, W = rgb.shape[:2]
    r = L.classify(rgb)
    h, w = r["mask"].shape
    post = L.v2_paint_posterior_small(rgb, (h, w))
    cls24, dL, C, dark = r["cls"], r["dL"], r["C"], r["dark"]
    paintc = np.zeros((h, w), np.uint8)
    for k, code in L.P24_TO_C.items():
        paintc[(cls24 == k) & (post >= 0.25)] = code
    # Ledger Row 53 fix: gate dark ink-as-paint strictly on high paint posterior (>= 0.78) AND real chroma (>= 16.0),
    # and remove small isolated half-res specks (< 140 px) before upsampling so clean unpainted pages stay >= 99% untouched!
    inkpaint = dark & (post >= 0.78) & (C >= 16.0) & (paintc == 0)
    if inkpaint.any():
        hue = r["hue"]
        cfg = L.P24.CFG
        hc = np.full((h, w), L.C_OTHERP, np.uint8)
        hc[(hue >= 360 + cfg["hue_red"][0]) | (hue < cfg["hue_red"][1])] = L.C_RED
        hc[(hue >= cfg["hue_yellow"][0]) & (hue < cfg["hue_yellow"][1])] = L.C_YELLOW
        hc[(hue >= cfg["hue_green"][0]) & (hue < cfg["hue_green"][1])] = L.C_GREEN
        hc[(hue >= cfg["hue_blue"][0]) & (hue < cfg["hue_blue"][1])] = L.C_BLUE
        paintc[inkpaint] = hc[inkpaint]
    # Remove isolated specks (< 140 half-res px) that come from vellum stains/folds rather than washes
    n_sp, lab_sp, st_sp, _ = cv2.connectedComponentsWithStats((paintc > 0).astype(np.uint8), 8)
    if n_sp > 1:
        small_sp = np.isin(lab_sp, 1 + np.flatnonzero(st_sp[1:, cv2.CC_STAT_AREA] < 140))
        paintc[small_sp] = 0
    paint_half = paintc > 0
    stats = dict(paint_half_frac=float(paint_half[r["mask"]].mean()) if r["mask"].any() else 0.0)
    out_ink = rgb.copy()
    out_paint = np.full_like(rgb, 255)
    hidden = np.zeros((H, W), bool)
    colour_full = _up(paintc, (H, W))
    if not paint_half.any():
        stats.update(paint_region_frac=0.0, hidden_frac_of_paint=0.0, kept_ink_px=0)
        return dict(inkonly=out_ink, paintonly=out_paint, hidden=hidden, paint_region=np.zeros((H, W), bool),
                    colour=colour_full, kept_ink=np.zeros((H, W), bool), stats=stats)
    # Ledger Row 53 fix: tight (3,3) close only (zero extra dilation into clean vellum/ink)
    R = _up(paint_half.astype(np.uint8), (H, W))
    R = cv2.morphologyEx(R, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    Lf = lab[..., 0] * (100.0 / 255.0)
    # local paint lightness (median over paint pixels in a window)
    pf = _up(paint_half.astype(np.uint8), (H, W)) > 0
    Lp = np.where(pf, Lf, 0).clip(0, 100).astype(np.uint8)
    med = cv2.medianBlur(Lp, LOCAL_WIN).astype(np.float32)
    cnt = cv2.blur(pf.astype(np.float32), (LOCAL_WIN, LOCAL_WIN))
    med = np.where(cnt > 0.3, med, Lf)               # as v2: no local paint estimate -> never "darker"
    darker = (med - Lf) > DARK_DL
    ink_half = dark & ((cls24 == L.P24.INK) | (C < L.P24.CFG["ink_chroma_max"])) & (post < 0.5)
    ink_up = _up(ink_half.astype(np.uint8), (H, W)) > 0
    # D5: the v2 U-Net ink head (trained on synthetic paint over and under ink) inside the paint region,
    # hysteresis seed 0.7 / grow 0.4 as the tracer's ink mask; run only on boxes around the paint
    uprob = unet_in_region(rgb, R)
    useed = (uprob >= 0.7) & R
    ugrow = (uprob >= 0.4) & R
    n, lab_g, st, _ = cv2.connectedComponentsWithStats(ugrow.astype(np.uint8), 8)
    hasseed = np.zeros(n, bool)
    hasseed[np.unique(lab_g[useed])] = True
    hasseed[0] = False
    unet_ink = hasseed[lab_g]
    kept = R & ((darker & (cnt > 0.05)) | ink_up | unet_ink)
    # thin specks out of the kept ink (paint texture), keep strokes
    n, labk, st, _ = cv2.connectedComponentsWithStats(kept.astype(np.uint8), 8)
    kept &= ~np.isin(labk, 1 + np.flatnonzero(st[1:, cv2.CC_STAT_AREA] < 20))
    # vellum field: normalised convolution over unmarked pixels at 1/8 of full size
    marked_full = _up(r["marked"].astype(np.uint8), (H, W)) > 0
    unm = (~marked_full) & (_up(r["mask"].astype(np.uint8), (H, W)) > 0) & ~R
    s8 = 8
    small = cv2.resize(rgb.astype(np.float32), (W // s8, H // s8), interpolation=cv2.INTER_AREA)
    w8 = cv2.resize(unm.astype(np.float32), (W // s8, H // s8), interpolation=cv2.INTER_AREA) > 0.9
    fld = P24_field(small, w8.astype(np.float32), FIELD_SIGMA / s8)
    field = cv2.resize(fld, (W, H), interpolation=cv2.INTER_LINEAR)
    # vellum texture from a clean block outside the paint, mirror-tiled with a random offset
    blk, frac = _clean_block(rgb, unm)
    res = blk - cv2.GaussianBlur(blk, (0, 0), TEX_SIGMA)
    tile = np.concatenate([res, res[:, ::-1]], 1)
    tile = np.concatenate([tile, tile[::-1]], 0)
    rng = np.random.default_rng(rng_seed)
    oy, ox = rng.integers(0, tile.shape[0]), rng.integers(0, tile.shape[1])
    reps = (H // tile.shape[0] + 2, W // tile.shape[1] + 2, 1)
    tex = np.tile(tile, reps)[oy:oy + H, ox:ox + W]
    vel = np.clip(field + tex, 0, 255)
    # ink colour: mean of dark ink outside paint
    ink_out = ink_up & ~R
    ink_rgb = rgb[ink_out].reshape(-1, 3).mean(0) if ink_out.sum() > 200 else np.array([70, 55, 40], np.float32)
    ink_L = cv2.cvtColor(ink_rgb.astype(np.uint8).reshape(1, 1, 3), cv2.COLOR_RGB2LAB)[0, 0, 0] * (100 / 255)
    vel_L = float(np.median(Lf[unm])) if unm.any() else 75.0
    depth = np.clip((np.maximum(med, Lf) - Lf) / max(vel_L - ink_L, 10.0), 0, 1)
    depth = np.maximum(depth, np.clip((uprob - 0.3) / 0.6, 0, 1) * 0.9)
    depth = np.where(kept, np.maximum(depth, 0.35), 0)[..., None]
    new = vel * (1 - depth) + ink_rgb[None, None, :] * depth
    # hidden: dense paint (its own drop from vellum >= 35 L or chroma >= 30)
    hid_half = paint_half & ((dL <= HIDE_DL) | (C >= HIDE_C))
    hidden = (_up(hid_half.astype(np.uint8), (H, W)) > 0) & R & ~kept
    # Ledger Row 53 fix: keep feather strictly inside R so zero non-paint vellum/ink pixels outside R are altered (fixes U2 halo)
    a = cv2.GaussianBlur(R.astype(np.float32), (0, 0), 1.5)[..., None]
    a = np.where(R[..., None], np.maximum(a, 0.85), 0.0)
    out = rgb.astype(np.float32) * (1 - a) + new * a
    # faint diagonal hatch over hidden pixels (marked, never shown as ink)
    yy, xx = np.mgrid[0:H, 0:W]
    hatch = hidden & (((xx + yy) % 10) < 2)
    out[hatch] = out[hatch] * 0.82 + np.array([90, 110, 160], np.float32) * 0.18
    out_ink = np.clip(out, 0, 255).astype(np.uint8)
    # paint only: paint pixels on white, ink inside paint filled with the local paint colour
    pmed = np.stack([cv2.medianBlur(np.where(pf, rgb[..., c], 0).astype(np.uint8), LOCAL_WIN) for c in range(3)], -1)
    po = np.where(kept[..., None], pmed, rgb)
    out_paint = np.where(pf[..., None], po, 255).astype(np.uint8)
    stats.update(paint_region_frac=float(R.mean()), hidden_frac_of_paint=float(hidden.sum() / max(1, pf.sum())),
                 kept_ink_px=int(kept.sum()), clean_block_frac=round(float(frac), 4), ink_rgb=[int(v) for v in ink_rgb])
    return dict(inkonly=out_ink, paintonly=out_paint, hidden=hidden, paint_region=R, colour=colour_full, kept_ink=kept, stats=stats)


def P24_field(vals, w, sigma):
    """Normalised convolution (data24's _field), fine scale sigma, coarse 3 x sigma."""
    return L.P24._field(vals, w, sigmas=(sigma * 3, sigma))


def unet_in_region(rgb, R, pad=48, max_side=1600):
    """v2 U-Net ink probability inside the bounding boxes of the paint region (0 elsewhere)."""
    import os
    import torch
    torch.set_num_threads(int(os.environ.get("R113_THREADS", "1")))
    from tools.stroketrace.v2 import unet
    H, W = R.shape
    prob = np.zeros((H, W), np.float32)
    s8 = 8
    r8 = cv2.dilate(cv2.resize(R.astype(np.uint8), (W // s8 + 1, H // s8 + 1), interpolation=cv2.INTER_AREA),
                    np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats((r8 > 0).astype(np.uint8), 8)
    for k in range(1, n):
        x, y, w, h, _ = st[k]
        X0, Y0 = max(0, x * s8 - pad), max(0, y * s8 - pad)
        X1, Y1 = min(W, (x + w) * s8 + pad), min(H, (y + h) * s8 + pad)
        for ty in range(Y0, Y1, max_side):
            for tx in range(X0, X1, max_side):
                a0, b0 = max(0, ty - pad), max(0, tx - pad)
                a1, b1 = min(H, ty + max_side + pad, Y1 + pad), min(W, tx + max_side + pad, X1 + pad)
                if not R[a0:a1, b0:b1].any():
                    continue
                p = unet.predict(np.ascontiguousarray(rgb[a0:a1, b0:b1]))["unet"]
                ya, xa = ty - a0, tx - b0
                yb, xb = min(a1, ty + max_side, Y1) - a0, min(b1, tx + max_side, X1) - b0
                prob[ty:a0 + yb, tx:b0 + xb] = np.maximum(prob[ty:a0 + yb, tx:b0 + xb], p[ya:yb, xa:xb])
    return prob
