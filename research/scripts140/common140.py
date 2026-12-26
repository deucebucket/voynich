#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 140 shared utilities for #92 (Bench gallows compositionality, split gallows, -in/-iin PPMI)."""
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
RES = WT / "results140"
RES.mkdir(parents=True, exist_ok=True)

# Full atomic Voynich unit list including ALL FOUR bench gallows (fixing legacy cph/cfh split bug!)
VOY_MULTI_FULL = ("cth", "ckh", "cph", "cfh", "ch", "sh", "qo")
VOY_MULTI_LEGACY = ("cth", "ckh", "ch", "sh", "qo")


def tokenize_voy_word(w, multi=VOY_MULTI_FULL):
    """Greedy left-to-right tokenization preserving @nnn; codes and specified multi-char units."""
    out = []
    i, n = 0, len(w)
    while i < n:
        if w[i] == "@":
            j = w.find(";", i)
            if j != -1:
                out.append(w[i:j + 1])
                i = j + 1
                continue
        matched = False
        for m in multi:
            if w.startswith(m, i):
                out.append(m)
                i += len(m)
                matched = True
                break
        if not matched:
            out.append(w[i])
            i += 1
    return out


def jsd_bits(p_dict, q_dict, vocab=None):
    """Jensen-Shannon Divergence in bits between two count dicts (smoothed with +0.5 Jeffreys prior)."""
    if vocab is None:
        vocab = sorted(set(p_dict.keys()) | set(q_dict.keys()))
    p = np.array([p_dict.get(k, 0.0) + 0.5 for k in vocab], dtype=np.float64)
    q = np.array([q_dict.get(k, 0.0) + 0.5 for k in vocab], dtype=np.float64)
    p /= p.sum()
    q /= q.sum()
    m = 0.5 * (p + q)
    kl_pm = np.sum(p * np.log2(p / m))
    kl_qm = np.sum(q * np.log2(q / m))
    return float(0.5 * (kl_pm + kl_qm))


def jsd_vec_bits(p, q):
    p = np.asarray(p, dtype=np.float64)
    q = np.asarray(q, dtype=np.float64)
    p = p / p.sum()
    q = q / q.sum()
    m = 0.5 * (p + q)
    mask_p = p > 0
    mask_q = q > 0
    kl_pm = np.sum(p[mask_p] * np.log2(p[mask_p] / m[mask_p]))
    kl_qm = np.sum(q[mask_q] * np.log2(q[mask_q] / m[mask_q]))
    return float(0.5 * (kl_pm + kl_qm))


def collect_unit_lr_contexts(word_unit_lists, target_units=None):
    """Collect left-neighbour and right-neighbour count dicts (with <BOS>, <EOS>) for every unit."""
    L = collections.defaultdict(collections.Counter)
    R = collections.defaultdict(collections.Counter)
    pos = collections.defaultdict(lambda: [0, 0, 0])  # init, med, final
    for us in word_unit_lists:
        m = len(us)
        for i, u in enumerate(us):
            if target_units is not None and u not in target_units:
                continue
            lv = "<BOS>" if i == 0 else us[i - 1]
            rv = "<EOS>" if i == m - 1 else us[i + 1]
            L[u][lv] += 1
            R[u][rv] += 1
            if i == 0:
                pos[u][0] += 1
            elif i == m - 1:
                pos[u][2] += 1
            else:
                pos[u][1] += 1
    return L, R, pos


def collect_bigram_lr_contexts(word_unit_lists, bigrams):
    """Collect L(AB) and R(AB) for specified contiguous 2-unit pairs (A, B)."""
    bset = set(bigrams)
    L = collections.defaultdict(collections.Counter)
    R = collections.defaultdict(collections.Counter)
    pos = collections.defaultdict(lambda: [0, 0, 0])
    for us in word_unit_lists:
        m = len(us)
        for i in range(m - 1):
            pair = (us[i], us[i + 1])
            if pair in bset:
                key = pair[0] + pair[1]
                lv = "<BOS>" if i == 0 else us[i - 1]
                rv = "<EOS>" if i + 1 == m - 1 else us[i + 2]
                L[key][lv] += 1
                R[key][rv] += 1
                if i == 0:
                    pos[key][0] += 1
                elif i + 1 == m - 1:
                    pos[key][2] += 1
                else:
                    pos[key][1] += 1
    return L, R, pos


def build_ppmi_word_context(tokens, min_freq=10, top_ctx=600):
    """Build L2-normalized PPMI (left_word, right_word) context vectors for words with freq >= min_freq."""
    cnt = collections.Counter(tokens)
    vocab = [w for w, c in cnt.most_common() if c >= min_freq]
    v_idx = {w: i for i, w in enumerate(vocab)}
    ctx_words = [w for w, _ in cnt.most_common(top_ctx)]
    c_idx = {w: i for i, w in enumerate(ctx_words)}

    nv, nc = len(vocab), len(ctx_words)
    # 2*nc columns: [0..nc-1] = left neighbor, [nc..2*nc-1] = right neighbor
    M = np.zeros((nv, 2 * nc), dtype=np.float64)
    n = len(tokens)
    for i, w in enumerate(tokens):
        iw = v_idx.get(w)
        if iw is None:
            continue
        if i > 0:
            il = c_idx.get(tokens[i - 1])
            if il is not None:
                M[iw, il] += 1.0
        if i + 1 < n:
            ir = c_idx.get(tokens[i + 1])
            if ir is not None:
                M[iw, nc + ir] += 1.0

    # Compute PPMI
    tot = M.sum() + 1e-12
    row_s = M.sum(axis=1, keepdims=True) + 1e-12
    col_s = M.sum(axis=0, keepdims=True) + 1e-12
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log2((M * tot) / (row_s * col_s))
    ppmi = np.where((M > 0) & (pmi > 0), pmi, 0.0)
    norms = np.linalg.norm(ppmi, axis=1, keepdims=True) + 1e-12
    ppmi_n = ppmi / norms
    return v_idx, cnt, ppmi_n


def freq_matched_pair_null(pairs, v_idx, cnt, ppmi_n, n_perm=3000, seed=14001):
    """Compare mean PPMI cosine of `pairs` against frequency-matched unrelated word pairs."""
    rng = np.random.default_rng(seed)
    valid = [(a, b) for a, b in pairs if a in v_idx and b in v_idx]
    obs_cos = [float(ppmi_n[v_idx[a]] @ ppmi_n[v_idx[b]]) for a, b in valid]
    obs_mean = float(np.mean(obs_cos)) if obs_cos else 0.0

    # Group vocab into log-frequency buckets for tight frequency matching
    by_bucket = collections.defaultdict(list)
    for w, idx in v_idx.items():
        b = int(math.floor(math.log2(max(1, cnt[w]))))
        by_bucket[b].append(idx)

    # For each valid pair (a, b), sample random pairs from exact matching buckets (excluding identical words)
    pair_buckets = [(int(math.floor(math.log2(max(1, cnt[a])))), int(math.floor(math.log2(max(1, cnt[b]))))) for a, b in valid]
    all_idxs = list(v_idx.values())
    null_means = np.empty(n_perm)
    for t in range(n_perm):
        s = 0.0
        for ba, bb in pair_buckets:
            pa = by_bucket[ba] if len(by_bucket[ba]) >= 4 else all_idxs
            pb = by_bucket[bb] if len(by_bucket[bb]) >= 4 else all_idxs
            ia = pa[int(rng.integers(0, len(pa)))]
            ib = pb[int(rng.integers(0, len(pb)))]
            while ib == ia:
                ib = pb[int(rng.integers(0, len(pb)))]
            s += float(ppmi_n[ia] @ ppmi_n[ib])
        null_means[t] = s / max(1, len(valid))

    mu, sd = float(null_means.mean()), float(null_means.std())
    p = float((1 + np.sum(null_means >= obs_mean - 1e-12)) / (n_perm + 1))
    return {
        "n_pairs": len(valid),
        "per_pair": [{"a": a, "b": b, "freq_a": int(cnt[a]), "freq_b": int(cnt[b]), "ppmi_cos": round(c, 4)} for (a, b), c in zip(valid, obs_cos)],
        "obs_mean": round(obs_mean, 4),
        "null_mean": round(mu, 4),
        "null_sd": round(sd, 4),
        "z": round((obs_mean - mu) / (sd + 1e-12), 2),
        "p_ge": round(p, 5),
    }


def holm_pvals(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        out[i] = min(1.0, max(prev, pvals[i] * (m - rank)))
        prev = out[i]
    return out
