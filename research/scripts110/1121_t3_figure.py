#!/usr/bin/env python3
"""Round 110 T3 figure: the @165 traces, a sample of the m / g / d / y member crops (same split, seed 110500), and the
twin index per candidate class (clean, fast-hand) from results110/t3_at165.json. -> results110/t3_figure.png"""
import sys, json, pathlib, importlib.util
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = pathlib.Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("t3", HERE / "1120_t3_shapes.py")
T3 = importlib.util.module_from_spec(_s); sys.modules["t3"] = T3; _s.loader.exec_module(T3)


def tight(m):
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def main():
    rng = np.random.default_rng(T3.SEED)
    names = sorted(p.stem for p in T3.CROPS.glob("*.pkl") if p.stem not in T3.EXCLUDE and not p.stem.startswith("para_"))
    mem = {}
    for nm in names:   # replay the same permutation sequence as 1120
        cc = T3.clean_crops(nm)
        idx = rng.permutation(len(cc)).tolist()
        nh = min(30, len(cc) // 3)
        mem[nm] = [cc[i][0] for i in idx[nh:nh + 60]]
    a = T3.P.at165_masks()
    q = json.load(open(T3.RES / "t3_at165.json"))
    fig = plt.figure(figsize=(12, 7.5))
    traces = ["corrected_head_stem", "corrected_head_stem_foot", "without_diagonal", "with_diagonal"]
    for i, t in enumerate(traces):
        ax = fig.add_subplot(5, 8, 1 + i); ax.imshow(tight(a[t]), cmap="gray_r"); ax.set_title("@165 " + t.replace("corrected_", "").replace("_", " "), fontsize=7); ax.axis("off")
    for r, cl in enumerate(["m", "g", "d", "y"]):
        for j in range(8):
            if j < len(mem[cl]):
                ax = fig.add_subplot(5, 8, 9 + 8 * r + j); ax.imshow(tight(mem[cl][j]), cmap="gray_r"); ax.axis("off")
                if j == 0:
                    ax.set_title(f"{cl} members", fontsize=7, loc="left")
    ax = fig.add_axes([0.6, 0.83, 0.38, 0.14])
    cands = T3.CAND
    for k, mode in enumerate(("clean", "fast_hand")):
        ti = q["modes"][mode]["at165_corrected_head_stem"]["TI"]
        ax.bar(np.arange(len(cands)) + 0.4 * k, [ti[c] for c in cands], 0.4, label=mode)
    ax.axhline(1, color="k", lw=0.6); ax.set_xticks(np.arange(len(cands)) + 0.2); ax.set_xticklabels(cands, fontsize=7)
    ax.set_title("twin index TI (corrected head+stem)", fontsize=8); ax.legend(fontsize=6); ax.tick_params(labelsize=6)
    fig.savefig(T3.RES / "t3_figure.png", dpi=110, bbox_inches="tight")


if __name__ == "__main__":
    main()
