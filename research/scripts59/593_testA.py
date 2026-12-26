#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 59 Test A: part counts vs per-page text measures.
A1 partial Spearman (covariates: log page area, draw share, hand x Currier), 10,000 permutations
within hand x Currier strata, Holm and max-|rho| family-wise p.  A2 exact / +-1 matches vs page
shuffle (10,000).  Positive controls (planted lines = leaves + noise), negative controls (shuffled
page assignment, five corpus controls).  Output: results59/testA.json
"""
import json
import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common59 as K  # noqa: E402

N_PERM = 10000
N_PC = 200
SEED = 59300


def holm(p):
    p = np.asarray(p, float)
    out = np.full(p.shape, np.nan)
    ok = np.isfinite(p)
    idx = np.argsort(np.where(ok, p, np.inf))
    m = ok.sum()
    run = 0.0
    for r, i in enumerate(idx[:m]):
        run = max(run, min(1.0, (m - r) * p[i]))
        out[i] = run
    return out


def strata_perms(strata, n, rng):
    groups = {}
    for i, s in enumerate(strata):
        groups.setdefault(s, []).append(i)
    groups = [np.array(g) for g in groups.values()]
    P = np.tile(np.arange(len(strata)), (n, 1))
    for g in groups:
        for r in range(n):
            P[r, g] = g[rng.permutation(len(g))]
    return P


def a1(C, M, X, perms, cols=None):
    """C: n x c counts, M: n x m measures. Returns dict with rho, raw p, Holm, family-wise p, null max."""
    Rc = K.residual_ranks(C, X)
    Rm = K.residual_ranks(M, X)
    if cols is not None:
        Rm = Rm[:, cols]
    rho = Rc.T @ Rm
    ok = np.isfinite(rho)
    a = np.abs(np.where(ok, rho, 0))
    ge = np.zeros(rho.shape)
    mx = np.empty(len(perms))
    RcF = np.nan_to_num(Rc)
    RmF = np.nan_to_num(Rm)
    for r, pm in enumerate(perms):
        rp = np.abs(RcF[pm].T @ RmF)
        ge += rp >= a - 1e-12
        mx[r] = rp[ok].max()
    praw = np.where(ok, (ge + 1) / (len(perms) + 1), np.nan)
    pfw = np.where(ok, (np.sum(mx[None, None, :] >= a[..., None] - 1e-12, axis=2) + 1) / (len(perms) + 1), np.nan)
    ph = holm(praw.ravel()).reshape(praw.shape)
    return {"rho": rho, "p_raw": praw, "p_holm": ph, "p_fw": pfw, "null_max": mx,
            "thr95": float(np.quantile(mx, 0.95)), "Rc": Rc, "Rm": Rm}


def a2(C, T, shuffles):
    """C: n x c counts, T: n x t targets (raw). exact and +-1 rates with shuffle null."""
    res = {}
    for kind, tol in (("exact", 0.5), ("pm1", 1.5)):
        def rate(Cx):
            return (np.abs(Cx[:, :, None] - T[:, None, :]) < tol).mean(0)
        obs = rate(C)
        ge = np.zeros(obs.shape)
        mx = np.empty(len(shuffles))
        for r, pm in enumerate(shuffles):
            rr = rate(C[pm])
            ge += rr >= obs - 1e-12
            mx[r] = rr.max()
        null_mean = np.mean([rate(C[pm]) for pm in shuffles[:2000]], axis=0)
        res[kind] = {"rate": obs, "null_mean": null_mean, "p_raw": (ge + 1) / (len(shuffles) + 1),
                     "p_fw": (np.sum(mx[None, None, :] >= obs[..., None] - 1e-12, axis=2) + 1) / (len(shuffles) + 1),
                     "thr95": float(np.quantile(mx, 0.95)), "null_max": mx}
    return res


def table_rows(res, parts, measures, top=None):
    rows = []
    for i, c in enumerate(parts):
        for j, m in enumerate(measures):
            rows.append({"count": c, "measure": m, "rho": res["rho"][i, j], "p_raw": res["p_raw"][i, j],
                         "p_holm": res["p_holm"][i, j], "p_fw": res["p_fw"][i, j]})
    rows.sort(key=lambda r: (np.inf if r["p_raw"] is None or not np.isfinite(r["p_raw"]) else r["p_raw"]))
    return rows if top is None else rows[:top]


def main():
    rng = np.random.default_rng(SEED)
    P = K.pages()
    n = len(P)
    tab, src = K.count_table("primary")
    tabA, _ = K.count_table("raterA")
    tab67, _ = K.count_table("primary", f4v_leaves=67)
    C = np.column_stack([tab[k] for k in K.PARTS])
    CA = np.column_stack([tabA[k] for k in K.PARTS])
    C67 = np.column_stack([tab67[k] for k in K.PARTS])
    assert np.isfinite(C).all() and np.isfinite(CA).all(), "missing counts"
    TM = json.loads((K.RES / "text_measures.json").read_text())
    M = np.array(TM["corpora"]["voynich"]["M"])
    area, share, strata = K.covariates()
    X, lev = K.design(area, share, strata)
    perms = strata_perms(strata, N_PERM, rng)
    shuffles = np.array([rng.permutation(n) for _ in range(N_PERM)])
    out = {"n_pages": n, "strata_levels": lev, "strata_counts": {l: strata.count(l) for l in lev},
           "n_perm": N_PERM, "parts": K.PARTS, "measures": K.MEASURES}

    # ---------------- A1
    r = a1(C, M, X, perms)
    out["A1_primary"] = {"thr95_max_abs_rho": r["thr95"], "rows": table_rows(r, K.PARTS, K.MEASURES),
                         "n_raw_lt_05": int(np.nansum(r["p_raw"] < 0.05)),
                         "n_holm_lt_05": int(np.nansum(r["p_holm"] < 0.05)),
                         "n_fw_lt_05": int(np.nansum(r["p_fw"] < 0.05))}
    rA = a1(CA, M, X, perms)
    out["A1_raterA_only"] = {"thr95_max_abs_rho": rA["thr95"], "rows": table_rows(rA, K.PARTS, K.MEASURES),
                             "n_raw_lt_05": int(np.nansum(rA["p_raw"] < 0.05)),
                             "n_fw_lt_05": int(np.nansum(rA["p_fw"] < 0.05))}
    r67 = a1(C67, M, X, perms[:2000])
    out["A1_f4v67_leaves"] = table_rows(r67, K.PARTS, K.MEASURES)[:5]
    # rho of the primary-table pairs in the rater-A table (same sign check)
    out["A1_primary_vs_raterA_rho_corr"] = float(np.corrcoef(np.nan_to_num(r["rho"]).ravel(), np.nan_to_num(rA["rho"]).ravel())[0, 1])

    # ---------------- A2
    ti = [K.MEASURES.index(t) for t in K.MATCH_TARGETS]
    T = M[:, ti]
    m2 = a2(C, T, shuffles)
    out["A2_primary"] = {}
    for kind in ("exact", "pm1"):
        rows = []
        for i, c in enumerate(K.PARTS):
            for j, t in enumerate(K.MATCH_TARGETS):
                rows.append({"count": c, "target": t, "rate": m2[kind]["rate"][i, j],
                             "null_mean": m2[kind]["null_mean"][i, j], "p_raw": m2[kind]["p_raw"][i, j],
                             "p_fw": m2[kind]["p_fw"][i, j]})
        rows.sort(key=lambda x: x["p_raw"])
        out["A2_primary"][kind] = {"thr95_max_rate": m2[kind]["thr95"], "rows": rows,
                                   "n_fw_lt_05": int(np.sum(m2[kind]["p_fw"] < 0.05))}
    m2A = a2(CA, T, shuffles[:2000])
    out["A2_raterA_only_min_fw"] = {k: float(m2A[k]["p_fw"].min()) for k in m2A}

    # ---------------- positive controls
    from scipy.stats import rankdata
    li = K.PARTS.index("leaves")
    j2 = K.MEASURES.index("M2_lines")
    leaves = C[:, li]
    Rc_leaves = r["Rc"][:, li]

    def resid_col(y):
        R = rankdata(y)
        beta, *_ = np.linalg.lstsq(X, R, rcond=None)
        e = R - X @ beta
        e = e - e.mean()
        nr = np.linalg.norm(e)
        return e / nr if nr > 0 else e

    agr = json.loads((K.RES / "agreement.json").read_text())
    s_ab = agr["A_vs_B"]["leaves"].get("sd_log_ratio", 0.5)
    pc = {"A1": {}, "A2": {}, "A1_with_rater_noise": {}, "s_AB_log1p_leaves": s_ab}
    thr1 = r["thr95"]
    thr_ex, thr_pm = m2["exact"]["thr95"], m2["pm1"]["thr95"]
    for sd in (0, 1, 2, 3):
        d1 = d2 = 0
        for _ in range(N_PC):
            y = np.maximum(1, leaves + np.round(rng.normal(0, sd, n)))
            if abs(Rc_leaves @ resid_col(y)) > thr1:
                d1 += 1
            rate = np.mean(np.abs(leaves - y) < (0.5 if sd <= 1 else 1.5))
            if rate > (thr_ex if sd <= 1 else thr_pm):
                d2 += 1
        pc["A1"][f"sd{sd}"] = d1 / N_PC
        pc["A2"][f"sd{sd}"] = d2 / N_PC
    for sd in (1, 2):
        d = 0
        for _ in range(N_PC):
            y = np.maximum(1, leaves + np.round(rng.normal(0, sd, n)))
            obs_leaves = np.maximum(0, np.round(np.expm1(np.log1p(leaves) + rng.normal(0, s_ab, n))))
            if abs(resid_col(obs_leaves) @ resid_col(y)) > thr1:
                d += 1
        pc["A1_with_rater_noise"][f"sd{sd}"] = d / N_PC
    pc["gate_A1_sd2_ge_0.80"] = pc["A1"]["sd2"] >= 0.80
    pc["gate_A2_sd0_ge_0.80"] = pc["A2"]["sd0"] >= 0.80
    out["positive_controls"] = pc

    # ---------------- negative controls
    fp1 = fp2 = 0
    for _ in range(N_PC):
        pm = rng.permutation(n)
        Rcs = K.residual_ranks(C[pm], X)
        if np.nanmax(np.abs(Rcs.T @ r["Rm"])) > thr1:
            fp1 += 1
        Cs = C[pm]
        rate = (np.abs(Cs[:, :, None] - T[:, None, :]) < 0.5).mean(0)
        if rate.max() > thr_ex:
            fp2 += 1
    out["negative_shuffled_assignment"] = {"A1_fw_false_positive_rate": fp1 / N_PC,
                                           "A2_exact_fw_false_positive_rate": fp2 / N_PC,
                                           "gate_le_0.075": (fp1 / N_PC <= 0.075) and (fp2 / N_PC <= 0.075)}

    # ---------------- corpus controls (M10-M13 only; M1-M7 identical by construction)
    cols = [K.MEASURES.index(m) for m in ("M10_prefix_share", "M11_firstglyph_repeat", "M12_types", "M13_glyphs")]
    out["corpus_controls"] = {}
    for name, d in TM["corpora"].items():
        Mc = np.array(d["M"])
        rc = a1(C, Mc, X, perms[:N_PERM], cols=cols)
        best = table_rows(rc, K.PARTS, [K.MEASURES[c] for c in cols], top=3)
        out["corpus_controls"][name] = {"min_p_fw": float(np.nanmin(rc["p_fw"])),
                                        "n_raw_lt_05": int(np.nansum(rc["p_raw"] < 0.05)),
                                        "n_pairs": int(np.isfinite(rc["p_raw"]).sum()), "best": best}

    # ---------------- Owner-only descriptive table
    J = K.owner_counts()
    jrows = []
    for p in P:
        if p in J:
            i = P.index(p)
            jrows.append({"page": p, **J[p], **{m: M[i, K.MEASURES.index(m)] for m in
                          ("M1_paragraphs", "M2_lines", "M3_words", "M6_lines_first_par", "M7_words_first_line",
                           "M8_gallows", "M9_pf_gallows")}})
    out["owner_pages"] = jrows
    # f4v per-vine counts vs its paragraph line counts (descriptive)
    voy = K.control_corpus("voynich")
    g = K.by_page(voy)
    out["descriptive_pages"] = {}
    for p in ("f1v", "f4v", "f2r", "f7r", "f3v"):
        pars = K.page_structure(g[p])
        out["descriptive_pages"][p] = {"lines_per_paragraph": [len(x) for x in pars],
                                       "words_per_line": [len(l) for x in pars for l in x],
                                       "first_units_per_line": [l[0]["u"][0] for x in pars for l in x]}
    K.jdump(out, K.RES / "testA.json")

    print("thr95", round(r["thr95"], 3), "raw<.05", out["A1_primary"]["n_raw_lt_05"], "fw<.05", out["A1_primary"]["n_fw_lt_05"])
    for row in out["A1_primary"]["rows"][:8]:
        print("  ", row["count"], row["measure"], round(row["rho"], 3), round(row["p_raw"], 4), round(row["p_holm"], 3), round(row["p_fw"], 3))
    print("raterA-only top")
    for row in out["A1_raterA_only"]["rows"][:5]:
        print("  ", row["count"], row["measure"], round(row["rho"], 3), round(row["p_raw"], 4), round(row["p_fw"], 3))
    for kind in ("exact", "pm1"):
        print("A2", kind, "fw<.05:", out["A2_primary"][kind]["n_fw_lt_05"])
        for row in out["A2_primary"][kind]["rows"][:4]:
            print("  ", row["count"], row["target"], round(row["rate"], 3), round(row["null_mean"], 3), round(row["p_raw"], 4), round(row["p_fw"], 3))
    print("PC", json.dumps(pc))
    print("NEG", out["negative_shuffled_assignment"])
    for k, v in out["corpus_controls"].items():
        print("corpus", k, round(v["min_p_fw"], 3), v["n_raw_lt_05"], "/", v["n_pairs"])


if __name__ == "__main__":
    main()
