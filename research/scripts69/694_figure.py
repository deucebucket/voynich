"""Round 69 figure: results69/groups.png. 19 bath pages with figure boxes coloured by group and text boxes
(paragraphs dashed, labels solid) in the colour of the group they are assigned to (grey = unassigned);
last panel: leave-one-out R2 per attribute and model."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
import lib69
from lib69 import PAGES, R69

PAL = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf", "#e377c2", "#8c564b", "#bcbd22"]


def main():
    F = lib69.figures()
    A = json.load(open(R69 / "assign.json"))
    T = json.load(open(R69 / "tests.json"))
    fig, axes = plt.subplots(4, 5, figsize=(25, 26))
    for ax, p in zip(axes.flat, PAGES):
        im = Image.open(lib69.lib66.image_for(p)).convert("RGB")
        W, H = im.size
        im = im.resize((W // 4, H // 4))
        ax.imshow(im, extent=(0, 1, 1, 0), aspect=H / W)
        gs = sorted({lib69.gid(f) for f in F if f["page"] == p and lib69.gid(f)},
                    key=lambda g: -sum(1 for f in F if lib69.gid(f) == g))
        col = {g: PAL[i % len(PAL)] for i, g in enumerate(gs)}
        for f in F:
            if f["page"] != p:
                continue
            b = f["box"]; g = lib69.gid(f)
            ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=False, lw=2,
                                   ec=col.get(g, "black"), ls="-" if g else ":"))
        for u in A["paragraphs"]:
            if u["page"] == p:
                for b in u["boxes"]:
                    ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=False, lw=1.2,
                                           ec=col.get(u["group"], "grey"), ls="--"))
        for u in A["labels"]:
            if u["page"] == p and u.get("box"):
                b = u["box"]
                ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=True, alpha=0.35, lw=1,
                                       fc=col.get(u["group"], "grey"), ec="black"))
        ax.set_title(f"{p}: {len(gs)} groups", fontsize=14)
        ax.set_xticks([]); ax.set_yticks([])
    ax = axes.flat[19]
    M = T["figs"]["models"]
    attrs = list(M)
    models = ["group", "knn", "flowheight", "flow", "height"]
    w = 0.16
    for k, m in enumerate(models):
        ax.barh([i + k * w for i in range(len(attrs))], [M[a]["loo_r2"][m] for a in attrs], height=w, label=m)
    ax.set_yticks([i + 2 * w for i in range(len(attrs))]); ax.set_yticklabels(attrs)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("leave-one-out R2 within page"); ax.legend(fontsize=10); ax.invert_yaxis()
    ax.set_title("model comparison", fontsize=14)
    fig.suptitle("Round 69: bath figures grouped by shared pool/vessel (box colour = group; dotted black = in no "
                 "enclosure); paragraphs dashed and labels filled in the colour of their assigned group (grey = none)",
                 fontsize=15)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(R69 / "groups.png", dpi=60)


if __name__ == "__main__":
    main()
