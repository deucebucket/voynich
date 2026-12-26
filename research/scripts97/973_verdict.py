#!/usr/bin/env python3
"""Round 97 gates, verdict, tables and figure (prereg scripts97/PREREG97_CLOSURE_DISTANCE.md).
In: results97/voynich.json, results97/controls.json.  Out: results97/verdict.json, tables.md, decay.png"""
import os, sys, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common97 as C

BLUE, ORANGE, AQUA, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#22211f", "#8a897f"


def rate(rows, pred):
    rows = list(rows)
    return sum(1 for r in rows if pred(r)) / len(rows) if rows else float("nan")


def gates(ctl):
    g = {}
    for t in ("D", "B"):
        g[f"G1_DIST_{t}"] = rate(ctl["DIST"].values(), lambda r: r["verdict"][t] == "ON")
        g[f"G2_UNIT_{t}"] = rate(ctl["UNIT"].values(), lambda r: r["verdict"][t] == "BELOW")
        g[f"G3_PROSE_{t}"] = {tx: rate(ctl[tx].values(), lambda r: r["verdict"][t] not in ("BELOW", "BELOW-WIDEST"))
                              for tx in C.PROSE_TEXTS}
    g["G4_SHUF_decay"] = rate(ctl["SHUF"].values(), lambda r: r["verdict"]["decay"])
    g["G5_DREL_D"] = rate(ctl["DREL"].values(), lambda r: r["verdict"]["D"] in ("BELOW", "BELOW-WIDEST"))
    passed = {}
    for t in ("D", "B"):
        ok = (g[f"G1_DIST_{t}"] >= 0.8 and g[f"G2_UNIT_{t}"] >= 0.8
              and sum(v >= 0.8 for v in g[f"G3_PROSE_{t}"].values()) >= 2 and g["G4_SHUF_decay"] <= 0.10)
        if t == "D":
            ok = ok and g["G5_DREL_D"] <= 0.10
        passed[t] = bool(ok)
    return g, passed


def ctl_table(ctl):
    rows = ["| control | n | D readings | B readings | closure | median E1 / F | median D / B excess |", "|---|---|---|---|---|---|---|"]
    for k in ("DIST", "UNIT", *C.PROSE_TEXTS, "SHUF", "DREL"):
        if k not in ctl:
            continue
        v = list(ctl[k].values())
        cnt = lambda key: ", ".join(f"{a} {b}" for a, b in collections.Counter(r["verdict"][key] for r in v).most_common())
        e1 = np.median([r["bins"][0] for r in v]); f = np.median([0.5 * (r["bins"][3] + r["bins"][4]) for r in v])
        rows.append(f"| {k} | {len(v)} | {cnt('D')} | {cnt('B')} | {cnt('closure')} | {e1:.3f} / {f:.3f} | "
                    f"{np.median([r['D'] for r in v]):.3f} / {np.median([r['B'] for r in v]):.3f} |")
    return "\n".join(rows)


def fmt(b, k, nd=3):
    x = b.get(k)
    if not x:
        return "n/a"
    return f"{x['mean']:+.{nd}f} [{x['lo95']:+.{nd}f}, {x['hi95']:+.{nd}f}] (z {x['z']:+.1f}, p {x['p_le0']:.3g} / {x['p_ge0']:.3g})"


def figure(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = v["primary"]
    b = res["boot"]
    xb = np.array(res["x"]["bins"])
    yb = np.array([b[f"E{k + 1}"]["mean"] for k in range(C.N_BINS)])
    sd = np.array([b[f"E{k + 1}"]["sd"] for k in range(C.N_BINS)])
    fig, ax = plt.subplots(figsize=(8.0, 4.6), dpi=150)
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.errorbar(xb, yb, yerr=1.96 * sd, fmt="o", ms=6, color=BLUE, ecolor=BLUE, elinewidth=1.5, capsize=3,
                label="in-line spaces, 5 width bins (95%)")
    m = res["curve"]["m1"]
    xx = np.exp(np.linspace(np.log(0.15), np.log(80), 300))
    ax.plot(xx, C.m1(xx, m["a"], m["c"], m["lam"]), color=BLUE, lw=1.5, alpha=0.7,
            label=f"M1 fit c + a exp(-x/{m['lam']:.2f})  (c = {m['c']:+.3f})")
    for t, col, lab, xk in (("D", ORANGE, "drawing gaps (ZL <->)", "D_median"), ("B", AQUA, "line breaks (facing edges)", "B_median")):
        k = f"{t}_obs"
        if k in b:
            ax.errorbar([res["x"][xk]], [b[k]["mean"]], yerr=[1.96 * b[k]["sd"]], fmt="s", ms=7, color=col, ecolor=col,
                        elinewidth=1.5, capsize=3, label=f"{lab}, n {res['n'][t]}")
    if "B_obs" in b:
        ax.errorbar([res["x"]["B_pitch_median"]], [b["B_obs"]["mean"]], yerr=[1.96 * b["B_obs"]["sd"]], fmt="s", ms=7,
                    mfc="white", color=AQUA, ecolor=AQUA, elinewidth=1, capsize=3, label="line breaks at line pitch (lower bound)")
    ax.set_xscale("log")
    ax.set_xlabel("distance between the two glyphs (median piece widths, kerning-adjusted; log scale)", color=INK)
    ax.set_ylabel("G excess over page null (bits)", color=INK)
    ax.set_title("Glyph dependence across a junction vs ink distance (Voynich, 90 imaged pages)", color=INK, fontsize=10)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#e5e4df", lw=0.6)
    ax.legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path)


def main():
    v = json.loads((C.RES / "voynich.json").read_text())
    ctl = json.loads((C.RES / "controls.json").read_text())
    g, passed = gates(ctl)
    pv = v["primary_verdict"]
    reading = {t: (pv[t] if passed[t] else f"inconclusive (instrument; Voynich reads {pv[t]})") for t in ("D", "B")}
    if passed["D"] and passed["B"]:
        closure = pv["closure"]
    elif passed["B"]:
        closure = {"BELOW": "UNIT at line breaks (partial: D instrument failed)", "ON": "DISTANCE at line breaks (partial: D instrument failed)"}.get(
            pv["B"], "INCONCLUSIVE (partial)")
    elif passed["D"]:
        closure = {"BELOW": "UNIT at drawing gaps (partial: B instrument failed)", "ON": "DISTANCE at drawing gaps (partial)"}.get(pv["D"], "INCONCLUSIVE (partial)")
    else:
        closure = "INCONCLUSIVE (instrument)"
    out = dict(gates=g, gates_passed=passed, voynich_primary=pv, reading=reading, closure=closure)
    C.jdump(out, C.RES / "verdict.json")
    b = v["primary"]["boot"]
    res = v["primary"]
    lines = ["# Round 97 tables", "", f"Closure verdict: **{closure}**; D: {reading['D']}; B: {reading['B']}", "",
             "## Gates", "", "```", json.dumps(g, indent=1), "```", "", "## Controls (30 seeds)", "", ctl_table(ctl), "",
             "## Voynich primary", "", "| set | n | mean xa | G excess [95%] | z (page) | z (bifolium) | P z |", "|---|---|---|---|---|---|---|"]
    for k in range(C.N_BINS):
        f = res["full"]["G"][f"bin{k + 1}"]; fb = v["bifolium"]["full"]["G"][f"bin{k + 1}"]; fp = res["full"]["P"][f"bin{k + 1}"]
        lines.append(f"| E{k + 1} | {f['n']} | {res['x']['bins'][k]:.2f} | {fmt(b, f'E{k + 1}')} | {f['z']:+.1f} | {fb['z']:+.1f} | {fp['z']:+.1f} |")
    for t, xk in (("D", "D_median"), ("B", "B_median")):
        f = res["full"]["G"][t]; fb = v["bifolium"]["full"]["G"][t]; fp = res["full"]["P"][t]
        lines.append(f"| {t} | {f['n']} | {res['x'][xk]:.2f} (median) | {fmt(b, f'{t}_obs')} | {f['z']:+.1f} | {fb['z']:+.1f} | {fp['z']:+.1f} |")
    f = res["full"]["G"]["M_inline_matched"]
    lines.append(f"| D-matched in-line refs | {f['n']} | {res['x']['M_mean']:.2f} | {fmt(b, 'M_matched_obs')} | {f['z']:+.1f} | | |")
    lines.append(f"| U (uncertain spaces, descriptive) | {v['U']['n']} | {v['U']['mean_xa']:.2f} | {v['U']['excess']:+.3f} | {v['U']['z']:+.1f} | | |")
    lines += ["", "| quantity | estimate [95%] (z, p>0 / p<0) |", "|---|---|"]
    for k in ("trend", "far", "upper_slope", "D_minus_matched", "B_minus_far", "D_minus_far", "c", "D_pred_m1", "D_delta_m1",
              "B_pred_m1", "B_delta_m1", "B_delta_m1_pitch", "S_all"):
        lines.append(f"| {k} | {fmt(b, k)} |")
    lines += ["", f"M1: {json.dumps(res['curve'])}", f"Predictions: {json.dumps(res['pred'])}", "",
              f"Holm: {json.dumps(pv['holm'])}; plateau {pv['plateau']}; D_m1_below {pv.get('D_m1_below')}; B_m1_below {pv.get('B_m1_below')}", "",
              "## Secondary", ""]
    sec = v["secondary"]
    for k in ("1_span", "2_anchored", "3_undecorated"):
        r = sec[k]["res"]; bb = r["boot"]
        lines.append(f"- {k}: bins {[round(x, 3) for x in [r['full']['G'][f'bin{i + 1}']['excess'] for i in range(C.N_BINS)]]}, "
                     f"D {r['full']['G']['D'].get('excess', float('nan')):+.3f} (n {r['n']['D']}), B {r['full']['G']['B']['excess']:+.3f}; "
                     f"F {fmt(bb, 'far')}; D-matched {fmt(bb, 'D_minus_matched')}; B-F {fmt(bb, 'B_minus_far')}; reading D {sec[k]['verdict']['D']}, B {sec[k]['verdict']['B']}")
    cb = sec["4_collider_raw_bins"]
    lines.append(f"- 4_collider raw bins: x {[round(x, 2) for x in cb['x']]}, excess vs collider null {[round(x, 3) for x in cb['excess']]}, z {[round(x, 1) for x in cb['z']]}")
    lines.append(f"- 5_pitch: {json.dumps(sec['5_pitch'])}")
    s6 = sec["6_D_all"]
    lines.append(f"- 6_D_all: n {s6['n']}, D excess {s6['D'].get('excess'):+.3f} (z {s6['D'].get('z'):+.1f}); D-F {fmt({'x': s6['D_minus_far']}, 'x')}; reading {s6['verdict']['D']}")
    lines.append(f"- 8_pilot replication: " + "; ".join(f"{k} n {r['n']} gap {r['median_gap']:.2f} excess {r['excess']:+.3f} z {r['z']:+.1f}" for k, r in sec["8_pilot_replication"].items()))
    (C.RES / "tables.md").write_text("\n".join(lines) + "\n")
    figure(v, C.RES / "decay.png")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
