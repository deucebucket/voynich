#!/usr/bin/env python3
"""Round 169 enlarged run (PREREG169_ADDENDUM_A.md, README method rule 10).

Adds: 200-seed self-simulation null for F_3 (type and token) per corpus x subset; 1,000-permutation
word-order null and 200-seed glyph shuffle; PC-RULE / PC-LIST replicates to 100 (arm B, F_3, 30 sims);
PC-ORDER / PC-RULE word-order replicates to 100 x 1,000 shuffles.
Usage: python3 scripts169/1693_large.py [workers]  -> results169/work_large/*.json, results169/large_169.json
"""
import sys
import json
import time
import random
import pathlib
import importlib
import multiprocessing as mp

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib169 as K  # noqa: E402
R = importlib.import_module("1691_run")

WL = K.RES / "work_large"
WL.mkdir(exist_ok=True)
N_SIM = 200
N_PERM = 1000


def perm_null(tokens, kind, seed0, n):
    real = K.h2(tokens)
    vals = np.array([K.h2(K.L.shuffle_tokens(tokens, kind, seed0 + s)) for s in range(n)])
    sd = float(vals.std(ddof=1))
    return {"real": real, "mean": float(vals.mean()), "sd": sd, "n": n,
            "z_raise": (float(vals.mean()) - real) / sd if sd > 0 else float("nan"),
            "ratio": real / float(vals.mean()),
            "p_emp_le": (1 + int((vals <= real).sum())) / (n + 1)}


def job_real(args):
    name, sub = args
    path = WL / f"{name}__{sub}.json"
    if path.exists():
        return json.loads(path.read_text())
    c = K.subset(K.corpus(name), sub)
    fr, ev = K.halves(c)
    res = {"name": name, "subset": sub}
    if len(fr) < 200 or len(ev) < 200:
        res["skipped"] = True
        K.jdump(res, path)
        return res
    fw, ew = [t["u"] for t in fr], [t["u"] for t in ev]
    rm = K._rmap_of(fw + ew)
    res["B_m3_200"] = R.arm_b(fw, ew, rm, (3,), N_SIM, 169700)["m3"]   # seeds 0-29 identical to main run
    res["word_perm"] = perm_null(ev, "within_page", 170000, N_PERM)
    res["glyph_200"] = perm_null(ev, "glyph_within_word", 172000, 200)
    K.jdump(res, path)
    return json.loads(path.read_text())


def job_pc(args):
    name, seed = args
    path = WL / f"{name}__s{seed}.json"
    if path.exists():
        return json.loads(path.read_text())
    c = K.corpus(name, seed)
    fr, ev = K.halves(c)
    res = {"name": name, "seed": seed, "word_perm": perm_null(ev, "within_page", 174000 + 1000 * seed, N_PERM)}
    if name in ("pc_rule", "pc_list"):
        main = K.RES / "work" / f"{name}__s{seed}.json"
        if seed < 30 and main.exists():
            res["B_m3"] = json.loads(main.read_text())["B"]["m3"]
            res["B_source"] = "main run"
        else:
            fw, ew = [t["u"] for t in fr], [t["u"] for t in ev]
            rm = K._rmap_of(fw + ew)
            res["B_m3"] = R.arm_b(fw, ew, rm, (3,), 30, 169900 + 100 * seed)["m3"]
            res["B_source"] = "enlarged run"
    K.jdump(res, path)
    return json.loads(path.read_text())


def run(job):
    kind, args = job
    return (job_real if kind == "real" else job_pc)(args)


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    jobs = [("real", (n, s)) for s in K.SUBSETS for n in K.REAL]
    jobs += [("pc", (n, s)) for n in ("pc_rule", "pc_list", "pc_order") for s in range(100)]
    t0 = time.time()
    out = []
    with mp.Pool(workers) as pool:
        for i, r in enumerate(pool.imap_unordered(run, jobs)):
            out.append(r)
            print(f"[{i + 1}/{len(jobs)}] {r['name']} {r.get('subset', r.get('seed'))} ({time.time() - t0:.0f}s)",
                  flush=True)
    K.jdump(out, K.RES / "large_169.json")
    print("done", time.time() - t0)
