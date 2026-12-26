#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 130 shared utilities: read-only clean crop loader (cached in var/r130/),
sharp fixed-orientation registered shape metrics (D_reg and D_head),
and cho+X contextual analysis helpers.

Ownership: READ-ONLY on scripts95/ and results95/. Never writes outside var/r130/ and results130/.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import importlib.util
import json
import math
import pathlib
import pickle
import sys
import numpy as np
import cv2

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
CACHE_DIR = MAIN_REPO / "var" / "r130"
CROP_CACHE = CACHE_DIR / "crops_r130.pkl"

CAND_PRIMARY = ("m", "l", "r", "y", "g")
CAND_EXT = ("m", "l", "r", "y", "g", "d", "n", "s")
EXCLUDE = {"f_flatbar", "f_hook", "p_flatbar", "p_hook", "t_flatbar", "t_hook"}
SINGLE_EX = [
    "at131", "at136", "at137", "at145", "at147", "at153", "at154", "at155",
    "at156", "at161", "at163", "at166", "at174", "at181", "at185", "at186",
    "at188", "at189", "at200", "at203", "at204", "at244",
]
SEED_SPLIT = 130500
MAX_TRAIN = 50
MAX_HELD = 25
MIN_MEMBERS = 8
TOPK_CLASS = 10

CANVAS = 64
INNER = 48
PAD = (CANVAS - INNER) // 2  # 8 px


def _load_helper_modules():
    """Import read-only helpers from WT, repointing gitignored R17/R22 caches to MAIN_REPO."""
    for p in (str(WT / "tools" / "glyphs"), str(WT / "tools"), str(WT / "scripts95")):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec_ph = importlib.util.spec_from_file_location("ph130", WT / "tools" / "glyphs" / "pair_hudd.py")
    ph = importlib.util.module_from_spec(spec_ph)
    sys.modules["ph130"] = ph
    spec_ph.loader.exec_module(ph)

    spec_m = importlib.util.spec_from_file_location("m951_ro", WT / "scripts95" / "951_masters.py")
    m951 = importlib.util.module_from_spec(spec_m)
    sys.modules["m951_ro"] = m951
    spec_m.loader.exec_module(m951)
    # Repoint gitignored R17/R22 caches to MAIN_REPO (read-only)
    m951.E.R17 = MAIN_REPO / "results17"
    m951.E.R22 = MAIN_REPO / "results22"
    m951.E.R26 = MAIN_REPO / "results26"
    m951.E.R28 = MAIN_REPO / "results28"
    if hasattr(m951.K, "C") and hasattr(m951.K.C, "E"):
        m951.K.C.E.R17 = MAIN_REPO / "results17"
        m951.K.C.E.R22 = MAIN_REPO / "results22"
    return ph, m951


def build_or_load_crops():
    """Extract clean real crops for the 22 glyph classes into MAIN_REPO/var/r130/crops_r130.pkl.
    Also extracts the aligned m crop of `dam` on f54r:11 if present.
    Never modifies scripts95/ or results95/.
    """
    if CROP_CACHE.exists():
        with open(CROP_CACHE, "rb") as fh:
            return pickle.load(fh)

    ph, m951 = _load_helper_modules()
    K = m951.K
    E = m951.E
    C = K.C

    pm = K.page_meta()
    recs, _, _, _ = C.aligned_records_with_index()

    rng = np.random.default_rng(SEED_SPLIT)
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    f54r_l11_recs = []
    for r in recs:
        if r.get("page") == "f54r" and str(r.get("line", "")).endswith(":11"):
            f54r_l11_recs.append(r)
        u = r["unit"]
        if u.startswith("@") or u in ("b", "j", "c", "h", "'", "x", "v"):
            continue
        hand = pm.get(r["page"], ("?",))[0]
        by[u][hand].append(r)

    # Hand-balanced sample up to ~160 candidates per class so >=75 clean crops survive
    by_page = collections.defaultdict(list)
    for u, hs in sorted(by.items()):
        tot = sum(len(v) for v in hs.values())
        if tot < 20:
            continue
        name = K.UNIT_NAME.get(u, u)
        if name in EXCLUDE or name.startswith("para_"):
            continue
        per_hand = max(25, int(math.ceil(180 / max(1, len(hs)))))
        for h, rs in sorted(hs.items()):
            if len(rs) > per_hand:
                idxs = sorted(rng.choice(len(rs), per_hand, replace=False))
                rs = [rs[i] for i in idxs]
            for r in rs:
                by_page[r["page"]].append((name, r, dict(hand=h, section=pm.get(r["page"], ("?", "?"))[1])))

    # Reference shapes for clean-filter scoring (read-only)
    refs = {}
    for u in by:
        name = K.UNIT_NAME.get(u, u)
        if name in EXCLUDE or name.startswith("para_"):
            continue
        ref = m951.v2_ref(name)
        ref_sk = K.thin(ref) if ref is not None else None
        ref_far = K.dil(ref, 6) if ref is not None else None
        refs[name] = (ref, ref_sk, ref_far)

    clean_by_cls = collections.defaultdict(list)
    for page, items in sorted(by_page.items()):
        for name, r, extra in items:
            try:
                c, fl = K.crop_any(r)
            except Exception:
                continue
            if c is None or c.max() <= 0:
                continue
            m = E.clean_patch(c, xh_canvas=K.XH)
            if (m > 0.5).sum() < 30:
                continue
            ref, ref_sk, ref_far = refs.get(name, (None, None, None))
            _, parts, _, _ = m951.score_crop(m, c, fl, ref, ref_sk, ref_far)
            is_clean = (
                not (fl.get("clipped") or fl.get("interline") or fl.get("boxcut"))
                and (parts["coverage"] is None or parts["coverage"] >= 0.6)
            )
            if is_clean:
                meta = dict(page=page, line=r.get("line"), box=[int(v) for v in r["box"]],
                            hand=extra["hand"], section=extra["section"], word=r.get("word"))
                clean_by_cls[name].append((m > 0.5, meta))

    # Also crop f54r:11 m (from `dam`) if available
    f54r_dam_m = []
    for r in f54r_l11_recs:
        if r.get("unit") == "m":
            try:
                c, fl = K.crop_any(r)
                if c is not None and c.max() > 0:
                    m = E.clean_patch(c, xh_canvas=K.XH)
                    if (m > 0.5).sum() >= 25:
                        f54r_dam_m.append((m > 0.5, dict(page=r["page"], line=r.get("line"),
                                                         word=r.get("word"), box=[int(v) for v in r["box"]])))
            except Exception:
                pass

    # Deterministic train/held-out split
    rng2 = np.random.default_rng(SEED_SPLIT)
    classes = {}
    for name in sorted(clean_by_cls):
        cc = clean_by_cls[name]
        idx = rng2.permutation(len(cc)).tolist()
        nh = min(MAX_HELD, len(cc) // 3)
        held = [cc[i] for i in idx[:nh]]
        mem = [cc[i] for i in idx[nh:nh + MAX_TRAIN]]
        if len(mem) >= MIN_MEMBERS:
            classes[name] = {"members": mem, "held": held, "n_clean": len(cc)}

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    payload = {"classes": classes, "f54r_dam_m": f54r_dam_m}
    with open(CROP_CACHE, "wb") as fh:
        pickle.dump(payload, fh)
    return payload


try:
    from skimage.morphology import skeletonize as _sk_skeletonize
except Exception:
    _sk_skeletonize = None


def zhang_suen_thin(mask):
    """Fast 1-px skeleton via OpenCV ximgproc or skimage.morphology.skeletonize, else pair_hudd zhang_suen."""
    m = (mask > 0).astype(np.uint8)
    if m.sum() == 0:
        return np.zeros_like(m, dtype=bool)
    if hasattr(cv2, "ximgproc") and hasattr(cv2.ximgproc, "thinning"):
        sk = cv2.ximgproc.thinning(m * 255) > 0
        if sk.any():
            return sk
    if _sk_skeletonize is not None:
        sk = _sk_skeletonize(m > 0)
        if sk.any():
            return sk
    ph, _ = _load_helper_modules()
    sk = ph.S.zhang_suen(m > 0)
    return sk if sk.any() else (m > 0)


def tight_crop(mask):
    ys, xs = np.nonzero(mask > 0)
    if len(ys) == 0:
        return np.ones((4, 4), dtype=bool)
    return (mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > 0)


def fit_to_canvas(mask, canvas=CANVAS, inner=INNER):
    """Aspect-ratio-preserving fit of tight ink box inside `inner x inner` centered in `canvas x canvas`."""
    tc = tight_crop(mask)
    h, w = tc.shape
    scale = inner / float(max(h, w))
    nh = max(1, int(round(h * scale)))
    nw = max(1, int(round(w * scale)))
    res = cv2.resize(tc.astype(np.uint8) * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 90
    if not res.any():
        res = cv2.resize(tc.astype(np.uint8) * 255, (nw, nh), interpolation=cv2.INTER_LINEAR) > 64
    out = np.zeros((canvas, canvas), dtype=bool)
    y0 = (canvas - nh) // 2
    x0 = (canvas - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = res
    return out, (y0, x0, nh, nw)


def compute_ori_field(sk_bool, sigma_pre=0.9, sigma_post=2.0):
    """4-channel unsigned stroke-tangent orientation field (0, 45, 90, 135 deg) from 1-px skeleton."""
    img = cv2.GaussianBlur(sk_bool.astype(np.float32), (0, 0), sigma_pre)
    gx = cv2.Sobel(img, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(img, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    # Gradient is normal to stroke; tangent is rotated by 90 deg, unsigned mod pi
    ang = (np.arctan2(gy, gx) + math.pi / 2.0) % math.pi  # [0, pi)
    # Soft bilinear binning into 4 orientation channels: 0, pi/4, pi/2, 3*pi/4
    bins = ang / (math.pi / 4.0)  # [0, 4)
    b0 = np.floor(bins).astype(np.int32) % 4
    b1 = (b0 + 1) % 4
    w1 = (bins - np.floor(bins)).astype(np.float32)
    w0 = 1.0 - w1
    H, W = sk_bool.shape
    ori = np.zeros((4, H, W), dtype=np.float32)
    for c in range(4):
        ch = np.where(b0 == c, mag * w0, 0.0) + np.where(b1 == c, mag * w1, 0.0)
        ori[c] = cv2.GaussianBlur(ch.astype(np.float32), (0, 0), sigma_post)
    return ori


def make_rep(mask):
    """Canonical 64x64 fixed-orientation representation for D_reg and D_head."""
    can, bbox = fit_to_canvas(mask, CANVAS, INNER)
    sk = zhang_suen_thin(can)
    if not sk.any():
        sk = can.copy()
    sk_u8 = sk.astype(np.uint8)
    dt = cv2.distanceTransform(1 - sk_u8, cv2.DIST_L2, 3).astype(np.float32)
    k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    sk_dil = cv2.dilate(sk_u8, k5) > 0
    ori = compute_ori_field(sk)
    norm = float(np.linalg.norm(ori)) + 1e-8
    ori_unit = ori / norm
    sk_pts = np.argwhere(sk).astype(np.int32)
    # Row widths of tight mask for tail detection
    ys, xs = np.nonzero(can)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    return {
        "can": can,
        "bbox": (y0, x0, y1 - y0 + 1, x1 - x0 + 1),
        "sk": sk,
        "sk_pts": sk_pts,
        "dt": dt,
        "sk_dil": sk_dil,
        "ori": ori,
        "ori_unit": ori_unit,
        "tight": tight_crop(mask),
    }


def make_scaled_template(tight_mask, scale):
    """Create a tight scaled template for D_head (fit max-dim to round(INNER * scale))."""
    h, w = tight_mask.shape
    target_max = max(8, int(round(INNER * scale)))
    z = target_max / float(max(h, w))
    nh = max(4, int(round(h * z)))
    nw = max(4, int(round(w * z)))
    # Pad by 6 px so Sobel/Gaussian orientation field has clean borders
    pad = 6
    res = cv2.resize(tight_mask.astype(np.uint8) * 255, (nw, nh), interpolation=cv2.INTER_AREA) > 90
    if not res.any():
        res = cv2.resize(tight_mask.astype(np.uint8) * 255, (nw, nh), interpolation=cv2.INTER_LINEAR) > 64
    H, W = nh + 2 * pad, nw + 2 * pad
    can = np.zeros((H, W), dtype=bool)
    can[pad:pad + nh, pad:pad + nw] = res
    sk = zhang_suen_thin(can)
    if not sk.any():
        sk = can.copy()
    sk_u8 = sk.astype(np.uint8)
    dt = cv2.distanceTransform(1 - sk_u8, cv2.DIST_L2, 3).astype(np.float32)
    ori = compute_ori_field(sk)
    norm = float(np.linalg.norm(ori)) + 1e-8
    sk_pts = np.argwhere(sk).astype(np.int32)
    k7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    supp = cv2.dilate(sk_u8, k7) > 0
    return {
        "scale": scale,
        "H": H, "W": W, "pad": pad, "nh": nh, "nw": nw,
        "sk": sk, "sk_pts": sk_pts, "dt": dt, "ori": ori, "ori_norm": norm, "supp": supp,
    }


def shift_array_2d(arr, dy, dx, fill=0.0):
    """Shift a 2D array by (dy, dx): out[y, x] = arr[y - dy, x - dx]."""
    H, W = arr.shape
    out = np.full((H, W), fill, dtype=arr.dtype)
    y0_dst = max(0, dy); y1_dst = min(H, H + dy)
    x0_dst = max(0, dx); x1_dst = min(W, W + dx)
    y0_src = y0_dst - dy; y1_src = y1_dst - dy
    x0_src = x0_dst - dx; x1_src = x1_dst - dx
    if y1_dst > y0_dst and x1_dst > x0_dst:
        out[y0_dst:y1_dst, x0_dst:x1_dst] = arr[y0_src:y1_src, x0_src:x1_src]
    return out


def d_reg_pair(rep_q, rep_t):
    """Full-glyph fixed-orientation registered distance D_reg(Q, T)."""
    oq = rep_q["ori_unit"]
    ot = rep_t["ori_unit"]
    best_sim = -1.0
    best_d = (0, 0)
    # Coarse search step 2 in [-6..+6]
    for dy in (-6, -4, -2, 0, 2, 4, 6):
        y0_q = max(0, -dy); y1_q = min(CANVAS, CANVAS - dy)
        y0_t = y0_q + dy; y1_t = y1_q + dy
        for dx in (-6, -4, -2, 0, 2, 4, 6):
            x0_q = max(0, -dx); x1_q = min(CANVAS, CANVAS - dx)
            x0_t = x0_q + dx; x1_t = x1_q + dx
            sim = float(np.sum(oq[:, y0_q:y1_q, x0_q:x1_q] * ot[:, y0_t:y1_t, x0_t:x1_t]))
            if sim > best_sim:
                best_sim = sim
                best_d = (dy, dx)
    # Fine search +-1 around best
    by, bx = best_d
    for dy in range(max(-7, by - 1), min(8, by + 2)):
        y0_q = max(0, -dy); y1_q = min(CANVAS, CANVAS - dy)
        y0_t = y0_q + dy; y1_t = y1_q + dy
        for dx in range(max(-7, bx - 1), min(8, bx + 2)):
            x0_q = max(0, -dx); x1_q = min(CANVAS, CANVAS - dx)
            x0_t = x0_q + dx; x1_t = x1_q + dx
            sim = float(np.sum(oq[:, y0_q:y1_q, x0_q:x1_q] * ot[:, y0_t:y1_t, x0_t:x1_t]))
            if sim > best_sim:
                best_sim = sim
                best_d = (dy, dx)
    dy, dx = best_d
    # Shift Q by (dy, dx) to align with T
    pq = rep_q["sk_pts"]
    qy = np.clip(pq[:, 0] + dy, 0, CANVAS - 1)
    qx = np.clip(pq[:, 1] + dx, 0, CANVAS - 1)
    d_q2t = float(rep_t["dt"][qy, qx].mean())

    pt = rep_t["sk_pts"]
    ty = np.clip(pt[:, 0] - dy, 0, CANVAS - 1)
    tx = np.clip(pt[:, 1] - dx, 0, CANVAS - 1)
    d_t2q = float(rep_q["dt"][ty, tx].mean())

    d_ch = 0.5 * (d_q2t + d_t2q) / 12.0
    d_ori = max(0.0, 1.0 - best_sim)

    sk_q_s = shift_array_2d(rep_q["sk"], dy, dx, fill=False)
    sk_q_dil_s = shift_array_2d(rep_q["sk_dil"], dy, dx, fill=False)
    hit_q = float((sk_q_s & rep_t["sk_dil"]).sum()) / max(1, int(sk_q_s.sum()))
    hit_t = float((rep_t["sk"] & sk_q_dil_s).sum()) / max(1, int(rep_t["sk"].sum()))
    soft_iou = 0.5 * (hit_q + hit_t)
    d_iou = 1.0 - soft_iou

    return float(0.45 * d_ch + 0.35 * d_ori + 0.20 * d_iou)


def d_reg_to_class_batch(rep_q, class_reps, exclude_idx=None):
    """Vectorized D_reg(Q, T_i) against all templates in a class (5-10x faster than Python loop)."""
    N = len(class_reps["reps"])
    oq = rep_q["ori_unit"]  # (4, 64, 64)
    ot_stack = class_reps["ori_stack"]  # (N, 4, 64, 64)

    # Coarse shift search vectorized across all N templates at once
    best_sim = np.full(N, -1.0, dtype=np.float32)
    best_dy = np.zeros(N, dtype=np.int32)
    best_dx = np.zeros(N, dtype=np.int32)
    for dy in (-6, -4, -2, 0, 2, 4, 6):
        y0_q = max(0, -dy); y1_q = min(CANVAS, CANVAS - dy)
        y0_t = y0_q + dy; y1_t = y1_q + dy
        for dx in (-6, -4, -2, 0, 2, 4, 6):
            x0_q = max(0, -dx); x1_q = min(CANVAS, CANVAS - dx)
            x0_t = x0_q + dx; x1_t = x1_q + dx
            sims = np.einsum("chw,nchw->n", oq[:, y0_q:y1_q, x0_q:x1_q], ot_stack[:, :, y0_t:y1_t, x0_t:x1_t])
            better = sims > best_sim
            best_sim[better] = sims[better]
            best_dy[better] = dy
            best_dx[better] = dx

    pq = rep_q["sk_pts"]
    q_sk = rep_q["sk"]
    q_dil = rep_q["sk_dil"]
    q_dt = rep_q["dt"]
    reps = class_reps["reps"]
    out = np.full(N, np.inf, dtype=np.float32)

    # Shortlist top-18 by coarse oriented similarity (since agg_topk uses k=10) -> ~3-5x speedup, identical top-10!
    cand_sims = best_sim.copy()
    if exclude_idx is not None and 0 <= exclude_idx < N:
        cand_sims[exclude_idx] = -2.0
    n_short = min(N, max(TOPK_CLASS + 8, 18))
    if n_short < N:
        short_idxs = np.argpartition(cand_sims, -n_short)[-n_short:]
    else:
        short_idxs = np.arange(N)

    for i in short_idxs:
        i = int(i)
        if i == exclude_idx:
            continue
        by, bx = int(best_dy[i]), int(best_dx[i])
        bs = float(best_sim[i])
        ot = ot_stack[i]
        for dy in range(max(-7, by - 1), min(8, by + 2)):
            y0_q = max(0, -dy); y1_q = min(CANVAS, CANVAS - dy)
            y0_t = y0_q + dy; y1_t = y1_q + dy
            for dx in range(max(-7, bx - 1), min(8, bx + 2)):
                x0_q = max(0, -dx); x1_q = min(CANVAS, CANVAS - dx)
                x0_t = x0_q + dx; x1_t = x1_q + dx
                sim = float(np.sum(oq[:, y0_q:y1_q, x0_q:x1_q] * ot[:, y0_t:y1_t, x0_t:x1_t]))
                if sim > bs:
                    bs = sim
                    by, bx = dy, dx
        rt = reps[i]
        qy = np.clip(pq[:, 0] + by, 0, CANVAS - 1)
        qx = np.clip(pq[:, 1] + bx, 0, CANVAS - 1)
        d_q2t = float(rt["dt"][qy, qx].mean())
        pt = rt["sk_pts"]
        ty = np.clip(pt[:, 0] - by, 0, CANVAS - 1)
        tx = np.clip(pt[:, 1] - bx, 0, CANVAS - 1)
        d_t2q = float(q_dt[ty, tx].mean())
        d_ch = 0.5 * (d_q2t + d_t2q) / 12.0
        d_ori = max(0.0, 1.0 - bs)
        sk_q_s = shift_array_2d(q_sk, by, bx, fill=False)
        sk_q_dil_s = shift_array_2d(q_dil, by, bx, fill=False)
        hit_q = float((sk_q_s & rt["sk_dil"]).sum()) / max(1, int(sk_q_s.sum()))
        hit_t = float((rt["sk"] & sk_q_dil_s).sum()) / max(1, int(rt["sk"].sum()))
        d_iou = 1.0 - 0.5 * (hit_q + hit_t)
        out[i] = 0.45 * d_ch + 0.35 * d_ori + 0.20 * d_iou
    return out


HEAD_SCALES = (0.50, 0.65, 0.80, 0.95, 1.05)


def prepare_head_query(rep_q):
    """Pad Q's 64x64 canvas by 16 px on each side (to 96x96) so scaled templates can slide freely via matchTemplate."""
    p = 16
    H = CANVAS + 2 * p
    ori_pad = np.pad(rep_q["ori"], ((0, 0), (p, p), (p, p)), mode="constant")
    sk_pad = np.pad(rep_q["sk"], ((p, p), (p, p)), mode="constant")
    can_pad = np.pad(rep_q["can"], ((p, p), (p, p)), mode="constant")
    dt_pad = cv2.distanceTransform(1 - sk_pad.astype(np.uint8), cv2.DIST_L2, 3).astype(np.float32)
    sk_pts = np.argwhere(sk_pad).astype(np.int32)
    y0, x0, hq, wq = rep_q["bbox"]
    return {
        "pad": p, "H": H,
        "ori_pad": ori_pad, "sk_pad": sk_pad, "can_pad": can_pad,
        "dt_pad": dt_pad, "sk_pts": sk_pts,
        "y_top": y0 + p, "y_bot": y0 + hq + p, "x_left": x0 + p, "x_right": x0 + wq + p,
        "hq": hq, "wq": wq,
    }


def d_head_pair(hq, scaled_templates):
    """Scale-registered descender-tolerant head/body distance D_head(Q, T).
    Searches over scales s in HEAD_SCALES and all placements (y, x) via cv2.matchTemplate.
    Allows an extra narrow downward descender below T's bottom without penalty, while penalizing
    unexplained ink inside T's head/body band OR wide non-descender lower bodies.
    """
    best_d = 9.99
    ori_q = hq["ori_pad"]
    dt_q = hq["dt_pad"]
    pts_q = hq["sk_pts"]
    can_q = hq["can_pad"]
    y_top_q = hq["y_top"]
    y_bot_q = hq["y_bot"]
    wq = hq["wq"]

    # Upper-half width of Q (where the head sits if there's a descender)
    mid_y = y_top_q + max(6, hq["hq"] // 2)
    ys_u, xs_u = np.nonzero(can_q[y_top_q:mid_y + 1, :])
    w_q_upper = int(xs_u.max() - xs_u.min() + 1) if len(xs_u) else wq

    for tmpl in scaled_templates:
        th, tw = tmpl["H"], tmpl["W"]
        nh, nw = tmpl["nh"], tmpl["nw"]
        s = tmpl["scale"]
        # Prevent degenerate tiny-template hiding inside a much taller/wider glyph when no descender exists:
        # require template ink box to fit inside padded canvas
        if th > hq["H"] or tw > hq["H"]:
            continue
        # MatchTemplate sum over 4 orientation channels
        corr = cv2.matchTemplate(ori_q[0], tmpl["ori"][0], cv2.TM_CCORR)
        for c in range(1, 4):
            corr += cv2.matchTemplate(ori_q[c], tmpl["ori"][c], cv2.TM_CCORR)
        # Anchor search: T's top ink (y + pad) must sit near Q's top (within +-10 px)
        # because a descender extends DOWNWARD from the body, not upward!
        y_min = max(0, y_top_q - tmpl["pad"] - 10)
        y_max = min(corr.shape[0] - 1, y_top_q - tmpl["pad"] + 12)
        if y_max < y_min:
            continue
        sub = corr[y_min:y_max + 1, :]
        iy_rel, ix = np.unravel_index(int(np.argmax(sub)), sub.shape)
        iy = y_min + int(iy_rel)
        ix = int(ix)

        # 1) Template -> Query skeleton Chamfer
        t_pts = tmpl["sk_pts"]
        d_t2q = float(dt_q[iy + t_pts[:, 0], ix + t_pts[:, 1]].mean()) / (12.0 * s)

        # 2) Determine whether pixels below T's bottom (y_cut) look like a genuine downward descender tail
        #    (narrower than 0.65 * max(w_q_upper, nw)) vs a wide lower glyph body!
        y_cut = iy + tmpl["pad"] + nh + 3
        below_pts = pts_q[pts_q[:, 0] > y_cut]
        ignore_below = False
        if len(below_pts) > 0:
            # Check horizontal spread of ink below y_cut
            below_slice = can_q[min(hq["H"] - 1, y_cut):y_bot_q + 1, :]
            if below_slice.any():
                # Median active row width below y_cut
                row_widths = []
                for row in below_slice:
                    xs_r = np.nonzero(row)[0]
                    if len(xs_r):
                        row_widths.append(int(xs_r[-1] - xs_r[0] + 1))
                med_tail_w = float(np.median(row_widths)) if row_widths else 0.0
                # Also total horizontal bounding width of tail
                _, xs_b = np.nonzero(below_slice)
                span_tail_w = int(xs_b.max() - xs_b.min() + 1) if len(xs_b) else 0
                ref_w = max(10, w_q_upper, nw)
                if med_tail_w <= 0.55 * ref_w and span_tail_w <= 0.72 * ref_w:
                    ignore_below = True

        if ignore_below:
            q_eval_pts = pts_q[pts_q[:, 0] <= y_cut]
        else:
            q_eval_pts = pts_q
        if len(q_eval_pts) == 0:
            q_eval_pts = pts_q

        # Query (head or full) -> Template skeleton Chamfer
        # Inside template box use tmpl["dt"]; outside use exact Euclidean distance to nearest box border + border dt
        ry = q_eval_pts[:, 0] - iy
        rx = q_eval_pts[:, 1] - ix
        cy = np.clip(ry, 0, th - 1)
        cx = np.clip(rx, 0, tw - 1)
        out_dist = np.hypot(ry - cy, rx - cx)
        d_q2t = float((tmpl["dt"][cy, cx] + out_dist).mean()) / (12.0 * s)

        # 3) Local orientation cosine on the active head region (inside template box, plus Q energy in head)
        q_patch = ori_q[:, iy:iy + th, ix:ix + tw]
        dot = float(np.sum(q_patch * tmpl["ori"]))
        if ignore_below:
            # Normalize Q's orientation energy strictly over y <= y_cut
            q_head_energy = float(np.sum(ori_q[:, :min(hq["H"], y_cut + 1), :] ** 2))
        else:
            q_head_energy = float(np.sum(ori_q ** 2))
        cos_ori = dot / (tmpl["ori_norm"] * math.sqrt(q_head_energy + 1e-8) + 1e-8)
        d_ori = max(0.0, 1.0 - cos_ori)

        d = 0.35 * d_t2q + 0.25 * d_q2t + 0.40 * d_ori
        if d < best_d:
            best_d = d
    return float(best_d)


def plant_descender(mask, xh=48):
    """Identical synthetic descender control to Round 110 (scripts110/1120_t3_shapes.py):
    adds a vertical descender of length 1.0 * xh from the bottom-right third of the glyph."""
    m = (mask > 0).astype(np.uint8).copy()
    ys, xs = np.nonzero(m)
    if len(ys) == 0:
        return m > 0
    x0, x1 = int(xs.min()), int(xs.max())
    reg = xs >= x0 + 2 * (x1 - x0) / 3.0
    if not reg.any():
        reg = np.ones_like(xs, dtype=bool)
    yb = int(ys[reg].max())
    xb = int(round(float(xs[reg][ys[reg] == yb].mean())))
    # Ensure canvas has enough vertical space below yb for +xh
    need_h = yb + int(xh) + 12
    if need_h > m.shape[0]:
        m = np.pad(m, ((0, need_h - m.shape[0]), (0, 0)), mode="constant")
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    sk = zhang_suen_thin(m > 0)
    pen = max(2, int(round(2.0 * float(np.median(dt[sk]))))) if sk.any() else 4
    cv2.line(m, (xb, yb), (xb, yb + int(xh)), 1, thickness=pen)
    return m > 0


BANK_CACHE = CACHE_DIR / "bank130.pkl"


def build_class_bank(classes, max_head_templates=20):
    """Precompute D_reg and D_head representations for all 22 classes (cached in var/r130/bank130.pkl)."""
    if BANK_CACHE.exists():
        with open(BANK_CACHE, "rb") as fh:
            return pickle.load(fh)
    bank = {}
    for cls, info in sorted(classes.items()):
        mem_reps = [make_rep(m) for m, _ in info["members"]]
        held_reps = [make_rep(m) for m, _ in info["held"]]
        ori_stack = np.stack([r["ori_unit"] for r in mem_reps], axis=0)
        n_ht = min(max_head_templates, len(mem_reps))
        head_tmpls = [
            [make_scaled_template(mem_reps[i]["tight"], s) for s in HEAD_SCALES]
            for i in range(n_ht)
        ]
        head_queries_mem = [prepare_head_query(mem_reps[i]) for i in range(n_ht)]
        bank[cls] = {
            "reps": mem_reps,
            "ori_stack": ori_stack,
            "held_reps": held_reps,
            "held_masks": [m for m, _ in info["held"]],
            "head_tmpls": head_tmpls,
            "head_queries_mem": head_queries_mem,
            "n_ht": n_ht,
            "n_clean": info["n_clean"],
        }
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with open(BANK_CACHE, "wb") as fh:
        pickle.dump(bank, fh)
    return bank


def agg_topk(dists, k=TOPK_CLASS):
    v = dists[np.isfinite(dists)]
    if len(v) == 0:
        return float("inf")
    kk = min(k, len(v))
    return float(np.median(np.partition(v, kk - 1)[:kk]))


def score_d_reg_profile(rep_q, bank, med, thr, loo):
    sq = {}
    for cls, cb in bank.items():
        d = d_reg_to_class_batch(rep_q, cb)
        sq[cls] = agg_topk(d)
    ti = {c: sq[c] / med[c] for c in sq}
    return {
        "s_q": sq,
        "TI": ti,
        "inside": {c: bool(sq[c] <= thr[c]) for c in sq},
        "pct_members": {c: float((loo[c] < sq[c]).mean()) for c in sq},
        "nearest": min(sq, key=sq.get),
        "nearest_by_TI": min(ti, key=ti.get),
        "top6": sorted(sq, key=sq.get)[:6],
        "top6_TI": sorted(ti, key=ti.get)[:6],
    }


def score_d_head_profile(rep_q, bank, med, thr, loo, k_head=8):
    hq = prepare_head_query(rep_q)
    sq = {}
    for cls, cb in bank.items():
        ds = np.array([d_head_pair(hq, tmpls) for tmpls in cb["head_tmpls"]], dtype=np.float32)
        sq[cls] = agg_topk(ds, k=min(k_head, len(ds)))
    ti = {c: sq[c] / med[c] for c in sq}
    return {
        "s_q": sq,
        "TI": ti,
        "inside": {c: bool(sq[c] <= thr[c]) for c in sq},
        "pct_members": {c: float((loo[c] < sq[c]).mean()) for c in sq},
        "nearest": min(sq, key=sq.get),
        "nearest_by_TI": min(ti, key=ti.get),
        "top6": sorted(sq, key=sq.get)[:6],
        "top6_TI": sorted(ti, key=ti.get)[:6],
    }


def load_context_corpus():
    """Load ZL-derived eva_words.jsonl grouped by line_id."""
    by_line = collections.defaultdict(list)
    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            by_line[r["line_id"]].append(r)
    return by_line
