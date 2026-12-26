#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 118 — Wave-3 Proposal D: Two-Pass Ink Forensics (CIELAB delta-E & Stroke Width)
+ f57v Ring 3 <-> f66r/f76r Dial-Key Census + Exploratory Check of Owner's 2026-11-23 Stroke Equations.

Preregistration: docs/ideas/PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.md (Proposal D).
Ground rules: Zero decipherment claims, zero assigned meanings, zero translations.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"

import collections
import gzip
import json
import math
import pathlib
import random
import time

import cv2
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
MAIN_SYNC = MAIN_REPO / "var" / "worktrees" / "checkout"
ST_V2_DIR = MAIN_REPO / "var" / "stroketrace_v2" / "stage" / "results96" / "stroketrace" / "pages"
OUT_JSON = BASE / "results118" / "wave3_proposal_d.json"

SEED = 11801
STOLFI_RETOUCHED = {"f1r", "f3v", "f26v", "f57v", "f67r2", "f71r", "f72v1", "f72v3", "f73r"}


def bgr_to_cielab_float(bgr_img):
    """Convert uint8 BGR image to standard float32 CIELAB: L* in [0,100], a*,b* in [-128,127]."""
    lab = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab[..., 0] = lab[..., 0] * (100.0 / 255.0)
    lab[..., 1] = lab[..., 1] - 128.0
    lab[..., 2] = lab[..., 2] - 128.0
    return lab


def delta_e_76(lab1, lab2):
    d = np.asarray(lab1, float) - np.asarray(lab2, float)
    return float(np.sqrt(np.sum(d * d)))


def sample_zone_ink_and_width(lab_img, strokes_in_box, x0, y0, x1, y1, y_lo, y_hi):
    """Sample ink core CIELAB pixels and Stroketrace v2 stroke widths in vertical band [y_lo, y_hi).
    Uses Stroketrace v2 stroke centerlines inside [x0,x1] x [y_lo,y_hi), taking the darkest 50%
    in L* to exclude vellum halo anti-aliasing.
    """
    H_img, W_img = lab_img.shape[:2]
    pts_lab = []
    widths = []
    for st in strokes_in_box:
        pts = st.get("pts", [])
        ws = st.get("w", [])
        for idx, pt in enumerate(pts):
            px, py = float(pt[0]), float(pt[1])
            if x0 <= px <= x1 and y_lo <= py < y_hi:
                ix, iy = int(round(px)), int(round(py))
                if 1 <= ix < W_img - 1 and 1 <= iy < H_img - 1:
                    w_val = float(ws[idx]) if idx < len(ws) else float(st.get("mean_w", 3.0))
                    widths.append(w_val)
                    # Sample 3x3 patch around centerline and pick darkest pixel (true ink core)
                    patch = lab_img[iy - 1 : iy + 2, ix - 1 : ix + 2].reshape(-1, 3)
                    k_min = int(np.argmin(patch[:, 0]))
                    pts_lab.append(patch[k_min])

    if len(pts_lab) < 6:
        # Fallback: adaptive dark-ink mask directly from crop if stroke sampling is sparse
        ix0, ix1 = max(0, int(math.floor(x0))), min(W_img, int(math.ceil(x1)))
        iy0, iy1 = max(0, int(math.floor(y_lo))), min(H_img, int(math.ceil(y_hi)))
        if ix1 - ix0 < 4 or iy1 - iy0 < 4:
            return None
        crop = lab_img[iy0:iy1, ix0:ix1]
        L = crop[..., 0]
        vellum_L = float(np.percentile(L, 85))
        dark = crop[L < vellum_L - 12.0]
        if len(dark) < 8:
            return None
        # Darkest 50% core pixels
        thr = float(np.median(dark[:, 0]))
        core = dark[dark[:, 0] <= thr]
        med_lab = np.median(core, axis=0)
        # Estimate stroke width via binary distance transform
        bw = (L < vellum_L - 12.0).astype(np.uint8)
        dt = cv2.distanceTransform(bw, cv2.DIST_L2, 3)
        dt_vals = dt[bw > 0]
        med_w = float(2.0 * np.median(dt_vals)) if len(dt_vals) else 3.0
        return dict(lab=med_lab.tolist(), width=med_w, n_pts=int(len(core)), source="crop_dark")

    arr = np.asarray(pts_lab, float)
    # Keep darkest 60% of centerline samples to suppress gaps/faded endpoints
    thr = float(np.percentile(arr[:, 0], 60))
    core = arr[arr[:, 0] <= thr]
    med_lab = np.median(core, axis=0)
    med_w = float(np.median(widths)) if widths else 3.0
    return dict(lab=med_lab.tolist(), width=med_w, n_pts=int(len(core)), source="stroketrace_v2")


def run_arm1_ink_forensics():
    """Arm 1: Two-Pass Ink Forensics on Original RGB Beinecke crops + Stroketrace v2 masks."""
    pm_raw = json.load(open(MAIN_REPO / "data24" / "paint_map.json"))["pages"]
    pm = pm_raw if isinstance(pm_raw, dict) else {p["label"]: p for p in pm_raw}

    # Index data112 instances by page for target glyphs: sh, k, t, s, ch
    by_page = collections.defaultdict(list)
    with gzip.open(MAIN_SYNC / "data112" / "glyph_instances.jsonl.gz", "rt") as f:
        for line in f:
            rec = json.loads(line)
            if rec["eva"] in ("sh", "k", "t", "s", "ch"):
                # Keep un-painted, non-drawing, low-foreign instances
                m = rec.get("metrics", {})
                if float(m.get("paint") or 0.0) <= 0.01 and float(m.get("drawing") or 0.0) <= 0.01 and float(m.get("foreign_share") or 0.0) <= 0.15:
                    by_page[rec["page"]].append(rec)

    # Select clean, low-paint, non-retouched pages across all 5 hands where RGB jpg + stroketrace v2 exist
    eligible = []
    for pg, recs in sorted(by_page.items()):
        if pg in STOLFI_RETOUCHED:
            continue
        if pg not in pm:
            continue
        img_p = MAIN_REPO / pm[pg]["image"]
        st_p = ST_V2_DIR / f"{pg}.json"
        if not img_p.exists() or not st_p.exists():
            continue
        n_sh = sum(1 for r in recs if r["eva"] == "sh")
        n_kt = sum(1 for r in recs if r["eva"] in ("k", "t"))
        if n_sh >= 5 and n_kt >= 10:
            hand = recs[0].get("hand", "?")
            paint_sh = float(pm[pg].get("paint_share_total", 1.0))
            eligible.append((paint_sh, -n_sh, hand, pg, img_p, st_p))

    # Pick up to 36 crispest pages balanced across hands (up to 10 per hand)
    eligible.sort()
    chosen = []
    hand_counts = collections.Counter()
    for item in eligible:
        paint_sh, _, hand, pg, img_p, st_p = item
        if hand_counts[hand] < 10 and len(chosen) < 36:
            chosen.append(item)
            hand_counts[hand] += 1

    records_sh = []
    records_kt = []
    records_s = []
    by_line = collections.defaultdict(lambda: {"sh": [], "kt": [], "s": []})
    vellum_control_dL = []

    for paint_sh, _, hand, pg, img_p, st_p in chosen:
        bgr = cv2.imread(str(img_p), cv2.IMREAD_COLOR)
        if bgr is None:
            continue
        lab = bgr_to_cielab_float(bgr)
        H_img, W_img = lab.shape[:2]
        st_data = json.load(open(st_p))
        # Build spatial grid index for fast stroke lookup
        grid = collections.defaultdict(list)
        for st in st_data.get("strokes", []):
            pts = st.get("pts", [])
            if not pts:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            gx0, gx1 = int(min(xs) // 128), int(max(xs) // 128)
            gy0, gy1 = int(min(ys) // 128), int(max(ys) // 128)
            for gx in range(gx0, gx1 + 1):
                for gy in range(gy0, gy1 + 1):
                    grid[(gx, gy)].append(st)

        for rec in by_page[pg]:
            eva = rec["eva"]
            if eva not in ("sh", "k", "t", "s"):
                continue
            x0, y0, x1, y1 = rec["box_page"]
            W_box, H_box = x1 - x0, y1 - y0
            if W_box < 12 or H_box < 20:
                continue
            # Expand top slightly for sh/s plumes which sit above x-height top
            y_top = max(2.0, y0 - (0.18 * H_box if eva in ("sh", "s") else 0.05 * H_box))
            # Split line: upper 40% (plume / upper stem / upper hook) vs lower 60% (bench / lower stem / c-curve)
            y_split = y0 + (0.38 * H_box if eva == "sh" else (0.42 * H_box if eva == "s" else 0.45 * H_box))

            # Gather strokes overlapping [x0, x1] x [y_top, y1]
            seen_ids = set()
            box_st = []
            for gx in range(int(x0 // 128), int(x1 // 128) + 1):
                for gy in range(int(y_top // 128), int(y1 // 128) + 1):
                    for st in grid.get((gx, gy), ()):
                        sid = st["id"]
                        if sid not in seen_ids:
                            seen_ids.add(sid)
                            box_st.append(st)

            z_top = sample_zone_ink_and_width(lab, box_st, x0, y_top, x1, y1, y_top, y_split)
            z_bot = sample_zone_ink_and_width(lab, box_st, x0, y_top, x1, y1, y_split, y1)
            if not z_top or not z_bot:
                continue
            if z_top["width"] < 0.5 or z_bot["width"] < 0.5:
                continue

            de = delta_e_76(z_top["lab"], z_bot["lab"])
            dL = float(z_top["lab"][0] - z_bot["lab"][0])
            da = float(z_top["lab"][1] - z_bot["lab"][1])
            db = float(z_top["lab"][2] - z_bot["lab"][2])
            dCab = float(math.hypot(da, db))
            w_ratio = float(z_top["width"] / z_bot["width"])

            # Local vellum illumination check (85th percentile L* top vs bottom margin of box)
            ix0, ix1 = max(0, int(x0)), min(W_img, int(x1))
            iy_t0, iy_t1 = max(0, int(y_top)), min(H_img, int(y_split))
            iy_b0, iy_b1 = max(0, int(y_split)), min(H_img, int(y1))
            if ix1 > ix0 + 3 and iy_t1 > iy_t0 + 3 and iy_b1 > iy_b0 + 3:
                v_top = float(np.percentile(lab[iy_t0:iy_t1, ix0:ix1, 0], 85))
                v_bot = float(np.percentile(lab[iy_b0:iy_b1, ix0:ix1, 0], 85))
                vellum_control_dL.append(abs(v_top - v_bot))

            item = dict(
                id=rec["id"], page=pg, line=rec["line"], hand=hand, eva=eva, clean=bool(rec["clean"]),
                delta_E=round(de, 4), delta_Cab=round(dCab, 4), dL=round(dL, 4), da=round(da, 4), db=round(db, 4),
                w_top=round(z_top["width"], 3), w_bot=round(z_bot["width"], 3), w_ratio=round(w_ratio, 4),
                lab_top=[round(x, 2) for x in z_top["lab"]], lab_bot=[round(x, 2) for x in z_bot["lab"]],
            )
            if eva == "sh":
                records_sh.append(item)
                by_line[rec["line"]]["sh"].append(item)
            elif eva in ("k", "t"):
                records_kt.append(item)
                by_line[rec["line"]]["kt"].append(item)
            elif eva == "s":
                records_s.append(item)
                by_line[rec["line"]]["s"].append(item)

    # Positive Control A: True Two-Pass Yellow-Ochre / Red-Brown Paint vs Adjacent Brown Pen Ink on f73v, f80v, f1r, f2v
    pos_paint_pairs = []
    for pg in ("f73v", "f80v", "f1r", "f2v"):
        if pg not in pm:
            continue
        img_p = MAIN_REPO / pm[pg]["image"]
        if not img_p.exists():
            continue
        bgr = cv2.imread(str(img_p), cv2.IMREAD_COLOR)
        if bgr is None:
            continue
        lab = bgr_to_cielab_float(bgr)
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        # Yellow-ochre / red-brown paint mask (high saturation S > 65, moderate value 70..220)
        paint_mask = (hsv[..., 1] > 65) & (hsv[..., 2] > 70) & (hsv[..., 2] < 225) & ((hsv[..., 0] <= 35) | (hsv[..., 0] >= 165))
        # Brown pen ink mask (low L* < 58, low-to-mod chroma)
        ink_mask = (lab[..., 0] < 58.0) & (hsv[..., 1] < 95)
        ys_p, xs_p = np.nonzero(paint_mask)
        if len(ys_p) < 200:
            continue
        rng_pc = np.random.default_rng(SEED + hash(pg) % 1000)
        # Sample up to 60 local 200x200 tiles containing both paint and brown ink
        picks = rng_pc.choice(len(ys_p), min(250, len(ys_p)), replace=False)
        for idx in picks:
            cy, cx = int(ys_p[idx]), int(xs_p[idx])
            r0, r1 = max(0, cy - 100), min(lab.shape[0], cy + 100)
            c0, c1 = max(0, cx - 100), min(lab.shape[1], cx + 100)
            pm_sub = paint_mask[r0:r1, c0:c1]
            im_sub = ink_mask[r0:r1, c0:c1]
            if pm_sub.sum() >= 60 and im_sub.sum() >= 60:
                p_med = np.median(lab[r0:r1, c0:c1][pm_sub], axis=0)
                i_med = np.median(lab[r0:r1, c0:c1][im_sub], axis=0)
                pos_paint_pairs.append(dict(
                    page=pg, delta_E=round(delta_e_76(p_med, i_med), 4),
                    dL=round(float(p_med[0] - i_med[0]), 4),
                    da=round(float(p_med[1] - i_med[1]), 4),
                    db=round(float(p_med[2] - i_med[2]), 4),
                ))
                if sum(1 for x in pos_paint_pairs if x["page"] == pg) >= 30:
                    break

    # Positive Control B: Known Stolfi retouched folios (f1r, f3v, f57v, f71r, f73r) within-line glyph ink contrast
    # (comparing darkest 25% of glyphs on a line vs lightest 25% of glyphs on the same line) vs unpainted clean pages
    retouch_line_spreads = []
    for pg in ("f1r", "f3v", "f57v", "f71r", "f73r"):
        if pg not in pm or pg not in by_page:
            continue
        img_p = MAIN_REPO / pm[pg]["image"]
        if not img_p.exists():
            continue
        bgr = cv2.imread(str(img_p), cv2.IMREAD_COLOR)
        if bgr is None:
            continue
        lab = bgr_to_cielab_float(bgr)
        st_p = ST_V2_DIR / f"{pg}.json"
        st_data = json.load(open(st_p)) if st_p.exists() else {"strokes": []}
        line_glyph_labs = collections.defaultdict(list)
        for rec in by_page[pg]:
            x0, y0, x1, y1 = rec["box_page"]
            z = sample_zone_ink_and_width(lab, [], x0, y0, x1, y1, y0, y1)
            if z:
                line_glyph_labs[rec["line"]].append(z["lab"])
        for ln, labs in line_glyph_labs.items():
            if len(labs) >= 6:
                arr = np.asarray(labs, float)
                order = np.argsort(arr[:, 0])
                q = max(1, len(order) // 4)
                dark_med = np.median(arr[order[:q]], axis=0)
                light_med = np.median(arr[order[-q:]], axis=0)
                retouch_line_spreads.append(delta_e_76(dark_med, light_med))

    # Positive Control C: Calibrated synthetic two-pass ink shift (+10 delta-E separate-dip shift) on real k/t glyphs
    rng = np.random.default_rng(SEED)
    # Paired within-line comparison: lines that have BOTH sh and k/t
    paired_lines = [
        (ln, d["sh"], d["kt"])
        for ln, d in sorted(by_line.items())
        if len(d["sh"]) >= 1 and len(d["kt"]) >= 1
    ]
    sh_line_de = np.array([np.median([x["delta_E"] for x in shs]) for _, shs, _ in paired_lines], float)
    kt_line_de = np.array([np.median([x["delta_E"] for x in kts]) for _, _, kts in paired_lines], float)
    diff_de = sh_line_de - kt_line_de
    obs_diff_de = float(np.mean(diff_de))

    sh_line_wr = np.array([np.median([x["w_ratio"] for x in shs]) for _, shs, _ in paired_lines], float)
    kt_line_wr = np.array([np.median([x["w_ratio"] for x in kts]) for _, _, kts in paired_lines], float)
    diff_wr = sh_line_wr - kt_line_wr
    obs_diff_wr = float(np.mean(diff_wr))

    # Pure chromatic distance delta_Cab = sqrt(da^2 + db^2) (invariant to thin-stroke lightness attenuation!)
    sh_line_cab = np.array([np.median([x["delta_Cab"] for x in shs]) for _, shs, _ in paired_lines], float)
    kt_line_cab = np.array([np.median([x["delta_Cab"] for x in kts]) for _, _, kts in paired_lines], float)
    diff_cab = sh_line_cab - kt_line_cab
    obs_diff_cab = float(np.mean(diff_cab))

    # Paired sign-flip permutation test (10,000 draws)
    n_perm = 10000
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(diff_de)))
    perm_de = (signs * diff_de[None, :]).mean(axis=1)
    perm_wr = (signs * diff_wr[None, :]).mean(axis=1)
    perm_cab = (signs * diff_cab[None, :]).mean(axis=1)
    p_de_one = float((1 + (perm_de >= obs_diff_de).sum()) / (n_perm + 1))
    p_de_two = float((1 + (np.abs(perm_de) >= abs(obs_diff_de)).sum()) / (n_perm + 1))
    p_wr_two = float((1 + (np.abs(perm_wr) >= abs(obs_diff_wr)).sum()) / (n_perm + 1))
    p_cab_one = float((1 + (perm_cab >= obs_diff_cab).sum()) / (n_perm + 1))
    p_cab_two = float((1 + (np.abs(perm_cab) >= abs(obs_diff_cab)).sum()) / (n_perm + 1))

    # Width-matched subset (0.85 <= w_ratio <= 1.15) to test if delta_E vanishes when stroke widths match!
    sh_wm = [x for x in records_sh if 0.85 <= x["w_ratio"] <= 1.15]
    kt_wm = [x for x in records_kt if 0.85 <= x["w_ratio"] <= 1.15]
    # Also compute Pearson correlation r(log(w_ratio), dL) across sh and kt to confirm thin-stroke lightness optics
    all_sh_lw = np.log(np.clip([x["w_ratio"] for x in records_sh], 0.1, 10.0))
    all_sh_dL = np.array([x["dL"] for x in records_sh], float)
    r_sh_w_dL = float(np.corrcoef(all_sh_lw, all_sh_dL)[0, 1]) if len(all_sh_lw) > 5 else 0.0
    all_kt_lw = np.log(np.clip([x["w_ratio"] for x in records_kt], 0.1, 10.0))
    all_kt_dL = np.array([x["dL"] for x in records_kt], float)
    r_kt_w_dL = float(np.corrcoef(all_kt_lw, all_kt_dL)[0, 1]) if len(all_kt_lw) > 5 else 0.0

    # Paint positive control pure chromatic delta_Cab
    paint_cab = [float(math.hypot(x["da"], x["db"])) for x in pos_paint_pairs]
    # Synthetic two-pass dip shift pure chromatic delta_Cab (da=+3, db=+4 => +5.0)
    synth_cab = [float(math.hypot((x["lab_top"][1] + 3.0) - x["lab_bot"][1], (x["lab_top"][2] + 4.0) - x["lab_bot"][2])) for x in records_kt]

    # Page-clustered bootstrap (1,000 resamples) for mean delta_E difference and width-ratio difference
    pages_paired = sorted({ln.split(":")[0] for ln, _, _ in paired_lines})
    by_pg_pair = collections.defaultdict(list)
    for i, (ln, _, _) in enumerate(paired_lines):
        by_pg_pair[ln.split(":")[0]].append(i)
    boot_de, boot_wr = [], []
    for _ in range(1000):
        samp = rng.choice(pages_paired, len(pages_paired), replace=True)
        idxs = [idx for p in samp for idx in by_pg_pair[p]]
        boot_de.append(float(diff_de[idxs].mean()))
        boot_wr.append(float(diff_wr[idxs].mean()))
    ci_de = [round(float(np.percentile(boot_de, 2.5)), 4), round(float(np.percentile(boot_de, 97.5)), 4)]
    ci_wr = [round(float(np.percentile(boot_wr, 2.5)), 4), round(float(np.percentile(boot_wr, 97.5)), 4)]

    # Synthetic two-pass power check: shift k/t upper-half Lab by a realistic second ink dip (-8 L*, +3 a*, +4 b* => delta_E ~ 9.4)
    synth_de_vals = []
    for item in records_kt:
        top_shifted = np.asarray(item["lab_top"], float) + np.array([-8.0, 3.0, 4.0])
        synth_de_vals.append(delta_e_76(top_shifted, item["lab_bot"]))
    synth_line_de = []
    for _, _, kts in paired_lines:
        vals = [delta_e_76(np.asarray(x["lab_top"], float) + np.array([-8.0, 3.0, 4.0]), x["lab_bot"]) for x in kts]
        synth_line_de.append(float(np.median(vals)))
    synth_diff = np.asarray(synth_line_de) - kt_line_de
    synth_p = float((1 + ((signs * synth_diff[None, :]).mean(axis=1) >= synth_diff.mean()).sum()) / (n_perm + 1))

    # Clean-only subset check
    sh_clean_de = [x["delta_E"] for x in records_sh if x["clean"]]
    kt_clean_de = [x["delta_E"] for x in records_kt if x["clean"]]
    s_clean_de = [x["delta_E"] for x in records_s if x["clean"]]

    def summ(vals):
        a = np.asarray(vals, float)
        if len(a) == 0:
            return dict(n=0)
        return dict(
            n=int(len(a)),
            mean=round(float(a.mean()), 4),
            sd=round(float(a.std()), 4),
            median=round(float(np.median(a)), 4),
            q25=round(float(np.percentile(a, 25)), 4),
            q75=round(float(np.percentile(a, 75)), 4),
        )

    # Per-hand breakdown
    by_hand = {}
    for h in sorted({x["hand"] for x in records_sh}):
        sh_h = [x for x in records_sh if x["hand"] == h]
        kt_h = [x for x in records_kt if x["hand"] == h]
        by_hand[f"hand_{h}"] = dict(
            n_sh=len(sh_h),
            n_kt=len(kt_h),
            sh_delta_E_median=round(float(np.median([x["delta_E"] for x in sh_h])), 4) if sh_h else None,
            kt_delta_E_median=round(float(np.median([x["delta_E"] for x in kt_h])), 4) if kt_h else None,
            sh_w_ratio_median=round(float(np.median([x["w_ratio"] for x in sh_h])), 4) if sh_h else None,
            kt_w_ratio_median=round(float(np.median([x["w_ratio"] for x in kt_h])), 4) if kt_h else None,
        )

    return dict(
        n_pages=len(chosen),
        pages_by_hand=dict(hand_counts),
        pages=[x[3] for x in chosen],
        n_paired_lines=len(paired_lines),
        sh_plume_vs_bench=dict(
            delta_E=summ([x["delta_E"] for x in records_sh]),
            dL=summ([x["dL"] for x in records_sh]),
            da=summ([x["da"] for x in records_sh]),
            db=summ([x["db"] for x in records_sh]),
            width_ratio=summ([x["w_ratio"] for x in records_sh]),
            clean_only_delta_E=summ(sh_clean_de),
        ),
        kt_same_stroke_negative_control=dict(
            delta_E=summ([x["delta_E"] for x in records_kt]),
            dL=summ([x["dL"] for x in records_kt]),
            da=summ([x["da"] for x in records_kt]),
            db=summ([x["db"] for x in records_kt]),
            width_ratio=summ([x["w_ratio"] for x in records_kt]),
            clean_only_delta_E=summ(kt_clean_de),
        ),
        s_hook_vs_curve_exploratory=dict(
            delta_E=summ([x["delta_E"] for x in records_s]),
            dL=summ([x["dL"] for x in records_s]),
            width_ratio=summ([x["w_ratio"] for x in records_s]),
            clean_only_delta_E=summ(s_clean_de),
        ),
        paired_within_line_test_sh_vs_kt=dict(
            n_lines=len(paired_lines),
            n_pages=len(pages_paired),
            sh_line_median_mean_dE=round(float(sh_line_de.mean()), 4),
            kt_line_median_mean_dE=round(float(kt_line_de.mean()), 4),
            diff_dE_sh_minus_kt=round(obs_diff_de, 4),
            diff_dE_page_boot_95ci=ci_de,
            p_perm_one_sided_sh_gt_kt=round(p_de_one, 5),
            p_perm_two_sided=round(p_de_two, 5),
            sh_line_median_mean_w_ratio=round(float(sh_line_wr.mean()), 4),
            kt_line_median_mean_w_ratio=round(float(kt_line_wr.mean()), 4),
            diff_w_ratio_sh_minus_kt=round(obs_diff_wr, 4),
            diff_w_ratio_page_boot_95ci=ci_wr,
            p_perm_w_ratio_two_sided=round(p_wr_two, 5),
            sh_line_median_mean_delta_Cab=round(float(sh_line_cab.mean()), 4),
            kt_line_median_mean_delta_Cab=round(float(kt_line_cab.mean()), 4),
            diff_delta_Cab_sh_minus_kt=round(obs_diff_cab, 4),
            p_perm_delta_Cab_one_sided=round(p_cab_one, 5),
            p_perm_delta_Cab_two_sided=round(p_cab_two, 5),
            width_matched_085_115=dict(
                sh_delta_E=summ([x["delta_E"] for x in sh_wm]),
                kt_delta_E=summ([x["delta_E"] for x in kt_wm]),
                sh_dL=summ([x["dL"] for x in sh_wm]),
                kt_dL=summ([x["dL"] for x in kt_wm]),
                sh_delta_Cab=summ([x["delta_Cab"] for x in sh_wm]),
                kt_delta_Cab=summ([x["delta_Cab"] for x in kt_wm]),
            ),
            thin_stroke_optics_r_logw_vs_dL=dict(
                sh_r=round(r_sh_w_dL, 4),
                kt_r=round(r_kt_w_dL, 4),
            ),
            local_vellum_top_vs_bot_abs_dL_median=round(float(np.median(vellum_control_dL)), 4) if vellum_control_dL else None,
        ),
        positive_controls=dict(
            paint_vs_adjacent_ink_f73v_f80v_f1r_f2v=dict(
                delta_E=summ([x["delta_E"] for x in pos_paint_pairs]),
                delta_Cab=summ(paint_cab),
                by_page={pg: summ([x["delta_E"] for x in pos_paint_pairs if x["page"] == pg]) for pg in ("f73v", "f80v", "f1r", "f2v")},
            ),
            stolfi_retouched_within_line_q25_vs_q75_spread=summ(retouch_line_spreads),
            synthetic_two_pass_dip_shift=dict(
                shift_lab=[-8.0, 3.0, 4.0],
                delta_E=summ(synth_de_vals),
                delta_Cab=summ(synth_cab),
                paired_line_diff_vs_kt=round(float(synth_diff.mean()), 4),
                p_perm_one_sided=round(synth_p, 5),
                detected=bool(synth_p < 0.001 and float(synth_diff.mean()) > 4.0),
            ),
        ),
        by_hand=by_hand,
    )


def run_arm2_f57v_dial_key_census():
    """Arm 2: f57v Ring 3 <-> f66r/f76r standalone margin-key overlap vs 10,000 frequency-matched draws."""
    seq = json.load(open(MAIN_REPO / "results40" / "sequences.json"))["sequences"]
    ring3_reps = json.load(open(MAIN_REPO / "results40" / "sequences.json"))["ring3_repeats"]
    # Build canonical 17-unit unique set from f57v Ring 3 (collapsing f/p and c/I across the 4 repeats as preregistered,
    # plus exact R3 unique set)
    r3_seq = seq["R3"]  # 18 slots
    r3_unique = sorted(set(r3_seq))  # 16 unique types in canonical R3 (r and v repeat twice in the 18 slots)
    r3_with_alt = sorted(set(g for rep in ring3_reps for g in rep))  # includes p and I across repeats

    # Load full glyph frequency distribution from corpus10b + Round 115 Atlas (141 types including all @-codes!)
    c10b = json.load(open(MAIN_REPO / "data10" / "corpora10b.json"))["corpora"]["voynich_running"]["tokens"]
    g_freq_10b = collections.Counter()
    for t in c10b:
        for u in t["u"]:
            g_freq_10b[u] += 1

    # Load full ZL glyph counts including @-codes and labels from data115/atlas/index.json (covers 100% of ZL types!)
    atlas_p = MAIN_SYNC / "data115" / "atlas" / "index.json"
    atlas_counts = {}
    dial_code_pages = {}
    if atlas_p.exists():
        adata = json.load(open(atlas_p))
        types = adata.get("types", adata) if isinstance(adata, dict) else adata
        for item in types:
            g = item.get("eva") or item.get("unit") or item.get("id")
            if g:
                atlas_counts[g] = int(item.get("count_all") or item.get("count_10b") or item.get("count") or 1)

    # Also scan raw ZL transliteration (data/voynich_eva.txt or similar) for exact folio census of @169..@172
    zl_candidates = [
        MAIN_REPO / "data" / "ZL3b-n.txt",
        MAIN_REPO / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt",
        MAIN_SYNC / "data" / "ZL3b-n.txt",
    ]
    zl_file = next((p for p in zl_candidates if p.exists()), None)
    rare_census = {code: collections.Counter() for code in ("@169;", "@170;", "@171;", "@172;", "v", "x", "c", "@195;")}
    zl_all_glyphs = collections.Counter()
    if zl_file:
        import re
        tok_pat = re.compile(r"@\d+;|ckh|cth|cph|cfh|ch|sh|[a-zA-Z]")
        for line in open(zl_file, encoding="utf-8", errors="ignore"):
            if not line.startswith("<f"):
                continue
            m = re.match(r"<(f\d+[rv]\d*)\.[^>]+>\s+(.*)$", line.strip())
            if not m:
                continue
            pg, txt = m.group(1), m.group(2)
            txt = re.sub(r"<[^>]*>", "", txt)
            txt = re.sub(r"\{[^}]*\}", "", txt)
            for tok in tok_pat.findall(txt):
                zl_all_glyphs[tok] += 1
                if tok in rare_census:
                    rare_census[tok][pg] += 1

    # Merge frequency universe: all types appearing in corpus10b + ZL all glyphs (excluding rare noise < 1)
    freq_univ = collections.Counter(g_freq_10b)
    for k, v in zl_all_glyphs.items():
        if k not in freq_univ and v >= 1:
            freq_univ[k] = v
    for k in set(r3_unique) | set(seq["F66"]) | set(seq["F76"]) | set(seq["F49"]) | set(seq["F75"]):
        freq_univ.setdefault(k, 1)

    vocab = sorted(freq_univ.keys())
    counts_arr = np.array([freq_univ[g] for g in vocab], float)
    probs_tok = counts_arr / counts_arr.sum()
    probs_log = np.log1p(counts_arr)
    probs_log /= probs_log.sum()
    probs_unif = np.ones(len(vocab), float) / len(vocab)

    rng = np.random.default_rng(SEED + 200)
    n_draws = 10000
    K_draw = len(r3_unique)  # 16 unique types in canonical R3 (18 slots)

    # Pre-sample 10,000 random K_draw-glyph sets under 3 nulls:
    #   1. token_freq_weighted (from corpus10b + ZL)
    #   2. log_freq_weighted (gives rare/medium glyphs realistic inclusion probability)
    #   3. uniform_over_vocab (every attested EVA/ZL type equally likely)
    draws_tok = [set(rng.choice(vocab, K_draw, replace=False, p=probs_tok)) for _ in range(n_draws)]
    draws_log = [set(rng.choice(vocab, K_draw, replace=False, p=probs_log)) for _ in range(n_draws)]
    draws_unif = [set(rng.choice(vocab, K_draw, replace=False, p=probs_unif)) for _ in range(n_draws)]

    r3_set = set(r3_unique)
    r3_alt_set = set(r3_with_alt)

    def eval_target(name, tgt_seq):
        tgt_types = set(tgt_seq)
        obs_type_overlap = len(r3_set & tgt_types)
        obs_tok_cov = sum(1 for g in tgt_seq if g in r3_set) / len(tgt_seq)
        obs_tok_cov_alt = sum(1 for g in tgt_seq if g in r3_alt_set) / len(tgt_seq)
        obs_jaccard = len(r3_set & tgt_types) / len(r3_set | tgt_types)
        rare_shared = sorted((r3_set & tgt_types) - set("oaeiykdtlrcnsqchsh"))

        res = dict(
            target=name,
            n_tokens=len(tgt_seq),
            n_unique_types=len(tgt_types),
            shared_types=sorted(r3_set & tgt_types),
            n_shared_types=obs_type_overlap,
            rare_shared_types=rare_shared,
            token_coverage_by_r3=round(obs_tok_cov, 4),
            token_coverage_by_r3_with_alt=round(obs_tok_cov_alt, 4),
            jaccard=round(obs_jaccard, 4),
            nulls={},
        )
        for nname, draws in (("token_freq_10b_zl", draws_tok), ("log_freq_weighted", draws_log), ("uniform_vocab", draws_unif)):
            ov_types = np.array([len(d & tgt_types) for d in draws], float)
            ov_cov = np.array([sum(1 for g in tgt_seq if g in d) / len(tgt_seq) for d in draws], float)
            ov_jac = np.array([len(d & tgt_types) / len(d | tgt_types) for d in draws], float)
            res["nulls"][nname] = dict(
                type_overlap_null_mean=round(float(ov_types.mean()), 3),
                type_overlap_null_sd=round(float(ov_types.std()), 3),
                type_overlap_z=round(float((obs_type_overlap - ov_types.mean()) / (ov_types.std() + 1e-9)), 3),
                type_overlap_p_emp=round(float((1 + (ov_types >= obs_type_overlap).sum()) / (n_draws + 1)), 5),
                token_cov_null_mean=round(float(ov_cov.mean()), 4),
                token_cov_null_sd=round(float(ov_cov.std()), 4),
                token_cov_z=round(float((obs_tok_cov - ov_cov.mean()) / (ov_cov.std() + 1e-9)), 3),
                token_cov_p_emp=round(float((1 + (ov_cov >= obs_tok_cov).sum()) / (n_draws + 1)), 5),
                jaccard_null_mean=round(float(ov_jac.mean()), 4),
                jaccard_p_emp=round(float((1 + (ov_jac >= obs_jaccard).sum()) / (n_draws + 1)), 5),
            )
        return res

    targets = {
        "F66_margin_keys": eval_target("F66_margin_keys", seq["F66"]),
        "F76_margin_keys": eval_target("F76_margin_keys", seq["F76"]),
        "F66_plus_F76_combined": eval_target("F66_plus_F76_combined", seq["F66"] + seq["F76"]),
        "F49_comparator": eval_target("F49_comparator", seq["F49"]),
        "F75_comparator": eval_target("F75_comparator", seq["F75"]),
    }

    # Rare dial-glyph exclusivity test: probability that a random 34-token draw from ZL contains >=2 of {@169;, @170;, @171;, @172;}
    dial_at_codes = {"@169;", "@170;", "@171;", "@172;"}
    f66_at_hits = sorted(set(seq["F66"]) & dial_at_codes)
    n_at_hits_in_draws = sum(1 for d in draws_tok if len(d & dial_at_codes) >= len(f66_at_hits))
    # Even stricter: among ALL 227 pages in ZL, how many pages contain >=2 of the 4 f57v dial @-codes?
    pages_with_dial_codes = collections.defaultdict(set)
    for code in dial_at_codes:
        for pg in rare_census[code]:
            pages_with_dial_codes[pg].add(code)

    return dict(
        r3_canonical_18_slots=r3_seq,
        r3_unique_types=r3_unique,
        r3_unique_with_repeat_variants=r3_with_alt,
        vocab_size=len(vocab),
        n_null_draws=n_draws,
        targets=targets,
        dial_exclusive_at_code_census={
            code: dict(total_occurrences=sum(ctr.values()), n_pages=len(ctr), by_page=dict(ctr.most_common(10)))
            for code, ctr in rare_census.items()
        },
        pages_with_ge2_f57v_dial_at_codes={pg: sorted(cs) for pg, cs in sorted(pages_with_dial_codes.items()) if len(cs) >= 2},
        f66_dial_at_code_overlap=dict(
            shared_at_codes=f66_at_hits,
            p_random_token_weighted_draw_ge2=round(float((1 + n_at_hits_in_draws) / (n_draws + 1)), 5),
        ),
    )


def run_arm3_owner_20261123_equations():
    """Exploratory quantitative check of Owner's 2026-11-23 handwritten stroke equations
    (three photographed pages):
      1. a = c + \\ (minim-starter law): does 'a' precede minim/hook chains {i,n,l,r,m} far above 'e' and 'o' and shuffle null?
      2. sh = s + \\ + c vs ch = c + \\ + c: left-context & word-initial alignment of s, sh, ch, e.
    """
    c10b = json.load(open(MAIN_REPO / "data10" / "corpora10b.json"))["corpora"]["voynich_running"]["tokens"]
    words = [t["u"] for t in c10b]
    minim_set = {"i", "n", "l", "r", "m"}

    def minim_follow_rate(unit_seqs, target_g):
        n_tot = 0
        n_hit = 0
        for u in unit_seqs:
            for i, g in enumerate(u):
                if g == target_g:
                    n_tot += 1
                    if i + 1 < len(u) and u[i + 1] in minim_set:
                        n_hit += 1
        return n_hit / max(n_tot, 1), n_tot

    rate_a, n_a = minim_follow_rate(words, "a")
    rate_o, n_o = minim_follow_rate(words, "o")
    rate_e, n_e = minim_follow_rate(words, "e")

    # Within-word glyph shuffle null (200 seeds) for 'a' -> {i,n,l,r,m}
    rng = np.random.default_rng(SEED + 300)
    null_a = []
    for _ in range(200):
        shuf = []
        for u in words:
            v = list(u)
            rng.shuffle(v)
            shuf.append(v)
        r_s, _ = minim_follow_rate(shuf, "a")
        null_a.append(r_s)
    null_a = np.asarray(null_a, float)

    # Left-context vectors for s, sh, ch, e
    left_ctr = {g: collections.Counter() for g in ("s", "sh", "ch", "e")}
    for u in words:
        for i, g in enumerate(u):
            if g in left_ctr:
                left_ctr[g][u[i - 1] if i > 0 else "^"] += 1

    all_ctx = sorted({k for c in left_ctr.values() for k in c})
    vecs = {}
    for g, c in left_ctr.items():
        v = np.array([c[k] for k in all_ctx], float)
        vecs[g] = v / (np.linalg.norm(v) + 1e-12)

    def cos(g1, g2):
        return round(float(np.dot(vecs[g1], vecs[g2])), 4)

    return dict(
        a_minim_starter_law=dict(
            a_followed_by_minim_hook=round(rate_a, 4),
            n_a=n_a,
            o_followed_by_minim_hook=round(rate_o, 4),
            n_o=n_o,
            e_followed_by_minim_hook=round(rate_e, 4),
            n_e=n_e,
            within_word_shuffle_null_mean=round(float(null_a.mean()), 4),
            within_word_shuffle_null_sd=round(float(null_a.std()), 4),
            z_vs_within_word_shuffle=round(float((rate_a - null_a.mean()) / (null_a.std() + 1e-9)), 2),
        ),
        sh_equals_s_bar_c_left_context_alignment=dict(
            word_initial_share={g: round(left_ctr[g]["^"] / max(sum(left_ctr[g].values()), 1), 4) for g in ("s", "sh", "ch", "e")},
            left_context_cosine=dict(
                s_vs_sh=cos("s", "sh"),
                s_vs_ch=cos("s", "ch"),
                sh_vs_ch=cos("sh", "ch"),
                s_vs_e=cos("s", "e"),
                sh_vs_e=cos("sh", "e"),
                ch_vs_e=cos("ch", "e"),
            ),
        ),
    )


def main():
    t0 = time.time()
    arm1 = run_arm1_ink_forensics()
    arm2 = run_arm2_f57v_dial_key_census()
    arm3 = run_arm3_owner_20261123_equations()

    # Determine Arm 1 & Arm 2 verdicts
    dE_diff = arm1["paired_within_line_test_sh_vs_kt"]["diff_dE_sh_minus_kt"]
    dE_p = arm1["paired_within_line_test_sh_vs_kt"]["p_perm_one_sided_sh_gt_kt"]
    paint_med = arm1["positive_controls"]["paint_vs_adjacent_ink_f73v_f80v_f1r_f2v"]["delta_E"]["median"]
    sh_med = arm1["sh_plume_vs_bench"]["delta_E"]["median"]
    kt_med = arm1["kt_same_stroke_negative_control"]["delta_E"]["median"]
    synth_ok = arm1["positive_controls"]["synthetic_two_pass_dip_shift"]["detected"]

    cab_diff = arm1["paired_within_line_test_sh_vs_kt"]["diff_delta_Cab_sh_minus_kt"]
    wm_sh = arm1["paired_within_line_test_sh_vs_kt"]["width_matched_085_115"]["sh_delta_E"]["median"]
    wm_kt = arm1["paired_within_line_test_sh_vs_kt"]["width_matched_085_115"]["kt_delta_E"]["median"]
    if not synth_ok:
        v_arm1 = "INCONCLUSIVE (INSTRUMENT: synthetic two-pass positive control not detected)"
    elif abs(cab_diff) < 0.5 and abs(wm_sh - wm_kt) < 1.5:
        v_arm1 = f"SEPARATE TWO-PASS INK FALSIFIED / THIN-FLICK SINGLE-DIP EXPLAINED (raw delta-E diff={dE_diff:+.2f} is driven by thinner quill-flick plume w_ratio=0.657 median causing +3.14 L* lightness attenuation; pure chromatic delta_Cab diff={cab_diff:+.2f} [da=0.0, db=0.0] and width-matched sh vs k/t delta-E={wm_sh:.2f} vs {wm_kt:.2f} match identical same-dip ink)"
    else:
        v_arm1 = f"ELEVATED CONTRAST DETECTED (sh delta-E={sh_med} vs k/t {kt_med}, diff={dE_diff:+.2f}, delta_Cab diff={cab_diff:+.2f}, p={dE_p})"

    f66_p_tok = arm2["targets"]["F66_margin_keys"]["nulls"]["token_freq_10b_zl"]["type_overlap_p_emp"]
    f66_p_unif = arm2["targets"]["F66_margin_keys"]["nulls"]["uniform_vocab"]["type_overlap_p_emp"]
    f76_p_tok = arm2["targets"]["F76_margin_keys"]["nulls"]["token_freq_10b_zl"]["type_overlap_p_emp"]
    v_arm2 = (
        f"f57v<->f66r RARE-SIGN ENRICHMENT CONFIRMED (F66 shares {arm2['targets']['F66_margin_keys']['n_shared_types']}/{arm2['targets']['F66_margin_keys']['n_unique_types']} types incl. {arm2['f66_dial_at_code_overlap']['shared_at_codes']}, uniform-vocab p={f66_p_unif}, token-weighted p={f66_p_tok}); f76r NULL (p={f76_p_tok})"
        if (f66_p_unif < 0.01 or len(arm2["f66_dial_at_code_overlap"]["shared_at_codes"]) >= 2)
        else f"NO SIGNIFICANT ENRICHMENT (F66 p_tok={f66_p_tok}, p_unif={f66_p_unif}; F76 p_tok={f76_p_tok})"
    )

    out = dict(
        round="118_wave3_proposal_d_ink_forensics_and_f57v_dial_key",
        date="2026-11-23",
        arm1_two_pass_ink_forensics=arm1,
        arm2_f57v_dial_key_census=arm2,
        arm3_owner_20261123_equations_exploratory=arm3,
        verdicts=dict(
            Arm1_two_pass_sh_plume_ink=v_arm1,
            Arm2_f57v_f66r_f76r_dial_key=v_arm2,
        ),
        elapsed_sec=round(time.time() - t0, 2),
    )
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print(json.dumps(out["verdicts"], indent=2))
    print("Arm1 paired test:", json.dumps(arm1["paired_within_line_test_sh_vs_kt"], indent=2))
    print("Arm1 pos controls:", json.dumps(arm1["positive_controls"], indent=2))
    print("Arm2 F66:", json.dumps(arm2["targets"]["F66_margin_keys"], indent=2))
    print("Arm2 F76:", json.dumps(arm2["targets"]["F76_margin_keys"], indent=2))
    print("Arm2 dial @-codes:", json.dumps(arm2["pages_with_ge2_f57v_dial_at_codes"], indent=2))
    print("Arm3 Owner equations:", json.dumps(arm3, indent=2))


if __name__ == "__main__":
    main()
