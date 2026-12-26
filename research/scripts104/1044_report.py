#!/usr/bin/env python3
"""Round 104 step 4: tables, per-family best settings, direction of each metric, figure.
-> results104/summary.json, results104/tables.md, results104/metrics.png"""
import sys, pathlib, json, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import lib104 as X
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FAM = ["A", "B", "C", "D", "E", "F"]
FAMNAME = {"A": "A simple substitution", "B": "B + nulls", "C": "C + homophones", "D": "D + abbreviation signs",
           "E": "E + nomenclator", "F": "F combinations"}


def f(x, d=2):
    return "nan" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def main():
    sc = json.load(open(X.RES / "scales.json"))
    V, scale = sc["voynich"], sc["scale"]
    own = []
    for h in sc["halves"]:
        own.append(X.distance(X.zvec(h["A"], h["B"], scale))[0])
    summ = {"voynich_own_half_D_mean": float(np.mean(own)), "texts": {}}
    md = []
    perm = json.load(open(X.RES / "perm.json")) if (X.RES / "perm.json").exists() else {}
    posc = json.load(open(X.RES / "posctrl.json")) if (X.RES / "posctrl.json").exists() else {}
    md.append("### Reference distances (D = RMS of clipped |z| over 17 metrics, scale = Voynich own-half spread)\n")
    md.append("| text | D | median abs z | metrics within 3 s | permutation p vs Voynich halves |\n|---|---|---|---|---|")
    refs = {"Voynich own halves (A vs B, mean of 30)": None}
    md.append(f"| Voynich own halves (A vs B, mean of 30) | {f(np.mean(own))} | - | - | {f(perm.get('voynich_A_vs_B', {}).get('p'), 4) if perm else '-'} |")
    for k, nm in (("bede", "Bede (Latin)"), ("dante", "Dante (Italian)"), ("encrypted_bede", "encrypted Bede (seed 1)"),
                  ("shuffled_voynich", "shuffled Voynich (within page)"), ("timm", "Timm-style fake")):
        if k not in sc["controls"]:
            md.append(f"| {nm} | not computed ({sc['controls'].get('timm_error')}) | | | |")
            continue
        z = X.zvec(sc["controls"][k], V, scale)
        D, med = X.distance(z)
        pk = {"bede": "bede_plain", "dante": "dante_plain"}.get(k, k)
        md.append(f"| {nm} | {f(D)} | {f(med)} | {len(X.within(z))}/17 | {f(perm.get(pk, {}).get('p'), 4) if perm else '-'} |")
        summ.setdefault("controls", {})[k] = {"D": D, "median_abs_z": med, "within3": X.within(z)}
    for text in ("bede", "dante"):
        grid = X.load_grid(text)
        if not grid:
            continue
        rows = []
        for name, g in grid.items():
            z = X.zvec(g["mean"], V, scale)
            D, med = X.distance(z)
            rows.append({"name": name, "family": g["setting"]["family"], "D": D, "med": med, "z": z,
                         "within3": X.within(z), "J_within": X.within(z, 3.0, X.J), "spec": g["setting"]["spec"],
                         "mean": g["mean"], "n_seeds": len(g["runs"])})
        base = next(r for r in rows if r["name"] == "A")
        for r in rows:   # deviation 2 (descriptive): gap ratio = |setting - Voynich| / (|A - Voynich| + s_m), mean over metrics
            gr = [abs(r["mean"][m] - V[m]) / (abs(base["mean"][m] - V[m]) + scale[m]) for m in X.PANEL
                  if not math.isnan(r["mean"][m])]
            r["gap"] = float(np.mean(gr))
        T = {"rows": [{k: v for k, v in r.items() if k not in ("mean",)} for r in rows], "best": {}, "direction": {}}
        md.append(f"\n### {text}: best setting per family (full-corpus means over {rows[0]['n_seeds']} seeds)\n")
        md.append("| family | best setting (by D) | D | gap ratio | median abs z | within 3 s (of 17) | J within 3 s (of 6) | H2 | mean word len | TTR | perm p |\n|---|---|---|---|---|---|---|---|---|---|---|")
        md.append(f"| Voynich | - | 0 | 0 | 0 | 17 | 6 | {f(V['H2'],3)} | {f(V['mean_word_len'],2)} | {f(V['ttr'],3)} | - |")
        for fam in FAM:
            fr = [r for r in rows if r["family"] == fam]
            if not fr:
                continue
            b = min(fr, key=lambda r: r["D"])
            T["best"][fam] = {k: b[k] for k in ("name", "D", "gap", "med", "within3", "J_within", "spec")}
            pk = [k for k in perm if k.startswith(f"{text}:{fam}:")]
            pp = perm[pk[0]]["p"] if pk else None
            md.append(f"| {FAMNAME[fam]} | {b['name']} | {f(b['D'])} | {f(b['gap'])} | {f(b['med'])} | {len(b['within3'])} | {len(b['J_within'])} | {f(b['mean']['H2'],3)} | {f(b['mean']['mean_word_len'],2)} | {f(b['mean']['ttr'],3)} | {f(pp,4) if pp else '-'} |")
        # direction table
        md.append(f"\n### {text}: which metrics move toward Voynich (share of the family's settings whose |z| is below plain substitution A; mean change in |z|)\n")
        md.append("| metric | A |z| | " + " | ".join(FAM[1:]) + " |\n|---|---|" + "---|" * 5)
        for m in X.PANEL:
            cells = []
            for fam in FAM[1:]:
                fr = [r for r in rows if r["family"] == fam]
                tw = np.mean([abs(r["z"][m]) < abs(base["z"][m]) for r in fr])
                dz = np.mean([min(abs(r["z"][m]), 1e9) - abs(base["z"][m]) for r in fr])
                cells.append(f"{tw:.2f} ({dz:+.1f})")
                T["direction"].setdefault(m, {})[fam] = {"share_toward": float(tw), "mean_dabsz": float(dz)}
            md.append(f"| {m} | {abs(base['z'][m]):.1f} | " + " | ".join(cells) + " |")
        # all-settings table
        md.append(f"\n### {text}: all settings, D and key means\n")
        md.append("| setting | D | gap ratio | H1 | H2 | H3 | word len | len sd | TTR | hapax | adj identical | closure |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in sorted(rows, key=lambda r: r["D"]):
            m = r["mean"]
            md.append(f"| {r['name']} | {f(r['D'])} | {f(r['gap'])} | {f(m['H1'])} | {f(m['H2'])} | {f(m['H3'])} | {f(m['mean_word_len'])} | {f(m['word_len_sd'])} | {f(m['ttr'],3)} | {f(m['hapax'],3)} | {f(m['adj_identical'],4)} | {f(m['closure_ratio'])} |")
        # lowest H2 and joint check
        low = min(rows, key=lambda r: r["mean"]["H2"])
        T["lowest_H2"] = {"name": low["name"], "H2": low["mean"]["H2"], "mean_word_len": low["mean"]["mean_word_len"]}
        T["best_gap"] = {fam: min((r for r in rows if r["family"] == fam), key=lambda r: r["gap"])["name"] for fam in FAM}
        T["any_J"] = [r["name"] for r in rows if len(r["J_within"]) == 6]
        T["any_full"] = [r["name"] for r in rows if len(r["within3"]) == 17]
        T["best_overall"] = min(rows, key=lambda r: r["D"])["name"]
        summ["texts"][text] = T
        md.append(f"\nLowest H2 in the {text} grid: {low['name']} at {low['mean']['H2']:.3f} (Voynich {V['H2']:.3f}; plain {base['mean']['H2']:.3f}). Settings reaching all six J metrics: {T['any_J'] or 'none'}. Reaching all 17: {T['any_full'] or 'none'}.")
    if posc:
        md.append("\n### Positive control (hidden settings, blind nearest-grid fit)\n")
        for k, d in posc.items():
            md.append(f"- {k}: family accuracy {d['accuracy']:.2f}; confusion (true -> calls) {json.dumps(d['confusion'])}")
        summ["posctrl"] = {k: {"accuracy": d["accuracy"], "confusion": d["confusion"]} for k, d in posc.items()}
    (X.RES / "tables.md").write_text("\n".join(md) + "\n")
    X.jdump(summ, X.RES / "summary.json")
    # ------------------------------------------------------------------ figure
    fig = plt.figure(figsize=(15, 9))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.15])
    cols = {"A": "#555555", "B": "#d95f02", "C": "#1b9e77", "D": "#7570b3", "E": "#e7298a", "F": "#66a61e"}
    for k, text in enumerate(("bede", "dante")):
        ax = fig.add_subplot(gs[0, k])
        grid = X.load_grid(text)
        for name, g in grid.items():
            fam = g["setting"]["family"]
            ax.scatter(g["mean"]["mean_word_len"], g["mean"]["H2"], s=28, color=cols[fam], alpha=.8,
                       label=FAMNAME[fam] if name in [n for n, gg in grid.items() if gg["setting"]["family"] == fam][:1] else None)
        ax.scatter(V["mean_word_len"], V["H2"], marker="*", s=300, color="black", label="Voynich", zorder=5)
        ax.set_xlabel("mean word length (units)")
        ax.set_ylabel("H2, conditional entropy of next unit (bits)")
        ax.set_title(f"{text}: every setting (mean of 30 seeds)")
        ax.grid(alpha=.3)
        if k == 0:
            ax.legend(fontsize=8, loc="upper right")
    for k, text in enumerate(("bede", "dante")):
        ax = fig.add_subplot(gs[1, k])
        grid = X.load_grid(text)
        rows, labels = [], []
        for fam in FAM:
            fr = [(X.distance(X.zvec(g["mean"], V, scale))[0], n, g) for n, g in grid.items() if g["setting"]["family"] == fam]
            if fr:
                D, n, g = min(fr, key=lambda t: t[0])
                rows.append([X.zvec(g["mean"], V, scale)[m] for m in X.PANEL])
                labels.append(f"{n} (D {D:.1f})")
        for nm, key in (("Bede", "bede"), ("Dante", "dante"), ("shuffled Voynich", "shuffled_voynich")):
            if key in sc["controls"]:
                rows.append([X.zvec(sc["controls"][key], V, scale)[m] for m in X.PANEL])
                labels.append(f"control {nm}")
        a = np.clip(np.array(rows, dtype=float), -X.CLIP, X.CLIP)
        im = ax.imshow(a, cmap="RdBu_r", vmin=-X.CLIP, vmax=X.CLIP, aspect="auto")
        ax.set_xticks(range(len(X.PANEL)))
        ax.set_xticklabels(X.PANEL, rotation=75, fontsize=7)
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels, fontsize=7)
        ax.set_title(f"{text}: z of best setting per family vs Voynich (clipped at 10; |z|<3 = within Voynich own-half spread)", fontsize=8)
        fig.colorbar(im, ax=ax, shrink=.8)
    fig.tight_layout()
    fig.savefig(X.RES / "metrics.png", dpi=130)


if __name__ == "__main__":
    main()
