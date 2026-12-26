#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 136 shared utilities for f57v as a key (#182):
  - Arm 1: Alphabet-order circular shape alignment (D_reg from Round 130 + banded order-preserving DP)
  - Arm 2: Order-only frequency-profile circular alignment vs historical languages
  - Arm 3: Cross-ring volvelle order, margin-column order carryover, main-text transitions
  - Arm 4: Matching wheels across all Voynich circular diagrams
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import importlib.util
import json
import math
import pathlib
import sys
import numpy as np
from scipy.stats import spearmanr

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
MAIN_REPO = main_root()
RES = WT / "results136"
RES.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(WT / "scripts130"))
import common130 as C130  # noqa: E402

SEQ18 = ["o", "l", "d", "r", "v", "x", "k", "m", "f", "@169", "v", "t", "r", "@170", "@171", "y", "c", "@172"]
# Normalize ZL tokens on f57v / margins to canonical symbol names
def norm_sym(w):
    if w == "@169;v":
        return ["@169", "v"]
    if w == "I":
        return ["c"]
    if w.startswith("@") and w.endswith(";"):
        return [w[:-1]]
    return [w]


def expand_tokens(words):
    out = []
    for w in words:
        out.extend(norm_sym(w))
    return out


def load_ordered_alphabets():
    """Load ordered historical scripts (name -> list of (ch, mask)) from Round-45 letter_pool + null_pool."""
    sys.path.insert(0, str(WT / "scripts45"))
    sys.path.insert(0, str(WT / "tools"))
    sp = importlib.util.spec_from_file_location("t451_136", WT / "scripts45" / "451_shape_test.py")
    T = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(T)

    alphs = {}
    # Latin & Greek (NotoSans-Regular) from letter_pool
    lp = T.S.letter_pool()
    lat_u, lat_l, grk_u, grk_l = [], [], [], []
    for p in lp:
        if "NotoSans-Regular" not in str(p["font"]):
            continue
        ch = p["ch"]
        if "A" <= ch <= "Z":
            lat_u.append((ch, p["shape"].mask))
        elif "a" <= ch <= "z":
            lat_l.append((ch, p["shape"].mask))
        elif "\u0391" <= ch <= "\u03a9":
            grk_u.append((ch, p["shape"].mask))
        elif "\u03b1" <= ch <= "\u03c9":
            grk_l.append((ch, p["shape"].mask))
    alphs["latin_upper"] = lat_u
    alphs["latin_lower"] = lat_l
    alphs["greek_upper"] = grk_u
    alphs["greek_lower"] = grk_l

    # All historical scripts from null_pool
    by_sc = collections.defaultdict(list)
    for p in T.null_pool():
        by_sc[p["script"]].append((p["ch"], p["shape"].mask))
    for sc, items in sorted(by_sc.items()):
        if len(items) >= 12:
            alphs[sc] = items

    # Traditional Arabic abjad order (22+ classical letters)
    if "arabic" in alphs:
        amap = {ch: mk for ch, mk in alphs["arabic"]}
        abjad_chars = list("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ")
        abjad = [(c, amap[c]) for c in abjad_chars if c in amap]
        if len(abjad) >= 18:
            alphs["arabic_abjad"] = abjad

    return alphs


def load_f57v_ring3_masks():
    """Load the 18 canonical f57v Ring-3 masks from Font v3 / v2 SVGs (and crops.npz for repeat-1)."""
    ph, _ = C130._load_helper_modules()
    v3_dir = WT / "results95" / "font_v3" / "glyphs" / "VoynichWorkshop"
    v2_dir = WT / "results30" / "v2" / "glyphs"
    masks = []
    for sym in SEQ18:
        fn = (sym.replace("@", "at") if sym.startswith("@") else sym) + ".svg"
        p = v3_dir / fn
        if not p.exists():
            p = v2_dir / fn
        masks.append(ph.T.svg_mask(p, 400))
    return masks


def dist_matrix_d_reg(reps_a, reps_b):
    """Exact pairwise D_reg matrix (len(a) x len(b))."""
    na, nb = len(reps_a), len(reps_b)
    M = np.empty((na, nb), dtype=np.float64)
    for i in range(na):
        for j in range(nb):
            M[i, j] = C130.d_reg_pair(reps_a[i], reps_b[j])
    return M


def best_circular_align_score(M, sigma=0.18):
    """Vectorized order-preserving circular alignment of nr ring symbols into na alphabet letters.
    Evaluates all nr rotations x 2 directions (fwd/rev) for:
      1) Primary (best_sim_dp, higher=better): Monotonic cognate-similarity subsequence DP on
         S_ij = exp(-(D_reg / sigma)^2), allowing non-cognate skips in both ring and alphabet.
      2) Secondary (best_contig, lower=better): Contiguous circular window mean D_reg.
    Returns (best_contig, best_rot, best_dir, best_sim_dp).
    """
    nr, na = M.shape
    S = np.exp(-((M / sigma) ** 2))
    best_sim = -1.0
    best_contig = float("inf")
    best_meta = (0, "fwd")

    if na >= nr:
        starts = np.arange(na)[:, None]
        offsets = np.arange(nr)[None, :]
        col_grid = (starts + offsets) % na
        row_idx = np.arange(nr)[None, :]
    else:
        idx_c = np.arange(na)

    for direction, M_dir, S_dir in (("fwd", M, S), ("rev", M[::-1], S[::-1])):
        for rot in range(nr):
            Mr = np.roll(M_dir, -rot, axis=0)
            Sr = np.roll(S_dir, -rot, axis=0)
            # Secondary: contiguous window mean distance
            if na >= nr:
                v_c = float(Mr[row_idx, col_grid].mean(axis=1).min())
            else:
                v_c = float(Mr[idx_c, idx_c].mean())
            if v_c < best_contig:
                best_contig = v_c
            # Primary: monotonic cognate-similarity subsequence DP (skips allowed in both!)
            dp = np.zeros((nr + 1, na + 1), dtype=np.float64)
            for i in range(1, nr + 1):
                prev_best = np.maximum.accumulate(dp[i - 1, :-1])
                dp[i, 1:] = np.maximum(dp[i - 1, 1:], prev_best + Sr[i - 1, :])
            v_sim = float(dp[nr].max())
            if v_sim > best_sim:
                best_sim = v_sim
                best_meta = (rot, direction)
    return best_contig, best_meta[0], best_meta[1], best_sim


def max_circ_freq_corr(vec18, ref_vec):
    """Max Pearson correlation of sqrt(frequency) across all rotations x 2 directions of vec18
    against linear contiguous windows of ref_vec (no wraparound across z->a)."""
    a = np.sqrt(np.maximum(0.0, np.asarray(vec18, dtype=np.float64)))
    b = np.sqrt(np.maximum(0.0, np.asarray(ref_vec, dtype=np.float64)))
    nr, na = len(a), len(b)
    if na < nr:
        # Wrap only if ref shorter than 18
        wins = np.array([[b[(s + j) % na] for j in range(nr)] for s in range(na)])
    else:
        wins = np.array([b[s:s + nr] for s in range(na - nr + 1)])
    # Standardize windows once: (W, nr)
    wc = wins - wins.mean(axis=1, keepdims=True)
    wn = np.linalg.norm(wc, axis=1) + 1e-12
    wu = wc / wn[:, None]

    # Build all 2*nr rotated/reversed query vectors at once: (2*nr, nr)
    qs = []
    for v in (a, a[::-1]):
        for r in range(nr):
            qs.append(np.roll(v, -r))
    Q = np.array(qs)
    qc = Q - Q.mean(axis=1, keepdims=True)
    qn = np.linalg.norm(qc, axis=1) + 1e-12
    qu = qc / qn[:, None]
    # Exact dot-product matrix (2*nr, W)
    return float((qu @ wu.T).max())


def circular_order_metrics(ring_seq, target_seq):
    """Measure order preservation of target_seq relative to circular ring_seq (length m):
      1) adj_dir: count of adjacent pairs (target[i], target[i+1]) that are forward-adjacent in ring_seq
      2) adj_undir: count of adjacent pairs in target_seq that are forward OR backward adjacent in ring_seq
      3) lcs_circ: max LCS length between target_seq and ANY circular rotation (fwd or rev) of ring_seq
    """
    m = len(ring_seq)
    fwd_edges = {(ring_seq[i], ring_seq[(i + 1) % m]) for i in range(m)}
    rev_edges = {(ring_seq[(i + 1) % m], ring_seq[i]) for i in range(m)}
    both_edges = fwd_edges | rev_edges

    adj_dir = sum(1 for i in range(len(target_seq) - 1) if (target_seq[i], target_seq[i + 1]) in fwd_edges)
    adj_undir = sum(1 for i in range(len(target_seq) - 1) if (target_seq[i], target_seq[i + 1]) in both_edges)

    # Filter target_seq to symbols present in ring_seq for exact fast LCS
    rset = set(ring_seq)
    filt = [s for s in target_seq if s in rset]
    n = len(filt)
    if n == 0:
        return {"adj_dir": 0, "adj_undir": 0, "lcs_circ": 0, "n_shared_toks": 0}

    def lcs_len(a, b):
        # Standard O(len(a)*len(b)) DP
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

    best_lcs = 0
    for base in (ring_seq, list(reversed(ring_seq))):
        for rot in range(m):
            rot_seq = base[rot:] + base[:rot]
            val = lcs_len(rot_seq, filt)
            if val > best_lcs:
                best_lcs = val
    return {"adj_dir": adj_dir, "adj_undir": adj_undir, "lcs_circ": best_lcs, "n_shared_toks": n}


def perm_test_circular_order(ring_seq, target_seq, n_perm=3000, seed=13601):
    """Exact permutation test shuffling target_seq's own order (preserving exact symbol multiset!)."""
    rng = np.random.default_rng(seed)
    obs = circular_order_metrics(ring_seq, target_seq)
    arr_dir = np.empty(n_perm)
    arr_und = np.empty(n_perm)
    arr_lcs = np.empty(n_perm)
    t_arr = list(target_seq)
    for i in range(n_perm):
        perm = [t_arr[int(j)] for j in rng.permutation(len(t_arr))]
        m = circular_order_metrics(ring_seq, perm)
        arr_dir[i] = m["adj_dir"]
        arr_und[i] = m["adj_undir"]
        arr_lcs[i] = m["lcs_circ"]

    def pack(val, null):
        mu, sd = float(null.mean()), float(null.std())
        p = float((1 + np.sum(null >= val - 1e-12)) / (len(null) + 1))
        return {"obs": int(val), "null_mean": round(mu, 3), "null_sd": round(sd, 3),
                "z": round((val - mu) / (sd + 1e-12), 2), "p": round(p, 5)}

    return {
        "n_target": len(target_seq),
        "n_shared_toks": obs["n_shared_toks"],
        "adj_dir": pack(obs["adj_dir"], arr_dir),
        "adj_undir": pack(obs["adj_undir"], arr_und),
        "lcs_circ": pack(obs["lcs_circ"], arr_lcs),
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
