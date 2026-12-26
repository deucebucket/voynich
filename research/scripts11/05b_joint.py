#!/usr/bin/env python3
"""Secondary: regime U (the joint Bayesian model the brief sketched).  Structure and a
global lexicon are learned on the eval documents themselves; one word type = one slot
inside each window of the given context size.  The corpus-consistent solution is a legal
state at every context size, so a lower final log-probability at a smaller context is a
direct sign that the sampler has not converged; the log-probability is recorded.
-> results11/joint_raw.json    Usage: 05b_joint.py [n_seeds] [lang ...]"""
import json, sys, pathlib, itertools, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, metrics, pipeline, runner
from rolecons.paths import RESULTS

N_SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
LANGS = sys.argv[2:] or ["la_proiel", "it_isdt"]  # the two primary treebanks (4-worker cap)
tune = json.load(open(RESULTS / "hyper.json"))
EV = {n: blind.load(n, "eval") for n in LANGS}


def job(j):
    name, seed, cond = j
    ev = EV[name] if cond == "real" else blind.shuffle_within(EV[name], 100000 + seed)
    us, b = blind.units(ev, "sent")
    masks = blind.repetition_masks(ev)
    rec = {"lang": name, "seed": seed, "cond": cond, "runs": {}}
    for ctx in blind.CONTEXTS:
        f = pipeline.joint(ev, us, b, ctx, tune[name]["blind_rho"], tune[name]["blind_beta"], seed)
        e = metrics.evaluate(f, ev, masks, named=False)
        e["logp"] = float(f["trace"][-50:].mean())
        rec["runs"][f"joint|{ctx}"] = e
    return rec


if __name__ == "__main__":
    t0 = time.time()
    recs = runner.pmap(job, list(itertools.product(LANGS, range(N_SEEDS), ["real", "shuffled"])))
    json.dump({"n_seeds": N_SEEDS, "records": recs, "seconds": time.time() - t0}, open(RESULTS / "joint_raw.json", "w"))
    print("done", len(recs), round(time.time() - t0), "s")
