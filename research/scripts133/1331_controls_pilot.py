#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 133 Step 1: Blind Controls Pilot for Gallows as Additive Strokes (#296).

Tests:
  - PC-CISTERCIAN: synthetic medieval Cistercian additive pairs (A1+S, A2+S) with handwriting jitter
  - PC-VOY-ADD: real non-gallows Voynich glyphs with a common added stroke S
  - NC-RAND-PAIRS: 100 random non-gallows Voynich quads with L(A1)<L(B1) and L(A2)<L(B2)
Does NOT inspect real Voynich gallows (k, t, f, p).
Writes results133/controls_pilot133.json.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import json
import math
import pathlib
import pickle
import sys
import time
import cv2
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results133"
RES.mkdir(parents=True, exist_ok=True)
T0 = time.time()

sys.path.insert(0, str(WT / "scripts130"))
import common130 as C130  # noqa: E402

GRID = 192
R_SUB = 4      # pixels (~0.08 * XH at native XH=48 px): base ink tolerance
R_DIL = 3      # pixels (~0.06 * XH): dilation radius for difference-image IoU


def to_grid(mask, grid=GRID, scale_px=None):
    """Place binary mask onto a centered `grid x grid` canvas at a FIXED common scale (no per-glyph rescaling!).
    If scale_px is provided, scales the full source canvas so its height maps to `scale_px` (preserving true relative size!).
    """
    m = (mask > 0).astype(np.uint8)
    if scale_px is not None:
        h, w = m.shape
        z = scale_px / float(max(h, w))
        nh, nw = max(1, int(round(h * z))), max(1, int(round(w * z)))
        m = (cv2.resize(m * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 90).astype(np.uint8)
    ys, xs = np.nonzero(m)
    out = np.zeros((grid, grid), dtype=bool)
    if len(ys) == 0:
        return out
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    sub = m[y0:y1 + 1, x0:x1 + 1] > 0
    sh, sw = sub.shape
    # Center ink bbox on grid (clipping only if > grid)
    if sh > grid - 8 or sw > grid - 8:
        z = (grid - 8) / float(max(sh, sw))
        sub = cv2.resize(sub.astype(np.uint8) * 255, (max(1, int(round(sw * z))), max(1, int(round(sh * z)))),
                         interpolation=cv2.INTER_AREA) > 90
        sh, sw = sub.shape
    cy = (grid - sh) // 2
    cx = (grid - sw) // 2
    out[cy:cy + sh, cx:cx + sw] = sub
    return out


def skel_and_dt(mask):
    sk = C130.zhang_suen_thin(mask)
    if not sk.any():
        sk = mask.copy()
    dt = cv2.distanceTransform(1 - sk.astype(np.uint8), cv2.DIST_L2, 3).astype(np.float32)
    return sk, dt


def shift_bool(arr, dy, dx):
    H, W = arr.shape
    out = np.zeros((H, W), dtype=bool)
    y0_d = max(0, dy); y1_d = min(H, H + dy)
    x0_d = max(0, dx); x1_d = min(W, W + dx)
    if y1_d > y0_d and x1_d > x0_d:
        out[y0_d:y1_d, x0_d:x1_d] = arr[y0_d - dy:y1_d - dy, x0_d - dx:x1_d - dx]
    return out


def register_sub_and_diff(mask_a, mask_b, r_sub=R_SUB):
    """Register base glyph A onto extended glyph B by maximizing Gaussian-weighted skeleton containment
    of A inside B over translations (dx, dy). Returns containment, shift, and residual added-stroke skeleton D(B - A)."""
    sk_a, _ = skel_and_dt(mask_a)
    sk_b, dt_b = skel_and_dt(mask_b)
    if not sk_a.any() or not sk_b.any():
        return {"contain": 0.0, "shift": (0, 0), "diff_sk": np.zeros_like(sk_b), "len_a": 0, "len_b": 0, "len_diff": 0}

    # Gaussian score map of B: high where sk_b is close
    score_b = np.exp(-(dt_b ** 2) / (2.0 * 3.5 ** 2)).astype(np.float32)
    # Crop tight sk_a for fast cv2.matchTemplate
    ys, xs = np.nonzero(sk_a)
    ay0, ay1, ax0, ax1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    tmpl = sk_a[ay0:ay1 + 1, ax0:ax1 + 1].astype(np.float32)
    if tmpl.shape[0] <= GRID and tmpl.shape[1] <= GRID:
        cc = cv2.matchTemplate(score_b, tmpl, cv2.TM_CCORR)
        iy, ix = np.unravel_index(int(np.argmax(cc)), cc.shape)
        dy = int(iy - ay0)
        dx = int(ix - ax0)
    else:
        dy, dx = 0, 0

    sk_a_s = shift_bool(sk_a, dy, dx)
    pts_a = np.argwhere(sk_a_s)
    contain = float((dt_b[pts_a[:, 0], pts_a[:, 1]] <= r_sub).mean()) if len(pts_a) else 0.0

    # Residual added-stroke skeleton: pixels of sk_b farther than r_sub from shifted sk_a
    dt_a_s = cv2.distanceTransform(1 - sk_a_s.astype(np.uint8), cv2.DIST_L2, 3).astype(np.float32)
    diff_sk = sk_b & (dt_a_s > r_sub)
    # Remove tiny isolated dust (< 4 px components) from diff_sk
    n_cc, lab, st, _ = cv2.connectedComponentsWithStats(diff_sk.astype(np.uint8), 8)
    clean_diff = np.zeros_like(diff_sk)
    for i in range(1, n_cc):
        if st[i, cv2.CC_STAT_AREA] >= 4:
            clean_diff |= (lab == i)
    if not clean_diff.any() and diff_sk.any():
        clean_diff = diff_sk

    return {
        "contain": contain,
        "shift": (dy, dx),
        "diff_sk": clean_diff,
        "len_a": int(sk_a.sum()),
        "len_b": int(sk_b.sum()),
        "len_diff": int(clean_diff.sum()),
        "area_a": int(mask_a.sum()),
        "area_b": int(mask_b.sum()),
    }


def register_diff_iou(diff1, diff2, r_dil=R_DIL):
    """Register two residual difference skeletons diff1 and diff2 over translations (dx, dy)
    maximizing dilated-mask IoU. Returns best (iou, soft_skel_f1, ori_cos, shift)."""
    if diff1.sum() < 4 or diff2.sum() < 4:
        return {"iou": 0.0, "soft_f1": 0.0, "ori_cos": 0.0, "shift": (0, 0)}
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_dil + 1, 2 * r_dil + 1))
    d1 = cv2.dilate(diff1.astype(np.uint8), k) > 0
    d2 = cv2.dilate(diff2.astype(np.uint8), k) > 0

    # Fast translation search using matchTemplate on dilated binary masks (intersection maximization!)
    ys, xs = np.nonzero(d1)
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    t1 = d1[y0:y1 + 1, x0:x1 + 1].astype(np.float32)
    pad = 24
    d2_pad = np.pad(d2.astype(np.float32), ((pad, pad), (pad, pad)), mode="constant")
    cc = cv2.matchTemplate(d2_pad, t1, cv2.TM_CCORR)
    iy, ix = np.unravel_index(int(np.argmax(cc)), cc.shape)
    dy = int((iy - pad) - y0)
    dx = int((ix - pad) - x0)

    d1_s = shift_bool(d1, dy, dx)
    sk1_s = shift_bool(diff1, dy, dx)
    inter = float((d1_s & d2).sum())
    union = float((d1_s | d2).sum())
    iou = inter / max(1.0, union)

    # Soft skeleton F1
    hit1 = float((sk1_s & d2).sum()) / max(1, int(sk1_s.sum()))
    hit2 = float((diff2 & d1_s).sum()) / max(1, int(diff2.sum()))
    soft_f1 = 2.0 * hit1 * hit2 / max(1e-8, hit1 + hit2)

    # Orientation cosine on aligned skeletons
    o1 = C130.compute_ori_field(sk1_s)
    o2 = C130.compute_ori_field(diff2)
    ori_cos = float(np.sum(o1 * o2) / (np.linalg.norm(o1) * np.linalg.norm(o2) + 1e-8))
    return {"iou": float(iou), "soft_f1": float(soft_f1), "ori_cos": float(ori_cos), "shift": (dy, dx)}


def draw_cistercian(digit_tens, digit_units, rng, jitter=1.5):
    """Draw a medieval Cistercian numeral on 192x192 canvas (matching native XH~48 px scale)
    with realistic handwriting jitter and pen thickness."""
    img = np.zeros((GRID, GRID), dtype=np.uint8)
    cx = GRID // 2 + int(round(rng.normal(0, jitter)))
    yt = 36 + int(round(rng.normal(0, jitter)))
    yb = 156 + int(round(rng.normal(0, jitter)))
    pen = int(rng.choice([4, 5]))
    w = 38
    h = 38
    # Vertical stave
    cv2.line(img, (cx, yt), (cx, yb), 1, thickness=pen)

    def add_quadrant(d, side):
        # side = +1 (right/units), -1 (left/tens)
        sx = lambda dx: cx + side * int(round(dx + rng.normal(0, jitter)))
        sy = lambda dy: yt + int(round(dy + rng.normal(0, jitter)))
        if d == 1:
            cv2.line(img, (cx, sy(0)), (sx(w), sy(0)), 1, thickness=pen)
        elif d == 2:
            cv2.line(img, (cx, sy(h)), (sx(w), sy(h)), 1, thickness=pen)
        elif d == 3:
            cv2.line(img, (cx, sy(0)), (sx(w), sy(h)), 1, thickness=pen)
        elif d == 4:
            cv2.line(img, (cx, sy(h)), (sx(w), sy(0)), 1, thickness=pen)
        elif d == 5:
            cv2.line(img, (cx, sy(0)), (sx(w), sy(0)), 1, thickness=pen)
            cv2.line(img, (cx, sy(h)), (sx(w), sy(0)), 1, thickness=pen)
        elif d == 6:
            cv2.line(img, (sx(w), sy(0)), (sx(w), sy(h)), 1, thickness=pen)
        elif d == 7:
            cv2.line(img, (cx, sy(0)), (sx(w), sy(0)), 1, thickness=pen)
            cv2.line(img, (sx(w), sy(0)), (sx(w), sy(h)), 1, thickness=pen)
        elif d == 8:
            cv2.line(img, (cx, sy(h)), (sx(w), sy(h)), 1, thickness=pen)
            cv2.line(img, (sx(w), sy(0)), (sx(w), sy(h)), 1, thickness=pen)
        elif d == 9:
            cv2.line(img, (cx, sy(0)), (sx(w), sy(0)), 1, thickness=pen)
            cv2.line(img, (cx, sy(h)), (sx(w), sy(h)), 1, thickness=pen)
            cv2.line(img, (sx(w), sy(0)), (sx(w), sy(h)), 1, thickness=pen)

    if digit_units:
        add_quadrant(digit_units, +1)
    if digit_tens:
        add_quadrant(digit_tens, -1)
    return img > 0


def registered_median(masks, grid=GRID, scale_px=None):
    """Build a fixed-scale registered pixel median prototype from a list of binary crops using exact matchTemplate."""
    gs = [to_grid(m, grid=grid, scale_px=scale_px) for m in masks]
    if len(gs) == 1:
        return gs[0]
    ref = cv2.GaussianBlur(gs[0].astype(np.float32), (0, 0), 2.5)
    pad = 24
    ref_pad = np.pad(ref, ((pad, pad), (pad, pad)), mode="constant")
    aligned = [gs[0]]
    for g in gs[1:]:
        b = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 2.5)
        ys, xs = np.nonzero(g)
        if not len(ys):
            continue
        y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
        tmpl = b[y0:y1 + 1, x0:x1 + 1]
        cc = cv2.matchTemplate(ref_pad, tmpl, cv2.TM_CCORR)
        iy, ix = np.unravel_index(int(np.argmax(cc)), cc.shape)
        dy = int((iy - pad) - y0)
        dx = int((ix - pad) - x0)
        aligned.append(shift_bool(g, dy, dx))
    mean_img = np.mean(np.stack(aligned, axis=0).astype(np.float32), axis=0)
    med = mean_img >= 0.45
    if med.sum() < 15:
        med = mean_img >= (float(mean_img.max()) * 0.5)
    return med


def main():
    rng = np.random.default_rng(1332026)

    # ---- 1. PC-CISTERCIAN (20 additive numeral quads: B1 = A1 + S_tens, B2 = A2 + S_tens)
    cis_ious, cis_f1s, cis_conts, cis_len_ok = [], [], [], []
    unit_pairs = [(1, 2), (1, 3), (2, 4), (3, 6), (4, 7), (2, 8), (1, 9), (3, 5), (6, 8), (5, 7)]
    tens_strokes = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    for idx in range(20):
        u1, u2 = unit_pairs[idx % len(unit_pairs)]
        t_add = tens_strokes[idx % len(tens_strokes)]
        a1 = registered_median([draw_cistercian(0, u1, rng) for _ in range(12)], scale_px=None)
        b1 = registered_median([draw_cistercian(t_add, u1, rng) for _ in range(12)], scale_px=None)
        a2 = registered_median([draw_cistercian(0, u2, rng) for _ in range(12)], scale_px=None)
        b2 = registered_median([draw_cistercian(t_add, u2, rng) for _ in range(12)], scale_px=None)
        r1 = register_sub_and_diff(a1, b1)
        r2 = register_sub_and_diff(a2, b2)
        m = register_diff_iou(r1["diff_sk"], r2["diff_sk"])
        cis_ious.append(m["iou"])
        cis_f1s.append(m["soft_f1"])
        cis_conts.append(0.5 * (r1["contain"] + r2["contain"]))
        cis_len_ok.append(r1["len_a"] < r1["len_b"] and r2["len_a"] < r2["len_b"])

    pc_cis = {
        "n_quads": 20,
        "len_order_rate": float(np.mean(cis_len_ok)),
        "mean_contain": round(float(np.mean(cis_conts)), 4),
        "mean_iou": round(float(np.mean(cis_ious)), 4),
        "min_iou": round(float(np.min(cis_ious)), 4),
        "mean_soft_f1": round(float(np.mean(cis_f1s)), 4),
        "pass": bool(np.mean(cis_len_ok) == 1.0 and np.mean(cis_conts) >= 0.80 and np.mean(cis_ious) >= 0.55),
    }
    print("PC-CISTERCIAN:", pc_cis)

    # ---- Load non-gallows real Voynich glyph prototypes from crops_r130.pkl at NATIVE XH=48 px scale!
    payload = pickle.load(open(C130.CROP_CACHE, "rb"))
    non_gallows = [c for c in sorted(payload["classes"]) if c not in ("k", "t", "f", "p", "lig_ckh", "lig_cth", "lig_cph")]
    protos = {}
    lens = {}
    for c in non_gallows:
        ms = [m for m, _ in payload["classes"][c]["members"][:20]]
        pr = registered_median(ms, grid=GRID, scale_px=None)
        protos[c] = pr
        sk, _ = skel_and_dt(pr)
        lens[c] = int(sk.sum())

    # ---- 2. PC-VOY-ADD (20 real non-gallows glyph pairs with a common synthetic added top/side stroke)
    voy_add_ious, voy_add_f1s, voy_add_conts = [], [], []
    stroke_kinds = ("top_bar", "right_loop", "left_arch", "diag_tail")
    for idx in range(20):
        c1, c2 = rng.choice(non_gallows, size=2, replace=False)
        skind = stroke_kinds[idx % len(stroke_kinds)]
        def add_stroke(m, kind):
            out = m.astype(np.uint8).copy()
            ys, xs = np.nonzero(out)
            y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
            cx = (x0 + x1) // 2
            if kind == "top_bar":
                cv2.line(out, (max(10, cx - 28), max(10, y0 - 20)), (min(GRID - 11, cx + 28), max(10, y0 - 20)), 1, 5)
                cv2.line(out, (cx, max(10, y0 - 20)), (cx, y0 + 2), 1, 5)
            elif kind == "right_loop":
                cv2.ellipse(out, (min(GRID - 22, x1 + 16), (y0 + y1) // 2), (14, 22), 0, 0, 360, 1, 5)
            elif kind == "left_arch":
                cv2.ellipse(out, (max(22, x0 - 16), max(22, y0)), (16, 18), 0, 180, 360, 1, 5)
                cv2.line(out, (max(10, x0 - 32), max(22, y0)), (max(10, x0 - 32), min(GRID - 11, y1)), 1, 5)
            else:
                cv2.line(out, (x1, y1), (min(GRID - 11, x1 + 28), min(GRID - 11, y1 + 28)), 1, 5)
            return out > 0

        a1, a2 = protos[c1], protos[c2]
        b1, b2 = add_stroke(a1, skind), add_stroke(a2, skind)
        r1 = register_sub_and_diff(a1, b1)
        r2 = register_sub_and_diff(a2, b2)
        m = register_diff_iou(r1["diff_sk"], r2["diff_sk"])
        voy_add_ious.append(m["iou"])
        voy_add_f1s.append(m["soft_f1"])
        voy_add_conts.append(0.5 * (r1["contain"] + r2["contain"]))

    pc_voy = {
        "n_quads": 20,
        "mean_contain": round(float(np.mean(voy_add_conts)), 4),
        "mean_iou": round(float(np.mean(voy_add_ious)), 4),
        "min_iou": round(float(np.min(voy_add_ious)), 4),
        "mean_soft_f1": round(float(np.mean(voy_add_f1s)), 4),
        "pass": bool(np.mean(voy_add_ious) >= 0.55),
    }
    print("PC-VOY-ADD:", pc_voy)

    # ---- 3. NC-RAND-PAIRS (100 random quads of 4 DISTINCT non-gallows glyphs with L(A1)<L(B1) and L(A2)<L(B2))
    valid_pairs = [(a, b) for a in non_gallows for b in non_gallows if a != b and lens[b] > lens[a] + 20]
    distinct_quads = [
        (p1, p2) for idx1, p1 in enumerate(valid_pairs) for p2 in valid_pairs[idx1 + 1:]
        if len({p1[0], p1[1], p2[0], p2[1]}) == 4
    ]
    nc_ious, nc_f1s, nc_conts = [], [], []
    q_idxs = rng.choice(len(distinct_quads), size=min(100, len(distinct_quads)), replace=False)
    for qi in q_idxs:
        (a1, b1), (a2, b2) = distinct_quads[int(qi)]
        r1 = register_sub_and_diff(protos[a1], protos[b1])
        r2 = register_sub_and_diff(protos[a2], protos[b2])
        m = register_diff_iou(r1["diff_sk"], r2["diff_sk"])
        nc_ious.append(m["iou"])
        nc_f1s.append(m["soft_f1"])
        nc_conts.append(0.5 * (r1["contain"] + r2["contain"]))

    nc_rand = {
        "n_quads": 100,
        "mean_contain": round(float(np.mean(nc_conts)), 4),
        "mean_iou": round(float(np.mean(nc_ious)), 4),
        "sd_iou": round(float(np.std(nc_ious)), 4),
        "p90_iou": round(float(np.percentile(nc_ious, 90)), 4),
        "p95_iou": round(float(np.percentile(nc_ious, 95)), 4),
        "max_iou": round(float(np.max(nc_ious)), 4),
        "mean_soft_f1": round(float(np.mean(nc_f1s)), 4),
        "all_ious": [round(x, 4) for x in nc_ious],
        "pass": bool(float(np.mean(nc_ious)) <= 0.25 and float(np.percentile(nc_ious, 95)) < 0.50),
    }
    print("NC-RAND-PAIRS:", {k: v for k, v in nc_rand.items() if k != "all_ious"})

    all_pass = bool(pc_cis["pass"] and pc_voy["pass"] and nc_rand["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_CISTERCIAN": pc_cis,
        "PC_VOY_ADD": pc_voy,
        "NC_RAND_PAIRS": nc_rand,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "controls_pilot133.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
