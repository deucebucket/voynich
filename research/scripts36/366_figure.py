#!/usr/bin/env python3
"""Round 36 figure: results36/round36.png (T1 slot z map, T4 repeat score, T3 label hits)."""
import sys, pathlib, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

R = json.load(open(C.RES / "t1_t2_t4.json"))
T3 = json.load(open(C.RES / "t3_labels.json"))
rows = [("voynich", c) for c in R["voynich"]] + [("sim", "biological"), ("litany", "all"),
                                                 ("timm", "biological"), ("bede", "bio_slice"),
                                                 ("italian", "bio_slice"), ("bede_nat", "all")]
Z = np.array([[R[n][c]["T1_fl"]["slots"][s].get("z", 0) for s in C.SLOTS] for n, c in rows])
real = np.array([[R[n][c]["T1_fl"]["slots"][s]["real"] for s in C.SLOTS] for n, c in rows])
fig, ax = plt.subplots(1, 3, figsize=(17, 6.2), gridspec_kw={"width_ratios": [1.5, 1, 1]})
a = ax[0]
im = a.imshow(np.clip(Z, -15, 15), cmap="RdBu", vmin=-15, vmax=15, aspect="auto")
for i in range(Z.shape[0]):
    for j in range(Z.shape[1]):
        a.text(j, i, f"{Z[i, j]:.0f}{'*' if real[i, j] else ''}", ha="center", va="center", fontsize=7)
a.set_xticks(range(len(C.SLOTS)), C.SLOTS)
a.set_yticks(range(len(rows)), [f"{n}:{c}" for n, c in rows], fontsize=8)
a.set_title("T1 slot entropy vs within-line shuffle (z; * = Holm p<0.01)\nred = slot more constrained than the line average, blue = more varied", fontsize=9)
fig.colorbar(im, ax=a, shrink=0.6)
a = ax[1]
cells = [("voynich", c) for c in R["voynich"]] + [("sim", c) for c in R["sim"]] + [("litany", "all")]
obs = [R[n][c]["T4"]["S3_slot_marginal"]["obs"] for n, c in cells]
nul = [R[n][c]["T4"]["S3_slot_marginal"]["null_mean"] for n, c in cells]
y = np.arange(len(cells))
a.barh(y - 0.2, np.log10(np.array(obs) + 1), 0.4, label="observed", color="#3b6ea5")
a.barh(y + 0.2, np.log10(np.array(nul) + 1), 0.4, label="slot-marginal null mean", color="#bbbbbb")
a.set_yticks(y, [f"{n}:{c}" for n, c in cells], fontsize=8)
a.set_xlabel("log10(S3 + 1)")
a.set_title("T4 register repeat score S3\n(same-page line pairs agreeing on 3 of 5 slot words)", fontsize=9)
a.invert_yaxis()
a.legend(fontsize=7)
a = ax[2]
secs = [s for s, v in T3["voynich"].items() if not s.startswith("_") and not v.get("skipped")]
o = [T3["voynich"][s]["exact_same_page"]["obs"] for s in secs]
m = [T3["voynich"][s]["exact_same_page"]["null_mean"] for s in secs]
sd = [T3["voynich"][s]["exact_same_page"]["null_sd"] for s in secs]
y = np.arange(len(secs))
a.barh(y - 0.2, o, 0.4, label="Voynich labels", color="#3b6ea5")
a.barh(y + 0.2, m, 0.4, xerr=np.array(sd) * 2.58, label="shuffled-label null (±2.58 sd)", color="#bbbbbb")
sp = T3["sim_pos"]["all"]["exact_same_page"]
a.barh(len(secs) + 0.5, sp["obs"], 0.4, color="#2e8b57", label="sim register (all)")
a.barh(len(secs) + 0.9, sp["null_mean"], 0.4, color="#bbbbbb")
a.set_yticks(list(y) + [len(secs) + 0.7], secs + ["sim register"], fontsize=8)
a.set_xlabel("share of label tokens found in own page text")
a.set_title("T3 labels recurring on their own page", fontsize=9)
a.invert_yaxis()
a.legend(fontsize=7)
fig.suptitle("Round 36 structure finder (corpus 10b, paragraph text)", fontsize=11)
fig.tight_layout()
fig.savefig(C.RES / "round36.png", dpi=130)
print("wrote", C.RES / "round36.png")
