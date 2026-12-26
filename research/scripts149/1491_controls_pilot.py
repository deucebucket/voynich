#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 149 (Wave-3 Proposals F & G): Shared Functions & Blind Control Pilot (runs BEFORE Voynich)."""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import rankdata, spearmanr

ROOT = main_root()
WT = code_root()
OUT = WT / "results149"
OUT.mkdir(parents=True, exist_ok=True)

ATOMIC_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|qo|.")
GALLOWS = ("k", "t", "p", "f")
BENCH_G = ("ckh", "cth", "cph", "cfh")


# =============================================================================
# Arm 1 (Proposal F): 2x2 Gallows Parallel-vs-Crossed Contrast
# =============================================================================

def cosine_sim(p: np.ndarray, q: np.ndarray) -> float:
    np_ = float(np.linalg.norm(p))
    nq = float(np.linalg.norm(q))
    if np_ < 1e-12 or nq < 1e-12:
        return 0.0
    return float(np.dot(p, q) / (np_ * nq))


def jsd_bits(p: np.ndarray, q: np.ndarray) -> float:
    m = 0.5 * (p + q)
    def kl(a, b):
        mask = (a > 0) & (b > 0)
        return float(np.sum(a[mask] * np.log2(a[mask] / b[mask])))
    return 0.5 * (kl(p, m) + kl(q, m))


def compute_2x2_from_events(events: list[tuple[str, str, str]], keys=("k", "t", "p", "f"), n_perm: int = 500, n_boot: int = 500, seed: int = 149) -> dict:
    """events = list of (gallows_label, next_symbol, page_id)."""
    k_lbl, t_lbl, p_lbl, f_lbl = keys
    counts = Counter(e[0] for e in events)
    min_c = min(counts[g] for g in keys)
    if min_c < 15:
        return {"skipped": True, "counts": {g: int(counts[g]) for g in keys}, "min_count": int(min_c)}

    vocab = sorted(set(e[1] for e in events))
    v_idx = {v: i for i, v in enumerate(vocab)}
    V = len(vocab)

    def stats_from_mat(M: np.ndarray) -> dict:
        # M is (4, V) raw counts for [k, t, p, f]
        P = M / np.maximum(M.sum(axis=1, keepdims=True), 1e-12)
        c_kf = cosine_sim(P[0], P[3])
        c_tp = cosine_sim(P[1], P[2])
        c_kp = cosine_sim(P[0], P[2])
        c_tf = cosine_sim(P[1], P[3])
        c_kt = cosine_sim(P[0], P[1])
        c_pf = cosine_sim(P[2], P[3])
        j_kf = jsd_bits(P[0], P[3])
        j_tp = jsd_bits(P[1], P[2])
        j_kp = jsd_bits(P[0], P[2])
        j_tf = jsd_bits(P[1], P[3])
        j_kt = jsd_bits(P[0], P[1])
        j_pf = jsd_bits(P[2], P[3])
        return {
            "cos_kf": c_kf, "cos_tp": c_tp, "cos_kp": c_kp, "cos_tf": c_tf,
            "cos_kt": c_kt, "cos_pf": c_pf,
            "jsd_kf": j_kf, "jsd_tp": j_tp, "jsd_kp": j_kp, "jsd_tf": j_tf,
            "jsd_kt": j_kt, "jsd_pf": j_pf,
            "delta_cos": (c_kf + c_tp) - (c_kp + c_tf),
            "delta_jsd": (j_kp + j_tf) - (j_kf + j_tp),
        }

    g_to_i = {g: i for i, g in enumerate(keys)}
    M_obs = np.zeros((4, V), dtype=float)
    pf_next = []
    pf_is_f = []
    by_page: dict[str, np.ndarray] = {}
    for g, nxt, pg in events:
        gi = g_to_i[g]
        ni = v_idx[nxt]
        M_obs[gi, ni] += 1.0
        if pg not in by_page:
            by_page[pg] = np.zeros((4, V), dtype=float)
        by_page[pg][gi, ni] += 1.0
        if gi in (2, 3):
            pf_next.append(ni)
            pf_is_f.append(1 if gi == 3 else 0)

    obs = stats_from_mat(M_obs)
    rng = np.random.default_rng(seed)

    # Exact permutation null: permute {p, f} labels across all {p, f} occurrences in this stratum!
    pf_next_arr = np.array(pf_next, dtype=int)
    n_pf = len(pf_next_arr)
    n_f = int(sum(pf_is_f))
    null_dc = np.empty(n_perm, dtype=float)
    null_dj = np.empty(n_perm, dtype=float)
    for k in range(n_perm):
        perm = rng.permutation(n_pf)
        f_idx = pf_next_arr[perm[:n_f]]
        p_idx = pf_next_arr[perm[n_f:]]
        M_p = M_obs.copy()
        M_p[2] = np.bincount(p_idx, minlength=V)
        M_p[3] = np.bincount(f_idx, minlength=V)
        st = stats_from_mat(M_p)
        null_dc[k] = st["delta_cos"]
        null_dj[k] = st["delta_jsd"]

    p_dc = float((np.sum(null_dc >= obs["delta_cos"]) + 1) / (n_perm + 1))
    p_dj = float((np.sum(null_dj >= obs["delta_jsd"]) + 1) / (n_perm + 1))
    z_dc = (obs["delta_cos"] - float(null_dc.mean())) / max(float(null_dc.std()), 1e-6)
    z_dj = (obs["delta_jsd"] - float(null_dj.mean())) / max(float(null_dj.std()), 1e-6)

    # Page-block bootstrap
    page_mats = list(by_page.values())
    n_pg = len(page_mats)
    boot_dc = np.empty(n_boot, dtype=float)
    boot_dj = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        idxs = rng.integers(0, n_pg, size=n_pg)
        Mb = sum(page_mats[i] for i in idxs)
        st = stats_from_mat(Mb)
        boot_dc[b] = st["delta_cos"]
        boot_dj[b] = st["delta_jsd"]

    return {
        "skipped": False,
        "counts": {g: int(counts[g]) for g in keys},
        "n_pages": n_pg,
        "cos_kt": round(obs["cos_kt"], 4),
        "cos_pf": round(obs["cos_pf"], 4),
        "cos_kf": round(obs["cos_kf"], 4),
        "cos_tp": round(obs["cos_tp"], 4),
        "cos_kp": round(obs["cos_kp"], 4),
        "cos_tf": round(obs["cos_tf"], 4),
        "delta_cos": round(obs["delta_cos"], 4),
        "z_cos": round(z_dc, 2),
        "p_cos": round(p_dc, 5),
        "boot_p_pos_cos": round(float(np.mean(boot_dc > 0)), 4),
        "boot_ci95_cos": [round(float(np.quantile(boot_dc, 0.025)), 4), round(float(np.quantile(boot_dc, 0.975)), 4)],
        "delta_jsd": round(obs["delta_jsd"], 4),
        "z_jsd": round(z_dj, 2),
        "p_jsd": round(p_dj, 5),
        "boot_p_pos_jsd": round(float(np.mean(boot_dj > 0)), 4),
    }


def synth_gallows_events(parallel_strength: float, seed: int) -> dict[str, list[tuple[str, str, str]]]:
    """Synthetic 4-gallows stream with strong Line-1 {p,f} tier shift + optional {k,f}/{t,p} parallel stem pairing."""
    rng = np.random.default_rng(seed)
    V = 12
    syms = [f"s{i}" for i in range(V)]
    # Distinct base profiles for k-stem vs t-stem, plus a strong shared Line-1 tier shift for {p, f}
    base_k = np.array([0.28, 0.22, 0.14, 0.08, 0.06, 0.05, 0.04, 0.04, 0.03, 0.02, 0.02, 0.02])
    base_t = np.array([0.04, 0.05, 0.06, 0.08, 0.24, 0.20, 0.14, 0.06, 0.04, 0.03, 0.03, 0.03])
    tier_l1 = np.array([0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.15, 0.15, 0.15, 0.10, 0.10])
    tier_pf = np.array([0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.18, 0.18, 0.14, 0.11, 0.11])

    def draw_stratum(counts_g: dict[str, int], is_l1: bool) -> list[tuple[str, str, str]]:
        evs = []
        for g, n in counts_g.items():
            if g == "k":
                p = 0.75 * base_k + 0.25 * (tier_l1 if is_l1 else base_k)
            elif g == "t":
                p = 0.75 * base_t + 0.25 * (tier_l1 if is_l1 else base_t)
            elif g == "f":
                p = (1.0 - parallel_strength) * tier_pf + parallel_strength * base_k
            else:  # p
                p = (1.0 - parallel_strength) * tier_pf + parallel_strength * base_t
            p = p / p.sum()
            draws = rng.choice(V, size=n, p=p)
            pgs = rng.integers(0, 60, size=n)
            for d, pg in zip(draws, pgs):
                evs.append((g, syms[int(d)], f"pg{int(pg)}"))
        return evs

    l1 = draw_stratum({"k": 450, "t": 350, "p": 420, "f": 180}, is_l1=True)
    l2 = draw_stratum({"k": 2400, "t": 1500, "p": 250, "f": 90}, is_l1=False)
    return {"ALL": l1 + l2, "LINE1_ALL": l1, "LINE2PLUS": l2}


# =============================================================================
# Arm 2 (Proposal G): Department-Blind -e Density Paragraph Split
# =============================================================================

def holm_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.zeros(m, dtype=float)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, pvals[i] * (m - r)))
        adj[i] = run
    return [round(float(x), 5) for x in adj]


def _fast_spearman(x: np.ndarray, y: np.ndarray) -> float:
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return 0.0
    rx = rankdata(x)
    ry = rankdata(y)
    rx -= rx.mean()
    ry -= ry.mean()
    denom = float(np.sqrt(np.dot(rx, rx) * np.dot(ry, ry)))
    return float(np.dot(rx, ry) / denom) if denom > 1e-12 else 0.0


def eval_proposal_g_stratum(paras: list[dict], n_perm: int = 1000, seed: int = 149) -> dict:
    """Test clean e_frac_no_qo_iin (and raw e_frac) against qo_rate, iin_rate, para_len, gallows_opener_rate."""
    n = len(paras)
    if n < 20:
        return {"skipped": True, "n_paras": n}

    all_toks = [w for p in paras for w in p["words"]]
    p_lens = np.array([len(p["words"]) for p in paras], dtype=int)
    starts = np.zeros(n, dtype=int)
    starts[1:] = np.cumsum(p_lens[:-1])
    L_flt = p_lens.astype(float)

    t_e = np.fromiter((1.0 if "e" in w else 0.0 for w in all_toks), dtype=float, count=len(all_toks))
    t_qo = np.fromiter((1.0 if w.startswith("qo") else 0.0 for w in all_toks), dtype=float, count=len(all_toks))
    t_iin = np.fromiter((1.0 if w.endswith("iin") else 0.0 for w in all_toks), dtype=float, count=len(all_toks))
    t_gal = np.fromiter((1.0 if (w and w[0] in ("k", "t", "p", "f")) else 0.0 for w in all_toks), dtype=float, count=len(all_toks))
    t_cln = (1.0 - t_qo) * (1.0 - t_iin)
    t_cln_e = t_cln * t_e

    def feats_from_order(idx_arr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        e_v = t_e[idx_arr]
        qo_v = t_qo[idx_arr]
        iin_v = t_iin[idx_arr]
        gal_v = t_gal[idx_arr]
        cln_v = t_cln[idx_arr]
        cln_e_v = t_cln_e[idx_arr]

        e_raw = np.add.reduceat(e_v, starts) / L_flt
        qo_r = np.add.reduceat(qo_v, starts) / L_flt
        iin_r = np.add.reduceat(iin_v, starts) / L_flt
        gal0 = gal_v[starts]
        # Exclude token 0 from clean denominator & numerator too
        cln_num = np.add.reduceat(cln_e_v, starts) - cln_e_v[starts]
        cln_den = np.add.reduceat(cln_v, starts) - cln_v[starts]
        e_clean = np.where(cln_den > 0, cln_num / np.maximum(cln_den, 1.0), e_raw)
        return e_raw, e_clean, qo_r, iin_r, gal0

    e_raw, e_clean, qo, iin, gal = feats_from_order(np.arange(len(all_toks), dtype=int))
    plen = L_flt
    covs = {"qo_rate": qo, "iin_rate": iin, "para_len": plen, "gallows_opener": gal}

    hi_raw = (e_raw >= 0.20)
    hi_cln = (e_clean >= 0.20)

    def obs_metrics(e_vec, hi_mask, cov_dict):
        out = {}
        for cname, y in cov_dict.items():
            rho = _fast_spearman(e_vec, y)
            diff = float(y[hi_mask].mean() - y[~hi_mask].mean()) if (hi_mask.any() and (~hi_mask).any()) else 0.0
            out[cname] = {"rho": rho, "diff_hi_minus_lo": diff, "hi_mean": float(y[hi_mask].mean()) if hi_mask.any() else 0.0, "lo_mean": float(y[~hi_mask].mean()) if (~hi_mask).any() else 0.0}
        return out

    obs_cln = obs_metrics(e_clean, hi_cln, covs)
    obs_raw = obs_metrics(e_raw, hi_raw, covs)

    # Null 1: Exact within-stratum TOKEN SHUFFLE (keeps paragraph lengths & exact within-word qo<->e overlap!)
    rng = np.random.default_rng(seed)
    null_tok_rho = {c: np.empty(n_perm) for c in covs}
    n_tok = len(all_toks)
    for k in range(n_perm):
        perm = rng.permutation(n_tok)
        _, ec_s, qo_s, iin_s, gal_s = feats_from_order(perm)
        null_tok_rho["qo_rate"][k] = _fast_spearman(ec_s, qo_s)
        null_tok_rho["iin_rate"][k] = _fast_spearman(ec_s, iin_s)
        null_tok_rho["para_len"][k] = _fast_spearman(ec_s, plen)
        null_tok_rho["gallows_opener"][k] = _fast_spearman(ec_s, gal_s)

    # Null 2: Page-block permutation of e_clean across pages
    pages = sorted(set(p["page_id"] for p in paras))
    pg_to_idx = {pg: [i for i, p in enumerate(paras) if p["page_id"] == pg] for pg in pages}
    pg_e = np.array([float(np.mean(e_clean[pg_to_idx[pg]])) for pg in pages], dtype=float)
    row_pg = np.array([pages.index(p["page_id"]) for p in paras], dtype=int)
    null_pg_rho = {c: np.empty(n_perm) for c in covs}
    for k in range(n_perm):
        perm_pgs = rng.permutation(len(pages))
        e_p = pg_e[perm_pgs[row_pg]]
        for c, y in covs.items():
            null_pg_rho[c][k] = _fast_spearman(e_p, y)

    # Two-sided p-values + Holm across the 4 covariates
    cov_names = list(covs.keys())
    p_tok_list = []
    p_pg_list = []
    res_covs = {}
    for c in cov_names:
        r_obs = obs_cln[c]["rho"]
        # Center null around its mean (which captures any tiny finite-sample bias)
        nt = null_tok_rho[c]
        z_t = (r_obs - float(nt.mean())) / max(float(nt.std()), 1e-6)
        p_t = float((np.sum(np.abs(nt - nt.mean()) >= abs(r_obs - nt.mean())) + 1) / (n_perm + 1))
        np_ = null_pg_rho[c]
        p_p = float((np.sum(np.abs(np_ - np_.mean()) >= abs(r_obs - np_.mean())) + 1) / (n_perm + 1))
        p_tok_list.append(p_t)
        p_pg_list.append(p_p)
        res_covs[c] = {
            "rho_clean": round(r_obs, 4),
            "rho_raw": round(obs_raw[c]["rho"], 4),
            "diff_clean": round(obs_cln[c]["diff_hi_minus_lo"], 4),
            "hi_mean_clean": round(obs_cln[c]["hi_mean"], 4),
            "lo_mean_clean": round(obs_cln[c]["lo_mean"], 4),
            "z_tok_shuf": round(z_t, 2),
            "p_tok_shuf": round(p_t, 5),
            "p_page_perm": round(p_p, 5),
        }
    ph_tok = holm_adjust(p_tok_list)
    ph_pg = holm_adjust(p_pg_list)
    for c, pt, pp in zip(cov_names, ph_tok, ph_pg):
        res_covs[c]["p_holm_tok"] = pt
        res_covs[c]["p_holm_page"] = pp

    return {
        "skipped": False,
        "n_paras": n,
        "n_pages": len(pages),
        "n_hi_clean": int(hi_cln.sum()),
        "n_lo_clean": int((~hi_cln).sum()),
        "n_hi_raw": int(hi_raw.sum()),
        "n_lo_raw": int((~hi_raw).sum()),
        "covariates": res_covs,
    }


def load_voynich_herbal_a_token_pool() -> tuple[list[str], list[int]]:
    """Only token pool & paragraph lengths for constructing NC-G-HOMOG-TOKEN-SHUF (never scores real Voynich!)."""
    by_p: dict[str, list[str]] = {}
    with open(WT / "data/eva_words.jsonl") as f:
        for raw in f:
            row = json.loads(raw)
            if row.get("line_type") != "paragraph":
                continue
            if row.get("currier_language") == "A" and row.get("section") == "herbal":
                w = re.sub(r"[^a-z]", "", row.get("word", ""))
                if w and "?" not in row.get("word", "") and "*" not in row.get("word", ""):
                    by_p.setdefault(row["paragraph_id"], []).append(w)
    ps = [ws for ws in by_p.values() if len(ws) >= 10]
    return [w for ws in ps for w in ws], [len(ws) for ws in ps]


def main():
    print("=== PROPOSAL F BLIND CONTROLS ===")
    pc_f_ev = synth_gallows_events(parallel_strength=0.25, seed=149)
    pc_f_l1 = compute_2x2_from_events(pc_f_ev["LINE1_ALL"], n_perm=500, n_boot=300, seed=149)
    pc_f_l2 = compute_2x2_from_events(pc_f_ev["LINE2PLUS"], n_perm=500, n_boot=300, seed=150)
    pc_f_pass = bool(
        pc_f_l1["delta_cos"] > 0 and pc_f_l1["p_cos"] <= 0.01 and pc_f_l1["p_jsd"] <= 0.01 and pc_f_l1["boot_p_pos_cos"] >= 0.98
        and pc_f_l2["delta_cos"] > 0 and pc_f_l2["p_cos"] <= 0.01 and pc_f_l2["p_jsd"] <= 0.01 and pc_f_l2["boot_p_pos_cos"] >= 0.98
    )
    print(f"  PC-F-PARALLEL L1: dCos={pc_f_l1['delta_cos']:+.4f}(p={pc_f_l1['p_cos']:.4f}, boot={pc_f_l1['boot_p_pos_cos']:.3f}) dJSD={pc_f_l1['delta_jsd']:+.4f}(p={pc_f_l1['p_jsd']:.4f})")
    print(f"  PC-F-PARALLEL L2: dCos={pc_f_l2['delta_cos']:+.4f}(p={pc_f_l2['p_cos']:.4f}, boot={pc_f_l2['boot_p_pos_cos']:.3f}) dJSD={pc_f_l2['delta_jsd']:+.4f}(p={pc_f_l2['p_jsd']:.4f}) -> {'PASS' if pc_f_pass else 'FAIL'}")

    nc_f_fp_l1 = 0
    nc_f_fp_l2 = 0
    for s in range(20):
        ev = synth_gallows_events(parallel_strength=0.0, seed=200 + s)
        r1 = compute_2x2_from_events(ev["LINE1_ALL"], n_perm=200, n_boot=50, seed=300 + s)
        r2 = compute_2x2_from_events(ev["LINE2PLUS"], n_perm=200, n_boot=50, seed=400 + s)
        if r1["p_cos"] < 0.05:
            nc_f_fp_l1 += 1
        if r2["p_cos"] < 0.05:
            nc_f_fp_l2 += 1
    nc_f_pass = bool(nc_f_fp_l1 <= 2 and nc_f_fp_l2 <= 2)
    print(f"  NC-F-TIER-ONLY (20 seeds): L1_fp={nc_f_fp_l1}/20, L2_fp={nc_f_fp_l2}/20 -> {'PASS' if nc_f_pass else 'FAIL'}")

    print("\n=== PROPOSAL G BLIND CONTROLS ===")
    rng = np.random.default_rng(1490)
    # PC-G-SUBREGISTER: 120 synthetic paragraphs (60 Low-e + 60 High-e with planted qo + gallows_opener shifts)
    syn_paras = []
    for i in range(120):
        hi = (i >= 60)
        L = int(rng.integers(14, 38))
        ws = []
        # Token 0: gallows opener 90% in Low-e vs 68% in High-e
        if rng.random() < (0.68 if hi else 0.90):
            ws.append("pchedy" if hi else "pchol")
        else:
            ws.append("ohedy" if hi else "ochol")
        for _ in range(L - 1):
            r = rng.random()
            if r < (0.14 if hi else 0.06):
                ws.append("qokain")
            elif r < (0.34 if hi else 0.14):
                ws.append("chedy")  # clean bare-e word
            elif r < 0.50:
                ws.append("daiin")
            else:
                ws.append("chol")
        syn_paras.append({"page_id": f"sp{i//2}", "words": ws})
    pc_g = eval_proposal_g_stratum(syn_paras, n_perm=1000, seed=149)
    pc_g_pass = bool(pc_g["covariates"]["qo_rate"]["p_holm_tok"] <= 0.005 and pc_g["covariates"]["gallows_opener"]["p_holm_tok"] <= 0.02)
    print(f"  PC-G-SUBREGISTER: qo rho={pc_g['covariates']['qo_rate']['rho_clean']:+.3f}(p_holm={pc_g['covariates']['qo_rate']['p_holm_tok']:.4f}), gal0 rho={pc_g['covariates']['gallows_opener']['rho_clean']:+.3f}(p_holm={pc_g['covariates']['gallows_opener']['p_holm_tok']:.4f}) -> {'PASS' if pc_g_pass else 'FAIL'}")

    # NC-G-HOMOG-TOKEN-SHUF: 50 independent shuffled copies of Herbal-A token pool (preserves real within-word qo<->e overlap!)
    ha_pool, ha_lens = load_voynich_herbal_a_token_pool()
    nc_g_fp = 0
    n_nc_g = 50
    for s in range(n_nc_g):
        perm = rng.permutation(len(ha_pool))
        ps = []
        idx = 0
        for pi, L in enumerate(ha_lens):
            ps.append({"page_id": f"hp{pi//2}", "words": [ha_pool[perm[j]] for j in range(idx, idx + L)]})
            idx += L
        rg = eval_proposal_g_stratum(ps, n_perm=300, seed=600 + s)
        min_ph = min(v["p_holm_tok"] for v in rg["covariates"].values())
        if min_ph < 0.05:
            nc_g_fp += 1
    nc_g_pass = bool(nc_g_fp <= 5)
    print(f"  NC-G-HOMOG-TOKEN-SHUF ({n_nc_g} seeds): fp={nc_g_fp}/{n_nc_g} -> {'PASS' if nc_g_pass else 'FAIL'}")

    all_pass = bool(pc_f_pass and nc_f_pass and pc_g_pass and nc_g_pass)
    out = {
        "all_passed": all_pass,
        "proposal_f": {"pc_pass": pc_f_pass, "nc_pass": nc_f_pass, "pc_l1": pc_f_l1, "pc_l2": pc_f_l2, "nc_fp_l1": nc_f_fp_l1, "nc_fp_l2": nc_f_fp_l2},
        "proposal_g": {"pc_pass": pc_g_pass, "nc_pass": nc_g_pass, "pc_res": pc_g, "nc_fp": nc_g_fp, "nc_seeds": n_nc_g},
    }
    with open(OUT / "controls_149.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n=== ALL ROUND 149 CONTROLS: {'PASS' if all_pass else 'FAIL'} ===")


if __name__ == "__main__":
    main()
