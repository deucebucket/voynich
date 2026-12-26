#!/usr/bin/env python3
"""Round 34 figure: results34/round34.png.
Left: P1-P4 statistics against own null by corpus and Currier cell.
Right: P5(a) periodogram z by period (line-level crescent fraction and mean e-run),
positive control with planted moon piece vs Voynich vs languages."""
import sys, pathlib, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common34 as C  # noqa: E402

d = json.loads((C.RES / "p1p4.json").read_text())
p5 = json.loads((C.RES / "p5_moon.json").read_text())
names = ["sim", "bede", "italian", "timm", "voynich"]
cols = {"sim": "#2a9d8f", "bede": "#8d99ae", "italian": "#b5838d", "timm": "#e9c46a", "voynich": "#264653",
        "sim_moon": "#2a9d8f", "sim_nomoon": "#90be6d"}
fig, axes = plt.subplots(2, 3, figsize=(15, 8.5))

# P1 corrected NMI
ax = axes[0, 0]
ref = np.r_[[o["nmi_corr"] for o in d["p1_reference"]["bede"]], [o["nmi_corr"] for o in d["p1_reference"]["italian"]]]
ax.hist(ref, bins=30, color="#ddd", label="random letter sets (Bede+Italian)")
for n in names:
    for cell, ls in (("A", "--"), ("B", ":"), ("all", "-")):
        ax.axvline(d["cells"][n][cell]["P1"]["nmi_corr"], color=cols[n], ls=ls, lw=1.6,
                   label=n if cell == "all" else None)
ax.set_title("P1 corrected NMI(sign; rest of word)\n(lines: all solid, A dashed, B dotted)")
ax.legend(fontsize=7)

for ax, P, key, title in ((axes[0, 1], "P2", "z", "P2 same-line minus adjacent-line\nsign agreement, z vs within-page shuffle"),
                          (axes[0, 2], "P3", "z", "P3 qo-word per-line VMR, z vs shuffle\n(negative = more regular)"),
                          (axes[1, 0], "P4", "z", "P4 MI of consecutive qo-followers,\nz vs within-section order shuffle")):
    x = np.arange(len(names))
    for j, cell in enumerate(("A", "B", "all")):
        vals = [d["cells"][n][cell][P][key] or 0 for n in names]
        ax.bar(x + (j - 1) * 0.27, vals, 0.27, color=[cols[n] for n in names], alpha=[0.5, 0.75, 1][j],
               edgecolor="k", lw=0.4)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=8)
    ax.axhline(0, color="k", lw=0.6)
    for zz in (2.33, -2.33):
        ax.axhline(zz, color="r", lw=0.5, ls="--")
    ax.set_title(title + "\n(bars A / B / all)", fontsize=9)
    ax.set_yscale("symlog", linthresh=5)

per = np.array(p5["periods"])
for ax, key, title in ((axes[1, 1], "line/frac/block3", "P5(a) crescent fraction per line"),
                       (axes[1, 2], "line/erun/block3", "P5(a) mean e-run length per line")):
    for n in ["sim_moon", "sim_nomoon", "bede", "italian", "timm", "voynich"]:
        v = p5["a"][n]["all"][key]
        ax.plot(per, v["spec_z"], color=cols[n], lw=1.4, label=n)
    for P in (7, 14.77, 29.53):
        ax.axvline(P, color="grey", lw=0.5, ls=":")
    ax.set_xlabel("period (lines)")
    ax.set_ylabel("periodogram z vs 3-line block shuffle")
    ax.set_yscale("symlog", linthresh=5)
    ax.set_title(title + " (all text)")
    ax.legend(fontsize=7)
fig.suptitle("Round 34: 4/o as time pieces, gallows/bench as values (no values assigned)", fontsize=12)
fig.tight_layout()
fig.savefig(C.RES / "round34.png", dpi=110)
print("wrote", C.RES / "round34.png")
