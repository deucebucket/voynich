#!/usr/bin/env python3
"""Round 15d summary: bootstrap of the selected mixtures, post-hoc controls vs mixtures, round-13 link table.
Writes results15d/summary.json and tables.md."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15d as X  # noqa: E402
from world import rank as K  # noqa: E402

w8, FE = X.W.W8, X.W.FEATURES
R = json.load(open(X.R15D / "ranking.json"))
ref = X.reference()
s, V, tau = ref["s"], ref["V"], ref["tau"]
D = lambda v: K.dist(V, v, s, w8)
out, md = {}, []

# ---- bootstrap
bt = {}
for d in (X.C.R15B, X.C.R15C, X.R15D):
    p = d / "boot_full.jsonl"
    if p.exists():
        for l in open(p):
            r = json.loads(l); bt[tuple(r["job"])] = np.array(r["reps"], float)
Vb = bt[("voynich", "none", "full")]
rows = []
for m, t, d0 in R["bootstrap_selected"]:
    pass
plan = json.load(open(X.R15D / "boot_jobs.json"))["full"]
mix_jobs = [tuple(j) for j in plan if "|" in j[0]]
boot = {}
for j in mix_jobs:
    if j not in bt:
        continue
    a, b = j[0].split("|")[0].split("+")
    B = min(len(Vb), len(bt[j]))
    dm = np.array([K.dist(Vb[i], bt[j][i], s, w8) for i in range(B)])
    ent = {"D_median": float(np.median(dm)), "D_lo": float(np.percentile(dm, 5)), "D_hi": float(np.percentile(dm, 95)), "p_under_tau": float((dm <= tau).mean()), "B": B}
    for nm, n in (("A", a), ("B", b)):
        pj = (n, j[1], "full")
        if pj in bt and len(bt[pj]) >= B:
            dp = np.array([K.dist(Vb[i], bt[pj][i], s, w8) for i in range(B)])
            ent[f"D_{nm}_median"] = float(np.median(dp)); ent[f"p_under_tau_{nm}"] = float((dp <= tau).mean())
            ent[f"p_mix_better_than_{nm}"] = float((dm < dp).mean())
    boot["|".join(j[:2])] = ent
out["bootstrap"] = boot
md.append("## Bootstrap (80% pages, 60 replicates)\n\n| Mixture + transform | D median [5, 95] | P(D<=tau) | parent A D / P(<=tau) | parent B D / P(<=tau) |\n|---|---|---|---|---|")
for k, e in boot.items():
    md.append(f"| {k} | {e['D_median']:.2f} [{e['D_lo']:.2f}, {e['D_hi']:.2f}] | {e['p_under_tau']:.2f} | {e.get('D_A_median', float('nan')):.2f} / {e.get('p_under_tau_A', float('nan')):.2f} | {e.get('D_B_median', float('nan')):.2f} / {e.get('p_under_tau_B', float('nan')):.2f} |")

# ---- post-hoc controls
ph = {}
for l in open(X.R15D / "battery_posthoc.jsonl"):
    r = json.loads(l)
    if "features" in r:
        n, t, _ = r["job"]; ph[(n, t)] = D(K.vec(r["features"]))
out["posthoc"] = {f"{n}|{t}": d for (n, t), d in ph.items()}
pd = lambda n, t: D(ref["pool"][n] if t == "none" else ref["pairs"][f"{n}+{t}"])
md.append("\n## Post-hoc single-language controls (D to Voynich)\n\n| Parent | transform | parent | words shuffled globally | self-fused q=0.3 | self-fused q=0.5 |\n|---|---|---|---|---|---|")
for p in ("chinese_classical", "latin_caesar", "greek_herodotus", "nahuatl_huasteca_central_ot", "nahuatl_axolotl", "quechua_huallaga_ot"):
    for t in X.TRANS:
        sf3, sf5 = ph.get((f"self:{p}|0.3", t)), ph.get((f"self:{p}|0.5", t))
        md.append(f"| {p} | {t} | {pd(p, t):.2f} | {ph[(f'shuf:{p}', t)]:.2f} | {'' if sf3 is None else f'{sf3:.2f}'} | {'' if sf5 is None else f'{sf5:.2f}'} |")

md.append("\n## Post-hoc: mixing a language with itself (first half vs second half, no second language)\n\n| Parent | variant | none | alpha | mark_edge |\n|---|---|---|---|---|")
for p in ("chinese_classical", "quechua_huallaga_ot"):
    for v in ("word70", "word50", "seg70"):
        vals = [ph.get((f"selfw:{p}|{v}", t)) for t in X.TRANS]
        md.append(f"| {p} | {v} | " + " | ".join('' if x is None else f'{x:.2f}' for x in vals) + " |")
# ---- top mixtures vs their controls
top = R["top40"]
md.append("\n## Best mixtures against their parents and single-language controls\n\n| Rank | Mixture | transform | D | D/tau | parent A | parent B | shuffled A | self-fused A (same q) | beyond control |\n|---|---|---|---|---|---|---|---|---|---|")
tab = []
for i, r in enumerate(top[:30], 1):
    t, a = r["transform"], r["A"]
    shufA = ph.get((f"shuf:{a}", t))
    shufB = ph.get((f"shuf:{r['B']}", t))
    q = {"fused30": "0.3", "fused50": "0.5"}.get(r["variant"])
    sf = ph.get((f"self:{a}|{q}", t)) if q else None
    swA = ph.get((f"selfw:{a}|{r['variant']}", t)); swB = ph.get((f"selfw:{r['B']}|{r['variant']}", t))
    ctrls = [x for x in (shufA, shufB, sf, swA, swB) if x is not None]
    beyond = (r["D"] < min(ctrls) - 0.10) if ctrls else None
    tab.append({**r, "selfw_A": swA, "selfw_B": swB, "shuffled_A": shufA, "shuffled_B": shufB, "self_fused_A": sf, "beyond_control": beyond})
    md.append(f"| {i} | {r['mix']} | {t} | {r['D']:.2f} | {r['D_over_tau']:.2f} | {r['D_A']:.2f} | {r['D_B']:.2f} | {'' if shufA is None else f'{shufA:.2f}'} | {'' if sf is None else f'{sf:.2f}'} | {'' if beyond is None else beyond} |")
out["top_with_controls"] = tab

# ---- counts under tau by grain and transform, and beyond-control counts
cnt = {}
for r in R["under_tau"]:
    cnt.setdefault(r["transform"], {}).setdefault(r["grain"], 0)
    cnt[r["transform"]][r["grain"]] += 1
out["under_tau_counts_by_transform_grain"] = cnt
md.append("\n## Mixtures at or under tau (1.209), count by transform and grain\n\n```\n" + json.dumps(cnt, indent=1) + "\n```")
out["under_tau_list"] = [(r["mix"], r["transform"], round(r["D"], 3), round(r["D_A"], 3), round(r["D_B"], 3)) for r in R["under_tau"]]
# ---- r13
p = X.R15D / "r13_link.json"
if p.exists():
    rl = json.load(open(p))
    out["r13"] = rl
    md.append("\n## Round 13 detector (k=2 HMM stickiness, within-page null)\n\n| Set | d_run | stickiness | mean run | null stickiness mean | z |\n|---|---|---|---|---|---|")
    for n, v in rl["sets"].items():
        nu = v["within_page_null"]["self_minus_stationary"]
        md.append(f"| {n} | {v['real']['d_run_k2']:.4f} | {v['real']['self_minus_stationary']:.3f} | {v['real']['mean_run']:.2f} | {nu['null_mean']:.3f} | {nu['z']:.1f} |")
json.dump(out, open(X.R15D / "summary.json", "w"), indent=1, default=float)
open(X.R15D / "tables.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
