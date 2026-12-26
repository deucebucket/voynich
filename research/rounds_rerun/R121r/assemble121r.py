#!/usr/bin/env python3
"""Assemble rerun 121r: results121r/work/*.jsonl (+ r170 / r150 files) -> results121r/eval_121r.json.
Gates and verdict as registered in PREREG121R_LEAF_TURN_FIXED_NULL.md."""
import collections
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE))
from lib_r10 import nulls as N, results as W, gates as GT  # noqa: E402

RES = BASE / "results121r"
WORK = RES / "work"
TIDS = ("zl", "it", "rf")
CELLS = ("all", "1", "2", "3")
CONTROLS = ("latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted", "timm_generated",
            "voynich_shuffled")
LANG = CONTROLS[:5]
PLANT_Q = (0.0, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16)
R121_EFFECT = 1.0754


def load(name):
    out = {}
    for line in open(WORK / f"{name}.jsonl"):
        if line.strip():
            r = json.loads(line)
            out[tuple(r["job"])] = r["res"]
    return out


def stratum(c):
    return "all" if c == "all" else f"hand={c}"


def record(r, kind="within_stratum_page_permutation"):
    rec = N.summarize(r["_obs_turn"], r["_null_turn"], "greater", kind, 150, min_draws=200)
    rec.update({k: r[k] for k in ("n_turns", "turn_whole", "turn_z", "turn_p", "n_facings", "facing_whole",
                                  "facing_z", "facing_p")})
    return rec


def main():
    main_ = load("main")
    ctrl = load("ctrl")
    power = load("power")
    G = GT.GateSet("121r")
    cells, holm_idx, extra = [], [], {"old_vs_new": {}, "controls_summary": {}, "heterogeneity": {}}
    for tid in TIDS:
        for c in CELLS:
            R = main_[("voy", tid, c)]
            rec = record(R["fixed"])
            rec["original_function"] = R["original"]
            rec["duplicated_pages_in_original_page_list"] = R["duplicated_pages"]
            cell = {"transcription": tid, "carving": "glyph", "spaces": "split", "view": "running",
                    "stratum": stratum(c), "statistic": "r121_turn_pair_rate", "n_items": R["n_tokens"]}
            cell.update(rec)
            if tid == "zl":
                holm_idx.append(len(cells))
                cell["controls"] = {}
                for name in CONTROLS:
                    s0 = ctrl[("ctrl", name, 0)][c]
                    cell["controls"][name] = N.summarize(s0["_obs_turn"], s0["_null_turn"], "greater",
                                                          "within_stratum_page_permutation", 150, min_draws=200)
            cells.append(cell)
            extra["old_vs_new"][f"{tid}/{c}"] = {"original": R["original"],
                                                 "fixed": {k: R["fixed"][k] for k in R["original"]},
                                                 "n_perm": R["n_perm"], "duplicated_pages": R["duplicated_pages"]}
        # heterogeneity over hands (fixed)
        hs = [main_[("voy", tid, h)]["fixed"] for h in ("1", "2", "3")]
        e = np.array([h["turn_whole"] - 1 for h in hs])
        se = np.array([np.std(h["_null_turn"]) / np.mean(h["_null_turn"]) for h in hs])
        w = 1 / se ** 2
        Q = float(np.sum(w * (e - np.sum(w * e) / np.sum(w)) ** 2))
        extra["heterogeneity"][tid] = {"Q": Q, "df": 2, "p_parametric": math.exp(-Q / 2)}
    for k in (("lib10", 300), ("lib10", 5000)):
        R = main_[k]
        extra["old_vs_new"][f"lib10_10b/all/{k[1]}perm_seed1500"] = {
            "original": R["original"], "fixed": {kk: R["fixed"][kk] for kk in R["original"]},
            "duplicated_pages": R["duplicated_pages"]}
    adj = N.holm([cells[i]["p_emp"] for i in holm_idx])
    for i, pa in zip(holm_idx, adj):
        cells[i]["p_holm"] = pa
        cells[i]["holm_family_size"] = len(holm_idx)

    # ---------------- controls
    voy = {c: main_[("voy1000", c)]["fixed"] for c in CELLS}          # ADDENDUM121R_A
    for name in CONTROLS:
        rows = [ctrl[("ctrl", name, s)] for s in range(30)]
        summ = {}
        for c in CELLS:
            tp = sum(1 for r in rows if r[c]["turn_p"] < 0.05)
            fp = sum(1 for r in rows if r[c]["facing_p"] < 0.05)
            summ[c] = {"turn_p_lt_05": tp, "facing_p_lt_05": fp,
                       "mean_turn_whole": float(np.mean([r[c]["turn_whole"] for r in rows])),
                       "mean_facing_whole": float(np.mean([r[c]["facing_whole"] for r in rows]))}
            if name == "voynich_shuffled":
                same = sum(1 for r in rows if abs(r[c]["turn_whole"] - voy[c]["turn_whole"]) <= 1e-12
                           and abs(r[c]["facing_whole"] - voy[c]["facing_whole"]) <= 1e-12
                           and abs(r[c]["_obs_turn"] - voy[c]["_obs_turn"]) <= 1e-12)
                old_ref = main_[("voy1000", c)]["original"]
                same_old = sum(1 for r in rows if r[c]["original"]["turn_whole"] == old_ref["turn_whole"]
                               and r[c]["original"]["turn_p"] == old_ref["turn_p"])
                summ[c]["identical_fixed"] = same
                summ[c]["identical_original"] = same_old
                G.record(f"INV {stratum(c)}", same == 30, value=same, threshold="30/30 identical", run=f"zl/{c}")
        extra["controls_summary"][name] = summ
        if name in LANG:
            G.record(f"NC-LANG {name}", summ["all"]["turn_p_lt_05"] <= 5, value=summ["all"]["turn_p_lt_05"],
                     threshold="turn_p<0.05 in <= 5/30 (full book)", run="zl/all")
        if name == "timm_generated":
            v = (summ["all"]["turn_p_lt_05"], summ["all"]["facing_p_lt_05"])
            G.record("TIMM-REF", v[0] >= 27 and v[1] >= 27, value=v,
                     threshold="turn and facing p<0.05 each >= 27/30 (full book)", run="zl/all")

    # ---------------- power
    pw = {}
    for c in CELLS:
        rr = {}
        for q in PLANT_Q:
            res = [power[("power", c, q, s)] for s in range(30)]
            rr[str(q)] = {"detect": sum(1 for r in res if r["turn_p"] < 0.05) / 30,
                          "median_turn_whole": float(np.median([r["turn_whole"] for r in res])),
                          "turn_whole": [r["turn_whole"] for r in res], "n_seeds": 30}
        pw[stratum(c)] = rr
        G.record(f"PC-R121 FP q=0 {stratum(c)}", rr["0.0"]["detect"] * 30 <= 5 + 1e-9, value=rr["0.0"]["detect"],
                 threshold="<= 5/30 at q = 0", run=f"zl/{c}")
        qs = [q for q in PLANT_Q if q > 0 and rr[str(q)]["median_turn_whole"] >= R121_EFFECT]
        qg = qs[0] if qs else None
        val = rr[str(qg)]["detect"] if qg is not None else None
        name = "PC-R121 full book" if c == "all" else f"P-R121-HAND {c}"
        G.record(name, bool(val is not None and val >= 0.9), value={"q": qg, "detect": val},
                 threshold=">= 27/30 at smallest q with median turn_whole >= 1.0754", run=f"zl/{c}")
    verdict = G.verdict()
    gp = {g: v["passed"] for g, v in verdict["gates"].items()}

    # ---------------- verdict (prereg section 5)
    zl = {c: cells[holm_idx[i]] for i, c in enumerate(CELLS)}
    ctrl_ok_all = gp["INV all"] and all(gp[f"NC-LANG {n}"] for n in LANG) and gp["TIMM-REF"] \
        and gp["PC-R121 FP q=0 all"] and gp["PC-R121 full book"]
    rep = {t: (main_[("voy", t, "all")]["fixed"]["turn_whole"] > 1 and main_[("voy", t, "all")]["fixed"]["turn_p"] < 0.05)
           for t in ("it", "rf")}
    if not ctrl_ok_all:
        v_all = "BLIND"
    elif zl["all"]["p_holm"] < 0.05 and all(rep.values()):
        v_all = "REPLICATES"
    elif zl["all"]["p_holm"] >= 0.05:
        v_all = "DOES_NOT_REPLICATE"
    else:
        v_all = "NARROWER"
    per_hand = {}
    for h in ("1", "2", "3"):
        powered = gp[f"P-R121-HAND {h}"] and gp[f"PC-R121 FP q=0 hand={h}"] and gp[f"INV hand={h}"]
        sig = zl[h]["p_holm"] < 0.05
        reph = all(main_[("voy", t, h)]["fixed"]["turn_whole"] > 1 and main_[("voy", t, h)]["fixed"]["turn_p"] < 0.05
                   for t in ("it", "rf"))
        per_hand[h] = {"powered": powered, "p_holm": zl[h]["p_holm"], "replicated_it_rf": reph,
                       "status": ("present" if (powered and sig) else
                                  "descriptive (power gate failed)" if not powered else "not significant")}
    extra["verdicts"] = {"full_book": v_all, "replication_it_rf": rep, "per_hand": per_hand}

    # ---------------- uses U5 (R170), U3 (R150), U2 (R121 own code)
    p170 = RES / "r170_leafturn_fixed.json"
    if p170.exists():
        extra["u5_r170"] = summarize_r170(json.loads(p170.read_text()))
    p150 = RES / "r150_regen.json"
    if p150.exists():
        extra["u3_r150"] = json.loads(p150.read_text())
    extra["u2_r121_own_code"] = check_r121_own()

    doc = W.document("121r", "rounds_rerun/R121r/PREREG121R_LEAF_TURN_FIXED_NULL.md", cells,
                     config={"transcriptions": TIDS, "cells": CELLS, "n_perm": {"zl/all": 5000, "other": 2000},
                             "control_n_perm": 1000, "plant_q": PLANT_Q, "seed": 150},
                     power={"r121_plant": pw}, gates=verdict, extra=extra,
                     notes=["Fixed detector: lib_r10/leafturn.py (scripts150 function with the page list deduplicated).",
                            "Control records on ZL cells hold control seed 0 with its 1,000 permutation draws."])
    out = RES / "eval_121r.json"
    out.unlink(missing_ok=True) if "--overwrite" in sys.argv else None
    W.write(out, doc)
    print(json.dumps({"verdicts": extra["verdicts"], "gates": gp}, indent=1))


def summarize_r170(d):
    def gates(rows):
        nc = rows["NC-LT"]
        one = rows["PC-LT-ONE"]
        allp = rows["PC-LT-ALL"]
        mix = rows["PC-POOLED-MIX"]
        verdict = lambda o: ("NOT_PRESENT" if o["pooled"]["p"] >= 0.01 else
                             "PRESENT_HOMOGENEOUS" if o["p_Q"] > 0.05 else "PRESENT_HETEROGENEOUS")
        return {"NC-LT stratified FP (pooled p<0.01)": sum(o["pooled"]["p"] < 0.01 for o in nc),
                "NC-LT per-hand p<0.05": [sum(o["hands"][h]["p"] < 0.05 for o in nc) for h in ("H1", "H2", "H3")],
                "PC-LT-ONE PRESENT_HETEROGENEOUS": sum(verdict(o) == "PRESENT_HETEROGENEOUS" for o in one),
                "PC-LT-ALL PRESENT_HOMOGENEOUS": sum(verdict(o) == "PRESENT_HOMOGENEOUS" for o in allp),
                "PC-POOLED-MIX unstratified p<0.01": sum(o["pooled_unstratified"]["p"] < 0.01 for o in mix),
                "PC-POOLED-MIX stratified p<0.01": sum(o["pooled"]["p"] < 0.01 for o in mix)}
    ctrl = {k: [d["controls"][str(s)][k] for s in range(30)] for k in ("NC-LT", "PC-LT-ONE", "PC-LT-ALL", "PC-POOLED-MIX")}
    lad = {}
    for k in d["ladder"]["0"]:
        rows = [d["ladder"][str(s)][k] for s in range(30)]
        lad[k] = {"pooled_p_lt_01": sum(o["pooled"]["p"] < 0.01 for o in rows),
                  "pQ_le_05": sum(o["p_Q"] <= 0.05 for o in rows),
                  "hand_p_lt_05": [sum(o["hands"][h]["p"] < 0.05 for o in rows) for h in ("H1", "H2", "H3")]}
    old_pub = json.load(open(BASE / "results170" / "leafturn_controls.json"))
    return {"real_fixed": d["real_fixed"], "real_original": d["real_original"],
            "controls_fixed": gates(ctrl), "controls_published": gates(old_pub), "ladder_fixed": lad}


def check_r121_own():
    sys.path.insert(0, str(BASE / "scripts121"))
    import importlib
    P = importlib.import_module("1211_controls_pilot")
    d = P.load_voynich_pages_and_meta()
    dup_pages = len(d["pages"]) != len(set(d["pages"]))
    dup_strata = any(len(v) != len(set(v)) for v in d["strata_qhl"].values())
    return {"pages": len(d["pages"]), "duplicate_pages": dup_pages, "duplicate_in_strata": dup_strata,
            "affected_by_738": bool(dup_pages or dup_strata)}


if __name__ == "__main__":
    main()
