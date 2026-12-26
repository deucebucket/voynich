#!/usr/bin/env python3
"""Round 146 (#123b): Blind Control Pilot — runs BEFORE any Voynich shape distance is computed."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common146 as C146  # noqa: E402
import common130 as C130  # noqa: E402


def rank_query_against_all(
    q_name: str,
    q_reps: list[tuple[str, dict]],
    all_sets: dict[str, list[tuple[str, dict]]],
    exclude: set[str],
    k: int = 20,
    seed: int = 146,
) -> list[dict]:
    rows = []
    for tname, treps in sorted(all_sets.items()):
        if tname in exclude:
            continue
        M = C146.pairwise_dreg_matrix(q_reps, treps)
        mu, sd = C146.size_matched_m_k(M, k=k, n_draws=50, seed=seed)
        rows.append({"target": tname, "n_target": len(treps), "m20": round(mu, 4), "m20_sd": round(sd, 4)})
    rows.sort(key=lambda r: r["m20"])
    for idx, r in enumerate(rows):
        r["rank"] = idx + 1
    return rows


def main():
    print("Loading all coherent reference sets (including f116v)...")
    all_sets = C146.build_all_reference_sets(max_per_set=160, seed=146)
    world_null_names = [s for s in sorted(all_sets) if s not in C146.EURO_EXCLUDE_FROM_NULL]
    print(f"Loaded {len(all_sets)} sets ({len(world_null_names)} unrelated world scripts): {sorted(all_sets.keys())}")

    # -------------------------------------------------------------------------
    # Control 1: PC-F116V-REAL-HAND (query our extracted f116v against all scripts)
    # -------------------------------------------------------------------------
    print("\n=== PC-F116V-REAL-HAND ===")
    # Sample 40 random f116v letters for fast clean querying
    rng = np.random.default_rng(146)
    f_all = all_sets["f116v_letters_only"]
    f_q = [f_all[i] for i in sorted(rng.choice(len(f_all), size=min(40, len(f_all)), replace=False))]
    f_rows = rank_query_against_all("f116v_letters_only", f_q, all_sets, exclude={"f116v_letters_only", "f116v_all_clean"}, k=20)
    euro_lat = {"latin_lower", "gothic_textura_fonts", "gothic_fraktur_fonts", "cappelli_abbrev_signs", "abbrev_all"}
    world_vals = [r["m20"] for r in f_rows if r["target"] in world_null_names]
    euro_vals = [r["m20"] for r in f_rows if r["target"] in euro_lat]
    w_mu, w_sd = float(np.mean(world_vals)), float(np.std(world_vals))
    best_euro_rank = min(r["rank"] for r in f_rows if r["target"] in euro_lat)
    best_euro_z = (min(euro_vals) - w_mu) / max(w_sd, 1e-6)
    _, p_mwu_f116 = mannwhitneyu(euro_vals, world_vals, alternative="less")
    pc1_pass = (best_euro_rank <= 3 and best_euro_z <= -2.0 and p_mwu_f116 <= 0.01)
    print(f"  Top 6 for f116v_letters_only: {[(r['rank'], r['target'], r['m20']) for r in f_rows[:6]]}")
    print(f"  world mean={w_mu:.4f}±{w_sd:.4f} | best_euro_rank={best_euro_rank} best_z={best_euro_z:+.2f} p_mwu={p_mwu_f116:.5f} -> {'PASS' if pc1_pass else 'FAIL'}")

    # -------------------------------------------------------------------------
    # Control 2: PC-SISTER-SCRIPTS (latin_lower -> gothic_textura, cyrillic -> greek_upper)
    # -------------------------------------------------------------------------
    print("\n=== PC-SISTER-SCRIPTS ===")
    greco_latin = {"latin_lower", "latin_upper", "greek_lower", "greek_upper", "cyrillic", "gothic"}
    unrel_world = [s for s in world_null_names if s not in greco_latin]

    lat_rows = rank_query_against_all("latin_lower", all_sets["latin_lower"], all_sets, exclude={"latin_lower"}, k=20)
    lat_w = [r["m20"] for r in lat_rows if r["target"] in unrel_world]
    gt_row = next(r for r in lat_rows if r["target"] == "gothic_textura_fonts")
    gt_z = (gt_row["m20"] - float(np.mean(lat_w))) / max(float(np.std(lat_w)), 1e-6)
    gt_rank_unrel = 1 + sum(1 for v in lat_w if v < gt_row["m20"])

    cyr_rows = rank_query_against_all("cyrillic", all_sets["cyrillic"], all_sets, exclude={"cyrillic"}, k=20)
    cyr_w = [r["m20"] for r in cyr_rows if r["target"] in unrel_world]
    gu_row = next(r for r in cyr_rows if r["target"] == "greek_upper")
    gu_z = (gu_row["m20"] - float(np.mean(cyr_w))) / max(float(np.std(cyr_w)), 1e-6)
    gu_rank_unrel = 1 + sum(1 for v in cyr_w if v < gu_row["m20"])

    pc2_pass = bool(gt_rank_unrel == 1 and gt_z <= -2.0 and gu_rank_unrel == 1 and gu_z <= -2.0)
    print(f"  latin_lower -> gothic_textura: all_rank={gt_row['rank']} unrel_rank={gt_rank_unrel}/{len(lat_w)+1} m20={gt_row['m20']} z={gt_z:+.2f} | top5={[(r['rank'], r['target'], r['m20']) for r in lat_rows[:5]]}")
    print(f"  cyrillic -> greek_upper:       all_rank={gu_row['rank']} unrel_rank={gu_rank_unrel}/{len(cyr_w)+1} m20={gu_row['m20']} z={gu_z:+.2f} | top5={[(r['rank'], r['target'], r['m20']) for r in cyr_rows[:5]]}")
    print(f"  PC-SISTER-SCRIPTS: {'PASS' if pc2_pass else 'FAIL'}")

    # -------------------------------------------------------------------------
    # Control 3: PC-PLANTED-WARP (15 warped latin_lower planted into neumes_square, cappelli, masons_pre1450)
    # -------------------------------------------------------------------------
    print("\n=== PC-PLANTED-WARP ===")
    lat_q = all_sets["latin_lower"][:22]
    warped = []
    for i, (gid, rep) in enumerate(lat_q[:15]):
        ang = float(rng.uniform(-7.0, 7.0))
        de = int(rng.choice([-1, 0, 1]))
        wm = C146.warp_mask(rep["tight"], ang, de)
        warped.append((f"warp_{gid}", C130.make_rep(wm)))

    pc3_res = {}
    pc3_pass = True
    for tname in ["neumes_square_greciliae", "cappelli_abbrev_signs", "masons_pre1450"]:
        base_set = all_sets[tname]
        M_base = C146.pairwise_dreg_matrix(lat_q, base_set)
        mu0, sd0 = C146.size_matched_m_k(M_base, k=20, n_draws=50, seed=146)
        # Plant 15 warped glyphs by replacing 15 random entries in a 50-item working copy (or appending when small)
        # At k=20, realistic planting proportion = 30% of set (matching 15/50) so every 20-draw sees ~6 planted glyphs
        sub_base = base_set[:35]
        planted_set = sub_base + warped
        M_pl = C146.pairwise_dreg_matrix(lat_q, planted_set)
        mu1, sd1 = C146.size_matched_m_k(M_pl, k=20, n_draws=50, seed=146)
        delta = mu1 - mu0
        se = max(float(np.hypot(sd0, sd1)) / np.sqrt(50.0), 1e-5)
        z_drop = delta / se
        ok = (delta <= -0.05 and z_drop <= -3.0)
        if not ok:
            pc3_pass = False
        pc3_res[tname] = {"m20_base": round(mu0, 4), "m20_planted": round(mu1, 4), "delta": round(delta, 4), "z_drop": round(z_drop, 2), "pass": ok}
        print(f"  {tname:26s}: base={mu0:.4f} -> planted={mu1:.4f} delta={delta:+.4f} z={z_drop:+.2f} -> {'PASS' if ok else 'FAIL'}")

    # -------------------------------------------------------------------------
    # Control 4: NC-UNRELATED-NULL (armenian, georgian, hebrew -> European sets not closer than world)
    # -------------------------------------------------------------------------
    print("\n=== NC-UNRELATED-NULL ===")
    euro_check = {"f116v_letters_only", "cappelli_abbrev_signs", "gothic_textura_fonts", "neumes_square_greciliae", "neumes_adiastematic"}
    nc_res = {}
    nc_fp = 0
    for qsc in ["armenian", "georgian", "hebrew"]:
        if qsc not in all_sets:
            # Find matching key prefix
            qsc = next(k for k in all_sets if qsc in k)
        rows = rank_query_against_all(qsc, all_sets[qsc][:26], all_sets, exclude={qsc}, k=20)
        ev = [r["m20"] for r in rows if r["target"] in euro_check]
        wv = [r["m20"] for r in rows if r["target"] in world_null_names and r["target"] != qsc]
        _, p_mwu = mannwhitneyu(ev, wv, alternative="less")
        fp = (p_mwu < 0.05)
        if fp:
            nc_fp += 1
        nc_res[qsc] = {"euro_mean": round(float(np.mean(ev)), 4), "world_mean": round(float(np.mean(wv)), 4), "p_mwu": round(float(p_mwu), 4), "fp": fp}
        print(f"  {qsc:14s}: euro={np.mean(ev):.4f} vs world={np.mean(wv):.4f} p_mwu={p_mwu:.4f} -> {'FP' if fp else 'PASS'}")
    nc4_pass = (nc_fp == 0)

    all_pass = bool(pc1_pass and pc2_pass and pc3_pass and nc4_pass)
    out = {
        "all_passed": all_pass,
        "n_sets": len(all_sets),
        "n_world_null": len(world_null_names),
        "pc1_f116v": {"pass": bool(pc1_pass), "best_euro_rank": int(best_euro_rank), "best_euro_z": round(float(best_euro_z), 2), "p_mwu": round(float(p_mwu_f116), 5), "top10": f_rows[:10]},
        "pc2_sisters": {"pass": bool(pc2_pass), "latin_to_textura": gt_row | {"unrel_rank": int(gt_rank_unrel), "z": round(float(gt_z), 2)}, "cyrillic_to_greek": gu_row | {"unrel_rank": int(gu_rank_unrel), "z": round(float(gu_z), 2)}},
        "pc3_planted": {"pass": bool(pc3_pass), "sets": {k: {kk: (bool(vv) if isinstance(vv, (bool, np.bool_)) else vv) for kk, vv in v.items()} for k, v in pc3_res.items()}},
        "nc4_unrelated": {"pass": bool(nc4_pass), "fp": int(nc_fp), "scripts": {k: {kk: (bool(vv) if isinstance(vv, (bool, np.bool_)) else vv) for kk, vv in v.items()} for k, v in nc_res.items()}},
    }
    with open(C146.OUT / "controls_146.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n=== ALL ROUND 146 CONTROLS: {'PASS' if all_pass else 'FAIL'} ===")


if __name__ == "__main__":
    main()
