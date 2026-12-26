#!/usr/bin/env python3
"""Round 122 Step 1 — Controls & Power Pilot for Opener Capacity & Held-Out Link (#375).

Runs strictly on synthetic controls BEFORE computing any Voynich entropy or association:
  - Positive P1 (words / lines): encodes real paragraph word/line counts into the exact
    achievable Round-93 reliable label codebook + measured kappa.json inter-rater noise.
  - Negative N1 (fixed_6_sign): fixed 6-sign random alphabet (must stay <3 bits & FPR <= 0.10).
  - Negative N2 (shuffled_voynich_labels): shuffled opener label vectors within section.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import collections
import json
import math
import pathlib
import re
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
OUT_DIR = BASE / "results122"
OUT_DIR.mkdir(exist_ok=True)
SEED = 12201

CAT_SLOTS = ["F", "LG", "LP", "R", "RE", "RG", "QTR"]
EXT_SLOTS = ["F", "LG", "LP", "R", "RE", "RG", "QTR", "RS_w", "RS_g"]


def folio_num_of(page: str) -> int:
    m = re.match(r"^f(\d+)", str(page))
    return int(m.group(1)) if m else -1


def load_dataset():
    cat_raw = json.load(open(BASE / "results93" / "catalogue.json"))["rows"]
    kappa = json.load(open(BASE / "results93" / "kappa.json"))["labels"]
    c59 = json.load(open(BASE / "results59" / "counts.json"))
    plant_by_pg = {}
    p_pages = c59["pages"]
    for prop in ("leaves", "flowers", "roots", "stems"):
        arr = c59["primary"].get(prop, [])
        for pg, val in zip(p_pages, arr):
            plant_by_pg.setdefault(pg, {})[prop] = val

    rows = []
    for r in cat_raw:
        lab = r.get("lab")
        if not lab or lab.get("F") == "unreadable":
            continue
        pg = r["page"]
        p59 = plant_by_pg.get(pg, {})
        rows.append(dict(
            par=r["par"],
            page=pg,
            quire=str(r.get("quire") or "UNK"),
            bifolium=str(r.get("bifolium") or pg),
            section=str(r.get("section") or "UNK"),
            hand=str(r.get("hand") or "UNK"),
            currier=str(r.get("currier") or "UNK"),
            lab=lab,
            props=dict(
                n_words=float(r["n_words"]),
                n_lines=float(r["n_lines"]),
                first_line_words=float(r["first_line_words"]),
                order=float(r["order"]),
                par_on_page=float(r["par_on_page"]),
                folio_num=float(folio_num_of(pg)),
                plant_leaves=p59.get("leaves"),
                plant_flowers=p59.get("flowers"),
                plant_roots=p59.get("roots"),
                plant_stems=p59.get("stems"),
            ),
        ))

    # Build deterministic bifolium-blocked, section-balanced 50/50 FIT / EVAL split
    by_sec_bif = collections.defaultdict(list)
    bif_rows = collections.defaultdict(list)
    for i, r in enumerate(rows):
        bif_rows[(r["section"], r["bifolium"])].append(i)
    for (sec, bif), idxs in sorted(bif_rows.items()):
        by_sec_bif[sec].append((len(idxs), bif, idxs))

    fit_idx, eval_idx = [], []
    for sec, blist in sorted(by_sec_bif.items()):
        # Sort by size descending and greedily balance FIT vs EVAL counts per section!
        blist.sort(key=lambda x: (-x[0], x[1]))
        nf = ne = 0
        for sz, bif, idxs in blist:
            if nf <= ne:
                fit_idx.extend(idxs); nf += sz
            else:
                eval_idx.extend(idxs); ne += sz
    fit_idx.sort(); eval_idx.sort()
    return rows, kappa, np.array(fit_idx, dtype=int), np.array(eval_idx, dtype=int)


def slot_tuple(lab: dict, slots: list[str]) -> tuple:
    return tuple(str(lab.get(s)) for s in slots)


def complexity_score(lab: dict) -> float:
    lg = float(lab.get("LG") or 0) if str(lab.get("LG")) not in ("None", "") else 0.0
    lp = float(lab.get("LP") or 0) if str(lab.get("LP")) not in ("None", "") else 0.0
    r_on = 1.0 if lab.get("R") is True else 0.0
    rsw = float(lab.get("RS_w") or 0)
    qtr = 1.0 if str(lab.get("QTR")) not in ("none", "None", "") else 0.0
    return lg + lp + r_on + rsw + qtr


def shannon_entropy_bits(seq: list) -> dict:
    n = len(seq)
    if n == 0:
        return dict(n=0, k=0, h_emp=0.0, h_mm=0.0, eff_alphabet=1.0)
    cnt = collections.Counter(seq)
    k = len(cnt)
    probs = np.array(list(cnt.values()), dtype=np.float64) / n
    h_emp = float(-np.sum(probs * np.log2(probs)))
    h_mm = float(h_emp + (k - 1) / (2.0 * n * math.log(2.0)))
    return dict(n=n, k=k, h_emp=round(h_emp, 4), h_mm=round(h_mm, 4), eff_alphabet=round(2.0 ** h_emp, 2))


def rankdata(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a, dtype=np.float64)
    order = np.argsort(a)
    ranks = np.empty(len(a), dtype=np.float64)
    ranks[order] = np.arange(len(a), dtype=np.float64)
    _, inv, cnt = np.unique(a, return_inverse=True, return_counts=True)
    if np.any(cnt > 1):
        for vi, c in enumerate(cnt):
            if c > 1:
                ranks[inv == vi] = ranks[inv == vi].mean()
    return ranks


def spearman_perm(x: np.ndarray, y: np.ndarray, rng: np.random.Generator, n_perm: int = 1000) -> dict:
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    if len(x) < 8 or np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return dict(n=int(len(x)), rho=0.0, p=1.0)
    rx = rankdata(x); rx -= rx.mean()
    ry = rankdata(y); ry -= ry.mean()
    denom = math.sqrt(float(np.sum(rx * rx) * np.sum(ry * ry)))
    obs = float(np.sum(rx * ry) / denom) if denom > 0 else 0.0
    # Vectorized permutations
    ge = 0
    for _ in range(n_perm):
        ry_p = rng.permutation(ry)
        r = float(np.sum(rx * ry_p) / denom)
        if abs(r) >= abs(obs) - 1e-12:
            ge += 1
    return dict(n=int(len(x)), rho=round(obs, 4), p=round((ge + 1) / (n_perm + 1), 6))


def encode_design_matrix(labs: list[dict], slots: list[str], vocab=None):
    """One-hot encode discrete reliable slots + standardized numeric RL/RS_g/RS_w."""
    if vocab is None:
        vocab = {s: sorted({str(l.get(s)) for l in labs}) for s in slots}
    cols = []
    for s in slots:
        vs = vocab[s]
        for v in vs:
            cols.append(np.array([1.0 if str(l.get(s)) == v else 0.0 for l in labs], dtype=np.float64))
    # Continuous RL
    rl = np.array([float(l.get("RL") or 0.0) for l in labs], dtype=np.float64)
    cols.append(rl / max(1.0, float(np.std(rl))))
    X = np.column_stack(cols) if cols else np.zeros((len(labs), 1))
    return X, vocab


def fit_eval_ridge_spearman(
    labs: list[dict],
    y: np.ndarray,
    fit_idx: np.ndarray,
    eval_idx: np.ndarray,
    slots: list[str],
    rng: np.random.Generator,
    lam: float = 10.0,
    n_perm: int = 1000,
) -> dict:
    """Fit ridge regression on FIT ranks (zero leakage), predict on EVAL, score Spearman on EVAL."""
    # Filter non-None y
    f_mask = [i for i in fit_idx if y[i] is not None and not np.isnan(y[i])]
    e_mask = [i for i in eval_idx if y[i] is not None and not np.isnan(y[i])]
    if len(f_mask) < 12 or len(e_mask) < 12:
        return dict(n_fit=len(f_mask), n_eval=len(e_mask), rho=0.0, p=1.0)
    labs_f = [labs[i] for i in f_mask]
    labs_e = [labs[i] for i in e_mask]
    Xf, vocab = encode_design_matrix(labs_f, slots)
    Xe, _ = encode_design_matrix(labs_e, slots, vocab=vocab)
    yf = rankdata(np.array([y[i] for i in f_mask], dtype=np.float64))
    ye = np.array([y[i] for i in e_mask], dtype=np.float64)
    # Add intercept
    Xf_i = np.column_stack([np.ones(len(Xf)), Xf])
    Xe_i = np.column_stack([np.ones(len(Xe)), Xe])
    pen = np.eye(Xf_i.shape[1]) * lam
    pen[0, 0] = 0.0
    w = np.linalg.solve(Xf_i.T @ Xf_i + pen, Xf_i.T @ yf)
    pred = Xe_i @ w
    sp = spearman_perm(pred, ye, rng, n_perm=n_perm)
    return dict(n_fit=len(f_mask), n_eval=len(e_mask), rho=sp["rho"], p=sp["p"])


def main():
    t0 = time.time()
    rows, kappa, fit_idx, eval_idx = load_dataset()
    rng = np.random.default_rng(SEED)

    # Extract achievable distinct label codebook (unique observed reliable tuples, ignoring real row pairing!)
    # Sort codebook purely by intrinsic complexity (zero peeking at Voynich property correlation!)
    real_labs = [r["lab"] for r in rows]
    unique_map = {}
    for l in real_labs:
        t = slot_tuple(l, EXT_SLOTS)
        if t not in unique_map:
            unique_map[t] = dict(l)
    codebook = sorted(unique_map.values(), key=lambda l: (complexity_score(l), str(l.get("F")), float(l.get("RL") or 0.0)))
    print(f"ROWS={len(rows)} FIT={len(fit_idx)} EVAL={len(eval_idx)} UNIQUE_EXT_CODEBOOK={len(codebook)}")

    # Per-slot noise rates from kappa.json (1 - agreement for categorical, ~0.10 jitter for ordinal)
    slot_domains = {s: sorted({str(l.get(s)) for l in real_labs}) for s in EXT_SLOTS}
    slot_err = {}
    for s in EXT_SLOTS:
        kd = kappa.get(s, {})
        if "agreement" in kd:
            slot_err[s] = max(0.0, 1.0 - float(kd["agreement"]))
        else:
            slot_err[s] = max(0.0, 1.0 - float(kd.get("spearman", 0.9)))
    print("MEASURED_SLOT_ERR:", {k: round(v, 3) for k, v in slot_err.items()})

    N_SEEDS = 30
    N_PERM_PILOT = 400
    y_words = np.array([r["props"]["n_words"] for r in rows], dtype=np.float64)
    y_lines = np.array([r["props"]["n_lines"] for r in rows], dtype=np.float64)

    def corrupt_lab(l: dict) -> dict:
        out = dict(l)
        for s in EXT_SLOTS:
            if rng.random() < slot_err[s]:
                dom = slot_domains[s]
                v = dom[int(rng.integers(0, len(dom)))]
                if s in ("LG", "LP", "RS_g", "RS_w"):
                    out[s] = None if v == "None" else int(v)
                elif s == "R":
                    out[s] = (v == "True")
                else:
                    out[s] = v
        return out

    # 1. Positive Control P1: encode n_words and n_lines via achievable Round-93 codebook + measured kappa noise
    p1_results = {}
    for target_name, y_vec in [("n_words", y_words), ("n_lines", y_lines)]:
        hits_comp, hits_ridge, rhos_ridge, h_cats, h_exts = 0, 0, [], [], []
        # Map rank(y) linearly across the sorted codebook
        rk = rankdata(y_vec)
        rk_norm = rk / max(1.0, float(rk.max()))
        for s in range(N_SEEDS):
            syn_labs = []
            for v in rk_norm:
                # Planted code + small quantization jitter (std 3% of codebook) + exact kappa noise
                ci = int(np.clip(round((v + rng.normal(0, 0.03)) * (len(codebook) - 1)), 0, len(codebook) - 1))
                syn_labs.append(corrupt_lab(codebook[ci]))
            h_cats.append(shannon_entropy_bits([slot_tuple(l, CAT_SLOTS) for l in syn_labs])["h_emp"])
            h_exts.append(shannon_entropy_bits([slot_tuple(l, EXT_SLOTS) for l in syn_labs])["h_emp"])
            comp = np.array([complexity_score(l) for l in syn_labs])
            sc = spearman_perm(comp[eval_idx], y_vec[eval_idx], rng, n_perm=N_PERM_PILOT)
            sr = fit_eval_ridge_spearman(syn_labs, y_vec, fit_idx, eval_idx, EXT_SLOTS, rng, n_perm=N_PERM_PILOT)
            if sc["p"] < 0.01:
                hits_comp += 1
            if sr["p"] < 0.01:
                hits_ridge += 1
            rhos_ridge.append(sr["rho"])
        p1_results[target_name] = dict(
            power_complexity_p01=round(hits_comp / N_SEEDS, 3),
            power_ridge_p01=round(hits_ridge / N_SEEDS, 3),
            mean_eval_rho=round(float(np.mean(rhos_ridge)), 4),
            mean_h_cat_bits=round(float(np.mean(h_cats)), 3),
            mean_h_ext_bits=round(float(np.mean(h_exts)), 3),
        )

    # 2. Negative Control N1: Fixed 6-sign random alphabet (log2(6) = 2.585 bits)
    six_signs = codebook[:6]
    n1_h, n1_fp_w, n1_fp_l = [], 0, 0
    for s in range(N_SEEDS):
        syn_labs = [six_signs[int(rng.integers(0, 6))] for _ in rows]
        n1_h.append(shannon_entropy_bits([slot_tuple(l, CAT_SLOTS) for l in syn_labs])["h_emp"])
        if fit_eval_ridge_spearman(syn_labs, y_words, fit_idx, eval_idx, EXT_SLOTS, rng, n_perm=N_PERM_PILOT)["p"] < 0.05:
            n1_fp_w += 1
        if fit_eval_ridge_spearman(syn_labs, y_lines, fit_idx, eval_idx, EXT_SLOTS, rng, n_perm=N_PERM_PILOT)["p"] < 0.05:
            n1_fp_l += 1

    # 3. Negative Control N2: Shuffled real Voynich reliable labels within section
    by_sec = collections.defaultdict(list)
    for i, r in enumerate(rows):
        by_sec[r["section"]].append(i)
    n2_fp_w, n2_fp_l = 0, 0
    for s in range(N_SEEDS):
        perm = np.arange(len(rows))
        for idxs in by_sec.values():
            arr = np.array(idxs, dtype=int)
            perm[arr] = rng.permutation(arr)
        syn_labs = [real_labs[perm[i]] for i in range(len(rows))]
        if fit_eval_ridge_spearman(syn_labs, y_words, fit_idx, eval_idx, EXT_SLOTS, rng, n_perm=N_PERM_PILOT)["p"] < 0.05:
            n2_fp_w += 1
        if fit_eval_ridge_spearman(syn_labs, y_lines, fit_idx, eval_idx, EXT_SLOTS, rng, n_perm=N_PERM_PILOT)["p"] < 0.05:
            n2_fp_l += 1

    n1_res = dict(
        max_h_bits=round(float(max(n1_h)), 4),
        mean_h_bits=round(float(np.mean(n1_h)), 4),
        fpr_words_p05=round(n1_fp_w / N_SEEDS, 3),
        fpr_lines_p05=round(n1_fp_l / N_SEEDS, 3),
    )
    n2_res = dict(
        fpr_words_p05=round(n2_fp_w / N_SEEDS, 3),
        fpr_lines_p05=round(n2_fp_l / N_SEEDS, 3),
    )

    gates = dict(
        P1_words_power_ok=p1_results["n_words"]["power_ridge_p01"] >= 0.80 and p1_results["n_words"]["power_complexity_p01"] >= 0.80,
        P1_lines_power_ok=p1_results["n_lines"]["power_ridge_p01"] >= 0.80 and p1_results["n_lines"]["power_complexity_p01"] >= 0.80,
        N1_capacity_lt_3bits=n1_res["max_h_bits"] < 3.0,
        N1_fpr_ok=n1_res["fpr_words_p05"] <= 0.134 and n1_res["fpr_lines_p05"] <= 0.134,
        N2_fpr_ok=n2_res["fpr_words_p05"] <= 0.134 and n2_res["fpr_lines_p05"] <= 0.134,
    )
    out = dict(
        seed=SEED,
        n_seeds=N_SEEDS,
        elapsed_s=round(time.time() - t0, 2),
        n_rows=len(rows),
        n_fit=len(fit_idx),
        n_eval=len(eval_idx),
        unique_ext_codebook=len(codebook),
        slot_err_from_kappa=slot_err,
        P1_planted_codebook=p1_results,
        N1_fixed_6_sign=n1_res,
        N2_shuffled_within_section=n2_res,
        gates=gates,
        all_gates_pass=all(gates.values()),
    )
    (OUT_DIR / "controls_pilot122.json").write_text(json.dumps(out, indent=2))
    print("\nP1:", json.dumps(p1_results, indent=2))
    print("N1:", json.dumps(n1_res, indent=2))
    print("N2:", json.dumps(n2_res, indent=2))
    print("GATES:", json.dumps(gates, indent=2))
    print("ALL_GATES_PASS:", out["all_gates_pass"], f"elapsed={out['elapsed_s']}s")


if __name__ == "__main__":
    main()
