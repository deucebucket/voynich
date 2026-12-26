#!/usr/bin/env python3
"""Round 64: results64/wheels.png - schematic of the 12 panels: every figure at its angle, on its ring;
face colour = star fill (yellow / green / other / none / no star), marker = tub (square) or not (circle),
edge = clothed (black) / nude (no edge, grey ring) / unclear (dashed), small red tick = headwear."""
import json, sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from lib64 import *

R = {"outer": 3.0, "middle": 2.1, "inner": 1.2}
FILL = {"yellow": "#e3b505", "green": "#2a9d5c", "other": "#7b5ea7", "none": "#ffffff", None: "#bbbbbb"}

def main():
    F = json.load(open(OUT / "figures.json"))
    fig, axs = plt.subplots(3, 4, figsize=(16, 12.5))
    for ax, p in zip(axs.flat, PANEL):
        rs = [r for r in F if r["panel"] == p]
        for rg in ("outer", "middle", "inner"):
            if any(r["ring"] == rg for r in rs):
                ax.add_patch(plt.Circle((0, 0), R[rg], fill=False, color="#dddddd", lw=1))
        for r in rs:
            a = math.radians(r["angle"]); x, y = R[r["ring"]] * math.sin(a), R[r["ring"]] * math.cos(a)
            t = r["tags"]
            m = "s" if t["container"] == "tub" else "o"
            ec = "black" if t["clothing"] == "clothed" else ("#999999" if t["clothing"] == "nude" else "#cc6666")
            ax.scatter([x], [y], s=120, marker=m, c=FILL[r["star_fill"]], edgecolors=ec, linewidths=2.2 if t["clothing"] == "clothed" else 1.2, zorder=3)
            if t["headwear"] in ("cap", "crown", "band"):
                ax.plot([x * 1.08, x * 1.16], [y * 1.08, y * 1.16], color="red", lw=2.5, zorder=4)
        ax.scatter([0], [0], s=10, c="k")
        ax.set_title(f"{p} {PANEL[p]['sign']} (n={len(rs)})", fontsize=11)
        ax.set_xlim(-3.6, 3.6); ax.set_ylim(-3.6, 3.6); ax.set_aspect("equal"); ax.axis("off")
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", mfc=FILL[k], mec="k", ms=9, label=f"star {k or 'absent'}") for k in ("yellow", "green", "other", "none", None)]
    h += [Line2D([], [], marker="s", ls="", mfc="w", mec="k", ms=9, label="in tub"), Line2D([], [], marker="o", ls="", mfc="w", mec="k", mew=2.2, ms=9, label="clothed (black edge)"),
          Line2D([], [], marker="o", ls="", mfc="w", mec="#999999", ms=9, label="nude (grey edge)"), Line2D([], [], color="red", lw=2.5, label="headwear")]
    fig.legend(handles=h, loc="lower center", ncol=9, fontsize=10, frameon=False)
    fig.suptitle("Round 64: zodiac wheel figures by position (12 o'clock up, clockwise; rings outer/middle/inner schematic)", fontsize=13)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97)); fig.savefig(OUT / "wheels.png", dpi=110)

if __name__ == "__main__":
    main()
