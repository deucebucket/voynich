#!/usr/bin/env python3
"""Round 110 T1 verdict (prereg PREREG110_FOLLOWUPS.md, T1): round 98's classify / Holm over 20 cells / gates per
direction and prefix set; natural-text separation against round 98's g_nat and the size-matched g_nat; round 98
quire-split mix TVD for reference. -> results110/t1_verdict.json, results110/t1_tables.md"""
import json, pathlib, statistics as st, importlib.util, collections, sys
HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
_spec = importlib.util.spec_from_file_location("v98", BASE / "scripts98" / "984_verdict.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)
RES = BASE / "results110"
MODELS, MEAS = V.MODELS, V.MEAS


def quire_tvd():
    _s = importlib.util.spec_from_file_location("t1lib", HERE / "1100_t1_lib.py")
    T = importlib.util.module_from_spec(_s); sys.modules["t1lib"] = T; _s.loader.exec_module(T)
    sp = T.split()
    qp = T.L.M.K53.quire_of_page()
    sp2 = dict(sp, pages={"H1": {p for p in sp["page_meta"] if qp.get(p) in T.L.M.K53.FIT_Q},
                          "H2": {p for p in sp["page_meta"] if qp.get(p) in T.L.M.K53.EVAL_Q}})
    return {"balanced": T.mix_table(sp), "round98_quire_split_B": T.mix_table(sp2)}


def main():
    Mo = json.load(open(RES / "t1_models.json"))
    VO = json.load(open(RES / "t1_voynich.json"))
    GP = json.load(open(RES / "t1_gates_pre.json"))
    NG98 = json.load(open(BASE / "results98" / "rule_natural.json"))
    R, lines = {}, []
    for dk, sims in Mo["sims"].items():
        d, ps = dk.split("|")
        D = V.dists(sims, "cal", "eval")
        g = GP[dk]
        vm = VO[ps][f"{d}|eval|LM"]
        cls = V.classify(vm["measures"], D)
        ok_ss = g["G_ss"] and g["G_pos"] and g["G_own"]["SPELL"] and g["G_own"]["SET"] and g["shuffled_pass"]
        ok_lay = g["G_lay"] and g["G_own"]["WRAP"]
        phi = vm["summary"]["phi_ex"]
        gsz = Mo["single"][f"g_nat_size|{d}|{ps}"]
        t = Mo["single"][f"timm|{d}|{ps}"]
        near = {}
        for kind in ("shuffled", "ADD", "SPELL10"):
            rows = sims[f"{kind}|ctl|eval"]
            near[kind] = dict(collections.Counter(V.nearest(r["measures"], D) for r in rows))
            near[kind + "_labels"] = dict(collections.Counter(V.classify(r["measures"], D)["spelling_vs_set"] for r in rows))
        R[dk] = {"spelling_vs_set": cls["spelling_vs_set"] if ok_ss else "inconclusive (instrument)",
                 "spelling_vs_set_raw": cls["spelling_vs_set"],
                 "layout": cls["layout_component"] if ok_lay else "inconclusive (instrument)", "layout_raw": cls["layout_component"],
                 "per_measure": cls["per_measure"], "models_fitting_all": cls["models_fitting_all"], "z": cls["z"], "holm_p": cls["holm_p"],
                 "nearest": V.nearest(vm["measures"], D), "measures": vm["measures"], "model_dists": D, "gates": g,
                 "timm_pass": min(V.holm({"S": t["p"]["S"], "Cs": t["p"]["Cs"]}).values()) >= 0.05, "timm_z": t["z"],
                 "natural": {"phi_ex_LM": phi, "g_nat_round98": NG98[ps]["g_nat"], "g_nat_size": gsz,
                             "beyond_size": phi > gsz, "beyond_round98": phi > NG98[ps]["g_nat"],
                             "nat_rows": {n: Mo["single"][f"nat|{d}|{ps}|{n}"] for n in ("herbarium_de", "pittura_it", "pliny_la")}},
                 "controls_nearest": near}
    head = {}
    for d in ("d1", "d2"):
        a, b = R[f"{d}|PFX4"]["spelling_vs_set"], R[f"{d}|PFX6"]["spelling_vs_set"]
        head[d] = a if a == b else f"prefix-set dependent (PFX4: {a}; PFX6: {b})"
    headline = head["d1"] if head["d1"] == head["d2"] else f"{head['d1']} [split-direction dependent; mirror d2: {head['d2']}]"
    out = {"headline": headline, "per_direction": head, "results": R, "mix": quire_tvd()}
    json.dump(out, open(RES / "t1_verdict.json", "w"), indent=1, default=float)
    print("T1 HEADLINE:", headline)
    for dk, r in R.items():
        print(dk, "|", r["spelling_vs_set"], "(raw", r["spelling_vs_set_raw"] + ") | layout", r["layout"], "| per measure", r["per_measure"],
              "| nearest", r["nearest"], "| phi_ex %.3f g_size %.3f g98 %.3f" % (r["natural"]["phi_ex_LM"], r["natural"]["g_nat_size"], r["natural"]["g_nat_round98"]))
    # tables
    Tt = [f"# Round 110 T1 tables\n\nHeadline: **{headline}**\n",
          f"Mix TVD (section x hand, eligible lines): balanced split {out['mix']['balanced']['tvd_section_hand']:.3f}; "
          f"round-98 quire split within B {out['mix']['round98_quire_split_B']['tvd_section_hand']:.3f}.\n"]
    for dk, r in R.items():
        D = r["model_dists"]
        Tt.append(f"## {dk}: model distributions (30 calibration seeds) and Voynich EVAL half\n")
        Tt.append("| model | M1 lambda | M2 z_S | M3 z_Cs | M4 D | M5 B18 |\n|---|---|---|---|---|---|")
        for j in MODELS:
            Tt.append(f"| {j} | " + " | ".join(f"{D[j][k][0]:.3f} ± {D[j][k][1]:.3f}" for k in MEAS + ["M5"]) + " |")
        Tt.append("| **Voynich** | " + " | ".join(f"{r['measures'][k]:.3f}" for k in MEAS + ["M5"]) + " |\n")
        Tt.append("| measure | " + " | ".join(MODELS) + " | fit |\n|---|" + "---|" * len(MODELS) + "---|")
        for k in MEAS:
            Tt.append(f"| {V.MNAME[k]} | " + " | ".join(f"z {r['z'][f'{j}|{k}']:+.1f} (p {r['holm_p'][f'{j}|{k}']:.2g})" for j in MODELS)
                      + f" | {', '.join(r['per_measure'][k]) or 'none'} |")
        g = r["gates"]
        Tt.append(f"\nSpelling vs set: **{r['spelling_vs_set']}** (raw {r['spelling_vs_set_raw']}); layout {r['layout']}; nearest {r['nearest']}. "
                  f"Gates: own " + "/".join(f"{g['own_fit_share'][j]:.2f}" for j in MODELS) + f"; G-ss {'pass' if g['G_ss'] else 'FAIL'} "
                  f"({', '.join(f'{x:.2f}' for x in g['ss_shares'].values())}); G-lay {'pass' if g['G_lay'] else 'FAIL'}; "
                  f"G-pos {g['pos_share']:.2f}; shuffled {g['shuffled_nonsig_share']:.2f}. Timm pass {r['timm_pass']}. "
                  f"phi_ex LM {r['natural']['phi_ex_LM']:.3f} vs g_nat size-matched {r['natural']['g_nat_size']:.3f} / round 98 {r['natural']['g_nat_round98']:.3f}. "
                  f"Controls: {r['controls_nearest']}\n")
    for ps in ("PFX4", "PFX6"):
        Tt.append(f"## Part A, {ps} (200-replicate null)\n\n| scored set | N | R_prereg | C z | B z | S z | P z | Cs z | phi_ex |\n|---|---|---|---|---|---|---|---|---|")
        for key, x in VO[ps].items():
            o, s = x["obs"], x["summary"]
            Tt.append(f"| {key} | {o['N']} | {o['R_prereg']:.3f} | " + " | ".join(f"{s[k]['z']:+.1f}" for k in ("C", "B", "S", "P", "Cs")) + f" | {s['phi_ex']:.3f} |")
        o = VO[ps]["d1|eval|LM"]["obs"]
        Tt.append(f"\n### {ps} per-stem families, d1 EVAL half (H2)\n\n| stem | family O / E | ratio | by prefix |\n|---|---|---|---|")
        for x in o["stems"]:
            bp = ", ".join(f"{u} {n}" for u, n in x["by_prefix"].items() if n) or "-"
            Tt.append(f"| {x['stem'].replace('.', '')} | {x['O_fam']} / {x['E_fam_LM']:.1f} | {V.f(x['ratio'])} | {bp} |")
        Tt.append("")
    (RES / "t1_tables.md").write_text("\n".join(Tt) + "\n")


if __name__ == "__main__":
    main()
