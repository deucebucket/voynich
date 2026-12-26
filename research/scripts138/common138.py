#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 138 shared utilities for #170 ("Where are the numbers?")."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import json
import math
import pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results138"
RES.mkdir(parents=True, exist_ok=True)


def load_eva_records():
    recs = []
    with open(WT / "data" / "eva_words.jsonl") as fh:
        for line in fh:
            recs.append(json.loads(line))
    return recs


def detect_numeral_slot_cluster(tokens, k=6, min_freq=15, max_vocab=250, top_r=500, max_intra_ratio=0.50):
    """Find the tightest k-word right-context substitutable cluster (closed-class quantity slot):
      - Build TF-IDF right-neighbour matrix for top `max_vocab` words with freq >= `min_freq`
      - For each candidate seed word, greedily grow a k-word cluster maximizing mean pairwise right-context
        cosine while keeping intra-cluster bigram ratio <= `max_intra_ratio`
      - Score cluster by: mean_cos_R * mean_top10_R (high right-context overlap AND narrow right-context slot)
    Returns dict with best_score, cluster words, mean_cos, mean_top10, intra_ratio, counts.
    """
    n = len(tokens)
    cnt = collections.Counter(tokens)
    cand = [w for w, c in cnt.most_common(max_vocab) if c >= min_freq]
    if len(cand) < k:
        return {"score": 0.0, "cluster": [], "mean_cos": 0.0, "mean_top10": 0.0, "intra_ratio": 1.0}
    c_idx = {w: i for i, w in enumerate(cand)}
    r_vocab = [w for w, _ in cnt.most_common(top_r)]
    r_idx = {w: i for i, w in enumerate(r_vocab)}

    nc, nr = len(cand), len(r_vocab)
    R = np.zeros((nc, nr), dtype=np.float64)
    bigrams_cc = np.zeros((nc, nc), dtype=np.float64)
    tot_out = np.zeros(nc, dtype=np.float64)

    for i in range(n - 1):
        a, b = tokens[i], tokens[i + 1]
        ia = c_idx.get(a)
        if ia is not None:
            tot_out[ia] += 1.0
            ib = r_idx.get(b)
            if ib is not None:
                R[ia, ib] += 1.0
            ic = c_idx.get(b)
            if ic is not None:
                bigrams_cc[ia, ic] += 1.0

    # Top-10 right-neighbour concentration per candidate word
    top10_share = np.zeros(nc, dtype=np.float64)
    for i in range(nc):
        if tot_out[i] > 0:
            row = R[i]
            t10 = np.partition(row, -10)[-10:].sum() if nr >= 10 else row.sum()
            top10_share[i] = t10 / tot_out[i]

    # TF-IDF weighted cosine similarity matrix over right-neighbours
    df = (R > 0).sum(axis=0)
    idf = np.log((nc + 1.0) / (df + 1.0)) + 1.0
    W = np.log1p(R) * idf[None, :]
    norms = np.linalg.norm(W, axis=1, keepdims=True) + 1e-12
    Wn = W / norms
    C = Wn @ Wn.T
    np.fill_diagonal(C, 0.0)

    # Expected intra-cluster bigram rate under independence
    probs = np.array([cnt[w] / max(1, n) for w in cand], dtype=np.float64)

    def intra_ratio(idxs):
        obs = bigrams_cc[np.ix_(idxs, idxs)].sum()
        p_sum = probs[idxs].sum()
        exp = (n - 1) * (p_sum * p_sum)
        return float(obs / max(1e-6, exp))

    best = {"score": -1.0, "cluster": [], "mean_cos": 0.0, "mean_top10": 0.0, "intra_ratio": 1.0, "counts": []}
    # Try every seed in top candidates
    for seed in range(nc):
        cl = [seed]
        for _ in range(k - 1):
            # Score every remaining candidate by mean cosine to current cluster
            mean_to_cl = C[cl].mean(axis=0)
            mean_to_cl[cl] = -1.0
            # Pick best candidate that doesn't violate intra-cluster bigram cap
            order = np.argsort(-mean_to_cl)
            picked = None
            for nxt in order[:15]:
                nxt = int(nxt)
                if mean_to_cl[nxt] <= 0:
                    break
                if intra_ratio(cl + [nxt]) <= max_intra_ratio:
                    picked = nxt
                    break
            if picked is None:
                break
            cl.append(picked)
        if len(cl) == k:
            sub = C[np.ix_(cl, cl)]
            m_cos = float(sub.sum() / (k * (k - 1)))
            m_t10 = float(top10_share[cl].mean())
            sc = m_cos * m_t10
            if sc > best["score"]:
                best = {
                    "score": round(sc, 5),
                    "cluster": [cand[i] for i in cl],
                    "mean_cos": round(m_cos, 4),
                    "mean_top10": round(m_t10, 4),
                    "intra_ratio": round(intra_ratio(cl), 4),
                    "counts": [int(cnt[cand[i]]) for i in cl],
                }
    return best


def norm_levenshtein(a, b):
    la, lb = len(a), len(b)
    if la == 0 and lb == 0:
        return 0.0
    prev = list(range(lb + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * lb
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    return prev[-1] / max(la, lb)


def wheel_sequence_metrics(wheels):
    """Given list of circular label sequences (one per zodiac folio), compute:
      - adj_edit: mean normalized Levenshtein distance of circularly adjacent labels (LOWER = smoother!)
      - lag10_suf: mean 2-char suffix match rate at circular lag 10 (HIGHER = decade periodicity!)
      - lag5_suf: mean 2-char suffix match rate at circular lag 5
    """
    adj_vals = []
    l10_vals = []
    l5_vals = []
    for seq in wheels:
        m = len(seq)
        if m < 6:
            continue
        for i in range(m):
            adj_vals.append(norm_levenshtein(seq[i], seq[(i + 1) % m]))
            if m >= 15:
                l10_vals.append(1.0 if seq[i][-2:] == seq[(i + 10) % m][-2:] else 0.0)
                l5_vals.append(1.0 if seq[i][-2:] == seq[(i + 5) % m][-2:] else 0.0)
    return {
        "adj_edit": float(np.mean(adj_vals)) if adj_vals else 1.0,
        "lag10_suf": float(np.mean(l10_vals)) if l10_vals else 0.0,
        "lag5_suf": float(np.mean(l5_vals)) if l5_vals else 0.0,
    }


def lcs_length(a, b):
    dp = [0] * (len(b) + 1)
    for x in a:
        prev = 0
        for j, y in enumerate(b, 1):
            cur = dp[j]
            if x == y:
                dp[j] = prev + 1
            elif dp[j - 1] > cur:
                dp[j] = dp[j - 1]
            prev = cur
    return dp[-1]


def mutual_info_pairs(seq_list, lag=1):
    """Discrete MI(x_t, x_{t+lag}) in bits pooled over a list of sequences (e.g. quires)."""
    cnt_xy = collections.Counter()
    cnt_x = collections.Counter()
    cnt_y = collections.Counter()
    tot = 0
    for s in seq_list:
        for i in range(len(s) - lag):
            x, y = s[i], s[i + lag]
            cnt_xy[(x, y)] += 1
            cnt_x[x] += 1
            cnt_y[y] += 1
            tot += 1
    if tot == 0:
        return 0.0
    mi = 0.0
    for (x, y), c in cnt_xy.items():
        pxy = c / tot
        mi += pxy * math.log2(pxy / ((cnt_x[x] / tot) * (cnt_y[y] / tot)))
    return float(mi)


def holm_pvals(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        out[i] = min(1.0, max(prev, pvals[i] * (m - rank)))
        prev = out[i]
    return out
