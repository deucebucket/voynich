#!/usr/bin/env python3
"""Round 34, P1-P4 on the positive-control log, the negative controls (Bede, Italian
prose, Timm-style fake) and Voynich, by Currier A / B (prereg PREREG34_TIME_AND_VALUE.md).

Writes results34/p1p4.json.  Pass rules applied in 343_verdict.py.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, pathlib, random, json, multiprocessing as mp
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common34 as C  # noqa: E402

CORP = None


def init():
    global CORP
    CORP = C.load_all_corpora()


def task(args):
    name, cell, test, seed = args
    toks = C.split_cells(CORP[name], C.IS_LANG[name])[cell]
    roles = C.roles_for(name, CORP[name])
    rng = np.random.default_rng(seed)
    if test == "P1":
        c, r = C.p1_items(toks, roles["V"])
        out = C.p1_stat(c, r, rng)
    elif test == "P2":
        out = C.p2_test(toks, roles["V"], rng)
    elif test == "P3":
        out = C.p3_test(toks, roles["tm"], rng)
    elif test == "P3o":
        out = C.p3_test(toks, roles["tm2"], rng)
    elif test == "P4":
        out = C.p4_test(toks, roles["tm"], rng)
    elif test == "P4o":
        out = C.p4_test(toks, roles["tm2"], rng)
    return (name, cell, test), out


def ref_task(args):
    """P1 reference: corrected NMI for a random letter set of size K in a language"""
    name, K, seed = args
    toks = CORP[name]
    rng = np.random.default_rng(seed)
    inv = C.ranked_units(toks)
    pyr = random.Random(seed)
    S = set(pyr.sample(inv, K))
    c, r = C.p1_items(toks, S)
    if len(c) < 200:
        return name, None
    o = C.p1_stat(c, r, rng, reps=2, n_perm=50)
    o["set"] = sorted(S)
    return name, o


def main():
    init()
    names = ["sim", "bede", "italian", "timm", "voynich"]
    roles = {n: C.roles_for(n, CORP[n]) for n in names}
    jobs, s = [], 340000
    for n in names:
        for cell in ("A", "B", "all"):
            for test in ("P1", "P2", "P3", "P3o", "P4", "P4o"):
                s += 1
                jobs.append((n, cell, test, s))
    ref_jobs = []
    for lang in ("bede", "italian"):
        K = len(roles[lang]["V"])
        for k in range(200):
            ref_jobs.append((lang, K, 777000 + k + (0 if lang == "bede" else 5000)))
    with mp.Pool(12, initializer=init) as pool:
        res = dict(pool.map(task, jobs))
        refs = pool.map(ref_task, ref_jobs)
    out = {"roles": {n: {k: (sorted(v) if isinstance(v, set) else v) for k, v in roles[n].items()}
                     for n in names},
           "cells": {}, "p1_reference": {"bede": [], "italian": []}}
    for (n, cell, test), v in res.items():
        out["cells"].setdefault(n, {}).setdefault(cell, {})[test] = v
    for lang, o in refs:
        if o is not None:
            out["p1_reference"][lang].append(o)
    out["n_perm"] = C.N_PERM
    C.dump(out, "p1p4.json")
    for n in names:
        for cell in ("A", "B", "all"):
            r = out["cells"][n][cell]
            print(f"{n:8s} {cell:3s} P1 corr {r['P1']['nmi_corr']:.4f} p {r['P1']['p_struct']:.3f} | "
                  f"P2 D {r['P2']['D']:+.4f} z {r['P2']['z']:+.1f} p {r['P2']['p']:.3f} | "
                  f"P3 vmr {r['P3']['vmr']:.3f}/{r['P3']['null_mean']:.3f} p {r['P3']['p']:.3f} | "
                  f"P4 mi {r['P4']['mi']:.4f}/{r['P4']['null_mean']:.4f} p {r['P4']['p']:.3f}")


if __name__ == "__main__":
    main()
