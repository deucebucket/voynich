#!/usr/bin/env python3
"""Round 15d point estimates, controls, grain effect, feature directions.  Reads results15d/battery_mix.jsonl and the
certified 15b/15c reference.  Writes results15d/ranking.json and boot_jobs.json."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15d as X  # noqa: E402
from world import rank as K  # noqa: E402

W, w8 = X.W, X.W.W8
ref = X.reference()
s, V, tau, tau15 = ref["s"], ref["V"], ref["tau"], ref["tau_15b"]
pool, pair_vecs = ref["pool"], ref["pairs"]
FEATS = W.FEATURES
D = lambda a, b: K.dist(a, b, s, w8)

mix = {}
extra = {}
for line in open(X.R15D / "battery_mix.jsonl"):
    r = json.loads(line)
    if "features" not in r:
        continue
    m, t, k = r["job"]
    if "|" in m:
        mix[(m, t)] = r
    else:
        extra[(m, t)] = K.vec(r["features"])
parent_vec = lambda n, t: (pool[n] if t == "none" else pair_vecs.get(f"{n}+{t}", extra.get((n, t))))
pd = lambda n, t: D(V, parent_vec(n, t))

# reference list for ranks: 95 pool + every 15b/15c pair
refs = {n: D(V, v) for n, v in pool.items()}
refs.update({k: D(V, v) for k, v in pair_vecs.items()})
ref_sorted = sorted(refs.values())
rank_of = lambda d: 1 + sum(1 for x in ref_sorted if x < d)

TARGET = {"seg50": ("a", .5), "seg70": ("a", .7), "word50": ("a", .5), "word70": ("a", .7), "matrix30": ("b", .3), "matrix50": ("b", .5),
          "fused30": ("f", .3), "fused50": ("f", .5), "fused100": ("f", 1.0)}
rows = []
for (m, t), r in sorted(mix.items()):
    pair, var = m.split("|")
    a, b = pair.split("+")
    v = K.vec(r["features"])
    d = D(V, v)
    grain = X.VARIANTS[var][0]
    info = r.get("mix_info", {})
    who, tgt = TARGET[var]
    ach = info["share"][who]
    ok_comp = abs(ach - tgt) <= 0.02 or (grain == "matrix" and info.get("content_token_share", 1) < tgt)
    row = {"mix": m, "A": a, "B": b, "variant": var, "grain": grain, "transform": t, "D": d, "D_over_tau": d / tau,
           "D_A": pd(a, t), "D_B": pd(b, t), "rank_among_refs": rank_of(d), "achieved_share": ach, "target_share": tgt, "composition_ok": bool(ok_comp),
           "content_token_share": info.get("content_token_share")}
    row["D_best_parent"] = min(row["D_A"], row["D_B"])
    row["gain_vs_best_parent"] = row["D_best_parent"] - d
    row["under_tau"] = d <= tau
    row["under_tau_15b_line"] = d <= tau15
    row["parents_over_tau"] = row["D_A"] > tau and row["D_B"] > tau
    row["improvement"] = d < row["D_best_parent"] - 0.10
    row["vec"] = v.tolist()
    rows.append(row)
OUT = {"tau": tau, "tau_15b_scale_line": tau15, "n_mixtures": len(rows)}

# ---- controls
ctl = {"composition_failures": [(r["mix"], r["transform"], r["achieved_share"], r["target_share"]) for r in rows if not r["composition_ok"]]}
same = []
for r in rows:
    if (r["A"], r["B"]) in X.CONTROL_PAIRS and r["transform"] == "none":
        v = np.array(r["vec"])
        near = sorted((D(v, pv), n) for n, pv in pool.items())[:3]
        same.append({"mix": r["mix"], "D_to_caesar": D(v, pool["latin_caesar"]), "D_to_bede": D(v, pool["latin_bede"]),
                     "nearest3": near, "D_to_voynich": r["D"],
                     "pass": bool(D(v, pool["latin_caesar"]) <= tau and near[0][1] in ("latin_caesar", "latin_bede"))})
ctl["same_language"] = same
ctl["same_language_pass"] = all(x["pass"] for x in same)
ident = []
for r in rows:
    if r["transform"] != "none" or (r["A"], r["B"]) in X.CONTROL_PAIRS:
        continue
    v = np.array(r["vec"])
    near = [n for _, n in sorted((D(v, pv), n) for n, pv in pool.items())[:3]]
    dab = D(pool[r["A"]], pool[r["B"]])
    ident.append({"mix": r["mix"], "grain": r["grain"], "variant": r["variant"], "parent_in_top3": r["A"] in near or r["B"] in near,
                  "both_parents_nearer": D(v, pool[r["A"]]) < dab and D(v, pool[r["B"]]) < dab, "nearest3": near,
                  "D_mix_A": D(v, pool[r["A"]]), "D_mix_B": D(v, pool[r["B"]]), "D_AB": dab})
byg = {}
for x in ident:
    g = byg.setdefault(x["grain"], {"n": 0, "top3": 0, "between": 0})
    g["n"] += 1; g["top3"] += x["parent_in_top3"]; g["between"] += x["both_parents_nearer"]
ctl["identification_by_grain"] = {g: {"n": v["n"], "parent_top3_rate": v["top3"] / v["n"], "both_parents_nearer_rate": v["between"] / v["n"]} for g, v in byg.items()}
ctl["identification_cells"] = ident
sw = [x for x in ident if x["grain"] in ("seg", "word")]
ctl["identification_pass"] = bool(np.mean([x["parent_in_top3"] for x in sw]) >= 0.80 and np.mean([x["both_parents_nearer"] for x in sw]) >= 0.80)
ctl["identification_seg_word_rates"] = [float(np.mean([x["parent_in_top3"] for x in sw])), float(np.mean([x["both_parents_nearer"] for x in sw]))]
OUT["controls"] = ctl
print("CONTROLS comp-fail", len(ctl["composition_failures"]), "same-lang pass", ctl["same_language_pass"], "ident", ctl["identification_seg_word_rates"], ctl["identification_by_grain"])

# ---- main table (non-control)
main_rows = [r for r in rows if (r["A"], r["B"]) not in X.CONTROL_PAIRS and r["composition_ok"]]   # pre-registered: failed composition cells are dropped
OUT["dropped_composition"] = sorted({r["mix"] for r in rows if not r["composition_ok"]})
OUT["dropped_would_be_rank"] = {f"{r['mix']}|{r['transform']}": r["D"] for r in rows if not r["composition_ok"]}
main_rows.sort(key=lambda r: r["D"])
OUT["top40"] = [{k: v for k, v in r.items() if k != "vec"} for r in main_rows[:40]]
OUT["under_tau"] = [{k: v for k, v in r.items() if k != "vec"} for r in main_rows if r["under_tau"]]
OUT["under_tau_parents_over"] = [r["mix"] + "+" + r["transform"] for r in main_rows if r["under_tau"] and r["parents_over_tau"]]
OUT["improvements"] = [{k: v for k, v in r.items() if k != "vec"} for r in main_rows if r["improvement"]][:60]
OUT["n_improvement"] = sum(r["improvement"] for r in main_rows)
OUT["n_under_tau"] = sum(r["under_tau"] for r in main_rows)
OUT["n_under_tau_15b_line"] = sum(r["under_tau_15b_line"] for r in main_rows)
OUT["best_by_transform"] = {t: [{k: v for k, v in r.items() if k != "vec"} for r in [x for x in main_rows if x["transform"] == t][:8]] for t in X.TRANS}
OUT["parents"] = {t: {n: pd(n, t) for n in X.PARENTS} for t in X.TRANS}
OUT["parent_pair_distance"] = {f"{a}+{b}": D(pool[a], pool[b]) for a, b in X.PAIRS_FWD + X.PAIRS_REV}
OUT["reference_best"] = {"pairs_under_tau": [(k, d) for k, d in sorted(refs.items(), key=lambda kv: kv[1]) if d <= tau and "+" in k],
                         "best_untransformed": sorted(((k, d) for k, d in refs.items() if "+" not in k), key=lambda kv: kv[1])[:8]}

# ---- grain effect (forward pairs, matched share)
by = {(r["A"], r["B"], r["variant"], r["transform"]): r["D"] for r in rows}
cells = {"50": {"seg": "seg50", "word": "word50", "matrix": "matrix50", "fused": "fused50"},
         "70/30": {"seg": "seg70", "word": "word70", "matrix": "matrix30", "fused": "fused30"}}
gr = {}
for t in X.TRANS:
    gr[t] = {}
    for cell, vm in cells.items():
        g = {}
        for grain, var in vm.items():
            vals = [by[(a, b, var, t)] for a, b in X.PAIRS_FWD if (a, b, var, t) in by]
            g[grain] = {"mean": float(np.mean(vals)), "median": float(np.median(vals)), "n": len(vals)}
            if grain != "seg":
                diffs = [by[(a, b, var, t)] - by[(a, b, vm["seg"], t)] for a, b in X.PAIRS_FWD if (a, b, var, t) in by and (a, b, vm["seg"], t) in by]
                g[grain].update({"paired_diff_vs_seg_median": float(np.median(diffs)), "n_lower_than_seg": int(sum(d < 0 for d in diffs)), "n_pairs": len(diffs),
                                 "grain_effect_called": bool(abs(np.median(diffs)) > 0.10 and max(sum(d < 0 for d in diffs), sum(d > 0 for d in diffs)) >= 11)})
        gr[t][cell] = g
    f100 = [by[(a, b, "fused100", t)] for a, b in X.PAIRS_FWD if (a, b, "fused100", t) in by]
    gr[t]["fused100_mean"] = float(np.mean(f100)) if f100 else None
    # mean parent D for context
    gr[t]["mean_parent_D"] = float(np.mean([min(pd(a, t), pd(b, t)) for a, b in X.PAIRS_FWD]))
    gr[t]["mean_both_parents_D"] = float(np.mean([(pd(a, t) + pd(b, t)) / 2 for a, b in X.PAIRS_FWD]))
OUT["grain"] = gr
# share effect within grain (50 vs 70/30)
OUT["share_effect"] = {t: {grain: float(np.mean([by[(a, b, cells["50"][grain], t)] - by[(a, b, cells["70/30"][grain], t)] for a, b in X.PAIRS_FWD])) for grain in cells["50"]} for t in X.TRANS}
# fused100 vs fused 50/30 and role reversal
OUT["role_reversal"] = {}
for a, b in X.PAIRS_REV:
    for var in ("seg70", "word70", "matrix30", "matrix50", "fused30", "fused50", "fused100"):
        for t in X.TRANS:
            if (a, b, var, t) in by and (b, a, var, t) in by:
                OUT["role_reversal"][f"{a}+{b}|{var}|{t}"] = {"as_listed": by[(a, b, var, t)], "reversed": by[(b, a, var, t)]}

# ---- feature direction
def gaps(v):
    return (v - V) / s
ft = {}
for r in main_rows:
    if r["transform"] != "none":
        continue
    v = np.array(r["vec"])
    ga, gb, gm = gaps(pool[r["A"]]), gaps(pool[r["B"]]), gaps(v)
    ft.setdefault(r["grain"], []).append((np.abs(gm) - (np.abs(ga) + np.abs(gb)) / 2))
fd = {}
for g, lst in ft.items():
    m = np.mean(lst, axis=0)
    fd[g] = {FEATS[i]: float(m[i]) for i in range(len(FEATS)) if w8[i] > 0}
OUT["feature_shift_abs_gap_mix_minus_mean_parents_by_grain"] = fd      # negative = toward Voynich
OUT["feature_families_by_grain"] = {g: {fam: float(np.mean([fd[g][f] for f in fs if f in fd[g]])) for fam, fs in W.FAMILIES.items() if any(f in fd[g] for f in fs)} for g in fd}
fam_t = {}
for t in X.TRANS:
    ftt = {}
    for r in main_rows:
        if r["transform"] != t:
            continue
        v = np.array(r["vec"]); pa, pb = parent_vec(r["A"], t), parent_vec(r["B"], t)
        ftt.setdefault(r["grain"], []).append(np.abs(gaps(v)) - (np.abs(gaps(pa)) + np.abs(gaps(pb))) / 2)
    fam_t[t] = {g: {fam: float(np.mean([np.mean(l[[FEATS.index(f) for f in fs if w8[FEATS.index(f)] > 0]]) for l in lst])) for fam, fs in W.FAMILIES.items() if any(w8[FEATS.index(f)] > 0 for f in fs)} for g, lst in ftt.items()}
OUT["feature_families_by_grain_transform"] = fam_t
# the individual features for the top untransformed grain cells
OUT["top_mix_feature_gaps"] = {f"{r['mix']}|{r['transform']}": {FEATS[i]: float(gaps(np.array(r["vec"]))[i]) for i in range(len(FEATS)) if w8[i] > 0} for r in main_rows[:6]}
OUT["voynich_vs_parents_gap_mean"] = {t: {FEATS[i]: float(np.mean([gaps(parent_vec(n, t))[i] for n in X.PARENTS])) for i in range(len(FEATS)) if w8[i] > 0} for t in X.TRANS}

# ---- bootstrap job list: 8 smallest-D mixtures (non-control) + their parents under same transform
sel = main_rows[:8]
bj = [["voynich", "none", "full"]]
for r in sel:
    bj.append([r["mix"], r["transform"], "full"])
    for n in (r["A"], r["B"]):
        bj.append([n, r["transform"], "full"])
seen, uniq = set(), []
for j in bj:
    if tuple(j) not in seen:
        seen.add(tuple(j)); uniq.append(j)
json.dump({"full": uniq}, open(X.R15D / "boot_jobs.json", "w"), indent=1)
OUT["bootstrap_selected"] = [(r["mix"], r["transform"], r["D"]) for r in sel]
json.dump(OUT, open(X.R15D / "ranking.json", "w"), indent=1, default=float)
print("tau", round(tau, 3), "n under", OUT["n_under_tau"], "n improvement", OUT["n_improvement"], "n under 15b line", OUT["n_under_tau_15b_line"])
for r in main_rows[:25]:
    print(f"{r['D']:.3f} {r['D_over_tau']:.2f} {r['mix']:55s} {r['transform']:9s} parents {r['D_A']:.2f} {r['D_B']:.2f} rank {r['rank_among_refs']}")
