#!/usr/bin/env python3
"""Hyperparameters, chosen on DEV documents only (never the eval documents).
  (1) decay rate rho and lexicon concentration beta of the blind model, chosen by held-out
      bits (a criterion that needs no gold, so the same procedure applies to Voynich)
  (2) convergence check of the puzzle sampler: short vs long chains, two starts
-> results11/tuning.json
"""
import json, sys, pathlib, itertools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, metrics, pipeline, runner, templates
from rolecons.paths import RESULTS
from rolecons.treebanks import TB

RHOS, BETAS, SEEDS = [0.0, 0.3, 0.6, 0.9], [0.01, 0.1], [0, 1, 2]
evals = [n for n, t in TB.items() if t[5] == "eval"]
dev = {n: blind.load(n, "dev") for n in evals}
gold = json.load(open(RESULTS / "gold_structure.json"))["languages"]


def tune_job(j):
    name, rho, beta, seed = j
    c = dev[name]
    r = pipeline.heldout_gain(c, c["sent"], rho, beta, seed)
    tr, f = r["train"], r["fit"]
    ok = tr["slot"] >= 0
    return j, r["gain_bits"], metrics.many_to_one(f["z"][ok].astype(np.int64), tr["slot"][ok].astype(np.int64))


def conv_job(j):
    name, ctx, sweeps, init, seed = j
    c = dev[name]
    us, b = blind.units(c, "sent")
    th = templates.own_theta(name, gold[name]["kernel_best_rho"])
    g, ng = blind.groups(c, ctx)
    from rolecons import kernel
    f = kernel.fit(c["w"], c["V"], us, b, g, ng, rho=th["rho"], seed=seed, theta=th, emit=False,
                   sweeps=sweeps, burn=sweeps // 2, init=init)
    ok = c["slot"] >= 0
    return j, float((f["marg"].argmax(1)[ok] == c["slot"][ok]).mean()), float(f["trace"][-20:].mean())


out = {"grid": {"rho": RHOS, "beta": BETAS, "seeds": SEEDS}, "languages": {}}
res = runner.pmap(tune_job, list(itertools.product(evals, RHOS, BETAS, SEEDS)))
for name in evals:
    cells = {}
    for (nm, rho, beta, seed), gain, m1 in res:
        if nm == name:
            cells.setdefault(f"{rho}|{beta}", []).append((gain, m1))
    table = {k: {"gain_bits_mean": float(np.mean([g for g, _ in v])), "gain_bits_sd": float(np.std([g for g, _ in v], ddof=1)),
                 "dev_m1_mean": float(np.mean([m for _, m in v]))} for k, v in cells.items()}
    best = max(table, key=lambda k: table[k]["gain_bits_mean"])
    rho, beta = map(float, best.split("|"))
    out["languages"][name] = {"table": table, "blind_rho": rho, "blind_beta": beta, "own_rho": gold[name]["kernel_best_rho"]}
    print(name, "best", best, {k: (round(v["gain_bits_mean"], 3), round(v["dev_m1_mean"], 3)) for k, v in table.items()}, flush=True)

conv = runner.pmap(conv_job, list(itertools.product(["la_proiel", "it_isdt", "hi_hdtb"], blind.CONTEXTS, [300, 1500], ["group", "type"], [0, 1])))
out["puzzle_convergence"] = [{"lang": j[0], "context": j[1], "sweeps": j[2], "init": j[3], "seed": j[4], "dev_acc": a, "logp": l} for j, a, l in conv]
for j, a, l in conv:
    print(*j, round(a, 4), round(l))
json.dump(out, open(RESULTS / "tuning.json", "w"), indent=1)
