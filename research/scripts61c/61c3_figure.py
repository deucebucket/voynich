#!/usr/bin/env python3
"""Round 61c step 3: figure.  Top: the decision score m by group (held-out composites, held-out f/p and k/t) with
the calibrated threshold.  Bottom: example held-out fits (crop with the best d_real fit, seeded choice).
Reads results61c/fits.json and tests.json, writes results61c/scores.png and results61c/fits.png.
Usage: python3 scripts61c/61c3_figure.py"""
import json, sys
from pathlib import Path
import numpy as np, cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61c as L

MODELS = ("d_real", "o_real", "loop", "two_lobe")


def main():
    F = json.load(open(L.OUT / "fits.json"))["items"]
    Tt = json.load(open(L.OUT / "tests.json"))
    th = Tt["calibration"]["theta"]
    items = [it for it in F if "error" not in it["fit"]]
    for it in items: it["m"] = L.score_m({k: it["fit"][k]["cost"] for k in MODELS})
    groups = [("d composites", ("synthetic_d",)), ("o composites", ("synthetic_o",)),
              ("two-lobe composites", ("synthetic_two_lobe",)), ("f/p", ("f", "p")), ("k/t", ("k", "t"))]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    bins = np.linspace(-1.5, 1.2, 55)
    for name, g in groups:
        m = [it["m"] for it in items if it["group"] in g and it.get("split") == "held"]
        ax.hist(m, bins=bins, histtype="step", density=True, lw=1.6, label="%s (held-out, n %d)" % (name, len(m)))
    ax.axvline(th, color="k", ls="--", lw=1); ax.text(th, ax.get_ylim()[1] * 0.95, " θ = %.3f" % th, va="top")
    ax.set_xlabel("m = ln(min(C_o_real, C_loop, C_two_lobe) / C_d_real)"); ax.set_ylabel("density")
    ax.legend(fontsize=7, frameon=False); ax.set_title("Round 61c: decision score, held-out pages")
    fig.tight_layout(); fig.savefig(L.OUT / "scores.png", dpi=130)

    T = L.templates61c()
    z = np.load(L.OUT / "composites.npz"); cm = L.LB.unpack(z["ms"], z["mb"])
    meta61, m61 = L.LB.load61()
    rng = np.random.default_rng(61206)
    rows = []
    for g in (("synthetic_d",), ("synthetic_two_lobe",), ("f", "p"), ("k", "t")):
        pool = [it for it in items if it["group"] in g and it.get("split") == "held"]
        tiles = []
        for it in [pool[i] for i in rng.choice(len(pool), 6, replace=False)]:
            mk = cm[int(it["key"].split("_")[1])] if it["key"].startswith("comp_") else m61[it["idx"]]
            t = L.LB.Target(mk)
            for k in ("d_real", "two_lobe"):
                img = np.dstack([t.mask * 190] * 3).astype(np.uint8)
                core, stem, bar = L.LB.render_pts(np.array(it["fit"][k]["theta"]), T[k], False)
                for P, col in ((core, (0, 0, 255)), (stem, (255, 0, 0)), (bar, (0, 150, 0))):
                    for x, y in P:
                        if 0 <= x < t.W and 0 <= y < t.H: img[int(y), int(x)] = col
                img = cv2.resize(img, (96, 96), interpolation=cv2.INTER_NEAREST)
                cv2.putText(img, "%s m%+.2f" % ("d" if k == "d_real" else "2L", it["m"]), (2, 10), 0, 0.33, (255, 255, 255), 1)
                tiles.append(img)
        rows.append(np.hstack(tiles))
    cv2.imwrite(str(L.OUT / "fits.png"), np.vstack(rows))


if __name__ == "__main__":
    main()
