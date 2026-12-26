#!/usr/bin/env python3
"""Round 171: tabulate results and compute the A-vs-B step differences (normal approx. from the half-sample SEs)."""
import json, math, pathlib
R = pathlib.Path(__file__).resolve().parent.parent / "results171"
d = json.load(open(R / "currier_a_step171.json"))
cp = json.load(open(R / "controls_power171.json"))
out = {"rows": [], "A_vs_B": {}}
for arm, strata in d["arms"].items():
    for st, o in strata.items():
        if o.get("na"):
            out["rows"].append({"arm": arm, "stratum": st, "na": True, "n_inline": o["n_inline"], "n_break": o["n_break"]})
            continue
        sh = o["own_shuffle_null"]
        out["rows"].append({"arm": arm, "stratum": st, "n_inline": o["n_inline"], "n_break": o["n_break"],
                            "inP": o["P_inline"]["excess"], "inP_z": o["P_inline"]["z"], "brkP": o["P_break"]["excess"], "brkP_p": o["P_break"]["p"],
                            "stepP": o["step_P"], "stepP_ci": o["step_P_ci"], "shuf_stepP_mean": sh["step_P_mean"], "shuf_stepP_sd": sh["step_P_sd"], "shuf_stepP_z": sh["step_P_z"],
                            "inW": o["W_inline_excess"], "brkW": o["W_break_excess"], "stepW": o["step_W"], "stepW_ci": o["step_W_ci"], "shuf_stepW_z": sh["step_W_z"],
                            "rule_P": o["rule_step_P"], "rule_W": o["rule_step_W"], "verdict_P": o["verdict_P"], "power": o["power_gate"],
                            "inP_over_stepP": o["step_P"] / o["P_inline"]["excess"] if o["P_inline"]["excess"] else None})
def se(o): return o["sd_step_P"]
a1 = d["arms"]["arm1"]; a2 = d["arms"]["arm2"]
for lab, A, B in (("arm1 A vs B", a1["A"], a1["B"]), ("arm2 A_h1 vs B_h2", a2["A_h1"], a2["B_h2"]), ("arm2 A_h1 vs B_h3", a2["A_h1"], a2["B_h3"]),
                  ("arm2 A_all vs B_all", a2["A_all"], a2["B_all"])):
    diff = B["step_P"] - A["step_P"]; s = math.hypot(se(A), se(B))
    dw = B["step_W"] - A["step_W"]; sw = math.hypot(A["sd_step_W"], B["sd_step_W"])
    out["A_vs_B"][lab] = {"stepP_B_minus_A": diff, "se": s, "z": diff / s, "stepW_B_minus_A": dw, "seW": sw, "zW": dw / sw}
json.dump(out, open(R / "summary171.json", "w"), indent=2)
for r in out["rows"]:
    if r.get("na"): print(r["arm"], r["stratum"], "n/a", r["n_inline"], r["n_break"]); continue
    print(f'{r["arm"]:5s} {r["stratum"]:6s} n={r["n_inline"]:5d}/{r["n_break"]:4d} inP {r["inP"]:+.4f} brkP {r["brkP"]:+.4f}(p{r["brkP_p"]:.3f}) stepP {r["stepP"]:+.4f} [{r["stepP_ci"][0]:+.3f},{r["stepP_ci"][1]:+.3f}] shufz {r["shuf_stepP_z"]:+.1f} (sh mean {r["shuf_stepP_mean"]:+.4f} sd {r["shuf_stepP_sd"]:.4f}) | W in {r["inW"]:+.4f} brk {r["brkW"]:+.4f} step {r["stepW"]:+.4f} [{r["stepW_ci"][0]:+.3f},{r["stepW_ci"][1]:+.3f}] shufz {r["shuf_stepW_z"]:+.1f} | {r["verdict_P"]} ratio {r["inP_over_stepP"]:.2f}')
for k, v in out["A_vs_B"].items(): print(k, {a: round(b, 4) for a, b in v.items()})
print("controls:")
for n, c in cp["controls"].items():
    f = c["full"]
    print(f'{n:22s} full: inP {f["P_inline"]["excess"]:+.4f} brkP {f["P_break"]["excess"]:+.4f} stepP {f["step_P"]:+.4f} CI[{f["step_P_ci"][0]:+.3f},{f["step_P_ci"][1]:+.3f}] stepW {f["step_W"]:+.4f} | A-size draws: rule_step {c["frac_rule_step_P"]:.2f} mean step {c["mean_step_P"]:+.4f} sd {c["sd_step_P"]:.4f} inline p<.05 {c["frac_inline_p_lt_05"]:.2f}')
