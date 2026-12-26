#!/usr/bin/env python3
"""Round 88 verdict: calibrated gates, Holm over 20 model x measure cells, instrument gates on validation
seeds, controls, natural gate -> results88/verdict.json, results88/tables.md."""
import json, math, pathlib, statistics as st

BASE = pathlib.Path(__file__).resolve().parent.parent
RES = BASE / "results88"
MODELS = ["SPELL", "SET", "WRAP", "SPELL+WRAP", "SET+WRAP"]
MEAS = ["M1", "M2", "M3", "M4"]
MNAME = {"M1": "lambda (length)", "M2": "z_S (prefix-specific)", "M3": "z_Cs (stem conservation)",
         "M4": "D (ratio dispersion)", "M5": "B18 (band share)"}


def p2(z):
    return math.erfc(abs(z) / math.sqrt(2))


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for r, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - r)))
        out[k] = run
    return out


def dists(sims, part, scope):
    d = {}
    for j in MODELS:
        rows = sims[f"{j}|{part}|{scope}"]
        d[j] = {k: (st.mean(r["measures"][k] for r in rows), st.stdev(r["measures"][k] for r in rows)) for k in MEAS + ["M5"]}
    return d


def cells(meas, D, models=MODELS):
    z = {(j, k): (meas[k] - D[j][k][0]) / D[j][k][1] if D[j][k][1] > 0 else 0.0 for j in models for k in MEAS}
    return z, holm({c: p2(x) for c, x in z.items()})


def classify(meas, D):
    z, hp = cells(meas, D)
    fits = {j: {k: hp[(j, k)] >= 0.05 for k in MEAS} for j in MODELS}
    per_measure = {k: [j for j in MODELS if fits[j][k]] for k in MEAS}
    layout = any(fits[j]["M1"] for j in ("WRAP", "SPELL+WRAP", "SET+WRAP")) and not fits["SPELL"]["M1"] and not fits["SET"]["M1"]
    wrap_alone_M2 = fits["WRAP"]["M2"]
    sp = any(fits[j]["M3"] and fits[j]["M4"] for j in ("SPELL", "SPELL+WRAP"))
    se = any(fits[j]["M3"] and fits[j]["M4"] for j in ("SET", "SET+WRAP"))
    sp_rej = all(not (fits[j]["M3"] and fits[j]["M4"]) for j in ("SPELL", "SPELL+WRAP"))
    se_rej = all(not (fits[j]["M3"] and fits[j]["M4"]) for j in ("SET", "SET+WRAP"))
    if sp and se_rej:
        ss = "spelling rule"
    elif se and sp_rej:
        ss = "selected set"
    elif sp and se:
        ss = "undecided (both fit)"
    else:
        ss = "neither a spelling rule nor a selected set as modelled"
    full_fit = [j for j in MODELS if all(fits[j].values())]
    return {"z": {f"{j}|{k}": z[(j, k)] for j, k in z}, "holm_p": {f"{j}|{k}": hp[(j, k)] for j, k in hp},
            "fits": fits, "per_measure": per_measure, "layout_component": layout,
            "wrap_fits_M2": wrap_alone_M2, "spelling_vs_set": ss, "models_fitting_all": full_fit}


def val_gates(sims, D):
    own, rej = {}, {}
    for j in MODELS:
        rows = sims[f"{j}|val|eval"]
        own[j], rej[j] = [], []
        for r in rows:
            m = r["measures"]
            zo = {k: (m[k] - D[j][k][0]) / D[j][k][1] for k in MEAS}
            ho = holm({k: p2(x) for k, x in zo.items()})
            own[j].append(all(p >= 0.05 for p in ho.values()))
            others = [i for i in MODELS if i != j]
            z, hp = cells(m, D, others)
            rej[j].append({i: {k: hp[(i, k)] < 0.05 for k in MEAS} for i in others})
    n = {j: len(own[j]) for j in MODELS}
    g_own = {j: sum(own[j]) / n[j] for j in MODELS}

    def share(j, cond):
        return sum(1 for x in rej[j] if cond(x)) / n[j]
    ss = {"SPELL->SET": share("SPELL", lambda x: x["SET"]["M3"] or x["SET"]["M4"]),
          "SPELL+WRAP->SET+WRAP": share("SPELL+WRAP", lambda x: x["SET+WRAP"]["M3"] or x["SET+WRAP"]["M4"]),
          "SET->SPELL": share("SET", lambda x: x["SPELL"]["M3"] or x["SPELL"]["M4"]),
          "SET+WRAP->SPELL+WRAP": share("SET+WRAP", lambda x: x["SPELL+WRAP"]["M3"] or x["SPELL+WRAP"]["M4"])}
    lay = {"WRAP->SPELL&SET": share("WRAP", lambda x: (x["SPELL"]["M1"] or x["SPELL"]["M2"]) and (x["SET"]["M1"] or x["SET"]["M2"])),
           "SPELL->WRAP(M2)": share("SPELL", lambda x: x["WRAP"]["M2"]),
           "SET->WRAP(M2)": share("SET", lambda x: x["WRAP"]["M2"])}
    return {"own_fit_share": g_own, "G_own": {j: g_own[j] >= 0.8 for j in MODELS},
            "ss_shares": ss, "G_ss": all(v >= 0.8 for v in ss.values()),
            "lay_shares": lay, "G_lay": all(v >= 0.8 for v in lay.values())}


def nearest(meas, D):
    return min(MODELS, key=lambda j: sum(((meas[k] - D[j][k][0]) / D[j][k][1]) ** 2 for k in MEAS))


def f(x, d=2, s=False):
    if x is None:
        return "-"
    return f"{x:+.{d}f}" if s else f"{x:.{d}f}"


def main():
    Mo = json.load(open(RES / "models.json"))
    NG = json.load(open(RES / "natural_gate.json"))
    V = json.load(open(RES / "voynich.json"))
    sims = Mo["sims"]
    Dc, Df = dists(sims, "cal", "eval"), dists(sims, "cal", "full")
    vg = val_gates(sims, Dc)
    ve = V["eval|LM"]
    cls = classify(ve["measures"], Dc)
    cls_full = classify(V["full|LM"]["measures"], Df)
    cls_cu = {cu: classify(V[f"currier_{cu}|LM"]["measures"], Df) for cu in ("A", "B")}
    # controls
    shuf = sims["shuffled|ctl|eval"]
    sh_ok = sum(1 for r in shuf if min(holm({"S": r["p"]["S"], "Cs": r["p"]["Cs"]}).values()) >= 0.05) / len(shuf)
    sh_lam = sum(1 for r in shuf if abs(r["measures"]["M1"] - 1) <= 0.03) / len(shuf)
    ctl = {"shuffled_nonsig_share": sh_ok, "shuffled_lambda_share": sh_lam,
           "shuffled_pass": sh_ok >= 0.9 and sh_lam >= 0.9}
    for sc in ("eval", "full"):
        r = Mo["single"][f"timm|{sc}"]
        ctl[f"timm_{sc}_pass"] = min(holm({"S": r["p"]["S"], "Cs": r["p"]["Cs"]}).values()) >= 0.05
    near = {}
    for kind in ("shuffled", "ADD", "LEX_freq", "SPELL5", "SPELL20"):
        rows = sims[f"{kind}|ctl|eval"]
        near[kind] = dict((j, sum(1 for r in rows if nearest(r["measures"], Dc) == j)) for j in MODELS)
    for name in ("timm|eval", "herbarium_de", "pittura_it", "pliny_la"):
        near[name] = nearest(Mo["single"][name]["measures"], Dc)
    gate_ss = vg["G_ss"] and vg["G_own"]["SPELL"] and vg["G_own"]["SET"]
    gate_lay = vg["G_lay"] and vg["G_own"]["WRAP"]
    phi_ex_v = ve["summary"]["phi_ex"]
    verdict = {
        "instrument": vg, "controls": ctl, "nearest_model": near,
        "voynich_eval": cls, "voynich_full": cls_full, "voynich_currier": cls_cu,
        "spelling_vs_set": cls["spelling_vs_set"] if gate_ss else "inconclusive (instrument)",
        "layout_component": cls["layout_component"] if gate_lay else "inconclusive (instrument)",
        "wrap_alone_fits_M2": cls["wrap_fits_M2"],
        "models_fitting_all": cls["models_fitting_all"],
        "natural_gate": {"g_nat": NG["g_nat"], "voynich_phi_ex_LM": phi_ex_v,
                         "beyond_natural_layout": phi_ex_v > NG["g_nat"]},
        "B18": {"eval": ve["measures"]["M5"], "full": V["full|LM"]["measures"]["M5"]},
    }
    json.dump(verdict, open(RES / "verdict.json", "w"), indent=1)

    T = ["# Round 88 tables\n"]
    c = Mo["calibration"]
    T.append(f"Calibration (Voynich FIT, LM): N {c['N_fit']}, R_prereg {c['R_prereg']:.3f}, R_code {c['R_code']:.3f}, "
             f"r_u " + ", ".join(f"{u} {x:.3f}" for u, x in c["r_u"].items())
             + f"; SET q {c['set_q']:.3f}, |V| {c['set_size']}.\n")
    T.append("SPELL map (10 stems; pi, prefix distribution): " + "; ".join(
        f"{k.replace('.', '')} {d['pi']:.2f} (" + ", ".join(f"{u} {p:.2f}" for u, p in d["dist"].items()) + ")"
        for k, d in c["spell_map"].items()) + "\n")
    T.append("## Model distributions (calibration seeds, EVAL scope; mean ± sd over 30)\n")
    T.append("| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |")
    T.append("|---|---|---|---|---|---|")
    for j in MODELS:
        T.append(f"| {j} | " + " | ".join(f"{Dc[j][k][0]:.3f} ± {Dc[j][k][1]:.3f}" for k in MEAS + ["M5"]) + " |")
    T.append("\n## Instrument gates (validation seeds)\n")
    T.append("Own-model fit share: " + ", ".join(f"{j} {x:.2f}" for j, x in vg["own_fit_share"].items()))
    T.append("\nSpelling vs set (wrong model rejected on M3 or M4): " + ", ".join(f"{k} {x:.2f}" for k, x in vg["ss_shares"].items())
             + f" -> G-ss {vg['G_ss']}")
    T.append("\nLayout: " + ", ".join(f"{k} {x:.2f}" for k, x in vg["lay_shares"].items()) + f" -> G-lay {vg['G_lay']}\n")
    T.append("## Controls and references (EVAL scope unless stated; medians over seeds)\n")
    T.append("| corpus | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 | nearest model |")
    T.append("|---|---|---|---|---|---|---|")
    for kind in ("shuffled", "ADD", "LEX_freq", "SPELL5", "SPELL20"):
        rows = sims[f"{kind}|ctl|eval"]
        T.append(f"| {kind} | " + " | ".join(f"{st.median(r['measures'][k] for r in rows):.3f}" for k in MEAS + ["M5"])
                 + f" | {near[kind]} |")
    for name in ("timm|eval", "timm|full", "herbarium_de", "pittura_it", "pliny_la"):
        r = Mo["single"][name]
        T.append(f"| {name} (N {r['N']}) | " + " | ".join(f"{r['measures'][k]:.3f}" for k in MEAS + ["M5"])
                 + f" | {near.get(name, '-')} |")
    T.append(f"\nShuffled: S and Cs not Holm-significant in {sh_ok:.2f} of seeds, |lambda - 1| <= 0.03 in {sh_lam:.2f}; "
             f"Timm EVAL pass {ctl['timm_eval_pass']}, full pass {ctl['timm_full_pass']}.\n")
    T.append("## Natural-text vocabulary gate (part A)\n")
    T.append("| text | N | R_prereg | phi_ex LM (sd) | phi_ex unmatched | z C / B / S / P / Cs (LM) |")
    T.append("|---|---|---|---|---|---|")
    for n in ("herbarium_de", "pittura_it", "pliny_la"):
        a, b = NG[n]["LM"], NG[n]["unmatched"]
        T.append(f"| {n} | {a['N']} | {a['R_prereg']:.3f} | {a['phi_ex']:.3f} ({a['phi_null_sd']:.3f}) | {b['phi_ex']:.3f} | "
                 + " / ".join(f"{a['z'][k]:+.1f}" for k in ("C", "B", "S", "P", "Cs")) + " |")
    T.append(f"\ng_nat = {NG['g_nat']:.3f}; Voynich EVAL phi_ex (LM) = {phi_ex_v:.3f} -> "
             f"{'beyond' if phi_ex_v > NG['g_nat'] else 'within'} the natural layout range.\n")
    T.append("## Voynich part A (R_prereg; null: own shuffle + operation, 200 replicates)\n")
    T.append("| scored set | N | R_prereg | R_code | E z | C z | B z | S z | P z | Cs z | phi_ex | rho (uncal.) | Holm max p |")
    T.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for key in ("eval|LM", "eval|unmatched", "full|LM", "full|unmatched", "fit|LM", "fit|unmatched", "currier_A|LM", "currier_B|LM"):
        r = V[key]
        o, s = r["obs"], r["summary"]
        T.append(f"| {key} | {o['N']} | {o['R_prereg']:.3f} | {o['R_code']:.3f} | {s['E']['z']:+.1f} | "
                 + " | ".join(f"{s[k]['z']:+.1f}" for k in ("C", "B", "S", "P", "Cs"))
                 + f" | {s['phi_ex']:.3f} | {f(s['rho'])} | {max(s['holm'].values()):.2g} |")
    T.append("\n## Voynich part B: measures and model fit (EVAL, LM)\n")
    T.append("| measure | Voynich | " + " | ".join(MODELS) + " | models that fit |")
    T.append("|---|---|" + "---|" * len(MODELS) + "---|")
    for k in MEAS:
        T.append(f"| {MNAME[k]} | {ve['measures'][k]:.3f} | " + " | ".join(
            f"z {cls['z'][f'{j}|{k}']:+.1f} (p {cls['holm_p'][f'{j}|{k}']:.2g})" for j in MODELS)
            + f" | {', '.join(cls['per_measure'][k]) or 'none'} |")
    T.append(f"\nM5 B18 = {ve['measures']['M5']} of 18 (EVAL), {V['full|LM']['measures']['M5']} (full). "
             f"Layout component: {verdict['layout_component']}; WRAP fits M2: {cls['wrap_fits_M2']}; "
             f"spelling vs set: {verdict['spelling_vs_set']}; models fitting all four: {cls['models_fitting_all'] or 'none'}.\n")
    T.append("Full corpus against full-scope model distributions (secondary):\n")
    T.append("| measure | Voynich full | models that fit |")
    T.append("|---|---|---|")
    for k in MEAS:
        T.append(f"| {MNAME[k]} | {V['full|LM']['measures'][k]:.3f} | {', '.join(cls_full['per_measure'][k]) or 'none'} |")
    T.append(f"\nFull: spelling vs set {cls_full['spelling_vs_set']}; layout {cls_full['layout_component']}; "
             f"fitting all: {cls_full['models_fitting_all'] or 'none'}. Currier A: {cls_cu['A']['spelling_vs_set']}, per measure "
             f"{cls_cu['A']['per_measure']}; Currier B: {cls_cu['B']['spelling_vs_set']}, per measure {cls_cu['B']['per_measure']} (exploratory).\n")
    for key in ("eval|LM", "full|LM"):
        o = V[key]["obs"]
        T.append(f"## Per-stem families, Voynich {key} (top 18 by LM family expectation; E = N m_LM(F), no operation correction)\n")
        T.append("| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | E op-corrected | preferred prefix (share) | s/d/t/o/sh |")
        T.append("|---|---|---|---|---|---|---|---|---|")
        for x in o["stems"]:
            bp = "/".join(str(x["by_prefix"].get(u, 0)) for u in ("s", "d", "t", "o", "sh"))
            T.append(f"| {x['stem'].replace('.', '')} | {x['O_bare']} | {x['O_pfx']} | {x['O_fam']} / {x['E_fam_LM']:.1f} | "
                     f"{f(x['ratio'])} | {f(x['poisson_sd_ratio'])} | {x['E_fam_LM_opcorr']:.1f} | "
                     f"{x['pref'] or '-'} ({f(x['pref_share'])}) | {bp} |")
        T.append(f"\nSpearman(log ratio, log mid-line family frequency) = {f(o.get('spearman_ratio_freq'), 2, True)}.\n")
    (RES / "tables.md").write_text("\n".join(T) + "\n")
    print(json.dumps({k: verdict[k] for k in ("spelling_vs_set", "layout_component", "wrap_alone_fits_M2",
                                              "models_fitting_all", "natural_gate", "B18", "controls")}, indent=1))
    print("per measure", cls["per_measure"])
    print("instrument", json.dumps(vg, indent=1))


if __name__ == "__main__":
    main()
