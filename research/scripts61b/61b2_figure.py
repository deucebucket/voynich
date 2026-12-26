#!/usr/bin/env python3
"""Round 61b figure: results61b/fits.png -- per example, crop | best M_d fit | best M_o fit (fit centre lines in
red over the normalised crop in grey; the cost is printed under each fit).  Examples are chosen by a fixed seed
(61104), not by eye; every named case is shown.  CPU only.  Usage: python3 scripts61b/61b2_figure.py"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61b as L

PER_ROW = 3


def main():
    items = [it for it in json.load(open(L.OUT / "fits.json"))["items"] if "error" not in it["fit"]]
    meta, masks = L.load61()
    two = np.load(L.OUT / "synth_two.npz")
    tpl = L.templates()
    rng = np.random.default_rng(61104)
    rows = [("f", lambda it: it["group"] == "f"), ("p", lambda it: it["group"] == "p"),
            ("flat bar", lambda it: it["group"] in ("f", "p") and it.get("style") in ("flat", "both")),
            ("hook", lambda it: it["group"] in ("f", "p") and it.get("style") in ("hook", "both")),
            ("k", lambda it: it["group"] == "k"), ("t", lambda it: it["group"] == "t"),
            ("null letter", lambda it: it["group"] == "null"),
            ("synthetic d", lambda it: it["group"] == "synthetic_d"), ("synthetic o", lambda it: it["group"] == "synthetic_o")]
    sel = []
    for lab, pred in rows:
        c = [it for it in items if pred(it)]
        for j in rng.choice(len(c), size=min(PER_ROW, len(c)), replace=False):
            sel.append((lab, c[j]))
    named = sorted([it for it in items if it["group"] == "named"], key=lambda it: it["name"])
    sel += [(it["name"], it) for it in named]
    n = len(sel); cols = PER_ROW
    nrows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(nrows, 3 * cols, figsize=(3 * cols * 1.25, nrows * 1.45))
    for ax in axes.ravel(): ax.axis("off")
    for k, (lab, it) in enumerate(sel):
        r, c0 = k // cols, 3 * (k % cols)
        mk = masks[it["idx"]] if it["idx"] is not None else two[it["key"]]
        t = L.Target(mk)
        ax = axes[r, c0]; ax.imshow(~t.mask, cmap="gray", vmin=0, vmax=1)
        ax.set_title(lab if len(lab) < 26 else lab[:26], fontsize=6)
        for m, cc in (("d", c0 + 1), ("o", c0 + 2)):
            ax = axes[r, cc]; ax.imshow(np.where(t.mask, 0.75, 1.0), cmap="gray", vmin=0, vmax=1)
            for part, col in zip(L.render_pts(np.array(it["fit"][m]["theta"]), tpl[m], False), ("red", "blue", "green")):
                ax.plot(part[:, 0], part[:, 1], ".", ms=0.8, color=col)
            win = "*" if it["fit"][m]["cost"] <= min(it["fit"][q]["cost"] for q in ("d", "o", "loop")) else ""
            ax.set_title("M_%s %.2f%s" % (m, it["fit"][m]["cost"], win), fontsize=6)
            ax.set_xlim(0, t.W); ax.set_ylim(t.H, 0)
    fig.suptitle("Round 61b: crop | best M_d fit | best M_o fit (red core, blue staff, green bar; cost = chamfer px; * = best of d/o/loop)", fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(L.OUT / "fits.png", dpi=130)
    print("wrote", L.OUT / "fits.png", n, "examples")


if __name__ == "__main__":
    main()
