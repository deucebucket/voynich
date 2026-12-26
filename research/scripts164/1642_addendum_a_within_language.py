#!/usr/bin/env python3
"""Round 164 Addendum A (A2): within-language PC-GENRE-SEPARATION-WL (controls only; no Voynich data touched).

Reads the cached genre S-blocks (results164/work/sblocks_texts.json, written by `1641_proposal_w.py controls`) and
the main-prereg class samples (results164/controls_164.json), runs three same-language separation tests with the
round-164 classifier, and writes results164/addendum_a_within_language.json.
"""
import importlib
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(HERE))
W = importlib.import_module("1641_proposal_w")


def main():
    rows = json.load(open(W.WORK / "sblocks_texts.json"))
    tb = W.text_sblocks()
    cls = {c: [rows[t][i] for t, i in W.class_sample(tb, c, 164000 + ci)] for ci, c in enumerate(W.CLASSES)}
    rng1, rng2 = random.Random(164801), random.Random(164802)
    en_i = rows["FORME_OF_CURY"] + rows["MASTER_OF_GAME"]
    en_t = rng1.sample(rows["MANDEVILLE"], len(en_i))
    it_i = rows["CENNINI"]
    it_t = rng2.sample(rows["MILIONE"], len(it_i))
    tests = {}
    spec = [("WL_EN", en_i, en_t, "INSTRUCTION_EN", "TRAVEL_EN"), ("WL_IT", it_i, it_t, "INSTRUCTION_IT", "TRAVEL_IT"),
            ("WL_LA", cls["WOMENS_MED"], cls["GENERIC"], "WOMENS_MED", "GENERIC")]
    for k, (name, a, b, la, lb) in enumerate(spec):
        r = a + b
        y = [la] * len(a) + [lb] * len(b)
        tests[name] = W.sep_test(r, y, W.FULL, 164500 + k)
        tests[name]["struct_only"] = W.sep_test(r, y, W.STRUCT, 164600 + k)
        tests[name]["n_per_class"] = [len(a), len(b)]
    names = list(tests)
    for n, ph in zip(names, W.holm([tests[n]["p"] for n in names])):
        tests[n]["p_holm"] = ph
        tests[n]["pass"] = bool(tests[n]["acc"] >= 0.80 and ph < W.ALPHA)
    out = {"round": 164, "addendum": "A2", "tests": tests, "pass": all(t["pass"] for t in tests.values())}
    W.jdump(out, W.OUT / "addendum_a_within_language.json")
    W.log({n: (round(t["acc"], 3), t["p_holm"], round(t["struct_only"]["acc"], 3)) for n, t in tests.items()}, "pass", out["pass"])


if __name__ == "__main__":
    main()
