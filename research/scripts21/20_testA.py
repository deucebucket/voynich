#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 21, Test A (#143): plant part counts vs per-page text counts.

Stages (run in this order; each writes its own file):
  validate   counter vs hand counts                      -> results21/counter_validation.json
  controls   planted-link positive / independent negative -> results21/testA_controls.json
  voynich    full matrix, permutation null, family-wise   -> results21/testA_matrix.json, testA_summary.json
Criteria: results21/criteria.json + amendments 1-3.
"""
import sys, re, collections
import numpy as np
from scipy.stats import rankdata
from common21 import L, VERSION, dump, load, pmap, _G

NPERM = 10000
AUTO = ["green_count", "flower_count", "knot_count", "leafflower_count", "total_count", "drawing_count"]
HAND = ["hand_leaves", "hand_flowers", "hand_knots", "hand_total"]
LETTERS = ["i", "e", "o", "a", "y", "d", "l", "r", "n", "m", "q"]
_AT = re.compile(r"@\d+;?")


# ---------------------------------------------------------------- text side
def glyph_counts(words, units):
    c = collections.Counter()
    for w, u in zip(words, units):
        c["rare_at_glyphs"] += sum(1 for x in u if x.startswith("@") or x == "'")
        s = _AT.sub("", w)
        for g in "ktpf":
            c["gallows_" + g] += s.count(g)
        c["bench_gallows"] += sum(s.count(b) for b in ("cth", "ckh", "cph", "cfh"))
        c["ch"] += s.count("ch")
        c["sh"] += s.count("sh")
        c["s"] += s.count("s") - s.count("sh")
        for g in LETTERS:
            c[g] += s.count(g)
    c["gallows_all"] = sum(c["gallows_" + g] for g in "ktpf")
    return c


def page_features():
    run = L.load_corpus("voynich_running", version=VERSION)
    lab = collections.Counter()
    seen = set()
    for t in L.load_corpus("voynich_all", version=VERSION):
        if t["lt"] == "label" and t["ln"] not in seen:
            seen.add(t["ln"])
            lab[t["pg"]] += 1
    feats = {}
    for idx in L.groups(run, "pg"):
        tk = [run[i] for i in idx]
        if tk[0]["se"] != "herbal":
            continue
        lines = L.groups(tk, "ln")
        pars = L.groups(tk, "par")
        f = {"n_lines": len(lines), "n_paragraphs": len(pars), "n_words": len(tk),
             "mean_words_per_line": len(tk) / len(lines), "words_first_line": len(lines[0]),
             "words_first_paragraph": len(pars[0]),
             "lines_first_paragraph": len(L.groups([tk[i] for i in pars[0]], "ln")),
             "mean_words_per_paragraph": len(tk) / len(pars)}
        g = glyph_counts([t["w"] for t in tk], [t["u"] for t in tk])
        f["n_glyphs"] = sum(len(t["u"]) for t in tk)
        for k in ["gallows_k", "gallows_t", "gallows_p", "gallows_f", "gallows_all", "bench_gallows", "ch", "sh"] + LETTERS + ["s", "rare_at_glyphs"]:
            f[k] = g[k]
        f["n_distinct_glyph_types"] = len({x for t in tk for x in t["u"]})
        f["glyphs_first_word"] = len(tk[0]["u"])
        f["glyphs_first_line"] = sum(len(tk[i]["u"]) for i in lines[0])
        f["glyphs_first_paragraph"] = sum(len(tk[i]["u"]) for i in pars[0])
        f["mean_glyphs_per_word"] = f["n_glyphs"] / len(tk)
        f["n_labels"] = lab[tk[0]["pg"]]
        feats[tk[0]["pg"]] = f
    return feats


NONINT = {"mean_words_per_line", "mean_words_per_paragraph", "mean_glyphs_per_word"}


# ---------------------------------------------------------------- statistics
def _ranks(M):
    R = np.apply_along_axis(rankdata, 0, np.asarray(M, float))
    R -= R.mean(0)
    n = np.sqrt((R ** 2).sum(0))
    n[n == 0] = 1.0
    return R / n


def battery(X, Y, int_cols, nperm, seed):
    """X pages x predictors (counts), Y pages x targets.  Returns rho, match rates and
    permutation p-values (per comparison, Holm, single-step max-statistic)."""
    rng = np.random.default_rng(seed)
    n = X.shape[0]
    Xr, Yr = _ranks(X), _ranks(Y)
    rho = Xr.T @ Yr
    Yi = Y[:, int_cols]
    ex = (X[:, :, None] == Yi[:, None, :]).mean(0)
    nr = (np.abs(X[:, :, None] - Yi[:, None, :]) <= 1).mean(0)
    perms = np.array([rng.permutation(n) for _ in range(nperm)])
    prho = np.empty((nperm,) + rho.shape)
    pex = np.empty((nperm,) + ex.shape)
    pnr = np.empty((nperm,) + nr.shape)
    for a in range(0, nperm, 250):
        P = perms[a:a + 250]
        prho[a:a + 250] = np.einsum("bnp,nt->bpt", Xr[P], Yr)
        XP = X[P]
        d = np.abs(XP[:, :, :, None] - Yi[None, :, None, :])
        pex[a:a + 250] = (d == 0).mean(1)
        pnr[a:a + 250] = (d <= 1).mean(1)
    out = {}
    # Spearman: two-sided
    p_rho = (1 + (np.abs(prho) >= np.abs(rho) - 1e-12).sum(0)) / (nperm + 1)
    mx = np.abs(prho).reshape(nperm, -1).max(1)
    fw_rho = (1 + (mx[:, None, None] >= np.abs(rho) - 1e-12).sum(0)) / (nperm + 1)
    out["rho"], out["p_rho"], out["fw_rho"], out["holm_rho"] = rho, p_rho, fw_rho, holm(p_rho)
    out["rho_null_max95"] = float(np.quantile(mx, 0.95))
    # match rates: one-sided high, standardized, exact and +-1 in one family
    for name, obs, pm in (("exact", ex, pex), ("near", nr, pnr)):
        mu, sd = pm.mean(0), pm.std(0, ddof=1)
        sdf = np.where(sd > 1e-9, sd, np.inf)
        out[name], out[name + "_null_mean"] = obs, mu
        out[name + "_z"] = (obs - mu) / sdf
        out["_pz_" + name] = (pm - mu) / sdf
        out["p_" + name] = (1 + (pm >= obs - 1e-12).sum(0)) / (nperm + 1)
    mz = np.maximum(out["_pz_exact"].reshape(nperm, -1).max(1), out["_pz_near"].reshape(nperm, -1).max(1))
    for name in ("exact", "near"):
        out["fw_" + name] = (1 + (mz[:, None, None] >= out[name + "_z"] - 1e-12).sum(0)) / (nperm + 1)
        del out["_pz_" + name]
    hm = holm(np.concatenate([out["p_exact"].ravel(), out["p_near"].ravel()]))
    k = out["p_exact"].size
    out["holm_exact"], out["holm_near"] = hm[:k].reshape(ex.shape), hm[k:].reshape(nr.shape)
    return out


def holm(p):
    p = np.asarray(p)
    flat = p.ravel()
    o = np.argsort(flat)
    m = len(flat)
    adj = np.minimum(1, np.maximum.accumulate(flat[o] * (m - np.arange(m))))
    res = np.empty(m)
    res[o] = adj
    return res.reshape(p.shape)


def partial_spearman(x, y, Z):
    R = _ranks(np.column_stack([x, y] + list(Z)))
    A = np.column_stack([np.ones(len(x))] + [R[:, j] for j in range(2, R.shape[1])])
    rx = R[:, 0] - A @ np.linalg.lstsq(A, R[:, 0], rcond=None)[0]
    ry = R[:, 1] - A @ np.linalg.lstsq(A, R[:, 1], rcond=None)[0]
    d = np.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float((rx * ry).sum() / d) if d > 0 else float("nan")


def summarize(res, preds, targs, int_cols):
    """decision fields and the full matrix as a list of rows"""
    rows = []
    it = [targs[j] for j in int_cols]
    for i, p in enumerate(preds):
        for j, t in enumerate(targs):
            r = {"count": p, "target": t, "rho": res["rho"][i, j], "p": res["p_rho"][i, j],
                 "p_holm": res["holm_rho"][i, j], "p_familywise_max": res["fw_rho"][i, j]}
            if t in it:
                k = it.index(t)
                for nm in ("exact", "near"):
                    r[nm + "_rate"] = res[nm][i, k]
                    r[nm + "_null_mean"] = res[nm + "_null_mean"][i, k]
                    r[nm + "_p"] = res["p_" + nm][i, k]
                    r[nm + "_p_holm"] = res["holm_" + nm][i, k]
                    r[nm + "_p_familywise_max"] = res["fw_" + nm][i, k]
            rows.append(r)
    best = min(rows, key=lambda r: r["p_familywise_max"])
    mrows = [r for r in rows if "exact_rate" in r]
    bex = min(mrows, key=lambda r: r["exact_p_familywise_max"])
    bnr = min(mrows, key=lambda r: r["near_p_familywise_max"])
    bexr = max(mrows, key=lambda r: r["exact_rate"])
    return rows, {
        "n_spearman_comparisons": len(rows), "n_match_comparisons": 2 * len(mrows),
        "best_spearman": best, "spearman_null_max_abs_rho_95pct": res["rho_null_max95"],
        "n_spearman_familywise_below_0.05": sum(r["p_familywise_max"] < 0.05 for r in rows),
        "n_spearman_holm_below_0.05": sum(r["p_holm"] < 0.05 for r in rows),
        "n_spearman_raw_p_below_0.05": sum(r["p"] < 0.05 for r in rows),
        "best_exact_match": bex, "best_near_match": bnr, "highest_exact_rate": bexr,
        "min_familywise_match_p": min(bex["exact_p_familywise_max"], bnr["near_p_familywise_max"])}


# ---------------------------------------------------------------- data assembly
def hand_table():
    h = load("hand_counts.json")
    t = {"f3v": h["dev_reference"]["f3v"]}
    t.update(h["val"])
    t.update(h["ext"])
    return h, t


def validate():
    auto = load("part_counts.json")["counts"]
    h, t = hand_table()
    out = {"rule": "Spearman >= 0.80 AND median abs relative error <= 0.25 AND >= half the pages within +-1"}

    def agree(pages, hk, ak):
        a = np.array([auto[p][ak] for p in pages], float)
        b = np.array([t[p][hk] for p in pages], float)
        rel = np.where(b > 0, np.abs(a - b) / np.maximum(b, 1), np.abs(a - b))
        rs = float(np.corrcoef(rankdata(a), rankdata(b))[0, 1]) if a.std() > 0 and b.std() > 0 else None
        ok = (rs is not None and rs >= 0.8) and np.median(rel) <= 0.25 and np.mean(np.abs(a - b) <= 1) >= 0.5
        return {"n": len(pages), "spearman": rs, "median_abs_rel_error": float(np.median(rel)),
                "share_within_1": float(np.mean(np.abs(a - b) <= 1)), "share_exact": float(np.mean(a == b)),
                "sd_log_ratio": float(np.std(np.log((a + 1) / (b + 1)), ddof=1)), "reliable": bool(ok),
                "pairs_auto_hand": {p: [int(x), int(y)] for p, x, y in zip(pages, a, b)}}
    val = list(h["val"])
    allp = list(t)
    for hk, ak in (("leaves", "green_count"), ("flowers", "flower_count"), ("knots", "knot_count"), ("knots", "knot_width_count")):
        out[ak] = {"validation_12": agree(val, hk, ak), "all_37_hand_pages": agree(allp, hk, ak)}
    hand_plants = 1  # every hand-checked page shows one plant drawing
    dc = np.array([auto[p]["drawing_count"] for p in allp])
    out["drawing_count"] = {"n": len(allp), "hand_value_every_page": hand_plants, "share_exact": float(np.mean(dc == 1)),
                            "auto_values": {p: int(x) for p, x in zip(allp, dc)}, "reliable": bool(np.mean(dc == 1) >= 0.8)}
    out["f3v_calibration"] = {"owner": {"leaves": 6, "flowers": 2, "knots": 7, "total": 15},
                              "auto": {k: auto["f3v"][k] for k in ("green_count", "flower_count", "knot_count", "total_count")}}
    out["verdict"] = {k: ("reliable" if (out[k].get("reliable") if k == "drawing_count" else out[k]["validation_12"]["reliable"]) else "UNRELIABLE -> BLIND")
                      for k in ("green_count", "flower_count", "knot_count", "knot_width_count", "drawing_count")}
    hk = [p for p in allp if t[p]["knots"] > 0]
    out["manual_tagging_list"] = {"reason": "automatic leaf, flower and knot counts are unreliable; these pages need Owner's own part tags",
                                  "pages_with_knots_seen_by_eye": hk,
                                  "herbal_pages_not_yet_hand_counted": [p for p in load("page_sets.json")["pages"] if p not in t]}
    dump(out, "counter_validation.json")
    for k, v in out["verdict"].items():
        print(k, v, {a: round(b, 2) if isinstance(b, float) else b for a, b in (out[k].get("validation_12") or out[k]).items() if a in ("spearman", "median_abs_rel_error", "share_within_1", "share_exact")})


def assemble():
    feats = page_features()
    auto = load("part_counts.json")["counts"]
    _, t = hand_table()
    pages = [p for p in load("page_sets.json")["pages"] if p in feats]
    targs = list(next(iter(feats.values())))
    int_cols = [j for j, k in enumerate(targs) if k not in NONINT]
    Y = np.array([[feats[p][k] for k in targs] for p in pages], float)
    XA = np.array([[auto[p][k] for k in AUTO] for p in pages], float)
    hp = [p for p in pages if p in t]
    XH = np.array([[t[p]["leaves"], t[p]["flowers"], t[p]["knots"], t[p]["leaves"] + t[p]["flowers"] + t[p]["knots"]] for p in hp], float)
    YH = Y[[pages.index(p) for p in hp]]
    ga = np.array([auto[p]["green_area_fraction"] for p in pages])
    return pages, hp, targs, int_cols, Y, XA, XH, YH, ga


# ---------------------------------------------------------------- controls
def _ctl(job):
    kind, sd, rep, which = job
    X0, Y0, int_cols, jl, siglog = _G["ctl"][which]
    rng = np.random.default_rng(900000 + 1000 * rep + int(sd * 10) + (0 if which == "auto" else 500) + {"neg": 0, "plant": 1, "plant_counter_noise": 2}[kind] * 77)
    n = X0.shape[0]
    X = X0[rng.integers(0, n, n)].copy()
    Y = Y0[rng.permutation(n)].copy()
    if kind != "neg":
        Y[:, jl] = np.maximum(1, X[:, 0] + np.rint(rng.normal(0, sd, n))) if sd > 0 else np.maximum(1, X[:, 0])
        if kind == "plant_counter_noise":
            X[:, 0] = np.maximum(0, np.rint((X[:, 0] + 1) * np.exp(rng.normal(0, siglog, n)) - 1))
    r = battery(X, Y, int_cols, 1000, 7000 + rep)
    return {"kind": kind, "sd": sd, "which": which,
            "fw_rho_min": float(r["fw_rho"].min()), "fw_rho_planted": float(r["fw_rho"][0, jl]),
            "fw_match_min": float(min(r["fw_exact"].min(), r["fw_near"].min())),
            "fw_exact_planted": float(r["fw_exact"][0, int_cols.index(jl)]),
            "exact_rate_planted": float(r["exact"][0, int_cols.index(jl)])}


def controls(reps=200):
    pages, hp, targs, int_cols, Y, XA, XH, YH, ga = assemble()
    v = load("counter_validation.json")
    jl = targs.index("n_lines")
    _G["ctl"] = {"auto": (XA, Y, int_cols, jl, v["green_count"]["all_37_hand_pages"]["sd_log_ratio"]),
                 "hand": (XH, YH, int_cols, jl, v["green_count"]["all_37_hand_pages"]["sd_log_ratio"])}
    jobs = []
    for which in ("auto", "hand"):
        jobs += [("neg", 0, r, which) for r in range(reps)]
        jobs += [("plant", sd, r, which) for sd in (0, 1, 2, 4) for r in range(reps)]
        jobs += [("plant_counter_noise", sd, r, which) for sd in (0, 1) for r in range(reps)]
    rows = pmap(_ctl, jobs)
    out = {"design": "X = real count rows resampled with replacement, Y = real herbal text-feature rows permuted (link broken, feature inter-correlations kept); planted: n_lines := count + round(N(0, sd)); counter-noise version: the planted count is then observed through log-normal error with the measured sd of log((auto+1)/(hand+1)); 200 replicates, 1000 permutations each; detection = family-wise p < 0.05",
           "sd_log_counter_error": _G["ctl"]["auto"][4], "n_pages": {"auto": len(pages), "hand": len(hp)}, "cells": []}
    for which in ("auto", "hand"):
        for kind in ("neg", "plant", "plant_counter_noise"):
            for sd in sorted({r["sd"] for r in rows if r["kind"] == kind}):
                rr = [r for r in rows if r["kind"] == kind and r["sd"] == sd and r["which"] == which]
                c = {"pages": which, "kind": kind, "noise_sd": sd, "reps": len(rr),
                     "familywise_rate_any_spearman": float(np.mean([r["fw_rho_min"] < .05 for r in rr])),
                     "familywise_rate_any_match": float(np.mean([r["fw_match_min"] < .05 for r in rr])),
                     "detect_planted_spearman": float(np.mean([r["fw_rho_planted"] < .05 for r in rr])),
                     "detect_planted_exact": float(np.mean([r["fw_exact_planted"] < .05 for r in rr])),
                     "mean_exact_rate_planted": float(np.mean([r["exact_rate_planted"] for r in rr]))}
                out["cells"].append(c)
                print(c)
    g = lambda w, k, sd, f: next(c[f] for c in out["cells"] if c["pages"] == w and c["kind"] == k and c["noise_sd"] == sd)
    out["status"] = {}
    for w in ("auto", "hand"):
        out["status"][w] = {
            "negative_ok": bool(g(w, "neg", 0, "familywise_rate_any_spearman") <= .10 and g(w, "neg", 0, "familywise_rate_any_match") <= .10),
            "positive_ok": bool(g(w, "plant", 0, "detect_planted_spearman") >= .9 and g(w, "plant", 1, "detect_planted_spearman") >= .9 and g(w, "plant", 0, "detect_planted_exact") >= .9),
            "power_through_counter_noise_sd0": {"spearman": g(w, "plant_counter_noise", 0, "detect_planted_spearman"), "exact": g(w, "plant_counter_noise", 0, "detect_planted_exact")}}
    dump(out, "testA_controls.json")
    print(out["status"])


# ---------------------------------------------------------------- voynich
def voynich():
    ctl = load("testA_controls.json")["status"]
    val = load("counter_validation.json")["verdict"]
    pages, hp, targs, int_cols, Y, XA, XH, YH, ga = assemble()
    out = {"controls_status": ctl, "counter_verdict": val, "n_permutations": NPERM}
    full = {}
    for name, X, YY, preds, pg in (("auto_counts_119_pages", XA, Y, AUTO, pages), ("hand_counts_37_pages", XH, YH, HAND, hp)):
        res = battery(X, YY, int_cols, NPERM, 2100)
        rows, summ = summarize(res, preds, targs, int_cols)
        summ["n_pages"] = len(pg)
        # layout check for any family-wise significant Spearman
        chk = []
        for r in rows:
            if r["p_familywise_max"] < 0.05:
                i, j = preds.index(r["count"]), targs.index(r["target"])
                Z = [YY[:, targs.index("n_words")]] if r["target"] != "n_words" else []
                if name.startswith("auto"):
                    Z.append(ga)
                chk.append({"count": r["count"], "target": r["target"], "rho": r["rho"],
                            "partial_rho_given_n_words" + ("_and_green_area" if name.startswith("auto") else ""): partial_spearman(X[:, i], YY[:, j], Z) if Z else None})
        summ["layout_check"] = chk
        if name.startswith("auto"):
            summ["interpretation"] = "BLIND: every automatic counter failed validation; these numbers are not evidence for or against a count-structure link"
            summ["green_area_fraction_vs_text"] = {t: float((_ranks(ga[:, None]).T @ _ranks(Y[:, [targs.index(t)]]))[0, 0]) for t in ("n_words", "n_lines", "n_paragraphs", "n_glyphs")}
        else:
            a = summ["n_spearman_familywise_below_0.05"] > 0
            bx = summ["highest_exact_rate"]
            k = summ["min_familywise_match_p"] < 0.05 and bx["exact_rate"] >= 0.5
            summ["decision"] = ("key candidate (needs Owner's own tags)" if k else "association candidate (needs Owner's own tags)" if a else
                                "no count-structure link detected at the stated power")
        out[name] = summ
        full[name] = {"pages": pg, "counts": preds, "targets": targs, "rows": rows,
                      "page_data": {p: {"counts": dict(zip(preds, X[i].tolist())), "text": dict(zip(targs, YY[i].tolist()))} for i, p in enumerate(pg)}}
    dump(full, "testA_matrix.json")
    dump(out, "testA_summary.json")
    for k in ("auto_counts_119_pages", "hand_counts_37_pages"):
        s = out[k]
        print(k, "n", s["n_pages"], "comparisons", s["n_spearman_comparisons"], s["n_match_comparisons"])
        b = s["best_spearman"]
        print("  best rho", b["count"], b["target"], round(b["rho"], 3), "p", b["p"], "holm", round(b["p_holm"], 3), "fw", b["p_familywise_max"], "| null max|rho| 95%", round(s["spearman_null_max_abs_rho_95pct"], 3))
        print("  raw p<.05:", s["n_spearman_raw_p_below_0.05"], "holm<.05:", s["n_spearman_holm_below_0.05"], "fw<.05:", s["n_spearman_familywise_below_0.05"])
        for nm in ("best_exact_match", "best_near_match", "highest_exact_rate"):
            b = s[nm]
            print("  ", nm, b["count"], b["target"], "exact", round(b["exact_rate"], 3), "null", round(b["exact_null_mean"], 3), "fw", b["exact_p_familywise_max"], "| near", round(b["near_rate"], 3), "null", round(b["near_null_mean"], 3), "fw", b["near_p_familywise_max"])
        print("  layout", s["layout_check"], s.get("decision") or s.get("interpretation"))


if __name__ == "__main__":
    {"validate": validate, "controls": controls, "voynich": voynich}[sys.argv[1]]()
