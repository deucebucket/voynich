#!/usr/bin/env python3
"""Round 2, step 4: report extras.
- per-cluster raw feature means for every corpus (what each behavioral class looks like)
- ground-truth function-word ranks in Latin / Italian / encrypted Latin
- top-15 overlap between Voynich and shuffled / generated shortlists
- Currier A/B: cluster sizes + centroid profiles for the separate A and B banks,
  and the shared-type profile cosine computed on STANDARDIZED profiles
  (the raw-space cosine in step 3 is scale-dominated and near 1 for any two
  positive vectors; the standardized version is the informative one).
"""
import json, collections, pathlib
import numpy as np
import importlib.util

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results2"
DATA = BASE / "data"
beh = json.load(open(OUT / "behavioral_results.json"))
FEATURES = beh["features"]
extras = {}

# cluster profiles (raw feature means per cluster)
extras["cluster_profiles"] = {}
for name, c in beh["corpora"].items():
    bank, labels = c["bank"], c["labels"]
    prof = {}
    for cl in sorted(set(labels.values())):
        members = [t for t, l in labels.items() if l == cl]
        prof[str(cl)] = {"n": len(members),
                         **{f: round(float(np.mean([bank[t][f] for t in members])), 3) for f in FEATURES}}
    extras["cluster_profiles"][name] = prof

# function-word ranks (recompute scores exactly as step 2)
FUNC_C = np.array([beh["function_word_profile"]["function_centroid_z"][f] for f in FEATURES])
CONT_C = np.array([beh["function_word_profile"]["content_centroid_z"][f] for f in FEATURES])
LATIN_FW = ["et", "in", "non", "est", "cum", "per", "ad", "de"]
ITALIAN_FW = ["e", "di", "che", "la", "il", "non", "per", "con"]
corpora = json.load(open(DATA / "corpora2.json"))
keymap = {}
for t_la, t_en in zip(corpora["latin"]["tokens"], corpora["encrypted_latin"]["tokens"]):
    keymap[t_la["w"]] = t_en["w"]
def scores_for(name):
    bank = beh["corpora"][name]["bank"]
    types = sorted(bank)
    X = np.array([[bank[t][f] for f in FEATURES] for t in types], dtype=float)
    mu, sd = X.mean(axis=0), X.std(axis=0); sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    s = np.linalg.norm(Z - CONT_C, axis=1) - np.linalg.norm(Z - FUNC_C, axis=1)
    return types, s
extras["function_word_ranks"] = {}
for name, fws in [("latin", LATIN_FW), ("italian", ITALIAN_FW),
                  ("encrypted_latin", [keymap[w] for w in LATIN_FW])]:
    types, s = scores_for(name)
    order = np.argsort(-s)
    rank = {types[i]: int(r) + 1 for r, i in enumerate(order)}
    extras["function_word_ranks"][name] = {w: rank.get(w) for w in fws}
    print(name, "FW ranks:", extras["function_word_ranks"][name])

# top-15 overlaps
tops = {n: [t for t, _ in beh["corpora"][n]["function_word_scoring"]["top15"]]
        for n in ["voynich", "shuffled", "generated", "latin", "italian"]}
extras["top15_overlap"] = {
    "voynich_vs_shuffled": sorted(set(tops["voynich"]) & set(tops["shuffled"])),
    "voynich_vs_generated": sorted(set(tops["voynich"]) & set(tops["generated"])),
}
print("voynich vs shuffled top15 overlap:", len(extras["top15_overlap"]["voynich_vs_shuffled"]))
print("voynich vs generated top15 overlap:", len(extras["top15_overlap"]["voynich_vs_generated"]))

# Currier A/B cluster detail + standardized cosine
src = open(pathlib.Path(__file__).resolve().parent / "11_behavioral.py").read()
defs = src.split("# ---------------- run all corpora ----------------")[0]
ns = {"__file__": str(pathlib.Path(__file__).resolve().parent / "11_behavioral.py")}
exec(defs, ns)
build_bank, zmat = ns["build_bank"], ns["zmat"]
voy = corpora["voynich"]["tokens"]
def breaks_of(toks):
    br, prev = [], None
    for i, t in enumerate(toks):
        if t["pg"] != prev:
            br.append(i); prev = t["pg"]
    return br
def kmeans(X, k=6, seed=42):
    rng = np.random.default_rng(seed); best = None
    for _r in range(8):
        centers = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d2 = np.min(((X[:, None, :] - np.array(centers)[None]) ** 2).sum(-1), axis=1)
            centers.append(X[rng.choice(len(X), p=d2 / d2.sum())] if d2.sum() > 0 else X[rng.integers(len(X))])
        C = np.array(centers, dtype=float)
        for _ in range(300):
            lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), axis=1)
            newC = np.array([X[lab == j].mean(axis=0) if (lab == j).any() else C[j] for j in range(k)])
            if np.allclose(newC, C):
                C = newC; break
            C = newC
        inertia = float(((X - C[lab]) ** 2).sum())
        if best is None or inertia < best[0]:
            best = (inertia, lab, C)
    return best[1], best[2]
A = [t for t in voy if t["cu"] == "A"]; B = [t for t in voy if t["cu"] == "B"]
bankA, bankB = build_bank(A, breaks_of(A)), build_bank(B, breaks_of(B))
detail = {}
ZA = ZB = None
for tag, bank in [("A", bankA), ("B", bankB)]:
    types = sorted(bank)
    X, _, _ = zmat(bank, types)
    lab, cen = kmeans(X)
    detail[tag] = {"sizes": {str(k): int(v) for k, v in sorted(collections.Counter(lab.tolist()).items())},
                   "centroids_z": {str(j): {f: round(float(cen[j][k]), 2) for k, f in enumerate(FEATURES)}
                                   for j in range(6)}}
    if tag == "A": ZA = (types, X)
    else: ZB = (types, X)
shared5 = sorted(set(bankA) & set(bankB))
ia = {t: i for i, t in enumerate(ZA[0])}; ib = {t: i for i, t in enumerate(ZB[0])}
cos = []
for w in shared5:
    a, b_ = ZA[1][ia[w]], ZB[1][ib[w]]
    if np.linalg.norm(a) and np.linalg.norm(b_):
        cos.append(float(a @ b_ / (np.linalg.norm(a) * np.linalg.norm(b_))))
detail["shared_ge5_z_cosine_mean"] = round(float(np.mean(cos)), 4)
detail["shared_ge5_z_cosine_median"] = round(float(np.median(cos)), 4)
extras["currier_cluster_detail"] = detail
print("A/B cluster detail:", json.dumps(detail, indent=1)[:1500])

with open(OUT / "extras.json", "w") as f:
    json.dump(extras, f, indent=1)
print("wrote results2/extras.json")
