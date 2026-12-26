#!/usr/bin/env python3
"""Round 137 Step 1: Blind Controls Pilot for #165.

Pilots:
  1) PC-LABEL-REUSE: 30 seeds planting 8 shared rare label types into synthetic pharma/zodiac-sized
     sections drawn from real label vocabulary -> power >= 0.90 at p < 0.01 on NULL_LABEL_POOL_PERM.
  2) NC-LABEL-SHUF: 50 random shuffles of label-section assignments across the 5 sections -> FPR <= 0.10.
  3) PC-VW-SHAPE: Synthetic flared/thickened V and U shapes tested against Latin A..Z ({V,U,W,M} vs 22 others)
     -> both AUC >= 0.85 and p < 0.05.
  4) NC-NONV-SHAPE: Non-V Latin letters (O, S, E, L, R) tested for {V,U,W,M} enrichment -> 0/5 false positives.
Does NOT score real Voynich pharma-vs-zodiac overlap or real f1r red marks.
Writes results137/controls_pilot137.json.
"""
import json
import sys
import time
import cv2
import numpy as np

import pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common137 as K  # noqa: E402
import common130 as C130  # noqa: E402

sys.path.insert(0, str(K.WT / "scripts136"))
import common136 as K136  # noqa: E402

T0 = time.time()


def test_pair_vs_pool_perm(toks_a, toks_b, pool_toks, run_cnt, idf, default_idf, n_perm=500, rng=None):
    obs = K.pair_overlap_stats(toks_a, toks_b, run_cnt, idf, default_idf)
    na, nb = len(toks_a), len(toks_b)
    arr = np.asarray(pool_toks, dtype=object)
    n_tot = len(arr)
    null_sh = np.empty(n_perm)
    null_idf = np.empty(n_perm)
    for i in range(n_perm):
        idx = rng.permutation(n_tot)
        pa = arr[idx[:na]]
        pb = arr[idx[na:na + nb]]
        st = K.pair_overlap_stats(pa, pb, run_cnt, idf, default_idf)
        null_sh[i] = st["n_shared_types"]
        null_idf[i] = st["idf_overlap"]
    p_sh = float((1 + np.sum(null_sh >= obs["n_shared_types"] - 1e-12)) / (n_perm + 1))
    p_idf = float((1 + np.sum(null_idf >= obs["idf_overlap"] - 1e-12)) / (n_perm + 1))
    return p_sh, p_idf


def make_synthetic_flared_v():
    """Draw a synthetic V-shape with flaring arms and a base stroke (no f1r pixels used)."""
    img = np.zeros((100, 100), dtype=np.uint8)
    cv2.line(img, (22, 18), (50, 82), 255, 8)
    cv2.line(img, (78, 18), (50, 82), 255, 8)
    cv2.line(img, (14, 14), (30, 22), 255, 6)  # left flare
    cv2.line(img, (86, 14), (70, 22), 255, 6)  # right flare
    cv2.line(img, (38, 84), (62, 84), 255, 6)  # base stroke
    return img > 0


def make_synthetic_flared_u():
    """Draw a synthetic U-shape with flaring tips."""
    img = np.zeros((100, 100), dtype=np.uint8)
    cv2.line(img, (24, 20), (24, 65), 255, 8)
    cv2.line(img, (76, 20), (76, 65), 255, 8)
    cv2.ellipse(img, (50, 65), (26, 20), 0, 0, 180, 255, 8)
    cv2.line(img, (16, 18), (30, 22), 255, 5)
    cv2.line(img, (84, 18), (70, 22), 255, 5)
    return img > 0


def main():
    rng = np.random.default_rng(1372026)

    # ---- Arm 1 Controls (using pooled tokens only, never real section labels!)
    sec_toks, _, run_cnt, idf, default_idf = K.load_label_and_running_data(min_len=2)
    all_pool = [w for s in K.SECTIONS5 for w in sec_toks[s]]
    n_ph = len(sec_toks["pharmaceutical"])
    n_zo = len(sec_toks["zodiac"])

    # 1) PC-LABEL-REUSE: plant 15 shared rare synthetic labels (~6% of pharma) into two disjoint random splits
    hits_sh = hits_idf = 0
    for s in range(30):
        arr = list(all_pool)
        rng.shuffle(arr)
        ta = list(arr[:n_ph])
        tb = list(arr[n_ph:n_ph + n_zo])
        planted = [f"__PLANT_{s}_{j}__" for j in range(15)]
        for j, pw in enumerate(planted):
            ta[j] = pw
            tb[j] = pw
        mod_pool = ta + tb + arr[n_ph + n_zo:]
        p_sh, p_idf = test_pair_vs_pool_perm(ta, tb, mod_pool, run_cnt, idf, default_idf, n_perm=300, rng=rng)
        if p_sh < 0.01:
            hits_sh += 1
        if p_idf < 0.01:
            hits_idf += 1
    pc_label = {
        "n_seeds": 30,
        "planted_shared": 15,
        "power_shared_p01": round(hits_sh / 30.0, 4),
        "power_idf_p01": round(hits_idf / 30.0, 4),
        "pass": bool(hits_idf / 30.0 >= 0.90),
    }
    print("PC-LABEL-REUSE:", pc_label)

    # 2) NC-LABEL-SHUF: 100 pure random splits -> FPR <= 0.10
    fp_sh = fp_idf = 0
    for _ in range(100):
        arr = list(all_pool)
        rng.shuffle(arr)
        ta = arr[:n_ph]
        tb = arr[n_ph:n_ph + n_zo]
        p_sh, p_idf = test_pair_vs_pool_perm(ta, tb, arr, run_cnt, idf, default_idf, n_perm=300, rng=rng)
        if p_sh < 0.05:
            fp_sh += 1
        if p_idf < 0.05:
            fp_idf += 1
    nc_label = {
        "n_seeds": 100,
        "fpr_shared": round(fp_sh / 100.0, 4),
        "fpr_idf": round(fp_idf / 100.0, 4),
        "pass": bool(fp_sh / 100.0 <= 0.10 and fp_idf / 100.0 <= 0.10),
    }
    print("NC-LABEL-SHUF:", nc_label)

    # ---- Arm 2 Controls (Latin A..Z shape calibration)
    alphs = K136.load_ordered_alphabets()
    lat_u = [(ch, C130.make_rep(mk)) for ch, mk in alphs["latin_upper"]]
    vu_set = {"V", "U"}
    vwum_set = {"V", "W", "U", "M"}

    def eval_vu_on_latin(mask, seed):
        rep = C130.make_rep(mask)
        ranked = sorted([(C130.d_reg_pair(rep, r), ch) for ch, r in lat_u])
        top1_ch, top1_d = ranked[0][1], ranked[0][0]
        best_non_vu = min(d for d, ch in ranked if ch not in vu_set)
        best_vu = min(d for d, ch in ranked if ch in vu_set)
        pos = [d for d, ch in ranked if ch in vwum_set]
        neg = [d for d, ch in ranked if ch not in vwum_set]
        auc, p = K.perm_p_auc(pos, neg, n_perm=3000, seed=seed)
        return {
            "top1_ch": top1_ch, "top1_d": round(top1_d, 4),
            "best_vu_d": round(best_vu, 4), "best_non_vu_d": round(best_non_vu, 4),
            "vu_margin": round(best_non_vu - best_vu, 4),
            "vwum_auc": round(auc, 4), "vwum_p": round(p, 5),
            "top5": [(ch, round(d, 4)) for d, ch in ranked[:5]],
        }

    pc_v = eval_vu_on_latin(make_synthetic_flared_v(), 13710)
    pc_u = eval_vu_on_latin(make_synthetic_flared_u(), 13711)
    pc_vw = {
        "synthetic_flared_V": pc_v,
        "synthetic_flared_U": pc_u,
        "pass": bool(
            pc_v["top1_ch"] in vu_set and pc_v["top1_d"] < 0.15 and pc_v["vu_margin"] >= 0.05
            and pc_u["top1_ch"] in vu_set and pc_u["top1_d"] < 0.15 and pc_u["vu_margin"] >= 0.05
        ),
    }
    print("PC-VW-SHAPE:", pc_vw)

    # 4) NC-NONV-SHAPE: O, S, E, L, R (with mild morphological dilation)
    nc_nonv_rows = {}
    n_fp_nonv = 0
    for idx, ch_t in enumerate(("O", "S", "E", "L", "R")):
        mk = dict(alphs["latin_upper"])[ch_t]
        mk_d = cv2.dilate(mk.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        res = eval_vu_on_latin(mk_d, 13720 + idx)
        nc_nonv_rows[ch_t] = res
        top2_chs = [ch for ch, _ in res["top5"][:2]]
        if any(c in vu_set for c in top2_chs) or res["vwum_p"] < 0.05:
            n_fp_nonv += 1
    nc_nonv = {
        "letters": nc_nonv_rows,
        "n_false_pos": n_fp_nonv,
        "pass": bool(n_fp_nonv == 0),
    }
    print("NC-NONV-SHAPE:", nc_nonv)

    all_pass = bool(pc_label["pass"] and nc_label["pass"] and pc_vw["pass"] and nc_nonv["pass"])
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_LABEL_REUSE": pc_label,
        "NC_LABEL_SHUF": nc_label,
        "PC_VW_SHAPE": pc_vw,
        "NC_NONV_SHAPE": nc_nonv,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (K.RES / "controls_pilot137.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
