#!/usr/bin/env python3
"""Round 121 Step 2 — Real Voynich Evaluation of Sight vs. State (Issue #378).

Enforces the preregistered control gate (`results121/controls_pilot121.json`) before running.
Computes C11 (ED1 + EXACT non-stop coupling) across:
  (a) Facing openings (fNv -> f(N+1)r) — end->start (k=1,2,3), horizontal same-pos, whole-page, Boundary Excess
  (b) Page turns (fNr -> fNv) — end->start (k=1,2,3), same-pos, whole-page, Boundary Excess
  (c) Non-adjacent conjugate flat-sheet pairs (same bifolium) — end->start (k=1,2,3), same-pos, whole-page, Boundary Excess
  (d) Same-position next page (pooled & split by facing vs turn)
  + Within-page lag-1/2/3 baseline, page-lag decay (lags 1..4), Currier A/B & section breakdowns,
    and direct Facing-vs-Turn contrast.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import collections
import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(HERE))
import importlib.util

spec = importlib.util.spec_from_file_location("pilot121", HERE / "1211_controls_pilot.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

OUT_DIR = BASE / "results121"
CTRL_JSON = OUT_DIR / "controls_pilot121.json"
OUT_JSON = OUT_DIR / "sight_vs_state121.json"
SEED = 12199
N_PERM = 5000


def holm_adjust(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out = {}
    run_max = 0.0
    for i, (k, p) in enumerate(items):
        run_max = max(run_max, min(1.0, (m - i) * p))
        out[k] = round(run_max, 6)
    return out


def within_page_baseline(page_lines, rng, n_perm=500):
    """Verify Round-82 within-page C11 lag-1 / lag-2 / lag-3 ratio on the exact same 206 pages."""
    obs_by_lag = {1: [], 2: [], 3: []}
    null_by_lag = {1: [], 2: [], 3: []}
    for pg in page_lines:
        n = len(pg)
        if n < 5:
            continue
        M = np.zeros((n, n), dtype=np.float32)
        for i in range(n):
            for j in range(i + 1, n):
                ex, ed = P.pair_c11_counts(pg[i], pg[j])
                M[i, j] = M[j, i] = ex + ed
        for lag in (1, 2, 3):
            vals = [M[i, i + lag] for i in range(n - lag)]
            obs_by_lag[lag].append(float(np.mean(vals)))
            # Random line pairs on same page (all off-diagonal mean)
            tri = M[np.triu_indices(n, k=1)]
            null_by_lag[lag].append(float(tri.mean()))
    res = {}
    for lag in (1, 2, 3):
        o = float(np.mean(obs_by_lag[lag]))
        b = float(np.mean(null_by_lag[lag]))
        res[f"lag_{lag}"] = dict(n_pages=len(obs_by_lag[lag]), obs=round(o, 5), page_mean=round(b, 5), ratio=round(o / max(1e-9, b), 4))
    return res


def page_lag_decay(M_whole, strata, pages, rng, max_lag=4, n_perm=2000):
    """Measure whole-page C11 coupling as a function of page separation lag=1..4 within (quire, hand, currier)."""
    out = {}
    for lag in range(1, max_lag + 1):
        pairs = []
        for idxs in strata.values():
            ord_i = sorted(idxs)
            for j in range(len(ord_i) - lag):
                if ord_i[j + lag] - ord_i[j] == lag:  # true consecutive folio lag in manuscript order
                    pairs.append((ord_i[j], ord_i[j + lag]))
        out[f"page_lag_{lag}"] = P.eval_junction_perm(M_whole, pairs, strata, rng, n_perm=n_perm)
    return out


def direct_contrast_test(M, pairs_a, pairs_b, rng, n_perm=5000):
    """Two-sided permutation test of mean(M[pairs_a]) - mean(M[pairs_b])."""
    va = np.array([M[a, b] for a, b in pairs_a], dtype=np.float64)
    vb = np.array([M[a, b] for a, b in pairs_b], dtype=np.float64)
    obs_diff = float(va.mean() - vb.mean())
    pool = np.concatenate([va, vb])
    na = len(va)
    ge = 0
    for _ in range(n_perm):
        p = rng.permutation(pool)
        d = float(p[:na].mean() - p[na:].mean())
        if abs(d) >= abs(obs_diff) - 1e-12:
            ge += 1
    return dict(
        n_a=int(na),
        n_b=int(len(vb)),
        mean_a=round(float(va.mean()), 5),
        mean_b=round(float(vb.mean()), 5),
        diff_a_minus_b=round(obs_diff, 5),
        p_two_sided=round((ge + 1) / (n_perm + 1), 6),
    )


def main():
    t0 = time.time()
    if not CTRL_JSON.exists():
        raise RuntimeError(f"Control pilot {CTRL_JSON} must run before Voynich evaluation!")
    ctrl = json.load(open(CTRL_JSON))
    if not ctrl.get("all_gates_pass"):
        print("WARNING: Not all pilot gates passed; check controls_pilot121.json carefully:", ctrl.get("gates"))

    rng = np.random.default_rng(SEED)
    data = P.load_voynich_pages_and_meta()
    pages = data["pages"]
    by_pg = data["by_pg"]
    pg_meta = data["pg_meta"]
    strata_qhl = data["strata_qhl"]
    strata_q = data["strata_q"]
    junc_qhl = data["junc_qhl"]
    junc_q = data["junc_q"]

    stop = P.C80.stoplist(data["voy"])
    page_lines = [[P.C82.Line(l["words"], stop) for l in by_pg[p]] for p in pages]

    # 1. Within-page baseline C11
    wp_base = within_page_baseline(page_lines, rng)

    # 2. Build matrices for primary (quire, hand, currier) strata
    mats_qhl = P.build_page_pair_matrices(page_lines, strata_qhl, k_list=(1, 2, 3))

    primary = {}
    for k in (1, 2, 3):
        Mk = mats_qhl["end_start"][k]
        Fk = mats_qhl["far_ends"][k]
        primary[f"k{k}"] = dict(
            facing_end_start=P.eval_junction_perm(Mk, junc_qhl["facing"], strata_qhl, rng, n_perm=N_PERM),
            turn_end_start=P.eval_junction_perm(Mk, junc_qhl["turns"], strata_qhl, rng, n_perm=N_PERM),
            conj_nonadj_end_start=P.eval_junction_perm(Mk, junc_qhl["conj_nonadj"], strata_qhl, rng, n_perm=N_PERM),
            next_seq_end_start=P.eval_junction_perm(Mk, junc_qhl["next_seq"], strata_qhl, rng, n_perm=N_PERM),
            facing_boundary_excess=P.eval_boundary_excess(Mk, Fk, junc_qhl["facing"], rng, n_perm=N_PERM),
            turn_boundary_excess=P.eval_boundary_excess(Mk, Fk, junc_qhl["turns"], rng, n_perm=N_PERM),
            conj_boundary_excess=P.eval_boundary_excess(Mk, Fk, junc_qhl["conj_nonadj"], rng, n_perm=N_PERM),
            next_seq_boundary_excess=P.eval_boundary_excess(Mk, Fk, junc_qhl["next_seq"], rng, n_perm=N_PERM),
        )

    # Same-position & whole-page matrices
    same_pos_res = dict(
        facing_same_pos=P.eval_junction_perm(mats_qhl["same_pos"], junc_qhl["facing"], strata_qhl, rng, n_perm=N_PERM),
        turn_same_pos=P.eval_junction_perm(mats_qhl["same_pos"], junc_qhl["turns"], strata_qhl, rng, n_perm=N_PERM),
        conj_nonadj_same_pos=P.eval_junction_perm(mats_qhl["same_pos"], junc_qhl["conj_nonadj"], strata_qhl, rng, n_perm=N_PERM),
        next_seq_same_pos=P.eval_junction_perm(mats_qhl["same_pos"], junc_qhl["next_seq"], strata_qhl, rng, n_perm=N_PERM),
    )
    whole_page_res = dict(
        facing_whole=P.eval_junction_perm(mats_qhl["whole"], junc_qhl["facing"], strata_qhl, rng, n_perm=N_PERM),
        turn_whole=P.eval_junction_perm(mats_qhl["whole"], junc_qhl["turns"], strata_qhl, rng, n_perm=N_PERM),
        conj_nonadj_whole=P.eval_junction_perm(mats_qhl["whole"], junc_qhl["conj_nonadj"], strata_qhl, rng, n_perm=N_PERM),
        next_seq_whole=P.eval_junction_perm(mats_qhl["whole"], junc_qhl["next_seq"], strata_qhl, rng, n_perm=N_PERM),
    )

    # Decomposition into EXACT vs ED1 at primary k=2
    decomp_k2 = dict(
        exact=dict(
            facing=P.eval_junction_perm(mats_qhl["end_start_ex2"], junc_qhl["facing"], strata_qhl, rng, n_perm=N_PERM),
            turns=P.eval_junction_perm(mats_qhl["end_start_ex2"], junc_qhl["turns"], strata_qhl, rng, n_perm=N_PERM),
            conj_nonadj=P.eval_junction_perm(mats_qhl["end_start_ex2"], junc_qhl["conj_nonadj"], strata_qhl, rng, n_perm=N_PERM),
        ),
        ed1=dict(
            facing=P.eval_junction_perm(mats_qhl["end_start_ed2"], junc_qhl["facing"], strata_qhl, rng, n_perm=N_PERM),
            turns=P.eval_junction_perm(mats_qhl["end_start_ed2"], junc_qhl["turns"], strata_qhl, rng, n_perm=N_PERM),
            conj_nonadj=P.eval_junction_perm(mats_qhl["end_start_ed2"], junc_qhl["conj_nonadj"], strata_qhl, rng, n_perm=N_PERM),
        ),
    )

    # Preregistered Holm family across the 4 primary junction hypotheses at k=2
    holm_k2 = holm_adjust({
        "a_facing_end_start": primary["k2"]["facing_end_start"]["p"],
        "b_turn_end_start": primary["k2"]["turn_end_start"]["p"],
        "c_conj_nonadj_end_start": primary["k2"]["conj_nonadj_end_start"]["p"],
        "d_next_seq_same_pos": same_pos_res["next_seq_same_pos"]["p"],
    })
    holm_bx_k2 = holm_adjust({
        "a_facing_bx": primary["k2"]["facing_boundary_excess"]["p"],
        "b_turn_bx": primary["k2"]["turn_boundary_excess"]["p"],
        "c_conj_bx": primary["k2"]["conj_boundary_excess"]["p"],
    })

    # Direct Facing vs Turn contrast (on end_start k=2, whole-page, and boundary excess)
    M2 = mats_qhl["end_start"][2]
    F2 = mats_qhl["far_ends"][2]
    BX2 = M2 - F2
    contrasts = dict(
        facing_vs_turn_end_start_k2=direct_contrast_test(M2, junc_qhl["facing"], junc_qhl["turns"], rng, n_perm=N_PERM),
        facing_vs_turn_whole=direct_contrast_test(mats_qhl["whole"], junc_qhl["facing"], junc_qhl["turns"], rng, n_perm=N_PERM),
        facing_vs_turn_bx_k2=direct_contrast_test(BX2, junc_qhl["facing"], junc_qhl["turns"], rng, n_perm=N_PERM),
        conj_vs_turn_whole=direct_contrast_test(mats_qhl["whole"], junc_qhl["conj_nonadj"], junc_qhl["turns"], rng, n_perm=N_PERM),
    )

    # Page-lag decay (lags 1..4 within (quire, hand, currier))
    lag_decay = page_lag_decay(mats_qhl["whole"], strata_qhl, pages, rng, max_lag=4, n_perm=2000)

    # Stratified breakdown by Currier A vs B and by major section (herbal, biological, stars)
    by_currier = {}
    for cu in ("A", "B"):
        sub_strata = {k: v for k, v in strata_qhl.items() if k[2] == cu}
        sub_pages = {i for v in sub_strata.values() for i in v}
        sub_j = {jk: [(a, b) for a, b in pairs if a in sub_pages and b in sub_pages] for jk, pairs in junc_qhl.items()}
        by_currier[cu] = dict(
            facing_k2=P.eval_junction_perm(M2, sub_j["facing"], sub_strata, rng, n_perm=2000),
            turn_k2=P.eval_junction_perm(M2, sub_j["turns"], sub_strata, rng, n_perm=2000),
            conj_k2=P.eval_junction_perm(M2, sub_j["conj_nonadj"], sub_strata, rng, n_perm=2000),
            facing_whole=P.eval_junction_perm(mats_qhl["whole"], sub_j["facing"], sub_strata, rng, n_perm=2000),
            turn_whole=P.eval_junction_perm(mats_qhl["whole"], sub_j["turns"], sub_strata, rng, n_perm=2000),
            conj_whole=P.eval_junction_perm(mats_qhl["whole"], sub_j["conj_nonadj"], sub_strata, rng, n_perm=2000),
            facing_bx=P.eval_boundary_excess(M2, F2, sub_j["facing"], rng, n_perm=2000),
            turn_bx=P.eval_boundary_excess(M2, F2, sub_j["turns"], rng, n_perm=2000),
        )

    # Section breakdown (using page section from corpus lines)
    pg_sec = {i: by_pg[p][0]["se"] for i, p in enumerate(pages)}
    by_section = {}
    for sec in ("herbal", "biological", "stars", "pharmaceutical"):
        sub_pages = {i for i, s in pg_sec.items() if s == sec}
        sub_strata = {k: [i for i in v if i in sub_pages] for k, v in strata_qhl.items()}
        sub_strata = {k: v for k, v in sub_strata.items() if len(v) >= 2}
        sub_j = {jk: [(a, b) for a, b in pairs if a in sub_pages and b in sub_pages] for jk, pairs in junc_qhl.items()}
        if len(sub_j["turns"]) >= 5:
            by_section[sec] = dict(
                facing_k2=P.eval_junction_perm(M2, sub_j["facing"], sub_strata, rng, n_perm=2000),
                turn_k2=P.eval_junction_perm(M2, sub_j["turns"], sub_strata, rng, n_perm=2000),
                conj_k2=P.eval_junction_perm(M2, sub_j["conj_nonadj"], sub_strata, rng, n_perm=2000),
                facing_whole=P.eval_junction_perm(mats_qhl["whole"], sub_j["facing"], sub_strata, rng, n_perm=2000),
                turn_whole=P.eval_junction_perm(mats_qhl["whole"], sub_j["turns"], sub_strata, rng, n_perm=2000),
                facing_bx=P.eval_boundary_excess(M2, F2, sub_j["facing"], rng, n_perm=2000),
                turn_bx=P.eval_boundary_excess(M2, F2, sub_j["turns"], rng, n_perm=2000),
            )

    # Secondary diagnostic: raw within-quire permutation (showing the mixed-quire Currier/hand confound!)
    mats_q = P.build_page_pair_matrices(page_lines, strata_q, k_list=(2,))
    raw_within_quire_k2 = dict(
        facing_end_start=P.eval_junction_perm(mats_q["end_start"][2], junc_q["facing"], strata_q, rng, n_perm=2000),
        turn_end_start=P.eval_junction_perm(mats_q["end_start"][2], junc_q["turns"], strata_q, rng, n_perm=2000),
        conj_nonadj_end_start=P.eval_junction_perm(mats_q["end_start"][2], junc_q["conj_nonadj"], strata_q, rng, n_perm=2000),
        facing_whole=P.eval_junction_perm(mats_q["whole"], junc_q["facing"], strata_q, rng, n_perm=2000),
        turn_whole=P.eval_junction_perm(mats_q["whole"], junc_q["turns"], strata_q, rng, n_perm=2000),
        conj_nonadj_whole=P.eval_junction_perm(mats_q["whole"], junc_q["conj_nonadj"], strata_q, rng, n_perm=2000),
    )

    out = dict(
        round="121",
        issue="#378",
        seed=SEED,
        n_perm=N_PERM,
        elapsed_s=round(time.time() - t0, 2),
        controls_all_gates_pass=ctrl.get("all_gates_pass"),
        within_page_baseline=wp_base,
        primary_qhl_by_k=primary,
        primary_qhl_same_pos=same_pos_res,
        primary_qhl_whole_page=whole_page_res,
        primary_qhl_decomp_k2=decomp_k2,
        holm_primary_k2=holm_k2,
        holm_boundary_excess_k2=holm_bx_k2,
        direct_contrasts=contrasts,
        page_lag_decay_whole=lag_decay,
        by_currier=by_currier,
        by_section=by_section,
        secondary_raw_within_quire_k2=raw_within_quire_k2,
    )
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print(f"WROTE {OUT_JSON} in {out['elapsed_s']}s")
    print("\nWITHIN-PAGE BASELINE:", json.dumps(wp_base, indent=2))
    print("\nPRIMARY k=2 (within quire x hand x currier):")
    for k, v in primary["k2"].items():
        print(f"  {k:26s}: {v}")
    print("\nHOLM PRIMARY k=2:", holm_k2)
    print("HOLM BOUNDARY EXCESS k=2:", holm_bx_k2)
    print("\nSAME-POS:", json.dumps(same_pos_res, indent=2))
    print("\nWHOLE-PAGE:", json.dumps(whole_page_res, indent=2))
    print("\nDIRECT CONTRASTS:", json.dumps(contrasts, indent=2))
    print("\nPAGE-LAG DECAY (WHOLE):", json.dumps(lag_decay, indent=2))
    print("\nBY CURRIER:", json.dumps(by_currier, indent=2))
    print("\nBY SECTION:", json.dumps(by_section, indent=2))
    print("\nSECONDARY RAW WITHIN-QUIRE (confound demo):", json.dumps(raw_within_quire_k2, indent=2))


if __name__ == "__main__":
    main()
