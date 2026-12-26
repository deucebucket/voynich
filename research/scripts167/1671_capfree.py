#!/usr/bin/env python3
"""Round 167: a cap-free replacement for the R107_v2 / R119 distance D (prereg scripts167/PREREG167_CAPFREE_DISTANCE.md,
merged PR #609 before any new-distance number was computed).

Usage:
    python3 scripts167/1671_capfree.py controls [workers]   -> results167/controls_167.json (gates G1-G5)
    python3 scripts167/1671_capfree.py eval [workers]       -> results167/eval_167.json (refuses rescoring if a gate fails)

Instruments are imported, not reimplemented: lib107 (battery, zvec, dist, METRICS, control, bede_words),
scripts119/1191 (equal-token bifolium split, install_split, sd_half, published EVAL target), scripts163/1631 (lay,
run_pool, jdump), scripts165/1651 (rank_map, voynich_fit_rank, family).  The new distances are functions of the
lib107.zvec z vector (plus a reference ECDF for the secondary S4).  No meanings are assigned anywhere.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import bisect
import collections
import importlib
import json
import math
import pathlib
import random
import sys
import time
import warnings

import numpy as np

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts165", "scripts163", "scripts13", "scripts50", "scripts144", "scripts119", "scripts107", "scripts10"):
    sys.path.insert(0, str(BASE / sub))

R = importlib.import_module("1631_proposal_v")     # round-163 block machinery (lay, run_pool, jdump, G)
X = importlib.import_module("1651_proposal_x")     # round-165 rank map and families
import lib107 as L107  # noqa: E402
import lib10 as L10  # noqa: E402
from scipy.stats import spearmanr, kendalltau  # noqa: E402

R119 = R.R119
G = R.G
OUT = BASE / "results167"
OUT.mkdir(exist_ok=True)
WORK = OUT / "work"
WORK.mkdir(exist_ok=True)

LABEL = ("lab_o_ex", "lab_att")
M24 = [m for m in L107.METRICS if m not in LABEL]
M26 = list(L107.METRICS)
CANON_SEED = 11901
SPLIT_SEEDS = list(range(167200, 167230))
HALVING_SEEDS = list(range(167400, 167430))
SHUF_SEEDS = list(range(167500, 167530))
N_SEEDS = 30
LEVELS = [0.0, 0.10, 0.25, 0.50, 1.00]
LANGS = ["latin_bede", "italian_dante"]
FAMILIES = ["ORDER", "GLYPH"]
THR_OWN = 1.5


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# =============================================================================
# distances (functions of the lib107.zvec z vector)
# =============================================================================
def fnum(v):
    return float(v) if isinstance(v, (int, float)) and v is not None and math.isfinite(float(v)) else float("nan")


def clean_bat(b):
    return {m: fnum(b.get(m)) for m in M26}


def zvec(bat, target):
    return L107.zvec(clean_bat(bat), clean_bat(target), G["SD_HALF"])


def _vals(z, metrics):
    return np.array([z[m] for m in metrics if z.get(m) is not None and z[m] == z[m]], float)


def d_a(z, metrics=M24, c=1.0):
    v = _vals(z, metrics)
    if len(v) == 0:
        return float("nan")
    return float(np.sqrt(np.mean((c * np.arcsinh(v / c)) ** 2)))


def d_raw(z, metrics=M24):
    v = _vals(z, metrics)
    return float(np.sqrt(np.mean(v ** 2))) if len(v) else float("nan")


def d_old(z):
    return float(L107.dist({m: (z[m] if z.get(m) is not None else float("nan")) for m in M26}))


def n_undef(z, metrics=M24):
    return int(sum(1 for m in metrics if z.get(m) is None or z[m] != z[m]))


def d_mah(z, Rinv_full):
    idx = [i for i, m in enumerate(M24) if z.get(m) is not None and z[m] == z[m]]
    if not idx:
        return float("nan")
    a = np.arcsinh(np.array([z[M24[i]] for i in idx]))
    Rs = Rinv_full["Rstar"][np.ix_(idx, idx)]
    return float(np.sqrt(a @ np.linalg.solve(Rs, a) / len(idx)))


class ECDF:
    """Per-metric reference ECDF from natural-corpus block values (secondary S4)."""

    def __init__(self, rows):
        self.v = {m: np.sort(np.array([fnum(r.get(m)) for r in rows], float)) for m in M24}
        self.v = {m: a[np.isfinite(a)] for m, a in self.v.items()}

    def F(self, m, x):
        a = self.v[m]
        if not len(a) or x != x:
            return float("nan")
        return (np.searchsorted(a, x, "right")) / len(a)

    def dist(self, x, target):
        d, at_bound = [], 0
        for m in M24:
            fx, ft = self.F(m, fnum(x.get(m))), self.F(m, fnum(target.get(m)))
            if fx == fx and ft == ft:
                d.append(abs(fx - ft))
                at_bound += fx in (0.0, 1.0)
        return (float(np.mean(d)) if d else float("nan")), at_bound, len(d)


def x_from_z(z, target):
    """Battery values implied by a stored z vector (D_lang: one-sided z = 0 -> target)."""
    return {m: (fnum(target[m]) + z[m] * G["SD_HALF"][m]) if (z.get(m) is not None and z[m] == z[m]) else float("nan")
            for m in M26}


def all_d(z, ecdf=None, x=None, target=None, mah=None):
    out = {"D_A": d_a(z), "D_A25": d_a(z, M26), "D_A_c3": d_a(z, M24, 3.0), "D_A_c0.3": d_a(z, M24, 0.3),
           "D_raw": d_raw(z), "D_old": d_old(z), "n_undef_M24": n_undef(z)}
    out["log10_D_raw"] = math.log10(out["D_raw"]) if out["D_raw"] > 0 else None
    if ecdf is not None and x is not None:
        out["D_pct"], out["pct_at_bound"], out["pct_n"] = ecdf.dist(x, target)
    if mah is not None:
        out["D_mah"] = d_mah(z, mah)
    return out


def mean_vec(bats):
    return {m: (float(np.nanmean(a)) if np.isfinite(a).any() else float("nan"))
            for m in M26 for a in [np.array([fnum(b.get(m)) for b in bats], float)]}


# =============================================================================
# setup / jobs
# =============================================================================
def setup():
    side, _, _ = R119.build_equal_token_bifolium_split(seed=CANON_SEED)
    R119.install_split(side)
    er, _ = L107.half("eval")
    G["ER"] = er
    r119 = json.load(open(BASE / "results119/r107v2_wave3_ac.json"))
    G["SD_HALF"] = r119["split_design"]["sd_half"]
    G["TARGET_PUB"] = r119["voynich_eval_target"]
    L107.voynich(); L107.labels_all()
    G["VRANK"] = X.voynich_fit_rank()
    G["L"] = len(er)
    G["STREAMS"] = {nm: [list(u) for u in L107.bede_words(nm)] for nm in LANGS}
    G["MAPS"] = {nm: X.rank_map(G["STREAMS"][nm], G["VRANK"]) for nm in LANGS}


def job_split(seed):
    side, nf, ne = R119.build_equal_token_bifolium_split(seed=seed)
    R119.install_split(side)
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    return {"seed": seed, "n_fit": nf, "n_eval": ne, "fit": L107.battery(fr, fl), "eval": L107.battery(er, el)}


def corrupt(words, fam, p, seed):
    rng = random.Random(seed)
    words = [list(w) for w in words]
    if p <= 0:
        return words
    if fam == "ORDER":
        n = int(round(p * len(words)))
        pos = sorted(rng.sample(range(len(words)), n))
        perm = pos[:]
        rng.shuffle(perm)
        src = [words[j] for j in perm]
        for i, w in zip(pos, src):
            words[i] = w
        return words
    cnt = collections.Counter(u for w in words for u in w)
    units = sorted(cnt, key=lambda u: (-cnt[u], u))
    cum = np.cumsum([cnt[u] for u in units]).tolist()
    tot = cum[-1]
    out = []
    for w in words:
        out.append([units[bisect.bisect_left(cum, rng.random() * tot + 1e-9)] if rng.random() < p else u for u in w] or list(w))
    return out


def rr_words(lang, k):
    st = G["STREAMS"][lang]
    L = G["L"]
    seed = 167000 + k + (0 if lang == "latin_bede" else 50000)
    rng = random.Random(seed)
    off = rng.randrange(max(1, len(st) - L))
    return [st[(off + j) % len(st)] for j in range(L)], seed


def job_rr(args):
    lang, k, fam, p = args
    words, seed = rr_words(lang, k)
    w = corrupt(words, fam, p, seed * 10 + int(round(p * 100)) + (0 if fam == "ORDER" else 5))
    run = R.lay(X.apply_map(w, G["MAPS"][lang]))
    bat = L107.battery(run, [])
    return {"lang": lang, "k": k, "fam": fam, "p": p, "battery": {m: bat.get(m) for m in M26}}


def job_ctl(args):
    name, seed = args
    run, lab = L107.control(name, seed=seed, half_name="eval")
    bat = L107.battery(run, lab)
    return {"name": name, "seed": seed, "battery": {m: bat.get(m) for m in M26}}


def load_r165():
    rows = json.load(open(BASE / "results165/blocks_165.json"))
    by = collections.defaultdict(dict)
    for r in rows:
        arm, nm = r["name"].split("|", 1)
        by[(arm, nm)][int(r["b"])] = clean_bat(r["battery"])
    by = {k: [v[i] for i in sorted(v)] for k, v in by.items()}
    nc = collections.defaultdict(list)
    for r in sorted(json.load(open(BASE / "results165/nc_shuf_blocks_165.json")), key=lambda r: (r["tag"], int(r["i"]))):
        nc[r["tag"]].append(clean_bat(r["battery"]))
    return by, dict(nc)


# =============================================================================
# CONTROLS (gates)
# =============================================================================
def controls(workers):
    t0 = time.time()
    setup()
    T = G["TARGET_PUB"]
    res = {"round": 167, "phase": "controls", "metric_set_M24": M24, "L": G["L"]}
    by165, nc165 = load_r165()
    rk = {nm: v for (a, nm), v in by165.items() if a == "RANKMAP"}

    # ---------------- G1 PC-OWN-HALF
    cache = WORK / "splits.json"
    if cache.exists():
        sp = json.load(open(cache))
    else:
        sp = R.run_pool(job_split, [CANON_SEED] + SPLIT_SEEDS, workers, "G1 splits")
        R.jdump(sp, cache)
    sp = sorted(sp, key=lambda r: r["seed"])
    canon = [r for r in sp if r["seed"] == CANON_SEED][0]
    rand = [r for r in sp if r["seed"] != CANON_SEED]
    zs = {r["seed"]: zvec(r["fit"], r["eval"]) for r in sp}
    dA = np.array([d_a(zs[r["seed"]]) for r in rand])
    dO = np.array([d_old(zs[r["seed"]]) for r in rand])
    Z = np.array([[zs[r["seed"]][m] for m in M24] for r in rand], float)
    Zc = np.where(np.isfinite(Z), np.arcsinh(Z), 0.0)
    Rm = np.corrcoef(Zc.T)
    Rm = np.where(np.isfinite(Rm), Rm, 0.0)
    np.fill_diagonal(Rm, 1.0)
    G["MAH"] = {"Rstar": 0.5 * Rm + 0.5 * np.eye(len(M24))}
    ref_dA = {nm: d_a(zvec(mean_vec(rk[nm]), T)) for nm in LANGS}
    g1 = {"canonical_D_A": d_a(zs[CANON_SEED]), "canonical_D_old": d_old(zs[CANON_SEED]),
          "splits_D_A": dA.tolist(), "splits_D_A_mean": float(dA.mean()), "splits_D_A_sd": float(dA.std(ddof=1)),
          "splits_D_A_max": float(dA.max()), "splits_D_old_mean": float(dO.mean()),
          "splits_share_le_1.5": float(np.mean(dA <= THR_OWN)), "ref_D_A_mean_vector": ref_dA,
          "bottom_ratio": float(dA.mean() / min(ref_dA.values()))}
    g1["pass"] = bool(g1["canonical_D_A"] <= THR_OWN and g1["splits_share_le_1.5"] >= 0.90 and g1["bottom_ratio"] <= 0.5)
    res["G1_PC_OWN_HALF"] = g1
    res["mahalanobis_R_from_splits"] = {"n_splits": len(rand), "shrinkage": 0.5}
    G["SPLIT_DA_MAX"] = g1["splits_D_A_max"]
    log("G1", {k: v for k, v in g1.items() if k != "splits_D_A"})

    # ---------------- G2 PC-RANK-RECOVERY
    cache = WORK / "rank_recovery.json"
    if cache.exists():
        rr = json.load(open(cache))
    else:
        jobs = [(lang, k, fam, p) for lang in LANGS for k in range(N_SEEDS) for fam in FAMILIES for p in LEVELS
                if not (p == 0 and fam == "GLYPH")]
        rr = R.run_pool(job_rr, jobs, workers, "G2 corruptions")
        R.jdump(rr, cache)
    idx = {(r["lang"], r["k"], r["fam"], r["p"]): r["battery"] for r in rr}
    g2 = {}
    for lang in LANGS:
        for fam in FAMILIES:
            rhos, rhos_old, curves, curves_old = [], [], [], []
            for k in range(N_SEEDS):
                clean = idx[(lang, k, "ORDER", 0.0)]
                ds, do = [], []
                for p in LEVELS:
                    b = clean if p == 0 else idx[(lang, k, fam, p)]
                    z = zvec(b, clean)
                    ds.append(d_a(z)); do.append(d_old(z))
                curves.append(ds); curves_old.append(do)
                rhos.append(float(spearmanr(LEVELS, ds).correlation))
                rhos_old.append(float(spearmanr(LEVELS, do).correlation) if np.std(do) > 0 else float("nan"))
            c = np.array(curves)
            g2[f"{lang}|{fam}"] = {"mean_rho": float(np.mean(rhos)), "sd_rho": float(np.std(rhos, ddof=1)),
                                   "share_rho_1": float(np.mean(np.array(rhos) >= 0.999)),
                                   "D_A_by_level_mean": c.mean(0).tolist(), "D_A_by_level_sd": c.std(0, ddof=1).tolist(),
                                   "old_D_mean_rho": float(np.nanmean(rhos_old)),
                                   "old_D_by_level_mean": np.array(curves_old).mean(0).tolist(),
                                   "pass": bool(np.mean(rhos) >= 0.90)}
    res["G2_PC_RANK_RECOVERY"] = {"levels": LEVELS, "cells": g2, "pass": all(v["pass"] for v in g2.values())}
    log("G2", {k: (round(v["mean_rho"], 3), [round(x, 2) for x in v["D_A_by_level_mean"]]) for k, v in g2.items()})

    # ---------------- G3 PC-LANGUAGE-SEPARATION
    ctl165 = json.load(open(BASE / "results165/controls_165.json"))
    elig = ctl165["PC_OWN_HALF_LANG"]["eligible"]
    cands = sorted(set(X.C.PRIMARY.values())) + LANGS
    per, hits, nb = {}, 0, 0
    per_old_pass = []
    for nm in elig:
        own = [d_a(zvec(rk[nm][i], rk[nm][15 + i])) for i in range(15)]
        own_o = [d_old(zvec(rk[nm][i], rk[nm][15 + i])) for i in range(15)]
        cross, cross_o = {}, {}
        for g in cands:
            if X.family(g) == X.family(nm):
                continue
            cross[g] = [d_a(zvec(rk[nm][i], rk[g][15 + i])) for i in range(15)]
            cross_o[g] = [d_old(zvec(rk[nm][i], rk[g][15 + i])) for i in range(15)]
        cm = {g: float(np.mean(v)) for g, v in cross.items()}
        cmo = {g: float(np.mean(v)) for g, v in cross_o.items()}
        near = min(cm, key=cm.get)
        for i in range(15):
            nb += 1
            hits += int(own[i] < min(v[i] for v in cross.values()))
        per[nm] = {"D_A_own_mean": float(np.mean(own)), "nearest_other": near, "D_A_cross_nearest": cm[near],
                   "pass": bool(np.mean(own) < cm[near]),
                   "old_D_own_mean": float(np.mean(own_o)), "old_D_cross_nearest": min(cmo.values()),
                   "old_pass": bool(np.mean(own_o) < min(cmo.values()))}
    share = float(np.mean([v["pass"] for v in per.values()]))
    res["G3_PC_LANGUAGE_SEPARATION"] = {"eligible": elig, "per_corpus": per, "share_pass": share,
                                        "block_identification_accuracy": hits / nb,
                                        "old_D_share_pass": float(np.mean([v["old_pass"] for v in per.values()])),
                                        "pass": bool(share >= 0.80)}
    log("G3", share, hits / nb)

    # ---------------- G4 NO-SATURATION
    panel = [b for v in rk.values() for b in v] + [b for v in nc165.values() for b in v]
    ecdf = ECDF([b for v in rk.values() for b in v])
    und, cells, old_b, old_c, pct_b, pct_c = 0, 0, 0, 0, 0, 0
    for b in panel:
        z = zvec(b, T)
        und += n_undef(z); cells += len(M24)
        old_b += sum(1 for m in M26 if not (z[m] == z[m]) or abs(z[m]) >= L107.ZCAP); old_c += len(M26)
        _, ab, n = ecdf.dist(b, T)
        pct_b += ab; pct_c += n
    res["G4_NO_SATURATION"] = {"n_blocks": len(panel), "D_A_share_at_bound": und / cells,
                               "old_D_share_at_cap_or_undefined": old_b / old_c,
                               "S4_pct_share_at_0_or_1": pct_b / max(1, pct_c), "pass": bool(und / cells <= 0.10)}
    log("G4", res["G4_NO_SATURATION"])

    # ---------------- G5 NC-STABILITY
    names = sorted(rk)

    def rank_tau(ia, ib, fn):
        a = [fn(zvec(mean_vec([rk[nm][i] for i in ia]), T)) for nm in names]
        b = [fn(zvec(mean_vec([rk[nm][i] for i in ib]), T)) for nm in names]
        return float(kendalltau(a, b).correlation)
    ta = rank_tau(range(15), range(15, 30), d_a)
    ta_o = rank_tau(range(15), range(15, 30), d_old)
    taus, taus_o = [], []
    for s in HALVING_SEEDS:
        ix = list(range(30))
        random.Random(s).shuffle(ix)
        taus.append(rank_tau(ix[:15], ix[15:], d_a))
        taus_o.append(rank_tau(ix[:15], ix[15:], d_old))
    res["G5_NC_STABILITY"] = {"n_corpora": len(names), "tau_first_vs_second_half": ta, "tau_halvings_mean": float(np.mean(taus)),
                              "tau_halvings_sd": float(np.std(taus, ddof=1)), "tau_halvings_min": float(np.min(taus)),
                              "old_D_tau_first_vs_second_half": ta_o, "old_D_tau_halvings_mean": float(np.mean(taus_o)),
                              "pass": bool(ta >= 0.80 and np.mean(taus) >= 0.80)}
    log("G5", res["G5_NC_STABILITY"])

    gates = {k: res[k]["pass"] for k in ("G1_PC_OWN_HALF", "G2_PC_RANK_RECOVERY", "G3_PC_LANGUAGE_SEPARATION",
                                         "G4_NO_SATURATION", "G5_NC_STABILITY")}
    gates["all"] = all(gates.values())
    res["gates"] = gates
    res["elapsed_sec"] = round(time.time() - t0, 1)
    R.jdump(res, OUT / "controls_167.json")
    log("GATES", gates)


# =============================================================================
# EVAL (rescoring; only if all gates pass)
# =============================================================================
def stored_z(z):
    return {m: fnum(z.get(m)) for m in M26}


def evaluate(workers):
    t0 = time.time()
    ctl = json.load(open(OUT / "controls_167.json"))
    gates = ctl["gates"]
    # Addendum A (PR #610): if a gate failed the verdict is INSTRUMENT_BLIND; the rescoring numbers are still written,
    # under `addendum_a_descriptive`, labelled descriptive / not certified, with no change rule applied as a conclusion.
    setup()
    T = G["TARGET_PUB"]
    sp = json.load(open(WORK / "splits.json"))
    rand = [r for r in sp if r["seed"] != CANON_SEED]
    Z = np.array([[zvec(r["fit"], r["eval"])[m] for m in M24] for r in rand], float)
    Rm = np.corrcoef(np.where(np.isfinite(Z), np.arcsinh(Z), 0.0).T)
    Rm = np.where(np.isfinite(Rm), Rm, 0.0)
    np.fill_diagonal(Rm, 1.0)
    mah = {"Rstar": 0.5 * Rm + 0.5 * np.eye(len(M24))}
    split_max = ctl["G1_PC_OWN_HALF"]["splits_D_A_max"]
    by165, nc165 = load_r165()
    rk = {nm: v for (a, nm), v in by165.items() if a == "RANKMAP"}
    na = {nm: v for (a, nm), v in by165.items() if a == "NATIVE"}
    ecdf = ECDF([b for v in rk.values() for b in v])
    pub165 = dict(json.load(open(BASE / "results165/eval_165.json"))["D_ranking_rankmap"])
    entries = {}

    def add(key, panel, kind, z, x=None, extra=None):
        e = {"panel": panel, "kind": kind}
        e.update(all_d(z, ecdf, x if x is not None else x_from_z(z, T), T, mah))
        if extra:
            e.update(extra)
        entries[key] = e

    # ---- R165 (RANKMAP primary; NATIVE reported)
    for nm, bl in rk.items():
        mv = mean_vec(bl)
        per = np.array([d_a(zvec(b, T)) for b in bl])
        kind = "natural_ref" if nm in LANGS else "natural_nonlatin"
        add(f"R165|{nm}", "R165", kind, zvec(mv, T), mv,
            {"D_A_block_mean": float(per.mean()), "D_A_block_sd": float(per.std(ddof=1)),
             "D_old_published_block_mean": pub165.get(nm),
             "D_A_native_mean_vector": d_a(zvec(mean_vec(na[nm]), T)) if nm in na else None})
    # ---- R163 (native letters; qo_o / ch_sh / later_rarer undefined -> dropped; descriptive)
    b163 = collections.defaultdict(dict)
    for r in json.load(open(BASE / "results163/blocks_163.json")):
        b163[r["name"]][int(r["b"])] = clean_bat(r["battery"])
    for nm, d in b163.items():
        mv = mean_vec([d[i] for i in sorted(d)])
        kind = "music" if nm.startswith("VOLP") else "natural_period"
        add(f"R163|{nm}", "R163", kind, zvec(mv, T), mv, {"flag": "native letters; not on the same metric set"})
    # ---- stored z panels
    r119 = json.load(open(BASE / "results119/r107v2_wave3_ac.json"))
    sims = []

    def add_stored(key, panel, kind, arm, is_sim):
        z = stored_z(arm["z_scores"])
        dpub = fnum(arm.get("D"))
        add(key, panel, kind, z, None, {"D_old_published": dpub,
                                        "D_old_recheck_ok": bool(abs(d_old(z) - dpub) <= 0.01) if dpub == dpub else None})
        if is_sim:
            sims.append(key)
    for nm, arm in r119["proposal_A_A2_simulators"].items():
        add_stored(f"R119|{nm}", "R119", "simulator" if nm != "shuffled_voynich" else "control", arm, True)
    for nm, arm in r119["proposal_C_arm1_world_typology"].items():
        add_stored(f"R119world|{nm}", "R119", "natural_world", arm, False)
    for nm, arm in json.load(open(BASE / "results150/eval_150.json"))["arms"].items():
        add_stored(f"R150|{nm}", "R150", "simulator", arm, True)
    for nm, arm in json.load(open(BASE / "results154/eval_154.json"))["arms"].items():
        add_stored(f"R154|{nm}", "R154", "simulator", arm, True)
    c154 = json.load(open(BASE / "results154/controls_154.json"))
    for nm, arm in (("gate2_prose", c154["gate2_prose"]), ("gate2_shuf", c154["gate2_shuf"]),
                    ("flat_bag_nc", c154["gate4b_flat_bag_nc"]["eval"]), ("gate1_sanity_FIT", c154["gate1_sanity"])):
        add_stored(f"R154ctl|{nm}", "R154", "control", arm, False)
    for nm, arm in json.load(open(BASE / "results157/eval_157a.json"))["arms"].items():
        add_stored(f"R157a|{nm}", "R157a", "simulator", arm, True)
    c157 = json.load(open(BASE / "results157/controls_157a.json"))
    for nm, arm in (("gate2_prose", c157["gate2_prose"]), ("gate2_shuf", c157["gate2_shuf"]),
                    ("flat_bag", c157["gate4_flat_bag"]["eval"])):
        add_stored(f"R157ctl|{nm}", "R157a", "control", arm, False)
    a161 = json.load(open(BASE / "results161/eval_161.json"))["arm1"]
    tsv = clean_bat(a161["ts_battery_mean_vector"])
    add("R161|timm_schinner_TS", "R161", "simulator", zvec(tsv, T), tsv,
        {"D_old_published": fnum(a161["eval"]["D"]), "note": "z from the stored mean battery vector"})
    sims.append("R161|timm_schinner_TS")

    # ---- fresh standard controls (EVAL skeleton, canonical split)
    cache = WORK / "std_controls.json"
    if cache.exists():
        cr = json.load(open(cache))
    else:
        jobs = [(n, 0) for n in ("latin_bede", "italian_dante", "encrypted_bede", "timm")] + [("shuffled", s) for s in SHUF_SEEDS]
        cr = R.run_pool(job_ctl, jobs, workers, "standard controls")
        R.jdump(cr, cache)
    for r in cr:
        if r["name"] != "shuffled":
            b = clean_bat(r["battery"])
            add(f"CTL|{r['name']}", "CTL", "control", zvec(b, T), b)
    sh = [clean_bat(r["battery"]) for r in cr if r["name"] == "shuffled"]
    shd = np.array([d_a(zvec(b, T)) for b in sh])
    sho = np.array([d_old(zvec(b, T)) for b in sh])
    mv = mean_vec(sh)
    add("CTL|shuffled_voynich_eval", "CTL", "control", zvec(mv, T), mv,
        {"D_A_seed_mean": float(shd.mean()), "D_A_seed_sd": float(shd.std(ddof=1)),
         "z_vs_own_half_splits": float((shd.mean() - ctl["G1_PC_OWN_HALF"]["splits_D_A_mean"]) /
                                       ctl["G1_PC_OWN_HALF"]["splits_D_A_sd"]),
         "ratio_vs_own_half": float(shd.mean() / ctl["G1_PC_OWN_HALF"]["splits_D_A_mean"]),
         "D_old_seed_mean": float(sho.mean())})

    # ---- own-shuffle null per R165 primary (30 global shuffles)
    own_null = {}
    for nm, bl in nc165.items():
        v = np.array([d_a(zvec(b, T)) for b in bl])
        real = entries[f"R165|{nm}"]["D_A_block_mean"]
        own_null[nm] = {"D_A_real_block_mean": real, "D_A_shuf_mean": float(v.mean()), "D_A_shuf_sd": float(v.std(ddof=1)),
                        "z": float((real - v.mean()) / v.std(ddof=1)) if v.std(ddof=1) > 0 else None,
                        "ratio": float(real / v.mean())}

    # ---- rankings
    def ranking(key):
        return sorted([(k, round(e[key], 4)) for k, e in entries.items() if e.get(key) == e.get(key)], key=lambda x: x[1])
    rank_new, rank_old = ranking("D_A"), ranking("D_old")
    pos_old = {k: i + 1 for i, (k, _) in enumerate(rank_old)}
    for i, (k, _) in enumerate(rank_new):
        entries[k]["rank_D_A"] = i + 1
        entries[k]["rank_D_old"] = pos_old.get(k)
    allk = [k for k, _ in rank_new]
    tau_all = float(kendalltau([entries[k]["D_A"] for k in allk], [entries[k]["D_old"] for k in allk]).correlation)

    # ---- change rules
    natural = [k for k, e in entries.items() if e["kind"].startswith("natural")]
    m5c = entries["R157a|M5c_plus_register"]["D_A"]
    ch_k15 = [k for k in natural if entries[k]["D_A"] <= split_max]
    ch_sl = [k for k in natural if entries[k]["D_A"] < m5c]
    sim_best = min(sims, key=lambda k: entries[k]["D_A"])
    tau_sim = float(kendalltau([entries[k]["D_A"] for k in sims], [entries[k]["D_old"] for k in sims]).correlation)
    ch_so = bool(sim_best != "R157a|M5c_plus_register" or tau_sim < 0.80)
    refs = [entries[f"R165|{nm}"] for nm in LANGS]
    ref_i = int(np.argmin([r["D_A_block_mean"] for r in refs]))
    ref = refs[ref_i]
    ch_nl = []
    for k, e in entries.items():
        if e["panel"] == "R165" and e["kind"] == "natural_nonlatin":
            margin = 2 * math.sqrt(e["D_A_block_sd"] ** 2 + ref["D_A_block_sd"] ** 2)
            if e["D_A_block_mean"] < ref["D_A_block_mean"] - margin:
                ch_nl.append(k)
    changes = {"CH_K15": {"fires": bool(ch_k15), "entries": ch_k15, "own_half_split_max": split_max},
               "CH_SIM_LANG": {"fires": bool(ch_sl), "entries": ch_sl, "D_A_M5c": m5c},
               "CH_SIM_ORDER": {"fires": ch_so, "best_simulator": sim_best, "kendall_tau_old_vs_new_sims": tau_sim,
                                "n_sims": len(sims)},
               "CH_NONLATIN_NEARER": {"fires": bool(ch_nl), "entries": ch_nl, "ref": LANGS[ref_i],
                                      "ref_D_A_block_mean": ref["D_A_block_mean"]}}
    fired = [k for k, v in changes.items() if v["fires"]]
    # G5 diagnostic (Addendum A, reported only): rank displacement blocks 0-14 vs 15-29 under D_A
    names = sorted(rk)
    ra = [d_a(zvec(mean_vec(rk[nm][:15]), T)) for nm in names]
    rb = [d_a(zvec(mean_vec(rk[nm][15:]), T)) for nm in names]
    oa, ob = np.argsort(np.argsort(ra)), np.argsort(np.argsort(rb))
    g5diag = sorted([{"corpus": nm, "D_A_blocks_0_14": ra[i], "D_A_blocks_15_29": rb[i], "rank_a": int(oa[i]) + 1,
                      "rank_b": int(ob[i]) + 1, "displacement": int(ob[i] - oa[i])} for i, nm in enumerate(names)],
                    key=lambda d: -abs(d["displacement"]))
    desc = {"label": "descriptive, not certified (Addendum A)" if not gates["all"] else "certified",
            "changes_values": changes, "rules_that_would_fire": fired,
            "ranking_D_A": rank_new, "ranking_D_old": rank_old, "kendall_tau_all_entries_old_vs_new": tau_all,
            "secondary_rankings": {s: ranking(s) for s in ("D_A25", "D_A_c3", "D_A_c0.3", "D_raw", "D_pct", "D_mah")},
            "own_shuffle_null_R165": own_null, "g5_rank_displacement": g5diag, "entries": entries}
    if gates["all"]:
        verdict = "CAPFREE_CERTIFIED_CONCLUSIONS_CHANGED" if fired else "CAPFREE_CERTIFIED_NO_CHANGE"
        res = {"round": 167, "phase": "eval", "gates": gates, "verdict": verdict, "fired_rules": fired}
        res.update(desc)
    else:
        verdict = "INSTRUMENT_BLIND"
        res = {"round": 167, "phase": "eval", "gates": gates, "verdict": verdict, "fired_rules": [],
               "note": "G5 failed; preregistered verdict INSTRUMENT_BLIND; no rescoring interpretation",
               "addendum_a_descriptive": desc}
    res["elapsed_sec"] = round(time.time() - t0, 1)
    R.jdump(res, OUT / "eval_167.json")
    log("VERDICT", verdict, "(would fire:", fired, ")", rank_new[:12])


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "controls"
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    controls(workers) if phase == "controls" else evaluate(workers)
