#!/usr/bin/env python3
"""Which unit is the 'sentence'?  Same held-out score as the order fit, structure learned
freely, with the unit boundaries taken from (a) the true sentences, (b) pseudo-lines:
each paragraph wrapped at the language's mean sentence length, (c) whole paragraphs.
-> results11/unit_fit_raw.json   Usage: 07_unit_fit.py [n_seeds] [lang ...]"""
import json, sys, pathlib, itertools, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, pipeline, runner
from rolecons.paths import RESULTS
from rolecons.treebanks import TB

N_SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
# six languages to fit the 4-worker cap (30 seeds kept)
LANGS = sys.argv[2:] or ["la_proiel", "la_ittb", "it_isdt", "it_old", "hi_hdtb", "ga_idt"]
tune = json.load(open(RESULTS / "hyper.json"))
EV = {n: blind.load(n, "eval") for n in LANGS}


def unit_ids(c, unit):
    if unit == "pseudo":
        width = max(2, int(round(len(c["w"]) / (c["sent"].max() + 1))))
        return blind.pseudo_lines(c, width)
    return c[unit]


def job(j):
    name, seed, cond, unit = j
    ev = EV[name] if cond == "real" else blind.shuffle_within(EV[name], 400000 + seed)
    r = pipeline.heldout_gain(ev, unit_ids(ev, unit), tune[name]["blind_rho"], tune[name]["blind_beta"], seed, split_seed=seed)
    return {"lang": name, "seed": seed, "cond": cond, "unit": unit, "gain_bits": r["gain_bits"]}


if __name__ == "__main__":
    t0 = time.time()
    recs = runner.pmap(job, list(itertools.product(LANGS, range(N_SEEDS), ["real", "shuffled"], ["sent", "pseudo", "par"])))
    json.dump({"n_seeds": N_SEEDS, "records": recs}, open(RESULTS / "unit_fit_raw.json", "w"))
    print("done", len(recs), round(time.time() - t0), "s")
