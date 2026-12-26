#!/usr/bin/env python3
"""Round 72 verdict: applies the prereg gates and decision rule to results72/{voynich,controls}.json
-> results72/verdict.json and results72/tables.md."""
import json, pathlib, statistics as st, collections

BASE = pathlib.Path(__file__).resolve().parent.parent
RES = BASE / "results72"
STATS = ["C", "B", "S", "P"]


def f(x, d=2, sign=True):
    if x is None:
        return "-"
    return f"{x:+.{d}f}" if sign else f"{x:.{d}f}"


def seeds_gate(rows):
    n = len(rows)
    rhos = [r["rho"] for r in rows if r["rho"] is not None]
    return {"n": n, "C_holm_sig": sum(r["holm"]["C"] < 0.05 for r in rows),
            "any_holm_sig": sum(min(r["holm"].values()) < 0.05 for r in rows),
            "E_z_ge3": sum(r["E_z"] >= 3 for r in rows),
            "median_rho": st.median(rhos) if rhos else None,
            "median_R": st.median(r["R"] for r in rows),
            "classes": dict(collections.Counter(r["class"] for r in rows)),
            "median_z": {k: st.median(r["z"][k] for r in rows) for k in STATS}}


def main():
    V = json.load(open(RES / "voynich.json"))
    Cc = json.load(open(RES / "controls.json"))
    R_inj = sum(Cc["calibration"]["r_u_FIT"].values())
    g = {}
    for kind in ["ADD", "SIGN", "LEX_real", "LEX_freq", "shuffled"]:
        g[kind] = {sc: seeds_gate(Cc[kind][sc]) for sc in ("eval", "full")}
    a, lx, sh = g["ADD"]["eval"], g["LEX_real"]["eval"], g["shuffled"]["eval"]
    gates = {
        "ADD": (a["n"] - a["C_holm_sig"]) / a["n"] >= 0.8 and a["median_rho"] < 0.2
        and abs(a["median_R"] - R_inj) <= 0.03,
        "LEX_real": lx["C_holm_sig"] / lx["n"] >= 0.8 and lx["median_rho"] >= 0.5,
        "shuffled": sh["any_holm_sig"] / sh["n"] <= 0.10 and (sh["n"] - sh["E_z_ge3"]) / sh["n"] >= 0.9,
    }
    for name in ["latin_bede", "italian_dante", "timm"]:
        r = Cc[name].get("eval") or Cc[name]["full"]
        gates[name] = min(r["holm"].values()) >= 0.05
        gates[name + "_E_z"] = r["E_z"]
    instrument_ok = gates["ADD"] and gates["LEX_real"]
    ve = V["eval"]["summary"]
    voy = {sc: V[sc]["summary"]["class"] for sc in ("eval", "full", "fit")}
    verdict = {"gates": gates, "instrument_ok": instrument_ok, "R_injected": R_inj, "control_summary": g,
               "voynich_class": voy, "voynich_eval_class": ve["class"] if instrument_ok else "inconclusive",
               "agree_eval_full_fit": len(set(voy.values())) == 1,
               "strata_class": {s: V["strata"][s]["summary"]["class"] for s in V["strata"] if V["strata"][s].get("tested")},
               "pfx_data_class": V["eval_pfx_data"]["summary"]["class"], "pfx_data_units": V["pfx_data"]["units"]}
    json.dump(verdict, open(RES / "verdict.json", "w"), indent=1)

    T = []
    T.append("# Round 72 tables\n")
    T.append(f"Calibration (Voynich FIT): R = {Cc['calibration']['R_FIT']:.3f}, r_u = "
             + ", ".join(f"{u} {x:.3f}" for u, x in Cc["calibration"]["r_u_FIT"].items()) + "\n")
    T.append("## Controls (EVAL scope; 30 seeds each, each against its own 30-seed null)\n")
    T.append("| control | median R | median z C / B / S / P | C Holm-sig seeds | any Holm-sig | median rho | E z>=3 | classes | gate |")
    T.append("|---|---|---|---|---|---|---|---|---|")
    for kind in ["ADD", "SIGN", "LEX_real", "LEX_freq", "shuffled"]:
        x = g[kind]["eval"]
        T.append(f"| {kind} | {x['median_R']:.3f} | " + " / ".join(f(x['median_z'][k], 1) for k in STATS)
                 + f" | {x['C_holm_sig']}/{x['n']} | {x['any_holm_sig']}/{x['n']} | {f(x['median_rho'])} | "
                 f"{x['E_z_ge3']}/{x['n']} | {x['classes']} | {gates.get(kind, 'report')} |")
    T.append("\nFull-corpus scope:\n")
    T.append("| control | median R | median z C / B / S / P | C Holm-sig seeds | median rho |")
    T.append("|---|---|---|---|---|")
    for kind in ["ADD", "SIGN", "LEX_real", "LEX_freq", "shuffled"]:
        x = g[kind]["full"]
        T.append(f"| {kind} | {x['median_R']:.3f} | " + " / ".join(f(x['median_z'][k], 1) for k in STATS)
                 + f" | {x['C_holm_sig']}/{x['n']} | {f(x['median_rho'])} |")
    T.append("\n## Single corpora (own 30-seed null)\n")
    T.append("| corpus | scope | N lines | R | E z | z C / B / S / P | min Holm p | phi | rho | class |")
    T.append("|---|---|---|---|---|---|---|---|---|---|")
    for name in ["latin_bede", "italian_dante", "timm", "herbarium_de", "pittura_it", "pliny_la"]:
        for sc in ("eval", "full"):
            if sc not in Cc[name]:
                continue
            r = Cc[name][sc]
            T.append(f"| {name} | {sc} | {r['N']} | {r['R']:.3f} | {r['E_z']:+.1f} | "
                     + " / ".join(f(r['z'][k], 1) for k in STATS)
                     + f" | {min(r['holm'].values()):.3f} | {r['phi']:.3f} | {f(r['rho'])} | {r['class']} |")
    T.append("\n## Voynich (null: own shuffle + operation at the scored set's fitted rates, 200 seeds)\n")
    T.append("| scored set | N lines | stems | R | E z | stat | obs | null mean | null sd | z | Holm p | p emp |")
    T.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    rows = [("eval", V["eval"]), ("full", V["full"]), ("fit", V["fit"]), ("eval PFX_data", V["eval_pfx_data"])]
    rows += [(f"stratum {s}", V["strata"][s]) for s in V["strata"] if V["strata"][s].get("tested")]
    for name, r in rows:
        s, o = r["summary"], r["obs"]
        for k in STATS + ["phi"]:
            hp = s["holm"].get(k)
            if name.startswith("stratum") and k in STATS:
                hp = V["strata_holm"].get(f"{name.split()[1]}|{k}")
            T.append(f"| {name} | {o['N']} | {o['n_stems']} | {o['R']:.3f} | {s['E']['z']:+.1f} | {k} | {s[k]['obs']:.1f} | "
                     f"{s[k]['null_mean']:.1f} | {s[k]['null_sd']:.1f} | {s[k]['z']:+.1f} | "
                     f"{'-' if hp is None else f'{hp:.2g}'} | {s[k].get('p_emp', '-') if isinstance(s[k].get('p_emp'), str) else f'{s[k].get(chr(112)+'_emp', 0):.3f}'} |")
        T.append(f"| {name} | | | | | **phi_ex / rho** | {s['phi_ex']:.3f} | | | rho {f(s['rho'])} [{f(s['rho_lo'])}, {f(s['rho_hi'])}] | **{s['class']}** | |")
    for sc in ("eval", "full"):
        o = V[sc]["obs"]
        T.append(f"\n## Per-stem conservation, Voynich {sc.upper()} (R = {o['R']:.3f}, N = {o['N']})\n")
        T.append("| stem | mid | mid u+X | bare O / E | prefixed O / E | family O / E | family ratio | naive E (no operation correction) | by prefix s/d/t/o/sh |")
        T.append("|---|---|---|---|---|---|---|---|---|")
        for x in o["stems"]:
            ratio = x["O_fam"] / x["E_fam"] if x["E_fam"] > 0 else None
            bp = "/".join(str(x["by_prefix"].get(u, 0)) for u in ["s", "d", "t", "o", "sh"])
            T.append(f"| {x['stem'].replace('.', '')} | {x['mid']} | {x['mid_pfx']} | {x['O_bare']} / {x['E_bare']:.1f} | "
                     f"{x['O_pfx']} / {x['E_pfx']:.1f} | {x['O_fam']} / {x['E_fam']:.1f} | {f(ratio, 2, False)} | "
                     f"{x['E_fam_naive']:.1f} | {bp} |")
        T.append(f"| remainder | | | | | {o['remainder']['O']} / {o['remainder']['E']:.1f} | | | |")
        T.append(f"\nKL(stems under prefix || model) {f(o.get('KL_S_bits'), 3, False)} bits; "
                 f"KL(excess stems || mid stems) {f(o.get('KL_excess_vs_mid_bits'), 3, False)} bits; "
                 f"MI(prefix; stem) line start {f(o['MI_LS']['mi'], 3, False)} (perm-adjusted {f(o['MI_LS']['mi_adj'], 3)}, n {o['MI_LS']['n']}), "
                 f"mid-line {f(o['MI_MID']['mi'], 3, False)} (adjusted {f(o['MI_MID']['mi_adj'], 3)}, n {o['MI_MID']['n']}).")
    T.append(f"\nPFX_data (FIT, share difference >= 0.01): {V['pfx_data']['units']}")
    (RES / "tables.md").write_text("\n".join(T) + "\n")
    print(json.dumps({k: verdict[k] for k in ["gates", "instrument_ok", "voynich_class", "strata_class",
                                              "pfx_data_class"]}, indent=1))


if __name__ == "__main__":
    main()
