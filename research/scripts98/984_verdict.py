#!/usr/bin/env python3
"""Round 98 verdict (prereg scripts98/PREREG98_LINE_START_88B.md): calibrated gates, Holm over 20 model x
measure cells, instrument gates on validation seeds (G-own, G-ss, G-lay, G-pos planted rule), controls,
natural gate, per prefix set (PFX4 primary, PFX6) and per scope (EVAL primary; full; Currier A / B on EVAL
pages) -> results98/verdict.json, results98/tables.md."""
import json, pathlib, statistics as st, importlib.util

BASE = pathlib.Path(__file__).resolve().parent.parent
RES = BASE / "results98"
_spec = importlib.util.spec_from_file_location("v88", BASE / "scripts88" / "884_verdict.py")
V88 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V88)
MODELS, MEAS, MNAME, p2, holm = V88.MODELS, V88.MEAS, V88.MNAME, V88.p2, V88.holm
cells, classify, nearest, f = V88.cells, V88.classify, V88.nearest, V88.f
SCOPES = {"eval": ("eval|LM", "eval"), "full": ("full|LM", "full"), "evalA": ("evalA|LM", "evalA"),
          "evalB": ("evalB|LM", "evalB")}


def dists(sims, part, scope):
    return {j: {k: (st.mean(r["measures"][k] for r in sims[f"{j}|{part}|{scope}"]),
                    st.stdev(r["measures"][k] for r in sims[f"{j}|{part}|{scope}"])) for k in MEAS + ["M5"]}
            for j in MODELS}


def val_gates(sims, D, scope):
    own, rej = {}, {}
    for j in MODELS:
        rows = sims[f"{j}|val|{scope}"]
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
    pos_rows = sims.get(f"SPELL10|ctl|{scope}", [])
    pos = sum(1 for r in pos_rows if classify(r["measures"], D)["spelling_vs_set"] == "spelling rule") / len(pos_rows) if pos_rows else None
    return {"own_fit_share": g_own, "G_own": {j: g_own[j] >= 0.8 for j in MODELS},
            "ss_shares": ss, "G_ss": all(v >= 0.8 for v in ss.values()),
            "lay_shares": lay, "G_lay": all(v >= 0.8 for v in lay.values()),
            "pos_share": pos, "G_pos": (pos is not None and pos >= 0.8)}


def verdict_set(ps, Mo, V, NG):
    sims = Mo["sims"]
    D = {sc: dists(sims, "cal", sc) for sc in SCOPES}
    shuf = sims["shuffled|ctl|eval"]
    sh_ok = sum(1 for r in shuf if min(holm({"S": r["p"]["S"], "Cs": r["p"]["Cs"]}).values()) >= 0.05) / len(shuf)
    sh_lam = st.median(r["measures"]["M1"] for r in shuf)
    ctl = {"shuffled_nonsig_share": sh_ok, "shuffled_pass": sh_ok >= 0.9, "shuffled_lambda_median": sh_lam}
    for sc in ("eval", "full"):
        r = Mo["single"][f"timm|{sc}"]
        ctl[f"timm_{sc}_pass"] = min(holm({"S": r["p"]["S"], "Cs": r["p"]["Cs"]}).values()) >= 0.05
    gates, out = {}, {}
    for sc, (vkey, dkey) in SCOPES.items():
        gsc = "eval" if sc == "full" else sc
        if gsc not in gates:
            gates[gsc] = val_gates(sims, D[gsc], gsc)
        g = gates[gsc]
        cls = classify(V[vkey]["measures"], D[dkey])
        ok_ss = g["G_ss"] and g["G_pos"] and g["G_own"]["SPELL"] and g["G_own"]["SET"] and ctl["shuffled_pass"]
        ok_lay = g["G_lay"] and g["G_own"]["WRAP"]
        out[sc] = {"classification": cls, "gate_scope": gsc,
                   "spelling_vs_set": cls["spelling_vs_set"] if ok_ss else "inconclusive (instrument)",
                   "spelling_vs_set_raw": cls["spelling_vs_set"],
                   "layout_component": cls["layout_component"] if ok_lay else "inconclusive (instrument)",
                   "layout_raw": cls["layout_component"], "models_fitting_all": cls["models_fitting_all"],
                   "per_measure": cls["per_measure"], "nearest": nearest(V[vkey]["measures"], D[dkey])}
    near = {}
    for kind in ("shuffled", "ADD", "LEX_freq", "SPELL10"):
        rows = sims[f"{kind}|ctl|eval"]
        near[kind] = {j: sum(1 for r in rows if nearest(r["measures"], D["eval"]) == j) for j in MODELS}
    for name in ("timm|eval", "herbarium_de", "pittura_it", "pliny_la"):
        near[name] = nearest(Mo["single"][name]["measures"], D["eval"])
    phi_ex = V["eval|LM"]["summary"]["phi_ex"]
    s = V["eval|LM"]
    ve = s["measures"]
    sp = D["eval"]["SPELL"]
    preds = {"spelling_B18_ge14": ve["M5"] >= 14,
             "spelling_Cs_within_SPELL_2sd": abs(ve["M3"] - sp["M3"][0]) <= 2 * sp["M3"][1],
             "set_D_gt_0.6": ve["M4"] > 0.6,
             "set_Cs_far_outside_SPELL_(>4sd)": (ve["M3"] - sp["M3"][0]) > 4 * sp["M3"][1]}
    return {"D": D, "gates": gates, "controls": ctl, "nearest": near, "scopes": out, "predictions_371": preds,
            "natural_gate": {"g_nat": NG[ps]["g_nat"], "voynich_phi_ex_LM": phi_ex, "beyond": phi_ex > NG[ps]["g_nat"]}}


def main():
    NG = json.load(open(RES / "rule_natural.json"))
    VO = json.load(open(RES / "voynich.json"))
    R = {}
    for ps in ("PFX4", "PFX6"):
        R[ps] = verdict_set(ps, json.load(open(RES / f"models_{ps}.json")), VO[ps], NG)
    a, b = R["PFX4"]["scopes"]["eval"]["spelling_vs_set"], R["PFX6"]["scopes"]["eval"]["spelling_vs_set"]
    head = a if a == b else f"prefix-set dependent (PFX4: {a}; PFX6: {b})"
    verdict = {"headline_spelling_vs_set": head, "fit_rule": NG["fit_rule"]["selected"],
               "fit_rule_equals_PFX4": NG["fit_rule"]["equals_PFX4"]}
    for ps in R:
        verdict[ps] = {k: v for k, v in R[ps].items() if k != "D"}
        verdict[ps]["model_dists"] = R[ps]["D"]
    json.dump(verdict, open(RES / "verdict.json", "w"), indent=1)
    tables(R, VO, NG, head)
    print("HEADLINE:", head)
    for ps in R:
        for sc, o in R[ps]["scopes"].items():
            print(ps, sc, "| ss:", o["spelling_vs_set"], "(raw", o["spelling_vs_set_raw"] + ") | layout:", o["layout_component"],
                  "| all4:", o["models_fitting_all"], "| per measure:", o["per_measure"])
        print(ps, "gates", {sc: {k: g[k] for k in ("G_own", "G_ss", "G_lay", "G_pos")} for sc, g in R[ps]["gates"].items()})
        print(ps, "controls", R[ps]["controls"], "natural", R[ps]["natural_gate"])


def tables(R, VO, NG, head):
    T = ["# Round 98 tables\n", f"Headline (EVAL, spelling vs set): **{head}**.\n",
         f"FIT rule (first units, line-start / mid-line share > 1.5, >= 30 line starts): {NG['fit_rule']['selected']} "
         f"(equals PFX4: {NG['fit_rule']['equals_PFX4']}).\n", "| unit | LS n | LS share | mid share | ratio |", "|---|---|---|---|---|"]
    for u, d in list(NG["fit_rule"]["table"].items())[:16]:
        T.append(f"| {u} | {d['ls']} | {d['ls_share']:.3f} | {d['mid_share']:.3f} | {f(d['ratio'])} |")
    for ps in ("PFX4", "PFX6"):
        Mo = json.load(open(RES / f"models_{ps}.json"))
        r, V = R[ps], VO[ps]
        T.append(f"\n# {ps} {tuple(VO['psets'][ps])}\n")
        c = Mo["calibration"]["pooled"]
        T.append(f"Calibration (FIT pooled, LM): N {c['N_fit']}, R_prereg {c['R_prereg']:.3f}, r_u "
                 + ", ".join(f"{u} {x:.3f}" for u, x in c["r_u"].items()) + f"; SET q {c['set_q']:.3f}, |V| {c['set_size']}; "
                 f"SPELL map {len(c['spell_any_map'])} stems, residual " + ", ".join(f"{u} {x:.3f}" for u, x in c["spell_any_res"].items()) + ".\n")
        for sc in ("eval", "full", "evalA", "evalB"):
            D = r["D"][sc]
            vkey = SCOPES[sc][0]
            o = r["scopes"][sc]
            cls = o["classification"]
            T.append(f"## {ps} {sc}: model distributions (30 calibration seeds) and Voynich\n")
            T.append("| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |")
            T.append("|---|---|---|---|---|---|")
            for j in MODELS:
                T.append(f"| {j} | " + " | ".join(f"{D[j][k][0]:.3f} ± {D[j][k][1]:.3f}" for k in MEAS + ["M5"]) + " |")
            T.append("| **Voynich** | " + " | ".join(f"{V[vkey]['measures'][k]:.3f}" for k in MEAS + ["M5"]) + " |\n")
            T.append("| measure | " + " | ".join(MODELS) + " | models that fit |")
            T.append("|---|" + "---|" * len(MODELS) + "---|")
            for k in MEAS:
                T.append(f"| {MNAME[k]} | " + " | ".join(f"z {cls['z'][f'{j}|{k}']:+.1f} (p {cls['holm_p'][f'{j}|{k}']:.2g})" for j in MODELS)
                         + f" | {', '.join(cls['per_measure'][k]) or 'none'} |")
            T.append(f"\nSpelling vs set: **{o['spelling_vs_set']}** (raw: {o['spelling_vs_set_raw']}); layout: {o['layout_component']} "
                     f"(raw {o['layout_raw']}); models fitting all four: {o['models_fitting_all'] or 'none'}; nearest: {o['nearest']}; gates from {o['gate_scope']}.\n")
        T.append(f"## {ps} instrument gates (validation seeds)\n")
        T.append("| scope | own-fit SPELL/SET/WRAP/S+W/SET+W | G-ss shares | G-lay shares | G-pos (SPELL10 -> spelling) |")
        T.append("|---|---|---|---|---|")
        for sc, g in r["gates"].items():
            T.append(f"| {sc} | " + "/".join(f"{g['own_fit_share'][j]:.2f}" for j in MODELS) + " | "
                     + ", ".join(f"{x:.2f}" for x in g["ss_shares"].values()) + f" ({'pass' if g['G_ss'] else 'FAIL'}) | "
                     + ", ".join(f"{x:.2f}" for x in g["lay_shares"].values()) + f" ({'pass' if g['G_lay'] else 'FAIL'}) | "
                     + f"{f(g['pos_share'])} ({'pass' if g['G_pos'] else 'FAIL'}) |")
        ctl = r["controls"]
        T.append(f"\nShuffled Voynich: S and Cs not Holm-significant in {ctl['shuffled_nonsig_share']:.2f} of seeds "
                 f"({'pass' if ctl['shuffled_pass'] else 'FAIL'}); median lambda {ctl['shuffled_lambda_median']:.3f}. "
                 f"Timm EVAL pass {ctl['timm_eval_pass']}, full pass {ctl['timm_full_pass']}.\n")
        T.append(f"## {ps} controls and references (EVAL; medians over 30 seeds or single corpus)\n")
        T.append("| corpus | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 | nearest model |")
        T.append("|---|---|---|---|---|---|---|")
        for kind in ("shuffled", "ADD", "LEX_freq", "SPELL10"):
            rows = Mo["sims"][f"{kind}|ctl|eval"]
            T.append(f"| {kind} | " + " | ".join(f"{st.median(x['measures'][k] for x in rows):.3f}" for k in MEAS + ["M5"])
                     + f" | {r['nearest'][kind]} |")
        for name in ("timm|eval", "timm|full", "herbarium_de", "pittura_it", "pliny_la"):
            x = Mo["single"][name]
            T.append(f"| {name} (N {x['N']}) | " + " | ".join(f"{x['measures'][k]:.3f}" for k in MEAS + ["M5"])
                     + f" | {r['nearest'].get(name, '-')} |")
        T.append(f"\n## {ps} natural-text gate (part A, full text, letter prefix set)\n")
        T.append("| text | N | R_prereg | phi_ex LM (sd) | phi_ex unmatched | z C / B / S / P / Cs (LM) |")
        T.append("|---|---|---|---|---|---|")
        for n in ("herbarium_de", "pittura_it", "pliny_la"):
            a, b = NG[ps][n]["LM"], NG[ps][n]["unmatched"]
            T.append(f"| {n} | {a['N']} | {a['R_prereg']:.3f} | {a['phi_ex']:.3f} ({a['phi_null_sd']:.3f}) | {b['phi_ex']:.3f} | "
                     + " / ".join(f"{a['z'][k]:+.1f}" for k in ("C", "B", "S", "P", "Cs")) + " |")
        ng = r["natural_gate"]
        T.append(f"\ng_nat = {ng['g_nat']:.3f}; Voynich EVAL phi_ex LM = {ng['voynich_phi_ex_LM']:.3f} -> {'beyond' if ng['beyond'] else 'within'} natural layout.\n")
        T.append(f"#371 predictions on EVAL: {r['predictions_371']}\n")
        T.append(f"## {ps} Voynich part A (R_prereg; 200-replicate null)\n")
        T.append("| scored set | N | R_prereg | C z | B z | S z | P z | Cs z | phi_ex | Holm max p |")
        T.append("|---|---|---|---|---|---|---|---|---|---|")
        for key, x in V.items():
            o, s = x["obs"], x["summary"]
            T.append(f"| {key} | {o['N']} | {o['R_prereg']:.3f} | " + " | ".join(f"{s[k]['z']:+.1f}" for k in ("C", "B", "S", "P", "Cs"))
                     + f" | {s['phi_ex']:.3f} | {max(s['holm'].values()):.2g} |")
        for key in ("eval|LM", "full|LM", "evalA|LM", "evalB|LM"):
            o = V[key]["obs"]
            T.append(f"\n### {ps} per-stem families, {key} (top 18; E = N m_LM(F))\n")
            T.append("| stem | bare O | prefixed O | family O / E | ratio | Poisson sd | by prefix |")
            T.append("|---|---|---|---|---|---|---|")
            for x in o["stems"]:
                bp = ", ".join(f"{u} {n}" for u, n in x["by_prefix"].items() if n) or "-"
                T.append(f"| {x['stem'].replace('.', '')} | {x['O_bare']} | {x['O_pfx']} | {x['O_fam']} / {x['E_fam_LM']:.1f} | "
                         f"{f(x['ratio'])} | {f(x['poisson_sd_ratio'])} | {bp} |")
            T.append(f"\nSpearman(log ratio, log mid-line family frequency) = {f(o.get('spearman_ratio_freq'), 2, True)}; B18 = {o['B18']}.")
    if "RULE" in VO:
        T.append("\n# FIT-rule set (sensitivity, no models)\n")
        for key, x in VO["RULE"].items():
            if key in ("eval|LM", "full|LM"):
                T.append(f"- {key}: " + ", ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in x["measures"].items()))
    (RES / "tables.md").write_text("\n".join(T) + "\n")


if __name__ == "__main__":
    main()
