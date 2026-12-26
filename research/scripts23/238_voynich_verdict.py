"""Apply the Voynich pass rule to the variants that were run.  Writes results23/voynich.json."""
import json, sys, pathlib, os
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23 import aggregate as ag, variants, plan
from sf23.paths import RESULTS, RAW

gate = json.load(open(RESULTS / "method_pass.json"))
ctrl = json.load(open(RESULTS / "controls.json"))["cells"]
passed = {tuple(p) for p in gate["passed"]}
path = RAW / "voynich.jsonl"
cells, errors = ag.load(path) if os.path.exists(path) else ({}, [])
out, not_run, incomplete = {}, [], []
for U, S, R, P, H in variants.voynich_variants():
    name, cs = f"{U}+{S}+{R}+{P}+{H}", variants.CONTROL_SPLIT[H]
    if (U, S, R, P, cs) not in passed:
        not_run.append(name)
        continue
    p = plan.PNUM[P]
    get = lambda cond, pp=p: cells.get(("voy", U, S, R, pp, H, cond), {})
    real, base = get("real"), get("real", 0)
    nulls = {"within_line": get("wl"), "within_page": get("wp"), "timm": get("timm")}
    if min([len(real), len(base)] + [len(v) for v in nulls.values()]) < plan.SEEDS:
        incomplete.append(name)
        continue
    tests = {score: {n: ag.versus(real, c, m, m != "held") for n, c in nulls.items()}
             for score, m in (("fit", "held"), ("frame", "frame"), ("stability", "stab"))}
    drop, cap = ag.summary(real)["drop"][0], ctrl[f"{U}+{S}+{R}+{P}@{cs}"]["largest_control_drop"]
    checks = {score: all(t["beats"] for t in tests[score].values()) for score in tests}
    checks["drop"] = bool(drop <= cap)
    cell = {"variant": [U, S, R, P, H], "control_split": cs, "real": ag.summary(real), "baseline": ag.summary(base),
            "nulls": {n: ag.summary(c) for n, c in nulls.items()}, "tests": tests,
            "fit_vs_baseline": ag.r4(ag.paired(real, base, "held")),
            "drop": drop, "largest_control_drop": cap, "checks": checks, "holds": all(checks.values())}
    ww = get("ww")
    if ww:
        cell["diagnostic_word_shuffle"] = {"fit": ag.versus(real, ww, "held"), "frame": ag.versus(real, ww, "frame", True),
                                           "stab": ag.versus(real, ww, "stab", True)}
    out[name] = cell

# H1 vs H2/H3 reading, per (U, S, R, P)
reading = {}
for U, S, R, P in variants.method_variants():
    hs = {H: out.get(f"{U}+{S}+{R}+{P}+{H}", {}).get("holds") for H in variants.AXES["H"]}
    if hs["H1"] is None and all(v is None for v in hs.values()):
        continue
    if hs["H1"] and hs["H2"] and hs["H3"]:
        r = "holds across sections and Currier languages"
    elif hs["H1"] and (hs["H2"] is False or hs["H3"] is False):
        r = "holds within a dialect/section only"
    elif hs["H1"]:
        r = "holds on H1; H2/H3 not run (method failed on the block split)"
    else:
        r = "does not hold"
    reading[f"{U}+{S}+{R}+{P}"] = {"holds": hs, "reading": r}
meta = {"seeds": plan.SEEDS, "variants_run": len(out), "variants_not_run_method_failed": len(not_run),
        "variants_holding": sum(c["holds"] for c in out.values()), "jobs_with_errors": len(errors), "incomplete": incomplete}
(RESULTS / "voynich.json").write_text(json.dumps({"meta": meta, "cells": out, "reading": reading, "not_run": not_run}, indent=1))
print(json.dumps(meta))
for n, c in out.items():
    print(n, "HOLDS" if c["holds"] else "no", c["checks"])
