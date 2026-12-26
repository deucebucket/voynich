#!/usr/bin/env python3
"""Round 164 (Proposal W, Wave 5i): pre-1450 genre-signature benchmark battery (#112, #115, #173; diary DEFERRED).

Prereg: scripts164/PREREG164_PROPOSAL_W_GENRE_SIGNATURE_BATTERY.md (merged before any Voynich number).

Usage:
    python3 scripts164/1641_proposal_w.py controls [workers]   -> results164/controls_164.json (no Voynich values)
    python3 scripts164/1641_proposal_w.py eval [workers]       -> results164/eval_164.json (refuses if gates fail)

Instruments imported, not reimplemented: lib107.battery / R119.eval_against_target (R107_v2 D), round-163
slot_balance (144_controls.eval_positional_semantics + round-148 rule), lib10.H2.  The S-block signature metrics
(ELEN / OPEN / DRIFT) are defined in the prereg and implemented here.  No meanings are assigned.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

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
for sub in ("scripts164", "scripts163", "scripts13", "scripts50", "scripts144", "scripts119", "scripts107", "scripts10"):
    sys.path.insert(0, str(BASE / sub))

import common164 as C  # noqa: E402
import lib107 as L107  # noqa: E402
import lib10 as L10  # noqa: E402
R119 = importlib.import_module("1191_r107v2_wave3_ac")
R163 = importlib.import_module("1631_proposal_v")

OUT = BASE / "results164"
WORK = OUT / "work"
WORK.mkdir(parents=True, exist_ok=True)
SPLIT_SEED = 11901
N_BLOCKS = 30
N_NULL = 30
ALPHA = 0.01
S_MIN_TOK, S_MIN_ENT = 2000, 8
N_PERM = 1000

GENRE_TEXTS = ["FORME_OF_CURY", "MASTER_OF_GAME", "CENNINI", "MANDEVILLE", "MILIONE", "HILDEGARD_CC"]
REFS = ["latin_bede", "italian_dante"]
R107_TEXTS = GENRE_TEXTS + REFS
CLASSES = ["INSTRUCTION", "TRAVEL", "WOMENS_MED", "GENERIC"]
GENRES = ["INSTRUCTION", "TRAVEL", "WOMENS_MED"]
FULL = ["elen_logmean", "elen_cv", "open_rep", "open_z", "drift_ratio", "drift_z", "h2", "wl", "ttr"]
STRUCT = FULL[:6]
G = {}

holm, norm_sf, d_test, jdump, log, run_pool = R163.holm, R163.norm_sf, R163.d_test, R163.jdump, R163.log, R163.run_pool


# =============================================================================
# S-blocks and signature metrics
# =============================================================================
def s_blocks(entries):
    """Non-overlapping runs of whole consecutive entries, closed at >= 2000 tokens and >= 8 entries."""
    out, cur, n = [], [], 0
    for e in entries:
        cur.append(e)
        n += len(e)
        if n >= S_MIN_TOK and len(cur) >= S_MIN_ENT:
            out.append(cur)
            cur, n = [], 0
    return out


def _open_rep(firsts):
    c = collections.Counter(firsts)
    return sum(1 for f in firsts if c[f] > 1) / len(firsts)


def _adj_jac(sets, order):
    v = []
    for a, b in zip(order[:-1], order[1:]):
        u = len(sets[a] | sets[b])
        v.append(len(sets[a] & sets[b]) / u if u else 0.0)
    return float(np.mean(v))


def _all_jac(sets):
    v = []
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            u = len(sets[i] | sets[j])
            v.append(len(sets[i] & sets[j]) / u if u else 0.0)
    return float(np.mean(v))


def zr(real, vals):
    vals = np.asarray(vals, float)
    m, s = float(vals.mean()), float(vals.std(ddof=1))
    return {"real": real, "null_mean": m, "null_sd": s, "z": (real - m) / s if s > 1e-12 else 0.0,
            "ratio": real / m if m > 1e-12 else None}


def s_metrics(block, seed):
    """block: list of entries (list of words, each a list of units)."""
    ents = [["".join(w) for w in e] for e in block]
    lens = np.array([len(e) for e in ents], float)
    rng = random.Random(seed)
    # OPEN
    real_open = _open_rep([e[0] for e in ents])
    toks = [w for e in ents for w in e]
    nul = []
    for _ in range(N_NULL):
        sh = toks[:]
        rng.shuffle(sh)
        k, fr = 0, []
        for L in lens.astype(int):
            fr.append(sh[k])
            k += L
        nul.append(_open_rep(fr))
    op = zr(real_open, nul)
    # DRIFT
    sets = [set(e) for e in ents]
    order = list(range(len(sets)))
    adj = _adj_jac(sets, order)
    allj = _all_jac(sets)
    nd = []
    for _ in range(N_NULL):
        o = order[:]
        rng.shuffle(o)
        nd.append(_adj_jac(sets, o))
    dz = zr(adj, nd)
    flat = [{"u": list(w), "w": "".join(w)} for e in block for w in e]
    return {"n_entries": len(ents), "n_tokens": int(lens.sum()),
            "elen_logmean": float(np.mean(np.log2(lens))), "elen_cv": float(lens.std() / lens.mean()),
            "open_rep": real_open, "open_z": op["z"], "open_null_mean": op["null_mean"], "open_ratio": op["ratio"],
            "drift_ratio": adj / allj if allj > 0 else float("nan"), "drift_z": dz["z"], "drift_adj": adj,
            "h2": L10.H2(flat), "wl": L10.mean_word_length(flat), "ttr": L10.type_token_ratio(flat[:2000])}


def job_s(args):
    tag, i, seed, block = args
    out = s_metrics(block, seed)
    out.update({"tag": tag, "i": i, "seed": seed})
    return out


# =============================================================================
# R107 blocks
# =============================================================================
def job_r107(args):
    name, b, seed, words = args
    t0 = time.time()
    run = L107.lay_text(G["ER"], [list(w) for w in words])
    bat = L107.battery(run, [])
    out = {"name": name, "b": b, "seed": seed, "battery": {k: v for k, v in bat.items() if k != "nearest_lang"},
           "nearest_lang": bat.get("nearest_lang")}
    out.update(R163.slot_balance(words, seed))
    out["sec"] = round(time.time() - t0, 1)
    return out


def r107_streams():
    st = {nm: C.stream(C.cached(nm)) for nm in GENRE_TEXTS}
    for nm in REFS:
        st[nm] = ["".join(u) for u in L107.bede_words(nm)]
    return st


def setup():
    side, _, _ = R119.build_equal_token_bifolium_split(seed=SPLIT_SEED)
    R119.install_split(side)
    er, _ = L107.half("eval")
    G["ER"] = er
    R163.G["ER"] = er
    r119 = json.load(open(BASE / "results119/r107v2_wave3_ac.json"))
    G["SD_HALF"] = r119["split_design"]["sd_half"]
    G["TARGET_PUB"] = r119["voynich_eval_target"]
    L107.voynich(); L107.labels_all()


# =============================================================================
# classifier
# =============================================================================
def nc_cv_acc(X, y, folds):
    pred = np.empty(len(y), dtype=y.dtype)
    for f in range(folds.max() + 1):
        tr, te = folds != f, folds == f
        mu, sd = X[tr].mean(0), X[tr].std(0)
        sd[sd < 1e-12] = 1.0
        Z = (X - mu) / sd
        cls = np.unique(y[tr])
        cent = np.array([Z[tr][y[tr] == c].mean(0) for c in cls])
        d = ((Z[te][:, None, :] - cent[None]) ** 2).sum(-1)
        pred[te] = cls[d.argmin(1)]
    return float(np.mean(pred == y)), pred


def strat_folds(y, k, seed):
    rng = np.random.default_rng(seed)
    f = np.empty(len(y), int)
    for c in np.unique(y):
        ix = np.where(y == c)[0]
        rng.shuffle(ix)
        f[ix] = np.arange(len(ix)) % k
    return f


def sep_test(rows, labels, feats, seed):
    X = np.array([[r[f] for f in feats] for r in rows], float)
    X = np.nan_to_num(X)
    y = np.array(labels)
    folds = strat_folds(y, 5, seed)
    acc, pred = nc_cv_acc(X, y, folds)
    rng = np.random.default_rng(seed + 1)
    ge = 0
    for _ in range(N_PERM):
        yp = rng.permutation(y)
        a, _ = nc_cv_acc(X, yp, strat_folds(yp, 5, seed))
        ge += a >= acc
    conf = collections.Counter(zip(y.tolist(), pred.tolist()))
    return {"acc": acc, "p": (1 + ge) / (N_PERM + 1), "n": len(y), "classes": sorted(set(labels)),
            "confusion": {f"{a}->{b}": n for (a, b), n in sorted(conf.items())}}


def separation(cls_rows, feats, seed):
    tests = {}
    allr = [(r, c) for c in CLASSES for r in cls_rows[c]]
    tests["T_ALL"] = sep_test([r for r, _ in allr], [c for _, c in allr], feats, seed)
    gr = [(r, c) for c in GENRES for r in cls_rows[c]]
    tests["T_GENRES"] = sep_test([r for r, _ in gr], [c for _, c in gr], feats, seed + 10)
    for k, g in enumerate(GENRES):
        pr = [(r, c) for c in (g, "GENERIC") for r in cls_rows[c]]
        tests[f"T_{g}_vs_GENERIC"] = sep_test([r for r, _ in pr], [c for _, c in pr], feats, seed + 20 + k)
    names = list(tests)
    for n, ph in zip(names, holm([tests[n]["p"] for n in names])):
        tests[n]["p_holm"] = ph
        tests[n]["pass"] = bool(tests[n]["acc"] >= 0.80 and ph < ALPHA)
    return {"tests": tests, "pass": all(t["pass"] for t in tests.values())}


def loto(text_rows, feats):
    """Leave-one-text-out for multi-text genres: train on all other texts' S-blocks (4 classes)."""
    out = {}
    for g in ("INSTRUCTION", "TRAVEL"):
        for t in C.GENRES[g]:
            tr = [(r, C.TEXT_GENRE[n]) for n, rs in text_rows.items() if n != t for r in rs]
            te = text_rows[t]
            X = np.nan_to_num(np.array([[r[f] for f in feats] for r, _ in tr], float))
            y = np.array([c for _, c in tr])
            mu, sd = X.mean(0), X.std(0)
            sd[sd < 1e-12] = 1
            cls = np.unique(y)
            cent = np.array([((X - mu) / sd)[y == c].mean(0) for c in cls])
            Xt = (np.nan_to_num(np.array([[r[f] for f in feats] for r in te], float)) - mu) / sd
            pred = cls[((Xt[:, None, :] - cent[None]) ** 2).sum(-1).argmin(1)]
            out[t] = {"genre": g, "n_blocks": len(te), "own_genre_share": float(np.mean(pred == g)),
                      "assigned": dict(collections.Counter(pred.tolist()))}
    return out


# =============================================================================
# CONTROLS
# =============================================================================
def text_sblocks():
    tb = {}
    for nm in GENRE_TEXTS + C.GENRES["GENERIC"]:
        tb[nm] = s_blocks(C.cached(nm)["entries"])
    return tb


def class_sample(tb, cls, seed):
    texts = C.GENRES[cls]
    rng = random.Random(seed)
    pools = {t: list(range(len(tb[t]))) for t in texts}
    for t in texts:
        rng.shuffle(pools[t])
    order = texts[:]
    rng.shuffle(order)
    out = []
    while len(out) < N_BLOCKS and any(pools.values()):
        for t in order:
            if pools[t] and len(out) < N_BLOCKS:
                out.append((t, pools[t].pop()))
    return out


def controls(workers):
    t0 = time.time()
    setup()
    res = {"round": 164, "phase": "controls"}
    tb = text_sblocks()
    meta = {}
    for nm in GENRE_TEXTS + C.GENRES["GENERIC"]:
        d = C.cached(nm)
        meta[nm] = {"genre": d["genre"], "lang": d["lang"], "n_entries": len(d["entries"]),
                    "n_tokens": sum(len(e) for e in d["entries"]), "n_sblocks": len(tb[nm]),
                    "median_entry_len": float(np.median([len(e) for e in d["entries"]]))}
    res["corpus_meta"] = meta
    log("corpora", meta)

    # ---- S-blocks of every text (all non-overlapping blocks)
    jobs = [(nm, i, 164000 + 1000 * k + i, b) for k, nm in enumerate(tb) for i, b in enumerate(tb[nm])]
    srows = run_pool(job_s, jobs, workers, "S-blocks")
    text_rows = collections.defaultdict(list)
    for r in sorted(srows, key=lambda r: (r["tag"], r["i"])):
        text_rows[r["tag"]].append(r)
    jdump(dict(text_rows), WORK / "sblocks_texts.json")

    cls_rows, cls_members = {}, {}
    for ci, c in enumerate(CLASSES):
        sm = class_sample(tb, c, 164000 + ci)
        cls_members[c] = sm
        cls_rows[c] = [text_rows[t][i] for t, i in sm]
    res["class_samples"] = {c: {"n": len(v), "by_text": dict(collections.Counter(t for t, _ in v))}
                            for c, v in cls_members.items()}

    # ---- PC-GENRE-SEPARATION (FULL, gating) + STRUCT-only and LOTO (reported)
    res["PC_GENRE_SEPARATION"] = separation(cls_rows, FULL, 164500)
    log("PC-GENRE-SEPARATION", {k: (round(v["acc"], 3), v["p_holm"]) for k, v in res["PC_GENRE_SEPARATION"]["tests"].items()})
    res["DIAG_STRUCT_SEPARATION"] = separation(cls_rows, STRUCT, 164600)
    log("STRUCT-only", {k: (round(v["acc"], 3), v["p_holm"]) for k, v in res["DIAG_STRUCT_SEPARATION"]["tests"].items()})
    tr_noG = {k: v for k, v in text_rows.items()}
    res["DIAG_LOTO"] = {"FULL": loto(tr_noG, FULL), "STRUCT": loto(tr_noG, STRUCT)}
    res["DIAG_SIGNATURE_PRESENCE"] = {
        nm: {"n_blocks": len(rs), "open_z_ge3": float(np.mean([r["open_z"] >= 3 for r in rs])),
             "drift_z_ge3": float(np.mean([r["drift_z"] >= 3 for r in rs])),
             "means": {f: float(np.nanmean([r[f] for r in rs])) for f in FULL},
             "sds": {f: float(np.nanstd([r[f] for r in rs], ddof=1)) for f in FULL}}
        for nm, rs in text_rows.items()}

    # ---- NC-TOKSHUF / NC-CHAPSHUF / PC-PLANT-OPEN / PC-PLANT-DRIFT
    jobs = []
    for ci, c in enumerate(CLASSES):
        texts = C.GENRES[c]
        for s in range(N_BLOCKS):
            t = texts[s % len(texts)]
            ents = C.cached(t)["entries"]
            rng = random.Random(164700 + 100 * ci + s)
            toks = [w for e in ents for w in e]
            rng.shuffle(toks)
            k, re_ = 0, []
            for e in ents:
                re_.append(toks[k:k + len(e)])
                k += len(e)
            bl = s_blocks(re_)
            jobs.append((f"TOK:{c}", s, 164700 + 100 * ci + s, bl[rng.randrange(len(bl))]))
            ent2 = ents[:]
            rng.shuffle(ent2)
            bl = s_blocks(ent2)
            jobs.append((f"CHAP:{c}", s, 164750 + 100 * ci + s, bl[rng.randrange(len(bl))]))
    # planted
    gen = [(t, i) for t, i in cls_members["GENERIC"]]
    for s, (t, i) in enumerate(gen[:N_BLOCKS]):
        rng = random.Random(164900 + s)
        bl = [[list(w) for w in e] for e in tb[t][i]]
        for e in bl:
            if rng.random() < 0.4:
                e[0] = ["x", "a"]
        jobs.append(("PLANT_OPEN", s, 164900 + s, bl))
    for s in range(N_BLOCKS):
        t = C.GENRES["GENERIC"][s % 2]
        rng = random.Random(164950 + s)
        ents = C.cached(t)["entries"][:]
        rng.shuffle(ents)
        bl = s_blocks(ents)
        b = [[list(w) for w in e] for e in bl[rng.randrange(len(bl))]]
        for j in range(1, len(b)):
            n = max(3, int(0.3 * len(b[j])))
            for pos in rng.sample(range(len(b[j])), min(n, len(b[j]))):
                b[j][pos] = list(rng.choice(b[j - 1]))
        jobs.append(("PLANT_DRIFT", s, 164950 + s, b))
    nc = run_pool(job_s, jobs, workers, "NC/PC S-blocks")
    g = collections.defaultdict(list)
    for r in nc:
        g[r["tag"]].append(r)
    res["NC_TOKSHUF"] = {c: {"fpr_open": float(np.mean([r["open_z"] >= 3 for r in g[f"TOK:{c}"]])),
                             "open_z_mean": float(np.mean([r["open_z"] for r in g[f"TOK:{c}"]])),
                             "fpr_drift_reported": float(np.mean([r["drift_z"] >= 3 for r in g[f"TOK:{c}"]]))}
                         for c in CLASSES}
    res["NC_CHAPSHUF"] = {c: {"fpr_drift": float(np.mean([r["drift_z"] >= 3 for r in g[f"CHAP:{c}"]])),
                              "drift_z_mean": float(np.mean([r["drift_z"] for r in g[f"CHAP:{c}"]]))}
                          for c in CLASSES}
    res["NC_SHUF_pass"] = all(v["fpr_open"] <= 0.05 for v in res["NC_TOKSHUF"].values()) and \
        all(v["fpr_drift"] <= 0.05 for v in res["NC_CHAPSHUF"].values())
    po = [r["open_z"] for r in g["PLANT_OPEN"]]
    pdz = [r["drift_z"] for r in g["PLANT_DRIFT"]]
    res["PC_PLANT_OPEN"] = {"power": float(np.mean(np.array(po) >= 3)), "z_mean": float(np.mean(po)),
                            "pass": bool(np.mean(np.array(po) >= 3) >= 0.80)}
    res["PC_PLANT_DRIFT"] = {"power": float(np.mean(np.array(pdz) >= 3)), "z_mean": float(np.mean(pdz)),
                             "pass": bool(np.mean(np.array(pdz) >= 3) >= 0.80)}
    log("NC", res["NC_TOKSHUF"], res["NC_CHAPSHUF"], "PLANT", res["PC_PLANT_OPEN"], res["PC_PLANT_DRIFT"])

    # ---- R107 blocks (all texts) -> PC-KNOWN-FAR / NC-FALSE-CLOSE / PC-AXIS
    cache = WORK / "r107_blocks.json"
    if cache.exists():
        rows = json.load(open(cache))
    else:
        st = r107_streams()
        n = len(G["ER"])
        jobs = []
        for ti, nm in enumerate(R107_TEXTS):
            for b in range(N_BLOCKS):
                seed = 164100 + 100 * ti + b
                rng = np.random.default_rng(seed)
                off = int(rng.integers(0, max(1, len(st[nm]) - n)))
                jobs.append((nm, b, seed, [st[nm][(off + k) % len(st[nm])] for k in range(n)]))
        del st
        rows = run_pool(job_r107, jobs, workers, "R107 blocks")
        jdump(rows, cache)
    by = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["name"], r["b"])):
        by[r["name"]].append(r)
    res["r107_tokens_per_text"] = {nm: len(C.stream(C.cached(nm))) for nm in GENRE_TEXTS}
    kf = {}
    for k in REFS:
        ds = [R119.eval_against_target(r["battery"], G["TARGET_PUB"], G["SD_HALF"])["D"] for r in by[k]]
        kf[k] = {"D_mean": float(np.mean(ds)), "D_sd": float(np.std(ds, ddof=1)),
                 "share_gt_6.5": float(np.mean(np.array(ds) > 6.5)), "share_lt_5.5": float(np.mean(np.array(ds) < 5.5))}
    res["PC_KNOWN_FAR"] = {"per_ref": kf, "pass": all(v["share_gt_6.5"] >= 0.90 for v in kf.values())}
    res["NC_FALSE_CLOSE"] = {"pass": all(v["share_lt_5.5"] <= 0.05 for v in kf.values())}
    hb = np.array([r["battery"]["h2"] for r in by["latin_bede"]])
    sb = np.array([r["slot_balance"] for r in by["latin_bede"]], float)
    zh = (hb.mean() - G["TARGET_PUB"]["h2"]) / hb.std(ddof=1)
    zs = (np.nanmean(sb) - 0.930) / max(np.nanstd(sb, ddof=1), 1e-9)
    res["PC_AXIS"] = {"z_h2": float(zh), "z_slot_balance": float(zs), "pass": bool(abs(zh) > 3 and abs(zs) > 3)}
    c163 = json.load(open(BASE / "results163/controls_163.json"))["PC_D_CLOSE"]
    res["PC_D_CLOSE_inherited_r163"] = {"D_mean": c163["D_mean"], "share_lt_5.5": c163["share_lt_5.5"], "pass": c163["pass"]}
    log("PC-KNOWN-FAR", kf, "PC-AXIS", res["PC_AXIS"])

    gates = {"PC_GENRE_SEPARATION": res["PC_GENRE_SEPARATION"]["pass"], "NC_SHUF": res["NC_SHUF_pass"],
             "PC_PLANT_OPEN": res["PC_PLANT_OPEN"]["pass"], "PC_PLANT_DRIFT": res["PC_PLANT_DRIFT"]["pass"],
             "PC_KNOWN_FAR": res["PC_KNOWN_FAR"]["pass"], "NC_FALSE_CLOSE": res["NC_FALSE_CLOSE"]["pass"],
             "PC_D_CLOSE": res["PC_D_CLOSE_inherited_r163"]["pass"], "PC_AXIS": res["PC_AXIS"]["pass"]}
    gates["all"] = all(gates.values())
    res["gates"] = gates
    res["block_timing_sec_mean"] = float(np.mean([r["sec"] for r in rows]))
    res["elapsed_sec"] = round(time.time() - t0, 1)
    jdump(res, OUT / "controls_164.json")
    log("GATES", gates, "->", OUT / "controls_164.json")


# =============================================================================
# EVAL
# =============================================================================
def evaluate(workers):
    t0 = time.time()
    ctl = json.load(open(OUT / "controls_164.json"))
    gates = dict(ctl["gates"])
    blind_prereg = not gates["all"]
    # Addendum A (PREREG164_ADDENDUM_A.md, A2): within-language separation gate, reported alongside the prereg verdict
    addA = OUT / "addendum_a_within_language.json"
    gates_add = dict(gates)
    if addA.exists():
        gates_add["PC_GENRE_SEPARATION"] = json.load(open(addA))["pass"]
        gates_add["all"] = all(v for k, v in gates_add.items() if k != "all")
    blind = not gates_add["all"]
    if blind:
        log("GATES FAILED: refusing to evaluate Voynich (INSTRUMENT_BLIND)", gates_add)
        jdump({"round": 164, "phase": "eval", "status": "REFUSED_GATES_FAILED", "voynich_evaluated": False,
               "gates_prereg": gates, "gates_addendum_a": gates_add,
               "verdicts_prereg": {**{g: "INSTRUMENT_BLIND" for g in GENRES}, "DIARY": "DEFERRED"},
               "verdicts_addendum": {**{g: "INSTRUMENT_BLIND" for g in GENRES}, "DIARY": "DEFERRED"},
               "overall_prereg": "INSTRUMENT_BLIND", "overall_addendum": "INSTRUMENT_BLIND"}, OUT / "eval_164.json")
        return
    setup()
    er, el = L107.half("eval")
    eval_bat = L107.battery(er, el)
    diff = {m: abs(eval_bat[m] - G["TARGET_PUB"][m]) for m in L107.METRICS
            if isinstance(eval_bat.get(m), float) and isinstance(G["TARGET_PUB"].get(m), float)}
    voy_sb = R163.slot_balance([t["u"] for t in er], 164)
    sd163 = json.load(open(BASE / "results163/eval_163.json"))["voynich_sd"]["slot_balance"]
    vval = {"slot_balance": voy_sb["slot_balance"], "h2": eval_bat["h2"], "F1": eval_bat["F1"]}
    vsd = {"slot_balance": sd163, "h2": G["SD_HALF"]["h2"], "F1": G["SD_HALF"]["F1"]}
    # Voynich S-blocks
    vb = s_blocks(C.build_voynich()["entries"])
    vrows = run_pool(job_s, [("VOYNICH", i, 1649000 + i, b) for i, b in enumerate(vb)], workers, "Voynich S-blocks")
    vS = {f: (float(np.nanmean([r[f] for r in vrows])), float(np.nanstd([r[f] for r in vrows], ddof=1)))
          for f in FULL + ["n_entries", "n_tokens"]}
    log("Voynich", vval, {k: tuple(round(x, 3) for x in v) for k, v in vS.items()})

    rows = json.load(open(WORK / "r107_blocks.json"))
    by = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["name"], r["b"])):
        by[r["name"]].append(r)
    trows = json.load(open(WORK / "sblocks_texts.json"))

    def cmp(m, s, v, sv):
        pooled = math.sqrt(s ** 2 + sv ** 2)
        z = (m - v) / pooled if pooled > 0 else float("nan")
        return {"mean": m, "sd": s, "voynich": v, "sd_voynich": sv, "z": z, "p": 2 * norm_sf(abs(z)) if z == z else 1.0}

    per = {}
    for nm in GENRE_TEXTS + REFS:
        rs = by[nm]
        evs = [R119.eval_against_target(r["battery"], eval_bat, G["SD_HALF"]) for r in rs]
        ds = [e["D"] for e in evs]
        ax = {}
        for a in ("slot_balance", "h2", "F1"):
            x = np.array([r["slot_balance"] if a == "slot_balance" else r["battery"][a] for r in rs], float)
            ax[a] = cmp(float(np.nanmean(x)), float(np.nanstd(x, ddof=1)), vval[a], vsd[a])
        sax = {}
        if nm in trows:
            for f in FULL:
                x = np.array([r[f] for r in trows[nm]], float)
                sax[f] = cmp(float(np.nanmean(x)), float(np.nanstd(x, ddof=1)), vS[f][0], vS[f][1])
        per[nm] = {"genre": C.TEXT_GENRE.get(nm, "REF"), "D": ds, "D_mean": float(np.mean(ds)), "D_sd": float(np.std(ds, ddof=1)),
                   "D_min": float(np.min(ds)), "n_constraints_met_mean": float(np.mean([e["n_constraints_met"] for e in evs])),
                   "r107_axes": ax, "s_axes": sax,
                   "key_metrics_mean": {k: float(np.nanmean([r["battery"].get(k, float("nan")) for r in rs]))
                                        for k in ("F1", "h2", "wl", "ttr", "nwce_pp", "wo_res1", "closure")}}
    # Holm families
    sep = [d_test(per[t]["D"], 6.5, "greater") for t in GENRE_TEXTS]
    clo = [d_test(per[t]["D"], 5.5, "less") for t in GENRE_TEXTS]
    for lst in (sep, clo):
        for d, p in zip(lst, holm([d["p"] for d in lst])):
            d["p_holm"] = p
    tests = [(t, a) for t in GENRE_TEXTS for a in ("slot_balance", "h2", "F1")]
    for (t, a), p in zip(tests, holm([per[t]["r107_axes"][a]["p"] for t, a in tests])):
        x = per[t]["r107_axes"][a]
        x["p_holm"] = p
        x["divergent"] = bool(abs(x["z"]) > 3 and p < ALPHA)
        x["matches"] = bool(abs(x["z"]) <= 3)
    for t, s, c in zip(GENRE_TEXTS, sep, clo):
        P = per[t]
        P["D_gt_6.5"], P["D_lt_5.5"] = s, c
        sig = {"drift_ratio": abs(P["s_axes"]["drift_ratio"]["z"]) <= 3, "open_rep": abs(P["s_axes"]["open_rep"]["z"]) <= 3,
               "slot_balance": P["r107_axes"]["slot_balance"]["matches"]}
        P["signature_matches"] = sig
        P["matches"] = bool((c["p_holm"] < ALPHA and c["mean"] < 5.5) or all(sig.values()))
        P["falsified"] = bool(s["p_holm"] < ALPHA and s["mean"] > 6.5 and P["r107_axes"]["slot_balance"]["divergent"]
                              and (P["r107_axes"]["h2"]["divergent"] or P["r107_axes"]["F1"]["divergent"]))
        del P["D"]
    verdicts = {}
    for g in GENRES:
        ts = C.GENRES[g]
        if blind:
            v = "INSTRUMENT_BLIND"
        elif any(per[t]["matches"] for t in ts):
            v = "GENRE_STRUCTURAL_MATCH"
        elif all(per[t]["falsified"] for t in ts):
            v = "GENRE_PROSE_FALSIFIED"
        else:
            v = "GENRE_UNRESOLVED"
        verdicts[g] = v + ("_SINGLE_TEXT" if len(ts) == 1 and v != "INSTRUMENT_BLIND" else "")
    verdicts["DIARY"] = "DEFERRED"
    base = {g: verdicts[g].replace("_SINGLE_TEXT", "") for g in GENRES}
    if blind:
        overall = "INSTRUMENT_BLIND"
    elif any(v == "GENRE_STRUCTURAL_MATCH" for v in base.values()):
        overall = "GENRE_STRUCTURAL_MATCH"
    elif all(v == "GENRE_PROSE_FALSIFIED" for v in base.values()):
        overall = "GENRE_PROSE_FALSIFIED_3_OF_4_DIARY_DEFERRED"
    else:
        overall = "GENRE_MIXED"
    verdicts_prereg = {g: ("INSTRUMENT_BLIND" if blind_prereg else verdicts[g]) for g in GENRES}
    verdicts_prereg["DIARY"] = "DEFERRED"
    res = {"round": 164, "phase": "eval", "gates_prereg": gates, "gates_addendum_a": gates_add,
           "verdicts_prereg": verdicts_prereg, "overall_prereg": "INSTRUMENT_BLIND" if blind_prereg else overall,
           "verdicts_addendum": verdicts, "overall_addendum": overall, "eval_bat_vs_published_maxdiff": max(diff.values()) if diff else None,
           "voynich_eval": {"h2": eval_bat["h2"], "F1": eval_bat["F1"], "wo_res1": eval_bat["wo_res1"], **voy_sb},
           "voynich_sd": vsd, "voynich_sblocks": {"n": len(vrows), "mean_sd": vS, "rows": vrows},
           "texts": per,
           "D_ranking": sorted([(t, round(per[t]["D_mean"], 4)) for t in per], key=lambda x: x[1]),
           "elapsed_sec": round(time.time() - t0, 1)}
    jdump(res, OUT / "eval_164.json")
    log("VERDICTS prereg", verdicts_prereg, res["overall_prereg"], "| addendum", verdicts, overall)
    log("D", res["D_ranking"])


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else "controls"
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    controls(workers) if phase == "controls" else evaluate(workers)
