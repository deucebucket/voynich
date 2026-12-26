#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 4, section 7: cross-corpus cadence comparison (Owner: [project hypothesis, see Research Questions in the ledger])

PRE-REGISTERED PREDICTIONS:
- 7a/7b: word lengths are small numbers, so most signature overlap will be
  CHANCE. Real overlap should sit close to the null overlap; only excess
  above null is signal. Voynich-Dante overlap should exceed Voynich-Latin
  trivially because Dante lines are Voynich-length (Bede sentences average
  30 words, so few Bede signatures can match Voynich lines at all).
- 7c: if Voynich leans on Latin's favorite cadences, signature frequency
  should correlate positively; shape-coincidence predicts ~0.
- 7d: if a shared shape is a shared FRAME, position tightness should line
  up (tight where Latin is tight); coincidence predicts correlation at the
  mismatched-shape null level.
- 7e: rhythm fingerprints (length transitions, autocorrelation) are
  corpus-level: Voynich may match or not; the fake, built on Voynich's
  skeleton with edited words, should sit near Voynich on word-count rhythm
  but its word lengths were mutated, so its length rhythm is a real test.
CAVEAT (also in the report): Voynich 'length' = EVA glyph count, Latin =
letters. Identical numbers do not imply identical content or even identical
counting units; this is cadence and slot behavior only.
"""
import json, math, random, collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common4 import load_corpora, line_units, signature, BASE

corpora = load_corpora()
NAMES = ["voynich", "latin", "italian", "generated", "shuffled"]

def lines_of(name):
    toks = corpora[name]["tokens"]
    segs = line_units(toks)
    return [[toks[i]["w"] for i in s] for s in segs], [[toks[i]["u"] for i in s] for s in segs]

DATA = {n: lines_of(n) for n in NAMES}
SIGS = {n: [signature(u) for u in DATA[n][1]] for n in NAMES}
SIGCOUNT = {n: collections.Counter(SIGS[n]) for n in NAMES}

res = {}
# ---- 7a overlap ----
voy = SIGS["voynich"]
ov = {}
for other in ["latin", "italian", "generated"]:
    oset = set(SIGS[other])
    frac = sum(1 for s in voy if s in oset) / len(voy)
    shared_ge3 = [s for s in set(voy) & oset
                  if SIGCOUNT["voynich"][s] >= 3 and SIGCOUNT[other][s] >= 3]
    ov[other] = {"frac_voynich_lines_attested": round(frac, 4),
                 "shared_signatures_ge3_both": len(shared_ge3)}
res["7a_overlap"] = ov
print("7a:", ov)

# ---- 7b null model ----
rng = random.Random(20261120)
def null_lines(name, n=10000):
    counts = [len(l) for l in DATA[name][0]]
    lengths = [len(u) for u_list in DATA[name][1] for u in u_list]
    out = []
    for _ in range(n):
        c = rng.choice(counts)
        out.append((c, tuple(rng.choice(lengths) for _ in range(c))))
    return out
NULL = {n: null_lines(n) for n in ["voynich", "latin", "italian", "generated"]}
NULLCOUNT = {n: collections.Counter(NULL[n]) for n in NULL}
nov = {}
for other in ["latin", "italian", "generated"]:
    oset = set(NULL[other])
    frac = sum(1 for s in NULL["voynich"] if s in oset) / len(NULL["voynich"])
    shared_ge3 = [s for s in set(NULL["voynich"]) & oset
                  if NULLCOUNT["voynich"][s] >= 3 and NULLCOUNT[other][s] >= 3]
    nov[other] = {"frac_null_voynich_lines_attested": round(frac, 4),
                  "shared_signatures_ge3_both_null": len(shared_ge3)}
res["7b_null"] = nov
print("7b:", nov)

# ---- 7c shape popularity (Spearman) ----
def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]: j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1): r[order[k]] = avg
        i = j + 1
    return r
def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return num / den if den else 0.0
def spearman(a, b): return pearson(ranks(a), ranks(b))
pop = {}
for other in ["latin", "italian"]:
    shared = sorted(set(SIGCOUNT["voynich"]) & set(SIGCOUNT[other]))
    xs = [SIGCOUNT["voynich"][s] for s in shared]
    ys = [SIGCOUNT[other][s] for s in shared]
    pop[other] = {"n_shared_signatures": len(shared),
                  "spearman_freq": round(spearman(xs, ys), 4)}
res["7c_popularity"] = pop
print("7c:", pop)

# ---- 7d aligned position profiles ----
def profiles(name, sig):
    mem = [i for i, s in enumerate(SIGS[name]) if s == sig]
    L = sig[0]
    return [len({DATA[name][0][m][p] for m in mem}) / len(mem) for p in range(L)], len(mem)
shared_vl = [s for s in set(SIGCOUNT["voynich"]) & set(SIGCOUNT["latin"])
             if SIGCOUNT["voynich"][s] >= 3 and SIGCOUNT["latin"][s] >= 3]
cors = []
for s in shared_vl:
    pv, _ = profiles("voynich", s); pl, _ = profiles("latin", s)
    cors.append(pearson(pv, pl))
# null: Voynich profile vs Latin profile of a different signature, same word count
by_count = collections.defaultdict(list)
for s in set(SIGCOUNT["latin"]):
    if SIGCOUNT["latin"][s] >= 3: by_count[s[0]].append(s)
rng7 = random.Random(99)
null_cors = []
for s in shared_vl:
    cands = [x for x in by_count[s[0]] if x != s]
    if not cands: continue
    pv, _ = profiles("voynich", s); pl, _ = profiles("latin", rng7.choice(cands))
    null_cors.append(pearson(pv, pl))
res["7d_profiles"] = {
    "n_shared_signatures_ge3_both": len(shared_vl),
    "mean_profile_correlation_matched": round(sum(cors) / len(cors), 4) if cors else None,
    "mean_profile_correlation_null_mismatched": round(sum(null_cors) / len(null_cors), 4) if null_cors else None,
    "per_signature": [{"sig": [s[0], list(s[1])], "r": round(r, 3)} for s, r in zip(shared_vl, cors)],
}
print("7d:", res["7d_profiles"]["n_shared_signatures_ge3_both"],
      res["7d_profiles"]["mean_profile_correlation_matched"],
      res["7d_profiles"]["mean_profile_correlation_null_mismatched"])

# ---- 7e cadence rhythm ----
def rhythm(name):
    lens = [[len(u) for u in lu] for lu in DATA[name][1]]
    trans = collections.Counter()
    for l in lens:
        for a, b in zip(l, l[1:]): trans[(a, b)] += 1
    tot = sum(trans.values())
    dist = {k: v / tot for k, v in trans.items()}
    ac = {}
    for lag in [1, 2, 3]:
        xs, ys = [], []
        for l in lens:
            for i in range(len(l) - lag):
                xs.append(l[i]); ys.append(l[i + lag])
        ac[f"lag{lag}"] = round(pearson(xs, ys), 4)
    return dist, ac
DIST, AC = {}, {}
for n in NAMES:
    DIST[n], AC[n] = rhythm(n)
def tv(a, b):
    keys = set(DIST[a]) | set(DIST[b])
    return round(0.5 * sum(abs(DIST[a].get(k, 0) - DIST[b].get(k, 0)) for k in keys), 4)
res["7e_rhythm"] = {
    "length_autocorrelation": AC,
    "transition_TV_distance": {
        "voynich_latin": tv("voynich", "latin"), "voynich_italian": tv("voynich", "italian"),
        "voynich_generated": tv("voynich", "generated"), "voynich_shuffled": tv("voynich", "shuffled"),
        "latin_italian": tv("latin", "italian"), "italian_generated": tv("italian", "generated")},
    "top_transitions": {n: [[list(k), round(v, 4)] for k, v in
                            sorted(DIST[n].items(), key=lambda kv: -kv[1])[:6]] for n in NAMES},
}
print("7e autocorr:", AC)
print("7e TV:", res["7e_rhythm"]["transition_TV_distance"])

json.dump(res, open(BASE / "results4" / "cross.json", "w"), indent=1)
print("wrote results4/cross.json")
