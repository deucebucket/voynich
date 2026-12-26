#!/usr/bin/env python3
"""Round 86 gates, Voynich verdict and tables (prereg scripts86/PREREG86_GAP_CLOSURE.md).
Reads results86/controls.json, results86/voynich.json -> results86/verdict.json, results86/tables.md"""
import sys, json, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common86 as C  # noqa: E402

M = C.MEASURES


def rate(rows, pred):
    return float(np.mean([1.0 if pred(r) else 0.0 for r in rows]))


def med(rows, f):
    return float(np.median([f(r) for r in rows]))


def main():
    ctl = json.load(open(C.RES / "controls.json"))
    voy = json.load(open(C.RES / "voynich.json"))
    gates, summ = {}, {}
    for g in ctl:
        for t, rows in ctl[g].items():
            lab = collections.Counter(r["class"]["label"] for r in rows)
            summ[f"{g}|{t}"] = {
                "labels": dict(lab), "n_seeds": len(rows),
                "coupled": rate(rows, lambda r: r["class"]["coupled"]),
                "weaker": rate(rows, lambda r: r["class"]["weaker"]),
                "edge": rate(rows, lambda r: r["class"]["edge"]),
                "median": {"gap": {m: med(rows, lambda r: r["gap"][m]) for m in M},
                           "wl": {m: med(rows, lambda r: r["wl"][m]) for m in M},
                           "brk": {m: med(rows, lambda r: r["brk"][m]) for m in M},
                           "D_wl": {m: med(rows, lambda r: r["D_wl"][m]) for m in M},
                           "EI_start": med(rows, lambda r: r["edge"]["start"]["EI"]),
                           "EI_end": med(rows, lambda r: r["edge"]["end"]["EI"]),
                           "z_start": med(rows, lambda r: r["edge"]["start"]["z"]),
                           "z_end": med(rows, lambda r: r["edge"]["end"]["z"]),
                           "alt_ratio": med(rows, lambda r: r["edge"]["alt"]["ratio"])}}
    T = ["latin_bede", "herbarium_de", "pittura_it"]
    def lab_rate(g, t, labs):
        rows = ctl[g][t]
        return rate(rows, lambda r: r["class"]["label"] in labs)
    gates["NAT"] = {t: lab_rate("NAT", t, {"OPEN", "OPEN-MARKED"}) for t in T}
    gates["LINE"] = {t: lab_rate("LINE", t, {"OPEN"}) for t in T}
    gates["SEG"] = {t: lab_rate("SEG", t, {"CLOSED"}) for t in T}
    gp = {g: sum(v >= 0.8 for v in gates[g].values()) >= 2 for g in ("NAT", "LINE", "SEG")}
    gates["VSEG"] = lab_rate("VSEG", "voynich", {"CLOSED"})
    gp["VSEG"] = gates["VSEG"] >= 0.8
    vn = ctl["VNEG"]["voynich"]
    gates["VNEG"] = {"weaker": rate(vn, lambda r: r["class"]["weaker"]), "edge": rate(vn, lambda r: r["class"]["edge"])}
    gp["VNEG_weaker"] = gates["VNEG"]["weaker"] <= 0.10
    gp["VNEG_edge"] = gates["VNEG"]["edge"] <= 0.10
    gates["VSHUF"] = rate(ctl["VSHUF"]["voynich"], lambda r: r["class"]["coupled"])
    gp["VSHUF"] = gates["VSHUF"] <= 0.10
    instrument_ok = all(gp[g] for g in ("NAT", "LINE", "SEG", "VSEG"))

    pg, bf = voy["page"], voy["bifolium"]
    cl = pg["class"]
    # apply negative-control drops
    label = cl["label"]
    dropped = []
    if not gp["VNEG_weaker"]:
        dropped.append("D_wl")
    if not gp["VNEG_edge"]:
        dropped.append("edge")
    if dropped:
        coupled, weaker, edge = cl["coupled"], cl["weaker"] and "D_wl" not in dropped, cl["edge"] and "edge" not in dropped
        if coupled and not weaker:
            label = "OPEN-MARKED" if edge else "OPEN"
        elif coupled:
            label = "PARTIAL"
        elif weaker:
            label = "CLOSED" if edge else "CLOSED-UNMARKED"
        else:
            label = "INDETERMINATE"
    bif_cp = C.holm({m: bf["gap"][m]["p"] for m in M})
    bif_coupled = any(v < 0.05 for v in bif_cp.values())
    if not instrument_ok:
        verdict = "inconclusive (instrument)"
    elif bif_coupled != cl["coupled"]:
        verdict = "unresolved (null-dependent)"
    else:
        verdict = label
    ratio = {m: pg["gap"][m]["z"] / pg["wl_ref"][m]["z_mean"] if pg["wl_ref"][m]["z_mean"] else None for m in M}
    out = {"gates": gates, "gate_pass": gp, "instrument_ok": instrument_ok, "control_summary": summ,
           "voynich_class": cl, "dropped_by_negative_controls": dropped, "label_after_drops": label,
           "bifolium_holm_gap": bif_cp, "bifolium_coupled": bif_coupled, "verdict": verdict,
           "ratio_gap_over_wl": ratio}
    # ---- secondary reading (deviation D1): edge family with position-key matching
    ek_path = C.RES / "controls_edge_key.json"
    if ek_path.exists():
        ek = json.load(open(ek_path))
        def relabel(r, e):
            ep = C.holm({k: e[k]["p"] for k in ("start", "end")})
            edge = any(v < 0.05 for v in ep.values())
            cp_, wk = r["class"]["coupled"], r["class"]["weaker"]
            if cp_ and not wk:
                return "OPEN-MARKED" if edge else "OPEN", edge
            if cp_:
                return "PARTIAL", edge
            if wk:
                return ("CLOSED" if edge else "CLOSED-UNMARKED"), edge
            return "INDETERMINATE", edge
        sec2, labs2 = {}, {}
        for g in ek:
            for t, rows in ek[g].items():
                base = {r["seed"]: r for r in ctl[g][t]}
                L2 = [relabel(base[x["seed"]], x["edge_key"]) for x in rows]
                labs2[(g, t)] = L2
                sec2[f"{g}|{t}"] = {"labels": dict(collections.Counter(l for l, _ in L2)),
                                    "edge_rate": float(np.mean([e for _, e in L2])),
                                    "median_z_start": float(np.median([x["edge_key"]["start"]["z"] for x in rows])),
                                    "median_z_end": float(np.median([x["edge_key"]["end"]["z"] for x in rows])),
                                    "median_EI_start": float(np.median([x["edge_key"]["start"]["EI"] for x in rows])),
                                    "median_EI_end": float(np.median([x["edge_key"]["end"]["EI"] for x in rows]))}
        r2 = lambda g, t, labs: float(np.mean([l in labs for l, _ in labs2[(g, t)]]))
        g2 = {"NAT": {t: r2("NAT", t, {"OPEN", "OPEN-MARKED"}) for t in T},
              "LINE": {t: r2("LINE", t, {"OPEN"}) for t in T},
              "SEG": {t: r2("SEG", t, {"CLOSED"}) for t in T},
              "VSEG": r2("VSEG", "voynich", {"CLOSED"}),
              "VNEG_edge": float(np.mean([e for _, e in labs2[("VNEG", "voynich")]]))}
        gp2 = {g: sum(v >= 0.8 for v in g2[g].values()) >= 2 for g in ("NAT", "LINE", "SEG")}
        gp2["VSEG"] = g2["VSEG"] >= 0.8
        gp2["VNEG_edge"] = g2["VNEG_edge"] <= 0.10
        ok2 = all(gp2[g] for g in ("NAT", "LINE", "SEG", "VSEG"))
        lab_v, edge_v = relabel({"class": cl}, pg["edge_key"])
        out["secondary_D1"] = {"gates": g2, "gate_pass": gp2, "instrument_ok": ok2, "control_summary": sec2,
                               "voynich_label": lab_v, "voynich_edge": edge_v,
                               "voynich_edge_key": pg["edge_key"],
                               "verdict": (lab_v if ok2 and bif_coupled == cl["coupled"] else "inconclusive")}
    # ---- secondary reading (deviation D3): edge z calibrated by the spread of the edge z over the
    # null-edge control seeds (NAT, LINE, SEGNR: 3 texts x 30 seeds, no rules at gaps), prereg matching
    nulls = [r for g in ("NAT", "LINE", "SEGNR") for t in T for r in ctl[g][t]]
    sdc = {k: float(np.std([r["edge"][k]["z"] for r in nulls])) for k in ("start", "end")}
    mxc = {k: float(np.max([r["edge"][k]["z"] for r in nulls])) for k in ("start", "end")}
    def lab3(r, ez):
        ep = C.holm({k: C.phi_upper(ez[k] / sdc[k]) for k in ("start", "end")})
        edge = any(v < 0.05 for v in ep.values())
        cp_, wk = r["class"]["coupled"], r["class"]["weaker"]
        if cp_ and not wk:
            return "OPEN-MARKED" if edge else "OPEN"
        if cp_:
            return "PARTIAL"
        if wk:
            return "CLOSED" if edge else "CLOSED-UNMARKED"
        return "INDETERMINATE"
    L3 = {(g, t): [lab3(r, {k: r["edge"][k]["z"] for k in ("start", "end")}) for r in ctl[g][t]]
          for g in ctl for t in ctl[g]}
    r3 = lambda g, t, labs: float(np.mean([l in labs for l in L3[(g, t)]]))
    g3 = {"NAT": {t: r3("NAT", t, {"OPEN", "OPEN-MARKED"}) for t in T},
          "LINE": {t: r3("LINE", t, {"OPEN"}) for t in T},
          "SEG": {t: r3("SEG", t, {"CLOSED"}) for t in T},
          "VSEG": r3("VSEG", "voynich", {"CLOSED"})}
    gp3 = {g: sum(v >= 0.8 for v in g3[g].values()) >= 2 for g in ("NAT", "LINE", "SEG")}
    gp3["VSEG"] = g3["VSEG"] >= 0.8
    ok3 = all(gp3.values())
    vz = {k: pg["edge"][k]["z"] for k in ("start", "end")}
    lv3 = lab3({"class": cl}, vz)
    out["secondary_D3"] = {"sd_null_edge_z": sdc, "max_null_edge_z": mxc, "gates": g3, "gate_pass": gp3,
                           "instrument_ok": ok3, "labels": {f"{g}|{t}": dict(collections.Counter(v)) for (g, t), v in L3.items()},
                           "voynich_calibrated_z": {k: vz[k] / sdc[k] for k in vz},
                           "voynich_key_calibrated_z": {k: pg["edge_key"][k]["z"] / sdc[k] for k in vz},
                           "voynich_label": lv3,
                           "verdict": lv3 if ok3 and bif_coupled == cl["coupled"] else "inconclusive"}
    vn = ctl["VNEG"]["voynich"]
    out["vneg_gap_G"] = {"median": float(np.median([r["gap"]["G"] for r in vn])),
                         "min": float(np.min([r["gap"]["G"] for r in vn]))}
    C.jdump(out, C.RES / "verdict.json")

    # tables
    L = []
    f = lambda x: "n/a" if x is None else f"{x:+.1f}"
    L.append("## Gates\n\n| gate | value | pass |\n|---|---|---|")
    for g in ("NAT", "LINE", "SEG"):
        L.append(f"| {g} | " + ", ".join(f"{t} {v:.0%}" for t, v in gates[g].items()) + f" | {gp[g]} |")
    L.append(f"| VSEG | {gates['VSEG']:.0%} CLOSED | {gp['VSEG']} |")
    L.append(f"| VNEG | weaker {gates['VNEG']['weaker']:.0%}, edge {gates['VNEG']['edge']:.0%} | {gp['VNEG_weaker']} / {gp['VNEG_edge']} |")
    L.append(f"| VSHUF | coupled {gates['VSHUF']:.0%} | {gp['VSHUF']} |")
    L.append("\n## Controls (medians over 30 seeds)\n")
    L.append("| control | labels | gap G/P/W | WL ref G/P/W | BRK ref G/P/W | D_wl G/P/W | START z (EI) | END z (EI) | ALT ratio |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for k, s in summ.items():
        md = s["median"]
        L.append(f"| {k} | " + ", ".join(f"{a} {b}" for a, b in sorted(s["labels"].items(), key=lambda kv: -kv[1])) +
                 " | " + " / ".join(f(md["gap"][m]) for m in M) + " | " + " / ".join(f(md["wl"][m]) for m in M) +
                 " | " + " / ".join(f(md["brk"][m]) for m in M) + " | " + " / ".join(f(md["D_wl"][m]) for m in M) +
                 f" | {f(md['z_start'])} ({md['EI_start']:.2f}) | {f(md['z_end'])} ({md['EI_end']:.2f}) | {md['alt_ratio']:.2f} |")
    L.append("\n## Voynich\n")
    L.append("| set | n | G z | P z | W z | G obs/null | W obs/null |\n|---|---|---|---|---|---|---|")
    for name, r in (("gap (page null)", pg["gap"]), ("gap (bifolium null)", bf["gap"]),
                    ("same-line WL ref", pg.get("sameline_ref", {}))):
        if "G" in r:
            L.append(f"| {name} | {r['n']} | " + " | ".join(f(r[m]["z"]) for m in M) +
                     f" | {r['G']['obs']:.4f}/{r['G']['null_mean']:.4f} | {r['W']['obs']:.3f}/{r['W']['null_mean']:.3f} |")
    for nm, key, src in (("WL ref (page)", "wl_ref", pg), ("BRK ref (page)", "brk_ref", pg),
                         ("WL ref (bifolium)", "wl_ref", bf), ("BRK ref (bifolium)", "brk_ref", bf)):
        L.append(f"| {nm} | {int(np.mean(src[key]['n']))} | " + " | ".join(
            f"{src[key][m]['z_mean']:+.1f} ({src[key][m]['z_sd']:.1f})" for m in M) + " | | |")
    L.append("\n| difference test | G d (z, p) | P d (z, p) | W d (z, p) |\n|---|---|---|---|")
    for nm in ("D_wl", "D_brk", "D_sameline"):
        if nm in pg:
            L.append(f"| {nm} | " + " | ".join(f"{pg[nm][m]['d']:+.4f} ({pg[nm][m]['z']:+.1f}, {pg[nm][m]['p']:.3f})" for m in M) + " |")
    e = pg["edge"]
    L.append("\n| edge test | T | null mean (sd) | z | p | EI / ratio |\n|---|---|---|---|---|---|")
    for k in ("start", "end", "alt"):
        x = e[k]
        L.append(f"| {k} | {x['T']:.3f} | {x['null_mean']:.3f} ({x['null_sd']:.3f}) | {x['z']:+.2f} | {x['p']:.4f} | "
                 + (f"EI {x['EI']:.2f} (T_ref {x['T_ref']:.3f})" if "EI" in x else f"ratio {x['ratio']:.2f}") + " |")
    sh = voy["shares"]
    L.append("\n| first unit | " + " | ".join(C_ for C_ in sh["first_unit"]["after_gap"] if C_ != "n") + " | n |")
    L.append("|---|" + "---|" * (len(sh["first_unit"]["after_gap"])))
    for k, v in sh["first_unit"].items():
        L.append(f"| {k} | " + " | ".join(f"{v[u]:.3f}" for u in v if u != "n") + f" | {v['n']} |")
    L.append("\n| last unit | m | g | m or g | n |\n|---|---|---|---|---|")
    for k, v in sh["last_unit"].items():
        L.append(f"| {k} | {v['m']:.3f} | {v['g']:.3f} | {v['m_or_g']:.3f} | {v['n']} |")
    L.append("\n## Cells\n\n| cell | n | gap G/P/W | WL G/P/W | BRK G/P/W | START z (EI) | END z (EI) | Holm min |\n|---|---|---|---|---|---|---|---|")
    for cell, row in pg["cells"].items():
        if "gap" not in row:
            L.append(f"| {cell} | {row['n']} | not tested | | | | | |")
            continue
        hm = min(v for k, v in voy["cells_holm"].items() if k.startswith(cell + "."))
        L.append(f"| {cell} | {row['n']} | " + " / ".join(f(row["gap"][m]["z"]) for m in M) + " | " +
                 " / ".join(f(row["wl"][m]["z"]) for m in M) + " | " + " / ".join(f(row["brk"][m]["z"]) for m in M) +
                 f" | {f(row['edge']['start']['z'])} ({row['edge']['start']['EI']:.2f}) | {f(row['edge']['end']['z'])} ({row['edge']['end']['EI']:.2f}) | {hm:.3g} |")
    L.append(f"\nVoynich class (page null): {cl['label']}; Holm gap {cl['holm_gap']}; Holm D {cl['holm_D']}. Verdict: **{verdict}**.")
    open(C.RES / "tables.md", "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("VERDICT", verdict)
    print("D3", json.dumps(out["secondary_D3"], indent=1), out["vneg_gap_G"], bif_cp)
    if "secondary_D1" in out:
        print("SECONDARY", json.dumps({k: out["secondary_D1"][k] for k in ("gates", "gate_pass", "voynich_label", "verdict")}, indent=1))
        print(json.dumps(out["secondary_D1"]["control_summary"], indent=0))


if __name__ == "__main__":
    main()
