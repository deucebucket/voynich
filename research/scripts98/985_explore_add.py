#!/usr/bin/env python3
"""Round 98, exploratory (post hoc, not preregistered): how the preregistered spelling-vs-set classifier labels
the negative controls ADD (free stem-independent prefix at FIT rates, applied to any line-start word, also to
words that already begin with a prefix unit) and LEX-freq, per prefix set, EVAL. -> results98/explore_add.json"""
import json, pathlib, importlib.util, collections, statistics as st
HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("v98", HERE / "984_verdict.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)
out = {}
for ps in ("PFX4", "PFX6"):
    sims = json.load(open(V.RES / f"models_{ps}.json"))["sims"]
    D = V.dists(sims, "cal", "eval")
    out[ps] = {}
    for kind in ("ADD", "LEX_freq", "SPELL10", "shuffled"):
        rows = sims[f"{kind}|ctl|eval"]
        lab = collections.Counter(V.classify(r["measures"], D)["spelling_vs_set"] for r in rows)
        out[ps][kind] = {"labels": dict(lab), "median_M3": st.median(r["measures"]["M3"] for r in rows),
                         "median_M4": st.median(r["measures"]["M4"] for r in rows), "median_R": st.median(r["R"] for r in rows)}
        print(ps, kind, out[ps][kind])
json.dump(out, open(V.RES / "explore_add.json", "w"), indent=1)
