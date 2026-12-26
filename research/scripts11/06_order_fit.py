#!/usr/bin/env python3
"""Which word-order template fits a blinded text?  For each language, seed and condition:
fit type->slot on 80% of the eval documents with the structure clamped to a template
(SVO / SOV / VSO from OTHER languages), learned freely ("free"), or the language's own
gold flow ("own", reference only), then score the held-out 20%: bits per token gained
over a unigram model.  -> results11/order_fit_raw.json
Usage: 06_order_fit.py [n_seeds] [lang ...]"""
import json, sys, pathlib, itertools, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, pipeline, runner, templates
from rolecons.paths import RESULTS
from rolecons.treebanks import TB

N_SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
# la_llct and es_ancora are left out to fit the 4-worker cap (30 seeds kept)
LANGS = sys.argv[2:] or [n for n, t in TB.items() if t[5] == "eval" and n not in ("la_llct", "es_ancora")]
tune = json.load(open(RESULTS / "hyper.json"))
EV = {n: blind.load(n, "eval") for n in LANGS}
TH = {n: {**{o: templates.template_theta(o, n, 0.0) for o in templates.POOLS}, "own": templates.own_theta(n, 0.0), "free": None}
      for n in LANGS}


def job(j):
    name, seed, cond, flow = j
    ev = EV[name] if cond == "real" else blind.shuffle_within(EV[name], 300000 + seed)
    th = TH[name][flow]
    r = pipeline.heldout_gain(ev, ev["sent"], 0.0 if th is not None else tune[name]["blind_rho"],
                              tune[name]["blind_beta"], seed, theta=th, split_seed=seed)
    tr, f = r["train"], r["fit"]
    ok = tr["slot"] >= 0
    acc = float((f["z"][ok] == tr["slot"][ok]).mean()) if th is not None else None
    return {"lang": name, "seed": seed, "cond": cond, "flow": flow, "gain_bits": r["gain_bits"],
            "scored_share": r["scored_share"], "named_acc_train": acc}


if __name__ == "__main__":
    t0 = time.time()
    recs = runner.pmap(job, list(itertools.product(LANGS, range(N_SEEDS), ["real", "shuffled"], ["SVO", "SOV", "VSO", "free", "own"])))
    json.dump({"n_seeds": N_SEEDS, "records": recs}, open(RESULTS / "order_fit_raw.json", "w"))
    print("done", len(recs), round(time.time() - t0), "s")
