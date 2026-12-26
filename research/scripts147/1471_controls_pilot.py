#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 147 (#333 / 78b): Shared 2D-cleaned multi-channel ring aligner + Blind Controls Pilot.

Runs PC-SYNTH-RING-MARKER, NC-PERM-WORDS (on real Voynich strips with permuted word lists,
zero opener counts), and NC-UNBROKEN-OTOK BEFORE any real Voynich evaluation.
"""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import json
import math
import pickle
import re
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = main_root()
WT = code_root()
OUT = WT / "results147"
OUT.mkdir(parents=True, exist_ok=True)
BAND_CACHE = ROOT / "var/r147/flat_bands_cache.pkl"

sys.path.insert(0, str(WT / "scripts78"))
import lib78 as L78  # noqa: E402

# Repoint gitignored data10 and library paths cleanly to ROOT (read-only)
L78.SRC = ROOT / "library/manuscripts/voynich/source"
L78.L.CORPORA_FILES["10b"] = ROOT / "data10/corpora10b.json"

GALLOWS_CHARS = set("ktpf")

SETTINGS = [
    {"name": "S1_default", "tau": 0.42, "gap_w": 1.8, "w_body": 0.55, "empty": 0.03},
    {"name": "S2_strict", "tau": 0.50, "gap_w": 1.8, "w_body": 0.55, "empty": 0.02},
    {"name": "S3_loose", "tau": 0.35, "gap_w": 2.0, "w_body": 0.50, "empty": 0.04},
    {"name": "S4_gallows", "tau": 0.42, "gap_w": 1.5, "w_body": 0.40, "empty": 0.03},
]


def eva_len(w: str) -> int:
    return max(1, len(re.sub(r"@\d+;", "@", w)))


def gallows_positions(w: str) -> list[float]:
    clean = re.sub(r"@\d+;", "@", w)
    return [i + 0.5 for i, ch in enumerate(clean) if ch in GALLOWS_CHARS]


def load_ring_corpus() -> dict[str, dict]:
    toks = L78.L.load_corpus("voynich_all", version="10b")
    rings = collections.OrderedDict()
    for t in toks:
        if L78.layout_of(t) == "RING":
            r = rings.setdefault(t["ln"], {"ln": t["ln"], "pg": t["pg"], "loc": t["loc"], "w": []})
            r["w"].append(t["w"])
    return rings


def build_or_load_flat_bands() -> dict[str, dict]:
    """Extract and cache all flattened ring strips (P, off, rows, rmid) for all 79 eligible rings."""
    if BAND_CACHE.exists():
        with open(BAND_CACHE, "rb") as fh:
            return pickle.load(fh)

    rings = load_ring_corpus()
    rb = json.load(open(WT / "data78/ring_bands.json"))
    diag = json.load(open(WT / "results78/diagrams.json"))
    out = {}
    imcache = {}
    for key, spec in rb.items():
        if key.startswith("_"):
            continue
        d = diag[key]
        pg = d["page"]
        cx, cy = spec.get("centre", d["centre"])
        if d["image"] not in imcache:
            imcache.clear()
            imcache[d["image"]] = L78.load_gray(d["image"])
        im = imcache[d["image"]]
        for bi, (th0, r0) in enumerate(spec["bands"]):
            ln = spec["lines"][bi]
            if not ln or ln in L78.EXCLUDED_RINGS or ln not in rings:
                continue
            rrec = rings[ln]
            if len(rrec["w"]) < 5:
                continue
            rc, diagn = L78.track_ring(im, cx, cy, th0, r0, half=45)
            P, off = L78.flat_band(im, cx, cy, rc, half=45)
            rows, binfo = L78.band_rows(P, off)
            out[ln] = {
                "ln": ln,
                "band": f"{key}#{bi}",
                "diagram": key,
                "page": pg,
                "loc": rrec["loc"],
                "reverse": (rrec["loc"][1:] == "Ca"),
                "rmid": float(np.mean(rc)),
                "P": P.astype(np.float32),
                "off": off,
                "rows": rows,
                "binfo": binfo,
                "diagn": diagn,
            }
    BAND_CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(BAND_CACHE, "wb") as fh:
        pickle.dump(out, fh)
    return out


def extract_clean_2d_channels(P: np.ndarray, rows: np.ndarray, tau: float = 0.42) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """2D-cleaned text-only ink mask, occluded-drawing column mask, and 3 vertical zone profiles."""
    B = P[rows].copy()  # (H, 1440)
    H, W = B.shape
    finite = np.isfinite(B)
    if not finite.any():
        z = np.zeros(W, dtype=np.float32)
        return np.zeros((H, W), dtype=np.uint8), np.ones(W, dtype=bool), z, z, z

    # Local column-rolling background estimation (handles lighting gradients & creases!)
    med_global = float(np.nanmedian(B))
    B_fill = np.where(finite, B, med_global).astype(np.float32)
    # 1. Detect wide dark drawing intrusions BEFORE local background subtraction (using global strip p75 parchment ref!)
    p75_g = float(np.percentile(B[finite], 75))
    p02_g = float(np.percentile(B[finite], 2))
    dark_global = (B_fill < (p75_g - 0.42 * max(p75_g - p02_g, 20.0))) & finite
    col_dark_frac = dark_global.mean(axis=0)
    # Mark contiguous runs (>= 20 cols = 5 deg) where >55% of band height is globally dark as OCCLUDED drawings
    occluded = (~finite).mean(axis=0) > 0.35
    heavy = (col_dark_frac > 0.55).astype(np.uint8)
    # Dilate slightly horizontally by 6 cols to absorb edges of intruding drawings
    heavy_dil = cv2.dilate(heavy[None, :], np.ones((1, 13), np.uint8))[0] > 0
    # Keep only wide contiguous runs >= 24 cols (pass 2D shape (1, W) to connectedComponentsWithStats!)
    n_h, lab_h, st_h, _ = cv2.connectedComponentsWithStats(heavy_dil[None, :].astype(np.uint8), connectivity=4)
    for k in range(1, n_h):
        if st_h[k, cv2.CC_STAT_WIDTH] >= 24:
            occluded[lab_h[0] == k] = True

    # 2. Local column-rolling background estimation (handles smooth lighting gradients & creases!)
    B_pad = np.hstack([B_fill[:, -60:], B_fill, B_fill[:, :60]])
    bg = cv2.GaussianBlur(B_pad, (121, 15), 0, borderType=cv2.BORDER_REPLICATE)[:, 60:-60]
    diff = bg - B_fill
    # Robust contrast scale from 98th percentile of positive darkness on non-occluded cols
    valid_px = finite & (~occluded[None, :])
    pos_d = diff[valid_px & (diff > 0)]
    p98 = float(np.percentile(pos_d, 98)) if len(pos_d) > 50 else 30.0
    p98 = max(p98, 12.0)
    dark = ((diff > tau * p98) & valid_px).astype(np.uint8)

    # 3. 2D non-text filter: drop long horizontal border lines, flag any remaining massive blobs as OCCLUDED
    n_cc, lab, stats, _ = cv2.connectedComponentsWithStats(dark, connectivity=8)
    clean = np.zeros_like(dark)
    for k in range(1, n_cc):
        bx, by, bw, bh, area = stats[k]
        if area < 4:
            continue
        if bw > 110 and bh < 10:
            continue
        if (bw > 120 and bh > int(0.55 * H)) or (area > 1500 and (area / max(1, bw * bh)) > 0.58):
            occluded[bx:bx + bw] = True
            continue
        clean[lab == k] = 1

    # Vertical zone profiles
    h_top = max(3, int(round(0.26 * H)))
    h_bot = max(3, int(round(0.26 * H)))
    y_m0 = max(1, int(round(0.22 * H)))
    y_m1 = min(H, int(round(0.78 * H)))

    i_body = clean[y_m0:y_m1].mean(axis=0).astype(np.float32)
    i_top = clean[:h_top].mean(axis=0).astype(np.float32)
    i_bot = clean[H - h_bot:].mean(axis=0).astype(np.float32)

    # Light circular smoothing (width 5 cols = 1.25 deg)
    ker = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
    def csmooth(v):
        return np.convolve(np.r_[v[-2:], v, v[:2]], ker, mode="valid")

    return clean, occluded, csmooth(i_body), csmooth(i_top), csmooth(i_bot)


def render_word_barcode(
    words: list[str],
    ncol: int = 1440,
    gap_w: float = 1.8,
    reverse: bool = False,
    mask_word0_gallows: bool = False,
) -> tuple[np.ndarray, np.ndarray, list[tuple[int, int]]]:
    """Render continuous circular 2-channel barcode (T_body, T_asc) + per-word col spans."""
    w_seq = list(reversed(words)) if reverse else list(words)
    lens = [eva_len(w) for w in w_seq]
    tot_units = sum(lens) + len(w_seq) * gap_w
    scale = ncol / max(tot_units, 1.0)

    t_body = np.zeros(ncol, dtype=np.float32)
    t_asc = np.zeros(ncol, dtype=np.float32)
    spans = []
    cur = 0.0
    xs = np.arange(ncol, dtype=np.float32)
    for idx, (w, L) in enumerate(zip(w_seq, lens)):
        c0 = cur * scale
        c1 = (cur + L) * scale
        ic0 = int(round(c0)) % ncol
        ic1 = int(round(c1)) % ncol
        spans.append((ic0, ic1))
        # Smooth boxcar body
        i0 = int(math.floor(c0))
        i1 = int(math.ceil(c1))
        for c in range(i0, i1):
            t_body[c % ncol] = 1.0
        # Gallows towers
        orig_idx = (len(words) - 1 - idx) if reverse else idx
        if not (mask_word0_gallows and orig_idx == 0):
            for gp in gallows_positions(w):
                gc = (cur + gp) * scale
                # Circular Gaussian pulse sigma = max(2.5, 0.45 * scale)
                sig = max(2.5, 0.45 * scale)
                d = np.minimum(np.abs(xs - gc), ncol - np.abs(xs - gc))
                t_asc = np.maximum(t_asc, np.exp(-0.5 * (d / sig) ** 2))
        cur += L + gap_w

    # Light smooth on t_body to match physical ink envelope
    ker = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
    t_body = np.convolve(np.r_[t_body[-2:], t_body, t_body[:2]], ker, mode="valid")
    if reverse:
        spans = list(reversed(spans))
    return t_body, t_asc, spans


def circular_corr_fft(sig: np.ndarray, tmpl: np.ndarray) -> np.ndarray:
    """Normalized circular cross-correlation R[s] = corr(sig, roll(tmpl, s)) for all s."""
    a = sig - sig.mean()
    b = tmpl - tmpl.mean()
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom < 1e-8:
        return np.zeros_like(sig, dtype=np.float32)
    # corr[s] = sum_t a[t] * b[(t - s) % N] = irfft(rfft(a) * conj(rfft(b)))
    fa = np.fft.rfft(a)
    fb = np.fft.rfft(b)
    cc = np.fft.irfft(fa * np.conj(fb), n=len(sig))
    return (cc / denom).astype(np.float32)


def masked_corr(a: np.ndarray, b: np.ndarray, valid: np.ndarray) -> float:
    av = a[valid]
    bv = b[valid]
    if len(av) < 20:
        return 0.0
    ac = av - av.mean()
    bc = bv - bv.mean()
    denom = float(np.linalg.norm(ac) * np.linalg.norm(bc))
    return float(np.dot(ac, bc) / denom) if denom > 1e-8 else 0.0


def render_open_arc_barcode(
    words: list[str],
    arc_start: int,
    arc_len: int,
    ncol: int = 1440,
    gap_w: float = 1.8,
    reverse: bool = False,
    mask_word0_gallows: bool = False,
    k_start: int = 0,
) -> tuple[np.ndarray, np.ndarray, list[tuple[int, int]]]:
    """Render rotated word list (starting at k_start) across an open text-bearing arc [arc_start, arc_start+arc_len)."""
    n = len(words)
    # Word order along arc starting from k_start
    idx_ord = [(k_start + i) % n for i in range(n)]
    if reverse:
        idx_ord = list(reversed(idx_ord))
    lens = [eva_len(words[i]) for i in idx_ord]
    tot_units = sum(lens) + max(0, n - 1) * gap_w
    scale = arc_len / max(tot_units, 1.0)

    t_body = np.zeros(ncol, dtype=np.float32)
    t_asc = np.zeros(ncol, dtype=np.float32)
    spans = [(0, 0)] * n
    cur = 0.0
    xs = np.arange(ncol, dtype=np.float32)
    for orig_i, L in zip(idx_ord, lens):
        c0 = arc_start + cur * scale
        c1 = arc_start + (cur + L) * scale
        spans[orig_i] = (int(round(c0)) % ncol, int(round(c1)) % ncol)
        for c in range(int(math.floor(c0)), int(math.ceil(c1))):
            t_body[c % ncol] = 1.0
        if not (mask_word0_gallows and orig_i == 0):
            for gp in gallows_positions(words[orig_i]):
                gc = (arc_start + (cur + gp) * scale) % ncol
                sig = max(2.5, 0.45 * scale)
                d = np.minimum(np.abs(xs - gc), ncol - np.abs(xs - gc))
                t_asc = np.maximum(t_asc, np.exp(-0.5 * (d / sig) ** 2))
        cur += L + gap_w
    ker = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
    t_body = np.convolve(np.r_[t_body[-2:], t_body, t_body[:2]], ker, mode="valid")
    return t_body, t_asc, spans


def align_ring_setting(
    occluded: np.ndarray,
    i_body: np.ndarray,
    i_top: np.ndarray,
    i_bot: np.ndarray,
    words: list[str],
    setting: dict,
    reverse: bool = False,
    mask_word0_gallows: bool = False,
    n_perm: int = 200,
    seed: int = 147,
) -> dict:
    ncol = len(i_body)
    w_b = setting["w_body"]
    g_w = setting["gap_w"]
    empty_th = setting["empty"]
    valid = ~occluded

    # Zero out occluded columns in signals so FFT correlation ignores deleted drawing blobs!
    ib_v = np.where(valid, i_body, float(i_body[valid].mean()) if valid.any() else 0.0).astype(np.float32)
    it_v = np.where(valid, i_top, float(i_top[valid].mean()) if valid.any() else 0.0).astype(np.float32)
    ibo_v = np.where(valid, i_bot, float(i_bot[valid].mean()) if valid.any() else 0.0).astype(np.float32)

    # Detect ALL clean non-occluded parchment gap runs!
    empty_mask = (i_body < empty_th) & valid
    gap_runs = []
    if empty_mask.any() and not empty_mask.all():
        s0 = int(np.argmin(empty_mask))
        i = 0
        while i < ncol:
            c = (s0 + i) % ncol
            if empty_mask[c]:
                j = i
                while j < ncol and empty_mask[(s0 + j) % ncol]:
                    j += 1
                gap_runs.append(((s0 + i) % ncol, j - i))
                i = j
            else:
                i += 1
    gap_runs_sorted = sorted(gap_runs, key=lambda x: -x[1])
    big_break = None
    if gap_runs_sorted:
        g_lens = [g[1] for g in gap_runs_sorted if g[1] >= 4]
        g_med0 = float(np.median(g_lens)) if g_lens else 8.0
        if gap_runs_sorted[0][1] >= max(24, int(round(2.0 * g_med0))):
            big_break = gap_runs_sorted[0]  # (b_start, b_len)

    # Pre-excise big_break columns once for blazing-fast O(N log N) Mode B FFT correlation!
    arc_bundle = None
    if big_break is not None and (ncol - big_break[1]) >= 400:
        b_start, b_len = big_break
        arc_start = (b_start + b_len) % ncol
        arc_len = ncol - b_len
        idx_arc = (arc_start + np.arange(arc_len)) % ncol
        v_arc = valid[idx_arc]
        ib_arc = np.where(v_arc, i_body[idx_arc], float(i_body[idx_arc][v_arc].mean()) if v_arc.any() else 0.0).astype(np.float32)
        it_arc = np.where(v_arc, i_top[idx_arc], float(i_top[idx_arc][v_arc].mean()) if v_arc.any() else 0.0).astype(np.float32)
        ibo_arc = np.where(v_arc, i_bot[idx_arc], float(i_bot[idx_arc][v_arc].mean()) if v_arc.any() else 0.0).astype(np.float32)
        arc_bundle = (arc_start, arc_len, ib_arc, it_arc, ibo_arc)

    def score_words(ws: list[str]) -> tuple[float, float, int, str, str, list[tuple[int, int]]]:
        # Mode A: full-circle 360-deg FFT correlation
        tb, ta, sp_a = render_word_barcode(ws, ncol=ncol, gap_w=g_w, reverse=reverse, mask_word0_gallows=mask_word0_gallows)
        cb = circular_corr_fft(ib_v, tb)
        ct = circular_corr_fft(it_v, ta)
        cbot = circular_corr_fft(ibo_v, ta)
        rt = w_b * cb + (1.0 - w_b) * ct
        rb = w_b * cb + (1.0 - w_b) * cbot
        if float(rt.max()) >= float(rb.max()):
            R_a, ori_a = rt, "top"
        else:
            R_a, ori_a = rb, "bot"
        s_a = int(np.argmax(R_a))
        r_a = float(R_a[s_a])
        d_sep = np.minimum(np.abs(np.arange(ncol) - s_a), ncol - np.abs(np.arange(ncol) - s_a))
        r2_a = float(R_a[d_sep >= 24].max())
        spans_a = [((c0 + s_a) % ncol, (c1 + s_a) % ncol) for c0, c1 in sp_a]

        # Mode B: open-arc FFT correlation on the excised text-bearing arc [arc_start .. arc_start + arc_len)
        r_b = -9.0
        r2_b = -9.0
        s_b = 0
        ori_b = "top"
        spans_b = spans_a
        if arc_bundle is not None:
            arc_start, arc_len, ib_arc, it_arc, ibo_arc = arc_bundle
            tb_b, ta_b, sp_b0 = render_word_barcode(ws, ncol=arc_len, gap_w=g_w, reverse=reverse, mask_word0_gallows=mask_word0_gallows)
            cb_b = circular_corr_fft(ib_arc, tb_b)
            ct_b = circular_corr_fft(it_arc, ta_b)
            cbot_b = circular_corr_fft(ibo_arc, ta_b)
            rt_b = w_b * cb_b + (1.0 - w_b) * ct_b
            rb_b = w_b * cb_b + (1.0 - w_b) * cbot_b
            if float(rt_b.max()) >= float(rb_b.max()):
                R_b, ori_b = rt_b, "top"
            else:
                R_b, ori_b = rb_b, "bot"
            s_arc = int(np.argmax(R_b))
            r_b = float(R_b[s_arc])
            d_sep_b = np.minimum(np.abs(np.arange(arc_len) - s_arc), arc_len - np.abs(np.arange(arc_len) - s_arc))
            r2_b = float(R_b[d_sep_b >= 24].max())
            spans_b = [((arc_start + (c0 + s_arc) % arc_len) % ncol, (arc_start + (c1 + s_arc) % arc_len) % ncol) for c0, c1 in sp_b0]
            s_b = spans_b[0][0]

        if r_b > r_a:
            return r_b, r2_b, s_b, ori_b, "open_arc", spans_b
        return r_a, r2_a, s_a, ori_a, "closed_fft", spans_a

    r_best, r_second, best_s, ori, mode_used, word_spans = score_words(words)

    # Word-order permutation null (exact same max(Mode A, Mode B)!)
    rng = np.random.default_rng(seed)
    null_max = np.empty(n_perm, dtype=float)
    w_arr = list(words)
    for k in range(n_perm):
        perm = [w_arr[i] for i in rng.permutation(len(w_arr))]
        rp, _, _, _, _, _ = score_words(perm)
        null_max[k] = rp
    q95 = float(np.quantile(null_max, 0.95))
    z_perm = (r_best - float(null_max.mean())) / max(float(null_max.std()), 1e-5)

    locked = bool(r_best >= 0.22 and z_perm >= 2.8 and r_best > q95 and (r_best - r_second) >= 0.03)

    # Associate each CLEAN non-occluded physical gap run with the word immediately clockwise after it
    n = len(words)
    word_starts = [ws[0] for ws in word_spans]
    word_ends = [ws[1] for ws in word_spans]

    prec_gaps = np.zeros(n, dtype=float)
    prec_gap_centers = [0] * n
    for gs, glen in gap_runs:
        gmid = (gs + glen // 2) % ncol
        gend = (gs + glen) % ncol
        best_wi = 0
        best_dist = ncol + 1
        for wi in range(n):
            if not reverse:
                # Word immediately following gap clockwise has word_starts[wi] closest circularly to gend
                d1 = (word_starts[wi] - gend) % ncol
                d2 = (gend - word_starts[wi]) % ncol
                dist = min(d1, d2)
            else:
                d1 = (gs - word_ends[wi]) % ncol
                d2 = (word_ends[wi] - gs) % ncol
                dist = min(d1, d2)
            if dist < best_dist:
                best_dist = dist
                best_wi = wi
        if glen > prec_gaps[best_wi]:
            prec_gaps[best_wi] = float(glen)
            prec_gap_centers[best_wi] = int(gmid)

    k_gap = int(np.argmax(prec_gaps))
    g_max = float(prec_gaps[k_gap])
    pos_gaps = prec_gaps[prec_gaps > 0]
    g_med = float(np.median(pos_gaps)) if len(pos_gaps) > 0 else 1.0
    gap_ratio = g_max / max(g_med, 1.0)

    return {
        "locked": locked,
        "mode_used": mode_used,
        "r_best": round(r_best, 4),
        "r_second": round(r_second, 4),
        "q95": round(q95, 4),
        "z_perm": round(z_perm, 2),
        "shift_col": best_s,
        "theta_zl_deg": round(best_s * 0.25, 2),
        "ori": ori,
        "k_gap": k_gap,
        "gap_start_word": words[k_gap],
        "zl_start_word": words[0],
        "gap_max_cols": round(g_max, 1),
        "gap_med_cols": round(g_med, 1),
        "gap_ratio": round(gap_ratio, 2),
        "gap_center_deg": round(prec_gap_centers[k_gap] * 0.25, 2),
        "word_spans": word_spans,
    }


def eval_ring_4settings(
    P: np.ndarray,
    rows: np.ndarray,
    words: list[str],
    reverse: bool = False,
    mask_word0_gallows: bool = False,
    seed: int = 147,
) -> dict:
    per_s = {}
    for si, st in enumerate(SETTINGS):
        _, occ, ib, itop, ibot = extract_clean_2d_channels(P, rows, tau=st["tau"])
        per_s[st["name"]] = align_ring_setting(
            occ, ib, itop, ibot, words, st, reverse=reverse, mask_word0_gallows=mask_word0_gallows, n_perm=150, seed=seed + si * 7
        )
    locked_s = [k for k, v in per_s.items() if v["locked"]]
    n_locked = len(locked_s)
    stable = False
    consensus_word = None
    consensus_k = None
    mean_theta_zl = None
    mean_gap_ratio = None
    if n_locked >= 3:
        # Check circular shift agreement within +-8 deg (+-32 cols)
        shifts = [per_s[k]["shift_col"] for k in locked_s]
        ang = np.deg2rad(np.array(shifts) * 0.25)
        mean_ang = math.atan2(float(np.sin(ang).mean()), float(np.cos(ang).mean())) % (2 * math.pi)
        mean_deg = math.degrees(mean_ang)
        max_dev = max(min(abs(s * 0.25 - mean_deg), 360.0 - abs(s * 0.25 - mean_deg)) for s in shifts)
        # Check exact start-word agreement across >= 3 settings
        k_counts = collections.Counter(per_s[k]["k_gap"] for k in locked_s)
        top_k, top_cnt = k_counts.most_common(1)[0]
        if max_dev <= 12.0 and top_cnt >= 3:
            stable = True
            consensus_k = int(top_k)
            consensus_word = words[consensus_k]
            mean_theta_zl = round(mean_deg, 2)
            mean_gap_ratio = round(float(np.mean([per_s[k]["gap_ratio"] for k in locked_s])), 2)
    return {
        "stable_locked": stable,
        "n_settings_locked": n_locked,
        "consensus_k": consensus_k,
        "consensus_word": consensus_word,
        "zl_start_word": words[0],
        "mean_theta_zl_deg": mean_theta_zl,
        "mean_gap_ratio": mean_gap_ratio,
        "per_setting": {k: {kk: vv for kk, vv in v.items() if kk != "word_spans"} for k, v in per_s.items()},
        "s1_spans": per_s["S1_default"]["word_spans"],
    }


# =============================================================================
# Synthetic Ring Generator for Positive & Negative Controls
# =============================================================================

def synth_ring_strip(
    words: list[str],
    planted_break: bool = True,
    seed: int = 147,
) -> tuple[np.ndarray, np.ndarray, int, float]:
    """Render realistic 55x1440 grayscale parchment strip with handwriting jitter, gallows towers,
    border lines, and 2 drawing-blob intrusions. Returns (P, rows, true_start_k, true_shift_deg)."""
    rng = np.random.default_rng(seed)
    H, W = 60, 1440
    # Parchment background ~210 + smooth illumination gradient + grain
    x = np.linspace(0, 2 * math.pi, W)
    bg = 212.0 + 14.0 * np.sin(x + rng.uniform(0, 6.28)) + rng.normal(0, 4.5, (H, W))
    P = np.clip(bg, 150, 250).astype(np.float32)

    # Rotate words randomly so true start k_true is uniformly distributed (blind!)
    n = len(words)
    k_true = int(rng.integers(0, n)) if planted_break else 0
    # Build physical word widths with +-15% jitter
    base_lens = np.array([eva_len(w) for w in words], dtype=float)
    jit_lens = base_lens * rng.uniform(0.85, 1.15, size=n)
    gaps = np.full(n, 1.8, dtype=float) * rng.uniform(0.80, 1.20, size=n)
    if planted_break:
        gaps[k_true] = 5.8  # 3.2x normal gap right before word k_true!
    tot = float(jit_lens.sum() + gaps.sum())
    sc = W / tot
    shift_cols = int(rng.integers(0, W))

    # Draw ink strokes (dark ~95)
    asc_top = bool(rng.random() < 0.5)  # test BOTH inward and outward facing rings!
    # Track planted break center so distractor drawing blobs don't obliterate the planted marker itself
    break_center = None
    cur = 0.0
    for i, w in enumerate(words):
        g_start = (int(round(cur * sc)) + shift_cols) % W
        cur += gaps[i]
        c0 = int(round(cur * sc)) + shift_cols
        if planted_break and i == k_true:
            break_center = (g_start + int(round(0.5 * gaps[i] * sc))) % W
        wlen = max(4, int(round(jit_lens[i] * sc)))
        # Draw character strokes in x-height band y=20..38
        clean = re.sub(r"@\d+;", "@", w)
        cw = wlen / max(1, len(clean))
        for ci, ch in enumerate(clean):
            cx = int(round(c0 + (ci + 0.5) * cw)) % W
            # Draw vertical/curved letter body
            for dx in range(-max(1, int(cw * 0.3)), max(2, int(cw * 0.35))):
                col = (cx + dx) % W
                P[22:38, col] = np.minimum(P[22:38, col], rng.uniform(80, 120, size=16))
            # Tall gallows tower into top (6..22) or bottom (38..54) zone
            if ch in GALLOWS_CHARS:
                yr = slice(5, 23) if asc_top else slice(37, 55)
                for dx in range(-2, 3):
                    col = (cx + dx) % W
                    P[yr, col] = np.minimum(P[yr, col], rng.uniform(75, 115, size=18))
        cur += jit_lens[i]

    # Add thin horizontal border rules at y=2 and y=57 (tests 2D rule filtering!)
    P[1:4, :] = np.minimum(P[1:4, :], 115.0)
    P[56:59, :] = np.minimum(P[56:59, :], 115.0)
    # Add 2 random drawing-blob intrusions away from the planted start break (so break remains visible!)
    placed = 0
    for _ in range(40):
        if placed >= 2:
            break
        bw = int(rng.integers(110, 150))
        bx = int(rng.integers(0, W - bw))
        if break_center is not None:
            bmid = bx + bw // 2
            dist = min(abs(bmid - break_center), W - abs(bmid - break_center))
            if dist < (bw // 2 + 55):
                continue
        P[4:56, bx:bx + bw] = np.minimum(P[4:56, bx:bx + bw], 110.0)
        placed += 1

    rows = np.ones(H, dtype=bool)
    rows[:4] = False
    rows[56:] = False
    return P, rows, k_true, round(shift_cols * 0.25, 2)


def main():
    print("Loading ring corpus & caching flattened strips for 79 eligible rings...")
    rings = load_ring_corpus()
    bands = build_or_load_flat_bands()
    elig = sorted(bands.keys())
    print(f"Cached {len(elig)} eligible rings with band geometry.")

    # -------------------------------------------------------------------------
    # Control 1: PC-SYNTH-RING-MARKER (40 synthetic broken/marked rings with blobs)
    # -------------------------------------------------------------------------
    print("\n=== PC-SYNTH-RING-MARKER (n=40) ===")
    sample_lns = elig[:40]
    n_stable = 0
    n_exact_k = 0
    for i, ln in enumerate(sample_lns):
        ws = rings[ln]["w"]
        P, rows, k_true, _ = synth_ring_strip(ws, planted_break=True, seed=1000 + i)
        r = eval_ring_4settings(P, rows, ws, reverse=False, seed=2000 + i)
        if r["stable_locked"]:
            n_stable += 1
            if r["consensus_k"] == k_true:
                n_exact_k += 1
    pc1_lock_rate = n_stable / len(sample_lns)
    pc1_rec_rate = n_exact_k / len(sample_lns)
    pc1_pass = bool(pc1_lock_rate >= 0.80 and pc1_rec_rate >= 0.80)
    print(f"  Stable lock: {n_stable}/40 ({pc1_lock_rate:.3f}) | Exact start-word recovery: {n_exact_k}/40 ({pc1_rec_rate:.3f}) -> {'PASS' if pc1_pass else 'FAIL'}")

    # -------------------------------------------------------------------------
    # Control 2: NC-PERM-WORDS (40 real Voynich strips aligned to PERMUTED word lists)
    # -------------------------------------------------------------------------
    print("\n=== NC-PERM-WORDS (n=40 real strips, permuted words) ===")
    rng = np.random.default_rng(14700)
    nc_fp = 0
    for i, ln in enumerate(sample_lns):
        ws = list(rings[ln]["w"])
        perm_ws = [ws[j] for j in rng.permutation(len(ws))]
        b = bands[ln]
        r = eval_ring_4settings(b["P"], b["rows"], perm_ws, reverse=b["reverse"], seed=3000 + i)
        if r["stable_locked"]:
            nc_fp += 1
    nc2_pass = bool(nc_fp <= 2)
    print(f"  False stable locks on permuted word lists: {nc_fp}/40 ({nc_fp/40:.3f}) -> {'PASS' if nc2_pass else 'FAIL'}")

    # -------------------------------------------------------------------------
    # Control 3: NC-UNBROKEN-OTOK (40 synthetic unbroken rings, random rotation -> ot/ok at chance)
    # -------------------------------------------------------------------------
    print("\n=== NC-UNBROKEN-OTOK (n=40 synthetic unbroken rings) ===")
    obs_otok = 0
    exp_otok = 0.0
    var_otok = 0.0
    n_unbr_lock = 0
    for i, ln in enumerate(sample_lns):
        ws = list(rings[ln]["w"])
        rot = int(rng.integers(0, len(ws)))
        ws_rot = ws[rot:] + ws[:rot]
        P, rows, _, _ = synth_ring_strip(ws_rot, planted_break=False, seed=4000 + i)
        r = eval_ring_4settings(P, rows, ws_rot, reverse=False, seed=5000 + i)
        if r["stable_locked"]:
            n_unbr_lock += 1
            if r["consensus_word"].startswith(("ot", "ok")):
                obs_otok += 1
            p_r = sum(w.startswith(("ot", "ok")) for w in ws_rot) / len(ws_rot)
            exp_otok += p_r
            var_otok += p_r * (1.0 - p_r)
    z_nc3 = (obs_otok - exp_otok) / max(math.sqrt(var_otok), 1e-6) if n_unbr_lock > 0 else 0.0
    nc3_pass = bool(abs(z_nc3) < 2.0)
    print(f"  Unbroken stable locks={n_unbr_lock}/40 | ot/ok O={obs_otok} vs E={exp_otok:.2f} (z={z_nc3:+.2f}) -> {'PASS' if nc3_pass else 'FAIL'}")

    all_pass = bool(pc1_pass and nc2_pass and nc3_pass)
    out = {
        "all_passed": all_pass,
        "n_eligible_rings": len(elig),
        "pc1_synth_marker": {"pass": pc1_pass, "n_stable": n_stable, "n_exact_k": n_exact_k, "lock_rate": round(pc1_lock_rate, 4), "recovery_rate": round(pc1_rec_rate, 4)},
        "nc2_perm_words": {"pass": nc2_pass, "false_locks": nc_fp, "fpr": round(nc_fp / 40.0, 4)},
        "nc3_unbroken_otok": {"pass": nc3_pass, "n_locked": n_unbr_lock, "O": obs_otok, "E": round(exp_otok, 2), "z": round(z_nc3, 2)},
    }
    with open(OUT / "controls_147.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n=== ALL ROUND 147 CONTROLS: {'PASS' if all_pass else 'FAIL'} ===")


if __name__ == "__main__":
    main()
