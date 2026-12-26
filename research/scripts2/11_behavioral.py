#!/usr/bin/env python3
"""Round 2, step 2: the behavioral pass.

Identical code path for all six corpora. A word type's bank entry is purely
behavioral (no meanings, no letter weights):
  log_freq        log10 token count
  topic_loyalty   1 - H/Hmax of the type's distribution over 8 contiguous chunks
  line_init       fraction of tokens that are line-initial
  line_final      fraction of tokens that are line-final
  para_init       fraction of tokens that are paragraph-initial
  left_div        distinct left neighbors / left-neighbor observations
  right_div       distinct right neighbors / right-neighbor observations
  ed1_family      number of other types at edit distance exactly 1 (unit level)
Clustering: deterministic k-means (k-means++ with fixed seed, best of 8 restarts).
Stability: split-half — features rebuilt independently per half, ARI + co-assignment.
Function-word scoring: centroids from KNOWN function words in the Latin and Italian
controls (ground truth exists only there and, via the key, in encrypted Latin).
"""
import json, math, random, collections, pathlib
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
OUT = BASE / "results2"
OUT.mkdir(exist_ok=True)
SEED = 42
K = 6
MINTOK = 5
FEATURES = ["log_freq", "topic_loyalty", "line_init", "line_final",
            "para_init", "left_div", "right_div", "ed1_family"]

corpora = json.load(open(DATA / "corpora2.json"))

# ---------------- edit distance 1 families ----------------
def ed1_families(types_units):
    """types_units: dict type -> unit tuple. Returns dict type -> family size.
    Candidates from shared deletion variants, verified with capped edit distance."""
    from collections import defaultdict
    by_variant = defaultdict(set)
    for t, u in types_units.items():
        by_variant[u].add(t)  # the type itself as a key catches insertion/deletion pairs
        for i in range(len(u)):
            by_variant[u[:i] + u[i + 1:]].add(t)
    cand = defaultdict(set)
    for key, ts in by_variant.items():
        if len(ts) > 400:  # degenerate variant (e.g. empty); skip, verified pairs still found via other keys
            continue
        for a in ts:
            cand[a] |= ts
    def ed1(a, b):
        if abs(len(a) - len(b)) > 1:
            return False
        if len(a) == len(b):
            return sum(1 for x, y in zip(a, b) if x != y) == 1
        if len(a) > len(b):
            a, b = b, a
        # len(b) == len(a)+1: one deletion from b gives a
        i = j = 0; skipped = False
        while i < len(a) and j < len(b):
            if a[i] == b[j]:
                i += 1; j += 1
            elif not skipped:
                skipped = True; j += 1
            else:
                return False
        return True
    fam = {}
    for t, u in types_units.items():
        fam[t] = sum(1 for o in cand.get(t, ()) if o != t and ed1(u, types_units[o]))
    return fam

# ---------------- feature bank ----------------
def build_bank(tokens, page_breaks):
    n = len(tokens)
    counts = collections.Counter(t["w"] for t in tokens)
    types_units = {}
    for t in tokens:
        types_units.setdefault(t["w"], tuple(t["u"]))
    fam = ed1_families(types_units)
    breaks = set(page_breaks)
    chunk_of = [(i * 8) // n for i in range(n)]
    chunk_counts = collections.defaultdict(collections.Counter)
    li = collections.Counter(); lf = collections.Counter(); pi = collections.Counter()
    left_obs = collections.Counter(); right_obs = collections.Counter()
    left_set = collections.defaultdict(set); right_set = collections.defaultdict(set)
    for i, t in enumerate(tokens):
        w = t["w"]
        chunk_counts[w][chunk_of[i]] += 1
        if t["li"]: li[w] += 1
        if t["lf"]: lf[w] += 1
        if t["pi"]: pi[w] += 1
        if i > 0 and i not in breaks:
            left_obs[w] += 1; left_set[w].add(tokens[i - 1]["w"])
        if i < n - 1 and (i + 1) not in breaks:
            right_obs[w] += 1; right_set[w].add(tokens[i + 1]["w"])
    bank = {}
    log8 = math.log2(8)
    for w, c in counts.items():
        if c < MINTOK:
            continue
        dist = [chunk_counts[w].get(k, 0) / c for k in range(8)]
        H = -sum(p * math.log2(p) for p in dist if p > 0)
        bank[w] = {
            "log_freq": math.log10(c),
            "topic_loyalty": 1.0 - H / log8,
            "line_init": li[w] / c,
            "line_final": lf[w] / c,
            "para_init": pi[w] / c,
            "left_div": len(left_set[w]) / left_obs[w] if left_obs[w] else 0.0,
            "right_div": len(right_set[w]) / right_obs[w] if right_obs[w] else 0.0,
            "ed1_family": float(fam[w]),
            "count": c,
        }
    return bank

def zmat(bank, types):
    X = np.array([[bank[t][f] for f in FEATURES] for t in types], dtype=float)
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd == 0] = 1.0
    return (X - mu) / sd, mu, sd

# ---------------- deterministic k-means ----------------
def kmeans(X, k=K, seed=SEED):
    rng = np.random.default_rng(seed)
    best = None
    for restart in range(8):
        # k-means++ init
        centers = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d2 = np.min(((X[:, None, :] - np.array(centers)[None]) ** 2).sum(-1), axis=1)
            tot = d2.sum()
            if tot == 0:
                centers.append(X[rng.integers(len(X))])
            else:
                centers.append(X[rng.choice(len(X), p=d2 / tot)])
        C = np.array(centers, dtype=float)
        for _ in range(300):
            lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), axis=1)
            newC = np.array([X[lab == j].mean(axis=0) if (lab == j).any() else C[j]
                             for j in range(k)])
            if np.allclose(newC, C):
                C = newC; break
            C = newC
        inertia = float(((X - C[lab]) ** 2).sum())
        if best is None or inertia < best[0]:
            best = (inertia, lab, C)
    return best[1], best[2], best[0]

def adjusted_rand(a, b):
    a, b = np.asarray(a), np.asarray(b)
    n = len(a)
    cont = collections.Counter(zip(a.tolist(), b.tolist()))
    ca = collections.Counter(a.tolist()); cb = collections.Counter(b.tolist())
    comb = lambda x: x * (x - 1) / 2
    sij = sum(comb(v) for v in cont.values())
    sa = sum(comb(v) for v in ca.values()); sb = sum(comb(v) for v in cb.values())
    expected = sa * sb / comb(n) if comb(n) else 0.0
    return (sij - expected) / (0.5 * (sa + sb) - expected) if (0.5 * (sa + sb) - expected) else 1.0

def coassignment(a, b, seed=SEED):
    rng = random.Random(seed)
    idx = list(range(len(a)))
    pairs = [(i, j) for i in idx for j in idx if i < j]
    if len(pairs) > 200000:
        pairs = rng.sample(pairs, 200000)
    agree = sum(1 for i, j in pairs if (a[i] == a[j]) == (b[i] == b[j]))
    return agree / len(pairs)

def split_half(tokens, page_breaks):
    # cut at the line boundary nearest the token midpoint
    mid, cut = len(tokens) // 2, None
    for i in range(mid, len(tokens)):
        if tokens[i]["li"]:
            cut = i; break
    h1, h2 = tokens[:cut], tokens[cut:]
    b1 = build_bank(h1, [b for b in page_breaks if b < cut])
    b2 = build_bank(h2, [b - cut for b in page_breaks if b >= cut])
    shared = sorted(set(b1) & set(b2))
    X1, _, _ = zmat(b1, shared); X2, _, _ = zmat(b2, shared)
    l1, _, _ = kmeans(X1); l2, _, _ = kmeans(X2)
    return {"n_shared": len(shared), "ARI": round(float(adjusted_rand(l1, l2)), 4),
            "coassignment": round(float(coassignment(l1, l2)), 4)}

# ---------------- run all corpora ----------------
results = {"K": K, "min_tokens": MINTOK, "features": FEATURES, "corpora": {}}
banks = {}
for name, corp in corpora.items():
    toks, br = corp["tokens"], corp["page_breaks"]
    bank = build_bank(toks, br)
    banks[name] = bank
    types = sorted(bank)
    X, mu, sd = zmat(bank, types)
    labels, centers, inertia = kmeans(X)
    sizes = collections.Counter(labels.tolist())
    sh = split_half(toks, br)
    nd = np.array([(bank[t]["left_div"] + bank[t]["right_div"]) / 2 for t in types])
    results["corpora"][name] = {
        "n_tokens": len(toks), "n_types_ge5": len(types),
        "cluster_sizes": {str(k): int(v) for k, v in sorted(sizes.items())},
        "split_half": sh,
        "neighbor_div_median": round(float(np.median(nd)), 4),
        "neighbor_div_iqr": [round(float(np.percentile(nd, 25)), 4),
                             round(float(np.percentile(nd, 75)), 4)],
        "bank": {t: {f: round(bank[t][f], 4) for f in FEATURES + ["count"]} for t in types},
        "labels": {t: int(l) for t, l in zip(types, labels)},
    }
    print(f"{name}: types>=5 {len(types)}, split-half {sh}")

# sanity: encrypted latin bank must equal latin bank (bijective relabeling invariance)
la, en = banks["latin"], banks["encrypted_latin"]
keymap = {}
for t_la, t_en in zip(corpora["latin"]["tokens"], corpora["encrypted_latin"]["tokens"]):
    keymap[t_la["w"]] = t_en["w"]
maxdiff = 0.0
for t, b in la.items():
    eb = en[keymap[t]]
    for f in FEATURES:
        maxdiff = max(maxdiff, abs(b[f] - eb[f]))
results["sanity_encrypted_equals_latin_max_feature_diff"] = maxdiff
print(f"sanity: encrypted vs latin max feature diff = {maxdiff}")

# ---------------- function-word profiles ----------------
LATIN_FW = ["et", "in", "non", "est", "cum", "per", "ad", "de"]
ITALIAN_FW = ["e", "di", "che", "la", "il", "non", "per", "con"]
def centroid(bank, words):
    types = sorted(bank)
    X, mu, sd = zmat(bank, types)
    idx = {t: i for i, t in enumerate(types)}
    fw = [w for w in words if w in idx]
    fw_idx = [idx[w] for w in fw]
    mask = np.ones(len(types), dtype=bool); mask[fw_idx] = False
    return X[fw_idx].mean(axis=0), X[mask].mean(axis=0), fw, X, types

lat_fc, lat_cc, lat_fw_found, lat_X, lat_types = centroid(banks["latin"], LATIN_FW)
ita_fc, ita_cc, ita_fw_found, ita_X, ita_types = centroid(banks["italian"], ITALIAN_FW)
FUNC_C = (lat_fc + ita_fc) / 2
CONT_C = (lat_cc + ita_cc) / 2
results["function_words_found"] = {"latin": lat_fw_found, "italian": ita_fw_found}
print("function words found:", lat_fw_found, ita_fw_found)

def auc(scores, positive_mask):
    s = np.asarray(scores); pos = s[positive_mask]; neg = s[~positive_mask]
    wins = sum((p > neg).sum() + 0.5 * (p == neg).sum() for p in pos)
    return float(wins / (len(pos) * len(neg)))

fw_report = {}
for name, bank in banks.items():
    types = sorted(bank)
    X, mu, sd = zmat(bank, types)
    d_f = np.linalg.norm(X - FUNC_C, axis=1)
    d_c = np.linalg.norm(X - CONT_C, axis=1)
    score = d_c - d_f  # positive = closer to function-word profile
    order = np.argsort(-score)
    top15 = [(types[i], round(float(score[i]), 3)) for i in order[:15]]
    labels = results["corpora"][name]["labels"]
    top_clusters = collections.Counter(labels[t] for t, _ in top15)
    entry = {"top15": top15,
             "score_gap_top15_minus_median": round(float(np.mean(score[order[:15]]) - np.median(score)), 3),
             "top15_single_cluster_max_share": round(max(top_clusters.values()) / 15, 3),
             "top15_clusters": {str(k): int(v) for k, v in top_clusters.items()}}
    if name == "latin":
        mask = np.array([t in LATIN_FW for t in types])
        entry["ground_truth_AUC"] = round(auc(score, mask), 4)
        entry["ground_truth_mean_percentile"] = round(float(np.mean(
            [np.mean(score < score[i]) for i in np.where(mask)[0]])), 4)
    if name == "italian":
        mask = np.array([t in ITALIAN_FW for t in types])
        entry["ground_truth_AUC"] = round(auc(score, mask), 4)
        entry["ground_truth_mean_percentile"] = round(float(np.mean(
            [np.mean(score < score[i]) for i in np.where(mask)[0]])), 4)
    if name == "encrypted_latin":
        enc_fw = [keymap[w] for w in LATIN_FW]
        mask = np.array([t in enc_fw for t in types])
        entry["ground_truth_AUC"] = round(auc(score, mask), 4)
        entry["ground_truth_mean_percentile"] = round(float(np.mean(
            [np.mean(score < score[i]) for i in np.where(mask)[0]])), 4)
    fw_report[name] = entry
    results["corpora"][name]["function_word_scoring"] = entry
results["function_word_profile"] = {
    "features": FEATURES,
    "function_centroid_z": {f: round(float(v), 3) for f, v in zip(FEATURES, FUNC_C)},
    "content_centroid_z": {f: round(float(v), 3) for f, v in zip(FEATURES, CONT_C)},
}

with open(OUT / "behavioral_results.json", "w") as f:
    json.dump(results, f, indent=1)
print("wrote results2/behavioral_results.json")
