#!/usr/bin/env python3
"""Round 83 tables and verdict (prereg scripts83/PREREG83_SQUEEZE_FINAL_SIGN.md).
Reads results83/calibration.json, lines.json; writes results83/verdict.json and tables.md."""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common83 as K  # noqa: E402

M9, W7 = K.M9, K.W7
FMT = {"h2": "%.3f", "wl": "%.2f", "ttr": "%.3f", "hapax": "%.3f", "dbl": "%.2f", "F1": "%.3f", "edge": "%.3f",
       "close": "%+.4f", "cpl": "%.3f"}


def cell(v, z, ok):
    return (FMT[v[0]] % v[1]) + " (%+.1f)%s" % (z, "*" if ok else "")


def main():
    cal = K.jload(K.RES / "calibration.json")
    LN = K.jload(K.RES / "lines.json")
    T = cal["targets"]
    groups = {(g["target"], g["arm"], g["variant"], g["mode"]): g for g in LN["groups"]}
    out = {"arms": {}}
    md = []
    P = md.append

    def setting(target, arm):
        fs = LN["fit_selected"][f"{target}|{arm}"]
        g = groups[(target, arm, fs["variant"], fs["mode"])]
        fam = g["reported"]
        r = g[fam]
        zown = T[target]["own_z"][arm]
        match = {m: K.matched(r["z"], zown, m) for m in M9}
        return {"variant": fs["variant"], "mode": fs["mode"], "K": fs["K"], "family": fam,
                "p": g["search"][fam]["p"], "Jfit": g["search"][fam]["Jfit"], "J9": r["J"],
                "metrics": r["metrics"], "z": r["z"], "z_m": r["z_m"], "match": match,
                "guard_pass": g["guard_pass"], "allow": {m: K.allowance(zown, m) for m in M9}}

    def sweep(target, arm, fam):
        sw = LN["sweeps"][f"{target}|{arm}|{fam}"]
        ps = [float(p) for p in sw]
        zown = T[target]["own_z"][arm]
        pF1 = min(ps, key=lambda p: abs(sw[str(p)]["fit"]["z"]["F1"]))
        pE = min(ps, key=lambda p: abs(sw[str(p)]["fit"]["z"]["edge"]))
        h2ok = K.matched(sw[str(pF1)]["eval"]["z"], zown, "h2")
        fires = abs(pF1 - pE) > 0.10 + 1e-9 or not h2ok
        rows = [(p, sw[str(p)]["eval"]["metrics"], sw[str(p)]["eval"]["z"]) for p in ps]
        return {"p_F1": pF1, "p_edge": pE, "h2_match_at_pF1": h2ok, "fires": fires, "rows": rows}

    # ---------------- per arm
    for arm in K.ARMS:
        v = setting("voynich", arm)
        pc = setting(f"pc_{arm}", arm)
        pc["p_ok"] = abs(pc["p"] - K.PC_P) <= 0.10 + 1e-9
        pc["pass"] = all(pc["match"].values()) and pc["p_ok"]
        spv = sweep("voynich", arm, v["family"])
        spc = sweep(f"pc_{arm}", arm, pc["family"])
        spv["validated"] = not spc["fires"]
        spec = {}
        for n in ("n1_shuffled", "n2_timm"):
            s = setting(n, arm)
            spec[n] = {"setting": s, "matches_all9": all(s["match"].values())}
        spec_fires = any(x["matches_all9"] for x in spec.values())
        out["arms"][arm] = {"voynich": v, "pc": pc, "split_p": spv, "split_p_pc": spc, "specificity": spec,
                            "specificity_fires": spec_fires}
    # Holm over 9 metrics x 2 arms for the Voynich settings
    tests = [(arm, m, K.norm_p2(out["arms"][arm]["voynich"]["z"][m])) for arm in K.ARMS for m in M9]
    hp = K.holm([t[2] for t in tests], 0.01)
    for (arm, m, p), sig in zip(tests, hp):
        a = out["arms"][arm]["voynich"]
        a.setdefault("clear_miss", {})[m] = bool(sig and not a["match"][m])
        a.setdefault("p_two_sided", {})[m] = p
    cats = {}
    for arm in K.ARMS:
        A = out["arms"][arm]
        v, pc = A["voynich"], A["pc"]
        miss = [m for m in M9 if v["clear_miss"][m]]
        grey = [m for m in M9 if not v["match"][m] and not v["clear_miss"][m]]
        split = A["split_p"]["fires"] and A["split_p"]["validated"]
        pcm = [m for m in M9 if pc["match"][m]]
        if pc["pass"] and all(v["match"].values()) and not split and not A["specificity_fires"]:
            cat = "family viable on these metrics"
        elif pc["pass"] and (miss or split):
            cat = "family fails on its own terms"
        else:
            cat = "inconclusive"
        A["category"] = cat
        A["clear_misses"] = miss
        A["clear_misses_pc_matched"] = [m for m in miss if m in pcm]
        A["grey"] = grey
        A["pc_matched"] = pcm
        cats[arm] = cat
    # best category for the hypothesis: viable > inconclusive > fails
    order = ["family viable on these metrics", "inconclusive", "family fails on its own terms"]
    best = min(cats.values(), key=order.index)
    out["round_verdict"] = best
    out["categories"] = cats

    # ---------------- descriptive: any Voynich (c) setting at any K
    anyrows = []
    for g in LN["groups"]:
        if g["target"] != "voynich":
            continue
        zown = T["voynich"]["own_z"][g["arm"]]
        for k, r in g["allK_c"].items():
            mt = {m: K.matched(r["z"], zown, m) for m in M9}
            anyrows.append({"arm": g["arm"], "variant": g["variant"], "mode": g["mode"], "K": int(k),
                            "p": g["allK_c_meta"][k]["p"], "J9": r["J"], "match": mt, "metrics": r["metrics"], "z": r["z"],
                            "tri_F1_cpl": all(mt[m] for m in ["h2", "wl", "ttr", "F1", "cpl"]),
                            "all9": all(mt.values()), "n_match": sum(mt.values())})
    out["any_setting"] = {"n": len(anyrows), "n_tri_F1_cpl": sum(r["tri_F1_cpl"] for r in anyrows),
                          "n_all9": sum(r["all9"] for r in anyrows),
                          "heldout_argmin": min(anyrows, key=lambda r: r["J9"]),
                          "tri_F1_cpl_rows": [r for r in anyrows if r["tri_F1_cpl"]]}
    # closest per metric over all (c) settings
    out["closest_per_metric"] = {m: min(({"v": r["metrics"][m], "z": r["z"][m], "arm": r["arm"], "variant": r["variant"],
                                          "mode": r["mode"], "K": r["K"]} for r in anyrows), key=lambda x: abs(x["z"]))
                                 for m in M9}

    # ---------------- tables
    V = T["voynich"]["metrics"]
    P("## Voynich halves and yardsticks\n")
    P("| metric | FIT | EVAL | s_m (EVAL) | s_w IT | s_w LA | own z (IT s_w) | own z (LA s_w) |")
    P("|---|---|---|---|---|---|---|---|")
    for m in M9:
        P(f"| {m} | {FMT[m] % V['fit'][m]} | {FMT[m] % V['eval'][m]} | {cal['sd_m']['eval'][m]:.4f} | "
          f"{cal['sd_w']['IT']['eval'][m]:.4f} | {cal['sd_w']['LA']['eval'][m]:.4f} | "
          f"{T['voynich']['own_z']['IT'][m]:+.2f} | {T['voynich']['own_z']['LA'][m]:+.2f} |")
    P("")
    P("## Controls as candidates against Voynich EVAL (z on s_w of arm IT; `*` = within allowance)\n")
    P("| candidate | " + " | ".join(M9) + " |")
    P("|---" * (len(M9) + 1) + "|")
    zo = T["voynich"]["own_z"]["IT"]
    for nm, met in (("N1 shuffled Voynich", T["n1_shuffled"]["metrics"]["eval"]), ("N2 Timm", T["n2_timm"]["metrics"]["eval"]),
                    ("plain source IT (unsqueezed)", cal["pipeline_check"]["IT"]["plain_eval"]),
                    ("plain source LA (unsqueezed)", cal["pipeline_check"]["LA"]["plain_eval"])):
        arm = "LA" if "LA" in nm else "IT"
        z = K.zvec(met, V["eval"], cal["sd_w"][arm]["eval"], M9)
        P(f"| {nm} | " + " | ".join(cell((m, met[m]), z[m], K.matched(z, T['voynich']['own_z'][arm], m)) for m in M9) + " |")
    P("")
    P("## Positive controls (planted K 9, p 0.75, fin_letter, token; cross-assigned halves)\n")
    P("| arm | FIT-selected | p | " + " | ".join(M9) + " | J9 | pass |")
    P("|---" * (len(M9) + 5) + "|")
    for arm in K.ARMS:
        pc = out["arms"][arm]["pc"]
        tgt = T[f"pc_{arm}"]["metrics"]["eval"]
        P(f"| {arm} target | | 0.75 | " + " | ".join(FMT[m] % tgt[m] for m in M9) + " | | |")
        P(f"| {arm} | {pc['variant']} {pc['mode']} K{pc['K']} ({pc['family']}) | {pc['p']:.2f} | "
          + " | ".join(cell((m, pc['metrics'][m]), pc['z'][m], pc['match'][m]) for m in M9)
          + f" | {pc['J9']:.2f} | {'PASS' if pc['pass'] else 'FAIL'} |")
    P("")
    P("## Voynich: FIT-selected setting per arm (held-out EVAL; z on s_w; `*` match; `!` Holm clear miss)\n")
    P("| arm | setting | p | " + " | ".join(M9) + " | J9 | category |")
    P("|---" * (len(M9) + 4) + "|")
    for arm in K.ARMS:
        A = out["arms"][arm]
        v = A["voynich"]
        cs = []
        for m in M9:
            c = cell((m, v["metrics"][m]), v["z"][m], v["match"][m])
            cs.append(c + ("!" if v["clear_miss"][m] else ""))
        P(f"| {arm} | {v['variant']} {v['mode']} K{v['K']} ({v['family']}) | {v['p']:.2f} | " + " | ".join(cs)
          + f" | {v['J9']:.2f} | {A['category']} |")
    P("")
    P("## Voynich: every (variant, mode) at its FIT-best K (held-out; reported family per guard)\n")
    P("| arm | variant | mode | K | p | " + " | ".join(M9) + " | J9 | (b) J9 | guard | (a) null J7 median / rank of (c) |")
    P("|---" * (len(M9) + 9) + "|")
    for g in LN["groups"]:
        if g["target"] != "voynich":
            continue
        zown = T["voynich"]["own_z"][g["arm"]]
        r = g[g["reported"]]
        cj7 = g["search"]["c"]["eval7"]["J7"]
        rank = int(np.sum(np.array(g["null_a_J7"]) < cj7))
        P(f"| {g['arm']} | {g['variant']} | {g['mode']} | {g['K']} | {g['search'][g['reported']]['p']:.2f} | "
          + " | ".join(cell((m, r['metrics'][m]), r['z'][m], K.matched(r['z'], zown, m)) for m in M9)
          + f" | {r['J']:.2f} | {g['b']['J']:.2f} | {'pass' if g['guard_pass'] else 'FAIL'} | "
          f"{np.median(g['null_a_J7']):.2f} / {rank} of 30 |")
    P("")
    P("## Negative targets: FIT-selected setting per arm, matched against its own target (held-out)\n")
    P("| target | arm | setting | p | " + " | ".join(M9) + " | matches all 9 |")
    P("|---" * (len(M9) + 5) + "|")
    for arm in K.ARMS:
        for n, x in out["arms"][arm]["specificity"].items():
            s = x["setting"]
            P(f"| {n} | {arm} | {s['variant']} {s['mode']} K{s['K']} ({s['family']}) | {s['p']:.2f} | "
              + " | ".join(cell((m, s['metrics'][m]), s['z'][m], s['match'][m]) for m in M9)
              + f" | {'yes' if x['matches_all9'] else 'no'} |")
    P("")
    P("## One p for F1 and edge: p sweep at the FIT-selected partition (held-out values, z on s_w)\n")
    for arm in K.ARMS:
        for lab, sp in (("Voynich", out["arms"][arm]["split_p"]), ("PC", out["arms"][arm]["split_p_pc"])):
            P(f"**{arm} {lab}**: p_F1 (FIT) {sp['p_F1']:.2f}, p_edge (FIT) {sp['p_edge']:.2f}, h2 matched at p_F1: "
              f"{sp['h2_match_at_pF1']}; split p fires: {sp['fires']}\n")
            P("| p | h2 | F1 | edge | dbl | ttr | cpl |")
            P("|---|---|---|---|---|---|---|")
            for p, mt, z in sp["rows"]:
                P(f"| {p:.2f} | " + " | ".join("%s (%+.1f)" % (FMT[m] % mt[m], z[m]) for m in ["h2", "F1", "edge", "dbl", "ttr", "cpl"]) + " |")
            P("")
    P("## Closure instrument (running laying, no skipped word) and plain squeeze (p 0)\n")
    P("| arm | close gap 1 (z) | close gap 0 (z) | pass (gap 0 z >= +3) | p 0: F1 (z) | p 0: edge (z) |")
    P("|---|---|---|---|---|---|")
    out["closure_check"] = {}
    for arm in K.ARMS:
        v = out["arms"][arm]["voynich"]
        g0 = LN["gap0"][f"{arm}|{v['family']}"]
        sw = LN["sweeps"][f"voynich|{arm}|{v['family']}"]["0.0"]["eval"]
        ok = g0["z"]["close"] >= 3
        out["closure_check"][arm] = {"gap0_close": g0["metrics"]["close"], "gap0_z": g0["z"]["close"], "pass": ok,
                                     "p0_F1": sw["metrics"]["F1"], "p0_F1_z": sw["z"]["F1"]}
        P(f"| {arm} | {v['metrics']['close']:+.4f} ({v['z']['close']:+.1f}) | {g0['metrics']['close']:+.4f} ({g0['z']['close']:+.1f}) | "
          f"{ok} | {sw['metrics']['F1']:.3f} ({sw['z']['F1']:+.1f}) | {sw['metrics']['edge']:.3f} ({sw['z']['edge']:+.1f}) |")
    P("")
    a = out["any_setting"]
    P(f"## Any setting (descriptive, all {a['n']} Voynich (c) settings over arm x variant x mode x K)\n")
    P(f"Triangle + F1 + cpl matched together: {a['n_tri_F1_cpl']}; all 9: {a['n_all9']}.\n")
    h = a["heldout_argmin"]
    P(f"Held-out argmin J9: {h['arm']} {h['variant']} {h['mode']} K{h['K']} p {h['p']:.2f}, J9 {h['J9']:.2f}, "
      f"{h['n_match']} of 9 matched.\n")
    P("| metric | Voynich EVAL | closest | z | setting |")
    P("|---|---|---|---|---|")
    for m, c in out["closest_per_metric"].items():
        P(f"| {m} | {FMT[m] % V['eval'][m]} | {FMT[m] % c['v']} | {c['z']:+.1f} | {c['arm']} {c['variant']} {c['mode']} K{c['K']} |")
    P("")
    P("Distribution of matched metrics over all (c) settings:\n")
    P("| metric | settings matched |")
    P("|---|---|")
    allrows = []
    for g in LN["groups"]:
        if g["target"] == "voynich":
            zown = T["voynich"]["own_z"][g["arm"]]
            for k, r in g["allK_c"].items():
                allrows.append({m: K.matched(r["z"], zown, m) for m in M9})
    for m in M9:
        P(f"| {m} | {sum(r[m] for r in allrows)} of {len(allrows)} |")
    open(K.RES / "tables.md", "w").write("\n".join(md) + "\n")
    K.jdump(out, K.RES / "verdict.json")
    print("\n".join(md))
    print("CATEGORIES", cats, "ROUND", out["round_verdict"])


if __name__ == "__main__":
    main()
