#!/usr/bin/env python3
"""Round 65 figure: results65/graph.png (page overlay + abstract graph + scheme fits)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from lib65 import *  # noqa
Image.MAX_IMAGE_PIXELS = None

g = json.load(open(RES / "graph.json")); t1 = json.load(open(RES / "t1_schemes.json"))
crops = {c["file"]: c["box"] for c in json.load(open(RES / "crops/index.json"))}
im = Image.open(BASE / "library/manuscripts/voynich/source/0158-85v-and-86r-foldout.jpg"); W, H = im.size
th = im.copy(); th.thumbnail((1400, 1400)); tw, thh = th.size

def free_xy(s):
    box = crops[s["crop"]]; cw, ch = (box[2] - box[0]) * W, (box[3] - box[1]) * H
    sc = min(1800 / cw, 1800 / ch, 1.0)
    return box[0] + s["free_px"][0] / sc / W, box[1] + s["free_px"][1] / sc / H

fig = plt.figure(figsize=(16, 8.2))
ax = fig.add_axes([0.0, 0.02, 0.52, 0.94]); ax.imshow(th); ax.axis("off")
ax.set_title("0158 (85v-86r): connectors (green), spurs with free ends (orange), ZL circle numbers", fontsize=10)
P = lambda xy: (xy[0] * tw, xy[1] * thh)
for c in g["connectors"]:
    (x1, y1), (x2, y2) = P(CENTRE[c["a"]]), P(CENTRE[c["b"]])
    off = 12 if c["id"] in ("C4", "C11") else (-12 if c["id"] in ("C3", "C10") else 0)
    ls = ":" if c.get("uncertain") else "-"
    if c["dir"]:
        tgt = c["dir"]; src = c["a"] if c["b"] == tgt else c["b"]
        (sx, sy), (tx, ty) = P(CENTRE[src]), P(CENTRE[tgt])
        ax.annotate("", xy=(sx + 0.72 * (tx - sx), sy + 0.72 * (ty - sy)), xytext=(sx, sy),
                    arrowprops=dict(arrowstyle="-|>", color="#1b7f3b", lw=3, mutation_scale=22))
    else:
        dx, dy = (y2 - y1), -(x2 - x1); n = (dx * dx + dy * dy) ** .5
        ax.plot([x1 + off * dx / n, x2 + off * dx / n], [y1 + off * dy / n, y2 + off * dy / n], ls, color="#1b7f3b", lw=3, alpha=.85)
for s in g["spurs"]:
    (x1, y1) = P(CENTRE[s["a"]]); fx, fy = P(free_xy(s))
    ax.annotate("", xy=(fx, fy), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#d9730d", lw=2, ls="--", mutation_scale=16))
for k, (x, y) in CENTRE.items():
    ax.text(*P((x, y)), str(k), fontsize=17, weight="bold", ha="center", va="center",
            bbox=dict(boxstyle="circle", fc="white", ec="black", alpha=.85))
cx, cy = P((0.77, 0.16)); ax.add_patch(plt.Rectangle((cx - 12, cy - 22), 50, 70, fill=False, ec="red", lw=2))
ax.text(cx + 40, cy - 25, "castle", color="red", fontsize=9)

ax2 = fig.add_axes([0.55, 0.36, 0.2, 0.58]); ax2.set_xlim(-0.5, 2.5); ax2.set_ylim(2.5, -0.5); ax2.axis("off")
ax2.set_title("primary graph (10 edges) + spurs", fontsize=10)
for a, b in g["edges_primary"]:
    ax2.plot([CELL[a][0], CELL[b][0]], [CELL[a][1], CELL[b][1]], "-", color="#1b7f3b", lw=3)
for s in g["spurs"]:
    (x1, y1), (x2, y2) = CELL[s["a"]], CELL[s["toward"]]
    ax2.annotate("", xy=(x1 + .62 * (x2 - x1), y1 + .62 * (y2 - y1)), xytext=(x1, y1),
                 arrowprops=dict(arrowstyle="-|>", color="#d9730d", lw=1.6, ls="--"))
for c in g["connectors"]:
    if c["dir"]:
        tgt = c["dir"]; src = c["a"] if c["b"] == tgt else c["b"]
        (x1, y1), (x2, y2) = CELL[src], CELL[tgt]
        ax2.annotate("", xy=(x1 + .7 * (x2 - x1), y1 + .7 * (y2 - y1)), xytext=(x1 + .3 * (x2 - x1), y1 + .3 * (y2 - y1)),
                     arrowprops=dict(arrowstyle="-|>", color="#1b7f3b", lw=2.5, mutation_scale=18))
for k, (x, y) in CELL.items():
    ax2.text(x, y, str(k), fontsize=14, weight="bold", ha="center", va="center", bbox=dict(boxstyle="circle", fc="white", ec="black"))

ax3 = fig.add_axes([0.77, 0.36, 0.22, 0.58]); ax3.axis("off")
rows = [["scheme", "Jaccard", "p_A", "p_B", "+ctl"]]
ctl = t1["controls"]["positive"]
for k in ["HUB", "T-O", "CROSS", "SPHERES", "GRID", "RING"]:
    s = t1["primary"]["schemes"][k]
    rows.append([k, f'{s["jaccard"]:.2f}', f'{s["pA"]:.4f}', f'{s["pB"]:.4f}', f'{ctl[k]:.2f}' if k in ctl else "-"])
tb = ax3.table(cellText=rows, loc="upper center", cellLoc="center"); tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 1.5)
ax3.set_title("scheme fits, primary graph\n(p_A random layout, p_B random neighbour graph)", fontsize=10)

ax4 = fig.add_axes([0.56, 0.03, 0.42, 0.3]); ax4.axis("off")
pr = t1["primary"]["properties"]; ps = t1["sensitivity_spurs_as_edges"]["properties"]
ax4.text(0, 1, "\n".join([
    f"Primary: {pr['n_edges']} edges, all orthogonal neighbours (10 of 12, no diagonal)",
    f"degree sequence {pr['degree_sequence']}",
    f"centre degree {pr['centre_degree']}, corners mean {pr['corner_mean_degree']:.1f}; cyclomatic {pr['cyclomatic']}; crossings {pr['straight_line_crossings']}; diameter {pr['diameter']}",
    "= the 8-cycle around the centre + centre joined up (4-5) and down (5-6).",
    "Direction cues: both funnels narrow toward 5;",
    "all 6 inward spurs end in the gap facing 5.",
    f"Spurs counted as edges: {ps['n_edges']} edges, centre degree {ps['centre_degree']} (a wheel).",
    "Dotted = continuity across the damaged fold inferred (C12).",
]), va="top", fontsize=9, family="monospace")
fig.savefig(RES / "graph.png", dpi=110)
print("ok")
