#!/usr/bin/env python3
"""Round 67 figure: results67/abrasion.png (region haze profile, region tests with controls, vocabulary z)."""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

ab = json.load(open(G.RES / "abrasion.json"))
ex = json.load(open(G.RES / "abrasion_explore.json"))
vo = json.load(open(G.RES / "vocab.json"))
pw = json.load(open(G.RES / "vocab_power.json"))

fig, ax = plt.subplots(1, 3, figsize=(16, 5.2))
regs = list(G.REGIONS)
x = np.arange(len(regs))
for i, (sec, col) in enumerate((("bath", "#2a7ab9"), ("zodiac", "#c0782b"))):
    p = ab["region_profile_D"][sec]
    ax[0].errorbar(x + (i - 0.5) * 0.2, [p[g]["mean"] for g in regs], yerr=[2 * p[g]["se"] for g in regs],
                   fmt="o", color=col, label=f"{sec} (n per region {min(p[g]['n'] for g in regs)}-{max(p[g]['n'] for g in regs)})")
ax[0].axhline(0, color="grey", lw=0.8)
ax[0].set_xticks(x, regs)
ax[0].set_ylabel("haze: figure patch minus side patch (L* units)")
ax[0].set_title("(a) region haze profile, mean +- 2 SE")
ax[0].legend(fontsize=8)

labels, zs, cols = [], [], []
for k, n in (("A1", "A1 pelvis\n(prereg)"), ("A2", "A2 chest\n(prereg)")):
    labels.append(n)
    zs.append(ab["tests"][k]["z"])
    cols.append("#555555")
for k, n in (("pelvis", "pelvis\nraw (expl.)"), ("crotch_thigh", "crotch/thigh\nraw (expl.)"), ("chest", "chest\nraw (expl.)")):
    labels.append(n)
    zs.append(ex[k]["z"])
    cols.append("#999999")
ax[1].bar(range(len(zs)), zs, color=cols)
ax[1].axhline(2.33, color="red", ls="--", lw=0.8, label="one-sided p 0.01")
ax[1].axhline(0, color="grey", lw=0.8)
ax[1].set_xticks(range(len(zs)), labels, fontsize=8)
ax[1].set_ylabel("z vs within-figure region relabelling")
pc = ab["positive_control"]
ax[1].set_title(f"(b) target region excess; planted erasure found\nA1 {pc['A1']['main']['n_p01']}/30, A2 {pc['A2']['main']['n_p01']}/30 (prereg)", fontsize=10)
ax[1].legend(fontsize=8)

M = ["V1", "V2", "V3", "V4"]
xx = np.arange(4)
ax[2].bar(xx - 0.3, [vo["voynich"][m]["z"] for m in M], 0.2, color="#2a7ab9", label="Voynich bath vs other hand-2 B pages")
ax[2].bar(xx - 0.1, [vo["calibration"]["ceiling_p95"][m] for m in M], 0.2, color="#bbbbbb", label="natural texts, 95th pct (topic shift)")
ax[2].bar(xx + 0.1, [vo["salmon"]["result"][m]["z"] for m in M], 0.2, color="#c0782b", label="Works of Aristotle: sensitive vs neutral")
ax[2].bar(xx + 0.3, [pw["voynich"]["all_occurrences"]["median_z"][m] for m in M], 0.2, color="#6aa84f",
          label="Voynich + planted variants (6% of bath tokens, expl.)")
ax[2].axhline(0, color="grey", lw=0.8)
ax[2].set_xticks(xx, ["V1 unique", "V2 rare", "V3 odd glyph", "V4 1-glyph variant"], fontsize=8)
ax[2].set_ylabel("z vs page-label permutation")
ax[2].set_title("(c) concealment vocabulary")
ax[2].legend(fontsize=7)
fig.suptitle("Round 67: rubbed figure regions and concealment vocabulary (no meanings assigned)")
fig.tight_layout()
fig.savefig(G.RES / "abrasion.png", dpi=130)
print("ok")
