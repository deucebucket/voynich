#!/usr/bin/env python3
"""Round 25 figure: per glyph x mode, the change in D_near from muting (Voynich), against the
random-deletion null (mean +- 3 sd) and the real-letter 95th percentile of each control language.
Writes results25/muting_effects.png.  If the gate failed, plots the positive-control cells instead."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import m25 as M  # noqa: E402


def main():
    gate = json.load(open(M.R25 / "pc_verdict.json"))
    if not (M.R25 / "verdict.json").exists():
        cells = gate["cells"]
        ks = list(cells)
        fig, ax = plt.subplots(figsize=(10, 9))
        y = range(len(ks))
        ax.barh([i - 0.2 for i in y], [cells[k]["a_rate"] for k in ks], 0.4, label="(a) toward clean original", color="#7a9cc6")
        ax.barh([i + 0.2 for i in y], [cells[k]["b_rate"] for k in ks], 0.4, label="(b) D_near (test statistic)", color="#c67a7a")
        ax.axvline(0.9, color="k", ls="--", lw=1)
        ax.set_yticks(list(y)); ax.set_yticklabels(ks, fontsize=7)
        ax.set_xlabel("share of 30 seeds where the planted glyph has the largest move")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2); ax.set_title("Round 25 positive control (planted linker)")
        fig.tight_layout(); fig.savefig(M.R25 / "muting_effects.png", dpi=130)
        return
    v = json.load(open(M.R25 / "verdict.json"))
    neg = json.load(open(M.R25 / "negative_control.json"))
    rows = v["voynich"]["rows"]
    fig, axes = plt.subplots(1, 4, figsize=(16, 8), sharey=True)
    tg = M.targets("voynich")
    for ax, m in zip(axes, M.MODES):
        ys, lab = [], []
        for i, t in enumerate(tg):
            r = rows.get(f"{t}|{m}")
            if not r:
                continue
            base = v["voynich"]["d_near_clean"]
            nm = base - r["null_mean"]
            ax.plot([nm - 3 * r["null_sd"], nm + 3 * r["null_sd"]], [i, i], color="#bbbbbb", lw=4)
            ax.plot(r["improvement"], i, "o", color="#c0392b" if r["candidate"] else "#2c3e50", ms=5)
        for b, c in zip(M.CONTROL_LANGS, ("#1f77b4", "#2ca02c", "#9467bd")):
            ax.axvline(neg["p95"][b][m], color=c, ls="--", lw=1, label=f"{b} real-letter p95")
        ax.axvline(0, color="k", lw=0.6)
        ax.set_title(m); ax.set_xlabel("D_near(Voynich) - D_near(muted)")
        ax.set_yticks(range(len(tg))); ax.set_yticklabels(tg, fontsize=7)
    axes[0].legend(fontsize=7, loc="lower left")
    fig.suptitle("Round 25: muting one Voynich glyph (dot) vs random deletion of as many glyphs (grey: mean +- 3 sd)")
    fig.tight_layout(); fig.savefig(M.R25 / "muting_effects.png", dpi=130)


if __name__ == "__main__":
    main()
