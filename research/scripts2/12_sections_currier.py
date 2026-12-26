#!/usr/bin/env python3
"""Round 2, step 3: Voynich section map + Currier A/B behavioral separation.

Section map: cluster the 227 pages by word-type distribution (types >=5 tokens,
relative frequencies, L2-normalized rows), k-means k=8 (eight ZL section labels),
compare against the folio section labels: ARI, purity, per-section spread, outliers.
Note: in the ZL metadata the recipes folios are labeled 'stars'.

Currier A/B: (1) type overlap and A-loyalty distribution of shared types;
(2) behavioral banks built separately on A tokens and B tokens, clustered
independently — do the same class shapes (centroids) appear in both?
(3) for shared types, correlation between a type's A-profile and B-profile.
"""
import json, math, collections, pathlib
import numpy as np
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from importlib import import_module
b = import_module("11_behavioral") if False else None  # avoid re-running step 2

# reuse primitives without executing step 2's main body: copy the small helpers
def kmeans(X, k, seed=42):
    rng = np.random.default_rng(seed)
    best = None
    for restart in range(8):
        centers = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d2 = np.min(((X[:, None, :] - np.array(centers)[None]) ** 2).sum(-1), axis=1)
            tot = d2.sum()
            centers.append(X[rng.choice(len(X), p=d2 / tot)] if tot > 0 else X[rng.integers(len(X))])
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
    return best[1], best[2], best[0]

def adjusted_rand(a, b_):
    a, b_ = np.asarray(a), np.asarray(b_)
    n = len(a)
    cont = collections.Counter(zip(a.tolist(), b_.tolist()))
    ca = collections.Counter(a.tolist()); cb = collections.Counter(b_.tolist())
    comb = lambda x: x * (x - 1) / 2
    sij = sum(comb(v) for v in cont.values())
    sa = sum(comb(v) for v in ca.values()); sb = sum(comb(v) for v in cb.values())
    exp = sa * sb / comb(n) if comb(n) else 0.0
    return (sij - exp) / (0.5 * (sa + sb) - exp) if (0.5 * (sa + sb) - exp) else 1.0

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUT = BASE / "results2"
corpora = json.load(open(DATA / "corpora2.json"))
voy = corpora["voynich"]["tokens"]
beh = json.load(open(OUT / "behavioral_results.json"))
bank_types = sorted(beh["corpora"]["voynich"]["bank"])
tidx = {t: i for i, t in enumerate(bank_types)}

# ---------------- section map ----------------
pages = collections.OrderedDict()
for t in voy:
    pages.setdefault(t["pg"], {"section": t["se"], "counts": collections.Counter()})
    if t["w"] in tidx:
        pages[t["pg"]]["counts"][t["w"]] += 1
page_ids = list(pages)
X = np.zeros((len(page_ids), len(bank_types)))
for i, pg in enumerate(page_ids):
    c = pages[pg]["counts"]
    tot = sum(c.values())
    for w, n in c.items():
        X[i, tidx[w]] = n / tot if tot else 0
    nrm = np.linalg.norm(X[i])
    if nrm > 0:
        X[i] /= nrm
labels, centers, _ = kmeans(X, k=8)
true_secs = [pages[pg]["section"] for pg in page_ids]
sec_names = sorted(set(true_secs))
ari = float(adjusted_rand(labels, [sec_names.index(s) for s in true_secs]))
# purity: per cluster, majority section
cluster_majority = {}
purity_hits = 0
for cl in range(8):
    members = [true_secs[i] for i in range(len(page_ids)) if labels[i] == cl]
    if members:
        maj, cnt = collections.Counter(members).most_common(1)[0]
        cluster_majority[cl] = maj
        purity_hits += cnt
purity = purity_hits / len(page_ids)
per_section = {}
for s in sec_names:
    dist = collections.Counter(int(labels[i]) for i in range(len(page_ids)) if true_secs[i] == s)
    per_section[s] = {str(k): v for k, v in sorted(dist.items())}
outliers = []
for i, pg in enumerate(page_ids):
    cl = int(labels[i])
    if cluster_majority.get(cl) != true_secs[i]:
        outliers.append({"page": pg, "section": true_secs[i],
                         "cluster": cl, "cluster_majority_section": cluster_majority.get(cl)})
print(f"section map: ARI {ari:.4f}, purity {purity:.4f}, outliers {len(outliers)}/{len(page_ids)}")
print("cluster majority:", cluster_majority)
print("per-section spread:", per_section)

# ---------------- Currier A/B ----------------
A = [t for t in voy if t["cu"] == "A"]
B = [t for t in voy if t["cu"] == "B"]
cA, cB = collections.Counter(t["w"] for t in A), collections.Counter(t["w"] for t in B)
typesA, typesB = set(cA), set(cB)
shared = typesA & typesB
loyal = sum(1 for w in shared if cA[w] / (cA[w] + cB[w]) < 0.1 or cA[w] / (cA[w] + cB[w]) > 0.9)
mixed = sum(1 for w in shared if 0.4 <= cA[w] / (cA[w] + cB[w]) <= 0.6)
print(f"currier: A types {len(typesA)}, B types {len(typesB)}, shared {len(shared)}, "
      f"shared-loyal(<0.1 or >0.9) {loyal}, shared-mixed(0.4-0.6) {mixed}")

# separate banks for A and B (same feature code, re-implemented minimally via step-2 module import trick)
import importlib.util
spec = importlib.util.spec_from_file_location("beh", str(pathlib.Path(__file__).resolve().parent / "11_behavioral.py"))
# NOTE: importing 11_behavioral would re-run everything; instead exec only its defs
src = open(spec.origin).read()
defs = src.split("# ---------------- run all corpora ----------------")[0]
ns = {"__file__": str(pathlib.Path(__file__).resolve().parent / "11_behavioral.py")}
exec(defs, ns)
build_bank = ns["build_bank"]
zmat = ns["zmat"]; FEATURES = ns["FEATURES"]
brA = corpora["voynich"]["page_breaks"]
# page breaks restricted to A/B token streams: recompute breaks by page within each stream
def breaks_of(toks):
    br, prev = [], None
    for i, t in enumerate(toks):
        if t["pg"] != prev:
            br.append(i); prev = t["pg"]
    return br
bankA = build_bank(A, breaks_of(A))
bankB = build_bank(B, breaks_of(B))
typesAb, typesBb = sorted(bankA), sorted(bankB)
XA, _, _ = zmat(bankA, typesAb); XB, _, _ = zmat(bankB, typesBb)
labA, cenA, _ = kmeans(XA, k=6); labB, cenB, _ = kmeans(XB, k=6)
# greedy centroid matching A -> B
D = np.linalg.norm(cenA[:, None, :] - cenB[None, :, :], axis=2)
D2 = D.copy()
pairs = []
for _ in range(6):
    i, j = np.unravel_index(np.argmin(D2), (6, 6))
    pairs.append((int(i), int(j), round(float(D[i, j]), 3)))
    D2[i, :] = 1e9; D2[:, j] = 1e9
allpairs = [round(float(D[i, j]), 3) for i in range(6) for j in range(6) if i != j]
print("A/B centroid matched distances:", pairs, "| median off-match distance:", float(np.median(allpairs)))

# shared types: A-profile vs B-profile correlation
shared5 = sorted(w for w in set(bankA) & set(bankB))
FA = np.array([[bankA[w][f] for f in FEATURES] for w in shared5])
FB = np.array([[bankB[w][f] for f in FEATURES] for w in shared5])
per_feature_r = {}
for k, f in enumerate(FEATURES):
    if np.std(FA[:, k]) > 0 and np.std(FB[:, k]) > 0:
        per_feature_r[f] = round(float(np.corrcoef(FA[:, k], FB[:, k])[0, 1]), 3)
cos = []
for i in range(len(shared5)):
    a, b_ = FA[i], FB[i]
    if np.linalg.norm(a) and np.linalg.norm(b_):
        cos.append(float(a @ b_ / (np.linalg.norm(a) * np.linalg.norm(b_))))
print(f"shared types >=5 in both: {len(shared5)}, per-feature r: {per_feature_r}, mean raw-profile cosine {np.mean(cos):.3f}")

res = {
    "section_map": {"ARI": round(ari, 4), "purity": round(purity, 4),
                    "cluster_majority_section": {str(k): v for k, v in cluster_majority.items()},
                    "per_section_cluster_distribution": per_section,
                    "n_pages": len(page_ids), "outliers": outliers},
    "currier": {"A_tokens": len(A), "B_tokens": len(B),
                "A_types": len(typesA), "B_types": len(typesB), "shared_types": len(shared),
                "shared_loyal_frac_lt0.1_or_gt0.9": loyal, "shared_mixed_frac_0.4_0.6": mixed,
                "bank_types_A_ge5": len(typesAb), "bank_types_B_ge5": len(typesBb),
                "centroid_matched_pairs_A_B_dist": pairs,
                "median_offmatch_centroid_dist": round(float(np.median(allpairs)), 3),
                "shared_types_ge5_both": len(shared5),
                "per_feature_profile_corr": per_feature_r,
                "mean_profile_cosine_shared": round(float(np.mean(cos)), 4)},
}
with open(OUT / "sections_currier.json", "w") as f:
    json.dump(res, f, indent=1)
print("wrote results2/sections_currier.json")
