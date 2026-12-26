#!/usr/bin/env python3
"""Round 126: Real Voynich ink-gap distance curve for G, P, W, and TWIN (issue #370).

Preregistration: scripts126/PREREG126_INK_GAP_CLOSURE.md
MUST only be run AFTER scripts126/1261_controls_pilot.py passes control & collider checks.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common126 as C  # noqa: E402


def eval_pool(name, s_recs, u_recs, d_recs, brk_recs, att_idx, n_perm=499, n_trend=499, seed=12600):
    g_raw = np.array([r["g"] for r in s_recs], dtype=np.float64)
    g_res = C.residualize_gaps(s_recs)

    curve_res = C.eval_5bin_curve(s_recs, g_res, att_idx, n_perm=n_perm, n_trend=n_trend, seed=seed)
    curve_raw = C.eval_5bin_curve(s_recs, g_raw, att_idx, n_perm=n_perm, n_trend=n_trend, seed=seed + 500)

    # Also place U, D, and BRK on the exact same metrics
    extra = {
        "U": C.eval_bin_metrics(u_recs, att_idx, n_perm=n_perm, seed=seed + 701),
        "D": C.eval_bin_metrics(d_recs, att_idx, n_perm=n_perm, seed=seed + 702),
        "BRK": C.eval_bin_metrics(brk_recs, att_idx, n_perm=n_perm, seed=seed + 703),
    }

    # Check word-length composition across Q1..Q5 (diagnostic: are narrow gaps short fragments?)
    qs = np.quantile(g_res, [0.2, 0.4, 0.6, 0.8])
    bid = np.digitize(g_res, qs)
    len_diag = {}
    for b in range(5):
        sub = [r for r, bi in zip(s_recs, bid) if bi == b]
        len_diag[f"Q{b + 1}"] = {
            "n": len(sub),
            "med_g_raw": round(float(np.median([r["g"] for r in sub])), 3),
            "mean_len_l": round(float(np.mean([r["len_l"] for r in sub])), 3),
            "mean_len_r": round(float(np.mean([r["len_r"] for r in sub])), 3),
            "share_short_either_le2": round(float(np.mean([r["len_l"] <= 2 or r["len_r"] <= 2 for r in sub])), 4),
        }

    # Sub-analysis: LONG words only (len_l >= 3 and len_r >= 3) to separate split short fragments from full words!
    long_s = [r for r in s_recs if r["len_l"] >= 3 and r["len_r"] >= 3]
    long_curve = None
    if len(long_s) >= 500:
        lg_res = C.residualize_gaps(long_s)
        long_curve = C.eval_5bin_curve(long_s, lg_res, att_idx, n_perm=399, n_trend=399, seed=seed + 900)

    return {
        "pool": name,
        "n_S": len(s_recs),
        "curve_g_res": curve_res,
        "curve_g_raw": curve_raw,
        "extra_boundaries": extra,
        "length_diagnostic": len_diag,
        "long_words_only_curve": long_curve,
    }


def print_curve(title, pool_res):
    print(f"\n=== {title} (n_S={pool_res['n_S']}) ===", flush=True)
    cr = pool_res["curve_g_res"]
    ex = pool_res["extra_boundaries"]
    print("  [g_res quintiles Q1..Q5 + U / D / BRK]")
    for m in ("G", "P", "W", "TWIN"):
        tr = cr["trend"][m]
        vals = " ".join(f"{cr['bins'][f'Q{i}'][m]['excess']:.4f}({cr['bins'][f'Q{i}'][m]['z']:+.1f})" for i in range(1, 6))
        u_s = f"{ex['U'][m]['excess']:.4f}({ex['U'][m]['z']:+.1f})" if not ex["U"].get("na") else "n/a"
        d_s = f"{ex['D'][m]['excess']:.4f}({ex['D'][m]['z']:+.1f})" if not ex["D"].get("na") else "n/a"
        b_s = f"{ex['BRK'][m]['excess']:.4f}({ex['BRK'][m]['z']:+.1f})" if not ex["BRK"].get("na") else "n/a"
        print(f"  {m:4s}: U={u_s} | {vals} | D={d_s} | BRK={b_s} | dQ1-Q5={tr['q1_minus_q5']:+.4f} (p={tr['perm_p_q1_gt_q5']:.4f})")
    print("  Length diagnostic:", pool_res["length_diagnostic"])
    if pool_res["long_words_only_curve"]:
        lc = pool_res["long_words_only_curve"]
        print("  [Long words only len>=3 on both sides]")
        for m in ("G", "P", "W", "TWIN"):
            tr = lc["trend"][m]
            vals = " ".join(f"{lc['bins'][f'Q{i}'][m]['excess']:.4f}({lc['bins'][f'Q{i}'][m]['z']:+.1f})" for i in range(1, 6))
            print(f"    {m:4s}: {vals} | dQ1-Q5={tr['q1_minus_q5']:+.4f} (p={tr['perm_p_q1_gt_q5']:.4f})")


def main():
    t0 = time.time()
    pilot_path = C.RES / "controls_pilot126.json"
    if not pilot_path.exists():
        raise SystemExit("ERROR: Run scripts126/1261_controls_pilot.py BEFORE Voynich!")

    data = C.load_or_build_cache()
    v_all = data["voynich_recs"]
    v_brk = data["voynich_brk"]
    v_s_all = [r for r in v_all if r["lab"] == "S" and not r["joined"]]
    v_u_all = [r for r in v_all if r["lab"] == "U" and not r["joined"]]
    v_d_all = [r for r in v_all if r["lab"] == "D" and not r["joined"]]
    att_voy = C.AttestationIndex(v_s_all)

    v_s_anch = [r for r in v_s_all if r["anch"]]
    v_u_anch = [r for r in v_u_all if r["anch"]]
    v_d_anch = [r for r in v_d_all if r["anch"]]

    res_all = eval_pool("all_measured", v_s_all, v_u_all, v_d_all, v_brk, att_voy, n_perm=499, n_trend=499, seed=126700)
    print_curve("VOYNICH ALL MEASURED (90 pages)", res_all)

    res_anch = eval_pool("anchored", v_s_anch, v_u_anch, v_d_anch, v_brk, att_voy, n_perm=499, n_trend=499, seed=126800)
    print_curve("VOYNICH ANCHORED 1:1 (90 pages)", res_anch)

    # Currier A vs Currier B replication on all_measured
    strata = {}
    for cu in ("A", "B"):
        s_cu = [r for r in v_s_all if r.get("cu") == cu]
        u_cu = [r for r in v_u_all if r.get("cu") == cu]
        d_cu = [r for r in v_d_all if r.get("cu") == cu]
        b_cu = [r for r in v_brk if r.get("cu") == cu]
        r_cu = eval_pool(f"Currier_{cu}", s_cu, u_cu, d_cu, b_cu, att_voy, n_perm=399, n_trend=399, seed=126900 + ord(cu))
        strata[f"Currier_{cu}"] = r_cu
        print_curve(f"CURRIER {cu}", r_cu)

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "all_measured": res_all,
        "anchored": res_anch,
        "strata": strata,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = C.RES / "ink_gap_closure126.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved {out_path} in {out['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
