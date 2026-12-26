#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 102 section 6 figure: results102/pt_modifier.png (secondary readings; PC-6 failed)."""
import json
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402

d = json.loads((K.RES / "pt_modifier.json").read_text())
inv = json.loads((K.RES / "inventories.json").read_text())["voynich"]
v = d["voynich"]
feats = ["pf", "pi_word", "li", "pos", "wlen", "next", "prev", "se", "hd"]
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
w = 0.2
for i, p in enumerate(["t-p", "k-p", "k-f", "t-f"]):
    ax[0].bar(np.arange(len(feats)) + i * w, [v["6b"][p]["features"][f]["real"] for f in feats], w, label=p)
ax[0].set_xticks(np.arange(len(feats)) + 1.5 * w, feats, fontsize=8)
ax[0].set_ylabel("MI(bent vs straight; feature | base), bits")
ax[0].set_title("6b: what the bent-leg form predicts", fontsize=9)
ax[0].legend(fontsize=7)
names = ["t-p", "k-p", "k-f", "t-f", "cth-cph", "ckh-cph", "ckh-cfh", "cth-cfh"]
ax[1].bar(range(len(names)), [v["6c"][n]["js"] for n in names], color=["C0", "C1", "C2", "C3"] * 2)
ax[1].axhline(v["6c"]["t-p"]["null_js"]["null_mean"], color="k", ls="--", lw=1, label="random rare/common pairs")
ax[1].set_xticks(range(len(names)), names, fontsize=7, rotation=30)
ax[1].set_ylabel("frame JS (lower = same word frames)")
ax[1].set_title("6c: de-modified words vs base-letter frames", fontsize=9)
ax[1].legend(fontsize=7)
sets = ["M8", "M12", "M9", "M11", "M10", "M6", "M7"]
ax[2].bar(range(len(sets)), [inv[s]["delta"] for s in sets], color="C4")
ax[2].set_xticks(range(len(sets)), [inv[s]["name"].replace(" (Owner)", "*") for s in sets], fontsize=6, rotation=35, ha="right")
ax[2].set_ylabel("Delta bits/word vs EVA (B1)")
ax[2].set_title("6d: inventory code length (gate B failed: secondary)", fontsize=9)
fig.suptitle("Round 102 section 6: p = t (bent leg), f = k. Structural only; PC-6 failed, all panels are secondary readings.",
             fontsize=9)
plt.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig(K.RES / "pt_modifier.png", dpi=110)
