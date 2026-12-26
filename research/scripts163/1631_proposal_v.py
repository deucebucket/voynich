#!/usr/bin/env python3
"""Round 163 (Proposal V, Wave 5h): pre-1450 chant / Volpiano music test (#87) and period-matched language /
real code-switching recertification (K15 / K16).

Prereg: scripts163/PREREG163_PROPOSAL_V_CHANT_VOLPIANO_PERIOD_LANGUAGES.md (merged PR #589 before any Voynich number).

Usage:
    python3 scripts163/1631_proposal_v.py controls [workers]   -> results163/controls_163.json (no Voynich values)
    python3 scripts163/1631_proposal_v.py eval [workers]       -> results163/eval_163.json (refuses if gates fail)

Instruments are imported, not reimplemented: lib107.battery / R119.eval_against_target (R107_v2 D), scripts50
common50 (R50 M3b + summ), 144_controls.eval_positional_semantics (R144/R148 slot balance), scripts13 hybrid.hmm
(round-13 K16 detector).  The marker-free R156 lag profile is defined in the prereg and implemented here.
No meanings are assigned.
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
import multiprocessing as mp
import pathlib
import random
import sys
import time
import warnings

import numpy as np

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts163", "scripts13", "scripts50", "scripts144", "scripts119", "scripts107", "scripts10"):
    sys.path.insert(0, str(BASE / sub))

import common163 as C  # noqa: E402
import lib107 as L107  # noqa: E402
import lib10 as L10  # noqa: E402
R119 = importlib.import_module("1191_r107v2_wave3_ac")
import common50 as K50  # noqa: E402
C144 = importlib.import_module("144_controls")
from hybrid import hmm as H  # noqa: E402
from scipy.stats import mannwhitneyu  # noqa: E402

OUT = BASE / "results163"
WORK = OUT / "work"
WORK.mkdir(parents=True, exist_ok=True)
SPLIT_SEED = 11901
N_BLOCKS = 30
N_NULL = 30
SPLIT_SEEDS = list(range(163200, 163230))
LAGS = list(range(1, 13))
ALPHA = 0.01

CORPORA = ["VOLP_SYL", "VOLP_WORD", "CHANT_TEXT_OCC", "CHANT_TEXT_TYPE",
           "MHG_REM", "OLDCZECH_LE1438", "OLDSPANISH_LE1450", "ME_LETTERS_MONO_LE1500", "PCEEC2_CS_LE1500",
           "latin_bede", "italian_dante"]
ARM1 = ["VOLP_SYL", "VOLP_WORD", "CHANT_TEXT_OCC", "CHANT_TEXT_TYPE"]
PC_REPEAT = ["VOLP_SYL", "VOLP_WORD", "CHANT_TEXT_OCC"]
ARM2 = ["MHG_REM", "OLDCZECH_LE1438", "OLDSPANISH_LE1450", "ME_LETTERS_MONO_LE1500", "PCEEC2_CS_LE1500"]
REFS = ["latin_bede", "italian_dante"]
CORE_AXES = ["slot_balance", "h2", "wo_res1", "z_lag2"]

G = {}   # globals shared with forked workers


# =============================================================================
# corpora
# =============================================================================
def pceec_docs():
    return C.cached("pceec2_le1500", C.build_pceec2)


def fw_share(d):
    n = sum(len(x) for x in d["fw"])
    return sum(sum(x) for x in d["fw"]) / max(1, n)


def load_streams():
    ca = C.cached("cantus_pre1450", C.build_cantus)
    p = pceec_docs()
    st = {k: ["".join(w) for w in C.stream(ca[k])] for k in ARM1}
    st["MHG_REM"] = ["".join(w) for w in C.stream(C.cached("rem", C.build_rem))]
    st["OLDCZECH_LE1438"] = ["".join(w) for w in C.stream(C.cached("diakorp_le1438", C.build_diakorp))]
    st["OLDSPANISH_LE1450"] = ["".join(w) for w in C.stream(C.cached("osta_le1450", C.build_osta))]
    st["ME_LETTERS_MONO_LE1500"] = ["".join(w) for w in C.stream([d for d in p if fw_share(d) == 0])]
    st["PCEEC2_CS_LE1500"] = ["".join(w) for w in C.stream([d for d in p if fw_share(d) > 0])]
    for nm in REFS:
        st[nm] = ["".join(u) for u in L107.bede_words(nm)]
    meta = {k: {"n_tokens": len(v), "mean_wl": round(float(np.mean([len(w) for w in v])), 3)} for k, v in st.items()}
    meta["_cantus"] = ca["_meta"]
    return st, meta


def block_offsets(n_stream, ci, n):
    out = []
    for b in range(N_BLOCKS):
        rng = np.random.default_rng(163000 + 100 * ci + b)
        out.append(int(rng.integers(0, max(1, n_stream - n))))
    return out


def take(stream, off, n):
    return [stream[(off + k) % len(stream)] for k in range(n)]


# =============================================================================
# per-block metrics
# =============================================================================
def lay(words):
    return L107.lay_text(G["ER"], [list(w) for w in words])


def m3b(run, seed0):
    v = K50.View(run)
    real = K50.m3b_stream(v, K50.tok_arrays(v))
    vals = []
    for s in range(N_NULL):
        rng = np.random.default_rng(seed0 + s)
        vals.append(K50.m3b_stream(v, K50.tok_arrays(v, v.word_perm(rng, "page"))))
    r = K50.summ(real, vals, upper=True)
    r["detect"] = bool(r["ratio"] is not None and r["ratio"] >= 1.5 and r["p"] < ALPHA)
    return r


def _lag_counts(f, pid, cb):
    out = []
    for k in LAGS:
        ok = (pid[k:] == pid[:-k]) & ((cb[k:] - cb[:-k]) == 0)
        out.append(float(np.sum((f[k:] == f[:-k]) & ok)))
    return np.array(out)


def lag_profile(run, seed0):
    fu = {}
    f = np.array([fu.setdefault(t["u"][0] if t["u"] else "", len(fu)) for t in run])
    pg = {}
    pid = np.array([pg.setdefault(t["pg"], len(pg)) for t in run])
    cb = np.cumsum([bool(t.get("brk")) for t in run])
    real = _lag_counts(f, pid, cb)
    rng = np.random.default_rng(seed0)
    nul = []
    for _ in range(N_NULL):
        key = rng.random(len(f))
        perm = np.lexsort((key, pid))
        nul.append(_lag_counts(f[perm], pid, cb))
    nul = np.array(nul)
    mu, sd = nul.mean(0), nul.std(0, ddof=1)
    z = np.where(sd > 1e-12, (real - mu) / np.where(sd > 1e-12, sd, 1), 0.0)
    return {"z_by_lag": [round(float(x), 4) for x in z], "z_lag1": float(z[0]), "z_lag2": float(z[1]),
            "alt_index": float(z[1] - z[0])}


def slot_balance(words, seed):
    a2 = C144.eval_positional_semantics([list(w) for w in words], min_freq=5, n_perm=100, seed=seed)
    if "error" in a2:
        return {"slot_balance": float("nan"), "error": a2["error"]}
    gi, gm, gf = a2["gain_init"], a2["gain_med"], a2["gain_final"]
    bal = min(gi, gm, gf) / max(gi, gm, gf) if (min(gi, gm, gf) > 0.005 and max(gi, gm, gf) > 0.01) else 0.0
    return {"slot_balance": float(bal), "gain_init": gi, "gain_med": gm, "gain_final": gf}


def job_full(args):
    name, b, seed, words = args
    t0 = time.time()
    run = lay(words)
    bat = L107.battery(run, [])
    out = {"name": name, "b": b, "seed": seed,
           "battery": {k: v for k, v in bat.items() if k != "nearest_lang"}, "nearest_lang": bat.get("nearest_lang"),
           "m3b": m3b(run, seed * 10), "lag": lag_profile(run, seed * 10 + 7)}
    out.update(slot_balance(words, seed))
    out["sec"] = round(time.time() - t0, 1)
    return out


def job_m3b(args):
    tag, i, seed, words = args
    return {"tag": tag, "i": i, "m3b": m3b(lay(words), seed * 10)}


def job_lag(args):
    tag, i, seed, mode = args
    words = G["BEDE_BLOCKS"][i]
    run = lay(words)
    rng = random.Random(seed)
    if mode == "plant":
        for ix in L107.lines_of(run):
            for j in range(len(ix) - 2):
                if rng.random() < 0.25:
                    a, c = run[ix[j]], run[ix[j + 2]]
                    if a["u"] and c["u"]:
                        c["u"] = [a["u"][0]] + list(c["u"][1:])
                        c["w"] = "".join(c["u"])
    elif mode == "shuffle":
        run = L10.shuffle_tokens(run, "within_page", seed)
    return {"tag": tag, "i": i, "lag": lag_profile(run, seed * 10 + 7)}


def job_split_d(seed):
    side, _, _ = R119.build_equal_token_bifolium_split(seed=seed)
    R119.install_split(side)
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    bf, be = L107.battery(fr, fl), L107.battery(er, el)
    ev = R119.eval_against_target(bf, be, G["SD_HALF"])
    return {"seed": seed, "D": ev["D"], "n_constraints_met": ev["n_constraints_met"]}


def job_split_axes(seed):
    side, _, _ = R119.build_equal_token_bifolium_split(seed=seed)
    R119.install_split(side)
    er, _ = L107.half("eval")
    out = {"seed": seed, "m3b_ratio": m3b(er, seed * 10)["ratio"], "z_lag2": lag_profile(er, seed * 10 + 7)["z_lag2"]}
    out.update(slot_balance([t["u"] for t in er], seed))
    return out


# ------------------------------------------------------------------ K16
def k16_tokens(docs_or_pages, target, seed, kind):
    rng = random.Random(seed)
    order = list(range(len(docs_or_pages)))
    rng.shuffle(order)
    out, ln = [], 0
    for i in order:
        d = docs_or_pages[i]
        if kind == "letters":
            for line in d["lines"]:
                for j, w in enumerate(line):
                    out.append({"w": "".join(w), "u": list(w), "pg": d["id"], "ln": f"{d['id']}:{ln}",
                                "brk": False, "li": j == 0, "lf": j == len(line) - 1, "pi": False})
                ln += 1
        else:   # Voynich page: list of lib10 tokens
            out.extend(dict(t, u=list(t["u"])) for t in d)
        if len(out) >= target:
            break
    return out


def job_k16(args):
    group, b, seed, kind, shuffle_first = args
    pool = G["K16_POOLS"][group]
    target = 3000 if group.endswith("3k") else 2000
    toks = k16_tokens(pool, target, seed, kind)
    if shuffle_first:
        toks = L10.shuffle_tokens(toks, "within_page", seed + 777)
    nd = L10.null_dist(H.null_stat, toks, "within_page", n_seeds=N_NULL, seed0=seed * 10)
    return {"group": group, "b": b, "seed": seed, "n_tokens": len(toks),
            "stick_real": nd["self_minus_stationary"]["real"], "stick_null": nd["self_minus_stationary"]["null_mean"],
            "stick_ex": nd["self_minus_stationary"]["diff"], "stick_z": nd["self_minus_stationary"]["z"],
            "drun_real": nd["d_run_k2"]["real"], "drun_ex": nd["d_run_k2"]["diff"], "drun_z": nd["d_run_k2"]["z"]}


# =============================================================================
# stats helpers
# =============================================================================
def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def d_test(ds, thr, direction):
    a = np.asarray(ds, float)
    m, sd = float(a.mean()), float(a.std(ddof=1))
    t = (m - thr) / (sd / math.sqrt(len(a))) if sd > 0 else (99.0 if m > thr else -99.0)
    p = norm_sf(t) if direction == "greater" else norm_sf(-t)
    return {"mean": m, "sd": sd, "t": t, "p": p, "thr": thr, "direction": direction}


def jdump(obj, path):
    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating, float)):
            return None if not math.isfinite(float(o)) else float(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    path.write_text(json.dumps(clean(obj), indent=1, ensure_ascii=False))


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# =============================================================================
# setup
# =============================================================================
def setup(phase):
    side, nf, ne = R119.build_equal_token_bifolium_split(seed=SPLIT_SEED)
    R119.install_split(side)
    er, _ = L107.half("eval")
    G["ER"] = er
    r119 = json.load(open(BASE / "results119/r107v2_wave3_ac.json"))
    G["SD_HALF"] = r119["split_design"]["sd_half"]
    G["TARGET_PUB"] = r119["voynich_eval_target"]
    L107.voynich(); L107.labels_all()
    streams, meta = load_streams()
    blocks = {}
    for ci, nm in enumerate(CORPORA):
        offs = block_offsets(len(streams[nm]), ci, len(er))
        blocks[nm] = [(163000 + 100 * ci + b, take(streams[nm], o, len(er))) for b, o in enumerate(offs)]
    G["BEDE_BLOCKS"] = [w for _, w in blocks["latin_bede"]]
    # K16 pools
    p = pceec_docs()
    cs_any = [d for d in p if fw_share(d) > 0]
    cs_dense = [d for d in p if fw_share(d) >= 0.03]
    mono = [d for d in p if fw_share(d) == 0]
    G["K16_POOLS"] = {"CS_ANY_3k": cs_any, "MONO_3k": mono, "NC_CS_ANY_3k": cs_any,
                      "CS_DENSE_2k": cs_dense, "MONO_2k": mono, "NC_CS_DENSE_2k": cs_dense}
    meta["_k16"] = {"cs_any_letters": len(cs_any), "cs_dense_letters": len(cs_dense), "mono_letters": len(mono),
                    "cs_any_fw_share": sum(sum(sum(x) for x in d["fw"]) for d in cs_any) /
                    sum(sum(len(x) for x in d["fw"]) for d in cs_any),
                    "cs_dense_fw_share": sum(sum(sum(x) for x in d["fw"]) for d in cs_dense) /
                    sum(sum(len(x) for x in d["fw"]) for d in cs_dense)}
    if phase == "eval":
        voy = L10.load_corpus("voynich_running", version="10b")
        pages = [[voy[i] for i in ix] for ix in L10.groups(voy, "pg")]
        G["K16_POOLS"]["VOY_3k"] = pages
        G["K16_POOLS"]["VOY_2k"] = pages
    return blocks, meta


def run_pool(fn, jobs, workers, tag):
    out = []
    t0 = time.time()
    with mp.get_context("fork").Pool(workers) as pool:
        for k, r in enumerate(pool.imap_unordered(fn, jobs, chunksize=1)):
            out.append(r)
            if (k + 1) % max(1, len(jobs) // 10) == 0 or k + 1 == len(jobs):
                log(f"  {tag}: {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)")
    return out


def axis_of(row, axis):
    if axis in ("slot_balance",):
        return row["slot_balance"]
    if axis == "z_lag2":
        return row["lag"]["z_lag2"]
    if axis == "m3b_ratio":
        return row["m3b"]["ratio"]
    return row["battery"].get(axis)


# =============================================================================
# CONTROLS
# =============================================================================
def controls(workers):
    t0 = time.time()
    blocks, meta = setup("controls")
    log("corpora", {k: v for k, v in meta.items() if not k.startswith("_")})
    # 1. full blocks for every non-Voynich corpus (raw metrics cached; D only computed here for REFS)
    cache = WORK / "blocks_full.json"
    if cache.exists():
        rows = json.load(open(cache))
    else:
        jobs = [(nm, b, seed, w) for nm in CORPORA for b, (seed, w) in enumerate(blocks[nm])]
        rows = run_pool(job_full, jobs, workers, "full blocks")
        jdump(rows, cache)
    by = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["name"], r["b"])):
        by[r["name"]].append(r)
    res = {"round": 163, "phase": "controls", "corpus_meta": meta}

    # PC-VOLPIANO-REPEAT (Holm over the 3 reps within each block index)
    det = {k: [] for k in PC_REPEAT}
    for b in range(N_BLOCKS):
        ps = [by[k][b]["m3b"]["p"] for k in PC_REPEAT]
        ph = holm(ps)
        for k, p in zip(PC_REPEAT, ph):
            ratio = by[k][b]["m3b"]["ratio"]
            det[k].append(bool(ratio is not None and ratio >= 1.5 and p < ALPHA))
    pc_rep = {k: {"power": float(np.mean(v)), "ratio_mean": float(np.mean([by[k][b]["m3b"]["ratio"] for b in range(N_BLOCKS)])),
                  "z_mean": float(np.mean([by[k][b]["m3b"]["z"] for b in range(N_BLOCKS)]))} for k, v in det.items()}
    pc_rep_type = {"power_unholm": float(np.mean([r["m3b"]["detect"] for r in by["CHANT_TEXT_TYPE"]])),
                   "ratio_mean": float(np.mean([r["m3b"]["ratio"] for r in by["CHANT_TEXT_TYPE"]]))}
    res["PC_VOLPIANO_REPEAT"] = {"per_rep": pc_rep, "CHANT_TEXT_TYPE_reported": pc_rep_type,
                                 "pass": all(v["power"] >= 0.85 for v in pc_rep.values())}
    log("PC-VOLPIANO-REPEAT", res["PC_VOLPIANO_REPEAT"])

    # NC-SHUF-TOKEN / NC-SHUF-MELODY
    streams, _ = load_streams()
    jobs = []
    for ci, k in enumerate(PC_REPEAT):
        st = streams[k]
        for s in range(N_BLOCKS):
            seed = 163600 + 100 * ci + s
            rng = random.Random(seed)
            sh = st[:]
            rng.shuffle(sh)
            off = rng.randrange(max(1, len(sh) - len(G["ER"])))
            jobs.append((f"TOK:{k}", s, seed, take(sh, off, len(G["ER"]))))
            if k.startswith("VOLP"):
                w = blocks[k][s][1]
                notes = [c for x in w for c in x]
                rng.shuffle(notes)
                it = iter(notes)
                jobs.append((f"MEL:{k}", s, seed + 50, ["".join(next(it) for _ in x) for x in w]))
    del streams
    nc = run_pool(job_m3b, jobs, workers, "NC m3b")
    ncg = collections.defaultdict(list)
    for r in nc:
        ncg[r["tag"]].append(r["m3b"]["detect"])
    res["NC_SHUF_TOKEN"] = {k: float(np.mean(v)) for k, v in ncg.items() if k.startswith("TOK")}
    res["NC_SHUF_MELODY"] = {k: float(np.mean(v)) for k, v in ncg.items() if k.startswith("MEL")}
    res["NC_SHUF_pass"] = all(v <= 0.05 for v in list(res["NC_SHUF_TOKEN"].values()) + list(res["NC_SHUF_MELODY"].values()))
    log("NC-SHUF", res["NC_SHUF_TOKEN"], res["NC_SHUF_MELODY"])

    # PC-LAG2 / NC-LAG2
    jobs = [("plant", i, 163700 + i, "plant") for i in range(N_BLOCKS)] + \
           [("shuffle", i, 163750 + i, "shuffle") for i in range(N_BLOCKS)]
    lg = run_pool(job_lag, jobs, workers, "lag controls")
    zp = [r["lag"]["z_lag2"] for r in lg if r["tag"] == "plant"]
    zs = [r["lag"]["z_lag2"] for r in lg if r["tag"] == "shuffle"]
    res["PC_LAG2"] = {"power": float(np.mean(np.array(zp) >= 3)), "z_mean": float(np.mean(zp)),
                      "z_unplanted_bede_mean": float(np.mean([r["lag"]["z_lag2"] for r in by["latin_bede"]])),
                      "pass": bool(np.mean(np.array(zp) >= 3) >= 0.80)}
    res["NC_LAG2"] = {"fpr": float(np.mean(np.array(zs) >= 3)), "z_mean": float(np.mean(zs)),
                      "pass": bool(np.mean(np.array(zs) >= 3) <= 0.05)}
    log("PC-LAG2", res["PC_LAG2"], "NC-LAG2", res["NC_LAG2"])

    # PC-KNOWN-FAR / NC-FALSE-CLOSE (published EVAL target; reference languages only)
    kf = {}
    for k in REFS:
        ds = [R119.eval_against_target(r["battery"], G["TARGET_PUB"], G["SD_HALF"])["D"] for r in by[k]]
        kf[k] = {"D_mean": float(np.mean(ds)), "D_sd": float(np.std(ds, ddof=1)),
                 "share_gt_6.5": float(np.mean(np.array(ds) > 6.5)), "share_lt_5.5": float(np.mean(np.array(ds) < 5.5))}
    res["PC_KNOWN_FAR"] = {"per_ref": kf, "pass": all(v["share_gt_6.5"] >= 0.90 for v in kf.values())}
    res["NC_FALSE_CLOSE"] = {"pass": all(v["share_lt_5.5"] <= 0.05 for v in kf.values())}
    log("PC-KNOWN-FAR", kf)

    # PC-AXIS (published Voynich references, s_v = 0)
    hb = np.array([r["battery"]["h2"] for r in by["latin_bede"]])
    sb = np.array([r["slot_balance"] for r in by["latin_bede"]], float)
    zh = (hb.mean() - G["TARGET_PUB"]["h2"]) / hb.std(ddof=1)
    zs_ = (np.nanmean(sb) - 0.930) / max(np.nanstd(sb, ddof=1), 1e-9)
    res["PC_AXIS"] = {"z_h2": float(zh), "z_slot_balance": float(zs_), "bede_h2_mean": float(hb.mean()),
                      "bede_slot_mean": float(np.nanmean(sb)), "pass": bool(abs(zh) > 3 and abs(zs_) > 3)}
    log("PC-AXIS", res["PC_AXIS"])

    # PC-D-CLOSE (Voynich own-half instrument sanity, as R119)
    sp = run_pool(job_split_d, SPLIT_SEEDS, workers, "PC-D-CLOSE splits")
    dsp = [r["D"] for r in sp]
    res["PC_D_CLOSE"] = {"D_values": dsp, "D_mean": float(np.mean(dsp)), "share_lt_5.5": float(np.mean(np.array(dsp) < 5.5)),
                         "pass": bool(np.mean(np.array(dsp) < 5.5) >= 0.90)}
    log("PC-D-CLOSE", res["PC_D_CLOSE"]["D_mean"], res["PC_D_CLOSE"]["share_lt_5.5"])

    # K16: PC-CODESWITCH, NC-K16-SHUF
    k16c = WORK / "k16_controls.json"
    if k16c.exists():
        kr = json.load(open(k16c))
    else:
        jobs = []
        for gi, g in enumerate(["CS_ANY_3k", "MONO_3k", "NC_CS_ANY_3k", "CS_DENSE_2k", "MONO_2k", "NC_CS_DENSE_2k"]):
            for b in range(N_BLOCKS):
                jobs.append((g, b, 164000 + 1000 * gi + b, "letters", g.startswith("NC_")))
        kr = run_pool(job_k16, jobs, workers, "K16 controls")
        jdump(kr, k16c)
    kg = collections.defaultdict(list)
    for r in sorted(kr, key=lambda r: (r["group"], r["b"])):
        kg[r["group"]].append(r)
    cells = []
    for tier, mono_g, nc_g in (("CS_ANY_3k", "MONO_3k", "NC_CS_ANY_3k"), ("CS_DENSE_2k", "MONO_2k", "NC_CS_DENSE_2k")):
        for met in ("stick_ex", "drun_ex"):
            cs = np.array([r[met] for r in kg[tier]])
            mo = np.array([r[met] for r in kg[mono_g]])
            ncv = np.array([r[met] for r in kg[nc_g]])
            q95 = float(np.percentile(mo, 95))
            p = float(mannwhitneyu(cs, mo, alternative="greater").pvalue)
            cells.append({"tier": tier, "metric": met, "cs_mean": float(cs.mean()), "cs_sd": float(cs.std(ddof=1)),
                          "mono_mean": float(mo.mean()), "mono_sd": float(mo.std(ddof=1)), "mono_q95": q95,
                          "power": float(np.mean(cs > q95)), "p_mw": p, "nc_mean": float(ncv.mean()),
                          "nc_fpr": float(np.mean(ncv > q95))})
    for c, ph in zip(cells, holm([c["p_mw"] for c in cells])):
        c["p_holm"] = ph
        c["certified"] = bool(c["power"] >= 0.80 and ph < ALPHA)
        c["nc_pass"] = bool(c["nc_fpr"] <= 0.05)
    cert = [c for c in cells if c["certified"]]
    res["PC_CODESWITCH"] = {"cells": cells, "pass": bool(len(cert) > 0)}
    res["NC_K16_SHUF"] = {"pass": bool(len(cert) > 0 and all(c["nc_pass"] for c in cert)),
                          "fpr_by_cell": {f"{c['tier']}|{c['metric']}": c["nc_fpr"] for c in cells}}
    log("PC-CODESWITCH", [(c["tier"], c["metric"], round(c["power"], 3), c["p_holm"]) for c in cells])

    gates = {
        "arm1": all([res["PC_VOLPIANO_REPEAT"]["pass"], res["NC_SHUF_pass"], res["PC_LAG2"]["pass"], res["NC_LAG2"]["pass"],
                     res["PC_KNOWN_FAR"]["pass"], res["NC_FALSE_CLOSE"]["pass"], res["PC_D_CLOSE"]["pass"], res["PC_AXIS"]["pass"]]),
        "arm2_k15": all([res["PC_KNOWN_FAR"]["pass"], res["NC_FALSE_CLOSE"]["pass"], res["PC_D_CLOSE"]["pass"]]),
        "arm2_k16": bool(res["PC_CODESWITCH"]["pass"] and res["NC_K16_SHUF"]["pass"]),
    }
    res["gates"] = gates
    res["block_timing_sec_mean"] = float(np.mean([r["sec"] for r in rows]))
    res["elapsed_sec"] = round(time.time() - t0, 1)
    jdump(res, OUT / "controls_163.json")
    log("GATES", gates, "->", OUT / "controls_163.json")


# =============================================================================
# EVAL
# =============================================================================
def evaluate(workers):
    t0 = time.time()
    ctl = json.load(open(OUT / "controls_163.json"))
    gates = dict(ctl["gates"])
    # Addendum A (PREREG163_ADDENDUM_A.md): NC-SHUF-MELODY corrected variant B (notes re-dealt AND token lengths
    # permuted within page), scored by scripts163/1632_addendum_a_nc_melody_diag.py; prereg variant A kept on record.
    addA = OUT / "addendum_a_nc_melody_diag.json"
    if addA.exists():
        dA = json.load(open(addA))
        ncB = {k: dA[f"{k}|B"]["fpr"] for k in ("VOLP_SYL", "VOLP_WORD")}
        nc_ok = all(v <= 0.05 for v in list(ctl["NC_SHUF_TOKEN"].values()) + list(ncB.values()))
        gates["arm1_prereg_variantA"] = gates["arm1"]
        gates["NC_SHUF_MELODY_B"] = ncB
        gates["arm1"] = all([ctl["PC_VOLPIANO_REPEAT"]["pass"], nc_ok, ctl["PC_LAG2"]["pass"], ctl["NC_LAG2"]["pass"],
                             ctl["PC_KNOWN_FAR"]["pass"], ctl["NC_FALSE_CLOSE"]["pass"], ctl["PC_D_CLOSE"]["pass"],
                             ctl["PC_AXIS"]["pass"]])
    if not (gates["arm1"] or gates["arm2_k15"] or gates["arm2_k16"]):
        log("ALL GATES FAILED: refusing to evaluate Voynich")
        return
    blocks, meta = setup("eval")
    rows = json.load(open(WORK / "blocks_full.json"))
    by = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["name"], r["b"])):
        by[r["name"]].append(r)
    er, el = L107.half("eval")
    eval_bat = L107.battery(er, el)
    diff = {m: abs(eval_bat[m] - G["TARGET_PUB"][m]) for m in L107.METRICS
            if isinstance(eval_bat.get(m), float) and isinstance(G["TARGET_PUB"].get(m), float)}
    voy = {"h2": eval_bat["h2"], "wo_res1": eval_bat["wo_res1"], "wo_res2": eval_bat["wo_res2"], "nwce_pp": eval_bat["nwce_pp"],
           "m3b": m3b(er, 1630000), "lag": lag_profile(er, 1630007)}
    voy.update(slot_balance([t["u"] for t in er], 163))
    qo = np.array([bool(t["u"]) and t["u"][0] == "qo" for t in er])
    log("Voynich EVAL", {k: voy[k] for k in ("h2", "wo_res1", "slot_balance")}, "m3b", voy["m3b"]["ratio"], "z_lag2", voy["lag"]["z_lag2"])
    sp = run_pool(job_split_axes, SPLIT_SEEDS, workers, "Voynich split sd")
    sd_v = {"m3b_ratio": float(np.std([r["m3b_ratio"] for r in sp], ddof=1)),
            "z_lag2": float(np.std([r["z_lag2"] for r in sp], ddof=1)),
            "slot_balance": float(np.nanstd([r["slot_balance"] for r in sp], ddof=1)),
            "h2": G["SD_HALF"]["h2"], "wo_res1": G["SD_HALF"]["wo_res1"]}
    vval = {"m3b_ratio": voy["m3b"]["ratio"], "z_lag2": voy["lag"]["z_lag2"], "slot_balance": voy["slot_balance"],
            "h2": voy["h2"], "wo_res1": voy["wo_res1"]}

    # per-corpus summaries
    summ = {}
    for nm in CORPORA:
        rs = by[nm]
        evs = [R119.eval_against_target(r["battery"], eval_bat, G["SD_HALF"]) for r in rs]
        ds = [e["D"] for e in evs]
        ax = {}
        for a in ("m3b_ratio", "z_lag2", "slot_balance", "h2", "wo_res1"):
            x = np.array([axis_of(r, a) for r in rs], float)
            m, s = float(np.nanmean(x)), float(np.nanstd(x, ddof=1))
            pooled = math.sqrt(s ** 2 + sd_v[a] ** 2)
            z = (m - vval[a]) / pooled if pooled > 0 else float("nan")
            ax[a] = {"mean": m, "sd": s, "voynich": vval[a], "sd_voynich": sd_v[a], "z": z,
                     "p": 2 * norm_sf(abs(z)) if z == z else 1.0}
        summ[nm] = {"D_mean": float(np.mean(ds)), "D_sd": float(np.std(ds, ddof=1)), "D_min": float(np.min(ds)),
                    "D_max": float(np.max(ds)),
                    "n_constraints_met_mean": float(np.mean([e["n_constraints_met"] for e in evs])),
                    "C10plus_met_share": float(np.mean([e["constraints_met"]["C10+"] for e in evs])),
                    "axes": ax, "m3b_detect_share": float(np.mean([r["m3b"]["detect"] for r in rs])),
                    "z_lag1_mean": float(np.mean([r["lag"]["z_lag1"] for r in rs])),
                    "alt_index_mean": float(np.mean([r["lag"]["alt_index"] for r in rs])),
                    "wo_res2_mean": float(np.mean([r["battery"]["wo_res2"] for r in rs])),
                    "nearest_lang_mode": collections.Counter(r["nearest_lang"] for r in rs).most_common(1)[0][0],
                    "key_metrics_mean": {k: float(np.nanmean([r["battery"].get(k, float("nan")) for r in rs]))
                                         for k in ("F1", "h2", "wl", "ttr", "nwce_pp", "wo_res1", "D_lang", "closure")}}

    res = {"round": 163, "phase": "eval", "gates": gates, "eval_bat_vs_published_maxdiff": max(diff.values()) if diff else None,
           "voynich_eval": voy, "voynich_sd": sd_v, "voynich_split_axes": sp,
           "voynich_qo_lag_descriptive": None, "corpora": summ}

    # ---------------- Arm 1
    a1 = {"gate": gates["arm1"]}
    tests = [(rep, a) for rep in ARM1 for a in CORE_AXES]
    ph = holm([summ[rep]["axes"][a]["p"] for rep, a in tests])
    div = collections.defaultdict(dict)
    for (rep, a), p in zip(tests, ph):
        z = summ[rep]["axes"][a]["z"]
        div[rep][a] = {"z": z, "p_holm": p, "divergent": bool(abs(z) > 3 and p < ALPHA), "matches": bool(abs(z) <= 3)}
    dts = [d_test([R119.eval_against_target(r["battery"], eval_bat, G["SD_HALF"])["D"] for r in by[rep]], 6.0, "greater")
           for rep in ARM1]
    for d, p in zip(dts, holm([d["p"] for d in dts])):
        d["p_holm"] = p
    per = {}
    for rep, d in zip(ARM1, dts):
        n_div = sum(div[rep][a]["divergent"] for a in CORE_AXES)
        rep_ok = summ[rep]["axes"]["m3b_ratio"]["z"]
        compat = bool(summ[rep]["D_mean"] < 5.5 and abs(rep_ok) <= 3 and abs(summ[rep]["axes"]["slot_balance"]["z"]) <= 3
                      and abs(summ[rep]["axes"]["h2"]["z"]) <= 3)
        per[rep] = {"D_test_gt_6": d, "core_axes": div[rep], "n_core_divergent": n_div,
                    "repetition_axis_z": rep_ok, "falsify_leg": bool(d["p_holm"] < ALPHA and d["mean"] > 6.0 and n_div >= 2),
                    "compatible_leg": compat}
    a1["per_rep"] = per
    if not gates["arm1"]:
        a1["verdict"] = "INSTRUMENT_BLIND"
    elif any(v["compatible_leg"] for v in per.values()):
        a1["verdict"] = "CHANT_MUSIC_COMPATIBLE"
    elif all(v["falsify_leg"] for v in per.values()):
        a1["verdict"] = "CHANT_MUSIC_FALSIFIED"
    else:
        a1["verdict"] = "CHANT_MUSIC_UNRESOLVED"
    res["arm1"] = a1
    log("ARM 1", a1["verdict"], {k: (round(summ[k]["D_mean"], 3), v["n_core_divergent"]) for k, v in per.items()})

    # ---------------- Arm 2 K15
    a2 = {"gate_k15": gates["arm2_k15"], "gate_k16": gates["arm2_k16"]}
    dsets = {nm: [R119.eval_against_target(r["battery"], eval_bat, G["SD_HALF"])["D"] for r in by[nm]] for nm in ARM2}
    sep = [d_test(dsets[nm], 6.5, "greater") for nm in ARM2]
    clo = [d_test(dsets[nm], 5.5, "less") for nm in ARM2]
    for lst in (sep, clo):
        for d, p in zip(lst, holm([d["p"] for d in lst])):
            d["p_holm"] = p
    k15 = {nm: {"separated": s, "closes": c, "is_separated": bool(s["p_holm"] < ALPHA and s["mean"] > 6.5),
                "is_closing": bool(c["p_holm"] < ALPHA and c["mean"] < 5.5)} for nm, s, c in zip(ARM2, sep, clo)}
    a2["k15"] = k15
    a2["D_ranking_all"] = sorted([(nm, round(summ[nm]["D_mean"], 4)) for nm in CORPORA], key=lambda x: x[1])

    # ---------------- Arm 2 K16 (Voynich page blocks)
    jobs = []
    # Addendum A: if the K16 leg is INSTRUMENT_BLIND, Voynich K16 values are descriptive only -> 10 blocks per tier
    n_voy = N_BLOCKS if gates["arm2_k16"] else 10
    a2_note = None if gates["arm2_k16"] else "K16 gate failed: Voynich K16 blocks descriptive, 10 per tier (Addendum A)"
    for gi, g in enumerate(["VOY_3k", "VOY_2k"]):
        for b in range(n_voy):
            jobs.append((g, b, 165000 + 1000 * gi + b, "pages", False))
    vk = run_pool(job_k16, jobs, workers, "K16 Voynich")
    jdump(vk, WORK / "k16_voynich.json")
    kr = json.load(open(WORK / "k16_controls.json"))
    kg = collections.defaultdict(list)
    for r in sorted(kr + vk, key=lambda r: (r["group"], r["b"])):
        kg[r["group"]].append(r)
    cells = ctl["PC_CODESWITCH"]["cells"]
    vcells = []
    for c in cells:
        vg = "VOY_3k" if c["tier"].endswith("3k") else "VOY_2k"
        vv = np.array([r[c["metric"]] for r in kg[vg]])
        cs = np.array([r[c["metric"]] for r in kg[c["tier"]]])
        mo = np.array([r[c["metric"]] for r in kg["MONO_3k" if c["tier"].endswith("3k") else "MONO_2k"]])
        vcells.append({"tier": c["tier"], "metric": c["metric"], "certified": c["certified"],
                       "voy_mean": float(vv.mean()), "voy_sd": float(vv.std(ddof=1)), "cs_mean": float(cs.mean()),
                       "mono_mean": float(mo.mean()),
                       "p_voy_lt_cs": float(mannwhitneyu(vv, cs, alternative="less").pvalue),
                       "p_voy_lt_mono": float(mannwhitneyu(vv, mo, alternative="less").pvalue),
                       "voy_share_gt_mono_q95": float(np.mean(vv > c["mono_q95"]))})
    certv = [v for v in vcells if v["certified"]]
    for v, p in zip(certv, holm([v["p_voy_lt_cs"] for v in certv])):
        v["p_holm"] = p
    k16_rep = bool(gates["arm2_k16"] and certv and all(v["p_holm"] < ALPHA for v in certv))
    a2["k16"] = {"cells": vcells, "replicates": k16_rep, "voynich_blocks": vk, "note": a2_note}
    a2["nahuatl"] = "DEFERRED"
    all_sep = all(v["is_separated"] for v in k15.values())
    if not gates["arm2_k15"]:
        a2["verdict"] = "INSTRUMENT_BLIND"
    elif any(v["is_closing"] for v in k15.values()):
        a2["verdict"] = "K15_K16_REOPENED"
    elif all_sep and k16_rep:
        a2["verdict"] = "K15_K16_HOLD_NAHUATL_DEFERRED"
    elif all_sep and not gates["arm2_k16"]:
        a2["verdict"] = "K15_HOLD_K16_BLIND"
    else:
        a2["verdict"] = "K15_K16_PARTIAL"
    res["arm2"] = a2
    log("ARM 2", a2["verdict"], {nm: round(v["separated"]["mean"], 3) for nm, v in k15.items()})

    # descriptive: R156 qo-marker lag profile on Voynich EVAL (indicator autocorrelation, within-page null)
    pg = {}
    pidx = np.array([pg.setdefault(t["pg"], len(pg)) for t in er])
    m = qo

    def cnt(mm):
        return np.array([float(np.sum(mm[k:] & mm[:-k] & (pidx[k:] == pidx[:-k]))) for k in LAGS])
    rng = np.random.default_rng(156)
    nul = []
    for _ in range(200):
        perm = np.lexsort((rng.random(len(m)), pidx))
        nul.append(cnt(m[perm]))
    nul = np.array(nul)
    zq = (cnt(m) - nul.mean(0)) / nul.std(0, ddof=1)
    res["voynich_qo_lag_descriptive"] = {"lags": LAGS, "z": [round(float(x), 3) for x in zq]}
    res["elapsed_sec"] = round(time.time() - t0, 1)
    jdump(res, OUT / "eval_163.json")
    log("done ->", OUT / "eval_163.json")


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "controls"
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 14
    controls(workers) if phase == "controls" else evaluate(workers)
