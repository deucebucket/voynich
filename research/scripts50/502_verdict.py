#!/usr/bin/env python3
"""Round 50 verdict: control gates (as written and under amendment A1), Voynich Holm family,
layout question.  Reads results50/measures50.json, writes results50/verdict50.json and
results50/tables50.md."""
import sys, json, math
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import common50 as C  # noqa: E402

M = json.load(open(C.RES / "measures50.json"))
NEG = C.NEGATIVE
PROSE_CAL = ["bede_pseudo", "bede_width", "italian_prose", "enc_bede", "timm"]
ALPHA = 0.01
cal3a = max(M[n]["M3a"]["density"] for n in PROSE_CAL)
cal3b = max(M[n]["M3b"]["real"] for n in PROSE_CAL)


def ok(x):
    return x is not None and x == x


# ---- rules as first written: return (detect, p_for_holm, effect)
def w_M1(R):
    best = min(R["M1"].values(), key=lambda d: d["p_holm3"])
    det = any((d["ratio"] or 0) >= 1.25 and d["p_holm3"] < ALPHA for d in R["M1"].values())
    return det, best["p_holm3"]


def w_M2(R):
    d = R["M2"]
    det = d["D"]["real"] >= 0.05 and d["D"]["p"] < ALPHA and d["r_s"] < 1 and (d["r_s_test"]["z"] or 0) <= -3
    return det, d["D"]["p"]


def w_M3a(R):
    d = R["M3a"]
    return (d["ratio"] or 0) >= 1.5 and d["p"] < ALPHA, d["p"]


def w_M3b(R):
    d = R["M3b"]
    return (d["ratio"] or 0) >= 1.5 and d["p"] < ALPHA, d["p"]


def w_M4(R):
    d = R["M4"]["E_final_run3"]
    return ok(d["real"]) and (d["ratio"] or 0) >= 1.25 and d["p"] < ALPHA, d["p"]


def w_M5(R):
    d = R["M5"]
    return d["real"] > 0 and (R["M5"]["J2_over_J1"] or 0) >= 1.2 and d["p"] < ALPHA, d["p"]


# ---- amendment A1
def a_M1(R):
    Q = R["M1_contrast"]
    det = any((d["final_ratio"] or 0) >= 1.25 and d["p_holm3"] < ALPHA for d in Q.values())
    return det, min(d["p_holm3"] for d in Q.values())


def a_M2(R):
    d = R["M2"]
    return d["r_s"] <= 0.70 and (d["r_s_test"]["z"] or 0) <= -4, d["r_s_test"]["p"]


def a_M3a(R):
    d = R["M3a"]
    return d["density"] >= 10 * cal3a and d["p_poisson"] < ALPHA, d["p_poisson"]


def a_M3b(R):
    d = R["M3b"]
    return d["real"] >= 3 * cal3b and (d["z"] or 0) >= 4, d["p"]


def a_M4(R):
    det, p = w_M4(R)
    return det and R["M4"]["n_run3"] >= 30, p


RULES = {"written": {"M1": w_M1, "M2": w_M2, "M3a": w_M3a, "M3b": w_M3b, "M4": w_M4, "M5": w_M5},
         "A1": {"M1": a_M1, "M2": a_M2, "M3a": a_M3a, "M3b": a_M3b, "M4": a_M4, "M5": w_M5}}
POS = {"written": {"M1": ["dante_nat"], "M2": ["dante_nat", "hymns_nat"], "M3a": ["litany_nat"],
                   "M3b": ["litany_nat"], "M4": ["sim_melisma"], "M5": ["sim_resp"]}}
POS["A1"] = dict(POS["written"], M2=["dante_nat"])
LAYOUT_OF = {"M1": "dante", "M2": "dante", "M3a": "litany", "M3b": "litany", "M4": None, "M5": None}

out = {"cal_M3a_density_prose_max": cal3a, "cal_M3b_coverage_prose_max": cal3b}
md = []
for rs in ("written", "A1"):
    det = {m: {n: RULES[rs][m](M[n])[0] for n in M} for m in RULES[rs]}
    gate, why = {}, {}
    for m in RULES[rs]:
        pos_fail = [n for n in POS[rs][m] if not det[m][n]]
        neg_hit = [n for n in NEG if det[m][n]]
        gate[m] = not pos_fail and not neg_hit
        why[m] = {"positive_failed": pos_fail, "negative_detected": neg_hit}
    vp = {m: RULES[rs][m](M["voynich"])[1] for m in RULES[rs]}
    vdet = {m: det[m]["voynich"] for m in RULES[rs]}
    ph = dict(zip(vp, C.holm([vp[m] for m in vp])))
    vpass = {m: bool(gate[m] and vdet[m] and ph[m] < ALPHA) for m in vp}
    layout = {}
    for m, base in LAYOUT_OF.items():
        if base:
            layout[m] = {f"{base}_{k}": det[m][f"{base}_{k}"] for k in ("nat", "pseudo", "width")}
    out[rs] = {"detect": det, "gate": gate, "gate_reasons": why, "voynich_p": vp, "voynich_p_holm6": ph,
               "voynich_detect": vdet, "voynich_pass": vpass, "layout": layout,
               "verdict": ("verse/chant signature found" if any(vpass.values()) else
                           "no verse, chant or refrain signature on informative measures")}
    md.append(f"## Rules {rs}\n\n| measure | gate | why | Voynich detect | Voynich Holm p | pass |\n|---|---|---|---|---|---|")
    for m in vp:
        w = why[m]
        reason = "; ".join(filter(None, [("positive failed: " + ", ".join(w["positive_failed"])) if w["positive_failed"] else "",
                                         ("negative detected: " + ", ".join(w["negative_detected"])) if w["negative_detected"] else ""])) or "-"
        md.append(f"| {m} | {'informative' if gate[m] else 'uninformative'} | {reason} | {vdet[m]} | {ph[m]:.3g} | {vpass[m]} |")
    md.append("\nDetections per corpus:\n\n| corpus | " + " | ".join(RULES[rs]) + " |\n|---|" + "---|" * len(RULES[rs]))
    for n in M:
        md.append(f"| {n} | " + " | ".join("yes" if det[m][n] else "." for m in RULES[rs]) + " |")
    md.append(f"\nLayout (positive detected in natural / Voynich-skeleton / width-wrapped layout): {layout}\n\nVerdict ({rs}): **{out[rs]['verdict']}**\n")
json.dump(out, open(C.RES / "verdict50.json", "w"), indent=1)
open(C.RES / "tables50.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))

# ---- numeric table (all corpora)
def fz(d, k="real", nd=3):
    if d is None or d.get(k) is None:
        return "NA"
    r = d.get("ratio")
    return f"{d[k]:.{nd}g} ({'r ' + format(r, '.2f') + ', ' if r is not None and abs(r) < 1e3 else ''}z {d['z']:+.1f})"


rows = ["| corpus | M1 best gap: final ratio, Q z (Holm p) | M2 r_s (z) / r_g | M3a density x1e4 (Poisson p) | M3b coverage (z) | M4 E line-final run3 (n) | M5 J2/J1 (z) |",
        "|---|---|---|---|---|---|---|"]
for n, R in M.items():
    Q = min(R["M1_contrast"].items(), key=lambda kv: kv[1]["p_holm3"])
    m1 = f"{Q[0]}: {Q[1]['final_ratio']:.2f}, z {Q[1]['z']:+.1f} ({Q[1]['p_holm3']:.2g})"
    m2 = f"{R['M2']['r_s']:.2f} ({R['M2']['r_s_test']['z']:+.1f}) / {R['M2']['r_g']:.2f}"
    m3a = f"{R['M3a']['density'] * 1e4:.1f} ({R['M3a']['p_poisson']:.2g})"
    m3b = f"{R['M3b']['real']:.4f} ({R['M3b']['z']:+.1f})"
    e = R["M4"]["E_final_run3"]
    m4 = "NA (0)" if e["real"] is None else f"{e['real']:.2f} (z {e['z']:+.1f}, n {R['M4']['n_run3']})"
    m5 = f"{(R['M5']['J2_over_J1'] or 0):.2f} ({R['M5']['z']:+.1f})"
    rows.append(f"| {n} | {m1} | {m2} | {m3a} | {m3b} | {m4} | {m5} |")
open(C.RES / "tables50.md", "a").write("\n## Numbers (A1 statistics)\n\n" + "\n".join(rows) + "\n")
print("\n".join(rows))
