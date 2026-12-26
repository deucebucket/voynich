#!/usr/bin/env python3
"""Round 87: verdict, tables, figure (prereg scripts87/PREREG87_INK_EXTENT.md).
-> results87/verdict.json, results87/tables.md, results87/extent.png"""
import sys, pathlib, json
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common87 as C  # noqa: E402
import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RES = C.RES
OR73 = dict(OR=1.51, lo=1.14, hi=2.02)


def main():
    g = json.load(open(RES / "gradient.json"))
    ct = json.load(open(RES / "controls.json"))
    ex = json.load(open(RES / "extent.json"))
    holm = g["holm_primary"]
    prim = g["primary_S"]
    OR_raw, OR_body = prim["raw"]["OR_per_third"], prim["body"]["OR_per_third"]
    rho = g["retention_body"]["rho"]
    # control pass marks
    c1 = ct["C1_tail_recovery"]
    c1p = all(abs(v["median_recovered_tail_over_T"] - 1) <= 0.2 and v["median_body_edge_shift_xh"] <= 0.1 for k, v in c1.items() if k.startswith("T"))
    c2 = ct["C2_positive_tail_on_pseudoG"]
    Tmin = next((T for T in ("T0.5", "T1.0", "T1.5") if c2[T]["raw"]["rate_p_lt_0p05"] >= 0.8), None)
    c2p = Tmin is not None and c2[Tmin]["body"]["rate_p_lt_0p05"] <= 0.10 and abs(c2[Tmin]["body"]["z_mean"]) <= 1
    c3 = ct["C3_negatives"]
    c3p = all(v[k]["rate_p_lt_0p05"] <= 0.10 and abs(v[k]["z_mean"]) <= 1 for v in c3.values() for k in ("raw", "body", "left"))
    c4 = ct["C4_room_retained"]
    c4p = abs(c4["OR1.5"]["body"]["OR_mean"] - 1.5) <= 0.25 and c4["OR3.4"]["body"]["OR_mean"] >= 2.5
    controls_pass = bool(c1p and c2p and c3p and c4p)
    # decision rule (prereg): on S, R_body
    holm_body = holm["body"]
    if OR_raw < 1.3:
        label = "undecided (subset does not reproduce the round-73 direction)"
    elif holm_body < 0.05 and OR_body >= 1.3 and rho >= 0.75 and g["m_g_separately"]["m_only|body"]["OR_per_third"] > 1:
        label = "survives"
    elif (holm_body < 0.05 and 1.15 <= OR_body < 1.3) or 0.25 < rho < 0.75:
        label = "attenuated"
    elif (OR_body < 1.15 and holm_body >= 0.05) or rho <= 0.25:
        label = "largely ink extent"
    else:
        label = "undecided (power on the measured set)"
    if not controls_pass:
        label += "; not certified (a control failed)"
    v = dict(label=label, controls_pass=controls_pass, C1=c1p, C2=c2p, C2_smallest_T_with_80pct_raw=Tmin, C3=c3p, C4=c4p,
             OR_raw_S=OR_raw, OR_body_S=OR_body, rho=rho, holm_primary=holm, OR_round73_H1=OR73,
             R_class_all73=g["R_class_all73"]["adjusted"]["OR_per_third"],
             R_class_all73_holm=holm["class"],
             mg_vs_other_tail_AUC_line_final=ex["tests"]["mg_vs_other_tail|line_final"]["AUC"],
             mg_vs_other_tail_AUC_CI=ex["tests"]["mg_vs_other_tail|line_final"]["CI95"])
    C.jdump(v, RES / "verdict.json")
    print(json.dumps(v, indent=1, default=float))

    # ---------------------------------------------------------------- figure
    fig, ax = plt.subplots(1, 3, figsize=(18, 5.2), constrained_layout=True)
    col = {"raw": "#4d4d4d", "body": "#0072b2", "left": "#d55e00"}
    # (a) tails
    R = [r for r in C.load_records() if C.WMIN <= (r["box"][2] - r["box"][0]) / r["xh"] <= C.WMAX]
    units = ["m", "g", "n", "y", "r", "l"]
    data, lab, pos = [], [], []
    k = 0
    for u in units:
        for lf, off in ((True, 0), (False, 1)):
            t = [C.extent(r)[2] / r["xh"] for r in R if r["unit"] == u and r["line_final"] == lf]
            if len(t) >= 10:
                data.append(t)
                lab.append(f"{u}\n{'end' if lf else 'mid'}\nn={len(t)}")
                pos.append(k + off)
        k += 2.6
    bp = ax[0].boxplot(data, positions=pos, widths=0.8, showfliers=False, patch_artist=True)
    for i, b in enumerate(bp["boxes"]):
        b.set_facecolor("#9ecae1" if "end" in lab[i] else "#d9d9d9")
        b.set_edgecolor("#333333")
    for m in bp["medians"]:
        m.set_color("#000000")
    ax[0].set_xticks(pos)
    ax[0].set_xticklabels(lab, fontsize=6)
    ax[0].set_ylabel("tail beyond the glyph body (x-heights)")
    ax[0].set_title("(a) exit-stroke length of word-final glyphs\nblue = line end, grey = mid-line")
    # (b) forest
    rows = [("round 73 H1 (798 lines)", OR73["OR"], OR73["lo"], OR73["hi"], "#4d4d4d"),
            ("R_class, all 798 lines", g["R_class_all73"]["adjusted"]["OR_per_third"], *g["R_class_all73"]["adjusted"]["OR_ci95"], "#0072b2"),
            ("S raw (ink x1)", OR_raw, *prim["raw"]["OR_ci95"], "#4d4d4d"),
            ("S body gap", OR_body, *prim["body"]["OR_ci95"], "#0072b2"),
            ("S left-edge gap", prim["left"]["OR_per_third"], *prim["left"]["OR_ci95"], "#d55e00"),
            ("hand 1, body", g["per_hand"]["1"]["body"]["OR_per_third"], *g["per_hand"]["1"]["body"]["OR_ci95"], "#0072b2"),
            ("m only, body", g["m_g_separately"]["m_only|body"]["OR_per_third"], *g["m_g_separately"]["m_only|body"]["OR_ci95"], "#0072b2"),
            ("g only, body", g["m_g_separately"]["g_only|body"]["OR_per_third"], *g["m_g_separately"]["g_only|body"]["OR_ci95"], "#0072b2"),
            ("n-final, body", g["other_classes"]["n"]["body"]["OR_per_third"], *g["other_classes"]["n"]["body"]["OR_ci95"], "#0072b2"),
            ("y-final, body", g["other_classes"]["y"]["body"]["OR_per_third"], *g["other_classes"]["y"]["body"]["OR_ci95"], "#0072b2")]
    for i, (nm, o, lo, hi, c) in enumerate(rows):
        y = len(rows) - 1 - i
        ax[1].plot([lo, hi], [y, y], color=c, lw=2)
        ax[1].plot([o], [y], "o", color=c)
    ax[1].axvline(1, color="#888888", ls="--", lw=1)
    ax[1].set_yticks(range(len(rows)))
    ax[1].set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
    ax[1].set_xscale("log")
    ax[1].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax[1].set_xticks([0.5, 1, 2, 4])
    ax[1].set_xticklabels(["0.5", "1", "2", "4"])
    ax[1].set_xlabel("odds ratio per tightness third (95% page-bootstrap CI)")
    ax[1].set_title("(b) room gradient, G (m/g) or the named class vs all")
    # (c) controls
    Ts = ["T0.5", "T1.0", "T1.5"]
    x = np.arange(len(Ts))
    for j, k_ in enumerate(("raw", "body", "left")):
        ax[2].bar(x + (j - 1) * 0.26, [c2[T][k_]["rate_p_lt_0p05"] for T in Ts], 0.26, color=col[k_], label=k_)
    ax[2].axhline(0.05, color="#888888", ls=":", lw=1)
    ax[2].axhline(0.8, color="#888888", ls="--", lw=1)
    ax[2].set_xticks(x)
    ax[2].set_xticklabels(["0.5", "1.0", "1.5"])
    ax[2].set_xlabel("planted tail on pseudo-G lines (x-heights)")
    ax[2].set_ylabel("share of 100 seeds with p < 0.05")
    ax[2].set_ylim(0, 1.05)
    ax[2].legend(title="gap measured to", fontsize=8)
    ax[2].set_title("(c) planted tail, random labels:\nraw gap is fooled, body gap is not")
    fig.savefig(RES / "extent.png", dpi=130)

    # ---------------------------------------------------------------- tables
    L = []
    L.append("### Final-glyph ink extent (tail beyond the body, x-heights; threshold 1.5 stroke widths)\n")
    L.append("| unit | position | n | total | body | tail median | tail mean | share tail >= 0.2 |\n|---|---|---|---|---|---|---|---|")
    for kk, vv in ex["by_unit_position"].items():
        u, p = kk.split("|")
        L.append(f"| {u} | {p} | {vv['n']} | {vv['total_xh']:.2f} | {vv['body_xh']:.2f} | {vv['tail_xh_median']:.3f} | {vv['tail_xh_mean']:.3f} | {vv['share_tail_ge_0p2']:.3f} |")
    L.append("\n### Tail tests (AUC = P(tail of first group > tail of second), page-bootstrap 95% CI)\n")
    L.append("| test | n | AUC | CI |\n|---|---|---|---|")
    for kk, vv in ex["tests"].items():
        if "theta" in kk:
            continue
        n = vv.get("n", f"{vv.get('n_mg', vv.get('n_end', ''))}")
        L.append(f"| {kk} | {n} | {vv['AUC']:.3f} | {vv['CI95'][0]:.3f} to {vv['CI95'][1]:.3f} |")
    L.append("\n### Room gradient on S (G vs all)\n")
    L.append("| measure | lines | pages | P(G) by third | z | p one-sided | OR per third (CI) |\n|---|---|---|---|---|---|---|")
    for kk in ("raw", "body", "left"):
        r = prim[kk]
        L.append(f"| {kk} | {r['n_lines']} | {r['n_pages']} | {r['P_by_third'][0]:.3f} / {r['P_by_third'][1]:.3f} / {r['P_by_third'][2]:.3f} | {r['z']:+.2f} | {r['p_one']:.3f} | {r['OR_per_third']:.2f} ({r['OR_ci95'][0]:.2f}-{r['OR_ci95'][1]:.2f}) |")
    r = g["round73_gap_on_S"]
    L.append(f"| round-73 manifest gap, same lines | {r['n_lines']} | {r['n_pages']} | {r['P_by_third'][0]:.3f} / {r['P_by_third'][1]:.3f} / {r['P_by_third'][2]:.3f} | {r['z']:+.2f} | {r['p_one']:.3f} | {r['OR_per_third']:.2f} ({r['OR_ci95'][0]:.2f}-{r['OR_ci95'][1]:.2f}) |")
    r = g["R_class_all73"]["adjusted"]
    L.append(f"| R_class, all 798 round-73 lines | {r['n_lines']} | {r['n_pages']} | {r['P_by_third'][0]:.3f} / {r['P_by_third'][1]:.3f} / {r['P_by_third'][2]:.3f} | {r['z']:+.2f} | {r['p_one']:.4f} | {r['OR_per_third']:.2f} ({r['OR_ci95'][0]:.2f}-{r['OR_ci95'][1]:.2f}) |")
    L.append(f"\nHolm (3 primary tests): {holm}\n")
    L.append("### Retention\n")
    for kk in ("retention_body", "retention_left"):
        r = g[kk]
        L.append(f"- {kk}: OR {r['OR_a']:.3f} -> {r['OR_b']:.3f}, rho {r['rho']:.2f} (CI {r['rho_ci95'][0]:.2f} to {r['rho_ci95'][1]:.2f}), dlogOR CI {r['dlogOR_ci95'][0]:.3f} to {r['dlogOR_ci95'][1]:.3f}")
    r = g["R_class_all73"]["retention"]
    L.append(f"- R_class on all 798 lines: OR {r['OR_a']:.3f} -> {r['OR_b']:.3f}, rho {r['rho']:.2f} (CI {r['rho_ci95'][0]:.2f} to {r['rho_ci95'][1]:.2f})")
    L.append("\n### Controls (100 seeds)\n")
    L.append("| control | measure | rate p < 0.05 | mean z | mean OR |\n|---|---|---|---|---|")
    for T in Ts:
        for k_ in ("raw", "body", "left"):
            s = c2[T][k_]
            L.append(f"| C2 tail {T[1:]} xh on pseudo-G | {k_} | {s['rate_p_lt_0p05']:.2f} | {s['z_mean']:+.2f} | {s['OR_mean']:.2f} |")
    for nm, dd in c3.items():
        for k_ in ("raw", "body", "left"):
            s = dd[k_]
            L.append(f"| C3 {nm} | {k_} | {s['rate_p_lt_0p05']:.2f} | {s['z_mean']:+.2f} | {s['OR_mean']:.2f} |")
    for nm, dd in c4.items():
        for k_ in ("raw", "body", "left"):
            s = dd[k_]
            L.append(f"| C4 planted room {nm} | {k_} | {s['rate_p_lt_0p05']:.2f} | {s['z_mean']:+.2f} | {s['OR_mean']:.2f} |")
    L.append(f"\nC1: {json.dumps(c1)}")
    (RES / "tables.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
