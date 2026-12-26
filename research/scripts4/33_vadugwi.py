#!/usr/bin/env python3
"""Round 4, section 8: VADUGWI state pass (adapted honestly).

VADUGWI's style: a unit resolves to a state through weights modified by
surrounding context, deterministic equations, no generation. Adapted to
frames: every position in a line gets a 7-component behavioral vector from
rounds 2-4 quantities; deterministic relaxation pulls each position toward
its neighbors with weights from the binding components; the resolved
trajectory is the frame's state path. These are 7 behavioral dimensions in
VADUGWI's style, NOT the original VADUGWI bank or its weights.

Components (per position, word w at position p of a line):
 1 log_freq        log10 corpus count of w
 2 slot_freedom    distinct words at p in w's signature family / family size
                   (lines >=3 words; singleton family -> corpus median fill)
 3 left_binding    P(w | left neighbor), within-line bigrams (initial -> fill)
 4 right_binding   P(w | right neighbor), within-line bigrams (final -> fill)
 5 family_pull     edit-distance-1 family size of w (round 2 definition)
 6 positional_loyalty  count(w at p) / count(w), p capped at 15
 7 topic_loyalty   round 2 definition (1 - H/Hmax over 8 chunks)
Standardized per corpus (median fill, then z-score over all positions).

Relaxation: chain graph over the line's positions; weight between i,i+1 =
exp(mean of z-scored right_binding(i), left_binding(i+1)), clipped [0.05,20];
synchronous pull v_i <- (v_i + sum_j w_ij v_j)/(1 + sum_j w_ij); stop when
mean |change| < 1e-4 or 50 passes.

PRE-REGISTERED PREDICTIONS:
- Real languages bind: neighbors genuinely predict each other, so relaxation
  should CONTRACT their paths more (resolved path shorter relative to
  initial) and their trajectories should cluster in a different region than
  the fake's.
- From rounds 1-3, Voynich is predicted to sit nearer the fake/shuffled
  region than the Latin/Dante region.
- If the pass adds no separation beyond sections 1-7, the report says so.
"""
import json, math, collections, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common4 import load_corpora, line_units, signature, BASE

corpora = load_corpora()
NAMES = ["voynich", "latin", "italian", "generated", "shuffled"]
EPS, MAXP = 1e-4, 50

# ---- ed1 families (copied from scripts2/11_behavioral.py) ----
def ed1_families(types_units):
    from collections import defaultdict
    by_variant = defaultdict(set)
    for t, u in types_units.items():
        by_variant[u].add(t)
        for i in range(len(u)):
            by_variant[u[:i] + u[i + 1:]].add(t)
    cand = defaultdict(set)
    for key, ts in by_variant.items():
        if len(ts) > 400: continue
        for a in ts: cand[a] |= ts
    def ed1(a, b):
        if abs(len(a) - len(b)) > 1: return False
        if len(a) == len(b):
            return sum(1 for x, y in zip(a, b) if x != y) == 1
        if len(a) > len(b): a, b = b, a
        i = j = 0; skipped = False
        while i < len(a) and j < len(b):
            if a[i] == b[j]: i += 1; j += 1
            elif not skipped: skipped = True; j += 1
            else: return False
        return True
    return {t: sum(1 for o in cand.get(t, ()) if o != t and ed1(u, types_units[o]))
            for t, u in types_units.items()}

def build_positions(name):
    toks = corpora[name]["tokens"]
    segs = [s for s in line_units(toks) if len(s) >= 3]
    counts = collections.Counter(t["w"] for t in toks)
    types_units = {}
    for t in toks: types_units.setdefault(t["w"], tuple(t["u"]))
    fam = ed1_families(types_units)
    # topic loyalty (round 2)
    n = len(toks); chunk_of = [(i * 8) // n for i in range(n)]
    cc = collections.defaultdict(collections.Counter)
    for i, t in enumerate(toks): cc[t["w"]][chunk_of[i]] += 1
    log8 = math.log2(8); topic = {}
    for w, c in counts.items():
        dist = [cc[w].get(k, 0) / c for k in range(8)]
        H = -sum(p * math.log2(p) for p in dist if p > 0)
        topic[w] = 1.0 - H / log8
    # within-line bigrams
    big = collections.Counter(); left_tot = collections.Counter(); right_tot = collections.Counter()
    lines_w = []
    for s in segs:
        ws = [toks[i]["w"] for i in s]; lines_w.append(ws)
        for a, b in zip(ws, ws[1:]):
            big[(a, b)] += 1; left_tot[a] += 1; right_tot[b] += 1
    # signature families over len>=3 lines
    fam_members = collections.defaultdict(list)
    for li, s in enumerate(segs):
        fam_members[signature([toks[i]["u"] for i in s])].append(li)
    pos_count = collections.Counter()
    for ws in lines_w:
        for p, w in enumerate(ws): pos_count[(w, min(p, 15))] += 1
    # raw component rows per line
    raw_lines = []
    for li, ws in enumerate(lines_w):
        sig = signature([types_units[w] for w in ws])
        members = fam_members[sig]
        rows = []
        for p, w in enumerate(ws):
            slot = None
            if len(members) >= 2:
                slot = len({lines_w[m][p] for m in members}) / len(members)
            lb = big[(ws[p - 1], w)] / left_tot[ws[p - 1]] if p > 0 else None
            rb = big[(w, ws[p + 1])] / right_tot[ws[p + 1]] if p < len(ws) - 1 else None
            rows.append([math.log10(counts[w]), slot, lb, rb,
                         float(fam[w]), pos_count[(w, min(p, 15))] / counts[w], topic[w]])
        raw_lines.append(rows)
    # median fill + standardize per corpus
    allrows = np.array([r for rows in raw_lines for r in rows], dtype=object)
    X = np.full((len(allrows), 7), np.nan)
    for j in range(7):
        vals = [r[j] for r in allrows if r[j] is not None]
        med = float(np.median(vals))
        for i, r in enumerate(allrows):
            X[i, j] = r[j] if r[j] is not None else med
    mu, sd = X.mean(axis=0), X.std(axis=0); sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    lines_z, k = [], 0
    for rows in raw_lines:
        lines_z.append(Z[k:k + len(rows)]); k += len(rows)
    return lines_z, lines_w

def relax(V):
    V = V.copy()
    L = len(V)
    if L < 2: return V, 0, 1.0
    w = np.array([math.exp(min(2.0, max(-2.0, (V[i][3] + V[i + 1][2]) / 2))) for i in range(L - 1)])
    w = np.clip(w, 0.05, 20.0)
    def pathlen(A): return float(sum(np.linalg.norm(A[i + 1] - A[i]) for i in range(L - 1)))
    p0 = pathlen(V); passes = 0
    for it in range(MAXP):
        N = V.copy()
        for i in range(L):
            num, den = V[i].copy(), 1.0
            if i > 0: num += w[i - 1] * V[i - 1]; den += w[i - 1]
            if i < L - 1: num += w[i] * V[i + 1]; den += w[i]
            N[i] = num / den
        delta = float(np.abs(N - V).mean()); V = N; passes = it + 1
        if delta < EPS: break
    return V, passes, (pathlen(V) / p0 if p0 else 1.0)

def path_stats(V, contraction):
    L = len(V)
    pl = float(sum(np.linalg.norm(V[i + 1] - V[i]) for i in range(L - 1))) if L > 1 else 0.0
    return {"mean_state_norm": float(np.linalg.norm(V.mean(axis=0))),
            "dim_var_mean": float(V.var(axis=0).mean()),
            "path_length": pl,
            "end_start_disp": float(np.linalg.norm(V[-1] - V[0])) if L > 1 else 0.0,
            "contraction": float(contraction)}

res = {"corpora": {}}
TRAJ = {}
for name in NAMES:
    lines_z, lines_w = build_positions(name)
    stats = []
    trajs = []
    for V in lines_z:
        R, passes, contr = relax(V)
        stats.append(path_stats(R, contr)); trajs.append(R)
    TRAJ[name] = (trajs, lines_w)
    med = {k: round(float(np.median([s[k] for s in stats])), 4) for k in stats[0]}
    res["corpora"][name] = {"n_lines": len(stats), "median_path_stats": med,
                            "stats": [{k: round(v, 4) for k, v in s.items()} for s in stats]}
    print(name, "lines", len(stats), "medians", med)

# (a) region distances between corpus median stat vectors (IQR-standardized)
keys = list(res["corpora"]["voynich"]["median_path_stats"])
pooled = {k: np.array([s[k] for n in NAMES for s in res["corpora"][n]["stats"]]) for k in keys}
iqr = {k: (np.percentile(pooled[k], 75) - np.percentile(pooled[k], 25)) or 1.0 for k in keys}
def medvec(name): return np.array([res["corpora"][name]["median_path_stats"][k] / iqr[k] for k in keys])
dist = {}
for a in NAMES:
    for b in NAMES:
        if a < b: dist[f"{a}|{b}"] = round(float(np.linalg.norm(medvec(a) - medvec(b))), 4)
res["region_distances"] = dist
print("region distances:", dist)

# (b) shared-signature mean trajectories, Voynich vs Latin
def fam_traj(name, sig):
    trajs, lines_w = TRAJ[name]
    toks = corpora[name]["tokens"]
    segs = [s for s in line_units(toks) if len(s) >= 3]
    idx = [li for li, s in enumerate(segs)
           if signature([toks[i]["u"] for i in s]) == sig]
    if not idx: return None
    return np.mean([trajs[li] for li in idx], axis=0), len(idx)
from common4 import signature as sigfn
sigcount_v = collections.Counter(sigfn([t["u"] for t in [corpora["voynich"]["tokens"][i] for i in s]])
                                 for s in [x for x in line_units(corpora["voynich"]["tokens"]) if len(x) >= 3])
# simpler: recompute shared sigs from results4/cross.json 7d
cross = json.load(open(BASE / "results4" / "cross.json"))
shared = [tuple([p["sig"][0], tuple(p["sig"][1])]) for p in cross["7d_profiles"]["per_signature"]]
b_res = []
for s in shared:
    tv = fam_traj("voynich", s); tl = fam_traj("latin", s)
    if tv and tl:
        a, b = tv[0].flatten(), tl[0].flatten()
        ma, mb = a.mean(), b.mean()
        num = float(((a - ma) * (b - mb)).sum())
        den = float(((a - ma) ** 2).sum() * ((b - mb) ** 2).sum()) ** 0.5
        b_res.append({"sig": [s[0], list(s[1])], "r": round(num / den, 4) if den else None,
                      "n_voynich": tv[1], "n_latin": tl[1]})
res["shared_signature_trajectories"] = b_res
print("8b:", b_res)

# (c) split-half stability for Voynich
vstats_all = res["corpora"]["voynich"]["stats"]
half = len(vstats_all) // 2
def med_of(stats): return np.array([np.median([s[k] for s in stats]) / iqr[k] for k in keys])
d_vv = float(np.linalg.norm(med_of(vstats_all[:half]) - med_of(vstats_all[half:])))
d_vs = float(np.linalg.norm(med_of(vstats_all) - medvec("shuffled")))
d_vg = float(np.linalg.norm(med_of(vstats_all) - medvec("generated")))
res["split_half"] = {"voynich_half1_vs_half2": round(d_vv, 4),
                     "voynich_vs_shuffled": round(d_vs, 4),
                     "voynich_vs_generated": round(d_vg, 4)}
print("8c:", res["split_half"])

json.dump(res, open(BASE / "results4" / "vadugwi.json", "w"), indent=1)
print("wrote results4/vadugwi.json")
