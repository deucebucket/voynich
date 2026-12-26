"""Gold structures ("flows") and word-order templates.

A language's own flow is fitted on the gold slots of its struct split.  An order-class
template pools the struct splits of the member languages (equal token caps) and never
includes the language it is going to be tested on.  Class membership follows the order
MEASURED in the treebank's own dependency trees (results11/build_log.json), not the
textbook label: Arabic-PADT measures SVO 54% / VSO 36% and Latin is mixed, so neither is a
template member.
"""
import numpy as np
from . import blind, structure

POOLS = {
    "SVO": ["it_isdt", "it_vit", "en_ewt", "es_ancora"],
    "SOV": ["hi_hdtb", "ko_kaist", "tr_boun", "ja_gsd"],
    "VSO": ["ga_idt", "cy_ccg"],
}
CAP = 40000
_cache = {}


def gold_arrays(name, split="struct", cap=None):
    key = (name, split, cap)
    if key not in _cache:
        c = blind.load(name, split)
        n = len(c["w"]) if cap is None else min(cap, len(c["w"]))
        us, b = blind.units(c, "sent")
        _cache[key] = (structure.gold_slots_for_structure(c["slot"])[:n], us[:n], b[:n])
    return _cache[key]


def own_theta(name, rho):
    z, us, b = gold_arrays(name)
    return structure.fit_gold(z, us, b, rho, blind.NBINS)


def template_theta(order, exclude, rho):
    zs, uss, bs, off = [], [], [], 0
    for m in POOLS[order]:
        if m == exclude:
            continue
        z, us, b = gold_arrays(m, cap=CAP)
        zs.append(z); uss.append(us + off); bs.append(b)
        off += len(z)
    return structure.fit_gold(np.concatenate(zs), np.concatenate(uss), np.concatenate(bs), rho, blind.NBINS)


def theta_to_json(th):
    return {"A": np.asarray(th["A"]).round(5).tolist(), "Pos": np.asarray(th["Pos"]).round(5).tolist(),
            "mu": round(float(th["mu"]), 5), "rho": th["rho"]}
