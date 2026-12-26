#!/usr/bin/env python3
"""Round 82 step 3: gate, Holm family, preregistered verdict, secondary reading, tables.
-> results82/tables.md, results82/verdict.json
"""
import sys, json, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common82 as K

R = json.load(open(K.RES / "measures.json"))
CAL = json.load(open(K.RES / "calibration.json"))
res, groups = R["results"], R["groups"]
cal_copy, cal_drift = CAL["calibrated"]["copy"], CAL["calibrated"]["drift"]


def z(n, k):
    s = res[n]["stats"]
    return s[k]["z"] if k in s else None


def dirz(n):
    return res[n]["DIR"]["z"]


# ------------------------------------------------------------------ gate
gate = {}
gate["G1"] = {"pass": z("plant_slot", "DPOS_x") <= -3 and z("plant_slot", "EDGE_x") >= 3 and abs(z("plant_any", "DPOS_x")) < 3,
              "plant_slot DPOS_x": z("plant_slot", "DPOS_x"), "plant_slot EDGE_x": z("plant_slot", "EDGE_x"),
              "plant_any DPOS_x": z("plant_any", "DPOS_x")}
g2_cal = res[cal_copy]["DIR"]["DIR"] > 0.5 and dirz(cal_copy) >= 3 and z(cal_copy, "CHAIN") >= 3
g2_pd = res["plant_dir"]["DIR"]["DIR"] > 0.5 and dirz("plant_dir") >= 3
gate["G2"] = {"pass": g2_cal and g2_pd, "gsc3_cal part": g2_cal, "plant_dir part": g2_pd,
              "gsc3_cal DIR": res[cal_copy]["DIR"]["DIR"], "gsc3_cal DIR z": dirz(cal_copy),
              "gsc3_cal CHAIN": z(cal_copy, "CHAIN"), "plant_dir DIR": res["plant_dir"]["DIR"]["DIR"],
              "plant_dir DIR z": dirz("plant_dir")}
gate["G3"] = {"pass": z("plant_span", "SPAN_x") >= 3, "plant_span SPAN_x": z("plant_span", "SPAN_x")}
g4a = any(max(z(n, "PARDROP_LEX") or -99, z(n, "PARDROP_ED1") or -99) >= 3 for n in ("herbal_entries", "tang"))
g4b = abs(z(cal_copy, "PARDROP_LEX")) < 3 and abs(z(cal_copy, "PARDROP_ED1")) < 3
gate["G4"] = {"pass": g4a and g4b, "entries/verse drop part": g4a, "gsc3_cal no-drop part": g4b,
              **{f"{n} PARDROP_{m}": z(n, f"PARDROP_{m}") for n in ("herbal_entries", "tang", cal_copy) for m in ("LEX", "ED1")}}
g5a = max(z(cal_drift, "LEX_L1"), z(cal_drift, "ED1_L1")) >= 3 and abs(z(cal_drift, "DT_LEX")) < 3 and abs(z(cal_drift, "DT_ED1")) < 3
g5b = z(cal_copy, "DT_ED1") >= 3
gate["G5"] = {"pass": g5a and g5b, "drift_cal part": g5a, "gsc3_cal DT part": g5b,
              "drift_cal LEX_L1": z(cal_drift, "LEX_L1"), "drift_cal ED1_L1": z(cal_drift, "ED1_L1"),
              "drift_cal DT_LEX": z(cal_drift, "DT_LEX"), "drift_cal DT_ED1": z(cal_drift, "DT_ED1"),
              "gsc3_cal DT_ED1": z(cal_copy, "DT_ED1")}
G6K = ["DPOS_x", "EDGE_x", "DPOS_e", "ORDER", "CHAIN", "SPAN_x", "SPAN_f", "DT_LEX", "DT_ED1", "DTW_LEX", "DTW_ED1"]
gate["G6"] = {"pass": all(abs(z("shuffled", k)) < 3 for k in G6K) and abs(dirz("shuffled")) < 3,
              "max |z|": max([abs(z("shuffled", k)) for k in G6K] + [abs(dirz("shuffled"))])}

# ------------------------------------------------------------------ Voynich Holm family
FAM = ["DPOS_x", "EDGE_x", "DPOS_e", "ORDER", "DIR", "CHAIN", "SPAN_x", "SPAN_f", "PARDROP_LEX", "PARDROP_ED1",
       "DT_LEX", "DT_ED1", "DTW_LEX", "DTW_ED1"]
V, VB = res["voynich:full"], res["voynich:full_bif"]


def vz(r, k):
    return r["DIR"]["z"] if k == "DIR" else r["stats"][k]["z"]


fam = [(k, vz(V, k), (V["DIR_bif"]["z"] if k == "DIR" else vz(VB, k))) for k in FAM]
holm = K.C.holm([K.norm_p2(x) for _, x, _ in fam], 0.01)
passed = {k: ok and math.copysign(1, zb) == math.copysign(1, zp) and abs(zb) >= 2
          for (k, zp, zb), ok in zip(fam, holm)}
P = lambda k, cond: passed[k] and cond
A1 = P("DPOS_x", vz(V, "DPOS_x") <= -3) or P("EDGE_x", vz(V, "EDGE_x") >= 3)
A2 = P("PARDROP_LEX", vz(V, "PARDROP_LEX") >= 3) or P("PARDROP_ED1", vz(V, "PARDROP_ED1") >= 3)
B1 = P("DIR", V["DIR"]["DIR"] > 0.5 and vz(V, "DIR") >= 3)
B2 = P("CHAIN", vz(V, "CHAIN") >= 3)
B3 = P("SPAN_x", vz(V, "SPAN_x") >= 3) or P("SPAN_f", vz(V, "SPAN_f") >= 3)
CREJ = any(P(k, vz(V, k) >= 3) for k in ("DT_LEX", "DT_ED1", "DTW_LEX", "DTW_ED1"))
crit = {"A1_slot": A1, "A2_paragraph": A2, "B1_direction": B1, "B2_chain": B2, "B3_span": B3, "C_reject_drift": CREJ}
readable = {"A1_slot": gate["G1"]["pass"], "A2_paragraph": gate["G4"]["pass"], "B1_direction": gate["G2"]["pass"],
            "B2_chain": gate["G2"]["pass"], "B3_span": gate["G3"]["pass"], "C_reject_drift": gate["G5"]["pass"]}
if not gate["G6"]["pass"]:
    readable = {k: False for k in readable}
use = lambda k: crit[k] if readable[k] else None
drift_v = ("inconclusive (instrument: G5)" if not readable["C_reject_drift"] else
           ("a smooth drift does not account for the lag-1 excess" if CREJ else
            "the lag-1 coupling is explained by a smooth page-level vocabulary trend at this resolution"))
a1, b1 = use("A1_slot"), use("B1_direction")
under = V["n_across"] < 200
if a1 and b1 is False and (use("A2_paragraph") or under or use("A2_paragraph") is None):
    ec = "entry-like"
elif b1 and (use("B2_chain") or use("B3_span")) and a1 is False:
    ec = "copy-like"
elif a1 and b1:
    ec = "mixed"
else:
    ec = "unresolved"

# nearest control (descriptive)
VEC = ["DPOS_x", "DIR", "CHAIN", "SPAN_x", "PARDROP_LEX", "PARDROP_ED1", "DT_LEX", "DT_ED1"]


def vec(n):
    r = res[n]
    return [vz(r, k) if (k == "DIR" or k in r["stats"]) else 0.0 for k in VEC]


vv = vec("voynich:full")
dist = {n: math.dist(vv, vec(n)) for n in res if not n.startswith("voynich")}
nearest = sorted(dist, key=dist.get)[:5]

# ------------------------------------------------------------------ secondary (deviations)
sec = {}
sec["G2_by_gsc3_cal_only"] = g2_cal
sec["G5_by_drift_cal_only"] = g5a
sec["B1_direction_secondary"] = B1
sec["B2_chain_secondary"] = B2
sec["C_reject_secondary"] = CREJ
sec["drift_secondary"] = ("a smooth drift does not account for the lag-1 excess of one-edit variants" if CREJ
                          else "smooth drift sufficient")
# expected DIR under copying at Voynich's excess, from plant_dir and from gsc3_cal (post hoc, D4)
pd, vd, gc = res["plant_dir"]["DIR"], V["DIR"], res[cal_copy]["DIR"]
exc_v = 1 - 1 / V["stats"]["SHARE_e"]["ratio"]


def planted_dir(src, frac):
    return 0.5 + (src["DIR"] - 0.5) / frac if frac > 0 else None
fr_pd = 1 - 1 / res["plant_dir"]["stats"]["SHARE_e"]["ratio"]
fr_gc = 1 - 1 / res[cal_copy]["stats"]["SHARE_e"]["ratio"]
d_pd, d_gc = planted_dir(pd, fr_pd), planted_dir(gc, fr_gc)
sec["direction_power"] = {
    "voynich_excess_share_of_ed1_pairs": exc_v,
    "plant_dir_excess_share": fr_pd, "plant_dir_dir_of_excess_pairs": d_pd,
    "gsc3_cal_excess_share": fr_gc, "gsc3_cal_dir_of_excess_pairs": min(1.0, d_gc),
    "expected_voynich_DIR_if_excess_like_plant_dir": 0.5 + exc_v * (d_pd - 0.5),
    "expected_voynich_DIR_if_excess_like_gsc3": 0.5 + exc_v * (min(1.0, d_gc) - 0.5),
    "expected_z_plant_dir_like": exc_v * (d_pd - 0.5) / vd["flip_sd"],
    "expected_z_gsc3_like": exc_v * (min(1.0, d_gc) - 0.5) / vd["flip_sd"],
    "observed_DIR": vd["DIR"], "observed_z": vd["z"]}

out = {"gate": gate, "holm_family": [{"test": k, "z_page": zp, "z_bif": zb, "holm_pass": h, "kept": passed[k]}
                                     for (k, zp, zb), h in zip(fam, holm)],
       "criteria": crit, "readable": readable, "verdict_prereg": {"drift": drift_v, "entries_vs_copying": ec},
       "nearest_controls": [(n, dist[n]) for n in nearest], "secondary": sec,
       "calibrated": CAL["calibrated"]}
K.jdump(out, K.RES / "verdict.json")

# ------------------------------------------------------------------ tables
COLS = ["LEX_L1", "ED1_L1", "DPOS_x", "EDGE_x", "DPOS_e", "ORDER", "FREQ", "SPAN_x", "SPAN_f", "CHAIN",
        "PARDROP_LEX", "PARDROP_ED1", "DT_LEX", "DT_ED1", "DTW_LEX", "DTW_ED1"]
f = lambda x: "" if x is None else f"{x:+.1f}"
L = ["# Round 82 tables (z against the page position-stratified null, 200 seeds; DIR against the page-flip null)", ""]
L.append("| text | group | " + " | ".join(COLS) + " | DIR | DIR z | DPOS_x excess [95% CI] |")
L.append("|" + "---|" * (len(COLS) + 5))
for n, r in res.items():
    s = r["stats"]
    e = s["DPOS_x_excess"]
    ci = e.get("ci95")
    es = "" if e["value"] is None else f"{e['value']:.3f}" + (f" [{ci[0]:.2f}, {ci[1]:.2f}]" if ci else "")
    pard = n.startswith("voynich") or K.real_paragraphs(n)
    row = [f(s[k]["z"]) if k in s and (pard or not k.startswith("PARDROP")) else ("n/a" if k.startswith("PARDROP") else "")
           for k in COLS]
    L.append(f"| {n} | {groups.get(n.split(':')[0], 'voynich')} | " + " | ".join(row) +
             f" | {r['DIR']['DIR']:.3f} | {f(r['DIR']['z'])} | {es} |")
L += ["", "## Calibration ladder (round-80 analyze, LEX/ED1 L1 z; Voynich target %s)" % CAL["target_voynich_round80"], "",
      "| text | LEX L1 | LEX L2 | LEX L3 | ED1 L1 | ED1 L2 | ED1 L3 | distance |", "|---|---|---|---|---|---|---|---|"]
for n, v in CAL["ladder"].items():
    L.append(f"| {n} | {v['LEX']:+.1f} | {v['LEX_L2']:+.1f} | {v['LEX_L3']:+.1f} | {v['ED1']:+.1f} | {v['ED1_L2']:+.1f} | {v['ED1_L3']:+.1f} | {CAL['distance'][n]:.1f} |")
L += ["", "## Paragraph boundary (obs / null-mean ratio within vs across; across-break z)", "",
      "| text | LEX within | LEX across | ED1 within | ED1 across | ED1 across z | across pairs |", "|---|---|---|---|---|---|---|"]
for n, r in res.items():
    s = r["stats"]
    if "PARDROP_ED1" in s and (n.startswith("voynich") or K.real_paragraphs(n)):
        a, b = s["PARDROP_LEX"], s["PARDROP_ED1"]
        L.append(f"| {n} | {a['within_ratio']:.2f} | {a['across_ratio']:.2f} | {b['within_ratio']:.2f} | {b['across_ratio']:.2f} | {b['across_z']:+.1f} | {r['n_across']} |")
L += ["", "## Voynich drawing interruptions (lag-1 pairs; obs/null ratio, z)", "", "| pair set | pairs | LEX ratio | LEX z | ED1 ratio | ED1 z |", "|---|---|---|---|---|---|"]
for k, v in V["extra"].items():
    L.append(f"| {k} | {v['n_pairs']} | {v['LEX']['ratio']:.2f} | {v['LEX']['z']:+.1f} | {v['ED1']['ratio']:.2f} | {v['ED1']['z']:+.1f} |")
L += ["", "## Voynich Holm family (alpha 0.01 two-sided; kept = Holm pass and bifolium same sign, |z| >= 2)", "",
      "| test | z page | z bifolium | Holm | kept |", "|---|---|---|---|---|"]
for d in out["holm_family"]:
    L.append(f"| {d['test']} | {d['z_page']:+.1f} | {d['z_bif']:+.1f} | {d['holm_pass']} | {d['kept']} |")
L += ["", "## Gate", ""] + [f"- {g}: {'PASS' if v['pass'] else 'FAIL'} " + json.dumps({k: (round(x, 2) if isinstance(x, float) else x) for k, x in v.items() if k != 'pass'})
                             for g, v in gate.items()]
L += ["", f"Preregistered verdict: drift: {drift_v}; entries vs copying: {ec}.",
      f"Nearest controls (descriptive, z vector {VEC}): " + ", ".join(f"{n} ({dist[n]:.1f})" for n in nearest)]
open(K.RES / "tables.md", "w").write("\n".join(L) + "\n")
print(json.dumps({"gate": {g: v["pass"] for g, v in gate.items()}, "crit": crit, "readable": readable,
                  "verdict": out["verdict_prereg"], "nearest": out["nearest_controls"], "secondary": sec}, indent=1, default=str))
