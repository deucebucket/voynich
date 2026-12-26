#!/usr/bin/env python3
"""Round 169 Addendum A verdict: results169/large_169.json (+ verdict_169.json) -> results169/verdict_large_169.json."""
import sys
import json
import math
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib169 as K  # noqa: E402

rows = json.loads((K.RES / "large_169.json").read_text())
main = json.loads((K.RES / "verdict_169.json").read_text())
real = {(r["name"], r["subset"]): r for r in rows if "subset" in r}
pcs = [r for r in rows if "seed" in r]


def bcall(F):
    return "RULE" if F >= 0.8 else ("LIST" if F <= 0.2 else "MIXED")


def cp_lower(k, n, a=0.05):
    """one-sided Clopper-Pearson lower bound (k successes of n), by bisection on the binomial tail."""
    if k == 0:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        p = (lo + hi) / 2
        tail = sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
        lo, hi = (p, hi) if tail < a else (lo, p)
    return lo


V = {"round": 169, "addendum": "A"}
F = {nm: [r["B_m3"]["type"]["F"] for r in sorted(pcs, key=lambda r: r["seed"]) if r["name"] == nm]
     for nm in ("pc_rule", "pc_list")}
zr = {nm: [r["word_perm"]["z_raise"] for r in sorted(pcs, key=lambda r: r["seed"]) if r["name"] == nm]
      for nm in ("pc_order", "pc_rule", "pc_list")}
nr, nl = sum(f >= 0.8 for f in F["pc_rule"]), sum(f <= 0.2 for f in F["pc_list"])
no, nfa = sum(z > 3 for z in zr["pc_order"]), sum(abs(z) > 3 for z in zr["pc_rule"])
V["gates"] = {
    "G-PC-RULE": {"n": len(F["pc_rule"]), "n_pass": nr, "F3_min": min(F["pc_rule"]), "F3_max": max(F["pc_rule"]),
                  "F3_mean": float(np.mean(F["pc_rule"])), "power_cp95_lower": cp_lower(nr, len(F["pc_rule"])),
                  "pass": nr == len(F["pc_rule"])},
    "G-PC-LIST": {"n": len(F["pc_list"]), "n_pass": nl, "F3_min": min(F["pc_list"]), "F3_max": max(F["pc_list"]),
                  "power_cp95_lower": cp_lower(nl, len(F["pc_list"])), "pass": nl == len(F["pc_list"])},
    "G-ORDER": {"n": len(zr["pc_order"]), "n_detect": no, "z_raise_min": min(zr["pc_order"]),
                "power_cp95_lower": cp_lower(no, len(zr["pc_order"])),
                "pc_rule_false_alarm_abs_z_gt_3": nfa, "pc_rule_z_sd": float(np.std(zr["pc_rule"], ddof=1)),
                "pc_list_abs_z_gt_3": sum(abs(z) > 3 for z in zr["pc_list"]),
                "pass_detect": no == len(zr["pc_order"]),
                "main_run_literal_code": "0/30 (z sign convention defect, Addendum A correction 1)"},
}
blind = not (V["gates"]["G-PC-RULE"]["pass"] and V["gates"]["G-PC-LIST"]["pass"])

tab = {}
for (nm, sub), r in sorted(real.items()):
    if r.get("skipped"):
        continue
    b = r["B_m3_200"]
    m = main["table"][f"{nm}|{sub}"]
    tab[f"{nm}|{sub}"] = {
        "F3_type_200": b["type"]["F"], "z3_type_200": b["type"]["z"], "gain_real": b["type"]["real"]["gain"],
        "gain_sim_mean": b["type"]["sim"]["mean"], "gain_sim_sd": b["type"]["sim"]["sd"],
        "F3_token_200": b["token"]["F"], "z3_token_200": b["token"]["z"],
        "call_200": "INSTRUMENT_BLIND" if blind else bcall(b["type"]["F"]),
        "call_main_30": m["B_call"], "F3_main_30": m["B"]["m3"]["type"]["F"],
        "call_changed": (bcall(b["type"]["F"]) != m["B_call"]),
        "word_perm": r["word_perm"], "glyph_200": r["glyph_200"],
        "f_in_200": (r["glyph_200"]["mean"] - r["word_perm"]["mean"]) / (r["glyph_200"]["mean"] - r["word_perm"]["real"]),
        "n_unseen": b["type"]["real"]["n_unseen"],
    }
V["table"] = tab
fv = tab["voynich|all"]
sep = {}
for c in ("latin_bede", "italian_dante", "encrypted_bede"):
    fc = tab[f"{c}|all"]
    d = fv["f_in_200"] - fc["f_in_200"]
    sd = float(np.hypot(fv["glyph_200"]["sd"], fc["glyph_200"]["sd"]))
    sep[c] = {"diff": d, "pooled_glyph_sd": sd, "resolvable_3sd": 3 * sd,
              "separates": abs(d) > 0.05 and abs(d) > 3 * sd}
V["C_separation_200"] = {"pairs": sep, "call": "separates" if all(s["separates"] for s in sep.values())
                         else "does not separate"}
V["final"] = {"voynich_all": fv["call_200"], "F3": fv["F3_type_200"],
              "per_subset": {s: (tab.get(f"voynich|{s}") or {}).get("call_200") for s in K.SUBSETS},
              "per_subset_F3": {s: (tab.get(f"voynich|{s}") or {}).get("F3_type_200") for s in K.SUBSETS},
              "controls_all": {c: (tab[f"{c}|all"]["call_200"], tab[f"{c}|all"]["F3_type_200"]) for c in K.REAL}}
K.jdump(V, K.RES / "verdict_large_169.json")
print(json.dumps(V["gates"], indent=1))
print(json.dumps(V["final"], indent=1))
print(json.dumps(V["C_separation_200"], indent=1))
