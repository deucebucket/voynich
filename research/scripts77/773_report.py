#!/usr/bin/env python3
"""Round 77: tables (results77/tables.md) and figure (results77/scaling.png) from results77/*.json."""
import json, glob, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common77 as C
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES = C.RES
out = []
def jl(p): return json.load(open(p))

# ---- cell means
for N in (1000, 2000, 5000):
    f = RES / f"voynich_N{N}_b2.json"
    if not f.exists(): continue
    r = jl(f)
    out.append(f"\n### N = {N}: cell means (sd of 200 overlapping draws), bifolium cells; null reps {r['reps_used']}, permutations rejected for size {r['permutations_rejected_for_size']}\n")
    ms = C.ALL_M
    out.append("| cell | tokens | " + " | ".join(ms) + " |")
    out.append("|---|---|" + "---|" * len(ms))
    for k, v in r["cell_metrics"].items():
        out.append(f"| {k} | {r['cells'][k]} | " + " | ".join(f"{v[m]['mean']:.3f} ({v[m]['sd']:.3f})" for m in ms) + " |")
    out.append(f"\nPairs, z against the block null (b=2); * = Holm-significant over {r['n_tests']} tests, no mark = not; unadjusted two-sided p_emp < 0.01 shown as +\n")
    cols = ms + ["r_h2", "r_wlen"]
    out.append("| pair | class | " + " | ".join(cols) + " |")
    out.append("|---|---|" + "---|" * len(cols))
    for k, v in r["pairs"].items():
        cells = []
        for m in cols:
            x = v["metrics"][m]
            z = x["z"]
            s = "n/a" if z != z else f"{z:+.1f}"
            if x["holm_sig"]: s += "*"
            elif z == z and x["p_emp"] < 0.01: s += "+"
            cells.append(s)
        out.append(f"| {k} | {v['class']} | " + " | ".join(cells) + " |")

# ---- sensitivity: b=1, b=4
out.append("\n### Sensitivity to block size b (class per pair)\n")
out.append("| N | pair | b=1 | b=2 | b=4 |")
out.append("|---|---|---|---|---|")
for N in (1000, 2000, 5000):
    rs = {b: (jl(RES / f"voynich_N{N}_b{b}.json") if (RES / f"voynich_N{N}_b{b}.json").exists() else None) for b in (1, 2, 4)}
    if rs[2] is None: continue
    for k in rs[2]["pairs"]:
        row = []
        for b in (1, 2, 4):
            r = rs[b]
            row.append("-" if r is None else f"{r['pairs'][k]['class']} ({len(r['pairs'][k]['sig'])})")
        out.append(f"| {N} | {k} | " + " | ".join(row) + " |")

# ---- controls
out.append("\n### Controls\n")
out.append("| control | N | pair | class | Holm-significant | restricted-significant | cells (tokens) |")
out.append("|---|---|---|---|---|---|---|")
for f in sorted(glob.glob(str(RES / "controls_*.json"))):
    r = jl(f)
    nm = pathlib.Path(f).stem.replace("controls_", "")
    for k, v in r["pairs"].items():
        out.append(f"| {nm} | {r['N']} | {k} | {v['class']} | {', '.join(v['sig']) or '-'} | {', '.join(v['sig_restricted']) or '-'} | {r['cells']} |")

# ---- descriptive shift profile (post hoc, descriptive): |delta| / pooled draw sd, averaged per family
def profile(r, pair, lines=True):
    a, c = pair.split("|")
    cm = r["cell_metrics"]
    d = {}
    for m in C.ALL_M:
        if m not in cm[a]: continue
        va, vc = cm[a][m], cm[c][m]
        sd = np.sqrt((va["sd"] ** 2 + vc["sd"] ** 2) / 2)
        d[m] = abs(va["mean"] - vc["mean"]) / sd if sd and sd == sd else float("nan")
    fam = lambda ms: float(np.nanmean([d[m] for m in ms if m in d])) if any(m in d for m in ms) else float("nan")
    return fam(C.FREQ_M), fam(C.FORM_M), fam(C.LINE_M)

out2 = ["\n### Shift profile, mean |delta| / pooled draw sd per family (descriptive, post hoc; draws overlap so sd is understated, the comparison across rows is what matters)\n",
        "| source | N | pair | frequency (hapax, heaps, zipf, top50) | form (h2, wlen, f1) | line (prefix, mg) |", "|---|---|---|---|---|---|"]
for N in (1000, 2000, 5000):
    f = RES / f"voynich_N{N}_b2.json"
    if f.exists():
        r = jl(f)
        for k in r["pairs"]:
            fr, fo, li = profile(r, k)
            out2.append(f"| Voynich | {N} | {k} | {fr:.2f} | {fo:.2f} | {li:.2f} |")
    for nm, lab in (("culp", "Culpeper genre control"), ("plant", "planted line-grammar"), ("pure", "pure generator")):
        f = RES / f"controls_{nm}_N{N}.json"
        if f.exists():
            r = jl(f)
            for k in r["pairs"]:
                fr, fo, li = profile(r, k)
                out2.append(f"| {lab} | {N} | {k} | {fr:.2f} | {fo:.2f} | {li:.2f} |")
(RES / "tables.md").write_text("\n".join(out + out2))

# ---- figure: per metric, cell means per tier with null band (herd of pseudo-cell mean +- 2 sd across draws not available) -> use cell means with draw-sd error bars
fig, axes = plt.subplots(3, 3, figsize=(12, 9))
cols = {"herbal_A": "#2a7", "herbal_B": "#7c5", "biological_B": "#c52", "stars_B": "#36c", "pharmaceutical_A": "#a3a", "text_only_B": "#888"}
for ax, m in zip(axes.ravel(), C.ALL_M):
    for ti, N in enumerate((1000, 2000, 5000)):
        f = RES / f"voynich_N{N}_b2.json"
        if not f.exists(): continue
        r = jl(f)
        names = list(r["cell_metrics"])
        for j, k in enumerate(names):
            v = r["cell_metrics"][k][m]
            ax.errorbar(ti + 0.1 * (j - len(names) / 2), v["mean"], yerr=v["sd"], fmt="o", color=cols.get(k, "k"), ms=4,
                        label=k if ti == 0 else None)
    ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["1000", "2000", "5000"]); ax.set_title(m); ax.set_xlabel("N tokens")
axes[0, 0].legend(fontsize=6)
fig.suptitle("Round 77: cell metrics at equal sample size (mean, sd over 200 contiguous windows)")
fig.tight_layout()
fig.savefig(RES / "scaling.png", dpi=110)
print("ok")
