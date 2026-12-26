#!/usr/bin/env python3
"""Phase 3 main run: accuracy / V-measure / posterior entropy against context size.

For every language, seed (>= 30) and condition (real text / words shuffled inside each
paragraph) the WHOLE pipeline is run:
  stage A  learn the flow without gold on the struct documents (blind), and fit the gold
           flow on the same documents (own)
  stage B  solve the eval documents as separate puzzles at context = sentence, paragraph,
           document, corpus, with the flow clamped and no lexicon (regime P), with and
           without the repetition prior
-> results11/ladder_raw.json (one record per language x seed x condition)
Usage: 05_ladder.py [n_seeds] [lang ...]
"""
import json, sys, pathlib, itertools, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, metrics, pipeline, runner, structure, baselines
from rolecons.paths import RESULTS
from rolecons.treebanks import TB

N_SEEDS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
LANGS = sys.argv[2:] or [n for n, t in TB.items() if t[5] == "eval"]
STRUCT_CAP = 60000
tune = json.load(open(RESULTS / "hyper.json"))
EV = {n: blind.load(n, "eval") for n in LANGS}
ST = {}
for n in LANGS:
    s = blind.load(n, "struct")
    if len(s["w"]) > STRUCT_CAP:
        last_doc = s["doc"][STRUCT_CAP]
        s = pipeline.sub(s, s["doc"] <= last_doc)
    ST[n] = s


def job(j):
    name, seed, cond = j
    ev, st = EV[name], ST[name]
    if cond == "shuffled":
        ev, st = blind.shuffle_within(ev, 100000 + seed), blind.shuffle_within(st, 200000 + seed)
    us_e, b_e = blind.units(ev, "sent")
    us_s, b_s = blind.units(st, "sent")
    masks = blind.repetition_masks(ev)
    t = tune[name]
    A = pipeline.learn_flow(st, us_s, b_s, t["blind_rho"], t["blind_beta"], seed)
    zA = A["z"].astype(np.int64)
    gs = structure.gold_slots_for_structure(st["slot"])
    own = structure.fit_gold(gs, us_s, b_s, t["own_rho"], blind.NBINS)
    sok = st["slot"] >= 0
    rec = {"lang": name, "seed": seed, "cond": cond, "runs": {},
           "stageA_m1_struct": metrics.many_to_one(zA[sok], st["slot"][sok].astype(np.int64))}
    gold = ev["slot"].astype(np.int64)
    ok = gold >= 0
    for ctx in blind.CONTEXTS:
        for model, theta, named, lab in (("blind", A["theta"], False, zA), ("own", own, True, gs)):
            for rep in (False, True):
                tab = pipeline.repetition_table(st, lab, ctx) if rep else None
                f = pipeline.puzzle(ev, us_e, b_e, ctx, theta, seed, gprior_table=tab)
                e = metrics.evaluate(f, ev, masks, named)
                pred = f["marg"].argmax(1).astype(np.int64)
                e["kappa_cross_par"] = metrics.cross_window_kappa(pred, ev["w"], ev["par"])
                rec["runs"][f"{model}{'+rep' if rep else ''}|{ctx}"] = e
    return rec


if __name__ == "__main__":
    t0 = time.time()
    base = {n: baselines.all_baselines(EV[n], ST[n]) for n in LANGS}
    jobs = list(itertools.product(LANGS, range(N_SEEDS), ["real", "shuffled"]))
    recs = runner.pmap(job, jobs)
    tag = "" if N_SEEDS >= 30 and len(sys.argv) <= 2 else "_partial_" + "_".join([str(N_SEEDS)] + LANGS)
    json.dump({"n_seeds": N_SEEDS, "struct_cap": STRUCT_CAP, "baselines": base, "records": recs,
               "seconds": time.time() - t0}, open(RESULTS / f"ladder_raw{tag}.json", "w"))
    print("done", len(recs), "records", round(time.time() - t0), "s")
