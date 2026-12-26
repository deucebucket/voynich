"""Apply the method pass rule to the control runs.  Writes results23/controls.json (every
number per variant, split and language) and results23/method_pass.json (the gate)."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23 import aggregate as ag, variants, plan
from sf23.paths import RESULTS, RAW

cells, errors = ag.load(RAW / "controls.jsonl")
out, passed, incomplete = {}, [], []
for U, S, R, P in variants.method_variants():
    p = plan.PNUM[P]
    for H in ("H1", "HB"):
        name = f"{U}+{S}+{R}+{P}@{H}"
        langs = {}
        for lang in plan.LANGS:
            real, wl, base = cells.get((lang, U, S, R, p, H, "real"), {}), cells.get((lang, U, S, R, p, H, "wl"), {}), cells.get((lang, U, S, R, 0, H, "real"), {})
            ww = cells.get((lang, U, S, R, p, H, "ww"), {})
            if min(len(real), len(wl), len(base)) < plan.SEEDS:
                incomplete.append([name, lang, len(real), len(wl), len(base)])
            if not real or not wl or not base:
                continue
            c = {
                "fit_vs_shuffle": ag.versus(real, wl, "held"),
                "fit_vs_baseline": ag.r4(ag.paired(real, base, "held")),
                "frame_vs_shuffle": ag.versus(real, wl, "frame", True),
                "frame_vs_baseline": ag.r4(ag.paired(real, base, "frame")),
                "stab_vs_shuffle": ag.versus(real, wl, "stab", True),
                "gold_vs_baseline": ag.r4(ag.paired(real, base, "gold_ari")) if U in ("U1", "U4") else "not applicable (sub-word units)",
            }
            checks = {
                "fit": c["fit_vs_shuffle"]["beats"] and ag.above(c["fit_vs_baseline"]),
                "frame": c["frame_vs_shuffle"]["beats"] and ag.above(c["frame_vs_baseline"]),
                "stability": c["stab_vs_shuffle"]["beats"],
                "gold": ag.above(c["gold_vs_baseline"]) if U in ("U1", "U4") else True,
            }
            langs[lang] = {"real": ag.summary(real), "shuffle_within_line": ag.summary(wl), "baseline": ag.summary(base),
                           "tests": c, "checks": checks, "pass": all(checks.values())}
            if ww:
                langs[lang]["diagnostic_word_shuffle"] = {"fit": ag.versus(real, ww, "held"), "frame": ag.versus(real, ww, "frame", True),
                                                          "stab": ag.versus(real, ww, "stab", True)}
        n_pass = sum(v["pass"] for v in langs.values())
        drops = [v["real"]["drop"][0] for v in langs.values()]
        out[name] = {"variant": [U, S, R, P], "split": H, "languages": langs, "languages_passing": n_pass,
                     "method_pass": n_pass >= 2, "largest_control_drop": max(drops) if drops else None,
                     "checks_passing_by_language": {l: [k for k, ok in v["checks"].items() if ok] for l, v in langs.items()}}
        if n_pass >= 2:
            passed.append([U, S, R, P, H])

meta = {"seeds": plan.SEEDS, "z_min": ag.Z_MIN, "jobs_with_errors": len(errors), "incomplete_cells": incomplete,
        "n_cells": len(out), "n_method_pass": len(passed)}
(RESULTS / "controls.json").write_text(json.dumps({"meta": meta, "cells": out}, indent=1))
(RESULTS / "method_pass.json").write_text(json.dumps({"meta": meta, "passed": passed}, indent=1))
print(json.dumps(meta)[:600])
for name, c in out.items():
    print(name, "PASS" if c["method_pass"] else "fail", c["checks_passing_by_language"])
