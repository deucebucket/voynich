#!/usr/bin/env python3
"""Round 122 Step 2 — Real Voynich Opener Information Capacity & Held-Out Link (#375).

Enforces the preregistered control gate (`results122/controls_pilot122.json`) before running.
Computes:
  1. Shannon entropy H_emp, Miller-Madow H_MM, bifolium-bootstrap 95% CIs, conditional entropy
     H(L | F), and noise-adjusted channel capacity of reliable Round-93 opener label vectors
     (no digit mapping) vs. bits required by candidate count/index properties.
  2. Held-out FIT -> EVAL (and reversed EVAL -> FIT) rank associations (zero-parameter ordinal
     complexity + model-free ridge over reliable slots) across all 10 candidate properties,
     evaluated pooled, within opener form F, and within section.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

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
spec = importlib.util.spec_from_file_location("pilot122", HERE / "1221_controls_pilot.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

OUT_DIR = BASE / "results122"
CTRL_JSON = OUT_DIR / "controls_pilot122.json"
OUT_JSON = OUT_DIR / "opener_capacity122.json"
SEED = 12299
N_PERM = 5000
N_BOOT = 1000

PROPS = [
    "n_words",
    "n_lines",
    "first_line_words",
    "order",
    "par_on_page",
    "folio_num",
    "plant_leaves",
    "plant_flowers",
    "plant_roots",
    "plant_stems",
]


def holm_adjust(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out = {}
    rm = 0.0
    for i, (k, p) in enumerate(items):
        rm = max(rm, min(1.0, (m - i) * p))
        out[k] = round(rm, 6)
    return out


def cond_entropy_bits(xs: list, conds: list) -> dict:
    """Compute H(X | C) = sum_c P(c) H(X | C=c) and per-form breakdown."""
    by_c = collections.defaultdict(list)
    for x, c in zip(xs, conds):
        by_c[c].append(x)
    n = len(xs)
    h_emp = 0.0
    h_mm = 0.0
    per = {}
    for c, vals in sorted(by_c.items(), key=lambda kv: -len(kv[1])):
        e = P.shannon_entropy_bits(vals)
        w = len(vals) / n
        h_emp += w * e["h_emp"]
        h_mm += w * e["h_mm"]
        per[str(c)] = e
    return dict(h_emp=round(h_emp, 4), h_mm=round(h_mm, 4), eff_alphabet=round(2.0 ** h_emp, 2), per_form=per)


def bifolium_boot_entropy(rows: list[dict], seq: list, rng: np.random.Generator, n_boot: int = N_BOOT) -> dict:
    by_bif = collections.defaultdict(list)
    for i, r in enumerate(rows):
        by_bif[r["bifolium"]].append(seq[i])
    bifs = list(by_bif.values())
    nb = len(bifs)
    he_arr, hmm_arr = [], []
    for _ in range(n_boot):
        draw = rng.integers(0, nb, size=nb)
        samp = [x for bi in draw for x in bifs[bi]]
        e = P.shannon_entropy_bits(samp)
        he_arr.append(e["h_emp"])
        hmm_arr.append(e["h_mm"])
    return dict(
        h_emp_ci95=[round(float(np.quantile(he_arr, 0.025)), 4), round(float(np.quantile(he_arr, 0.975)), 4)],
        h_mm_ci95=[round(float(np.quantile(hmm_arr, 0.025)), 4), round(float(np.quantile(hmm_arr, 0.975)), 4)],
    )


def estimate_noise_inflation(labs: list[dict], slots: list[str], slot_err: dict, rng: np.random.Generator, n_sim: int = 200) -> dict:
    """Estimate H_noise = H(L_noisy | L_true) and how much kappa-level noise inflates H(L)."""
    domains = {s: sorted({str(l.get(s)) for l in labs}) for s in slots}
    h_obs = P.shannon_entropy_bits([P.slot_tuple(l, slots) for l in labs])["h_emp"]
    # Simulate passing the observed labels through ONE additional rater noise pass:
    # delta_H = H(L_noisy) - H(L_obs) gives an empirical upper-bound estimate of rater-noise inflation,
    # while H_cond_noise = sum_s H_binary(err_s) + err_s * log2(|dom_s|-1) bounds per-slot noise.
    deltas = []
    for _ in range(n_sim):
        noisy = []
        for l in labs:
            t = []
            for s in slots:
                v = str(l.get(s))
                if rng.random() < slot_err[s] and len(domains[s]) > 1:
                    alts = [u for u in domains[s] if u != v]
                    v = alts[int(rng.integers(0, len(alts)))]
                t.append(v)
            noisy.append(tuple(t))
        deltas.append(P.shannon_entropy_bits(noisy)["h_emp"] - h_obs)
    mean_delta = float(np.mean(deltas))
    return dict(
        h_emp=round(h_obs, 4),
        est_one_pass_noise_inflation_bits=round(mean_delta, 4),
        h_noise_adjusted_bits=round(max(0.0, h_obs - max(0.0, mean_delta)), 4),
    )


def main():
    t0 = time.time()
    if not CTRL_JSON.exists():
        raise RuntimeError(f"Control pilot {CTRL_JSON} must run first!")
    ctrl = json.load(open(CTRL_JSON))
    if not ctrl.get("all_gates_pass"):
        raise RuntimeError(f"Control pilot gates failed: {ctrl.get('gates')}")

    rng = np.random.default_rng(SEED)
    rows, kappa, fit_idx, eval_idx = P.load_dataset()
    labs = [r["lab"] for r in rows]
    forms = [str(l.get("F")) for l in labs]
    slot_err = ctrl["slot_err_from_kappa"]

    # === PART 1: INFORMATION CAPACITY (BITS) ===
    seq_F = forms
    seq_cat = [P.slot_tuple(l, P.CAT_SLOTS) for l in labs]
    seq_ext = [P.slot_tuple(l, P.EXT_SLOTS) for l in labs]
    # Also binned RL (4 quantiles of nonzero RL) + EXT_SLOTS as upper-bound capacity check
    nz_rl = [float(l.get("RL") or 0.0) for l in labs if float(l.get("RL") or 0.0) > 0]
    rl_qs = np.quantile(nz_rl, [0.25, 0.5, 0.75]) if nz_rl else [0, 0, 0]
    def bin_rl(v):
        v = float(v or 0.0)
        if v <= 0: return "0"
        return str(int(np.searchsorted(rl_qs, v)) + 1)
    seq_ext_rl = [P.slot_tuple(l, P.EXT_SLOTS) + (bin_rl(l.get("RL")),) for l in labs]

    cap = dict(
        F_only={**P.shannon_entropy_bits(seq_F), **bifolium_boot_entropy(rows, seq_F, rng)},
        L_cat_7slots={
            **P.shannon_entropy_bits(seq_cat),
            **bifolium_boot_entropy(rows, seq_cat, rng),
            **estimate_noise_inflation(labs, P.CAT_SLOTS, slot_err, rng),
        },
        L_ext_9slots={
            **P.shannon_entropy_bits(seq_ext),
            **bifolium_boot_entropy(rows, seq_ext, rng),
            **estimate_noise_inflation(labs, P.EXT_SLOTS, slot_err, rng),
        },
        L_ext_plus_RL4={**P.shannon_entropy_bits(seq_ext_rl), **bifolium_boot_entropy(rows, seq_ext_rl, rng)},
        L_cat_given_F=cond_entropy_bits(seq_cat, forms),
        L_ext_given_F=cond_entropy_bits(seq_ext, forms),
        top10_L_cat_types=[(list(k), int(v), round(v / len(seq_cat), 4)) for k, v in collections.Counter(seq_cat).most_common(10)],
    )

    # Target property bit requirements H(Y)
    prop_entropy = {}
    prop_arrays = {}
    for prop in PROPS:
        arr = np.array([np.nan if r["props"][prop] is None else float(r["props"][prop]) for r in rows], dtype=np.float64)
        prop_arrays[prop] = arr
        valid = [int(round(v)) for v in arr if not np.isnan(v)]
        prop_entropy[prop] = P.shannon_entropy_bits(valid)

    # === PART 2: HELD-OUT RANK ASSOCIATIONS (FIT -> EVAL and reversed EVAL -> FIT) ===
    comp_vec = np.array([P.complexity_score(l) for l in labs], dtype=np.float64)
    heldout_pooled = {}
    p_comp_map, p_ridge_cat_map, p_ridge_ext_map = {}, {}, {}

    for prop in PROPS:
        y = prop_arrays[prop]
        e_valid = [i for i in eval_idx if not np.isnan(y[i])]
        f_valid = [i for i in fit_idx if not np.isnan(y[i])]
        sc_eval = P.spearman_perm(comp_vec[e_valid], y[e_valid], rng, n_perm=N_PERM)
        sc_fit = P.spearman_perm(comp_vec[f_valid], y[f_valid], rng, n_perm=N_PERM)
        rc_fwd = P.fit_eval_ridge_spearman(labs, y, fit_idx, eval_idx, P.CAT_SLOTS, rng, n_perm=N_PERM)
        rc_rev = P.fit_eval_ridge_spearman(labs, y, eval_idx, fit_idx, P.CAT_SLOTS, rng, n_perm=N_PERM)
        re_fwd = P.fit_eval_ridge_spearman(labs, y, fit_idx, eval_idx, P.EXT_SLOTS, rng, n_perm=N_PERM)
        re_rev = P.fit_eval_ridge_spearman(labs, y, eval_idx, fit_idx, P.EXT_SLOTS, rng, n_perm=N_PERM)
        heldout_pooled[prop] = dict(
            complexity_eval=sc_eval,
            complexity_fit=sc_fit,
            ridge_cat_fit_to_eval=rc_fwd,
            ridge_cat_eval_to_fit=rc_rev,
            ridge_ext_fit_to_eval=re_fwd,
            ridge_ext_eval_to_fit=re_rev,
        )
        p_comp_map[prop] = sc_eval["p"]
        p_ridge_cat_map[prop] = rc_fwd["p"]
        p_ridge_ext_map[prop] = re_fwd["p"]

    holm_pooled = dict(
        complexity_eval=holm_adjust(p_comp_map),
        ridge_cat_fit_to_eval=holm_adjust(p_ridge_cat_map),
        ridge_ext_fit_to_eval=holm_adjust(p_ridge_ext_map),
    )

    # === PART 3: STRICTLY WITHIN OPENER FORM F (CONTROLLING FOR F!) ===
    # Test the core properties within the 5 major forms {p, f, t, k, bench}, AND pooled F-residualized ridge!
    within_form = {}
    core_props = ["n_words", "n_lines", "first_line_words", "order", "par_on_page", "folio_num"]
    for fm in ("p", "t", "k", "f", "bench"):
        f_sub = np.array([i for i in fit_idx if forms[i] == fm], dtype=int)
        e_sub = np.array([i for i in eval_idx if forms[i] == fm], dtype=int)
        if len(f_sub) < 12 or len(e_sub) < 12:
            continue
        res_fm = {}
        p_fm = {}
        for prop in core_props:
            y = prop_arrays[prop]
            sc = P.spearman_perm(comp_vec[e_sub], y[e_sub], rng, n_perm=2000)
            re_f = P.fit_eval_ridge_spearman(labs, y, f_sub, e_sub, [s for s in P.EXT_SLOTS if s != "F"], rng, n_perm=2000)
            res_fm[prop] = dict(complexity_eval=sc, ridge_ext_eval=re_f)
            p_fm[prop] = re_f["p"]
        within_form[fm] = dict(n_fit=int(len(f_sub)), n_eval=int(len(e_sub)), results=res_fm, holm_ridge_ext=holm_adjust(p_fm))

    # Also test strictly WITHIN SECTION (herbal, biological, stars) to separate section-level F shift!
    within_section = {}
    for sec in ("herbal", "biological", "stars"):
        f_sub = np.array([i for i in fit_idx if rows[i]["section"] == sec], dtype=int)
        e_sub = np.array([i for i in eval_idx if rows[i]["section"] == sec], dtype=int)
        if len(f_sub) < 15 or len(e_sub) < 15:
            continue
        res_s = {}
        p_s = {}
        sec_props = core_props + (["plant_leaves", "plant_flowers", "plant_roots", "plant_stems"] if sec == "herbal" else [])
        for prop in sec_props:
            y = prop_arrays[prop]
            e_v = [i for i in e_sub if not np.isnan(y[i])]
            sc = P.spearman_perm(comp_vec[e_v], y[e_v], rng, n_perm=2000)
            re_f = P.fit_eval_ridge_spearman(labs, y, f_sub, e_sub, P.EXT_SLOTS, rng, n_perm=2000)
            re_nof = P.fit_eval_ridge_spearman(labs, y, f_sub, e_sub, [s for s in P.EXT_SLOTS if s != "F"], rng, n_perm=2000)
            res_s[prop] = dict(complexity_eval=sc, ridge_ext_eval=re_f, ridge_noF_eval=re_nof)
            p_s[prop] = re_f["p"]
        within_section[sec] = dict(n_fit=int(len(f_sub)), n_eval=int(len(e_sub)), results=res_s, holm_ridge_ext=holm_adjust(p_s))

    # Also test WITHOUT F pooled across all 711 paragraphs (how much of any pooled link is carried by extra slots beyond F?)
    pooled_noF = {}
    p_nof = {}
    for prop in core_props:
        y = prop_arrays[prop]
        r_nof = P.fit_eval_ridge_spearman(labs, y, fit_idx, eval_idx, [s for s in P.EXT_SLOTS if s != "F"], rng, n_perm=N_PERM)
        pooled_noF[prop] = r_nof
        p_nof[prop] = r_nof["p"]
    holm_pooled_noF = holm_adjust(p_nof)

    out = dict(
        round="122",
        issue="#375",
        seed=SEED,
        n_perm=N_PERM,
        elapsed_s=round(time.time() - t0, 2),
        controls_all_gates_pass=True,
        n_rows=len(rows),
        n_fit=len(fit_idx),
        n_eval=len(eval_idx),
        capacity_bits=cap,
        target_property_bits=prop_entropy,
        heldout_pooled=heldout_pooled,
        holm_pooled=holm_pooled,
        heldout_pooled_noF=pooled_noF,
        holm_pooled_noF=holm_pooled_noF,
        within_form=within_form,
        within_section=within_section,
    )
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print(f"WROTE {OUT_JSON} in {out['elapsed_s']}s")
    print("\n=== PART 1: CAPACITY (BITS) ===")
    for k in ("F_only", "L_cat_7slots", "L_ext_9slots", "L_ext_plus_RL4"):
        print(f"  {k:16s}:", cap[k])
    print("  L_cat | F       :", {k: v for k, v in cap["L_cat_given_F"].items() if k != "per_form"})
    print("  L_ext | F       :", {k: v for k, v in cap["L_ext_given_F"].items() if k != "per_form"})
    print("  TOP-5 L_cat     :", cap["top10_L_cat_types"][:5])
    print("\n=== TARGET PROPERTY BITS H(Y) ===")
    for prop, v in prop_entropy.items():
        print(f"  {prop:18s}: H_emp={v['h_emp']:.3f} bits (K={v['k']}, n={v['n']})")
    print("\n=== PART 2: HELD-OUT POOLED (FIT -> EVAL) ===")
    for prop in PROPS:
        r = heldout_pooled[prop]
        print(f"  {prop:18s}: comp rho={r['complexity_eval']['rho']:+.3f} (pH={holm_pooled['complexity_eval'][prop]:.4f}) | ridge_cat rho={r['ridge_cat_fit_to_eval']['rho']:+.3f} (pH={holm_pooled['ridge_cat_fit_to_eval'][prop]:.4f}) | ridge_ext rho={r['ridge_ext_fit_to_eval']['rho']:+.3f} (pH={holm_pooled['ridge_ext_fit_to_eval'][prop]:.4f}) [rev {r['ridge_ext_eval_to_fit']['rho']:+.3f}]")
    print("\n=== POOLED WITHOUT F (EXTRA SLOTS ONLY) ===")
    for prop in core_props:
        r = pooled_noF[prop]
        print(f"  {prop:18s}: rho={r['rho']:+.3f} p={r['p']:.4f} pH={holm_pooled_noF[prop]:.4f}")
    print("\n=== WITHIN OPENER FORM F (HOLM) ===")
    for fm, d in within_form.items():
        sig = {k: (d["results"][k]["ridge_ext_eval"]["rho"], p) for k, p in d["holm_ridge_ext"].items() if p < 0.20}
        print(f"  F={fm:6s} (fit={d['n_fit']}, eval={d['n_eval']}): min_pH={min(d['holm_ridge_ext'].values()):.4f}  notable={sig}")
    print("\n=== WITHIN SECTION (HOLM) ===")
    for sec, d in within_section.items():
        sig = {k: (d["results"][k]["ridge_ext_eval"]["rho"], p, d["results"][k]["ridge_noF_eval"]["rho"], d["results"][k]["ridge_noF_eval"]["p"]) for k, p in d["holm_ridge_ext"].items() if p < 0.25 or d["results"][k]["ridge_noF_eval"]["p"] < 0.05}
        print(f"  sec={sec:12s} (fit={d['n_fit']}, eval={d['n_eval']}): min_pH={min(d['holm_ridge_ext'].values()):.4f}  notable={sig}")


if __name__ == "__main__":
    main()
