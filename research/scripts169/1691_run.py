#!/usr/bin/env python3
"""Round 169 runner (prereg PREREG169_H2_GAP_LIST_VS_RULE.md).

Usage:  python3 scripts169/1691_run.py [workers]
Writes results169/work/<job>.json per job (resumable) and results169/run_169.json (all jobs).
"""
import os
import sys
import json
import time
import random
import pathlib
import multiprocessing as mp

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib169 as K  # noqa: E402
import numpy as np  # noqa: E402

WORK = K.RES / "work"
WORK.mkdir(exist_ok=True)
NS = 30
V2_CORPORA = {"voynich", "shuffled", "timm"}
DKEYS = ["h2", "H_B_given_X1", "H_B_given_X1X2", "p_within", "h_within", "p_join", "h_join"]


def shuffle_null(tokens, kind, seed0, n=NS):
    vals = [K.h2(K.L.shuffle_tokens(tokens, kind, seed0 + s)) for s in range(n)]
    real = K.h2(tokens)
    s = K.summ(vals)
    s["z"] = (real - s["mean"]) / s["sd"] if s["sd"] > 0 else float("nan")
    s["ratio"] = real / s["mean"]
    return s


def arm_runs(ev, words_fn, seeds, fit_types, decomp=True):
    h, oov, dec = [], [], {k: [] for k in DKEYS}
    for s in seeds:
        ws = words_fn(s)
        toks = K.lay(ev, ws)
        if decomp:
            d = K.h2_decomp(toks)
            for k in DKEYS:
                dec[k].append(d[k])
            h.append(d["h2"])
        else:
            h.append(K.h2(toks))
        oov.append(K.oov_share(ws, fit_types))
    out = {"h2": K.summ(h), "h2_values": h, "oov": K.summ(oov)}
    if decomp:
        out["decomp_mean"] = {k: float(np.mean(v)) for k, v in dec.items()}
    return out


def arm_b(fw, ew, rm, orders, n_sim, seed0):
    out = {}
    for m in orders:
        N = m + 1
        real = {tr: K.gain_unseen(fw, ew, rm, N, tr) for tr in ("type", "token")}
        sims = {"type": [], "token": [], "oov": []}
        gm = K.WordKN(fw, N, rm)
        for s in range(n_sim):
            rng = random.Random(seed0 + 1000 * m + s)
            f2 = [gm.sample(rng) for _ in fw]
            e2 = [gm.sample(rng) for _ in ew]
            for tr in ("type", "token"):
                sims[tr].append(K.gain_unseen(f2, e2, rm, N, tr)["gain"])
            sims["oov"].append(K.oov_share(e2, {tuple(w) for w in f2}))
        row = {"oov_sim": K.summ(sims["oov"])}
        for tr in ("type", "token"):
            ss = K.summ(sims[tr])
            row[tr] = {"real": real[tr], "sim": ss, "F": real[tr]["gain"] / ss["mean"],
                       "z": (real[tr]["gain"] - ss["mean"]) / ss["sd"] if ss["sd"] > 0 else float("nan")}
        out[f"m{m}"] = row
    return out


def job_real(args):
    name, sub = args
    tag = f"{name}__{sub}"
    path = WORK / f"{tag}.json"
    if path.exists():
        return json.loads(path.read_text())
    t0 = time.time()
    c = K.subset(K.corpus(name), sub)
    fr, ev = K.halves(c)
    res = {"name": name, "subset": sub, "n_fit": len(fr), "n_eval": len(ev)}
    if len(fr) < 200 or len(ev) < 200:
        res["skipped"] = "too few tokens"
        K.jdump(res, path)
        return res
    fw, ew = [t["u"] for t in fr], [t["u"] for t in ev]
    fit_types = {tuple(w) for w in fw}
    rm = K._rmap_of(fw + ew)
    res["target"] = K.h2(ev)
    res["target_fit"] = K.h2(fr)
    res["decomp_eval"] = K.h2_decomp(ev)
    res["oov_eval"] = K.oov_share(ew, fit_types)
    # arm C
    res["C"] = {
        "eval_word_within_page": shuffle_null(ev, "within_page", 169100),
        "eval_glyph_within_word": shuffle_null(ev, "glyph_within_word", 169200),
        "fit_word_within_page": shuffle_null(fr, "within_page", 169300),
        "fit_word_global": shuffle_null(fr, "global", 169400),
        "fit_glyph_within_word": shuffle_null(fr, "glyph_within_word", 169500),
    }
    res["target_iid"] = res["C"]["eval_word_within_page"]["mean"]
    res["decomp_eval_wordshuf"] = K.h2_decomp(K.L.shuffle_tokens(ev, "within_page", 169100))
    # arm A
    A = {}
    seeds = list(range(169600, 169600 + NS))
    for m in range(5):
        for tr in ("tok", "typ"):
            train = fw if tr == "tok" else sorted(fit_types)
            mod = K.WordKN(train, m + 1, rm)
            A[f"G{tr}{m}"] = arm_runs(ev, lambda s, mod=mod: _sample_n(mod, len(ev), s), seeds, fit_types)
    A["Glist"] = arm_runs(ev, lambda s: K.gen_list(fr, len(ev), random.Random(s)), seeds, fit_types)
    typ3 = K.WordKN(sorted(fit_types), 4, rm)
    for N in (50, 200, 1000):
        bk = K.bank(fr, N)
        A[f"ladder_typ3_N{N}"] = arm_runs(
            ev, lambda s, bk=bk: K.apply_bank(_sample_n(typ3, len(ev), s), bk, random.Random(s + 7)), seeds, fit_types)
        A[f"ladder_typ3_N{N}"]["share"] = bk[2]
    A["literal_typ3_novel"] = arm_runs(
        ev, lambda s: K.novel_only(typ3, fit_types, len(ev), random.Random(s)), seeds, fit_types)
    if name in V2_CORPORA:
        A["v2"] = arm_runs(ev, lambda s: K.gen_v2(fr, ev, s), seeds, fit_types)
        for N in (50, 200, 1000):
            bk = K.bank(fr, N)
            A[f"ladder_v2_N{N}"] = arm_runs(
                ev, lambda s, bk=bk: K.apply_bank(K.gen_v2(fr, ev, s), bk, random.Random(s + 7)), seeds, fit_types)
            A[f"ladder_v2_N{N}"]["share"] = bk[2]
        # anchor: v2 laid on FIT, against the FIT target 2.602 (Proposal Z setting)
        A["v2_on_fit"] = {"h2": K.summ([K.h2(K.lay(fr, K.gen_v2(fr, fr, s))) for s in seeds[:10]])}
    res["A"] = A
    # arm B
    res["B"] = arm_b(fw, ew, rm, (1, 2, 3, 4), NS, 169700)
    res["secs"] = time.time() - t0
    K.jdump(res, path)
    return json.loads(path.read_text())


def _sample_n(mod, n, s):
    rng = random.Random(s)
    return [mod.sample(rng) for _ in range(n)]


def job_pc(args):
    name, seed = args
    tag = f"{name}__s{seed}"
    path = WORK / f"{tag}.json"
    if path.exists():
        return json.loads(path.read_text())
    c = K.corpus(name, seed)
    fr, ev = K.halves(c)
    res = {"name": name, "seed": seed, "target": K.h2(ev)}
    res["C_word"] = shuffle_null(ev, "within_page", 169100 + 100 * seed)
    if name == "pc_order":
        K.jdump(res, path)
        return res
    res["target_iid"] = res["C_word"]["mean"]
    fw, ew = [t["u"] for t in fr], [t["u"] for t in ev]
    fit_types = {tuple(w) for w in fw}
    rm = K._rmap_of(fw + ew)
    res["oov_eval"] = K.oov_share(ew, fit_types)
    seeds = list(range(169800, 169805))
    A = {}
    for m in range(4):
        mod = K.WordKN(fw, m + 1, rm)
        A[f"Gtok{m}"] = arm_runs(ev, lambda s, mod=mod: _sample_n(mod, len(ev), s), seeds, fit_types, decomp=False)
    typ3 = K.WordKN(sorted(fit_types), 4, rm)
    A["Gtyp3"] = arm_runs(ev, lambda s: _sample_n(typ3, len(ev), s), seeds, fit_types, decomp=False)
    A["Glist"] = arm_runs(ev, lambda s: K.gen_list(fr, len(ev), random.Random(s)), seeds, fit_types, decomp=False)
    res["A"] = A
    res["B"] = arm_b(fw, ew, rm, (1, 3), NS, 169900 + 100 * seed)
    K.jdump(res, path)
    return json.loads(path.read_text())


def run(job):
    kind, args = job
    return (job_real if kind == "real" else job_pc)(args)


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    jobs = [("real", (n, s)) for s in ("all",) for n in K.REAL]
    jobs += [("pc", (n, s)) for n in ("pc_rule", "pc_list", "pc_order") for s in range(30)]
    jobs += [("real", (n, s)) for s in K.SUBSETS if s != "all" for n in K.REAL]
    t0 = time.time()
    out = []
    with mp.Pool(workers) as pool:
        for i, r in enumerate(pool.imap_unordered(run, jobs)):
            out.append(r)
            print(f"[{i + 1}/{len(jobs)}] {r['name']} {r.get('subset', r.get('seed'))} ({time.time() - t0:.0f}s)",
                  flush=True)
    K.jdump(out, K.RES / "run_169.json")
    print("done", time.time() - t0)
