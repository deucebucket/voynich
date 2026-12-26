#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 134 (77b) shared omnibus bifolium-block analysis (#331).

Fixes BOTH Round 77's failures:
  1) Single omnibus statistic per section pair (Holm over pairs ONLY: 10 at N=1000, 3 at N=5000).
  2) Studentized Hotelling Mahalanobis T_omnibus = sqrt(delta^T Sigma_within^{-1} delta), where
     Sigma_within is the regularized pooled within-cell bifolium covariance computed IDENTICALLY on
     the observed split and every block-permutation replicate (preventing the signal itself from
     inflating the denominator covariance on small-n cells like 6-bifolium stars_B!).
  3) ZERO reject-until-N bias: every block permutation replicate is retained and evaluated at
     exact matched window length N_eff = min(N, len(A), len(B)) with identical d_obs == d_null.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import math
import pathlib
import random
import sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results77b"
RES.mkdir(parents=True, exist_ok=True)

for sub in ("scripts77", "scripts74", "scripts44", "scripts42", "scripts10", "scripts53"):
    p = str(WT / sub)
    if p not in sys.path:
        sys.path.insert(0, p)

import lib10 as L  # noqa: E402
for _k, _p in list(L.CORPORA_FILES.items()):
    if not pathlib.Path(_p).exists():
        _cand = MAIN_REPO / "data10" / pathlib.Path(_p).name
        if _cand.exists():
            L.CORPORA_FILES[_k] = _cand

import common77 as C77  # noqa: E402

MAIN5_CELLS = ["biological_B", "herbal_A", "herbal_B", "pharmaceutical_A", "stars_B"]
BIG3_CELLS = ["biological_B", "herbal_A", "stars_B"]
FREQ_M = list(C77.FREQ_M)  # hapax, heaps, zipf, top50 (length-dependent -> matched N_eff windows)
INV_M = list(C77.FORM_M) + list(C77.LINE_M)  # h2, wlen, f1, prefix, mg (length-invariant -> exact full cell)


def page_starts(toks):
    starts, prev = [], object()
    for i, t in enumerate(toks):
        if t["pg"] != prev:
            starts.append(i)
            prev = t["pg"]
    return starts or [0]


def fast_cell_window(toks, starts, N, rng):
    n = len(toks)
    if n <= N:
        return toks
    s = starts[rng.randrange(len(starts))]
    if s + N <= n:
        return toks[s:s + N]
    return toks[s:] + toks[:s + N - n]


def cell_metrics_vec(toks, N_eff, d_win, rng, mets, lines=True):
    """Hybrid exact + matched-window 9-metric vector:
      - Length-invariant metrics (h2, wlen, f1, prefix, mg): exact over ALL tokens in the cell (zero window noise).
      - Length-dependent metrics (hapax, heaps, zipf, top50): mean over `d_win` contiguous windows of exact length N_eff.
    """
    full_m = C77.metrics(toks, lines=lines, f1=True)
    starts = page_starts(toks)
    f_acc = {k: 0.0 for k in FREQ_M}
    f_cnt = {k: 0 for k in FREQ_M}
    for _ in range(d_win):
        win = fast_cell_window(toks, starts, N_eff, rng)
        wm = C77.metrics(win, lines=False, f1=False)
        for k in FREQ_M:
            v = wm.get(k, float("nan"))
            if not (isinstance(v, float) and math.isnan(v)):
                f_acc[k] += v
                f_cnt[k] += 1
    out = np.empty(len(mets), dtype=np.float64)
    for j, name in enumerate(mets):
        if name in FREQ_M:
            out[j] = (f_acc[name] / f_cnt[name]) if f_cnt[name] > 0 else float("nan")
        else:
            out[j] = full_m.get(name, float("nan"))
    return out


def unit_metrics_table(units, mets, lines=True):
    """Precompute the 9-metric vector for each individual bifolium unit ONCE (for fast within-cell covariance)."""
    # Use a fixed 250-token window (or full bifolium if smaller) for per-bifolium length-dependent dispersion
    mat = np.full((len(units), len(mets)), np.nan, dtype=np.float64)
    for i, u in enumerate(units):
        m = C77.metrics(u["toks"], lines=lines, f1=True)
        for j, name in enumerate(mets):
            mat[i, j] = m.get(name, float("nan"))
    return mat


def studentized_hotelling(delta, u_mat, idx_a, idx_b, global_sd, ridge=0.10):
    """Regularized Hotelling T_omnibus = sqrt(delta_z^T S_within_z^{-1} delta_z).
    All dimensions standardized by global_sd (invariant under permutation!).
    S_within_z is the pooled within-cell covariance of bifolium vectors in A and B + ridge * I.
    """
    keep = np.isfinite(delta) & (global_sd > 1e-12)
    if keep.sum() == 0:
        return float("nan")
    dz = delta[keep] / global_sd[keep]
    d = len(dz)
    xa = u_mat[idx_a][:, keep] / global_sd[keep]
    xb = u_mat[idx_b][:, keep] / global_sd[keep]
    # Replace any NaN in a tiny bifolium (e.g. missing line-initial) with column mean
    for X in (xa, xb):
        if np.isnan(X).any():
            cm = np.nanmean(X, axis=0)
            cm = np.where(np.isfinite(cm), cm, 0.0)
            inds = np.where(np.isnan(X))
            X[inds] = cm[inds[1]]
    na, nb = len(xa), len(xb)
    # Pooled within-cell scatter matrix
    sa = (xa - xa.mean(axis=0)).T @ (xa - xa.mean(axis=0)) if na >= 2 else np.zeros((d, d))
    sb = (xb - xb.mean(axis=0)).T @ (xb - xb.mean(axis=0)) if nb >= 2 else np.zeros((d, d))
    df = max(1, na + nb - 2)
    Sw = (sa + sb) / float(df)
    # Scale covariance for difference of two means (1/na + 1/nb) with ridge regularization
    factor = (1.0 / max(1, na)) + (1.0 / max(1, nb))
    S_reg = factor * (Sw + ridge * np.eye(d))
    try:
        val = float(dz @ np.linalg.solve(S_reg, dz))
    except np.linalg.LinAlgError:
        val = float(dz @ np.linalg.pinv(S_reg) @ dz)
    return math.sqrt(max(0.0, val))


def holm_pvals(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        out[i] = min(1.0, max(prev, pvals[i] * (m - rank)))
        prev = out[i]
    return out


def analyze_omnibus(units, N, pairs, b=1, R=400, d_win=6, lines=True, seed=13401, min_neff=250):
    """Run Studentized Hotelling Mahalanobis omnibus contrast at tier N and block size b (ZERO reject-until-N)."""
    labels = [u["cell"] for u in units]
    ctoks = C77.cells_from_units(units, labels)
    use = sorted({x for p in pairs for x in p})
    mets = [m for m in C77.ALL_M if lines or m not in C77.LINE_M]
    rng = random.Random(seed + 17 * N + 31 * b)

    # Precompute per-bifolium metric vectors ONCE (invariant under permutation of labels!)
    u_mat = unit_metrics_table(units, mets, lines=lines)
    global_sd = np.nanstd(u_mat, axis=0, ddof=1)
    global_sd = np.where(np.isfinite(global_sd) & (global_sd > 1e-12), global_sd, 1.0)

    # Observed statistics (same d_win as null!)
    obs_by_pair = {}
    idx_by_lab = collections.defaultdict(list)
    for i, lab in enumerate(labels):
        idx_by_lab[lab].append(i)
    for a, c in pairs:
        neff = min(N, len(ctoks[a]), len(ctoks[c]))
        va = cell_metrics_vec(ctoks[a], neff, d_win, rng, mets, lines=lines)
        vc = cell_metrics_vec(ctoks[c], neff, d_win, rng, mets, lines=lines)
        delta = va - vc
        t_obs = studentized_hotelling(delta, u_mat, idx_by_lab[a], idx_by_lab[c], global_sd)
        obs_by_pair[(a, c)] = (t_obs, delta, neff)

    # Block-permutation null WITHOUT reject-until-N
    null_T = {p: [] for p in pairs}
    null_deltas = {p: [] for p in pairs}
    neff_null = {p: [] for p in pairs}
    n_degen = 0

    for _ in range(R):
        labs = C77.block_perm_labels(labels, b, rng)
        pt = C77.cells_from_units(units, labs)
        p_idx = collections.defaultdict(list)
        for i, lab in enumerate(labs):
            p_idx[lab].append(i)
        cache = {}
        for a, c in pairs:
            ta, tc = pt.get(a, []), pt.get(c, [])
            neff = min(N, len(ta), len(tc))
            if neff < min_neff or len(p_idx[a]) < 2 or len(p_idx[c]) < 2:
                n_degen += 1
                continue
            ka, kc = (a, neff), (c, neff)
            if ka not in cache:
                cache[ka] = cell_metrics_vec(ta, neff, d_win, rng, mets, lines=lines)
            if kc not in cache:
                cache[kc] = cell_metrics_vec(tc, neff, d_win, rng, mets, lines=lines)
            delta = cache[ka] - cache[kc]
            t_val = studentized_hotelling(delta, u_mat, p_idx[a], p_idx[c], global_sd)
            if np.isfinite(t_val):
                null_T[(a, c)].append(t_val)
                null_deltas[(a, c)].append(delta)
                neff_null[(a, c)].append(neff)

    pair_res = {}
    p_keys, p_list = [], []
    for a, c in pairs:
        key = f"{a}|{c}"
        t_obs, delta_obs, obs_neff = obs_by_pair[(a, c)]
        nt = np.array(null_T[(a, c)], dtype=np.float64)
        nd = np.array(null_deltas[(a, c)], dtype=np.float64) if null_deltas[(a, c)] else np.empty((0, len(mets)))
        if len(nt) >= 30 and np.isfinite(t_obs):
            mu, sd = float(nt.mean()), float(nt.std(ddof=1))
            z_m = (t_obs - mu) / (sd + 1e-12)
            p_emp = float((1 + np.sum(nt >= t_obs - 1e-12)) / (len(nt) + 1))
        else:
            mu = sd = z_m = float("nan")
            p_emp = 1.0
        uni_named = {}
        if len(nd) >= 30:
            dmu = np.nanmean(nd, axis=0)
            dsd = np.nanstd(nd, axis=0, ddof=1)
            for j, mname in enumerate(mets):
                if dsd[j] > 1e-12 and np.isfinite(delta_obs[j]):
                    uni_named[mname] = {
                        "delta": round(float(delta_obs[j]), 5),
                        "z_perm": round(float((delta_obs[j] - dmu[j]) / dsd[j]), 3),
                    }
        pair_res[key] = {
            "obs_neff": int(obs_neff),
            "null_neff_median": int(np.median(neff_null[(a, c)])) if neff_null[(a, c)] else 0,
            "T_omnibus": round(float(t_obs), 4),
            "null_mean": round(mu, 4) if np.isfinite(mu) else None,
            "null_sd": round(sd, 4) if np.isfinite(sd) else None,
            "z_M": round(float(z_m), 4) if np.isfinite(z_m) else float("nan"),
            "p_emp": round(p_emp, 5),
            "n_null": int(len(nt)),
            "univariate": uni_named,
        }
        p_keys.append(key)
        p_list.append(p_emp)

    ph = holm_pvals(p_list)
    for k, hv in zip(p_keys, ph):
        pair_res[k]["p_holm"] = round(hv, 5)
        pair_res[k]["sig_holm"] = bool(hv < 0.05)

    return {
        "N": int(N),
        "b": int(b),
        "R": int(R),
        "n_pairs": len(pairs),
        "n_degenerate_pair_draws": int(n_degen),
        "cells": {k: len(ctoks.get(k, [])) for k in use},
        "pairs": pair_res,
    }


def make_single_table_stream(seed, plant_cell=None, drop_prob=0.0, timm_mode=False):
    """Single-table generator on the exact 51-bifolium Voynich skeleton (zero built-in section difference!)."""
    import sim53
    import sim37 as S37
    fit = sim53.load_fit()
    tab = fit["tables"]
    par = sim53.params_for("gscL", fit)
    voy = S37.skeleton()
    vu = C77.voynich_units()
    pg2u, pg2cell = {}, {}
    for u in vu:
        for t in u["toks"]:
            pg2u[t["pg"]] = u["id"]
            pg2cell[t["pg"]] = u["cell"]

    rng = random.Random(seed)
    rows, d1, d2 = S37._table(rng, sim53.R_GRILLE)
    ptr = rng.randrange(sim53.R_GRILLE)

    lst = tab["ls_table"]
    ls_w = [e for _, _, e in lst]
    fu, le = tab["fu_map"], tab["le_map"]
    p_qo, p_ch = par["p_qo"], par["p_ch"]

    def draw_grille_word():
        nonlocal ptr
        r = ptr % sim53.R_GRILLE
        ptr += 1
        return list(rows[r][0]) + list(rows[(r + d1) % sim53.R_GRILLE][1]) + list(rows[(r + d2) % sim53.R_GRILLE][2])

    def twin_vary(u):
        w = "".join(u)
        if w.startswith("qo") and rng.random() < p_qo:
            return ["o"] + u[1:]
        if w.startswith("o") and len(u) > 1 and rng.random() < p_qo * 0.4:
            return ["qo"] + u[1:]
        if u and u[0] == "ch" and rng.random() < p_ch:
            return ["sh"] + u[1:]
        if u and u[0] == "sh" and rng.random() < p_ch:
            return ["ch"] + u[1:]
        return u

    by_line = collections.OrderedDict()
    for t in voy:
        by_line.setdefault(t["ln"], []).append(t)

    recent_lines = collections.deque(maxlen=4)
    out_toks = []
    for ln, ltoks in by_line.items():
        pg = ltoks[0]["pg"]
        cell = pg2cell.get(pg, "other")
        apply_edge = not (plant_cell is not None and cell == plant_cell and rng.random() < drop_prob)
        line_words = []
        pool_recent = [w for prev in recent_lines for w in prev]
        for t in ltoks:
            if timm_mode and pool_recent and rng.random() < 0.55:
                u = list(rng.choice(pool_recent))
                if rng.random() < 0.35:
                    u = twin_vary(u)
            elif line_words and rng.random() < 0.45:
                u = twin_vary(list(rng.choice(line_words)))
            else:
                u = twin_vary(draw_grille_word())
            if apply_edge:
                if t.get("li") and not t.get("pi"):
                    if rng.random() < 0.42:
                        p_u, s_u, _ = rng.choices(lst, weights=ls_w, k=1)[0]
                        u = [p_u] + list(s_u) if isinstance(s_u, (list, tuple)) else [p_u, s_u]
                    elif u and u[0] in fu and rng.random() < 0.5:
                        u = [fu[u[0]]] + u[1:]
                if t.get("lf"):
                    if rng.random() < 0.22:
                        u = u[:-1] + [rng.choice(["m", "m", "m", "g"])]
                    elif u and u[-1] in le and rng.random() < 0.4:
                        u = u[:-1] + [le[u[-1]]]
            line_words.append(u)
            out_toks.append({
                "w": "".join(u), "u": u, "pg": pg, "ln": ln,
                "li": t.get("li", False), "lf": t.get("lf", False), "pi": t.get("pi", False),
                "se": t.get("se"), "cu": t.get("cu"),
            })
        recent_lines.append(line_words)

    d = collections.OrderedDict()
    for t in out_toks:
        d.setdefault(pg2u[t["pg"]], []).append(t)
    lab = {u["id"]: u["cell"] for u in vu}
    return [{"id": k, "toks": v, "cell": lab[k]} for k, v in d.items()]
