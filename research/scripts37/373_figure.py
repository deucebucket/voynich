#!/usr/bin/env python3
"""Round 37 figures: results37/round37_zmap.png (|z| per setting x metric, reproduce marks)
and results37/round37_confusion.png (G3 family confusion matrix)."""
import sys, json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common37 as C  # noqa: E402
import sim37 as S  # noqa: E402

sc = json.load(open(C.RES / "scores.json"))
cf = json.load(open(C.RES / "confusion.json"))
M = sc["metrics"]
names = [n for _, n, _ in S.SETTINGS] + ["SHUFFLE control"]
Z = []
for n in names:
    z = sc["shuffle_control"]["z"] if n == "SHUFFLE control" else sc["settings"][n]["z"]
    Z.append([10.0 if z[k] is None else min(abs(z[k]), 10.0) for k in M])
Z = np.array(Z)
fig, ax = plt.subplots(figsize=(15, 9))
im = ax.imshow(Z, cmap="viridis_r", vmin=0, vmax=10, aspect="auto")
for i in range(Z.shape[0]):
    for j in range(Z.shape[1]):
        if Z[i, j] <= 2:
            ax.text(j, i, "R", ha="center", va="center", color="black", fontsize=8, fontweight="bold")
ax.set_xticks(range(len(M)))
ax.set_xticklabels([C.LABELS[k] for k in M], rotation=70, ha="right", fontsize=8)
ax.set_yticks(range(len(names)))
ax.set_yticklabels([f"{S.FAMILY.get(n, 'ctl')} {n}" for n in names], fontsize=8)
ax.set_title("Round 37: |z| of each simulator setting vs the Voynich fingerprint (capped at 10; R = |z| <= 2, reproduces)")
fig.colorbar(im, ax=ax, label="|z| (capped)")
fig.tight_layout()
fig.savefig(C.RES / "round37_zmap.png", dpi=130)

F = cf["families"]
cm = np.array(cf["matrix"])
fig, ax = plt.subplots(figsize=(5.5, 4.8))
ax.imshow(cm, cmap="Blues")
for i in range(5):
    for j in range(5):
        ax.text(j, i, str(cm[i, j]), ha="center", va="center", color="black")
ax.set_xticks(range(5)); ax.set_xticklabels(F)
ax.set_yticks(range(5)); ax.set_yticklabels(F)
ax.set_xlabel("predicted family"); ax.set_ylabel("true family")
ax.set_title(f"G3 held-out seeds: family accuracy {cf['family_accuracy']:.2f}")
fig.tight_layout()
fig.savefig(C.RES / "round37_confusion.png", dpi=130)
print("figures written")
