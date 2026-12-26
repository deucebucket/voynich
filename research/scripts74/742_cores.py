#!/usr/bin/env python3
"""Round 74 Part B (prereg scripts74/PREREG74_BOUNDARY_CORES_CARVING.md): core-only entropy.

Edge units derived from each corpus (initial or final share >= 0.70 over words of >= 2 units,
n >= 100); one unit stripped per edge; h2_cat / h2_in / F1 on raw words and cores; within-core
glyph-shuffle null (30 seeds); edge-marked Latin/Italian positive control (30 seeds); every contender
(seed 0) and every Part-A language corpus.
Needs results74/cache/ from 741.  Out: results74/partB.json
"""
import sys, json, random, pathlib, collections
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common74 as K  # noqa: E402

CORE_SEEDS = list(range(7601, 7631))
MARK_SEEDS = list(range(7701, 7731))


def analyse(words, null=False):
    I, F, info = K.edge_sets(words)
    cores = K.strip(words, I, F)
    row = {"I": I, "F": F, "edge_info": info,
           "raw": {"h2_cat": K.h2_cat(words), "h2_in": K.h2_in(words), **K.shape(words)},
           "core": {"h2_cat": K.h2_cat(cores), "h2_in": K.h2_in(cores), **K.shape(cores)},
           "share_words_stripped": float(np.mean([len(a) != len(b) for a, b in zip(words, cores)]))}
    row["raw"]["f1"] = K.f1_summary(words)["f1"]
    row["core"]["f1"] = K.f1_summary([c for c in cores if c])["f1"]
    if null:
        hc, hi = [], []
        for s in CORE_SEEDS:
            sh = K.glyph_shuffle(cores, s)
            hc.append(K.h2_cat(sh))
            hi.append(K.h2_in(sh))
        row["core_null"] = {"h2_cat": K.null_summary(row["core"]["h2_cat"], hc),
                            "h2_in": K.null_summary(row["core"]["h2_in"], hi)}
    return row


def marker_plan(vwords, I, F):
    two = [w for w in vwords if len(w) >= 2]
    ci = collections.Counter(w[0] for w in two if w[0] in I)
    cf = collections.Counter(w[-1] for w in two if w[-1] in F)
    return {"r_I": sum(ci.values()) / len(two), "r_F": sum(cf.values()) / len(two),
            "I_w": {g: ci[g] for g in I}, "F_w": {g: cf[g] for g in F}}


def mark(words, plan, seed):
    rng = random.Random(seed)
    Iu = [f"<I{k}>" for k in range(len(plan["I_w"]))]
    Iw = list(plan["I_w"].values())
    Fu = [f"<F{k}>" for k in range(len(plan["F_w"]))]
    Fw = list(plan["F_w"].values())
    out = []
    for w in words:
        w = list(w)
        if Iu and rng.random() < plan["r_I"]:
            w = [rng.choices(Iu, Iw)[0]] + w
        if Fu and rng.random() < plan["r_F"]:
            w = w + [rng.choices(Fu, Fw)[0]]
        out.append(w)
    return out, set(Iu), set(Fu)


def job_mark(args):
    name, words, plan, seed = args
    mw, Iu, Fu = mark(words, plan, seed)
    I, F, _ = K.edge_sets(mw)
    cores = K.strip(mw, I, F)
    return name, seed, {"found_all": Iu <= set(I) and Fu <= set(F), "I": I, "F": F,
                        "h2_marked": K.h2_cat(mw), "h2_core": K.h2_cat(cores), "h2_in_core": K.h2_in(cores)}


def job_an(args):
    name, words, null = args
    return name, analyse(words, null)


def main():
    C = K.c44()
    vw = C["voynich"]
    res = {"corpora": {}, "sims": {}, "positive": {}}
    jobs = [("voynich", vw, True)]
    for n, w in K.voynich_halves().items():
        jobs.append((n, w, True))
    for n in ["latin_bede", "italian_dante", "hebrew", "arabic", "greek", "german", "turkish", "nahuatl",
              "quechua", "chinese_pinyin", "timm", "noise", "voynich_shuffled"]:
        jobs.append((n, C[n], n in ("latin_bede", "italian_dante")))
    pool_c, _ = K.pool_corpora()
    for n, w in pool_c.items():
        jobs.append(("pool:" + n, w, False))
    simjobs = []
    for f in sorted(K.CACHE.glob("sim_*_0.json")):
        _, r, rest = f.stem.split("_", 2)
        name = rest[:-2]
        simjobs.append((f"{r}:{name}", json.load(open(f)), False))
    VI, VF, _ = K.edge_sets(vw)
    plan = marker_plan(vw, VI, VF)
    res["marker_plan"] = plan
    mjobs = [(n, C[n], plan, s) for n in ("latin_bede", "italian_dante") for s in MARK_SEEDS]
    with Pool(3) as pool:
        for name, row in pool.imap_unordered(job_an, jobs + simjobs):
            (res["sims"] if ":" in name and not name.startswith("pool:") else res["corpora"])[name] = row
            print(name, row["I"], row["F"], round(row["raw"]["h2_cat"], 3), round(row["core"]["h2_cat"], 3), flush=True)
        per = collections.defaultdict(list)
        for name, seed, row in pool.imap_unordered(job_mark, mjobs):
            per[name].append(row)
    for name, rows in per.items():
        native = res["corpora"][name]
        d = [abs(r["h2_core"] - native["raw"]["h2_cat"]) for r in rows]
        res["positive"][name] = {
            "n_seeds": len(rows), "share_found_all": float(np.mean([r["found_all"] for r in rows])),
            "median_abs_diff_core_vs_native": float(np.median(d)),
            "median_h2_marked": float(np.median([r["h2_marked"] for r in rows])),
            "median_h2_core": float(np.median([r["h2_core"] for r in rows])),
            "h2_native": native["raw"]["h2_cat"], "h2_native_stripped": native["core"]["h2_cat"],
            "native_I": native["I"], "native_F": native["F"],
            "example_sets": {"I": rows[0]["I"], "F": rows[0]["F"]},
            "pass": bool(np.mean([r["found_all"] for r in rows]) >= 0.9 and float(np.median(d)) <= 0.15)}
        print("positive", name, res["positive"][name], flush=True)
    K.jdump(res, K.RES / "partB.json")


if __name__ == "__main__":
    main()
