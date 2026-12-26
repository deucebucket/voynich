#!/usr/bin/env python3
"""Round 126: Controls & collider pilot for ink-gap closure (issue #370).

Preregistration: scripts126/PREREG126_INK_GAP_CLOSURE.md
Runs PC-SPLIT (positive), NC-OLLANTA (uniform print negative), NC-PERM-LINE (within-line
gap-permuted negative), and NC-COLLIDER (empirical pair-conditioned gap collider check)
BEFORE computing any real Voynich ink-gap bin curves.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import json
import pathlib
import random
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common126 as C  # noqa: E402


def make_pc_split(v_s_recs, n_gaps_pool, s_gaps_pool, seed, split_rate=0.20):
    """Positive control: start from within-page word-shuffled Voynich S junctions (true G=0),
    replace `split_rate` of junctions with randomly split internal pieces of real Voynich words
    assigned narrow internal N gaps, while real word spaces get wide S gaps."""
    rng = random.Random(seed)
    # Collect words per page from real S junctions
    by_pg = collections.defaultdict(list)
    for r in v_s_recs:
        by_pg[r["page"]].append(tuple(r["wl"]))
    out = []
    for r in v_s_recs:
        pg = r["page"]
        pool_w = by_pg[pg]
        if rng.random() < split_rate:
            # Split a real word of length >= 3 at a random internal position!
            long_w = [w for w in pool_w if len(w) >= 3]
            w = rng.choice(long_w) if long_w else rng.choice(pool_w)
            if len(w) >= 3:
                k = rng.randint(1, len(w) - 1)
                wl, wr = w[:k], w[k:]
            else:
                wl, wr = rng.choice(pool_w), rng.choice(pool_w)
            g = float(rng.choice(n_gaps_pool))
        else:
            wl = rng.choice(pool_w)
            wr = rng.choice(pool_w)
            g = float(rng.choice(s_gaps_pool))
        out.append({
            "page": pg,
            "lid": r["lid"],
            "lab": "S",
            "g": g,
            "left": wl[-1],
            "right": wr[0],
            "pen_l": wl[-2] if len(wl) >= 2 else "_",
            "sec_r": wr[1] if len(wr) >= 2 else "_",
            "wl": list(wl),
            "wr": list(wr),
        })
    return out


def make_nc_perm_line(v_s_recs, g_res, seed):
    """Negative control: permute g_res values within each line (destroying gap-width link)."""
    rng = random.Random(seed)
    by_ln = collections.defaultdict(list)
    for i, r in enumerate(v_s_recs):
        by_ln[(r["page"], r["lid"])].append(i)
    scores = np.array(g_res, dtype=np.float64)
    for idxs in by_ln.values():
        if len(idxs) > 1:
            vals = [scores[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                scores[i] = v
    return scores


def make_nc_collider(v_s_recs, seed):
    """Explicit collider control: randomly pair (wl, wr) within page (true G=P=W=0!),
    then assign each synthetic pair an empirical ink gap drawn from real g | (left, right)
    (falling back to additive med_L + med_R + noise when pair count < 5). Tests whether
    conditioning on g_res alone induces spurious G decay via physical kerning interaction!"""
    rng = random.Random(seed)
    # Build empirical conditional gap tables from real S junctions
    pair_g = collections.defaultdict(list)
    left_g = collections.defaultdict(list)
    right_g = collections.defaultdict(list)
    all_g = []
    for r in v_s_recs:
        pair_g[(r["left"], r["right"])].append(r["g"])
        left_g[r["left"]].append(r["g"])
        right_g[r["right"]].append(r["g"])
        all_g.append(r["g"])
    med_all = float(np.median(all_g))
    med_l = {k: float(np.median(v)) for k, v in left_g.items()}
    med_r = {k: float(np.median(v)) for k, v in right_g.items()}
    res_pool = [r["g"] - med_l[r["left"]] - med_r[r["right"]] + med_all for r in v_s_recs]

    by_pg = collections.defaultdict(list)
    for i, r in enumerate(v_s_recs):
        by_pg[r["page"]].append(i)

    out = []
    for pg, idxs in by_pg.items():
        wls = [v_s_recs[i]["wl"] for i in idxs]
        wrs = [v_s_recs[i]["wr"] for i in idxs]
        rng.shuffle(wrs)
        for i, wl, wr in zip(idxs, wls, wrs):
            lu, ru = wl[-1], wr[0]
            pg_list = pair_g.get((lu, ru))
            if pg_list and len(pg_list) >= 5:
                g = float(rng.choice(pg_list))
            else:
                g = med_l.get(lu, med_all) + med_r.get(ru, med_all) - med_all + float(rng.choice(res_pool))
            out.append({
                "page": pg,
                "lid": v_s_recs[i]["lid"],
                "lab": "S",
                "g": g,
                "left": lu,
                "right": ru,
                "pen_l": wl[-2] if len(wl) >= 2 else "_",
                "sec_r": wr[1] if len(wr) >= 2 else "_",
                "wl": list(wl),
                "wr": list(wr),
            })
    return out


def main():
    t0 = time.time()
    print("=== Round 126 Controls & Collider Pilot (BEFORE Voynich) ===", flush=True)
    data = C.load_or_build_cache()

    v_all = data["voynich_recs"]
    v_s_all = [r for r in v_all if r["lab"] == "S" and not r["joined"]]
    v_s_anch = [r for r in v_s_all if r["anch"]]
    v_n_gaps = [r["g"] for r in v_all if r["lab"] == "N" and not r["joined"]]
    v_s_gaps = [r["g"] for r in v_s_all]
    v_g_res_all = C.residualize_gaps(v_s_all)
    att_voy = C.AttestationIndex(v_s_all)

    p_all = data["ollanta_recs"]
    p_s_all = [r for r in p_all if r["lab"] == "S" and not r["joined"]]
    p_g_res = C.residualize_gaps(p_s_all)
    att_oll = C.AttestationIndex(p_s_all)

    summary = {
        "pilot_started": time.strftime("%Y-%m-%d %H:%M:%S"),
        "counts": {
            "voynich_S_all": len(v_s_all),
            "voynich_S_anch": len(v_s_anch),
            "voynich_U_all": sum(1 for r in v_all if r["lab"] == "U" and not r["joined"]),
            "voynich_D_all": sum(1 for r in v_all if r["lab"] == "D" and not r["joined"]),
            "voynich_BRK": len(data["voynich_brk"]),
            "ollanta_S_all": len(p_s_all),
        },
        "controls": {},
    }
    print("Dataset counts:", summary["counts"], flush=True)

    # 1. NC-OLLANTA (uniform-space print negative control)
    oll_res = C.eval_5bin_curve(p_s_all, p_g_res, att_oll, n_perm=399, n_trend=399, seed=12610)
    summary["controls"]["NC-OLLANTA"] = {
        "n_S": len(p_s_all),
        "trend": oll_res["trend"],
        "bins_G_excess": [round(oll_res["bins"][f"Q{i}"]["G"]["excess"], 4) for i in range(1, 6)],
        "bins_W_excess": [round(oll_res["bins"][f"Q{i}"]["W"]["excess"], 4) for i in range(1, 6)],
        "pass_flat_G": oll_res["trend"]["G"]["perm_p_q1_gt_q5"] >= 0.05,
        "pass_flat_W": oll_res["trend"]["W"]["perm_p_q1_gt_q5"] >= 0.05,
    }
    print(f"NC-OLLANTA (n={len(p_s_all)}): G_exc={summary['controls']['NC-OLLANTA']['bins_G_excess']} "
          f"p_G={oll_res['trend']['G']['perm_p_q1_gt_q5']:.4f} "
          f"W_exc={summary['controls']['NC-OLLANTA']['bins_W_excess']} "
          f"p_W={oll_res['trend']['W']['perm_p_q1_gt_q5']:.4f}", flush=True)

    # 2. PC-SPLIT (10 seeds, positive control on Voynich-size S pool)
    runs_split = []
    for s in range(10):
        sim = make_pc_split(v_s_all, v_n_gaps, v_s_gaps, 126200 + s, split_rate=0.20)
        gres = C.residualize_gaps(sim)
        att_s = C.AttestationIndex(sim)
        r = C.eval_5bin_curve(sim, gres, att_s, n_perm=199, n_trend=199, seed=126250 + s)
        runs_split.append({
            "G_q1_q5": r["trend"]["G"]["q1_minus_q5"], "G_p": r["trend"]["G"]["perm_p_q1_gt_q5"],
            "P_q1_q5": r["trend"]["P"]["q1_minus_q5"], "P_p": r["trend"]["P"]["perm_p_q1_gt_q5"],
            "W_q1_q5": r["trend"]["W"]["q1_minus_q5"], "W_p": r["trend"]["W"]["perm_p_q1_gt_q5"],
            "G_bins": r["trend"]["G"]["excess_by_bin"],
            "P_bins": r["trend"]["P"]["excess_by_bin"],
            "W_bins": r["trend"]["W"]["excess_by_bin"],
        })
    summary["controls"]["PC-SPLIT"] = {
        "n_seeds": 10,
        "power_G": sum(x["G_p"] < 0.05 for x in runs_split) / 10,
        "power_P": sum(x["P_p"] < 0.05 for x in runs_split) / 10,
        "power_W": sum(x["W_p"] < 0.05 for x in runs_split) / 10,
        "mean_G_q1_q5": float(np.mean([x["G_q1_q5"] for x in runs_split])),
        "mean_P_q1_q5": float(np.mean([x["P_q1_q5"] for x in runs_split])),
        "mean_W_q1_q5": float(np.mean([x["W_q1_q5"] for x in runs_split])),
        "sample_G_bins": runs_split[0]["G_bins"],
    }
    print(f"PC-SPLIT: power G={summary['controls']['PC-SPLIT']['power_G']:.2f} "
          f"P={summary['controls']['PC-SPLIT']['power_P']:.2f} "
          f"W={summary['controls']['PC-SPLIT']['power_W']:.2f} "
          f"(mean dG={summary['controls']['PC-SPLIT']['mean_G_q1_q5']:.4f}, "
          f"sample G_bins={runs_split[0]['G_bins']})", flush=True)

    # 3. NC-PERM-LINE (10 seeds: real Voynich S with g_res permuted within line)
    runs_pl = []
    for s in range(10):
        sc = make_nc_perm_line(v_s_all, v_g_res_all, 126300 + s)
        r = C.eval_5bin_curve(v_s_all, sc, att_voy, n_perm=199, n_trend=199, seed=126350 + s)
        runs_pl.append({
            "G_q1_q5": r["trend"]["G"]["q1_minus_q5"], "G_p": r["trend"]["G"]["perm_p_q1_gt_q5"],
            "P_q1_q5": r["trend"]["P"]["q1_minus_q5"], "P_p": r["trend"]["P"]["perm_p_q1_gt_q5"],
            "W_q1_q5": r["trend"]["W"]["q1_minus_q5"], "W_p": r["trend"]["W"]["perm_p_q1_gt_q5"],
            "T_q1_q5": r["trend"]["TWIN"]["q1_minus_q5"], "T_p": r["trend"]["TWIN"]["perm_p_q1_gt_q5"],
        })
    summary["controls"]["NC-PERM-LINE"] = {
        "n_seeds": 10,
        "fpr_G": sum(x["G_p"] < 0.05 for x in runs_pl) / 10,
        "fpr_P": sum(x["P_p"] < 0.05 for x in runs_pl) / 10,
        "fpr_W": sum(x["W_p"] < 0.05 for x in runs_pl) / 10,
        "fpr_TWIN": sum(x["T_p"] < 0.05 for x in runs_pl) / 10,
        "mean_G_q1_q5": float(np.mean([x["G_q1_q5"] for x in runs_pl])),
        "p95_G_q1_q5": float(np.quantile([x["G_q1_q5"] for x in runs_pl], 0.95)),
    }
    print(f"NC-PERM-LINE: fpr G={summary['controls']['NC-PERM-LINE']['fpr_G']:.2f} "
          f"P={summary['controls']['NC-PERM-LINE']['fpr_P']:.2f} "
          f"W={summary['controls']['NC-PERM-LINE']['fpr_W']:.2f} "
          f"TWIN={summary['controls']['NC-PERM-LINE']['fpr_TWIN']:.2f}", flush=True)

    # 4. NC-COLLIDER (10 seeds: independent pairs within page + empirical pair-conditioned gaps!)
    runs_col = []
    for s in range(10):
        sim = make_nc_collider(v_s_all, 126400 + s)
        gres = C.residualize_gaps(sim)
        r = C.eval_5bin_curve(sim, gres, att_voy, n_perm=199, n_trend=199, seed=126450 + s)
        runs_col.append({
            "G_q1_q5": r["trend"]["G"]["q1_minus_q5"], "G_p": r["trend"]["G"]["perm_p_q1_gt_q5"],
            "P_q1_q5": r["trend"]["P"]["q1_minus_q5"], "P_p": r["trend"]["P"]["perm_p_q1_gt_q5"],
            "W_q1_q5": r["trend"]["W"]["q1_minus_q5"], "W_p": r["trend"]["W"]["perm_p_q1_gt_q5"],
            "T_q1_q5": r["trend"]["TWIN"]["q1_minus_q5"], "T_p": r["trend"]["TWIN"]["perm_p_q1_gt_q5"],
            "G_bins": r["trend"]["G"]["excess_by_bin"],
            "P_bins": r["trend"]["P"]["excess_by_bin"],
        })
    summary["controls"]["NC-COLLIDER"] = {
        "n_seeds": 10,
        "mean_G_q1_q5": float(np.mean([x["G_q1_q5"] for x in runs_col])),
        "max_G_q1_q5": float(np.max([x["G_q1_q5"] for x in runs_col])),
        "p95_G_q1_q5": float(np.quantile([x["G_q1_q5"] for x in runs_col], 0.95)),
        "mean_G_Q1": float(np.mean([x["G_bins"][0] for x in runs_col])),
        "mean_G_Q5": float(np.mean([x["G_bins"][4] for x in runs_col])),
        "mean_P_q1_q5": float(np.mean([x["P_q1_q5"] for x in runs_col])),
        "fpr_P": sum(x["P_p"] < 0.05 for x in runs_col) / 10,
        "fpr_W": sum(x["W_p"] < 0.05 for x in runs_col) / 10,
        "fpr_TWIN": sum(x["T_p"] < 0.05 for x in runs_col) / 10,
        "sample_G_bins": runs_col[0]["G_bins"],
    }
    print(f"NC-COLLIDER: mean dG(Q1-Q5)={summary['controls']['NC-COLLIDER']['mean_G_q1_q5']:.4f} "
          f"(max={summary['controls']['NC-COLLIDER']['max_G_q1_q5']:.4f}, "
          f"Q1={summary['controls']['NC-COLLIDER']['mean_G_Q1']:.4f}, Q5={summary['controls']['NC-COLLIDER']['mean_G_Q5']:.4f}) | "
          f"fpr P={summary['controls']['NC-COLLIDER']['fpr_P']:.2f} "
          f"W={summary['controls']['NC-COLLIDER']['fpr_W']:.2f} "
          f"TWIN={summary['controls']['NC-COLLIDER']['fpr_TWIN']:.2f}", flush=True)

    summary["elapsed_sec"] = round(time.time() - t0, 2)
    out_path = C.RES / "controls_pilot126.json"
    out_path.write_text(json.dumps(summary, indent=2))
    print(f"Saved {out_path} in {summary['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
