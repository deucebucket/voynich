#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 123: Real Voynich evaluation for daiin as a terminator (issue #377).

Preregistration: scripts123/PREREG123_DAIIN_TERMINATOR.md
MUST only be run AFTER scripts123/1231_controls_pilot.py passes control gates.
Strictly structural & statistical: no decipherment claims, no assigned meanings.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import importlib.util
import json
import math
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts37", "scripts42", "scripts10"):
    sys.path.insert(0, str(BASE / sub))

import common42 as C42  # noqa: E402
import lib10 as L  # noqa: E402

if not (BASE / "data10/corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L.DATA = str(MAIN_REPO / "data10")

# Load shared functions from 1231_controls_pilot.py
_spec = importlib.util.spec_from_file_location("pilot123", str(HERE / "1231_controls_pilot.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)

RES = BASE / "results123"
RES.mkdir(exist_ok=True)


def bifolium_map():
    zh = C42.zl_headers()
    return {pg: (f"{h.get('Q')}{h.get('B')}" if h.get("B") else pg) for pg, h in zh.items()}


def word_position_breakdown(toks, cls, target):
    c = collections.Counter()
    tot_cls = collections.Counter(cls)
    for t, cl in zip(toks, cls):
        if t["w"] == target:
            c[cl] += 1
    n = sum(c.values())
    li_tot = c["LI"] + c["OP"] + c["LI_LF"] + c["OP_PF"]
    lf_tot = c["LF"] + c["PF"] + c["LI_LF"] + c["OP_PF"]
    return {
        "total": n,
        "counts": dict(c),
        "corpus_class_totals": dict(tot_cls),
        "share_line_initial_incl_op": li_tot / n if n else 0.0,
        "share_line_final_incl_pf": lf_tot / n if n else 0.0,
        "share_mid": c["MID"] / n if n else 0.0,
        "pf_count": c["PF"] + c["OP_PF"],
        "total_pars": tot_cls["PF"] + tot_cls["OP_PF"],
    }


def run_full_voynich(toks, bif_map, label="voynich_all", R_gap=1999, R_comp=999, split_mode="dts"):
    cls, parof, is_op, is_pf, is_li, is_lf, is_mid = P.pos_classes(toks)
    words = np.array([t["w"] for t in toks])
    pages = [t["pg"] for t in toks]
    page_pos = [f"{pg}|{c}" for pg, c in zip(pages, cls)]
    bif = [bif_map.get(pg, pg) for pg in pages]

    perm_pos = P.GroupPermuter(page_pos)
    perm_naive = P.GroupPermuter(pages)

    target = "daiin"
    exclude = ("odaiin",)
    t_mask = (words == target)

    t1 = P.run_gap_test(t_mask, parof, perm_pos, R_gap, P.seed_of(label, target, "T1"))
    naive_e2 = P.run_gap_test(t_mask, parof, perm_naive, R_gap, P.seed_of(label, target, "naive"))

    c30, cm_mid = P.select_c30(toks, is_mid, target, exclude=exclude)
    comp_rows = []
    if not t1.get("na"):
        pos_b = word_position_breakdown(toks, cls, target)
        comp_rows.append({
            "word": target, "is_target": True, "n_mid": int(cm_mid[target]),
            "n_tok": t1["n_tok"], "n_gaps": t1["n_gaps"], "gap_mean": round(t1["gap_mean"], 3),
            "cv_obs": t1["cv_obs"], "cv_null_mean": t1["cv_null_mean"], "z_gap": t1["z_gap"],
            "ratio_gap": t1["ratio_gap"], "p_gap": t1["p_gap"],
            "fano": t1["fano"], "share_gap0": t1["share_gap0"],
            "li_share": round(pos_b["share_line_initial_incl_op"], 4),
            "lf_share": round(pos_b["share_line_final_incl_pf"], 4),
        })
    for w in c30:
        m = (words == w)
        r = P.run_gap_test(m, parof, perm_pos, R_comp, P.seed_of(label, w, "T2"))
        if not r.get("na"):
            pb = word_position_breakdown(toks, cls, w)
            comp_rows.append({
                "word": w, "is_target": False, "n_mid": int(cm_mid[w]),
                "n_tok": r["n_tok"], "n_gaps": r["n_gaps"], "gap_mean": round(r["gap_mean"], 3),
                "cv_obs": r["cv_obs"], "cv_null_mean": r["cv_null_mean"], "z_gap": r["z_gap"],
                "ratio_gap": r["ratio_gap"], "p_gap": r["p_gap"],
                "fano": r["fano"], "share_gap0": r["share_gap0"],
                "li_share": round(pb["share_line_initial_incl_op"], 4),
                "lf_share": round(pb["share_line_final_incl_pf"], 4),
            })

    by_z = sorted(comp_rows, key=lambda r: (r["z_gap"], r["word"]))
    by_cv = sorted(comp_rows, key=lambda r: (r["cv_obs"], r["word"]))
    by_rat = sorted(comp_rows, key=lambda r: (r["ratio_gap"], r["word"]))
    rank_z = next((i + 1 for i, r in enumerate(by_z) if r["is_target"]), None)
    rank_cv = next((i + 1 for i, r in enumerate(by_cv) if r["is_target"]), None)
    rank_rat = next((i + 1 for i, r in enumerate(by_rat) if r["is_target"]), None)
    n_gap_pool = len(comp_rows)

    # T3: whole first-unit distribution after MID occurrences (page-matched, dch/tch/sch split!)
    acc, page_all = P.after_word_first_units(toks, is_mid, split_mode=split_mode)
    t3a = P.after_distribution_analysis(acc, page_all, target, c30, B_mult=1000, B_sub=300,
                                        seed=P.seed_of(label, target, "T3a", split_mode))
    c_iin = sorted(w for w in cm_mid if w.endswith("iin") and w != target and w not in exclude and len(acc.get(w, [])) >= 20)
    t3b = P.after_distribution_analysis(acc, page_all, target, c_iin, B_mult=1000, B_sub=300,
                                        seed=P.seed_of(label, target, "T3b", split_mode))
    t3c_c30 = P.bifolium_after_gtest(toks, is_mid, bif, target, c30, R=R_gap,
                                     seed=P.seed_of(label, target, "T3c_c30", split_mode), split_mode=split_mode)
    t3c_iin = P.bifolium_after_gtest(toks, is_mid, bif, target, c_iin, R=R_gap,
                                     seed=P.seed_of(label, target, "T3c_iin", split_mode), split_mode=split_mode)

    pass_t1 = (not t1.get("na")) and (t1["p_gap"] < 0.05)
    pass_t2 = (rank_z is not None) and (rank_z <= max(1, int(math.floor(0.10 * n_gap_pool))))
    pass_gap_leg = pass_t1 and pass_t2

    pass_t3a = (not t3a.get("na")) and (t3a["rank_excess"] <= max(1, int(math.floor(0.25 * t3a["n_pool"])))) and (t3a["target"]["p_mult"] < 0.05)
    pass_t3b = (not t3b.get("na")) and (t3b["rank_excess"] <= max(1, int(math.floor(0.25 * t3b["n_pool"])))) and (t3b["target"]["p_mult"] < 0.05)
    if not t3c_iin.get("na"):
        pass_t3b = pass_t3b and (t3c_iin["p"] < 0.05)
    pass_after_leg = pass_t3a and pass_t3b

    if pass_gap_leg and pass_after_leg:
        verdict = "TERMINATOR-LIKE"
    elif pass_gap_leg or pass_after_leg:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_TERMINATOR"

    return {
        "label": label,
        "split_mode": split_mode,
        "n_tokens": len(toks),
        "daiin_positions": word_position_breakdown(toks, cls, "daiin"),
        "odaiin_counts_only": word_position_breakdown(toks, cls, "odaiin"),
        "T1_gap_posnull": t1,
        "naive_E2_diag": naive_e2,
        "T2_gap_rank": {
            "n_pool": n_gap_pool,
            "rank_z": rank_z,
            "rank_cv": rank_cv,
            "rank_ratio": rank_rat,
            "pct_z": (rank_z / n_gap_pool) if rank_z else None,
            "all_comparators_by_z": by_z,
        },
        "T3a_after_c30": t3a,
        "T3b_after_iin": t3b,
        "T3c_g_c30": t3c_c30,
        "T3c_g_iin": t3c_iin,
        "c30_words": c30,
        "c_iin_words": c_iin,
        "gates": {
            "pass_t1": pass_t1,
            "pass_t2": pass_t2,
            "pass_gap_leg": pass_gap_leg,
            "pass_t3a": pass_t3a,
            "pass_t3b": pass_t3b,
            "pass_after_leg": pass_after_leg,
            "verdict": verdict,
        },
    }


def main():
    t0 = time.time()
    pilot_path = RES / "controls_pilot123.json"
    if not pilot_path.exists():
        raise SystemExit("ERROR: Run scripts123/1231_controls_pilot.py BEFORE running Voynich!")

    voy = L.load_corpus("voynich_running", version="10b")
    bf = bifolium_map()

    out = {"generated_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    print("=== Round 123: Real Voynich (primary, dch/tch/sch split) ===", flush=True)
    primary = run_full_voynich(voy, bf, label="voynich_dts", R_gap=1999, R_comp=999, split_mode="dts")
    out["primary"] = primary

    print(f"T1 pos-null: CV={primary['T1_gap_posnull']['cv_obs']:.4f} vs null={primary['T1_gap_posnull']['cv_null_mean']:.4f} "
          f"z={primary['T1_gap_posnull']['z_gap']:+.3f} p={primary['T1_gap_posnull']['p_gap']:.4f} "
          f"(naive z={primary['naive_E2_diag']['z_gap']:+.3f} p={primary['naive_E2_diag']['p_gap']:.4f})", flush=True)
    print(f"T2 rank (31 types): rank_z={primary['T2_gap_rank']['rank_z']}/{primary['T2_gap_rank']['n_pool']} "
          f"rank_cv={primary['T2_gap_rank']['rank_cv']}/{primary['T2_gap_rank']['n_pool']} "
          f"rank_ratio={primary['T2_gap_rank']['rank_ratio']}/{primary['T2_gap_rank']['n_pool']}", flush=True)
    print(f"T3a after C30: rank_exc={primary['T3a_after_c30']['rank_excess']}/{primary['T3a_after_c30']['n_pool']} "
          f"rank_sub={primary['T3a_after_c30']['rank_sub']}/{primary['T3a_after_c30']['n_pool']} "
          f"jsd_exc={primary['T3a_after_c30']['target']['jsd_excess']:.5f} "
          f"z_jsd={primary['T3a_after_c30']['target']['z_jsd']:.2f} "
          f"(bifol G z={primary['T3c_g_c30']['z']:+.2f} p={primary['T3c_g_c30']['p']:.4f})", flush=True)
    print(f"T3b after -iin ({len(primary['c_iin_words'])} comps): "
          f"rank_exc={primary['T3b_after_iin']['rank_excess']}/{primary['T3b_after_iin']['n_pool']} "
          f"rank_sub={primary['T3b_after_iin']['rank_sub']}/{primary['T3b_after_iin']['n_pool']} "
          f"jsd_exc={primary['T3b_after_iin']['target']['jsd_excess']:.5f} "
          f"(bifol G z={primary['T3c_g_iin']['z']:+.2f} p={primary['T3c_g_iin']['p']:.4f})", flush=True)
    print(f"odaiin (counts only): {primary['odaiin_counts_only']['counts']} "
          f"(PF={primary['odaiin_counts_only']['pf_count']}/{primary['odaiin_counts_only']['total_pars']})", flush=True)
    print(f"Verdict: {primary['gates']['verdict']}", flush=True)

    # Secondary sensitivity: tokenization modes (unsplit 10b vs allch split)
    out["sensitivity_split"] = {}
    for mode in ("none", "allch"):
        cls, _, _, _, _, _, is_mid = P.pos_classes(voy)
        acc, page_all = P.after_word_first_units(voy, is_mid, split_mode=mode)
        c30 = primary["c30_words"]
        c_iin = primary["c_iin_words"]
        bif = [bf.get(t["pg"], t["pg"]) for t in voy]
        s_t3a = P.after_distribution_analysis(acc, page_all, "daiin", c30, B_mult=600, B_sub=200, seed=P.seed_of("sens", mode, "a"))
        s_t3b = P.after_distribution_analysis(acc, page_all, "daiin", c_iin, B_mult=600, B_sub=200, seed=P.seed_of("sens", mode, "b"))
        s_giin = P.bifolium_after_gtest(voy, is_mid, bif, "daiin", c_iin, R=999, seed=P.seed_of("sens", mode, "g"), split_mode=mode)
        out["sensitivity_split"][mode] = {
            "T3a_rank_exc": s_t3a.get("rank_excess"), "T3a_n": s_t3a.get("n_pool"),
            "T3a_jsd_exc": s_t3a.get("target", {}).get("jsd_excess"),
            "T3b_rank_exc": s_t3b.get("rank_excess"), "T3b_n": s_t3b.get("n_pool"),
            "T3b_jsd_exc": s_t3b.get("target", {}).get("jsd_excess"),
            "T3c_g_iin_p": s_giin.get("p"), "T3c_g_iin_z": s_giin.get("z"),
        }

    # Secondary strata check: Currier A, Currier B, Herbal, Stars, Bio
    out["strata"] = {}
    strata_defs = [
        ("Currier_A", lambda t: t["cu"] == "A"),
        ("Currier_B", lambda t: t["cu"] == "B"),
        ("Herbal", lambda t: t["se"] == "herbal"),
        ("Stars", lambda t: t["se"] == "stars"),
        ("Biological", lambda t: t["se"] == "biological"),
    ]
    for sname, pred in strata_defs:
        sub = [t for t in voy if pred(t)]
        if len(sub) < 1000:
            continue
        r = run_full_voynich(sub, bf, label=f"stratum_{sname}", R_gap=999, R_comp=499, split_mode="dts")
        out["strata"][sname] = {
            "n_tokens": r["n_tokens"],
            "n_daiin": r["daiin_positions"]["total"],
            "T1_cv_obs": r["T1_gap_posnull"].get("cv_obs"),
            "T1_cv_null": r["T1_gap_posnull"].get("cv_null_mean"),
            "T1_z_gap": r["T1_gap_posnull"].get("z_gap"),
            "T1_p_gap": r["T1_gap_posnull"].get("p_gap"),
            "T2_rank_z": r["T2_gap_rank"]["rank_z"],
            "T2_n_pool": r["T2_gap_rank"]["n_pool"],
            "T3a_rank_exc": r["T3a_after_c30"].get("rank_excess"),
            "T3a_n_pool": r["T3a_after_c30"].get("n_pool"),
            "T3b_rank_exc": r["T3b_after_iin"].get("rank_excess") if r["T3b_after_iin"] else None,
            "T3b_n_pool": r["T3b_after_iin"].get("n_pool") if r["T3b_after_iin"] else None,
            "T3c_g_iin_p": r["T3c_g_iin"].get("p") if r["T3c_g_iin"] else None,
            "verdict": r["gates"]["verdict"],
        }
        print(f"Stratum {sname}: n_daiin={out['strata'][sname]['n_daiin']} "
              f"T1 z={out['strata'][sname]['T1_z_gap']:+.2f} (p={out['strata'][sname]['T1_p_gap']:.4f}) "
              f"T2 rk={out['strata'][sname]['T2_rank_z']}/{out['strata'][sname]['T2_n_pool']} "
              f"T3a rk={out['strata'][sname]['T3a_rank_exc']}/{out['strata'][sname]['T3a_n_pool']} "
              f"T3b rk={out['strata'][sname]['T3b_rank_exc']}/{out['strata'][sname]['T3b_n_pool']} "
              f"G_iin p={out['strata'][sname]['T3c_g_iin_p']}", flush=True)

    out["elapsed_sec"] = round(time.time() - t0, 2)
    out_path = RES / "daiin_terminator123.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path} in {out['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
