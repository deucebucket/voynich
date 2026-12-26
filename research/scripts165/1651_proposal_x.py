#!/usr/bin/env python3
"""Round 165 (Proposal X, Wave 5j): global non-Latin pre-1450 language and script-system control expansion of K15
(issue #76).

Prereg: scripts165/PREREG165_PROPOSAL_X_GLOBAL_NONLATIN_PRE1450.md (merged before any Voynich number of this round).

Usage:
    python3 scripts165/1651_proposal_x.py controls [workers]   -> results165/controls_165.json (no new Voynich values)
    python3 scripts165/1651_proposal_x.py eval [workers]       -> results165/eval_165.json (refuses if gates fail)

Instruments are imported, not reimplemented: lib107.battery / R119.eval_against_target (R107_v2 D), and the round-163
block machinery (scripts163/1631_proposal_v.py: lay, job_full = battery + R50 M3b + marker-free R156 lag profile +
R144/R148 slot balance, job_split_d, job_split_axes, holm, d_test).  Unit schemes: scripts15/world/romanize.py via
common165.  No meanings are assigned.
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
for sub in ("scripts165", "scripts163", "scripts13", "scripts50", "scripts144", "scripts119", "scripts107", "scripts10"):
    sys.path.insert(0, str(BASE / sub))

import common165 as C  # noqa: E402
R = importlib.import_module("1631_proposal_v")   # round-163 block machinery (imported)
import lib107 as L107  # noqa: E402
from scipy.stats import wilcoxon, mannwhitneyu  # noqa: E402

OUT = BASE / "results165"
WORK = OUT / "work"
WORK.mkdir(parents=True, exist_ok=True)
SPLIT_SEED = 11901
N_BLOCKS = 30
N_NATIVE = 10
N_NC = 30
SPLIT_SEEDS = list(range(165200, 165230))
ALPHA = 0.01
REFS = ["latin_bede", "italian_dante"]
NONLATIN = list(C.CORPORA)
ALL = NONLATIN + REFS
# published Voynich EVAL references (round 119 target / round 163 report; not recomputed in the controls phase)
PUB_AXES = {"h2": (2.6139, 0.02715), "F1": (0.85428, 0.0036), "slot_balance": (0.776, 0.025)}
G = R.G


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# =============================================================================
# corpora, rank map, blocks
# =============================================================================
def family(nm):
    return C.CORPORA[nm][2] if nm in C.CORPORA else nm


def load_streams():
    st = {nm: C.load(nm) for nm in NONLATIN}
    for nm in REFS:
        st[nm] = [list(u) for u in L107.bede_words(nm)]
    return st


def voynich_fit_rank():
    """EVA units of the FIT half (canonical split) by descending count, ties by unit string."""
    fr, _ = L107.half("fit")
    c = collections.Counter(u for t in fr for u in t["u"])
    return [u for u, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))]


def rank_map(stream, vrank):
    """1:1 relabelling: the corpus unit of frequency rank k -> the Voynich FIT unit of rank k (k < len(vrank)), else a
    fresh label 'x<k>' that is not an EVA unit.  Frequencies over the whole corpus stream; ties by unit string."""
    c = collections.Counter(u for w in stream for u in w)
    order = [u for u, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))]
    return {u: (vrank[k] if k < len(vrank) else f"x{k}") for k, u in enumerate(order)}


def apply_map(words, mp):
    return [[mp[u] for u in w] for w in words]


def block_offsets(fam_i, n_fam, n, L):
    """Prereg: families with n >= 2L draw blocks 0..14 inside the first half and 15..29 inside the second half
    (contiguous, no wrap); shorter families draw all 30 over the whole stream."""
    out = []
    for b in range(N_BLOCKS):
        rng = np.random.default_rng(165000 + 100 * fam_i + b)
        if n_fam >= 2 * L:
            lo, hi = (0, n_fam // 2 - L) if b < 15 else (n_fam // 2, n_fam - L)
        else:
            lo, hi = 0, n_fam - L
        out.append(min(int(lo + rng.integers(0, max(1, hi - lo + 1))), max(0, n - L)))
    return out


def eligible(nm, streams, L):
    return len(streams[nm]) >= 2 * L


def setup():
    side, nf, ne = R.R119.build_equal_token_bifolium_split(seed=SPLIT_SEED)
    R.R119.install_split(side)
    er, _ = L107.half("eval")
    G["ER"] = er
    r119 = json.load(open(BASE / "results119/r107v2_wave3_ac.json"))
    G["SD_HALF"] = r119["split_design"]["sd_half"]
    G["TARGET_PUB"] = r119["voynich_eval_target"]
    L107.voynich(); L107.labels_all()
    L = len(er)
    streams = load_streams()
    vrank = voynich_fit_rank()
    fams = sorted({family(nm) for nm in ALL})
    fam_n = {f: max(len(streams[nm]) for nm in ALL if family(nm) == f) for f in fams}
    blocks, maps = {}, {}
    for nm in ALL:
        fi = fams.index(family(nm))
        offs = block_offsets(fi, fam_n[family(nm)], len(streams[nm]), L)
        maps[nm] = rank_map(streams[nm], vrank)
        blocks[nm] = [(165000 + 100 * fi + b, o) for b, o in enumerate(offs)]
    meta = {nm: dict(C.meta(nm) if nm in C.CORPORA else {"source": "lib107.bede_words", "family": nm},
                     n_tokens=len(streams[nm]), mean_wl=round(float(np.mean([len(w) for w in streams[nm]])), 3),
                     n_unit_types=len(maps[nm]), own_half_eligible=eligible(nm, streams, L)) for nm in ALL}
    return streams, blocks, maps, vrank, meta, L


def block_words(streams, maps, nm, off, L, arm):
    w = streams[nm][off:off + L]
    assert len(w) == L, (nm, off, len(w))
    return apply_map(w, maps[nm]) if arm == "RANKMAP" else [list(x) for x in w]


# =============================================================================
# jobs
# =============================================================================
def job_bat(args):
    tag, i, seed, words = args
    run = R.lay(words)
    bat = L107.battery(run, [])
    return {"tag": tag, "i": i, "seed": seed, "battery": {k: v for k, v in bat.items() if k != "nearest_lang"}}


def ev(bat, target):
    return R.R119.eval_against_target(bat, target, G["SD_HALF"])


# =============================================================================
# CONTROLS
# =============================================================================
def full_rows(streams, blocks, maps, L, workers):
    cache = WORK / "blocks_full.json"
    if cache.exists():
        return json.load(open(cache))
    jobs = []
    for nm in ALL:
        for b, (seed, off) in enumerate(blocks[nm]):
            jobs.append((f"RANKMAP|{nm}", b, seed, block_words(streams, maps, nm, off, L, "RANKMAP")))
            if b < N_NATIVE:
                jobs.append((f"NATIVE|{nm}", b, seed + 50, block_words(streams, maps, nm, off, L, "NATIVE")))
    rows = R.run_pool(R.job_full, jobs, workers, "full blocks")
    R.jdump(rows, cache)
    return rows


def nc_rows(streams, maps, L, workers):
    cache = WORK / "nc_shuf.json"
    if cache.exists():
        return json.load(open(cache))
    jobs = []
    for pi, (fam, nm) in enumerate(sorted(C.PRIMARY.items())):
        for s in range(N_NC):
            seed = 165500 + 100 * pi + s
            rng = random.Random(seed)
            sh = streams[nm][:]
            rng.shuffle(sh)
            off = rng.randrange(max(1, len(sh) - L))
            jobs.append((nm, s, seed, apply_map(sh[off:off + L], maps[nm])))
    rows = R.run_pool(job_bat, jobs, workers, "NC-SHUF")
    R.jdump(rows, cache)
    return rows


def by_name(rows, arm):
    by = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["name"], r["b"])):
        a, nm = r["name"].split("|", 1)
        if a == arm:
            by[nm].append(r)
    return by


def controls(workers):
    t0 = time.time()
    streams, blocks, maps, vrank, meta, L = setup()
    log("corpora", {k: (v["n_tokens"], v["own_half_eligible"]) for k, v in meta.items()})
    res = {"round": 165, "phase": "controls", "L": L, "voynich_fit_rank": vrank, "corpus_meta": meta,
           "rank_maps_top12": {nm: {u: maps[nm][u] for u in list(maps[nm])[:12]} for nm in ALL}}
    rows = full_rows(streams, blocks, maps, L, workers)
    rk, na = by_name(rows, "RANKMAP"), by_name(rows, "NATIVE")
    T = G["TARGET_PUB"]

    # ---- PC-OWN-HALF (Voynich): canonical split + 30 random equal-token bifolium splits
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    canon = ev(L107.battery(fr, fl), L107.battery(er, el))
    sp = R.run_pool(R.job_split_d, SPLIT_SEEDS, workers, "PC-OWN-HALF splits")
    dsp = np.array([r["D"] for r in sp])
    res["PC_OWN_HALF"] = {"canonical": {"D": canon["D"], "n_constraints_met": canon["n_constraints_met"]},
                          "splits_D": dsp.tolist(), "splits_D_mean": float(dsp.mean()),
                          "splits_share_le_1.20": float(np.mean(dsp <= 1.20)),
                          "splits_14of14_share": float(np.mean([r["n_constraints_met"] == 14 for r in sp])),
                          "pass": bool(canon["D"] <= 1.20 and canon["n_constraints_met"] == 14 and np.mean(dsp <= 1.20) >= 0.90)}
    log("PC-OWN-HALF", res["PC_OWN_HALF"]["canonical"], res["PC_OWN_HALF"]["splits_D_mean"],
        res["PC_OWN_HALF"]["splits_share_le_1.20"])

    # ---- PC-KNOWN-FAR / NC-FALSE-CLOSE (refs vs published EVAL target)
    kf = {}
    for arm, bb in (("RANKMAP", rk), ("NATIVE", na)):
        for nm in REFS:
            ds = np.array([ev(r["battery"], T)["D"] for r in bb[nm]])
            kf[f"{arm}|{nm}"] = {"n": len(ds), "D_mean": float(ds.mean()), "D_sd": float(ds.std(ddof=1)),
                                 "share_gt_6.5": float(np.mean(ds > 6.5)), "share_lt_5.5": float(np.mean(ds < 5.5))}
    res["PC_KNOWN_FAR"] = {"per_ref": kf, "pass": all(kf[f"RANKMAP|{nm}"]["share_gt_6.5"] >= 0.90 for nm in REFS)}
    res["NC_FALSE_CLOSE"] = {"pass": all(kf[f"RANKMAP|{nm}"]["share_lt_5.5"] <= 0.05 for nm in REFS)}
    log("PC-KNOWN-FAR", kf)

    # ---- PC-OWN-HALF-LANG (RANKMAP, eligible primaries): half A block i vs half B block i
    prim = sorted(set(C.PRIMARY.values()))
    elig = [nm for nm in prim if meta[nm]["own_half_eligible"]]
    cands = prim + REFS       # every other source text (blocks 15..29 as the "B" side)
    per = {}
    acc_hits = 0
    acc_n = 0
    for nm in elig:
        own = [ev(rk[nm][i]["battery"], rk[nm][15 + i]["battery"])["D"] for i in range(15)]
        cross = {}
        for g in cands:
            if family(g) == family(nm):
                continue
            cross[g] = [ev(rk[nm][i]["battery"], rk[g][15 + i]["battery"])["D"] for i in range(15)]
        cm = {g: float(np.mean(v)) for g, v in cross.items()}
        g_near = min(cm, key=cm.get)
        for i in range(15):
            acc_n += 1
            acc_hits += int(own[i] < min(v[i] for v in cross.values()))
        per[nm] = {"D_own_mean": float(np.mean(own)), "D_own_sd": float(np.std(own, ddof=1)), "D_own": own,
                   "nearest_other": g_near, "D_cross_nearest_mean": cm[g_near],
                   "D_cross_means": cm, "close_lt_5.5": bool(np.mean(own) < 5.5),
                   "own_lt_cross": bool(np.mean(own) < cm[g_near])}
        per[nm]["pass"] = bool(per[nm]["close_lt_5.5"] and per[nm]["own_lt_cross"])
    share = float(np.mean([v["pass"] for v in per.values()])) if per else 0.0
    res["PC_OWN_HALF_LANG"] = {"eligible": elig, "not_eligible": [nm for nm in prim if nm not in elig],
                               "per_corpus": per, "share_pass": share,
                               "block_identification_accuracy": acc_hits / max(1, acc_n),
                               "pass": bool(len(elig) >= 10 and share >= 0.80)}
    log("PC-OWN-HALF-LANG", share, {k: (round(v["D_own_mean"], 2), round(v["D_cross_nearest_mean"], 2)) for k, v in per.items()})

    # ---- PC-SCRIPT-SHIFT (paired blocks, same tokens, different units)
    tests = []
    for a, b in C.SCRIPT_PAIRS:
        for met in ("h2", "wl"):
            x = np.array([r["battery"][met] for r in rk[a]])
            y = np.array([r["battery"][met] for r in rk[b]])
            p = float(wilcoxon(x, y, alternative="two-sided").pvalue)
            tests.append({"pair": f"{a}|{b}", "metric": met, "mean_a": float(x.mean()), "mean_b": float(y.mean()),
                          "shift": float((x - y).mean()), "p": p})
    for t, ph in zip(tests, R.holm([t["p"] for t in tests])):
        t["p_holm"] = ph
    rep = []
    for a, b in C.REPORTED_PAIRS:
        for met in ("h2", "wl"):
            x = np.array([r["battery"][met] for r in rk[a]])
            y = np.array([r["battery"][met] for r in rk[b]])
            rep.append({"pair": f"{a}|{b}", "metric": met, "mean_a": float(x.mean()), "mean_b": float(y.mean()),
                        "p_mw": float(mannwhitneyu(x, y).pvalue)})
    res["PC_SCRIPT_SHIFT"] = {"tests": tests, "reported_pairs": rep,
                              "pass": all(t["p_holm"] < ALPHA and abs(t["shift"]) > 0 for t in tests)}
    log("PC-SCRIPT-SHIFT", [(t["pair"], t["metric"], round(t["shift"], 3), t["p_holm"]) for t in tests])

    # ---- NC-SHUF (primaries, 30 seeds, globally token-shuffled stream; vs published EVAL target)
    nc = nc_rows(streams, maps, L, workers)
    ncg = collections.defaultdict(list)
    for r in sorted(nc, key=lambda r: (r["tag"], r["i"])):
        e = ev(r["battery"], T)
        ncg[r["tag"]].append({"D": e["D"], "C10plus": e["constraints_met"]["C10+"], "viable": e["viable_3sd"],
                              "wo_res1": r["battery"]["wo_res1"]})
    ncs = {}
    for nm, v in ncg.items():
        fp = [x["C10plus"] or x["viable"] for x in v]
        ncs[nm] = {"n": len(v), "fpr": float(np.mean(fp)), "C10plus_share": float(np.mean([x["C10plus"] for x in v])),
                   "viable_share": float(np.mean([x["viable"] for x in v])),
                   "D_mean": float(np.mean([x["D"] for x in v])), "D_sd": float(np.std([x["D"] for x in v], ddof=1)),
                   "wo_res1_mean": float(np.mean([x["wo_res1"] for x in v])),
                   "wo_res1_sd": float(np.std([x["wo_res1"] for x in v], ddof=1)), "pass": bool(np.mean(fp) <= 0.05)}
    res["NC_SHUF"] = {"per_corpus": ncs, "pass": bool(len(ncs) == len(C.PRIMARY) and all(v["pass"] for v in ncs.values()))}
    log("NC-SHUF", {k: v["fpr"] for k, v in ncs.items()})

    # ---- PC-AXIS (Bede RANKMAP blocks vs published Voynich EVAL h2 / F1 / slot balance, s_v = published sd)
    za = {}
    for a, (v, s) in PUB_AXES.items():
        x = np.array([R.axis_of(r, a) if a != "F1" else r["battery"]["F1"] for r in rk["latin_bede"]], float)
        za[a] = float((np.nanmean(x) - v) / math.sqrt(np.nanstd(x, ddof=1) ** 2 + s ** 2))
    res["PC_AXIS"] = {"z": za, "pass": all(abs(z) > 3 for z in za.values())}
    log("PC-AXIS", za)

    gates = {k: res[k]["pass"] for k in ("PC_OWN_HALF", "PC_OWN_HALF_LANG", "PC_SCRIPT_SHIFT", "NC_SHUF",
                                         "PC_KNOWN_FAR", "NC_FALSE_CLOSE", "PC_AXIS")}
    gates["all"] = all(gates.values())
    res["gates"] = gates
    res["block_timing_sec_mean"] = float(np.mean([r["sec"] for r in rows]))
    res["elapsed_sec"] = round(time.time() - t0, 1)
    R.jdump(res, OUT / "controls_165.json")
    log("GATES", gates, "->", OUT / "controls_165.json")


# =============================================================================
# EVAL
# =============================================================================
def evaluate(workers):
    t0 = time.time()
    ctl = json.load(open(OUT / "controls_165.json"))
    gates = dict(ctl["gates"])
    streams, blocks, maps, vrank, meta, L = setup()
    rows = json.load(open(WORK / "blocks_full.json"))
    rk, na = by_name(rows, "RANKMAP"), by_name(rows, "NATIVE")
    er, el = L107.half("eval")
    eval_bat = L107.battery(er, el)
    diff = {m: abs(eval_bat[m] - G["TARGET_PUB"][m]) for m in L107.METRICS
            if isinstance(eval_bat.get(m), float) and isinstance(G["TARGET_PUB"].get(m), float)}
    voy = {"h2": eval_bat["h2"], "F1": eval_bat["F1"], "wo_res1": eval_bat["wo_res1"],
           "m3b": R.m3b(er, 1650000), "lag": R.lag_profile(er, 1650007)}
    voy.update(R.slot_balance([t["u"] for t in er], 165))
    sp = R.run_pool(R.job_split_axes, SPLIT_SEEDS, workers, "Voynich split sd")
    sd_v = {"slot_balance": float(np.nanstd([r["slot_balance"] for r in sp], ddof=1)),
            "z_lag2": float(np.std([r["z_lag2"] for r in sp], ddof=1)),
            "h2": G["SD_HALF"]["h2"], "F1": G["SD_HALF"]["F1"], "wo_res1": G["SD_HALF"]["wo_res1"]}
    vval = {"slot_balance": voy["slot_balance"], "z_lag2": voy["lag"]["z_lag2"], "h2": voy["h2"], "F1": voy["F1"],
            "wo_res1": voy["wo_res1"]}
    log("Voynich EVAL", vval, "maxdiff vs published", max(diff.values()))

    def axis(r, a):
        return r["battery"]["F1"] if a == "F1" else R.axis_of(r, a)

    summ = {}
    for nm in ALL:
        rs = rk[nm]
        evs = [ev(r["battery"], eval_bat) for r in rs]
        ds = np.array([e["D"] for e in evs])
        ax = {}
        for a in ("slot_balance", "h2", "F1", "z_lag2", "wo_res1"):
            x = np.array([axis(r, a) for r in rs], float)
            m, s = float(np.nanmean(x)), float(np.nanstd(x, ddof=1))
            pooled = math.sqrt(s ** 2 + sd_v[a] ** 2)
            z = (m - vval[a]) / pooled if pooled > 0 else float("nan")
            ax[a] = {"mean": m, "sd": s, "voynich": vval[a], "sd_voynich": sd_v[a], "z": z,
                     "p": 2 * R.norm_sf(abs(z)) if z == z else 1.0}
        dn = np.array([ev(r["battery"], eval_bat)["D"] for r in na[nm]])
        summ[nm] = {"meta": meta[nm], "D_mean": float(ds.mean()), "D_sd": float(ds.std(ddof=1)), "D_min": float(ds.min()),
                    "D_max": float(ds.max()), "D_blocks": ds.tolist(),
                    "n_constraints_met_mean": float(np.mean([e["n_constraints_met"] for e in evs])),
                    "C10plus_met_share": float(np.mean([e["constraints_met"]["C10+"] for e in evs])),
                    "viable_3sd_share": float(np.mean([e["viable_3sd"] for e in evs])),
                    "constraint_met_share": {c: float(np.mean([e["constraints_met"][c] for e in evs])) for c in L107.CONSTRAINTS},
                    "axes": ax, "m3b_ratio_mean": float(np.nanmean([r["m3b"]["ratio"] if r["m3b"]["ratio"] is not None else np.nan for r in rs])),
                    "z_lag1_mean": float(np.mean([r["lag"]["z_lag1"] for r in rs])),
                    "D_native_mean": float(dn.mean()), "D_native_sd": float(dn.std(ddof=1)),
                    "label_artefact_D_native_minus_rankmap": float(dn.mean() - ds[:N_NATIVE].mean()),
                    "key_metrics_mean": {k: float(np.nanmean([np.nan if r["battery"].get(k) is None else r["battery"][k] for r in rs]))
                                         for k in ("F1", "h2", "wl", "ttr", "nwce_pp", "wo_res1", "wo_res2", "closure",
                                                   "D_lang", "R_ls", "mg_cov", "qo_o", "ch_sh", "cpl", "rho_wrap")}}

    # own-shuffle null per primary: D of the corpus vs D of its 30 globally shuffled blocks
    nc = json.load(open(WORK / "nc_shuf.json"))
    ncg = collections.defaultdict(list)
    for r in nc:
        ncg[r["tag"]].append(ev(r["battery"], eval_bat)["D"])
    own_null = {}
    for nm, v in ncg.items():
        v = np.array(v)
        own_null[nm] = {"D_real_mean": summ[nm]["D_mean"], "D_shuf_mean": float(v.mean()), "D_shuf_sd": float(v.std(ddof=1)),
                        "z": float((summ[nm]["D_mean"] - v.mean()) / v.std(ddof=1)) if v.std(ddof=1) > 0 else None,
                        "ratio": float(summ[nm]["D_mean"] / v.mean())}

    # ---- verdict tests (24 non-Latin representations; RANKMAP primary)
    sep = [R.d_test(summ[nm]["D_blocks"], 6.0, "greater") for nm in NONLATIN]
    clo = [R.d_test(summ[nm]["D_blocks"], 5.5, "less") for nm in NONLATIN]
    for lst in (sep, clo):
        for d, p in zip(lst, R.holm([d["p"] for d in lst])):
            d["p_holm"] = p
    axt = [(nm, a) for nm in NONLATIN for a in ("slot_balance", "h2", "F1")]
    axp = R.holm([summ[nm]["axes"][a]["p"] for nm, a in axt])
    axh = collections.defaultdict(dict)
    for (nm, a), p in zip(axt, axp):
        z = summ[nm]["axes"][a]["z"]
        axh[nm][a] = {"z": z, "p_holm": p, "matches": bool(abs(z) <= 3), "divergent": bool(abs(z) > 3 and p < ALPHA)}
    ref_min = min(summ[nm]["D_mean"] for nm in REFS)
    per = {}
    for nm, s, c in zip(NONLATIN, sep, clo):
        is_sep = bool(s["p_holm"] < ALPHA and s["mean"] > 6.0)
        closes = bool(c["p_holm"] < ALPHA and c["mean"] < 5.5 and summ[nm]["D_mean"] < ref_min)
        match3 = all(axh[nm][a]["matches"] for a in ("slot_balance", "h2", "F1"))
        fails_combo = any(axh[nm][a]["divergent"] for a in ("slot_balance", "h2", "F1"))
        per[nm] = {"D_gt_6": s, "D_lt_5.5": c, "axes_holm": axh[nm], "separated": is_sep, "closes_beats_refs": closes,
                   "matches_h2_F1_slot": match3, "fails_combination": fails_combo,
                   "certified_far": bool(is_sep and fails_combo), "closer_match": bool(closes or match3)}
    if not gates["all"]:
        verdict = "INSTRUMENT_BLIND"
    elif any(v["closer_match"] for v in per.values()):
        verdict = "NON_LATIN_CLOSER_MATCH"
    elif all(v["certified_far"] for v in per.values()):
        verdict = "GLOBAL_K15_CERTIFIED"
    else:
        verdict = "GLOBAL_K15_PARTIAL"
    res = {"round": 165, "phase": "eval", "gates": gates, "verdict": verdict,
           "eval_bat_vs_published_maxdiff": max(diff.values()) if diff else None,
           "voynich_eval": voy, "voynich_sd": sd_v, "voynich_split_axes": sp, "per_representation": per,
           "refs_D_min": ref_min, "corpora": summ, "own_shuffle_null": own_null,
           "D_ranking_rankmap": sorted([(nm, round(summ[nm]["D_mean"], 4)) for nm in ALL], key=lambda x: x[1]),
           "D_ranking_native": sorted([(nm, round(summ[nm]["D_native_mean"], 4)) for nm in ALL], key=lambda x: x[1])}
    res["elapsed_sec"] = round(time.time() - t0, 1)
    R.jdump(res, OUT / "eval_165.json")
    log("VERDICT", verdict, res["D_ranking_rankmap"][:6])


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "controls"
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    controls(workers) if phase == "controls" else evaluate(workers)
