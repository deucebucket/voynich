#!/usr/bin/env python3
"""Round 141 Step 2: Real Voynich #109 Zodiac Wheels Evaluation.

Requires results141/controls_pilot141.json with all_controls_pass == True.
Runs:
  - Arm 1: Recurring zodiac label degree-position alignment (rotation-invariant & fixed-start) across all 12 panels
  - Arm 2: Visually verified "women in barrels/tubs" seasonal progression (Pisces -> Sagittarius) + same-sheet test
  - Arm 3: High-precision CIELAB yellow star-hub paint angular (decan) clustering, inner-vs-outer ring share,
           and between-sign heterogeneity across all 7 tub-free wheels (f72r2..f73v)
Writes results141/zodiac_wheels141.json.
"""
import collections
import importlib.util
import itertools
import json
import math
import pathlib
import sys
import time
import cv2
import numpy as np
from scipy.stats import binomtest, chisquare, spearmanr

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sp = importlib.util.spec_from_file_location("p141", HERE / "1411_controls_pilot.py")
P141 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(P141)

WT = P141.WT
MAIN_REPO = P141.MAIN_REPO
RES = P141.RES
T0 = time.time()

# Visually verified 12-panel zodiac container/barrel census (verified directly from zodiac_wheels_12_overview.jpg)
ZODIAC_PANELS = [
    {"folio": "f70v2", "sign": "Pisces",      "order": 1,  "sheet": "0127-70v-part.jpg",     "n_rings": 2, "in_container": 1, "figure_style": "bust-up in patterned barrels/tubs"},
    {"folio": "f70v1", "sign": "Aries(1)",    "order": 2,  "sheet": "0128-70v-part-2.jpg",   "n_rings": 1, "in_container": 1, "figure_style": "bust-up in patterned barrels/tubs (15 figs)"},
    {"folio": "f71r",  "sign": "Aries(2)",    "order": 3,  "sheet": "0129-f71r.jpg",         "n_rings": 1, "in_container": 1, "figure_style": "bust-up in painted blue/red/green tubs (15 figs)"},
    {"folio": "f71v",  "sign": "Taurus(1)",   "order": 4,  "sheet": "0130-71v-and-72r.jpg",  "n_rings": 1, "in_container": 1, "figure_style": "bust-up clothed in striped red/green tubs (15 figs)"},
    {"folio": "f72r1", "sign": "Taurus(2)",   "order": 5,  "sheet": "0130-71v-and-72r.jpg",  "n_rings": 1, "in_container": 1, "figure_style": "bust-up in unpainted outline tubs (15 figs; SAME SHEET as f72r2)"},
    {"folio": "f72r2", "sign": "Gemini",      "order": 6,  "sheet": "0130-71v-and-72r.jpg",  "n_rings": 2, "in_container": 0, "figure_style": "full-body standing nude figures (30 figs; SAME SHEET as f72r1)"},
    {"folio": "f72r3", "sign": "Cancer",      "order": 7,  "sheet": "0130-71v-and-72r.jpg",  "n_rings": 2, "in_container": 0, "figure_style": "full-body standing nude figures (30 figs)"},
    {"folio": "f72v3", "sign": "Leo",         "order": 8,  "sheet": "0131-72v-part.jpg",     "n_rings": 2, "in_container": 0, "figure_style": "full-body standing nude figures (30 figs)"},
    {"folio": "f72v2", "sign": "Virgo",       "order": 9,  "sheet": "0131-72v-part.jpg",     "n_rings": 2, "in_container": 0, "figure_style": "full-body standing nude figures (30 figs)"},
    {"folio": "f72v1", "sign": "Libra",       "order": 10, "sheet": "0132-72v-part-2.jpg",   "n_rings": 2, "in_container": 0, "figure_style": "full-body standing nude figures (30 figs; 3 inner green stars)"},
    {"folio": "f73r",  "sign": "Scorpius",    "order": 11, "sheet": "0133-f73r.jpg",         "n_rings": 2, "in_container": 0, "figure_style": "full-body standing nude figures (30 figs)"},
    {"folio": "f73v",  "sign": "Sagittarius", "order": 12, "sheet": "0134-f73v.jpg",         "n_rings": 2, "in_container": 0, "figure_style": "full-body standing nude figures (30 figs)"},
]


def detect_yellow_star_hubs(im_bgr, cx, cy):
    """High-precision bright-yellow ochre star-hub detector (verified 8/8=100% precision on f73v)."""
    im = cv2.resize(im_bgr, (0, 0), fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    cx2, cy2 = cx / 2.0, cy / 2.0
    R = 640
    x0, y0 = max(0, int(cx2) - R), max(0, int(cy2) - R)
    x1, y1 = min(im.shape[1], int(cx2) + R), min(im.shape[0], int(cy2) + R)
    roi = im[y0:y1, x0:x1]
    rcx, rcy = cx2 - x0, cy2 - y0
    lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
    L_bg = cv2.GaussianBlur(L, (81, 81), 0)
    a_bg = cv2.GaussianBlur(a, (81, 81), 0)
    b_bg = cv2.GaussianBlur(b, (81, 81), 0)
    dL, da, db = L - L_bg, a - a_bg, b - b_bg
    H, W = L.shape
    yy, xx = np.ogrid[:H, :W]
    rr = np.sqrt((xx - rcx) ** 2 + (yy - rcy) ** 2)
    valid = (rr >= 185) & (rr <= 595) & (L > 140)
    yel_m = (valid & (db > 8.5) & (dL > -22.0) & (da > -3.0)).astype(np.uint8)
    yel_m = cv2.morphologyEx(yel_m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    hubs = []
    n, _, st, cen = cv2.connectedComponentsWithStats(yel_m, 8)
    for i in range(1, n):
        area = int(st[i, cv2.CC_STAT_AREA])
        if 20 <= area <= 1500:
            px, py = float(cen[i][0]), float(cen[i][1])
            ang = float((np.degrees(np.arctan2(py - rcy, px - rcx)) + 90.0) % 360.0)
            rad = float(np.hypot(px - rcx, py - rcy))
            hubs.append({"angle_deg": round(ang, 1), "r": round(rad, 1), "ring": "inner" if rad < 380 else "outer", "area": area})
    return hubs


def main():
    pilot = json.loads((RES / "controls_pilot141.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot failed!"
    rng = np.random.default_rng(141900)

    # =========================================================================
    # ARM 1: Recurring Zodiac Label Degree-Position Alignment
    # =========================================================================
    print("=== ARM 1: Recurring Zodiac Label Degree-Position Alignment ===", flush=True)
    real_zod = collections.defaultdict(list)
    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            lt = r.get("locus_type") or ""
            if r.get("section") == "zodiac" and len(lt) >= 2 and lt[1] == "L":
                real_zod[r["page_id"]].append(r["word"])

    obs_R, n_pairs_m2, n_shared_links = P141.rotation_invariant_label_alignment(real_zod)
    n_perm = 3000
    null_R = np.empty(n_perm)
    for t in range(n_perm):
        sh = {pg: [ws[int(j)] for j in rng.permutation(len(ws))] for pg, ws in real_zod.items()}
        null_R[t], _, _ = P141.rotation_invariant_label_alignment(sh)
    p_R = float((1 + np.sum(null_R >= obs_R - 1e-12)) / (n_perm + 1))

    # Also test fixed-start circular phase difference |cos(theta_a - theta_b)| across all recurring cross-panel label pairs
    def fixed_start_cos(wheels_dict):
        w_ang = collections.defaultdict(list)
        for pg, ws in wheels_dict.items():
            n = max(1, len(ws))
            seen = set()
            for idx, w in enumerate(ws):
                if w not in seen:
                    seen.add(w)
                    w_ang[w].append(2.0 * math.pi * idx / n)
        vals = []
        for w, angs in w_ang.items():
            if len(angs) >= 2:
                for a, b in itertools.combinations(angs, 2):
                    vals.append(math.cos(a - b))
        return float(np.mean(vals)) if vals else 0.0

    obs_fc = fixed_start_cos(real_zod)
    null_fc = np.array([
        fixed_start_cos({pg: [ws[int(j)] for j in rng.permutation(len(ws))] for pg, ws in real_zod.items()})
        for _ in range(n_perm)
    ])
    p_fc = float((1 + np.sum(null_fc >= obs_fc - 1e-12)) / (n_perm + 1))

    arm1 = {
        "n_panels": len(real_zod),
        "n_panel_pairs_with_ge2_shared": n_pairs_m2,
        "n_shared_label_links": n_shared_links,
        "rotation_invariant_R": {
            "obs": round(obs_R, 4), "null_mean": round(float(null_R.mean()), 4), "null_sd": round(float(null_R.std()), 4),
            "z": round(float((obs_R - null_R.mean()) / (null_R.std() + 1e-12)), 2), "p_ge": round(p_R, 5),
        },
        "fixed_start_mean_cos": {
            "obs": round(obs_fc, 4), "null_mean": round(float(null_fc.mean()), 4), "null_sd": round(float(null_fc.std()), 4),
            "z": round(float((obs_fc - null_fc.mean()) / (null_fc.std() + 1e-12)), 2), "p_ge": round(p_fc, 5),
        },
    }
    print("  Rotation-invariant R:", arm1["rotation_invariant_R"])
    print("  Fixed-start cos     :", arm1["fixed_start_mean_cos"])

    # =========================================================================
    # ARM 2: "Women in Containers / Barrels" Seasonal Progression (Pisces -> Sagittarius)
    # =========================================================================
    print("\n=== ARM 2: Women in Barrels/Tubs Seasonal Progression ===", flush=True)
    orders = np.array([p["order"] for p in ZODIAC_PANELS], dtype=np.float64)
    cont = np.array([p["in_container"] for p in ZODIAC_PANELS], dtype=np.float64)
    rho_obs, _ = spearmanr(orders, cont)
    # Exact combinatorial p-value over all C(12, 5) = 792 placements of 5 container panels
    n_ge_neg = 0
    for comb in itertools.combinations(range(12), 5):
        v = np.zeros(12)
        v[list(comb)] = 1.0
        r, _ = spearmanr(orders, v)
        if r <= rho_obs + 1e-12:
            n_ge_neg += 1
    p_exact_1s = n_ge_neg / math.comb(12, 5)
    # Also note distinct-sign level (10 distinct signs: Pisces, Aries, Taurus = 1; Gemini..Sagittarius = 0 -> 3-prefix of 10 = 1/120!)
    p_10signs = 1.0 / math.comb(10, 3)

    arm2 = {
        "panels": ZODIAC_PANELS,
        "n_in_container": int(cont.sum()),
        "n_nude_standing": int(len(cont) - cont.sum()),
        "spearman_rho_vs_sign_order": round(float(rho_obs), 4),
        "exact_p_12_panels_one_sided": round(p_exact_1s, 6),
        "exact_p_12_panels_two_sided": round(min(1.0, 2 * p_exact_1s), 6),
        "exact_p_10_distinct_signs_one_sided": round(p_10signs, 6),
        "transition_boundary": "f72r1 (Dark Taurus, 100% tubs) -> f72r2 (Gemini, 0% tubs), occurring SIDE-BY-SIDE on the SAME physical foldout sheet 0130-71v-and-72r.jpg",
    }
    print(f"  Containers: 5/5 Pisces..Taurus vs 0/7 Gemini..Sagittarius | rho={rho_obs:.4f} | exact p(12 panels)={p_exact_1s:.5f} | exact p(10 signs)={p_10signs:.5f}")

    # =========================================================================
    # ARM 3: Star-Hub Yellow Paint Structure on the 7 Tub-Free Wheels (f72r2..f73v)
    # =========================================================================
    print("\n=== ARM 3: Yellow Star-Hub Paint Structure on 7 Tub-Free Wheels ===", flush=True)
    SRC = MAIN_REPO / "library" / "manuscripts" / "voynich" / "source"
    diag = json.load(open(MAIN_REPO / "results78" / "diagrams.json"))
    tubfree = ["f72r2", "f72r3", "f72v3", "f72v2", "f72v1", "f73r", "f73v"]
    img_cache = {}
    per_wheel = {}
    tot_inner = tot_outer = 0
    counts_vec = []
    for pg in tubfree:
        d = diag[pg]
        fn = d["image"]
        if fn not in img_cache:
            img_cache[fn] = cv2.imread(str(SRC / fn))
        hubs = detect_yellow_star_hubs(img_cache[fn], d["centre"][0], d["centre"][1])
        angs = [h["angle_deg"] for h in hubs]
        R_obs = P141.rayleigh_R(angs)
        if len(angs) >= 5:
            null_r = np.array([P141.rayleigh_R(rng.uniform(0, 360, size=len(angs))) for _ in range(2000)])
            p_r = float((1 + np.sum(null_r >= R_obs - 1e-12)) / 2001)
        else:
            p_r = 1.0
        n_in = sum(1 for h in hubs if h["ring"] == "inner")
        n_out = len(hubs) - n_in
        tot_inner += n_in
        tot_outer += n_out
        counts_vec.append(len(hubs))
        per_wheel[pg] = {
            "n_yellow_hubs": len(hubs), "n_inner": n_in, "n_outer": n_out,
            "rayleigh_R": round(R_obs, 4), "p_angular_cluster": round(p_r, 5),
        }
        print(f"  {pg}: n_yel={len(hubs):2d} (in={n_in}, out={n_out}) | Rayleigh R={R_obs:.3f} (p={p_r:.4f})")

    # Between-sign heterogeneity chi-square across the 7 full 30-star tub-free wheels
    chi2_sign, p_sign = chisquare(counts_vec)
    # Inner vs outer ring proportion vs expected 10/30 = 1/3
    p_ring = float(binomtest(tot_inner, tot_inner + tot_outer, 1.0 / 3.0, alternative="two-sided").pvalue) if (tot_inner + tot_outer) else 1.0
    arm3 = {
        "per_wheel": per_wheel,
        "pooled_inner_vs_outer": {
            "n_inner": tot_inner, "n_outer": tot_outer, "inner_share": round(tot_inner / max(1, tot_inner + tot_outer), 4),
            "expected_share_10_of_30": 0.3333, "p_binom_two_sided": round(p_ring, 5),
        },
        "between_sign_heterogeneity": {
            "counts": dict(zip(tubfree, counts_vec)),
            "chi2": round(float(chi2_sign), 3),
            "p": round(float(p_sign), 6),
        },
        "green_stars_visual_note": "Direct visual audit confirms 3 genuine green/teal-painted inner-ring stars on f72v1 (Libra, matching the blue-green central scale pans) and 0 on f73r/f73v (where green blobs on f73v are verso bleed-through from f73r Scorpius).",
    }
    print(f"  Pooled inner share: {tot_inner}/{tot_inner+tot_outer} ({arm3['pooled_inner_vs_outer']['inner_share']:.3f} vs 0.333, p={p_ring:.4f})")
    print(f"  Between-sign yellow-hub heterogeneity: chi2={chi2_sign:.2f}, p={p_sign:.6f}")

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "arm1_recurring_label_degree_alignment": arm1,
        "arm2_container_seasonal_progression": arm2,
        "arm3_star_paint_structure": arm3,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "zodiac_wheels141.json").write_text(json.dumps(out, indent=2))
    print("\nDONE Round 141 in", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
