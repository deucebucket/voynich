#!/usr/bin/env python3
"""Gold-side facts (no blinding, no eval documents):
  * slot mutual information by distance and its fitted geometric decay rate
  * decay rate of the placement kernel fitted by held-out likelihood (struct -> dev)
  * can the SVO / SOV / VSO templates tell the languages apart when the roles are KNOWN?
    (bits per token of each language's gold dev slots under each template)
-> results11/gold_structure.json
"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from rolecons import blind, structure, templates
from rolecons.paths import RESULTS
from rolecons.slots import K, SLOTS
from rolecons.treebanks import TB

RHOS = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9]


def mi(z, sent, d):
    a, b, ok = z[:-d], z[d:], sent[:-d] == sent[d:]
    c = np.bincount(a[ok] * K + b[ok], minlength=K * K).reshape(K, K).astype(float)
    p = c / c.sum()
    ind = p.sum(1, keepdims=True) @ p.sum(0, keepdims=True)
    nz = p > 0
    # Miller-Madow bias correction
    return float((p[nz] * np.log2(p[nz] / ind[nz])).sum() - ((nz.sum() - (p.sum(1) > 0).sum() - (p.sum(0) > 0).sum() + 1) / (2 * c.sum() * np.log(2))))


out = {"rho_grid": RHOS, "languages": {}}
evals = [n for n, t in TB.items() if t[5] == "eval"]
for name in evals:
    s = blind.load(name, "struct")
    zs = structure.gold_slots_for_structure(s["slot"])
    prof = [mi(zs, s["sent"], d) for d in range(1, 9)]
    pos = [(d, m) for d, m in zip(range(1, 9), prof) if m > 0][:4]
    rate = float(np.exp(np.polyfit([d for d, _ in pos], np.log([m for _, m in pos]), 1)[0])) if len(pos) >= 3 else None
    zd, usd, bd = templates.gold_arrays(name, "dev")
    fits = {}
    for rho in RHOS:
        th = templates.own_theta(name, rho)
        fits[str(rho)] = {"dev_bits": structure.gold_bits(zd, usd, bd, th), "mu": th["mu"], "D": structure.dmax_for(rho)}
    best = min(fits, key=lambda r: fits[r]["dev_bits"])
    uni = np.bincount(zs, minlength=K) / len(zs)
    uni_bits = float(-np.log2(uni[zd]).mean())
    tmpl = {}
    for order in templates.POOLS:
        if [m for m in templates.POOLS[order] if m != name]:
            tmpl[order] = structure.gold_bits(zd, usd, bd, templates.template_theta(order, name, 0.0))
    th0 = templates.own_theta(name, 0.0)
    out["languages"][name] = {
        "mi_by_distance_bits": prof, "mi_decay_rate_d1_4": rate,
        "kernel_fit": fits, "kernel_best_rho": float(best),
        "kernel_bits_at_0.90_minus_best": fits["0.9"]["dev_bits"] - fits[best]["dev_bits"],
        "unigram_slot_bits": uni_bits, "own_flow_bits_rho0": fits["0.0"]["dev_bits"],
        "structure_information_bits": uni_bits - fits["0.0"]["dev_bits"],
        "template_gold_bits": tmpl, "template_gold_best": min(tmpl, key=tmpl.get),
        "own_pos_table": {b: dict(zip(SLOTS, np.round(th0["Pos"][i], 3).tolist()))
                          for i, b in enumerate(["first", "second", "middle", "penult", "last"])},
    }
    L = out["languages"][name]
    print(name, "MI d1..4", np.round(prof[:4], 4), "rate", rate and round(rate, 2), "| best rho", best,
          "cost of 0.90:", round(L["kernel_bits_at_0.90_minus_best"], 3), "| info", round(L["structure_information_bits"], 3),
          "| templates", {k: round(v, 3) for k, v in tmpl.items()}, "->", L["template_gold_best"], flush=True)
json.dump(out, open(RESULTS / "gold_structure.json", "w"), indent=1)
