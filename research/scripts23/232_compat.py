"""Variant generator and compatibility matrix (the "Venn diagram" of the preregistration).
Writes results23/compat_matrix.json and results23/compat_matrix.{png,svg}."""
import itertools, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sf23.paths import RESULTS
from sf23 import variants as V

choices = [c for ax in V.AXES.values() for c in ax]
matrix = {a: {b: V.pair_state(a, b) for b in choices} for a in choices}
allv = list(itertools.product(*V.AXES.values()))
run = V.voynich_variants()
left = [{"variant": "+".join(v), "reason": V.why_excluded(v)} for v in allv if not V.compatible(v)]
out = {
    "axes": V.AXES,
    "legend": {"compatible": "can run together in one variant",
               "exclusive": "same axis, or meaningless together",
               "shareable": "different variants that reuse one fit (P1 and P2 share the frequency+position baseline fit)",
               "same": "the same choice"},
    "matrix": matrix,
    "shared_within_every_variant": "one fitted assignment gives all three scores (fit, completeness, stability)",
    "n_all_combinations": len(allv), "n_compatible": len(run), "n_left_out": len(left),
    "compatible_variants": ["+".join(v) for v in run],
    "left_out": left,
    "method_variants": ["+".join(v) for v in V.method_variants()],
    "control_split_for": V.CONTROL_SPLIT,
}
(RESULTS / "compat_matrix.json").write_text(json.dumps(out, indent=1))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
col = {"same": "#d9d9d9", "compatible": "#4c9f70", "exclusive": "#f2efe9", "shareable": "#e3a23a"}
mark = {"same": "", "compatible": "C", "exclusive": "x", "shareable": "S"}
n = len(choices)
fig, ax = plt.subplots(figsize=(8.6, 8))
for i, a in enumerate(choices):
    for j, b in enumerate(choices):
        s = matrix[a][b]
        ax.add_patch(plt.Rectangle((j, n - 1 - i), 1, 1, facecolor=col[s], edgecolor="white", lw=1.5))
        ax.text(j + .5, n - .5 - i, mark[s], ha="center", va="center", fontsize=9,
                color="white" if s == "compatible" else "#444444")
ax.set_xlim(0, n); ax.set_ylim(0, n); ax.set_aspect("equal")
ax.set_xticks([i + .5 for i in range(n)]); ax.set_xticklabels(choices, fontsize=9)
ax.set_yticks([n - .5 - i for i in range(n)]); ax.set_yticklabels(choices, fontsize=9)
ax.xaxis.tick_top(); ax.tick_params(length=0)
for sp in ax.spines.values():
    sp.set_visible(False)
pos = 0
for name, opts in V.AXES.items():
    ax.plot([pos, pos], [0, n], color="#333333", lw=1.2); ax.plot([0, n], [n - pos, n - pos], color="#333333", lw=1.2)
    pos += len(opts)
ax.legend(handles=[Patch(color=col["compatible"], label="C  compatible: run together in one variant"),
                   Patch(color=col["exclusive"], label="x  exclusive: same axis, or S4 with whole-word units"),
                   Patch(color=col["shareable"], label="S  shareable: separate variants that reuse one fit (baseline)")],
          loc="upper center", bbox_to_anchor=(0.5, -0.02), frameon=False, fontsize=9)
ax.set_title(f"Round 23 variant choices: {len(run)} compatible variants, {len(left)} left out", pad=28, fontsize=11)
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(RESULTS / f"compat_matrix.{ext}", dpi=140)
print(len(allv), "combinations,", len(run), "compatible,", len(left), "left out")
