#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 160b (Proposal Q arm 3): ground-truth calibration of the six R102 instruments, then Voynich only with
the instruments that pass.  Prereg: scripts160b/PREREG160B_R102_INSTRUMENT_CALIBRATION.md.

  python3 scripts160b/1601_r102_calibration.py calibrate   -> results160b/controls_160b.json
  python3 scripts160b/1601_r102_calibration.py voynich     -> results160b/eval_160b.json (passing instruments only)
  python3 scripts160b/1601_r102_calibration.py smoke       -> /tmp smoke run on controls (2 seeds), no results file

CPU only; 14 worker processes, nice 10 (set by the caller).
"""
import collections
import itertools
import json
import math
import multiprocessing as mp
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib160b as B  # noqa: E402
K = B.K
L = K.L

N_SEEDS = 30
WORKERS = 14
FEATS_CTL = ["pf", "pi_word", "li", "lf", "pos", "wlen", "next", "prev"]     # I2 (R102 FEATS_CTL)
FEATS_PC6 = list(B.P102.FEATS_PC)                                          # 6b on controls (R102)
FEATS_6V = list(B.P102.FEATS6)                                             # 6b on Voynich (R102)
FEATS_I2V = list(B.D102.FEATS)                                             # I2 on Voynich (R102)
CTRL_OUT = B.RES / "controls_160b.json"
EVAL_OUT = B.RES / "eval_160b.json"
POWER_MIN, FPR_MAX = 0.80, 0.05


def tseed(text, inst, s):
    return B.SEED + 100000 * B.BENCH.index(text) + 1000 * inst + s


# ================================================================== trial draws
def draw_letter(recs, rng, kind):
    c = B.counts(recs)
    if kind == "positional":
        fin = collections.Counter(r["u"][-1] for r in recs if len(r["u"]) > 1)
        pool = sorted(u for u in c if u != K.RARE and fin[u] >= 100 and c[u] - fin[u] >= 100)
    elif kind == "common":
        pool = sorted(u for u in c if u != K.RARE and c[u] >= 2000)
    else:
        pool = sorted(u for u in c if u != K.RARE and c[u] >= 1000)
    return rng.choice(pool)


def matched_null_pairs(cache, cnt, a_count, b_count, exclude, rng, n=N_SEEDS):
    """n random pairs (u, v) from the text's Delta cache with u within factor f of a_count and v within factor f of
    b_count (f = 2, widened to 4 then 8 when fewer than n distinct pairs exist), excluding units in `exclude`."""
    for f in (2.0, 4.0, 8.0, 1e9):
        cand = []
        for (u, v) in cache:
            if u in exclude or v in exclude:
                continue
            for x, y in ((u, v), (v, u)):
                if a_count / f <= cnt[x] <= a_count * f and b_count / f <= cnt[y] <= b_count * f:
                    cand.append((u, v))
                    break
        cand = sorted(set(cand))
        if len(cand) >= n:
            return rng.sample(cand, n), f
    return cand, None


# ================================================================== job runners
def job_B_cache(text, pair):
    recs, fids = B.text(text)
    if pair is None:
        return dict(job="B_cache", text=text, pair=None, bits=B.code_length_both(recs, fids, None))
    return dict(job="B_cache", text=text, pair=list(pair), bits=B.code_length_both(recs, fids, [tuple(pair)]))


def job_B_pc(text, kind, s):
    recs, _ = B.text(text)
    rng = random.Random(tseed(text, 1, s) + {"free": 0, "positional": 500, "pf": 700}[kind])
    if kind == "free":
        x = draw_letter(recs, rng, "free")
        pr, y = B.plant_free(recs, x, rng.randrange(1 << 30))
    elif kind == "positional":
        x = draw_letter(recs, rng, "positional")
        pr, y = B.plant_positional(recs, x)
    else:
        x = draw_letter(recs, rng, "free")
        pr, y = B.plant_pf(recs, x, rng.randrange(1 << 30))
    fids = K.folds(pr)
    ident = B.code_length_both(pr, fids, None)
    merged = B.code_length_both(pr, fids, [(x, y)])
    c = B.counts(pr)
    return dict(job="B_pc", text=text, kind=kind, seed=s, x=x, n=[c[x], c[y]], ident=ident, merged=merged,
                null_seed=rng.randrange(1 << 30))


def job_A2o_pc(text, s):
    recs, _ = B.text(text)
    rng = random.Random(tseed(text, 2, s))
    a, b = B.freq_matched_pair(recs, rng)
    t = B.B102.token_split(recs, a, b, seed=B.SEED + s)
    ok = t["ari_em"] >= 0.5 and t["ari_km"] >= 0.5
    return dict(job="A2o_pc", text=text, seed=s, pair=[a, b], ari_em=t["ari_em"], ari_km=t["ari_km"],
                call="DISTINCT" if ok else "SAME")


def job_A2o_nc(text, s):
    recs, _ = B.text(text)
    rng = random.Random(tseed(text, 3, s))
    x = draw_letter(recs, rng, "free")
    pr, y = B.plant_free(recs, x, rng.randrange(1 << 30))
    units, D, k, sc, l1, l2 = B.B102.type_level(pr, use_meta=False)
    nn, d = B.B102.nn_of(units, D, y)
    i, j = units.index(x), units.index(y)
    same = nn == x and l1[i] == l1[j] and l2[i] == l2[j]
    return dict(job="A2o_nc", text=text, seed=s, x=x, nearest=nn, js=d, k=int(k), call="SAME" if same else "DISTINCT")


def job_A2r(text, cond, s):
    recs, _ = B.text(text)
    rng = random.Random(tseed(text, 4, s) + {"pc": 0, "nc": 300, "nc_pos": 600}[cond])
    if cond == "pc":
        a, b = B.freq_matched_pair(recs, rng)
        rr = recs
    elif cond == "nc":
        a = draw_letter(recs, rng, "free")
        rr, b = B.plant_free(recs, a, rng.randrange(1 << 30))
    else:
        a = draw_letter(recs, rng, "positional")
        rr, b = B.plant_positional(recs, a)
    z = B.a2r_test(rr, a, b, use_meta=False, seed=rng.randrange(1 << 30))
    return dict(job="A2r_" + cond, text=text, seed=s, pair=[a, b], js=z["real"], null_mean=z["null_mean"],
                null_sd=z["null_sd"], z=z["z"], ratio=z["ratio"], p_emp=z["p_emp"], call=B.a2r_call(z))


def job_I2(text, cond, s):
    recs, _ = B.text(text)
    rng = random.Random(tseed(text, 5, s) + {"pc": 0, "nc": 300, "nc_pos": 600}[cond])
    c = B.counts(recs)
    if cond == "pc":
        a, b = B.freq_matched_pair(recs, rng)
        inst = B.D102.pair_inst(recs, a, b)
        r2 = random.Random(rng.randrange(1 << 30))
        for x in inst:
            if r2.random() < 0.2:
                x["label"] = b if x["label"] == a else a
        freq = (c[a], c[b])
    else:
        a = draw_letter(recs, rng, "free" if cond == "nc" else "positional")
        inst = K.instances(recs, lambda u, a=a: a if u == a else None, lambda u: "x")
        r2 = random.Random(rng.randrange(1 << 30))
        for x in inst:
            if cond == "nc":
                x["label"] = "1" if r2.random() < 0.5 else "2"
            else:
                x["label"] = "F" if x["f"]["pos"] == "F" else "O"
        b = a + B.SUFFIX
        freq = (c[a], c[a])
    out = B.i2_trial(inst, recs, freq, FEATS_CTL, orig=True, seed=rng.randrange(1 << 30))
    return dict(job="I2_" + cond, text=text, seed=s, pair=[a, b], ig=out["ig"], null_mean=out["null"]["null_mean"],
                null_sd=out["null"]["null_sd"], z=out["null"]["z"], p_emp=out["null"]["p_emp"],
                call_r=out["call_r"], call_orig=out["call_orig"], class_orig=out["class_orig"],
                distinct_p05=out["distinct_p05"], free_p95=out["free_p95"])


def job_6b(text, cond, s):
    recs, _ = B.text(text)
    rng = random.Random(tseed(text, 6, s) + {"pc_pf": 0, "pc_final": 300, "nc": 600}[cond])
    if cond == "pc_pf":
        x = draw_letter(recs, rng, "free")
        pr, y = B.plant_pf(recs, x, rng.randrange(1 << 30))
    elif cond == "pc_final":
        x = draw_letter(recs, rng, "positional")
        pr, y = B.plant_final_modifier(recs, x, rng.randrange(1 << 30))
    else:
        x = draw_letter(recs, rng, "free")
        pr, y = B.plant_free(recs, x, rng.randrange(1 << 30))
    t = B.b6_trial(pr, x, y, FEATS_PC6, n_null=200, seed=rng.randrange(1 << 30))
    out = dict(job="6b_" + cond, text=text, seed=s, x=x, largest=t["largest"], mi=t["mi"], z=t["z"],
               p_emp=t["p_emp"], sig_orig=t["sig_orig"], sig_r=t["sig_r"])
    for v in ("orig", "r"):
        h = t["holm_" + v]
        if cond == "pc_pf":
            ok = t["largest"] == "pf" and h["pf"] < 0.05
        elif cond == "pc_final":
            ok = t["largest"] in ("pos", "next") and h[t["largest"]] < 0.05
        else:
            ok = bool(t["sig_" + v])
        out["call_" + v] = "MODIFIER" if ok else "NONE"
    return out


def job_6c(text, band):
    """All 6c trials of a text for one null band (they share the text's null of random rare/common pairs)."""
    recs, _ = B.text(text)
    pairs, nullv, rest = B.c6_null(recs, 7, band)
    out = dict(job="6c", text=text, band=band, null_pairs=pairs, null_js=nullv, trials=[])
    if len(nullv) < N_SEEDS or len(rest) < N_SEEDS:
        out["not_applicable"] = (f"band {B.BANDS[band]}: {len(pairs) + len(rest)} rare/common pairs, "
                                 f"need >= {2 * N_SEEDS} (30 null + 30 negative-control pairs)")
        return out
    for s in range(N_SEEDS):
        for cond in ("pc_rare", "pc_pf"):
            rng = random.Random(tseed(text, 7, s) + (0 if cond == "pc_rare" else 300))
            x = draw_letter(recs, rng, "common")
            if cond == "pc_rare":
                pr, y = B.plant_rare_subset(recs, x, rng.randint(100, 1000), rng.randrange(1 << 30))
            else:
                pr, y = B.plant_pf(recs, x, rng.randrange(1 << 30))
            t = B.c6_trial(pr, y, x, nullv)
            out["trials"].append(dict(cond=cond, seed=s, pair=[y, x], **t))
    rng = random.Random(tseed(text, 7, 999))
    for s, (a, b) in enumerate(rng.sample(sorted(rest), N_SEEDS)):
        t = B.c6_trial(recs, a, b, nullv)
        out["trials"].append(dict(cond="nc", seed=s, pair=[a, b], **t))
    return out


_RAW = {}


def raw_text(text):
    if text not in _RAW:
        _RAW[text] = K.control(text)
    return _RAW[text]


def job_C_pc(text, s):
    recs = raw_text(text)
    c = K.unit_counts(recs)
    cand = sorted(u for u, v in c.items() if v >= B.S102.COMMON_MIN)
    res = []
    for cp, lst in B.S102.inject(recs, tseed(text, 8, s), 15, 15):
        scs = B.S102.run_instances(cp, [(i, j) for i, j, _ in lst], cand)
        for (i, j, true), sc in zip(lst, scs):
            res.append(dict(true=true, X=sc["X"], LR=sc["LR"], margin=sc["margin"], attested=sc["attested"],
                            call_orig=B.call_orig(sc), call_r=B.call_r(sc)))
    return dict(job="C_pc", text=text, seed=s, inst=res)


def job_C_nc(text):
    recs = raw_text(text)
    c = K.unit_counts(recs)
    letters = sorted(u for u, v in c.items() if v < 200)
    cand = sorted(u for u, v in c.items() if v >= B.S102.COMMON_MIN and u not in letters)
    inst = [(i, j) for i, r in enumerate(recs) for j, u in enumerate(r["u"]) if u in letters]
    scs = B.S102.run_instances(recs, inst, cand) if inst else []
    return dict(job="C_nc", text=text, letters={u: c[u] for u in letters},
                inst=[dict(unit=recs[i]["u"][j], word=recs[i]["w"], X=sc["X"], LR=sc["LR"], margin=sc["margin"],
                           attested=sc["attested"], call_orig=B.call_orig(sc), call_r=B.call_r(sc))
                      for (i, j), sc in zip(inst, scs)])


RUNNERS = dict(B_cache=job_B_cache, B_pc=job_B_pc, A2o_pc=job_A2o_pc, A2o_nc=job_A2o_nc, A2r=job_A2r, I2=job_I2,
               b6=job_6b, c6=job_6c, C_pc=job_C_pc, C_nc=job_C_nc)


def run_one(j):
    t0 = time.time()
    try:
        out = RUNNERS[j[0]](*j[1:])
    except Exception as e:                      # recorded, never silently dropped
        import traceback
        out = dict(job=j[0], args=list(map(str, j[1:])), error=repr(e), tb=traceback.format_exc()[-1500:])
    out["secs"] = round(time.time() - t0, 2)
    return out


def run_pool(jobs, log_every=50):
    out = []
    t0 = time.time()
    with mp.Pool(WORKERS, maxtasksperchild=40) as pool:
        for i, r in enumerate(pool.imap_unordered(run_one, jobs, chunksize=1)):
            out.append(r)
            if i % log_every == 0 or i == len(jobs) - 1:
                print(f"  {i + 1}/{len(jobs)} {(time.time() - t0) / 60:.1f} min", flush=True)
    return out


# ================================================================== calibration
def make_jobs(texts, n):
    jobs = []
    for t in texts:
        recs, _ = B.text(t)
        c = B.counts(recs)
        units = sorted(u for u, v in c.items() if u != K.RARE and v >= K.RARE_MIN)
        jobs.append(("B_cache", t, None))
        jobs += [("B_cache", t, p) for p in itertools.combinations(units, 2)]
        for s in range(n):
            for kind in ("free", "positional", "pf"):
                jobs.append(("B_pc", t, kind, s))
            jobs += [("A2o_pc", t, s), ("A2o_nc", t, s)]
            jobs += [("A2r", t, cnd, s) for cnd in ("pc", "nc", "nc_pos")]
            jobs += [("I2", t, cnd, s) for cnd in ("pc", "nc", "nc_pos")]
            jobs += [("b6", t, cnd, s) for cnd in ("pc_pf", "pc_final", "nc")]
            jobs.append(("C_pc", t, s))
        jobs += [("c6", t, "orig"), ("c6", t, "r")]
        if t in B.BENCH_REAL:
            jobs.append(("C_nc", t))
    # long jobs first
    pri = dict(c6=0, C_nc=1, C_pc=2, A2o_nc=3, b6=4, I2=5, B_pc=6, A2o_pc=7, A2r=8, B_cache=9)
    jobs.sort(key=lambda j: pri[j[0]])
    return jobs


def rate(calls, positive):
    n = len(calls)
    k = sum(1 for c in calls if c == positive)
    if n == 0:
        return dict(n=0, k=0, rate=None, ci95=None)
    z = 1.96
    p = k / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return dict(n=n, k=k, rate=p, ci95=[max(0.0, cen - half), min(1.0, cen + half)])


def per_text(rows, key, positive):
    by = collections.defaultdict(list)
    for r in rows:
        by[r["text"]].append(r[key])
    return {t: rate(v, positive) for t, v in sorted(by.items())}


def summarise(raw, n):
    errs = [r for r in raw if "error" in r]
    S = dict(n_seeds=n, errors=errs[:20], n_errors=len(errs))
    ok = [r for r in raw if "error" not in r]
    J = collections.defaultdict(list)
    for r in ok:
        J[r["job"]].append(r)
    real = lambda rows: [r for r in rows if r["text"] in B.BENCH_REAL]  # noqa: E731
    syn = lambda rows: [r for r in rows if r["text"] in B.BENCH_SYN]  # noqa: E731
    inst = {}

    def gate(name, pcs, ncs, extra_valid, desc):
        """pcs / ncs: dict kind -> (rows, key, positive label) on the 4 real texts; extra_valid: list of
        (label, rows, key, positive, 'power'|'fpr') checks on the Voynich-like synthetic."""
        g = dict(description=desc, pc={}, nc={}, synthetic={}, per_text={})
        okp = True
        for kind, (rows, key, pos) in pcs.items():
            g["pc"][kind] = rate([r[key] for r in rows], pos)
            g["per_text"]["pc:" + kind] = per_text(rows, key, pos)
            okp &= g["pc"][kind]["rate"] is not None and g["pc"][kind]["rate"] >= POWER_MIN
        okn = True
        for kind, (rows, key, pos) in ncs.items():
            g["nc"][kind] = rate([r[key] for r in rows], pos)
            g["per_text"]["nc:" + kind] = per_text(rows, key, pos)
            okn &= g["nc"][kind]["rate"] is not None and g["nc"][kind]["rate"] <= FPR_MAX
        oks = True
        for lab, rows, key, pos, side in extra_valid:
            rt = rate([r[key] for r in rows], pos)
            rt["side"] = side
            g["synthetic"][lab] = rt
            if rt["rate"] is None:
                continue
            oks &= rt["rate"] >= POWER_MIN if side == "power" else rt["rate"] <= FPR_MAX
        g["power_gate"], g["fpr_gate"], g["synthetic_gate"] = bool(okp), bool(okn), bool(oks)
        g["pass"] = bool(okp and okn and oks)
        inst[name] = g
        return g

    # ---- A: shape grouping
    crops = [p for p in ("results95/work/crops", "results102/work/partA_feats.npz", "results102/work/partA_meta.json")
             if (B.BASE / p).exists() or (K.MAIN / p).exists()]
    inst["A_orig"] = {"status": "UNTESTABLE_INSTRUMENT", "pass": False,
                      "reason": "the font-v3 own-ink crops (results95/work/crops/*.pkl) and the R102 part-A feature "
                                "caches (results102/work/partA_*) are git-ignored and absent from this checkout, the "
                                "main checkout and the project backups; without them no planted shape "
                                "benchmark can be built (inputs found: %s)" % (crops or "none")}

    # ---- A2
    gate("A2_orig", {"distinct_pair_token_recovery": (real(J["A2o_pc"]), "call", "DISTINCT")},
         {"free_allograph_type_level": (real(J["A2o_nc"]), "call", "DISTINCT")},
         [("free_allograph_type_level", syn(J["A2o_nc"]), "call", "DISTINCT", "fpr")],
         "R102 A2 rule: planted merge of two distinct letters recovered by both token-level splitters (ARI >= 0.5); "
         "planted free split not (nearest neighbour + same group under both methods) = false DISTINCT")
    g = gate("A2_r", {"distinct_pair": (real(J["A2r_pc"]), "call", "DISTINCT")},
             {"free_allograph": (real(J["A2r_nc"]), "call", "DISTINCT")},
             [("free_allograph", syn(J["A2r_nc"]), "call", "DISTINCT", "fpr")],
             "A2-r repair: behaviour-profile JS distance vs 30 label permutations; DISTINCT iff p_norm < 0.05, "
             "p_emp = 1/31 and ratio >= 2")
    g["reported_positional_allograph"] = rate([r["call"] for r in real(J["A2r_nc_pos"])], "DISTINCT")
    g["null_summary"] = {c: dict(js_mean=float(np.mean([r["js"] for r in real(J[c])])) if real(J[c]) else None,
                                 ratio_mean=float(np.mean([r["ratio"] for r in real(J[c])])) if real(J[c]) else None)
                         for c in ("A2r_pc", "A2r_nc", "A2r_nc_pos")}

    # ---- B (Delta cache -> nulls)
    cache = collections.defaultdict(dict)
    base_bits = {}
    for r in J["B_cache"]:
        if r["pair"] is None:
            base_bits[r["text"]] = r["bits"]
        else:
            cache[r["text"]][tuple(r["pair"])] = r["bits"]
    btr = []
    for t in sorted(cache):
        recs, _ = B.text(t)
        cnt = B.counts(recs)
        bb = base_bits[t]
        dl = {p: (v[0] - bb[0], v[1] - bb[1]) for p, v in cache[t].items()}
        # NC: frequency-matched distinct pairs (>= 200 occurrences) drawn with the I2/A2 rule; null = other pairs
        for s in range(n):
            rng = random.Random(tseed(t, 9, s))
            a, b = B.freq_matched_pair(recs, rng)
            nulls, f = matched_null_pairs(dl, cnt, cnt[a], cnt[b], {a, b}, rng)
            btr.append(dict(text=t, cond="nc", seed=s, pair=[a, b], delta=dl[(a, b)], **_b_calls(dl[(a, b)], nulls, dl, f)))
        for r in J["B_pc"]:
            if r["text"] != t:
                continue
            delta = (r["merged"][0] - r["ident"][0], r["merged"][1] - r["ident"][1])
            rng = random.Random(r["null_seed"])
            nulls, f = matched_null_pairs(dl, cnt, r["n"][0], r["n"][1], {r["x"]}, rng)
            btr.append(dict(text=t, cond="pc_" + r["kind"], seed=r["seed"], pair=[r["x"], r["x"] + B.SUFFIX],
                            delta=delta, **_b_calls(delta, nulls, dl, f)))
    BT = collections.defaultdict(list)
    for r in btr:
        BT[r["cond"]].append(r)
    for var, key in (("B_orig", "call_orig"), ("B_r", "call_r")):
        g = gate(var, {k: (real(BT["pc_" + k]), key, "SAME") for k in ("free", "positional", "pf")},
                 {"distinct_pair": (real(BT["nc"]), key, "SAME")},
                 [("pc_" + k, syn(BT["pc_" + k]), key, "SAME", "power") for k in ("free", "positional", "pf")],
                 "R102 I1 rule (variant add-0.5 back-off): SAME (merge supported) iff Delta <= 0 and z <= -1.645 vs "
                 "30 frequency-matched random merges" if var == "B_orig" else
                 "B-r repair: Witten-Bell interpolated variant model, same decision rule (Delta <= 0 and z <= -1.645)")
        g["reported_distinct_pairs_synthetic"] = rate([r[key] for r in syn(BT["nc"])], "SAME")
        g["delta_summary"] = {c: dict(mean=float(np.mean([r["delta"][0 if var == "B_orig" else 1] for r in real(v)])),
                                      sd=float(np.std([r["delta"][0 if var == "B_orig" else 1] for r in real(v)])))
                              for c, v in BT.items() if real(v)}
    S["B_trials"] = btr

    # ---- I2
    for var, key in (("I2_orig", "call_orig"), ("I2_r", "call_r")):
        g = gate(var, {"distinct_pair_20pct_noise": (real(J["I2_pc"]), key, "DISTINCT")},
                 {"free_allograph": (real(J["I2_nc"]), key, "DISTINCT")},
                 [("free_allograph", syn(J["I2_nc"]), key, "DISTINCT", "fpr")],
                 "R102 I2 rule: letter-like iff IG_frame > 5th percentile of 30 random distinct pairs" if var == "I2_orig"
                 else "I2-r repair: IG_frame vs 30 within-base label shuffles; DISTINCT iff IG > 0, p_norm < 0.05, p_emp = 1/31")
        g["reported_positional_allograph"] = rate([r[key] for r in real(J["I2_nc_pos"])], "DISTINCT")
        g["reported_distinct_pairs_synthetic"] = rate([r[key] for r in syn(J["I2_pc"])], "DISTINCT")
    inst["I2_orig"]["class_counts_pc"] = dict(collections.Counter(r["class_orig"] for r in real(J["I2_pc"])))

    # ---- 6b / 6c (PC-6)
    for var in ("orig", "r"):
        key = "call_" + var
        gate("PC6_6b_" + var, {"pf_modifier": (real(J["6b_pc_pf"]), key, "MODIFIER"),
                               "final_modifier": (real(J["6b_pc_final"]), key, "MODIFIER")},
             {"free_allograph": (real(J["6b_nc"]), key, "MODIFIER")},
             [("pf_modifier", syn(J["6b_pc_pf"]), key, "MODIFIER", "power"),
              ("final_modifier", syn(J["6b_pc_final"]), key, "MODIFIER", "power"),
              ("free_allograph", syn(J["6b_nc"]), key, "MODIFIER", "fpr")],
             "R102 6b: feature MI given the base vs 200 within-base label shuffles, Holm over features on the "
             + ("normal p of z (R102)" if var == "orig" else "empirical p (repair)")
             + ". PC: planted feature significant and the largest (pf modifier -> pf; final modifier -> pos/next); "
               "NC: free allograph, any feature significant = false MODIFIER")
    S["6c_null"] = {}
    for var in ("orig", "r"):
        c6rows = []
        for r in J["6c"]:
            if r["band"] != var:
                continue
            S["6c_null"][f"{r['text']}:{var}"] = dict(pairs=r["null_pairs"], js=r["null_js"], note=r.get("not_applicable"))
            for t in r["trials"]:
                c6rows.append(dict(text=r["text"], **t))
        C6 = collections.defaultdict(list)
        for r in c6rows:
            C6[r["cond"]].append(r)
        g = gate("PC6_6c_" + var, {"rare_free_allograph": (real(C6["pc_rare"]), "call", "SAME"),
                                   "pf_modifier": (real(C6["pc_pf"]), "call", "SAME")},
                 {"distinct_rare_common_pair": (real(C6["nc"]), "call", "SAME")},
                 [("rare_free_allograph", syn(C6["pc_rare"]), "call", "SAME", "power"),
                  ("pf_modifier", syn(C6["pc_pf"]), "call", "SAME", "power")],
                 "6c same-word frame JS vs 30 random rare/common pairs, SAME iff z <= -3; null band (rare lo, rare hi, "
                 "common min) = %s (%s)" % (B.BANDS[var], "R102" if var == "orig" else "repair: widened"))
        g["texts_applicable"] = sorted({r["text"] for r in c6rows})
        n_app = len([t for t in g["texts_applicable"] if t in B.BENCH_REAL])
        if n_app < 3:
            g["pass"] = False
            g["note"] = f"applicable in only {n_app} of 4 real benchmark texts (< 3 required)"
        S["6c_trials_" + var] = c6rows
    inst["PC6_6a"] = {"status": "UNTESTABLE_INSTRUMENT", "pass": False,
                      "reason": "6a (shape displacement) needs the R102 part-A crop features, absent (see A_orig)"}

    # ---- C
    cp = [dict(text=r["text"], seed=r["seed"], **x) for r in J["C_pc"] for x in r["inst"]]
    cn = [dict(text=r["text"], **x) for r in J["C_nc"] for x in r["inst"]]
    for x in cp:
        x["hit_orig"] = "HIT" if (x["call_orig"] == "likely slip" and x["X"] == x["true"]) else "MISS"
        x["hit_r"] = "HIT" if (x["call_r"] == "likely slip" and x["X"] == x["true"]) else "MISS"
    S["C_nc_letters"] = {r["text"]: r["letters"] for r in J["C_nc"]}
    for var, key, hk in (("C_orig", "call_orig", "hit_orig"), ("C_r", "call_r", "hit_r")):
        g = gate(var, {"injected_slip": (real(cp), hk, "HIT")},
                 {"genuine_rare_letter": (cn, key, "likely slip")},
                 [("injected_slip", syn(cp), hk, "HIT", "power")],
                 "R102 part C call (tau = 0 bits, margin >= 1 bit, attested)" if var == "C_orig" else
                 "C-r repair: tau = 0 bits, attested, no margin requirement")
        rng = random.Random(B.SEED + 77)
        sub = []
        for s in range(N_SEEDS):
            smp = rng.sample(cn, min(15, len(cn)))
            sub.append(sum(x[key] == "likely slip" for x in smp) / len(smp))
        g["nc_seeded_subsamples"] = dict(n_seeds=N_SEEDS, size=15, mean=float(np.mean(sub)), sd=float(np.std(sub, ddof=1)))
        g["pc_per_seed"] = dict(mean=float(np.mean([np.mean([x[hk] == "HIT" for x in cp if x["seed"] == s and x["text"] in B.BENCH_REAL])
                                                     for s in range(n)])))
    S["C_nc_instances"] = cn
    S["instruments"] = inst
    # ---- decisions: which variant answers each R102 instrument
    dec = {}
    for name, (o, rr) in dict(A=("A_orig", None), A2=("A2_orig", "A2_r"), B=("B_orig", "B_r"), I2=("I2_orig", "I2_r"),
                              PC6_6a=("PC6_6a", None), PC6_6b=("PC6_6b_orig", "PC6_6b_r"), PC6_6c=("PC6_6c_orig", "PC6_6c_r"),
                              C=("C_orig", "C_r")).items():
        if inst[o]["pass"]:
            dec[name] = dict(status="PASS", variant=o)
        elif rr and inst[rr]["pass"]:
            dec[name] = dict(status="PASS", variant=rr)
        else:
            dec[name] = dict(status="UNTESTABLE_INSTRUMENT", variant=None)
    S["decision"] = dec
    return S


def _b_calls(delta, nulls, dl, f):
    """delta: (orig, repaired) Delta bits/word of the tested merge; nulls: list of null pairs in dl."""
    out = {}
    for i, (nm, key) in enumerate((("orig", "call_orig"), ("r", "call_r"))):
        vals = [dl[p][i] for p in nulls]
        z = K.zsumm(delta[i], vals, lower_better=True) if len(vals) >= 2 else None
        same = z is not None and delta[i] <= 0 and z["z"] <= -1.645
        out[key] = "SAME" if same else "DISTINCT"
        out["z_" + nm] = z["z"] if z else None
        out["null_mean_" + nm] = z["null_mean"] if z else None
        out["null_sd_" + nm] = z["null_sd"] if z else None
    out["n_null"] = len(nulls)
    out["null_factor"] = f
    return out


def stage_calibrate(n=N_SEEDS, texts=None, out=CTRL_OUT):
    texts = texts or B.BENCH
    jobs = make_jobs(texts, n)
    print(f"calibration: {len(jobs)} jobs on {texts}, {n} seeds", flush=True)
    raw = run_pool(jobs)
    S = summarise(raw, n)
    S["texts"] = texts
    K.dump(out, S)
    print(json.dumps({k: (v.get("pass"), v.get("pc", {}) and {kk: vv["rate"] for kk, vv in v["pc"].items()},
                          v.get("nc", {}) and {kk: vv["rate"] for kk, vv in v["nc"].items()},
                          v.get("synthetic", {}) and {kk: vv["rate"] for kk, vv in v["synthetic"].items()})
                      for k, v in S["instruments"].items()}, indent=1, default=str), flush=True)
    print(json.dumps(S["decision"], indent=1), "errors", S["n_errors"], flush=True)
    return S


# ================================================================== Voynich (passing instruments only)
NAMED_PAIRS = [("p", "t"), ("p", "k"), ("f", "k"), ("f", "t"), ("p", "f"), ("k", "t"), ("ch", "sh"), ("cth", "ckh"),
               ("cph", "cfh"), ("a", "o"), ("r", "s"), ("e", "c")]


def v_A2r(args):
    a, b = args
    recs = _voy("C1")
    return (a, b), B.a2r_test(recs, a, b, use_meta=True, seed=B.SEED + 7)


_V = {}


def _voy(carving):
    if carving not in _V:
        recs = K.voynich(carving)
        K.rare_map(recs)
        _V[carving] = (recs, K.folds(recs))
    return _V[carving][0]


def _voyf(carving):
    _voy(carving)
    return _V[carving][1]


def v_B(args):
    carving, groups, tag, hand = args
    recs = _voy(carving)
    g = [tuple(x) for x in groups] if groups else None
    if hand:
        bits = B.code_length_hand(recs, hand, g)
    else:
        bits = B.code_length_both(recs, _voyf(carving), g)
    return tag, hand, bits


def v_I2(args):
    name, kind = args
    recs = _voy("C1")
    c = B.counts(recs)
    if kind == "pair":
        a, b = name
        inst = B.D102.pair_inst(recs, a, b)
        freq = (c[a], c[b])
        key = f"{a}|{b}"
    else:
        by_line = collections.defaultdict(list)
        for r in recs:
            by_line[r["ln"]].append(r)
        vi = [x for x in B.D102.v101_instances(by_line) if x["base"] == name]
        cc = collections.Counter(x["label"] for x in vi)
        keep = {k for k, v in cc.items() if v >= 0.05 * len(vi)}
        if len(keep) < 2:
            return "v101:" + name, dict(skipped=f"fewer than 2 codes with >= 5% share: {dict(cc)}")
        for x in vi:
            if x["label"] not in keep:
                x["label"] = "other"
        inst = vi
        freq = (c[name], c[name])
        key = "v101:" + name
    out = B.i2_trial(inst, recs, freq, FEATS_I2V, orig=True, seed=B.SEED + 11)
    out["n"] = len(inst)
    out["label_counts"] = dict(collections.Counter(x["label"] for x in inst))
    return key, out


PAIRINGS = dict(B.P102.PAIRINGS, **B.P102.BENCH)


def v_6b(name):
    bent, straight = PAIRINGS[name]
    recs = _voy("C1")
    t = B.b6_trial(recs, straight, bent, FEATS_6V, n_null=200, seed=B.SEED + 13)
    return name, t


def v_C(_):
    run = K.voynich("C0")
    c = K.unit_counts(run)
    rare = {u for u, v in c.items() if v < K.RARE_MIN}
    cand = sorted(u for u, v in c.items() if v >= B.S102.COMMON_MIN)
    allt = L.load_corpus("voynich_all", version="10b")
    allr = K.word_records(allt, lambda t: K.carve(t["w"], K.B0_MULTI))
    pm = B.S102.PageModels(run)
    out = []
    for ri in sorted(range(len(allr)), key=lambda i: allr[i]["pg"]):
        r = allr[ri]
        for j, u in enumerate(r["u"]):
            if u in rare:
                sc = B.S102.score(pm.get(r["pg"]), r["u"], j, cand)
                out.append(dict(line=r["ln"], word=r["w"], glyph=u, X=sc["X"], LR=sc["LR"], margin=sc["margin"],
                                attested=sc["attested"], call_orig=B.call_orig(sc), call_r=B.call_r(sc)))
    return out


def stage_voynich():
    S = json.loads(CTRL_OUT.read_text())
    dec = S["decision"]
    print("decisions", json.dumps(dec), flush=True)
    E = dict(decision=dec, verdicts={})
    pool = mp.Pool(WORKERS)
    # ---- A, PC6_6a
    for nm in ("A", "PC6_6a"):
        E["verdicts"][nm] = dict(verdict="UNTESTABLE_INSTRUMENT", reason=S["instruments"]["A_orig" if nm == "A" else nm]["reason"])
    # ---- A2
    if dec["A2"]["status"] == "PASS":
        var = dec["A2"]["variant"]
        if var != "A2_r":
            E["verdicts"]["A2"] = dict(verdict="NOT_RUN", note="A2_orig passed but has no per-pair Voynich call")
        else:
            res = dict(pool.map(v_A2r, NAMED_PAIRS))
            ph = K.holm({f"{a}|{b}": v["p_norm"] for (a, b), v in res.items()})
            rows = {}
            for (a, b), v in res.items():
                k = f"{a}|{b}"
                sig = ph[k] < 0.05 and v["p_emp"] <= 1 / 31 + 1e-9 and v["ratio"] >= B.A2R_RATIO
                rows[k] = dict(js=v["real"], null_mean=v["null_mean"], null_sd=v["null_sd"], z=v["z"], ratio=v["ratio"],
                               p_emp=v["p_emp"], p_norm=v["p_norm"], p_holm=ph[k], n=v["n"],
                               verdict="CERTIFIED_SIGNAL" if sig else "CERTIFIED_NULL")
            E["verdicts"]["A2"] = dict(variant=var, question="are the two units behaviourally distinguishable "
                                       "(distinct profiles) beyond label-permutation noise?", pairs=rows)
    else:
        E["verdicts"]["A2"] = dict(verdict="UNTESTABLE_INSTRUMENT")
    # ---- B
    if dec["B"]["status"] == "PASS":
        var = dec["B"]["variant"]
        vi = 0 if var == "B_orig" else 1
        I1 = B.importlib.import_module("1021_inventories")
        recs1 = _voy("C1")
        cnt1 = K.unit_counts(recs1)
        recs5 = _voy("C5")
        cnt5 = K.unit_counts(recs5)
        sets = dict(I1.MERGES)
        jobs = [("C1", None, "identity:C1", None), ("C5", None, "identity:C5", None)]
        jobs += [("C1", None, "identity:C1", h) for h in ("1", "2", "3")]
        jobs += [("C5", None, "identity:C5", h) for h in ("1", "2", "3")]
        nulls = {}
        for name, g in sets.items():
            rc = name in I1.PT_SETS
            jobs.append(("C1", g, "merge:" + name, None))
            jobs += [("C1", g, "merge:" + name, h) for h in ("1", "2", "3")]
            for s in range(I1.N_NULL_PT if rc else I1.N_NULL):
                ng = I1.null_groups(g, cnt1, 4000 + 37 * int(name[1:]) + s, rare_common=rc)
                jobs.append(("C1", ng, f"null:{name}:{s}", None))
        g5 = [tuple(u for u in ("i", "ii", "iii") if u in cnt5)]
        sets["M5"] = g5
        jobs.append(("C5", g5, "merge:M5", None))
        jobs += [("C5", g5, "merge:M5", h) for h in ("1", "2", "3")]
        for s in range(I1.N_NULL):
            jobs.append(("C5", I1.null_groups(g5, cnt5, 5000 + s), f"null:M5:{s}", None))
        print("B Voynich jobs", len(jobs), flush=True)
        res = pool.map(v_B, jobs, chunksize=2)
        bits = {(t, h): b for t, h, b in res}
        rows, ps = {}, {}
        for name in sets:
            ref = "identity:C5" if name == "M5" else "identity:C1"
            real = bits[("merge:" + name, None)][vi]
            nv = [b[vi] for (t, h), b in bits.items() if t.startswith(f"null:{name}:") and h is None]
            z = K.zsumm(real, nv)
            hands = {h: bits[("merge:" + name, h)][vi] - bits[(ref, h)][vi] for h in ("1", "2", "3")}
            rows[name] = dict(groups=sets[name], bits=real, delta=real - bits[(ref, None)][vi], null_mean=z["null_mean"],
                              null_sd=z["null_sd"], z=z["z"], ratio=z["ratio"], p_emp=z["p_emp"], p_norm=z["p_norm"],
                              n_null=z["n_null"], hands_delta=hands,
                              delta_other_variant=bits[("merge:" + name, None)][1 - vi] - bits[(ref, None)][1 - vi])
            ps[name] = z["p_norm"]
        ph = K.holm(ps)
        for name, r in rows.items():
            r["p_holm"] = ph[name]
            if var == "B_orig":
                sig = ph[name] < 0.05 and r["delta"] <= 0 and all(v < 0 for v in r["hands_delta"].values())
            else:
                sig = ph[name] < 0.05 and r["z"] <= -3
            r["verdict"] = "CERTIFIED_SIGNAL" if sig else "CERTIFIED_NULL"
        E["verdicts"]["B"] = dict(variant=var, question="does the merge code the held-out text better than "
                                  "frequency-matched random merges (SAME call)?", sets=rows)
    else:
        E["verdicts"]["B"] = dict(verdict="UNTESTABLE_INSTRUMENT")
    # ---- I2
    if dec["I2"]["status"] == "PASS":
        var = dec["I2"]["variant"]
        key = "call_orig" if var == "I2_orig" else "call_r"
        v101 = sorted({r["letter"] for r in json.loads((B.BASE / "results28/v101_pairs.json").read_text())["rows"]})
        jobs = [((a, b), "pair") for a, b in NAMED_PAIRS] + [(x, "v101") for x in v101]
        res = dict(pool.map(v_I2, jobs))
        ps = {k: v["null"]["p_norm"] for k, v in res.items() if "null" in v}
        ph = K.holm(ps)
        rows = {}
        for k, v in res.items():
            if "null" not in v:
                rows[k] = v
                continue
            if var == "I2_r":
                sig = ph[k] < 0.05 and v["null"]["p_emp"] <= 1 / 31 + 1e-9 and v["ig"] > 0
            else:
                sig = v["call_orig"] == "DISTINCT"
            rows[k] = dict(ig=v["ig"], null_mean=v["null"]["null_mean"], null_sd=v["null"]["null_sd"], z=v["null"]["z"],
                           ratio=v["null"]["ratio"], p_emp=v["null"]["p_emp"], p_norm=v["null"]["p_norm"], p_holm=ph[k],
                           class_orig=v.get("class_orig"), n=v["n"], label_counts=v["label_counts"],
                           verdict="CERTIFIED_SIGNAL" if sig else "CERTIFIED_NULL")
        E["verdicts"]["I2"] = dict(variant=var, question="does the distinction carry lexical (word-frame) information "
                                   "beyond position (letter-like, DISTINCT call)?", tests=rows)
    else:
        E["verdicts"]["I2"] = dict(verdict="UNTESTABLE_INSTRUMENT")
    # ---- 6b
    if dec["PC6_6b"]["status"] == "PASS":
        var = dec["PC6_6b"]["variant"]
        vk = "orig" if var.endswith("orig") else "r"
        res = dict(pool.map(v_6b, list(PAIRINGS)))
        if vk == "orig":
            ph = K.holm({n_: 0.5 * math.erfc(v["z"]["pf"] / math.sqrt(2)) for n_, v in res.items()})
        else:
            ph = K.holm({n_: v["p_emp"]["pf"] for n_, v in res.items()})
        rows = {}
        for n_, v in res.items():
            hw = v["holm_" + vk]
            sig = v["largest"] == "pf" and hw["pf"] < 0.05 and ph[n_] < 0.05 and v["mi"]["pf"] >= 0.01
            rows[n_] = dict(pair=PAIRINGS[n_], largest=v["largest"], significant=v["sig_" + vk], mi=v["mi"], z=v["z"],
                            null_mean=v["null_mean"], null_sd=v["null_sd"], p_emp=v["p_emp"], holm_within=hw,
                            p_holm_pf_across=ph[n_], verdict="CERTIFIED_SIGNAL" if sig else "CERTIFIED_NULL")
        E["verdicts"]["PC6_6b"] = dict(question="does the bent-leg (vs straight) form carry the paragraph's first line "
                                       "as its largest, significant feature (modifier)?", variant=var, pairings=rows)
    else:
        E["verdicts"]["PC6_6b"] = dict(verdict="UNTESTABLE_INSTRUMENT")
    # ---- 6c
    if dec["PC6_6c"]["status"] == "PASS":
        recs = _voy("C1")
        var = dec["PC6_6c"]["variant"]
        npairs, nullv, _ = B.c6_null(recs, 7, "orig" if var.endswith("orig") else "r", exclude={"p", "t", "k", "f"})
        rows, ps = {}, {}
        for n_, (bent, straight) in PAIRINGS.items():
            t = B.c6_trial(recs, bent, straight, nullv)
            rows[n_] = dict(js=t["js"], attested=t["attested"], n_bent=t["n_bent"], null_mean=t["null"]["null_mean"],
                            null_sd=t["null"]["null_sd"], z=t["null"]["z"], ratio=t["null"]["ratio"],
                            p_emp=t["null"]["p_emp"], p_norm=t["null"]["p_norm"])
            ps[n_] = t["null"]["p_norm"]
        ph = K.holm(ps)
        for n_, r in rows.items():
            r["p_holm"] = ph[n_]
            r["verdict"] = "CERTIFIED_SIGNAL" if (r["z"] <= -3 and ph[n_] < 0.05) else "CERTIFIED_NULL"
        E["verdicts"]["PC6_6c"] = dict(question="do de-modified bent-leg words sit in the straight letter's word frames "
                                       "(SAME call, z <= -3 vs random rare/common pairs)?", variant=var, null_pairs=npairs,
                                       null_js=nullv, pairings=rows)
    else:
        E["verdicts"]["PC6_6c"] = dict(verdict="UNTESTABLE_INSTRUMENT")
    # ---- C
    if dec["C"]["status"] == "PASS":
        var = dec["C"]["variant"]
        key = "call_orig" if var == "C_orig" else "call_r"
        inst = v_C(None)
        n_ = len(inst)
        k_ = sum(x[key] == "likely slip" for x in inst)
        p0 = S["instruments"][var]["nc"]["genuine_rare_letter"]["rate"]
        rng = np.random.default_rng(B.SEED + 99)
        sims = rng.binomial(n_, p0, 1000)
        z = K.zsumm(k_, sims, lower_better=False)
        from math import comb
        p_bin = sum(comb(n_, i) * p0 ** i * (1 - p0) ** (n_ - i) for i in range(k_, n_ + 1))
        sig = p_bin < 0.05 and k_ / n_ >= 2 * p0
        E["verdicts"]["C"] = dict(variant=var, question="are Voynich rare glyphs called slips more often than genuine "
                                  "rare letters are in the controls?", n=n_, k_slip=k_, rate=k_ / n_, p0_control_fpr=p0,
                                  null=z, p_binom=p_bin, p_holm=p_bin,
                                  verdict="CERTIFIED_SIGNAL" if sig else "CERTIFIED_NULL",
                                  calls=dict(collections.Counter(x[key] for x in inst)), instances=inst)
    else:
        E["verdicts"]["C"] = dict(verdict="UNTESTABLE_INSTRUMENT")
    pool.close()
    K.dump(EVAL_OUT, E)
    print("wrote", EVAL_OUT, flush=True)


if __name__ == "__main__":
    st = sys.argv[1:] or ["calibrate", "voynich"]
    if "smoke" in st:
        WORKERS = 14
        stage_calibrate(n=2, texts=["latin_caesar", "timm"], out=__import__("pathlib").Path(__import__("tempfile").gettempdir()) / "smoke_160b.json")
    if "calibrate" in st:
        stage_calibrate()
    if "voynich" in st:
        stage_voynich()
