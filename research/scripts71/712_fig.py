#!/usr/bin/env python3
"""Round 71 figure: per-panel values and change statistic by cut -> results71/step.png"""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(BASE / "results71/tests.json"))
P = T["meta"]["panels"]
S = T["meta"]["signs"]
x = np.arange(1, 13)
leaf = [2, 3, 4, 7, 10, 11]

fig, ax = plt.subplots(3, 1, figsize=(10, 11), constrained_layout=True)
a = ax[0]
a.plot(x, T["drawing"]["tub"]["values"], "s-", color="#444444", label="tub (round 64)")
a.plot(x, T["drawing"]["nude"]["values"], "s--", color="#999999", label="nude (round 64)")
for key, c, ls in (("labels:M1", "#1f6fb4", "-"), ("rings:M1", "#1f6fb4", ":"),
                   ("labels:M2", "#d9822b", "-"), ("rings:M2", "#d9822b", ":"),
                   ("rings:M9", "#2a9d5c", "-")):
    a.plot(x, T["values"][key], "o" + ls, color=c, label=key.replace("M1", "o-initial").replace("M2", "ot/ok").replace("M9", "ring opener ot/ok"))
a.set_ylabel("share per panel"); a.set_ylim(-0.03, 1.03)
a.set_title("Per-panel shares (book order); drawing reference in grey")
a.legend(fontsize=7, ncol=3, loc="lower left")

a = ax[1]
for key, c, ls in (("labels:M3", "#7b4fa0", "-"), ("rings:M3", "#7b4fa0", ":"),
                   ("labels:M4", "#b03a48", "-"), ("rings:M4", "#b03a48", ":")):
    a.plot(x, T["values"][key], "o" + ls, color=c, label=key.replace("M3", "-y").replace("M4", "-dy"))
a2 = a.twinx()
a2.plot(x, T["values"]["labels:M5"], "^-", color="#555555", label="labels: word length")
a2.plot(x, T["values"]["rings:M5"], "^:", color="#555555", label="rings: word length")
a2.set_ylabel("mean units per word")
a.set_ylabel("share per panel")
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
a.legend(h1 + h2, l1 + l2, fontsize=7, ncol=3, loc="upper left")

for a in ax[:2]:
    a.set_xticks(x); a.set_xticklabels([f"{p}\n{s[:3]}" for p, s in zip(P, S)], fontsize=7)
    a.axvline(5.5, color="red", lw=1.2); a.axvline(4.5, color="red", lw=0.8, ls="--")
    for c in leaf:
        a.axvline(c + 0.5, color="#bbbbbb", lw=0.6, ls=":")

a = ax[2]
cuts = np.arange(1, 12)
for key, v in T["tests"].items():
    F = np.array(v["F_cuts"]); F = F / F.max()
    a.plot(cuts, F, "-", lw=1, alpha=0.7, label=key)
for attr, c in (("tub", "black"), ("nude", "grey")):
    F = np.array(T["drawing"][attr]["F_cuts"]); a.plot(cuts, F / F.max(), "-", lw=2.5, color=c, label=f"drawing: {attr}")
a.axvline(5, color="red", lw=1.2); a.axvline(4, color="red", lw=0.8, ls="--")
for c in leaf:
    a.axvline(c, color="#bbbbbb", lw=0.6, ls=":")
a.set_xticks(cuts); a.set_xticklabels([f"{k}\n{P[k-1]}|{P[k]}" for k in cuts], fontsize=6)
a.set_ylabel("pseudo-F / max over cuts")
a.set_title("Change statistic by cut (red: drawing cuts 5 solid, 4 dashed; dotted: leaf-side boundaries)")
a.legend(fontsize=6, ncol=4, loc="upper right")
fig.savefig(BASE / "results71/step.png", dpi=130)
print("ok")
