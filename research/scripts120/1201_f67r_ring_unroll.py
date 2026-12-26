#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 120 — Wave-3 Proposal E: f67r2 Outer Tick-Border Census & f67r1 Concentric Ring Unrolling.

Preregistration: scripts120/PREREG120_F67R_RING_UNROLL.md
Source tool: unroll_ring.py (polar-to-Cartesian annulus unwrapper)
Ground rules: Strictly geometric, physical, and statistical measurements.
Zero decipherment claims, zero assigned meanings, zero translations.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"

import json
import math
import pathlib
import time

import cv2
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
SCAN_F67R = MAIN_REPO / "library" / "manuscripts" / "voynich" / "source" / "0121-f67r.jpg"
EVA_LINES = BASE / "data" / "eva_lines.jsonl"
OUT_DIR = BASE / "results120"
OUT_JSON = OUT_DIR / "f67r_ring_unroll.json"

SEED = 12001
N_PERM = 10000
TARGET_HARMONICS = [12, 24, 28, 29, 30, 36, 48, 60]


def unroll_ring(
    img: np.ndarray,
    cx: float,
    cy: float,
    r_in: float,
    r_out: float,
    start_deg: float = -90.0,
    overlap_deg: float = 0.0,
    ccw: bool = False,
    out_w: int | None = None,
) -> np.ndarray:
    """Polar-to-Cartesian unwrap of annulus [r_in, r_out] (matching unroll_ring.py)."""
    total_deg = 360.0 + max(0.0, overlap_deg)
    r_mid = 0.5 * (r_in + r_out)
    out_h = max(16, int(round(r_out - r_in)))
    if out_w is None:
        out_w = max(64, int(round(2.0 * math.pi * r_mid * (total_deg / 360.0))))
    xs = np.linspace(0.0, total_deg, out_w, endpoint=(overlap_deg > 0), dtype=np.float32)
    angles = np.deg2rad(start_deg - xs if ccw else start_deg + xs)
    radii = np.linspace(r_out, r_in, out_h, dtype=np.float32)
    tg, rg = np.meshgrid(angles, radii)
    mx = (cx + rg * np.cos(tg)).astype(np.float32)
    my = (cy + rg * np.sin(tg)).astype(np.float32)
    return cv2.remap(
        img, mx, my,
        interpolation=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0) if img.ndim == 3 else 0,
    )


def optimize_center(gray: np.ndarray, cx0: int, cy0: int, r_lo: int, r_hi: int, span: int = 120) -> tuple[float, float, float]:
    """Optimize wheel center (cx, cy) by maximizing concentric-ring radial gradient energy."""
    H, W = gray.shape
    thetas = np.deg2rad(np.linspace(0, 360, 360, endpoint=False))
    ct, st = np.cos(thetas)[None, :], np.sin(thetas)[None, :]
    rs = np.arange(r_lo, r_hi, 2, dtype=np.float32)[:, None]

    best = (-1.0, float(cx0), float(cy0))
    for cx in range(cx0 - span, cx0 + span + 1, 10):
        for cy in range(cy0 - span, cy0 + span + 1, 10):
            xs = np.clip(np.round(cx + rs * ct).astype(int), 0, W - 1)
            ys = np.clip(np.round(cy + rs * st).astype(int), 0, H - 1)
            prof = gray[ys, xs].mean(axis=1)
            sc = float(np.mean(np.abs(np.diff(prof))))
            if sc > best[0]:
                best = (sc, float(cx), float(cy))

    _, bcx, bcy = best
    for cx in range(int(bcx) - 10, int(bcx) + 11, 2):
        for cy in range(int(bcy) - 10, int(bcy) + 11, 2):
            xs = np.clip(np.round(cx + rs * ct).astype(int), 0, W - 1)
            ys = np.clip(np.round(cy + rs * st).astype(int), 0, H - 1)
            prof = gray[ys, xs].mean(axis=1)
            sc = float(np.mean(np.abs(np.diff(prof))))
            if sc > best[0]:
                best = (sc, float(cx), float(cy))
    return best[1], best[2], best[0]


def holm_adjust(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out = {}
    running = 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, (m - i) * p)
        running = max(running, adj)
        out[k] = round(running, 6)
    return out


def rayleigh_R(angles_deg: np.ndarray, n: int) -> float:
    if len(angles_deg) == 0:
        return 0.0
    rad = np.deg2rad(angles_deg * n)
    return float(np.hypot(np.mean(np.cos(rad)), np.mean(np.sin(rad))))


def circ_min_dist(a_deg: np.ndarray, b_deg: np.ndarray) -> float:
    """Mean minimum circular distance (degrees) from each angle in a_deg to nearest angle in b_deg."""
    if len(a_deg) == 0 or len(b_deg) == 0:
        return float("nan")
    diff = np.abs(a_deg[:, None] - b_deg[None, :]) % 360.0
    diff = np.minimum(diff, 360.0 - diff)
    return float(np.mean(diff.min(axis=1)))


def rigid_rotation_alignment_test(
    a_deg: np.ndarray,
    b_deg: np.ndarray,
    rng: np.random.Generator,
    n_perm: int = N_PERM,
) -> dict:
    """Test whether feature set `a_deg` sits closer to `b_deg` than under rigid circular rotations."""
    obs = circ_min_dist(a_deg, b_deg)
    shifts = rng.uniform(0.0, 360.0, size=n_perm)
    # Vectorized over shifts in chunks of 500
    null_vals = np.empty(n_perm, dtype=np.float64)
    for i0 in range(0, n_perm, 500):
        sh = shifts[i0 : i0 + 500]
        # (chunk, len(a), len(b))
        rot_a = (a_deg[None, :, None] + sh[:, None, None]) % 360.0
        diff = np.abs(rot_a - b_deg[None, None, :]) % 360.0
        diff = np.minimum(diff, 360.0 - diff)
        null_vals[i0 : i0 + len(sh)] = diff.min(axis=2).mean(axis=1)
    p_val = float((np.sum(null_vals <= obs) + 1) / (n_perm + 1))
    return dict(
        obs_mean_min_dist_deg=round(obs, 3),
        null_mean_deg=round(float(np.mean(null_vals)), 3),
        null_sd_deg=round(float(np.std(null_vals)), 3),
        null_p05_deg=round(float(np.quantile(null_vals, 0.05)), 3),
        z_score=round(float((obs - np.mean(null_vals)) / max(1e-9, np.std(null_vals))), 3),
        p_value=round(p_val, 6),
    )


def masked_harmonic_test(
    angles_deg: np.ndarray,
    visible_degs: np.ndarray,
    harmonics: list[int],
    rng: np.random.Generator,
    n_perm: int = N_PERM,
) -> dict:
    """Test Rayleigh R_N against circular-uniform draws restricted to the exact visible mask."""
    M = len(angles_deg)
    raw_p = {}
    per_n = {}
    if M == 0:
        return dict(n_events=0, harmonics={})
    # Draw (n_perm, M) samples from visible_degs once for speed
    idx = rng.integers(0, len(visible_degs), size=(n_perm, M))
    null_ang = visible_degs[idx]  # (n_perm, M)
    for n in harmonics:
        obs_r = rayleigh_R(angles_deg, n)
        rad = np.deg2rad(null_ang * n)
        null_r = np.hypot(np.mean(np.cos(rad), axis=1), np.mean(np.sin(rad), axis=1))
        p = float((np.sum(null_r >= obs_r) + 1) / (n_perm + 1))
        z = float((obs_r - np.mean(null_r)) / max(1e-9, np.std(null_r)))
        raw_p[str(n)] = p
        per_n[str(n)] = dict(
            N=n,
            obs_R=round(obs_r, 4),
            null_mean_R=round(float(np.mean(null_r)), 4),
            null_p95_R=round(float(np.quantile(null_r, 0.95)), 4),
            z_score=round(z, 3),
            p_raw=round(p, 6),
        )
    adj = holm_adjust(raw_p)
    for k, v in per_n.items():
        v["p_holm"] = adj[k]
    return dict(n_events=M, harmonics=per_n)


def spearman_perm(x: np.ndarray, y: np.ndarray, rng: np.random.Generator, n_perm: int = N_PERM) -> dict:
    """Spearman rank correlation with exact two-sided permutation p-value."""
    if len(x) < 4 or np.std(x) == 0 or np.std(y) == 0:
        return dict(n=len(x), rho=0.0, p_value=1.0)
    def rankdata(a):
        order = np.argsort(a)
        ranks = np.empty_like(order, dtype=np.float64)
        ranks[order] = np.arange(len(a), dtype=np.float64)
        # Handle ties by averaging
        vals, inv, cnt = np.unique(a, return_inverse=True, return_counts=True)
        if np.any(cnt > 1):
            for vi, c in enumerate(cnt):
                if c > 1:
                    mask = inv == vi
                    ranks[mask] = ranks[mask].mean()
        return ranks

    rx = rankdata(x)
    ry = rankdata(y)
    rx = rx - rx.mean()
    ry = ry - ry.mean()
    denom = math.sqrt(float(np.sum(rx * rx) * np.sum(ry * ry)))
    obs = float(np.sum(rx * ry) / denom) if denom > 0 else 0.0
    ge = 0
    for _ in range(n_perm):
        ry_p = rng.permutation(ry)
        r_p = float(np.sum(rx * ry_p) / denom)
        if abs(r_p) >= abs(obs) - 1e-12:
            ge += 1
    return dict(n=int(len(x)), rho=round(obs, 4), p_value=round((ge + 1) / (n_perm + 1), 6))


def extract_ticks_and_clusters(
    core_sm: np.ndarray,
    clipped: np.ndarray,
    thr: float = 12.5,
    min_tick_cols: int = 5,
    cluster_gap_cols: int = 13,
) -> tuple[list[int], list[list[int]], list[dict]]:
    out_w = len(core_sm)
    ticks = []
    for x in range(out_w):
        if clipped[x] or core_sm[x] < thr:
            continue
        if core_sm[x] == max(core_sm[(x + d) % out_w] for d in range(-2, 3)):
            if not ticks or (x - ticks[-1]) >= min_tick_cols:
                ticks.append(x)
    if len(ticks) >= 2 and (ticks[0] + out_w - ticks[-1]) < min_tick_cols:
        ticks.pop()

    clusters = []
    if ticks:
        cur = [ticks[0]]
        for x in ticks[1:]:
            if x - cur[-1] <= cluster_gap_cols:
                cur.append(x)
            else:
                clusters.append(cur)
                cur = [x]
        clusters.append(cur)
        if len(clusters) >= 2 and (clusters[0][0] + out_w - clusters[-1][-1]) <= cluster_gap_cols:
            clusters[0] = [x - out_w for x in clusters[-1]] + clusters[0]
            clusters.pop()

    separators = []
    for i in range(len(clusters)):
        a = clusters[i][-1] % out_w
        b = clusters[(i + 1) % len(clusters)][0] % out_w
        gap = (b - a) % out_w
        mid = (a + gap / 2.0) % out_w
        if any(clipped[(a + k) % out_w] for k in range(int(gap) + 1)):
            continue
        separators.append(dict(mid_deg=round(mid / 10.0, 2), start_deg=round(a / 10.0, 2), end_deg=round(b / 10.0, 2), gap_deg=round(gap / 10.0, 2)))
    return ticks, clusters, separators


def analyze_f67r2(img_full: np.ndarray, eva_f67r2: list[dict], rng: np.random.Generator) -> dict:
    right = img_full[:, 2450:].copy()
    rh, rw = right.shape[:2]
    gray_r = cv2.cvtColor(right, cv2.COLOR_BGR2GRAY)

    cx, cy, opt_sc = optimize_center(gray_r, 1220, 1488, 420, 1230, span=100)
    r_in, r_out = 550, 1260
    out_w = 3600  # 10 px / deg
    degs = np.linspace(0.0, 360.0, out_w, endpoint=False, dtype=np.float32)
    angles = np.deg2rad(-90.0 + degs)
    strip = unroll_ring(right, cx=cx, cy=cy, r_in=r_in, r_out=r_out, start_deg=-90.0, overlap_deg=0.0, out_w=out_w)
    gray = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)
    lab = cv2.cvtColor(strip, cv2.COLOR_BGR2LAB).astype(np.float32)

    # Save full visual unrolled strip of f67r2 (with 15-deg overlap, using unroll_ring)
    full_unroll = unroll_ring(right, cx=cx, cy=cy, r_in=350, r_out=1250, start_deg=-90.0, overlap_deg=15.0)
    cv2.imwrite(str(OUT_DIR / "f67r2_unrolled.jpg"), cv2.resize(full_unroll, (full_unroll.shape[1] // 2, full_unroll.shape[0] // 2)), [int(cv2.IMWRITE_JPEG_QUALITY), 88])

    # 1. Detect 12 inner radial spokes in r in [680..1015]
    bh_v = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, np.ones((1, 13), np.uint8)).astype(np.float32)
    bh_v[gray < 40] = 0.0
    sp_band = bh_v[r_out - 1015 : r_out - 680, :]
    H_sp = sp_band.shape[0]
    sp_dil = cv2.dilate(sp_band, np.ones((1, 5), np.uint8))
    ys = np.arange(0, H_sp, 2, dtype=np.int32)
    xs_base = np.arange(out_w, dtype=np.int32)
    best_sc = np.zeros(out_w, dtype=np.float32)
    best_tilt = np.zeros(out_w, dtype=np.float32)
    for dx_tot in range(-45, 46, 3):
        shifts = np.round(dx_tot * (ys / float(H_sp))).astype(np.int32)
        cols = (xs_base[None, :] + shifts[:, None]) % out_w
        vals = sp_dil[ys[:, None], cols]
        sc = np.percentile(vals, 25, axis=0) * (vals > 8.0).mean(axis=0)
        better = sc > best_sc
        best_sc[better] = sc[better]
        best_tilt[better] = dx_tot

    tmp = best_sc.copy()
    spokes = []
    for _ in range(12):
        p = int(np.argmax(tmp))
        spokes.append(dict(deg=round(p / 10.0, 2), score=round(float(tmp[p]), 2), tilt_px=int(best_tilt[p])))
        for d in range(-220, 221):
            tmp[(p + d) % out_w] = 0.0
    spokes.sort(key=lambda s: s["deg"])
    spoke_degs = np.array([s["deg"] for s in spokes], dtype=np.float64)
    spoke_gaps = [round(float((spoke_degs[(i + 1) % 12] - spoke_degs[i]) % 360.0), 2) for i in range(12)]

    # 2. Detect 12 red-ink outer labels in r in [1035..1130] via Lab a*
    red_a = lab[r_out - 1130 : r_out - 1035, :, 1]
    red_exc = np.clip(red_a - (np.median(red_a) + 6.0), 0, 255)
    red_mask = cv2.morphologyEx((red_exc.max(axis=0) > 6.0).astype(np.uint8)[None, :], cv2.MORPH_CLOSE, np.ones((1, 45), np.uint8)).ravel()
    labels_raw = []
    in_r = False
    for i, v in enumerate(red_mask):
        if v and not in_r:
            s = i; in_r = True
        elif not v and in_r:
            if i - s >= 30:
                labels_raw.append([s, i])
            in_r = False
    if in_r and out_w - s >= 30:
        labels_raw.append([s, out_w])
    if len(labels_raw) >= 2 and labels_raw[0][0] == 0 and labels_raw[-1][1] == out_w:
        labels_raw[0][0] = labels_raw[-1][0] - out_w
        labels_raw.pop()
    red_labels = []
    for a, b in labels_raw:
        red_labels.append(dict(
            start_deg=round((a / 10.0) % 360.0, 2),
            end_deg=round((b / 10.0) % 360.0, 2),
            mid_deg=round(((a + b) / 20.0) % 360.0, 2),
            span_deg=round((b - a) / 10.0, 2),
        ))

    # 3. Track exact outer tick-border centerline r_center(theta) in r in [1135..1235]
    y_tb0, y_tb1 = r_out - 1235, r_out - 1135
    bin_degs, bin_rs = [], []
    for d0 in range(0, 360, 3):
        c0, c1 = d0 * 10, (d0 + 3) * 10
        if (gray[y_tb0:y_tb1, c0:c1] < 45).mean() > 0.05:
            continue
        row_prof = bh_v[y_tb0:y_tb1, c0:c1].mean(axis=1)
        if row_prof.max() < 6:
            continue
        sm = np.convolve(row_prof, np.ones(11) / 11.0, mode="same")
        bin_degs.append(d0 + 1.5)
        bin_rs.append(r_out - (y_tb0 + int(np.argmax(sm))))

    th = np.deg2rad(np.array(bin_degs))
    X = np.column_stack([np.ones_like(th), np.cos(th), np.sin(th), np.cos(2 * th), np.sin(2 * th)])
    coef, *_ = np.linalg.lstsq(X, np.array(bin_rs), rcond=None)
    th_all = np.deg2rad(degs)
    r_center = coef[0] + coef[1] * np.cos(th_all) + coef[2] * np.sin(th_all) + coef[3] * np.cos(2 * th_all) + coef[4] * np.sin(2 * th_all)

    dr = np.linspace(30, -30, 61, dtype=np.float32)[:, None]
    r_track = r_center[None, :] + dr
    mx_b = (cx + r_track * np.cos(angles[None, :])).astype(np.float32)
    my_b = (cy + r_track * np.sin(angles[None, :])).astype(np.float32)
    border_bgr = cv2.remap(right, mx_b, my_b, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    border_gray = cv2.cvtColor(border_bgr, cv2.COLOR_BGR2GRAY)

    # Mask dark scan background / image edge / gutter crease shadow
    clipped = (
        (border_gray[6:55, :] < 50).any(axis=0)
        | (mx_b[6:55, :] < 8).any(axis=0)
        | (mx_b[6:55, :] > rw - 9).any(axis=0)
        | (my_b[6:55, :] < 8).any(axis=0)
        | (border_gray[10:30, :].mean(axis=0) < 120)
    )
    clipped = cv2.dilate(clipped.astype(np.uint8)[None, :], np.ones((1, 15), np.uint8)).ravel() > 0
    visible_degs = degs[~clipped].astype(np.float64)

    # Vertical tick profile centered on y=30
    ink_v = cv2.morphologyEx(border_gray, cv2.MORPH_BLACKHAT, np.ones((1, 11), np.uint8)).astype(np.float32)
    core_v = np.minimum(ink_v[14:28, :].mean(axis=0), ink_v[32:46, :].mean(axis=0))
    core_v[clipped] = 0.0
    core_sm = cv2.GaussianBlur(core_v[None, :], (3, 1), 0).ravel()

    # Primary segmentation (thr=12.5, cluster_gap=1.3 deg = 13 cols)
    ticks, clusters, seps = extract_ticks_and_clusters(core_sm, clipped, thr=12.5, min_tick_cols=5, cluster_gap_cols=13)
    tick_degs = np.array([x / 10.0 for x in ticks], dtype=np.float64)
    sep_degs = np.array([s["mid_deg"] for s in seps], dtype=np.float64)
    cluster_starts = np.array([(c[0] % out_w) / 10.0 for c in clusters], dtype=np.float64)
    cluster_sizes = [len(c) for c in clusters]
    # Inter-tick angular spacings (excluding gaps crossing clipped regions)
    inter_tick_gaps = []
    for i in range(len(ticks)):
        a, b = ticks[i], ticks[(i + 1) % len(ticks)]
        g = (b - a) % out_w
        if not any(clipped[(a + k) % out_w] for k in range(g + 1)):
            inter_tick_gaps.append(g / 10.0)
    inter_tick_gaps = np.array(inter_tick_gaps, dtype=np.float64)

    # Save high-res annotated audit strip
    vis = np.zeros((160, out_w, 3), dtype=np.uint8)
    vis[:61, :] = border_bgr
    vis[61:, :] = strip[r_out - 1125 : r_out - 1026, :]  # red labels right below border
    vis[:5, clipped] = (255, 80, 0)
    for x in ticks:
        cv2.line(vis, (x, 0), (x, 10), (0, 230, 0), 1)
    for c in clusters:
        x0, x1 = c[0] % out_w, c[-1] % out_w
        if x0 <= x1:
            cv2.line(vis, (x0, 57), (x1, 57), (0, 0, 255), 2)
            cv2.putText(vis, str(len(c)), (x0, 54), cv2.FONT_HERSHEY_SIMPLEX, 0.34, (0, 0, 220), 1)
    for s in seps:
        cv2.circle(vis, (int(round(s["mid_deg"] * 10)) % out_w, 48), 3, (255, 0, 255), -1)
    for sp in spokes:
        x = int(round(sp["deg"] * 10)) % out_w
        cv2.line(vis, (x, 0), (x, 160), (255, 220, 0), 2)
        cv2.putText(vis, f"{sp['deg']:.0f}", (min(out_w - 40, x + 3), 154), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (255, 220, 0), 1)
    rows = [vis[:, i * 900 : (i + 1) * 900] for i in range(4)]
    cv2.imwrite(str(OUT_DIR / "f67r2_audit_strip.jpg"), np.vstack(rows), [int(cv2.IMWRITE_JPEG_QUALITY), 94])

    # === CONTROLS FOR TEST E1 ===
    # Positive control 1: N=12 regular divisions + jitter 1.5 deg, restricted to visible mask
    def filter_visible(angs):
        return np.array([a for a in angs if not clipped[int(round((a % 360.0) * 10)) % out_w]], dtype=np.float64)

    pos12 = filter_visible((np.arange(12) * 30.0 + 7.5 + rng.normal(0.0, 1.5, 12)) % 360.0)
    pos30 = filter_visible((np.arange(30) * 12.0 + 3.2 + rng.normal(0.0, 1.5, 30)) % 360.0)
    # Negative control: random non-overlapping decorative clusters with same cluster count as f67r2
    neg_seps = rng.choice(visible_degs, size=len(sep_degs), replace=False)

    ctrl_pos12 = masked_harmonic_test(pos12, visible_degs, TARGET_HARMONICS, rng, n_perm=N_PERM)
    ctrl_pos30 = masked_harmonic_test(pos30, visible_degs, TARGET_HARMONICS, rng, n_perm=N_PERM)
    ctrl_neg = masked_harmonic_test(neg_seps, visible_degs, TARGET_HARMONICS, rng, n_perm=N_PERM)

    # Positive control for Test E2 (spokes aligned to 12 planted separators within +/- 1.5 deg)
    ctrl_e2_pos = rigid_rotation_alignment_test(spoke_degs, (spoke_degs + rng.normal(0, 1.5, 12)) % 360.0, rng)
    # Negative control for Test E2 (spokes vs random uniform separators)
    ctrl_e2_neg = rigid_rotation_alignment_test(spoke_degs, neg_seps, rng)

    # === TEST E1: HARMONIC PERIODICITY ON REAL f67r2 ===
    e1_seps = masked_harmonic_test(sep_degs, visible_degs, TARGET_HARMONICS, rng, n_perm=N_PERM)
    e1_starts = masked_harmonic_test(cluster_starts, visible_degs, TARGET_HARMONICS, rng, n_perm=N_PERM)
    e1_ticks = masked_harmonic_test(tick_degs, visible_degs, TARGET_HARMONICS, rng, n_perm=N_PERM)

    # Sensitivity sweep across (thr, cluster_gap_cols)
    sensitivity = []
    for thr_s, gap_s in [(11.0, 11), (12.5, 13), (12.5, 16), (14.5, 13), (15.5, 16)]:
        t_s, c_s, s_s = extract_ticks_and_clusters(core_sm, clipped, thr=thr_s, min_tick_cols=5, cluster_gap_cols=gap_s)
        sd_s = np.array([x["mid_deg"] for x in s_s], dtype=np.float64)
        h_s = masked_harmonic_test(sd_s, visible_degs, TARGET_HARMONICS, rng, n_perm=2000)
        al_s = rigid_rotation_alignment_test(spoke_degs, sd_s, rng, n_perm=2000) if len(sd_s) else {}
        min_p_h = min((v["p_holm"] for v in h_s["harmonics"].values()), default=1.0)
        sensitivity.append(dict(
            thr=thr_s,
            cluster_gap_deg=round(gap_s / 10.0, 1),
            n_ticks=len(t_s),
            n_clusters=len(c_s),
            n_separators=len(s_s),
            min_harmonic_p_holm=round(min_p_h, 4),
            spoke_to_sep_p=al_s.get("p_value"),
            spoke_to_sep_obs_deg=al_s.get("obs_mean_min_dist_deg"),
        ))

    # === TEST E2: ALIGNMENT WITH 12 INNER RADIAL SPOKES + PER-SECTOR CENSUS ===
    e2_spoke_to_sep = rigid_rotation_alignment_test(spoke_degs, sep_degs, rng)
    e2_sep_to_spoke = rigid_rotation_alignment_test(sep_degs, spoke_degs, rng)
    e2_spoke_to_start = rigid_rotation_alignment_test(spoke_degs, cluster_starts, rng)

    # Per-sector tick & cluster counts between consecutive spokes
    sectors = []
    for i in range(12):
        a = spoke_degs[i]
        b = spoke_degs[(i + 1) % 12]
        span = (b - a) % 360.0
        # Visible fraction inside this sector
        sec_cols = [int(round(((a + k * 0.1) % 360.0) * 10)) % out_w for k in range(int(round(span * 10)))]
        vis_frac = float(np.mean([not clipped[c] for c in sec_cols])) if sec_cols else 0.0
        n_t = sum(1 for td in tick_degs if ((td - a) % 360.0) < span)
        n_sp = sum(1 for sd in sep_degs if ((sd - a) % 360.0) < span)
        # Red labels whose midpoint sits in this sector
        rl_in = [rl for rl in red_labels if ((rl["mid_deg"] - a) % 360.0) < span]
        sectors.append(dict(
            sector=i + 1,
            start_deg=round(float(a), 2),
            end_deg=round(float(b), 2),
            span_deg=round(float(span), 2),
            visible_frac=round(vis_frac, 3),
            n_ticks=n_t,
            ticks_per_10deg=round(n_t / max(0.1, span * vis_frac) * 10.0, 2),
            n_separators=n_sp,
            n_red_labels=len(rl_in),
        ))
    unclipped_secs = [s for s in sectors if s["visible_frac"] >= 0.90]
    sec_ticks = np.array([s["n_ticks"] for s in unclipped_secs], dtype=np.float64)
    sec_density = np.array([s["ticks_per_10deg"] for s in unclipped_secs], dtype=np.float64)

    # === TEST E3: ALIGNMENT & COVARIATION WITH 12 RED-INK OUTER LABELS ===
    rl_starts = np.array([r["start_deg"] for r in red_labels], dtype=np.float64)
    rl_ends = np.array([r["end_deg"] for r in red_labels], dtype=np.float64)
    rl_mids = np.array([r["mid_deg"] for r in red_labels], dtype=np.float64)
    rl_edges = np.concatenate([rl_starts, rl_ends])
    e3_start_to_sep = rigid_rotation_alignment_test(rl_starts, sep_degs, rng)
    e3_edges_to_sep = rigid_rotation_alignment_test(rl_edges, sep_degs, rng)
    e3_mids_to_sep = rigid_rotation_alignment_test(rl_mids, sep_degs, rng)

    # Count border ticks directly above each red label & test correlation with label angular span
    rl_spans = []
    rl_ticks_above = []
    for rl in red_labels:
        a = rl["start_deg"]
        span = rl["span_deg"]
        n_t = sum(1 for td in tick_degs if ((td - a) % 360.0) < span)
        rl["ticks_above"] = n_t
        rl_spans.append(span)
        rl_ticks_above.append(n_t)
    e3_span_corr = spearman_perm(np.array(rl_spans), np.array(rl_ticks_above), rng)

    # Holm-adjust the main E2 + E3 alignment p-values
    align_p = {
        "E2_spoke_to_sep": e2_spoke_to_sep["p_value"],
        "E2_sep_to_spoke": e2_sep_to_spoke["p_value"],
        "E2_spoke_to_start": e2_spoke_to_start["p_value"],
        "E3_red_start_to_sep": e3_start_to_sep["p_value"],
        "E3_red_edges_to_sep": e3_edges_to_sep["p_value"],
        "E3_red_mids_to_sep": e3_mids_to_sep["p_value"],
    }
    align_holm = holm_adjust(align_p)

    # Outer red-label EVA stats (f67r2:1..12)
    eva_outer = [r for r in eva_f67r2 if r["locus_type"] in ("@L0", "&L0") and r["line_index"] <= 12]

    return dict(
        geometry=dict(
            panel_crop_x=[2450, img_full.shape[1]],
            center_panel_px=[round(cx, 1), round(cy, 1)],
            center_full_px=[round(cx + 2450, 1), round(cy, 1)],
            opt_score=round(opt_sc, 4),
            border_radius_px=dict(mean=round(float(r_center.mean()), 1), min=round(float(r_center.min()), 1), max=round(float(r_center.max()), 1)),
            visible_coverage_pct=round(float((~clipped).mean() * 100.0), 2),
        ),
        census=dict(
            n_vertical_ticks=len(ticks),
            n_tick_clusters=len(clusters),
            n_unclipped_separators=len(seps),
            cluster_sizes=cluster_sizes,
            cluster_size_summary=dict(
                min=int(min(cluster_sizes)),
                median=float(np.median(cluster_sizes)),
                mean=round(float(np.mean(cluster_sizes)), 2),
                max=int(max(cluster_sizes)),
                sd=round(float(np.std(cluster_sizes)), 2),
            ),
            inter_tick_spacing_deg=dict(
                n=int(len(inter_tick_gaps)),
                median=round(float(np.median(inter_tick_gaps)), 3),
                mean=round(float(np.mean(inter_tick_gaps)), 3),
                sd=round(float(np.std(inter_tick_gaps)), 3),
                cv=round(float(np.std(inter_tick_gaps) / max(1e-9, np.mean(inter_tick_gaps))), 3),
            ),
            spokes_12=spokes,
            spoke_gaps_deg=dict(values=spoke_gaps, mean=round(float(np.mean(spoke_gaps)), 2), sd=round(float(np.std(spoke_gaps)), 2)),
            red_labels_12=red_labels,
            eva_outer_12_word_counts=[r["word_count"] for r in eva_outer],
        ),
        controls=dict(
            E1_pos_N12_planted=ctrl_pos12["harmonics"]["12"],
            E1_pos_N30_planted=ctrl_pos30["harmonics"]["30"],
            E1_neg_random_min_p_holm=min(v["p_holm"] for v in ctrl_neg["harmonics"].values()),
            E1_controls_pass=bool(
                ctrl_pos12["harmonics"]["12"]["p_holm"] < 0.001
                and ctrl_pos30["harmonics"]["30"]["p_holm"] < 0.001
                and min(v["p_holm"] for v in ctrl_neg["harmonics"].values()) > 0.05
            ),
            E2_pos_aligned=ctrl_e2_pos,
            E2_neg_random=ctrl_e2_neg,
            E2_controls_pass=bool(ctrl_e2_pos["p_value"] < 0.001 and ctrl_e2_neg["p_value"] > 0.05),
        ),
        test_E1_harmonics=dict(
            separators=e1_seps,
            cluster_starts=e1_starts,
            individual_ticks=e1_ticks,
        ),
        test_E2_spokes=dict(
            spoke_to_separator=e2_spoke_to_sep,
            separator_to_spoke=e2_sep_to_spoke,
            spoke_to_cluster_start=e2_spoke_to_start,
            per_sector=sectors,
            unclipped_sector_uniformity=dict(
                n_sectors=len(unclipped_secs),
                ticks_mean=round(float(sec_ticks.mean()), 2),
                ticks_sd=round(float(sec_ticks.std()), 2),
                ticks_cv=round(float(sec_ticks.std() / max(1e-9, sec_ticks.mean())), 3),
                ticks_min_max=[int(sec_ticks.min()), int(sec_ticks.max())],
                density_per_10deg_cv=round(float(sec_density.std() / max(1e-9, sec_density.mean())), 3),
            ),
        ),
        test_E3_red_labels=dict(
            start_to_separator=e3_start_to_sep,
            edges_to_separator=e3_edges_to_sep,
            mids_to_separator=e3_mids_to_sep,
            span_vs_ticks_above_spearman=e3_span_corr,
        ),
        alignment_holm_p=align_holm,
        sensitivity_sweep=sensitivity,
    )


def analyze_f67r1(img_full: np.ndarray, eva_f67r1: list[dict], rng: np.random.Generator) -> dict:
    """Unroll f67r1 (left panel) and test radial-spoke vs outer-ring word-gap alignment (Test E4)."""
    left = img_full[:, :2650].copy()
    gray_l = cv2.cvtColor(left, cv2.COLOR_BGR2GRAY)
    cx, cy, opt_sc = optimize_center(gray_l, 1289, 1901, 500, 1140, span=80)

    r_in, r_out = 220, 1180
    out_w = 3600
    strip = unroll_ring(left, cx=cx, cy=cy, r_in=r_in, r_out=r_out, start_deg=-90.0, overlap_deg=0.0, out_w=out_w)
    gray = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)

    # Save clean unrolled strip of f67r1 (with 15-deg overlap)
    full_unroll = unroll_ring(left, cx=cx, cy=cy, r_in=240, r_out=1180, start_deg=-90.0, overlap_deg=15.0)
    cv2.imwrite(str(OUT_DIR / "f67r1_unrolled.jpg"), cv2.resize(full_unroll, (full_unroll.shape[1] // 2, full_unroll.shape[0] // 2)), [int(cv2.IMWRITE_JPEG_QUALITY), 88])

    # Detect 12 inner radial spokes in r in [660..850] (between blue/red rays and inner text ring)
    bh_v = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, np.ones((1, 13), np.uint8)).astype(np.float32)
    bh_v[gray < 40] = 0.0
    sp_band = bh_v[r_out - 850 : r_out - 660, :]
    H_sp = sp_band.shape[0]
    sp_dil = cv2.dilate(sp_band, np.ones((1, 5), np.uint8))
    ys = np.arange(0, H_sp, 2, dtype=np.int32)
    xs_base = np.arange(out_w, dtype=np.int32)
    best_sc = np.zeros(out_w, dtype=np.float32)
    for dx_tot in range(-36, 37, 3):
        shifts = np.round(dx_tot * (ys / float(H_sp))).astype(np.int32)
        vals = sp_dil[ys[:, None], (xs_base[None, :] + shifts[:, None]) % out_w]
        sc = np.percentile(vals, 25, axis=0) * (vals > 7.0).mean(axis=0)
        best_sc = np.maximum(best_sc, sc)
    tmp = best_sc.copy()
    spokes = []
    for _ in range(12):
        p = int(np.argmax(tmp))
        spokes.append(round(p / 10.0, 2))
        for d in range(-220, 221):
            tmp[(p + d) % out_w] = 0.0
    spokes.sort()
    spoke_degs = np.array(spokes, dtype=np.float64)

    # Detect outer text ring word gaps in r in [1035..1135] (f67r1:5 has 37 words)
    ring_ink = cv2.morphologyEx(gray[r_out - 1135 : r_out - 1035, :], cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))).astype(np.float32)
    col_ink = ring_ink.mean(axis=0)
    col_sm = cv2.GaussianBlur(col_ink[None, :], (11, 1), 0).ravel()
    # Low-ink valleys = word spaces
    thr_gap = float(np.percentile(col_sm, 28))
    is_gap = col_sm <= thr_gap
    gaps = []
    in_g = False
    for i, v in enumerate(is_gap):
        if v and not in_g:
            s = i; in_g = True
        elif not v and in_g:
            if i - s >= 12:
                gaps.append(round(((s + i) / 20.0) % 360.0, 2))
            in_g = False
    if in_g and out_w - s >= 12:
        gaps.append(round(((s + out_w) / 20.0) % 360.0, 2))
    gap_degs = np.array(gaps, dtype=np.float64)

    align_spoke_gap = rigid_rotation_alignment_test(spoke_degs, gap_degs, rng) if len(gap_degs) else {}

    ring_lines = [r for r in eva_f67r1 if r["line_type"] == "circle"]
    rad_lines = [r for r in eva_f67r1 if r["line_type"] == "radius"]
    return dict(
        geometry=dict(
            center_px=[round(cx, 1), round(cy, 1)],
            opt_score=round(opt_sc, 4),
            has_outer_tick_border=False,
            note="f67r1 has a single thin plain outer circular line with no tick/dot border; the tick border described in Proposal E is physically on f67r2 (right panel of 0121-f67r.jpg).",
        ),
        eva_structure=dict(
            concentric_rings=[dict(line_id=r["line_id"], words=r["word_count"]) for r in ring_lines],
            n_radial_labels=len(rad_lines),
        ),
        spokes_12_deg=spokes,
        outer_ring_word_gaps_detected=len(gaps),
        test_E4_spoke_to_word_gap=align_spoke_gap,
    )


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    img = cv2.imread(str(SCAN_F67R), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(SCAN_F67R)

    eva_f67r1, eva_f67r2 = [], []
    with open(EVA_LINES) as f:
        for line in f:
            if '"f67r1"' in line:
                eva_f67r1.append(json.loads(line))
            elif '"f67r2"' in line:
                eva_f67r2.append(json.loads(line))

    res_r2 = analyze_f67r2(img, eva_f67r2, rng)
    res_r1 = analyze_f67r1(img, eva_f67r1, rng)

    # Summarize verdicts cleanly
    e1_sep_min_p = min(v["p_holm"] for v in res_r2["test_E1_harmonics"]["separators"]["harmonics"].values())
    e1_tick_min_p = min(v["p_holm"] for v in res_r2["test_E1_harmonics"]["individual_ticks"]["harmonics"].values())
    align_min_p = min(res_r2["alignment_holm_p"].values())
    controls_ok = res_r2["controls"]["E1_controls_pass"] and res_r2["controls"]["E2_controls_pass"]
    any_sig = (e1_sep_min_p < 0.01) or (e1_tick_min_p < 0.01) or (align_min_p < 0.01)

    out = dict(
        round="120",
        proposal="Wave-3 Proposal E: f67r2 Outer Tick-Border Census & f67r1 Ring Unrolling",
        seed=SEED,
        n_perm=N_PERM,
        elapsed_s=round(time.time() - t0, 2),
        controls_certified=controls_ok,
        headline_summary=dict(
            f67r2_e1_separators_min_p_holm=e1_sep_min_p,
            f67r2_e1_ticks_min_p_holm=e1_tick_min_p,
            f67r2_alignment_min_p_holm=align_min_p,
            f67r2_red_span_vs_ticks_rho=res_r2["test_E3_red_labels"]["span_vs_ticks_above_spearman"]["rho"],
            f67r2_red_span_vs_ticks_p=res_r2["test_E3_red_labels"]["span_vs_ticks_above_spearman"]["p_value"],
            f67r1_spoke_to_gap_p=res_r1["test_E4_spoke_to_word_gap"].get("p_value"),
            structured_tally_or_alignment_supported=bool(controls_ok and any_sig),
        ),
        f67r2=res_r2,
        f67r1=res_r1,
    )
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print(f"WROTE {OUT_JSON} in {out['elapsed_s']}s")
    print("CONTROLS:", json.dumps(res_r2["controls"], indent=2))
    print("HEADLINE:", json.dumps(out["headline_summary"], indent=2))
    print("\nE1 SEPARATORS HARMONICS:")
    for k, v in res_r2["test_E1_harmonics"]["separators"]["harmonics"].items():
        print(f"  N={k:>2s}: R={v['obs_R']:.4f} (null {v['null_mean_R']:.4f}, p95 {v['null_p95_R']:.4f}) z={v['z_score']:+.2f} p_raw={v['p_raw']:.4f} p_holm={v['p_holm']:.4f}")
    print("\nE1 INDIVIDUAL TICKS HARMONICS:")
    for k, v in res_r2["test_E1_harmonics"]["individual_ticks"]["harmonics"].items():
        print(f"  N={k:>2s}: R={v['obs_R']:.4f} (null {v['null_mean_R']:.4f}, p95 {v['null_p95_R']:.4f}) z={v['z_score']:+.2f} p_raw={v['p_raw']:.4f} p_holm={v['p_holm']:.4f}")
    print("\nALIGNMENT HOLM P:", json.dumps(res_r2["alignment_holm_p"], indent=2))
    print("E2 SECTOR UNIFORMITY:", json.dumps(res_r2["test_E2_spokes"]["unclipped_sector_uniformity"], indent=2))
    print("E3 SPAN CORR:", json.dumps(res_r2["test_E3_red_labels"]["span_vs_ticks_above_spearman"], indent=2))
    print("E4 f67r1 SPOKE-GAP:", json.dumps(res_r1["test_E4_spoke_to_word_gap"], indent=2))
    print("SENSITIVITY:", json.dumps(res_r2["sensitivity_sweep"], indent=2))


if __name__ == "__main__":
    main()
