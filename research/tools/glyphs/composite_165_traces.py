#!/usr/bin/env python3
"""Amendment 1 of results30/canon/PREREG_composite_165.md (independent review 3, PR #379); exploratory.
The composite search of composite_165.py on every @165 trace (head+stem = v2 svg; head+stem+foot; old partial-diagonal trace
for reference), null (a) per trace, and the 'is @165 special among the 23 single-example glyphs' pass condition.
Run after composite_165.py (reuses its checkpoints for the 22 other single-example targets).  Writes composite_165/traces.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import composite_165 as C

def main():
    keys, marks = C.setup(); j93 = keys.index("hudd.93"); dmask = C.svgm("d")
    am = C.PH.at165_masks()
    traces = {"head_stem": C.svgm("at165"), "head_stem_foot": am["corrected_head_stem_foot"], "partial_diagonal_reference": am["without_diagonal"]}
    NP = C.T.null_pool(); letters = [p["shape"].mask for p in NP]; lkeys = [p["key"] for p in NP]
    mk8 = {fast: C.T.DB([C.Shape(C.T.orient(m, o)) if not fast else C.Shape(C.T.orient(C.PH.fasthand(C.Shape(m).mask), o)) for m in marks for o in range(8)]) for fast in (False, True)}
    main = json.load(open(C.OUT / "composite_165.json"))
    others = {}
    for t in C.SINGLE_EX:
        r = json.load(open(C.WORK / ("null_c_" + t + ".json"))); others[t] = r
    out = dict(meta=dict(exploratory=True, prereg="results30/canon/PREREG_composite_165.md, amendment 1", review="PR #379",
                         special_rule="per mode: trace at position <= 2 of 23 on best composite D AND Hudd 93's composite rank for the trace better than for >= 20 of 22 others (position <= 3)",
                         alternative="v101 codes @165 like the final glyph of `dam` on the same line; @165 ends `cho`+@165; tested in issue #376, not here"), traces={})
    for name, tm in traces.items():
        r = C.run_search("main_165_d" if name == "head_stem" else "trace_" + name, tm, dmask, marks, keys)
        ra = C.run_search("null_a_letters" if name == "head_stem" else "null_a_letters_" + name, tm, dmask, letters, lkeys)
        C.G["target"] = C.Target(tm, None); ss = C.single_scores(tm, mk8)
        e = {}
        for mode, k, fast in (("clean", "clean", False), ("fast_hand", "fast", True)):
            sc = np.array(r[k]); L = np.array(ra[k]); d93 = float(sc[j93]); rk = C.rank_of(sc, j93)
            ob = np.array([min(others[t][k]) for t in C.SINGLE_EX]); orank = np.array([C.rank_of(others[t][k], j93) for t in C.SINGLE_EX])
            pos_best = int((ob < sc.min()).sum()) + 1; pos_rank = int((orank < rk).sum()) + 1
            pc_pass = main["positive_control"]["pass_clean" if mode == "clean" else "pass_fast"]
            cond = dict(pc_pass=pc_pass, rank_top5pct=rk <= 24, p_a_lt_05=float((1 + (L <= d93).sum()) / (1 + len(L))) < .05,
                        special=(pos_best <= 2 and pos_rank <= 3))
            if name == "head_stem": cond["p_b_lt_05"] = main["null_b_glyph_for_d"][mode]["p_b"] < .05
            e[mode] = dict(hudd93_D=d93, hudd93_rank_of_488=rk, hudd93_params=r[k + "_params"][j93], best_mark=keys[int(sc.argmin())], best_D=float(sc.min()),
                           single_mark_hudd93_rank=C.rank_of(ss[fast], j93), single_best_D=float(ss[fast].min()),
                           p_a=float((1 + (L <= d93).sum()) / (1 + len(L))), letters_median=float(np.median(L)), marks_median=float(np.median(sc)),
                           special=dict(best_composite_position_of_23=pos_best, others_best_mean=float(ob.mean()), others_best_sd=float(ob.std()),
                                        hudd93_rank_position_of_23=pos_rank, others_rank93_mean=float(orank.mean()), others_rank93_sd=float(orank.std()),
                                        others_rank93=dict(zip(C.SINGLE_EX, orank.tolist()))),
                           conditions=cond, all_pass=all(cond.values()) and name != "partial_diagonal_reference")
        out["traces"][name] = e
    out["verdict"] = {n: ("closer than chance and specific (exploratory)" if all(out["traces"][n][m]["all_pass"] for m in ("clean", "fast_hand")) else "not supported")
                      for n in traces if n != "partial_diagonal_reference"}
    (C.OUT / "traces.json").write_text(json.dumps(out, indent=1)); C.log("traces written", out["verdict"])

if __name__ == "__main__":
    main()
