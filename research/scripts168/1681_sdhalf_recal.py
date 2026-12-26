#!/usr/bin/env python3
"""Round 168: recalibrate the R119 yardstick sd_half on genuinely random stratified bifolium half-splits and re-test
what depends on it (prereg scripts168/PREREG168_SDHALF_RECALIBRATION.md, merged PR #613 before any battery ran).

Usage:
    python3 scripts168/1681_sdhalf_recal.py controls [workers]  -> results168/controls_168.json (core + per-distance gates)
    python3 scripts168/1681_sdhalf_recal.py eval [workers]      -> results168/eval_168.json (refuses if a core gate fails)

Imported, not reimplemented: lib107 (battery, half, zvec, dist, control), scripts119/1191 (install_split,
build_equal_token_bifolium_split for the canonical split, eval_against_target, published target and v1 sd_half),
scripts167/1671_capfree (d_a, d_old, clean_bat, mean_vec, x_from_z, panel loaders, job_ctl), scripts163/1631
(run_pool, jdump).  No meanings are assigned anywhere.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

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
sys.path.insert(0, str(BASE / "scripts167"))
sys.path.insert(0, str(HERE))
M = importlib.import_module("1671_capfree")
import common168 as C  # noqa: E402
from scipy.stats import spearmanr, kendalltau  # noqa: E402

R, X, R119, L107, G = M.R, M.X, M.R119, M.L107, M.G
OUT = BASE / "results168"
OUT.mkdir(exist_ok=True)
WORK = OUT / "work"
WORK.mkdir(exist_ok=True)

M24, M26 = M.M24, M.M26
BATCH_A = list(range(168000, 168200))
BATCH_B = list(range(168200, 168400))
SHUF_SEEDS = list(range(168500, 168530))
BOOT_SEED = 168900
CANON_SEED = 11901
THR_OWN = 1.5
LANGS = M.LANGS
M5C = "R157a|M5c_plus_register"
M4C = "R154|M4c_plus_phrase_order"
AGGL = ["quechua_huallaga", "nahuatl_nt", "turkish_bible", "hungarian_bible", "basque_1571"]
DISTS = {"D_A": M.d_a, "D_old": M.d_old}
log = M.log


def zv(bat, target, sd):
    return L107.zvec(M.clean_bat(bat), M.clean_bat(target), sd)


# =============================================================================
# jobs
# =============================================================================
def job_half(args):
    seed, h = args
    if seed == CANON_SEED:
        side, nf, ne = R119.build_equal_token_bifolium_split(seed=CANON_SEED)
    else:
        side, nf, ne, _ = C.build_random_stratified_split(L107, seed)
    R119.install_split(side)
    run, lab = L107.half(h)
    bat = L107.battery(run, lab)
    return {"seed": seed, "half": h, "n_fit": nf, "n_eval": ne, "battery": {m: bat.get(m) for m in M26}}


def split_rows(seeds, tag, workers):
    cache = WORK / f"splits_{tag}.json"
    rows = json.load(open(cache)) if cache.exists() else []
    done = {(r["seed"], r["half"]) for r in rows}
    todo = [(s, h) for s in seeds for h in ("fit", "eval") if (s, h) not in done]
    for i in range(0, len(todo), 4 * workers):   # chunked, so an interrupted run keeps its batteries
        rows += R.run_pool(job_half, todo[i:i + 4 * workers], workers, f"splits {tag} [{len(done) + i}/{2 * len(seeds)}]")
        R.jdump(rows, cache)
    by = collections.defaultdict(dict)
    for r in rows:
        by[r["seed"]][r["half"]] = M.clean_bat(r["battery"])
        by[r["seed"]]["n"] = (r["n_fit"], r["n_eval"])
    return [dict(seed=s, **by[s]) for s in sorted(by)]


def std_controls(workers):
    cache = WORK / "std_controls.json"
    if cache.exists():
        return json.load(open(cache))
    side, _, _ = R119.build_equal_token_bifolium_split(seed=CANON_SEED)
    R119.install_split(side)
    jobs = [(n, 0) for n in ("latin_bede", "italian_dante", "encrypted_bede", "timm")] + [("shuffled", s) for s in SHUF_SEEDS]
    cr = R.run_pool(M.job_ctl, jobs, workers, "standard controls")
    R.jdump(cr, cache)
    return cr


def diffs(rows):
    d = collections.defaultdict(list)
    for r in rows:
        for m in M26:
            a, b = r["fit"][m], r["eval"][m]
            if a == a and b == b:
                d[m].append(a - b)
    return d


def pct(a, q):
    return float(np.percentile(np.asarray(a, float), q))


def summ(a):
    a = np.asarray(a, float)
    return {"n": len(a), "mean": float(a.mean()), "sd": float(a.std(ddof=1)), "median": float(np.median(a)),
            "p2.5": pct(a, 2.5), "p97.5": pct(a, 97.5), "p95": pct(a, 95), "max": float(a.max()), "min": float(a.min())}


# =============================================================================
# CONTROLS
# =============================================================================
def controls(workers):
    t0 = time.time()
    M.setup()
    SD1 = dict(G["SD_HALF"])
    T = G["TARGET_PUB"]
    res = {"round": 168, "phase": "controls", "tol_tokens": C.TOL, "batch_A": [BATCH_A[0], BATCH_A[-1]],
           "batch_B": [BATCH_B[0], BATCH_B[-1]]}

    # ---------------- G-DISTINCT (page bookkeeping)
    keys, tries, imb = {}, [], []
    for tag, seeds in (("A", BATCH_A), ("B", BATCH_B)):
        ks = []
        for s in seeds:
            side, nf, ne, t = C.build_random_stratified_split(L107, s)
            ks.append(C.running_fit_key(L107, side)); tries.append(t); imb.append(abs(nf - ne))
        keys[tag] = ks
    r119_keys = set()
    for s in [CANON_SEED] + [11901 + 500 + k for k in range(30)]:
        side, _, _ = R119.build_equal_token_bifolium_split(seed=s)
        r119_keys.add(C.running_fit_key(L107, side))
    gd = {"distinct_A": len(set(keys["A"])), "distinct_B": len(set(keys["B"])),
          "overlap_A_B": len(set(keys["A"]) & set(keys["B"])), "distinct_all": len(set(keys["A"]) | set(keys["B"])),
          "share_matching_an_R119_split": float(np.mean([k in r119_keys for k in keys["A"] + keys["B"]])),
          "draws_mean": float(np.mean(tries)), "draws_max": int(max(tries)), "imbalance_mean": float(np.mean(imb)),
          "imbalance_max": int(max(imb))}
    gd["pass"] = bool(gd["distinct_A"] >= 200 and gd["distinct_B"] >= 200)
    res["G_DISTINCT"] = gd
    log("G-DISTINCT", gd)

    # ---------------- split batteries
    A = split_rows(BATCH_A, "A", workers)
    B = split_rows(BATCH_B, "B", workers)
    canon = split_rows([CANON_SEED], "canon", min(workers, 2))[0]
    dA, dB = diffs(A), diffs(B)
    dAll = {m: dA[m] + dB[m] for m in M26}
    sdA, sdB = C.sd_half_from_diffs(dA, M26), C.sd_half_from_diffs(dB, M26)
    SD2 = C.sd_half_from_diffs(dAll, M26)
    rng = np.random.default_rng(BOOT_SEED)
    allrows = A + B
    boot = collections.defaultdict(list)
    for _ in range(1000):
        ix = rng.integers(0, len(allrows), len(allrows))
        sd = C.sd_half_from_diffs(diffs([allrows[i] for i in ix]), M26)
        for m in M26:
            boot[m].append(sd[m])
    per_metric = {}
    for m in M26:
        a = np.asarray(dAll[m], float)
        per_metric[m] = {"sd_half_v1": SD1[m], "sd_half_v2": SD2[m], "ratio_v2_v1": SD2[m] / SD1[m],
                         "sd_A": sdA[m], "sd_B": sdB[m], "ratio_A_B": sdA[m] / sdB[m],
                         "v2_boot_ci95": [pct(boot[m], 2.5), pct(boot[m], 97.5)],
                         "plain_sd_ddof1": float(a.std(ddof=1)), "mean_diff": float(a.mean()), "n_finite": len(a)}
    res["sd_half_v1"] = SD1
    res["sd_half_v2"] = SD2
    res["sd_half_A"], res["sd_half_B"] = sdA, sdB
    res["per_metric"] = per_metric
    ratios = [per_metric[m]["ratio_A_B"] for m in M26]
    n_in = sum(1 for r in ratios if 0.8 <= r <= 1.25)
    res["G_STABLE"] = {"n_metrics_ratio_in_0.8_1.25": n_in, "n_metrics": len(M26),
                       "share": n_in / len(M26), "ratios_A_B": dict(zip(M26, ratios)),
                       "pass": bool(n_in / len(M26) >= 0.90)}
    log("G-STABLE", n_in, "/", len(M26), {m: round(per_metric[m]["ratio_v2_v1"], 2) for m in M26})

    # ---------------- cross-fit own-half
    own_z = [zv(r["fit"], r["eval"], sdB) for r in A] + [zv(r["fit"], r["eval"], sdA) for r in B]
    own = {k: [fn(z) for z in own_z] for k, fn in DISTS.items()}
    cm = [sum(L107.constraints_met(z).values()) for z in own_z]
    mm = [sum(1 for m in M26 if L107.fits(z, m)) for z in own_z]
    # in-sample (pooled SD2) own-half, reported only
    own_in = {k: [fn(zv(r["fit"], r["eval"], SD2)) for r in allrows] for k, fn in DISTS.items()}
    # the same splits on the OLD scale (v1), reported only
    own_v1 = {k: [fn(zv(r["fit"], r["eval"], SD1)) for r in allrows] for k, fn in DISTS.items()}
    goh = {"cross_fit": {k: summ(v) for k, v in own.items()}, "in_sample_pooled_v2": {k: summ(v) for k, v in own_in.items()},
           "same_splits_on_v1_scale": {k: summ(v) for k, v in own_v1.items()},
           "constraints_met_of_14": summ(cm), "metrics_met_of_26": summ(mm),
           "share_constraints_met_ge_12": float(np.mean(np.array(cm) >= 12))}
    goh["pass"] = bool(0.75 <= goh["cross_fit"]["D_old"]["median"] <= 1.25)
    res["G_OWN_HALF_V2"] = goh
    res["own_half_cross_fit_values"] = own
    OWN95 = {k: goh["cross_fit"][k]["p95"] for k in DISTS}
    res["OWN95"] = OWN95
    log("G-OWN-HALF-V2", {k: (round(v["median"], 3), round(v["p2.5"], 3), round(v["p97.5"], 3)) for k, v in goh["cross_fit"].items()})

    core = {"G_DISTINCT": gd["pass"], "G_OWN_HALF_V2": goh["pass"], "G_STABLE": res["G_STABLE"]["pass"]}
    core["all"] = all(core.values())
    res["core_gates"] = core
    log("CORE", core)

    # ---------------- per-distance gates under SD2
    by165, nc165 = M.load_r165()
    rk = {nm: v for (a, nm), v in by165.items() if a == "RANKMAP"}
    rr = json.load(open(BASE / "results167/work/rank_recovery.json"))
    idx = {(r["lang"], r["k"], r["fam"], r["p"]): M.clean_bat(r["battery"]) for r in rr}
    ctl165 = json.load(open(BASE / "results165/controls_165.json"))
    elig = ctl165["PC_OWN_HALF_LANG"]["eligible"]
    cands = sorted(set(X.C.PRIMARY.values())) + LANGS
    panel = [b for v in rk.values() for b in v] + [b for v in nc165.values() for b in v]
    cr = std_controls(workers)
    sh = [M.clean_bat(r["battery"]) for r in cr if r["name"] == "shuffled"]
    names = sorted(rk)
    per_d = {}
    for dn, fn in DISTS.items():
        g = {}
        # G1
        ref = {nm: fn(zv(M.mean_vec(rk[nm]), T, SD2)) for nm in LANGS}
        o = np.array(own[dn])
        g1 = {"canonical": fn(zv(canon["fit"], canon["eval"], SD2)), "canonical_v1": fn(zv(canon["fit"], canon["eval"], SD1)),
              "own_mean": float(o.mean()), "own_share_le_1.5": float(np.mean(o <= THR_OWN)), "ref_mean_vector": ref,
              "bottom_ratio": float(o.mean() / min(ref.values()))}
        g1["pass"] = bool(g1["canonical"] <= THR_OWN and g1["own_share_le_1.5"] >= 0.90 and g1["bottom_ratio"] <= 0.5)
        g["G1_PC_OWN_HALF"] = g1
        # G2
        cells = {}
        for lang in LANGS:
            for fam in M.FAMILIES:
                rhos, curves = [], []
                for k in range(M.N_SEEDS):
                    clean = idx[(lang, k, "ORDER", 0.0)]
                    ds = [fn(zv(clean if p == 0 else idx[(lang, k, fam, p)], clean, SD2)) for p in M.LEVELS]
                    curves.append(ds)
                    rhos.append(float(spearmanr(M.LEVELS, ds).correlation) if np.std(ds) > 0 else float("nan"))
                cells[f"{lang}|{fam}"] = {"mean_rho": float(np.nanmean(rhos)), "sd_rho": float(np.nanstd(rhos, ddof=1)),
                                          "D_by_level_mean": np.array(curves).mean(0).tolist(),
                                          "pass": bool(np.nanmean(rhos) >= 0.90)}
        g["G2_PC_RANK_RECOVERY"] = {"cells": cells, "pass": all(v["pass"] for v in cells.values())}
        # G3
        per, hits, nb = {}, 0, 0
        for nm in elig:
            own3 = [fn(zv(rk[nm][i], rk[nm][15 + i], SD2)) for i in range(15)]
            cross = {c: [fn(zv(rk[nm][i], rk[c][15 + i], SD2)) for i in range(15)] for c in cands if X.family(c) != X.family(nm)}
            cmn = {c: float(np.mean(v)) for c, v in cross.items()}
            near = min(cmn, key=cmn.get)
            for i in range(15):
                nb += 1
                hits += int(own3[i] < min(v[i] for v in cross.values()))
            per[nm] = {"own_mean": float(np.mean(own3)), "nearest_other": near, "cross_nearest": cmn[near],
                       "pass": bool(np.mean(own3) < cmn[near])}
        share = float(np.mean([v["pass"] for v in per.values()]))
        g["G3_PC_LANGUAGE_SEPARATION"] = {"share_pass": share, "block_identification_accuracy": hits / nb,
                                          "per_corpus": per, "pass": bool(share >= 0.80)}
        # G4
        bad, cells_n = 0, 0
        for b in panel:
            z = zv(b, T, SD2)
            if dn == "D_A":
                bad += M.n_undef(z); cells_n += len(M24)
            else:
                bad += sum(1 for m in M26 if not (z[m] == z[m]) or abs(z[m]) >= L107.ZCAP); cells_n += len(M26)
        g["G4_NO_SATURATION"] = {"n_blocks": len(panel), "share_at_bound": bad / cells_n, "pass": bool(bad / cells_n <= 0.10)}
        if dn == "D_old":
            v1b = sum(1 for b in panel for z in [zv(b, T, SD1)] for m in M26 if not (z[m] == z[m]) or abs(z[m]) >= L107.ZCAP)
            g["G4_NO_SATURATION"]["share_at_bound_v1"] = v1b / cells_n
            g["G4_NO_SATURATION"]["share_at_bound_M24_v2"] = sum(
                1 for b in panel for z in [zv(b, T, SD2)] for m in M24 if not (z[m] == z[m]) or abs(z[m]) >= L107.ZCAP) / (len(panel) * 24)

        # G5
        def rank_tau(ia, ib):
            a = [fn(zv(M.mean_vec([rk[nm][i] for i in ia]), T, SD2)) for nm in names]
            b = [fn(zv(M.mean_vec([rk[nm][i] for i in ib]), T, SD2)) for nm in names]
            return float(kendalltau(a, b).correlation)
        ta = rank_tau(range(15), range(15, 30))
        taus = []
        for s in M.HALVING_SEEDS:
            ix = list(range(30))
            random.Random(s).shuffle(ix)
            taus.append(rank_tau(ix[:15], ix[15:]))
        g["G5_NC_STABILITY"] = {"tau_first_vs_second_half": ta, "tau_halvings_mean": float(np.mean(taus)),
                                "tau_halvings_sd": float(np.std(taus, ddof=1)), "tau_halvings_min": float(np.min(taus)),
                                "pass": bool(ta >= 0.80 and np.mean(taus) >= 0.80)}
        # G-NC shuffled Voynich EVAL
        s = np.array([fn(zv(b, T, SD2)) for b in sh])
        g["G_NC_SHUFFLED"] = {"mean": float(s.mean()), "sd": float(s.std(ddof=1)), "OWN95": OWN95[dn],
                              "z_vs_own": float((s.mean() - o.mean()) / o.std(ddof=1)), "ratio_vs_own_mean": float(s.mean() / o.mean()),
                              "pass": bool(s.mean() > OWN95[dn])}
        gates = {k: g[k]["pass"] for k in ("G1_PC_OWN_HALF", "G2_PC_RANK_RECOVERY", "G3_PC_LANGUAGE_SEPARATION",
                                           "G4_NO_SATURATION", "G5_NC_STABILITY", "G_NC_SHUFFLED")}
        gates["all"] = all(gates.values())
        g["gates"] = gates
        g["certified"] = bool(core["all"] and gates["all"])
        per_d[dn] = g
        log(dn, gates, {"G1": (round(g1["canonical"], 3), round(g1["own_share_le_1.5"], 3), round(g1["bottom_ratio"], 3)),
                        "G2": {k: round(v["mean_rho"], 3) for k, v in cells.items()}, "G3": share,
                        "G4": round(g["G4_NO_SATURATION"]["share_at_bound"], 4), "G5": (round(ta, 3), round(float(np.mean(taus)), 3)),
                        "NC": (round(float(s.mean()), 3), round(OWN95[dn], 3))})
    res["per_distance"] = per_d
    res["certified"] = {dn: per_d[dn]["certified"] for dn in DISTS}
    res["elapsed_sec"] = round(time.time() - t0, 1)
    R.jdump(res, OUT / "controls_168.json")
    log("DONE controls", res["core_gates"], res["certified"])


# =============================================================================
# EVAL
# =============================================================================
def ev(x, T, sd):
    e = R119.eval_against_target(x, M.clean_bat(T), sd)
    return {"n_constraints_met": e["n_constraints_met"], "n_metrics_met": e["n_metrics_met"],
            "core_5_met": e["core_5_met"], "viable_3sd": e["viable_3sd"]}


def evaluate(workers):
    t0 = time.time()
    ctl = json.load(open(OUT / "controls_168.json"))
    core = ctl["core_gates"]
    if not core["all"]:
        R.jdump({"round": 168, "phase": "eval", "core_gates": core, "verdict": "SDHALF_V2_BLIND",
                 "note": "a core gate failed; rescoring refused (prereg §4)"}, OUT / "eval_168.json")
        log("VERDICT SDHALF_V2_BLIND")
        return
    M.setup()
    SD1, SD2 = ctl["sd_half_v1"], ctl["sd_half_v2"]
    T = G["TARGET_PUB"]
    cert = ctl["certified"]
    OWN95 = ctl["OWN95"]
    by165, nc165 = M.load_r165()
    rk = {nm: v for (a, nm), v in by165.items() if a == "RANKMAP"}
    entries = {}

    def add(key, panel, kind, x, z1=None, extra=None):
        z1 = z1 if z1 is not None else zv(x, T, SD1)
        z2 = zv(x, T, SD2)
        e = {"panel": panel, "kind": kind}
        for dn, fn in DISTS.items():
            e[f"{dn}_v1"], e[f"{dn}_v2"] = fn(z1), fn(z2)
        x1 = {m: (x[m] if m in x else float("nan")) for m in M26}
        c1, c2 = ev(x1, T, SD1), ev(x1, T, SD2)
        for k in c1:
            e[f"{k}_v1"], e[f"{k}_v2"] = c1[k], c2[k]
        if extra:
            e.update(extra)
        entries[key] = e
        return e

    for nm, bl in rk.items():
        mv = M.mean_vec(bl)
        ex = {}
        for dn, fn in DISTS.items():
            for tag, sd in (("v1", SD1), ("v2", SD2)):
                per = np.array([fn(zv(b, T, sd)) for b in bl])
                ex[f"{dn}_{tag}_block_mean"], ex[f"{dn}_{tag}_block_sd"] = float(per.mean()), float(per.std(ddof=1))
        add(f"R165|{nm}", "R165", "natural_ref" if nm in LANGS else "natural_nonlatin", mv, extra=ex)
    b163 = collections.defaultdict(dict)
    for r in json.load(open(BASE / "results163/blocks_163.json")):
        b163[r["name"]][int(r["b"])] = M.clean_bat(r["battery"])
    for nm, d in b163.items():
        add(f"R163|{nm}", "R163", "music" if nm.startswith("VOLP") else "natural_period", M.mean_vec([d[i] for i in sorted(d)]),
            extra={"flag": "native letters; not on the same metric set"})
    r119 = json.load(open(BASE / "results119/r107v2_wave3_ac.json"))
    sims = []

    def add_stored(key, panel, kind, arm, is_sim):
        z1 = M.stored_z(arm["z_scores"])
        x = M.x_from_z(z1, T)   # uses G["SD_HALF"] = v1
        dpub = M.fnum(arm.get("D"))
        e = add(key, panel, kind, x, z1, {"D_old_published": dpub,
                                          "n_constraints_met_published": arm.get("n_constraints_met"),
                                          "n_metrics_met_published": arm.get("n_metrics_met"),
                                          "viable_3sd_published": arm.get("viable_3sd")})
        e["D_old_recheck_ok"] = bool(abs(e["D_old_v1"] - dpub) <= 0.01) if dpub == dpub else None
        if is_sim:
            sims.append(key)
    for nm, arm in r119["proposal_A_A2_simulators"].items():
        add_stored(f"R119|{nm}", "R119", "simulator" if nm != "shuffled_voynich" else "control", arm, nm != "shuffled_voynich")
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
    add("R161|timm_schinner_TS", "R161", "simulator", M.clean_bat(a161["ts_battery_mean_vector"]),
        extra={"D_old_published": M.fnum(a161["eval"]["D"])})
    sims.append("R161|timm_schinner_TS")

    cr = std_controls(workers)
    for r in cr:
        if r["name"] != "shuffled":
            add(f"CTL|{r['name']}", "CTL", "control", M.clean_bat(r["battery"]))
    sh = [M.clean_bat(r["battery"]) for r in cr if r["name"] == "shuffled"]
    own = ctl["own_half_cross_fit_values"]
    ex = {}
    for dn, fn in DISTS.items():
        for tag, sd in (("v1", SD1), ("v2", SD2)):
            v = np.array([fn(zv(b, T, sd)) for b in sh])
            ex[f"{dn}_{tag}_seed_mean"], ex[f"{dn}_{tag}_seed_sd"] = float(v.mean()), float(v.std(ddof=1))
        o = np.array(own[dn])
        ex[f"{dn}_v2_z_vs_own_half"] = float((ex[f"{dn}_v2_seed_mean"] - o.mean()) / o.std(ddof=1))
        ex[f"{dn}_v2_ratio_vs_own_half"] = float(ex[f"{dn}_v2_seed_mean"] / o.mean())
    add("CTL|shuffled_voynich_eval", "CTL", "control", M.mean_vec(sh), extra=ex)

    # own-shuffle null per R165 primary
    own_null = {}
    for nm, bl in nc165.items():
        own_null[nm] = {}
        for dn, fn in DISTS.items():
            v = np.array([fn(zv(b, T, SD2)) for b in bl])
            real = entries[f"R165|{nm}"][f"{dn}_v2_block_mean"]
            own_null[nm][dn] = {"real_block_mean": real, "shuf_mean": float(v.mean()), "shuf_sd": float(v.std(ddof=1)),
                                "z": float((real - v.mean()) / v.std(ddof=1)) if v.std(ddof=1) > 0 else None,
                                "ratio": float(real / v.mean())}

    def ranking(key, subset=None):
        ks = subset if subset is not None else list(entries)
        return sorted([(k, round(entries[k][key], 4)) for k in ks if entries[k].get(key) == entries[k].get(key)],
                      key=lambda t: t[1])
    rankings = {f"{dn}_{tag}": ranking(f"{dn}_{tag}") for dn in DISTS for tag in ("v1", "v2")}
    for key, rk_ in rankings.items():
        for i, (k, _) in enumerate(rk_):
            entries[k][f"rank_{key}"] = i + 1

    natural = [k for k, e in entries.items() if e["kind"].startswith("natural")]
    rules, applied = {}, {}
    # scale-only rules
    viable = [k for k in sims if entries[k]["viable_3sd_v2"]]
    rules["CR_VIABLE"] = {"fires": bool(viable), "entries": viable,
                          "v1_viable": [k for k in sims if entries[k]["viable_3sd_v1"]], "scope": "scale"}
    cnt = {}
    fire_c = False
    for k in (M4C, M5C):
        e = entries[k]
        dc = e["n_constraints_met_v2"] - e["n_constraints_met_v1"]
        dm = e["n_metrics_met_v2"] - e["n_metrics_met_v1"]
        cnt[k] = {"constraints_v1": e["n_constraints_met_v1"], "constraints_v2": e["n_constraints_met_v2"],
                  "metrics_v1": e["n_metrics_met_v1"], "metrics_v2": e["n_metrics_met_v2"]}
        fire_c |= abs(dc) >= 2 or abs(dm) >= 3
    rules["CR_COUNTS"] = {"fires": bool(fire_c), "values": cnt, "scope": "scale"}
    for dn in DISTS:
        k2, k1 = f"{dn}_v2", f"{dn}_v1"
        best = min(sims, key=lambda k: entries[k][k2])
        tau = float(kendalltau([entries[k][k1] for k in sims], [entries[k][k2] for k in sims]).correlation)
        k15 = [k for k in natural if entries[k][k2] <= OWN95[dn]]
        m5 = entries[M5C][k2]
        sl = [k for k in natural if entries[k][k2] < m5]
        refs = {nm: entries[f"R165|{nm}"] for nm in LANGS}
        rnm = min(refs, key=lambda nm: refs[nm][f"{k2}_block_mean"])
        ref = refs[rnm]
        nl = []
        for k, e in entries.items():
            if e["panel"] == "R165" and e["kind"] == "natural_nonlatin":
                mg = 2 * math.sqrt(e[f"{k2}_block_sd"] ** 2 + ref[f"{k2}_block_sd"] ** 2)
                if e[f"{k2}_block_mean"] < ref[f"{k2}_block_mean"] - mg:
                    nl.append(k)
        ag = min(entries[f"R119world|{a}"][k2] for a in AGGL)
        ie = min(entries[f"R119world|{a}"][k2] for a in LANGS)
        nat_rank = ranking(k2, natural)
        rules[f"CR_SIM_RECORD|{dn}"] = {"fires": best != M5C, "best_v2": best, "best_v1": min(sims, key=lambda k: entries[k][k1])}
        rules[f"CR_SIM_ORDER|{dn}"] = {"fires": tau < 0.80, "kendall_tau_v1_v2_sims": tau, "n_sims": len(sims)}
        rules[f"CR_K15|{dn}"] = {"fires": bool(k15), "entries": k15, "OWN95": OWN95[dn], "nearest_natural_v2": nat_rank[:3]}
        rules[f"CR_SIM_LANG|{dn}"] = {"fires": bool(sl), "entries": sl, "M5c_v2": m5, "nearest_natural_v2": nat_rank[0]}
        rules[f"CR_OWN_GAP|{dn}"] = {"fires": bool(m5 <= OWN95[dn]), "M5c_v2": m5, "OWN95": OWN95[dn],
                                     "M5c_over_OWN95": m5 / OWN95[dn]}
        rules[f"CR_NONLATIN_NEARER|{dn}"] = {"fires": bool(nl), "entries": nl, "ref": rnm,
                                             "ref_block_mean": ref[f"{k2}_block_mean"]}
        rules[f"CR_AGGLUTINATIVE|{dn}"] = {"fires": bool(ag < ie), "min_agglutinative_v2": ag, "min_latin_italian_v2": ie}
        for r in [x for x in rules if x.endswith("|" + dn)]:
            rules[r]["scope"] = dn
    for r, v in rules.items():
        v["applied"] = bool(v["scope"] == "scale" or cert.get(v["scope"], False))
    fired = [r for r, v in rules.items() if v["applied"] and v["fires"]]
    would = [r for r, v in rules.items() if (not v["applied"]) and v["fires"]]
    if fired:
        verdict = "SDHALF_V2_CERTIFIED_CONCLUSIONS_CHANGED"
    elif any(cert.values()):
        verdict = "SDHALF_V2_CERTIFIED_NO_CHANGE"
    else:
        verdict = "SDHALF_V2_SCALE_ONLY"
    tau_all = {dn: float(kendalltau([e[f"{dn}_v1"] for e in entries.values()], [e[f"{dn}_v2"] for e in entries.values()]).correlation)
               for dn in DISTS}
    sim_counts = {k: {f: entries[k][f] for f in ("n_constraints_met_v1", "n_constraints_met_v2", "n_metrics_met_v1",
                                                   "n_metrics_met_v2", "core_5_met_v1", "core_5_met_v2", "viable_3sd_v1",
                                                   "viable_3sd_v2", "D_old_v1", "D_old_v2", "D_A_v1", "D_A_v2")}
                  for k in sims + ["CTL|shuffled_voynich_eval", "R154ctl|gate1_sanity_FIT"]}
    res = {"round": 168, "phase": "eval", "core_gates": core, "certified_distances": cert, "verdict": verdict,
           "fired_rules": fired, "rules_firing_but_not_applied_uncertified": would, "rules": rules,
           "kendall_tau_all_entries_v1_v2": tau_all, "top10": {k: v[:10] for k, v in rankings.items()},
           "rankings": rankings, "simulator_counts": sim_counts, "own_shuffle_null_R165_v2": own_null,
           "recheck_failures": [k for k, e in entries.items() if e.get("D_old_recheck_ok") is False],
           "entries": entries}
    for dn in DISTS:
        if not cert[dn]:
            res.setdefault("descriptive_uncertified", []).append(dn)
    res["elapsed_sec"] = round(time.time() - t0, 1)
    R.jdump(res, OUT / "eval_168.json")
    log("VERDICT", verdict, "fired:", fired, "would (uncertified):", would)
    for k, v in res["top10"].items():
        log(k, v)


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "controls"
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    controls(workers) if phase == "controls" else evaluate(workers)
