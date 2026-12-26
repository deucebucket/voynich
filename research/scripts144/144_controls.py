#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 144 (#181): Blind Control Pilot (Arms 1, 2, 3) — runs BEFORE any Voynich or real Hudd evaluation."""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import json
import math
import os
import random
import unicodedata
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

ROOT = main_root()
WT = code_root()
DATA15 = ROOT / "data15/corpora"
DATA32 = ROOT / "data32/planetary_zodiac"
OUT = WT / "results144"
OUT.mkdir(parents=True, exist_ok=True)


# =============================================================================
# ARM 1 — Linearised Composite-Sign Word Structure Features & Controls
# =============================================================================

# Shared Hangul onset/coda phonetic mapping (for hangul_block_shared control)
L_MAP = {
    0x1100: "k", 0x1101: "kk", 0x1102: "n", 0x1103: "t", 0x1104: "tt",
    0x1105: "l", 0x1106: "m", 0x1107: "p", 0x1108: "pp", 0x1109: "s",
    0x110A: "ss", 0x110B: "ng0", 0x110C: "c", 0x110D: "cc", 0x110E: "ch",
    0x110F: "kh", 0x1110: "th", 0x1111: "ph", 0x1112: "h",
}
T_MAP = {
    0x11A8: "k", 0x11A9: "kk", 0x11AA: "ks", 0x11AB: "n", 0x11AC: "nc",
    0x11AD: "nh", 0x11AE: "t", 0x11AF: "l", 0x11B0: "lk", 0x11B1: "lm",
    0x11B2: "lp", 0x11B3: "ls", 0x11B4: "lt", 0x11B5: "lph", 0x11B6: "lh",
    0x11B7: "m", 0x11B8: "p", 0x11B9: "ps", 0x11BA: "s", 0x11BB: "ss",
    0x11BC: "ng", 0x11BD: "c", 0x11BE: "ch", 0x11BF: "kh", 0x11C0: "th",
    0x11C1: "ph", 0x11C2: "h",
}


def load_data15(name: str, limit: int | None = None, offset: int = 0) -> list[list[str]]:
    raw = json.load(open(DATA15 / f"{name}.json"))
    if offset:
        raw = raw[offset:]
    if limit is not None:
        raw = raw[:limit]
    return [w for w in raw if len(w) >= 1]


def build_hangul_blocks(shared: bool = False, limit: int = 30000) -> list[list[str]]:
    kb = json.load(open(DATA15 / "korean_bible__syllable.json"))
    out = []
    for w in kb:
        for ch in w:
            if not (0xAC00 <= ord(ch) <= 0xD7A3):
                continue
            nfd = unicodedata.normalize("NFD", ch)
            toks = []
            for c in nfd:
                cp = ord(c)
                if 0x1100 <= cp <= 0x1112:
                    toks.append(L_MAP.get(cp, f"L{cp}") if shared else f"L{cp}")
                elif 0x1161 <= cp <= 0x1175:
                    toks.append(f"V{cp}")
                elif 0x11A8 <= cp <= 0x11C2:
                    toks.append(T_MAP.get(cp, f"T{cp}") if shared else f"T{cp}")
            if len(toks) >= 2:
                out.append(toks)
                if len(out) >= limit:
                    return out
    return out


def build_geez_blocks(limit: int = 30000) -> list[list[str]]:
    gf = json.load(open(DATA15 / "geez__fidel.json"))
    out = []
    for w in gf:
        for ch in w:
            cp = ord(ch)
            if 0x1200 <= cp <= 0x1357:
                out.append([f"C{(cp - 0x1200)//8}", f"V{(cp - 0x1200)%8}"])
                if len(out) >= limit:
                    return out
    return out


def build_cistercian_stream(limit: int = 30000, seed: int = 144) -> list[list[str]]:
    """Zipfian stream of 2-4 slot Cistercian numerals (10..9999) linearized by slot."""
    rng = np.random.default_rng(seed)
    # 1,800 distinct numbers in 10..9999 following Zipf(1.05)
    nums = rng.choice(np.arange(10, 10000), size=1800, replace=False)
    ranks = np.arange(1, len(nums) + 1, dtype=float)
    probs = (1.0 / (ranks ** 1.05))
    probs /= probs.sum()
    draws = rng.choice(nums, size=limit, p=probs)
    out = []
    for n in draws:
        toks = []
        u, t, h, th = n % 10, (n // 10) % 10, (n // 100) % 10, (n // 1000) % 10
        if th:
            toks.append(f"TH_{th}")
        if h:
            toks.append(f"H_{h}")
        if t:
            toks.append(f"T_{t}")
        if u:
            toks.append(f"U_{u}")
        if len(toks) < 2:
            toks = [f"T_{max(1, (n//10)%10)}", f"U_{max(1, n%10)}"]
        out.append(toks)
    return out


def compute_arm1_features(tokens: list[list[str]], seed: int = 144) -> dict[str, float]:
    """Six intrinsic word-structure metrics with zero layout confound."""
    rng = np.random.default_rng(seed)
    # 1. h1_minus_h2 (within-word with ^ and $ boundary markers)
    uni = Counter()
    bi = Counter()
    for w in tokens:
        seq = ["^"] + w + ["$"]
        for c in w:
            uni[c] += 1
        for a, b in zip(seq, seq[1:]):
            bi[(a, b)] += 1
    tot_u = sum(uni.values())
    h1 = -sum((v / tot_u) * math.log2(v / tot_u) for v in uni.values())

    ctx_tot = Counter()
    for (a, b), v in bi.items():
        ctx_tot[a] += v
    tot_bi = sum(bi.values())
    h2 = 0.0
    for (a, b), v in bi.items():
        p_ab = v / tot_bi
        p_b_given_a = v / ctx_tot[a]
        h2 -= p_ab * math.log2(p_b_given_a)
    h1_minus_h2 = h1 - h2

    # 2. slot_rigidity (4 normalized position bins for tokens len >= 2)
    pos_counts: dict[str, np.ndarray] = {}
    for w in tokens:
        L = len(w)
        if L < 2:
            continue
        for i, c in enumerate(w):
            q = min(3, int((i / (L - 1)) * 4) if L > 1 else 0)
            if i == L - 1:
                q = 3
            if c not in pos_counts:
                pos_counts[c] = np.zeros(4, dtype=float)
            pos_counts[c][q] += 1.0
    tot_pos = sum(v.sum() for v in pos_counts.values())
    w_ent = 0.0
    for c, vec in pos_counts.items():
        s = vec.sum()
        p = vec[vec > 0] / s
        ent = -float(np.sum(p * np.log2(p)))
        w_ent += (s / tot_pos) * ent
    slot_rigidity = 1.0 - (w_ent / 2.0)

    # 3. order_dag_consistency
    pair_ab = Counter()
    for w in tokens:
        L = len(w)
        if L < 2:
            continue
        # unique ordered pairs within word
        for i in range(L):
            a = w[i]
            for j in range(i + 1, L):
                b = w[j]
                if a != b:
                    pair_ab[(a, b)] += 1
    seen = set()
    dag_num = 0.0
    dag_den = 0.0
    for (a, b), cnt in pair_ab.items():
        key = (a, b) if a < b else (b, a)
        if key in seen:
            continue
        seen.add(key)
        c1 = pair_ab.get(key, 0)
        c2 = pair_ab.get((key[1], key[0]), 0)
        tot = c1 + c2
        if tot >= 20:
            dag_num += max(c1, c2)
            dag_den += tot
    order_dag = dag_num / dag_den if dag_den > 0 else 0.5

    # 4. repeat_ratio vs length-matched unigram draw null
    lens_ge2 = [len(w) for w in tokens if len(w) >= 2]
    obs_rep = sum(1 for w in tokens if len(w) >= 2 and len(set(w)) < len(w)) / max(1, len(lens_ge2))
    chars = list(uni.keys())
    probs = np.array([uni[c] for c in chars], dtype=float)
    probs /= probs.sum()
    # exact analytic expected repeat rate for length L under unigram i.i.d. draw (via 20 MC replicates of 5000 words)
    sub_lens = np.array(lens_ge2)
    if len(sub_lens) > 5000:
        sub_lens = rng.choice(sub_lens, size=5000, replace=False)
    null_reps = []
    for _ in range(15):
        n_rep = 0
        # sample in batch
        tot_draw = int(sub_lens.sum())
        draws = rng.choice(len(chars), size=tot_draw, p=probs)
        idx = 0
        for L in sub_lens:
            seg = draws[idx:idx + L]
            idx += L
            if len(set(seg.tolist())) < L:
                n_rep += 1
        null_reps.append(n_rep / len(sub_lens))
    repeat_ratio = obs_rep / max(1e-6, float(np.mean(null_reps)))

    # 5. log10_types_30k
    n_types = len(set(tuple(w) for w in tokens))
    log10_types = math.log10(max(1, n_types))

    # 6. edge_nmi (NMI between first char and last char on len >= 2)
    first_c = Counter()
    last_c = Counter()
    edge_pair = Counter()
    n_e = 0
    for w in tokens:
        if len(w) >= 2:
            first_c[w[0]] += 1
            last_c[w[-1]] += 1
            edge_pair[(w[0], w[-1])] += 1
            n_e += 1
    hf = -sum((v / n_e) * math.log2(v / n_e) for v in first_c.values())
    hl = -sum((v / n_e) * math.log2(v / n_e) for v in last_c.values())
    mi = 0.0
    for (a, b), v in edge_pair.items():
        p_ab = v / n_e
        mi += p_ab * math.log2(p_ab / ((first_c[a] / n_e) * (last_c[b] / n_e)))
    edge_nmi = mi / max(1e-9, math.sqrt(hf * hl))

    return {
        "h1_minus_h2": round(h1_minus_h2, 5),
        "slot_rigidity": round(slot_rigidity, 5),
        "order_dag_consistency": round(order_dag, 5),
        "repeat_ratio": round(repeat_ratio, 5),
        "log10_types_30k": round(log10_types, 5),
        "edge_nmi": round(edge_nmi, 5),
        "mean_len": round(float(np.mean([len(w) for w in tokens])), 3),
        "n_types": int(n_types),
        "n_tokens": int(len(tokens)),
    }


def run_arm1_controls() -> dict:
    print("=== ARM 1 CONTROLS ===")
    group_a = {
        "hangul_block_jamo": build_hangul_blocks(shared=False, limit=30000),
        "hangul_block_shared": build_hangul_blocks(shared=True, limit=30000),
        "geez_block_cv": build_geez_blocks(limit=30000),
        "chinese_pinyin_tone": load_data15("chinese_classical", 30000),
        "vietnamese_syll": load_data15("vietnamese_bible", 30000),
        "tibetan_syll": load_data15("tibetan_classical", 30000),
        "cistercian_4slot": build_cistercian_stream(30000, seed=144),
    }
    group_d_names = [
        "latin_bede", "latin_caesar", "italian_dante", "italian_prose",
        "german_luther", "old_french", "greek_nt", "czech_kralice",
        "armenian_classical", "hebrew_biblical", "arabic_quran",
    ]
    group_d = {nm: load_data15(nm, 30000) for nm in group_d_names}

    feats_a = {k: compute_arm1_features(v) for k, v in group_a.items()}
    feats_d = {k: compute_arm1_features(v) for k, v in group_d.items()}

    fkeys_all = ["h1_minus_h2", "slot_rigidity", "order_dag_consistency", "repeat_ratio", "log10_types_30k", "edge_nmi"]
    fkeys_int = ["h1_minus_h2", "slot_rigidity", "order_dag_consistency", "repeat_ratio"]

    def eval_loor(fkeys: list[str]):
        names = list(feats_a.keys()) + list(feats_d.keys())
        labels = [1] * len(feats_a) + [0] * len(feats_d)
        X = np.array([[ (feats_a if i < len(feats_a) else feats_d)[nm][k] for k in fkeys ] for i, nm in enumerate(names)], dtype=float)
        preds = []
        scores = []
        for i in range(len(names)):
            mask = np.ones(len(names), dtype=bool)
            mask[i] = False
            Xtr, ytr = X[mask], np.array(labels)[mask]
            mu = Xtr.mean(axis=0)
            sd = np.maximum(Xtr.std(axis=0), 1e-6)
            Ztr = (Xtr - mu) / sd
            zi = (X[i] - mu) / sd
            ca = Ztr[ytr == 1].mean(axis=0)
            cd = Ztr[ytr == 0].mean(axis=0)
            da = float(np.linalg.norm(zi - ca))
            dd = float(np.linalg.norm(zi - cd))
            preds.append(1 if da < dd else 0)
            scores.append(dd - da)  # positive = closer to Group A
        y = np.array(labels)
        p = np.array(preds)
        tpr = float(np.mean(p[y == 1] == 1))
        tnr = float(np.mean(p[y == 0] == 0))
        bal_acc = 0.5 * (tpr + tnr)
        # ROC AUC
        pos_s = [scores[i] for i in range(len(names)) if labels[i] == 1]
        neg_s = [scores[i] for i in range(len(names)) if labels[i] == 0]
        auc = sum(1.0 if ps > ns else 0.5 if ps == ns else 0.0 for ps in pos_s for ns in neg_s) / (len(pos_s) * len(neg_s))
        mis = [names[i] for i in range(len(names)) if preds[i] != labels[i]]
        return {"bal_acc": round(bal_acc, 4), "tpr": round(tpr, 4), "tnr": round(tnr, 4), "auc": round(auc, 4), "misclassified": mis}

    res_all = eval_loor(fkeys_all)
    res_int = eval_loor(fkeys_int)

    # NC-ALPHA-HELD: second 30k slices of german_luther, czech_kralice, greek_nt
    Xfull = np.array([[ (feats_a if k in feats_a else feats_d)[k][f] for f in fkeys_all ] for k in list(feats_a) + list(feats_d)], dtype=float)
    yfull = np.array([1] * len(feats_a) + [0] * len(feats_d))
    mu = Xfull.mean(axis=0)
    sd = np.maximum(Xfull.std(axis=0), 1e-6)
    Zfull = (Xfull - mu) / sd
    ca = Zfull[yfull == 1].mean(axis=0)
    cd = Zfull[yfull == 0].mean(axis=0)

    held_nc = {}
    nc_fp = 0
    for nm in ["german_luther", "czech_kralice", "greek_nt"]:
        ft = compute_arm1_features(load_data15(nm, 30000, offset=30000))
        z = (np.array([ft[f] for f in fkeys_all]) - mu) / sd
        da, dd = float(np.linalg.norm(z - ca)), float(np.linalg.norm(z - cd))
        cls = "composite" if da < dd else "alphabet"
        if cls == "composite":
            nc_fp += 1
        held_nc[nm] = {"d_comp": round(da, 3), "d_alpha": round(dd, 3), "pred": cls}

    passed = (res_all["bal_acc"] >= 0.85 and res_all["auc"] >= 0.90 and res_int["auc"] >= 0.90 and nc_fp == 0)
    print(f"  PC-LIN-CLASS (all 6): bal_acc={res_all['bal_acc']} auc={res_all['auc']} mis={res_all['misclassified']}")
    print(f"  PC-LIN-CLASS (int 4): bal_acc={res_int['bal_acc']} auc={res_int['auc']} mis={res_int['misclassified']}")
    print(f"  NC-ALPHA-HELD: fp={nc_fp}/3 {held_nc}")
    print(f"  ARM 1 CONTROLS: {'PASS' if passed else 'FAIL'}")
    return {"passed": passed, "pc_all6": res_all, "pc_int4": res_int, "nc_held": held_nc, "feats_a": feats_a, "feats_d": feats_d}


# =============================================================================
# ARM 2 — Positional-Composition Semantics (Held-Out Word Types)
# =============================================================================

def eval_positional_semantics(tokens: list[list[str]], min_freq: int = 5, n_perm: int = 200, seed: int = 144) -> dict:
    """5-fold CV over word types predicting 24D PPMI external context vector."""
    rng = np.random.default_rng(seed)
    words = [tuple(w) for w in tokens]
    wf = Counter(words)
    vocab_ctx = [w for w, _ in wf.most_common(200)]
    ctx_idx = {w: i for i, w in enumerate(vocab_ctx)}
    target_words = [w for w, c in wf.items() if c >= min_freq]
    if len(target_words) < 60:
        return {"error": f"too few types ({len(target_words)})"}
    tw_idx = {w: i for i, w in enumerate(target_words)}
    V = len(target_words)
    C = len(vocab_ctx) * 2
    M = np.zeros((V, C), dtype=float)
    for i, w in enumerate(words):
        ti = tw_idx.get(w)
        if ti is None:
            continue
        if i > 0:
            li = ctx_idx.get(words[i - 1])
            if li is not None:
                M[ti, li] += 1.0
        if i + 1 < len(words):
            ri = ctx_idx.get(words[i + 1])
            if ri is not None:
                M[ti, len(vocab_ctx) + ri] += 1.0

    # PPMI + SVD(24), centered across word types so mean-only baseline = 0.000
    tot = M.sum()
    row_s = M.sum(axis=1, keepdims=True)
    col_s = M.sum(axis=0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log2(np.maximum(M * tot / np.maximum(row_s * col_s, 1e-12), 1e-12))
    ppmi = np.maximum(pmi, 0.0)
    ppmi[M == 0] = 0.0
    U, S, _ = np.linalg.svd(ppmi, full_matrices=False)
    d = min(24, len(S))
    Y_raw = U[:, :d] * np.sqrt(np.maximum(S[:d], 1e-12))
    valid = (np.linalg.norm(Y_raw, axis=1) > 1e-8)
    target_words = [w for w, ok in zip(target_words, valid) if ok]
    Y_c = Y_raw[valid]
    Y_c = Y_c - Y_c.mean(axis=0, keepdims=True)
    norms = np.linalg.norm(Y_c, axis=1, keepdims=True)
    Y = Y_c / np.maximum(norms, 1e-8)
    freqs = np.array([wf[w] for w in target_words], dtype=float)
    lengths = np.array([min(10, len(w)) for w in target_words], dtype=int)
    weights = np.log1p(freqs)
    V = len(target_words)

    def build_features(mode: str) -> np.ndarray:
        fmap: dict[str, int] = {}
        rows_f = []
        for w in target_words:
            L = len(w)
            fs = Counter()
            # Always include word-length one-hot indicator
            fs[f"LEN:{min(10, L)}"] = 1.0
            if mode == "len":
                pass
            elif mode == "bag":
                inv = 1.0 / max(1, L)
                for c in w:
                    fs[f"B:{c}"] += inv
            elif mode == "pos":
                fs[f"I:{w[0]}"] += 1.0
                if L >= 2:
                    fs[f"F:{w[-1]}"] += 1.0
                    fs[f"I2:{w[0]}|{w[1]}"] += 1.0
                    fs[f"F2:{w[-2]}|{w[-1]}"] += 1.0
                if L >= 3:
                    invm = 1.0 / (L - 2)
                    for c in w[1:-1]:
                        fs[f"M:{c}"] += invm
            elif mode == "init":
                fs[f"I:{w[0]}"] += 1.0
                if L >= 2:
                    fs[f"I2:{w[0]}|{w[1]}"] += 1.0
            elif mode == "med":
                if L >= 3:
                    invm = 1.0 / (L - 2)
                    for c in w[1:-1]:
                        fs[f"M:{c}"] += invm
            elif mode == "final":
                if L >= 2:
                    fs[f"F:{w[-1]}"] += 1.0
                    fs[f"F2:{w[-2]}|{w[-1]}"] += 1.0
                else:
                    fs[f"F:{w[0]}"] += 1.0
            for k in fs:
                if k not in fmap:
                    fmap[k] = len(fmap)
            rows_f.append(fs)
        X = np.zeros((V, max(1, len(fmap))), dtype=float)
        for i, fs in enumerate(rows_f):
            for k, v in fs.items():
                X[i, fmap[k]] = v
        # Keep features appearing in >= 5 word types (always keep LEN features)
        keep = np.array([(X[:, j] > 0).sum() >= 5 or name.startswith("LEN:") for name, j in sorted(fmap.items(), key=lambda kv: kv[1])])
        if keep.sum() == 0:
            return np.ones((V, 1), dtype=float)
        X = X[:, keep]
        X = np.hstack([X, np.ones((V, 1), dtype=float)])
        return X

    folds = rng.permutation(V) % 5

    def cv_ridge_multi(X: np.ndarray, Ymat: np.ndarray, alphas=(5.0, 15.0, 40.0, 100.0)):
        """Fast multi-alpha 5-fold Ridge via one SVD per fold."""
        best = (-9.0, -9.0, alphas[0], None)
        fold_svds = []
        for f in range(5):
            tr = (folds != f)
            te = (folds == f)
            U, s, Vt = np.linalg.svd(X[tr], full_matrices=False)
            UtY = U.T @ Ymat[tr]
            XV = X[te] @ Vt.T
            fold_svds.append((tr, te, U, s, UtY, XV))
        for a in alphas:
            Yhat = np.zeros_like(Ymat)
            for tr, te, U, s, UtY, XV in fold_svds:
                coef = s / (s * s + a)
                Yhat[te] = (XV * coef) @ UtY
            nrm = np.linalg.norm(Yhat, axis=1, keepdims=True)
            Yhat = Yhat / np.maximum(nrm, 1e-9)
            cos_vec = np.sum(Yhat * Ymat, axis=1)
            cu = float(np.mean(cos_vec))
            cw = float(np.average(cos_vec, weights=weights))
            if cu > best[0]:
                best = (cu, cw, a, fold_svds)
        return best

    X_len = build_features("len")
    X_pos = build_features("pos")
    X_bag = build_features("bag")
    X_init = build_features("init")
    X_med = build_features("med")
    X_fin = build_features("final")

    cos_len_u, cos_len_w, a_len, svds_len = cv_ridge_multi(X_len, Y)
    cos_pos_u, cos_pos_w, a_pos, svds_pos = cv_ridge_multi(X_pos, Y)
    cos_bag_u, cos_bag_w, a_bag, svds_bag = cv_ridge_multi(X_bag, Y)
    cos_init_u, _, _, _ = cv_ridge_multi(X_init, Y, alphas=(a_pos,))
    cos_med_u, _, _, _ = cv_ridge_multi(X_med, Y, alphas=(a_pos,))
    cos_fin_u, _, _, _ = cv_ridge_multi(X_fin, Y, alphas=(a_pos,))

    # (length_bin, freq_tertile) stratified permutation null
    strata: dict[tuple[int, int], list[int]] = {}
    q33, q66 = np.quantile(freqs, [0.33, 0.66])
    for i in range(V):
        lb = int(min(8, lengths[i]))
        fb = 0 if freqs[i] <= q33 else (1 if freqs[i] <= q66 else 2)
        strata.setdefault((lb, fb), []).append(i)
    strata_arrs = [np.array(v, dtype=int) for v in strata.values() if len(v) >= 2]

    def make_proj(svds, alpha):
        return [(tr, te, (XV * (s / (s * s + alpha))) @ U.T) for tr, te, U, s, _, XV in svds]

    proj_len = make_proj(svds_len, a_len)
    proj_pos = make_proj(svds_pos, a_pos)
    proj_bag = make_proj(svds_bag, a_bag)

    null_gain = np.zeros(n_perm)
    null_delta = np.zeros(n_perm)
    for k in range(n_perm):
        perm = np.arange(V)
        for st in strata_arrs:
            perm[st] = rng.permutation(st)
        Yp = Y[perm]
        Yhl = np.zeros_like(Yp)
        Yhp = np.zeros_like(Yp)
        Yhb = np.zeros_like(Yp)
        for tr, te, P in proj_len:
            Yhl[te] = P @ Yp[tr]
        for tr, te, P in proj_pos:
            Yhp[te] = P @ Yp[tr]
        for tr, te, P in proj_bag:
            Yhb[te] = P @ Yp[tr]
        Yhl /= np.maximum(np.linalg.norm(Yhl, axis=1, keepdims=True), 1e-9)
        Yhp /= np.maximum(np.linalg.norm(Yhp, axis=1, keepdims=True), 1e-9)
        Yhb /= np.maximum(np.linalg.norm(Yhb, axis=1, keepdims=True), 1e-9)
        cl = float(np.mean(np.sum(Yhl * Yp, axis=1)))
        cp = float(np.mean(np.sum(Yhp * Yp, axis=1)))
        cb = float(np.mean(np.sum(Yhb * Yp, axis=1)))
        null_gain[k] = cp - cl
        null_delta[k] = cp - cb

    gain_u = cos_pos_u - cos_len_u
    delta_u = cos_pos_u - cos_bag_u
    z_gain = (gain_u - float(null_gain.mean())) / max(float(null_gain.std()), 1e-6)
    p_gain = float((np.sum(null_gain >= gain_u) + 1) / (n_perm + 1))
    z_delta = (delta_u - float(null_delta.mean())) / max(float(null_delta.std()), 1e-6)
    p_delta = float((np.sum(null_delta >= delta_u) + 1) / (n_perm + 1))

    return {
        "n_types_eval": int(V),
        "cos_len": round(cos_len_u, 4),
        "cos_pos": round(cos_pos_u, 4),
        "cos_pos_weighted": round(cos_pos_w, 4),
        "cos_bag": round(cos_bag_u, 4),
        "gain_pos": round(gain_u, 4),
        "delta_slot": round(delta_u, 4),
        "z_gain": round(z_gain, 2),
        "p_gain": round(p_gain, 5),
        "z_delta": round(z_delta, 2),
        "p_delta": round(p_delta, 5),
        "gain_init": round(cos_init_u - cos_len_u, 4),
        "gain_med": round(cos_med_u - cos_len_u, 4),
        "gain_final": round(cos_fin_u - cos_len_u, 4),
    }


def build_synthetic_pos_comp(n_tokens: int = 35000, seed: int = 144) -> list[list[str]]:
    """4-slot positional-composition language sharing one 12-glyph alphabet across all slots."""
    rng = np.random.default_rng(seed)
    alpha = [f"g{i}" for i in range(12)]
    # 6 syntactic categories; each category prefers specific glyphs in slot 0 and slot 3 (NOT identical!)
    cat_s0 = [alpha[2*c:2*c+2] for c in range(6)]
    cat_s3 = [alpha[(2*c+5)%12:(2*c+5)%12+1] + alpha[(2*c+6)%12:(2*c+6)%12+1] for c in range(6)]
    # Build 300 words per category (1800 types)
    cat_words = []
    for c in range(6):
        ws = set()
        while len(ws) < 300:
            s0 = rng.choice(cat_s0[c]) if rng.random() < 0.85 else rng.choice(alpha)
            s1 = rng.choice(alpha)
            s2 = rng.choice(alpha)
            s3 = rng.choice(cat_s3[c]) if rng.random() < 0.85 else rng.choice(alpha)
            ws.add((s0, s1, s2, s3))
        cat_words.append([list(w) for w in sorted(ws)])
    # Zipf weights inside each category
    ranks = np.arange(1, 301, dtype=float)
    wprob = 1.0 / (ranks ** 1.0)
    wprob /= wprob.sum()
    # Markov transitions over the 6 categories: c -> (c+1)%6 with p=0.65, (c+2)%6 with p=0.25, other 0.10
    T = np.full((6, 6), 0.025)
    for c in range(6):
        T[c, (c + 1) % 6] = 0.65
        T[c, (c + 2) % 6] = 0.25
    T /= T.sum(axis=1, keepdims=True)
    cur = 0
    out = []
    for _ in range(n_tokens):
        cur = int(rng.choice(6, p=T[cur]))
        wi = int(rng.choice(300, p=wprob))
        out.append(cat_words[cur][wi])
    return out


def build_arbitrary_word_cipher(tokens: list[list[str]], seed: int = 144) -> list[list[str]]:
    """Replace every distinct word type bijectively with a random length-matched string from char unigrams."""
    rng = np.random.default_rng(seed)
    uni = Counter(c for w in tokens for c in w)
    chars = list(uni.keys())
    probs = np.array([uni[c] for c in chars], dtype=float)
    probs /= probs.sum()
    mapping = {}
    used = set()
    for w in tokens:
        t = tuple(w)
        if t not in mapping:
            L = len(w)
            assigned = None
            for attempt in range(200):
                eff_L = L if attempt < 100 else L + 1
                p_use = probs if attempt < 50 else None
                cand = tuple(rng.choice(chars, size=eff_L, p=p_use).tolist())
                if cand not in used:
                    assigned = cand
                    break
            if assigned is None:
                assigned = (chars[0],) * max(2, L) + (str(len(used)),)
            used.add(assigned)
            mapping[t] = list(assigned)
    return [mapping[tuple(w)] for w in tokens]


def run_arm2_controls() -> dict:
    print("\n=== ARM 2 CONTROLS ===")
    syn = build_synthetic_pos_comp(35000, seed=144)
    bede = load_data15("latin_bede", 34873)
    dante = load_data15("italian_dante", 34873)
    arb = build_arbitrary_word_cipher(bede, seed=144)

    r_syn = eval_positional_semantics(syn, min_freq=5, n_perm=200, seed=144)
    r_bede = eval_positional_semantics(bede, min_freq=5, n_perm=200, seed=145)
    r_dante = eval_positional_semantics(dante, min_freq=5, n_perm=200, seed=146)
    r_arb = eval_positional_semantics(arb, min_freq=5, n_perm=200, seed=147)

    for nm, r in [("PC-POS-COMP-SYN", r_syn), ("PC-LATIN-BEDE", r_bede), ("PC-ITALIAN-DANTE", r_dante), ("NC-ARBITRARY-WORDS", r_arb)]:
        print(f"  {nm:20s}: cos_len={r['cos_len']:.4f} cos_pos={r['cos_pos']:.4f} gain={r['gain_pos']:+.4f} (z={r['z_gain']:+.2f}) delta={r['delta_slot']:+.4f} (z={r['z_delta']:+.2f}) [init={r['gain_init']:+.3f} med={r['gain_med']:+.3f} fin={r['gain_final']:+.3f}]")

    passed = (
        r_syn["gain_pos"] >= 0.25 and r_syn["z_gain"] >= 5.0 and r_syn["delta_slot"] >= 0.10 and r_syn["z_delta"] >= 5.0 and r_syn["p_delta"] <= 0.01
        and r_bede["z_gain"] >= 5.0 and r_bede["delta_slot"] > 0 and r_bede["z_delta"] >= 3.0
        and abs(r_arb["z_gain"]) < 2.5 and r_arb["p_gain"] >= 0.02 and abs(r_arb["z_delta"]) < 2.5 and r_arb["gain_pos"] <= 0.03
    )
    print(f"  ARM 2 CONTROLS: {'PASS' if passed else 'FAIL'}")
    return {"passed": passed, "pc_syn": r_syn, "pc_bede": r_bede, "pc_dante": r_dante, "nc_arbitrary": r_arb}


# =============================================================================
# ARM 3 — Oriented-Stroke Sub-Component Template Matching (Hudd Zodiac+Ruler)
# =============================================================================

ZODIAC_RULER = {
    "Aries": "Mars",
    "Taurus": "Venus",
    "Gemini": "Mercury",
    "Cancer": "Moon",
    "Leo": "Sun",
    "Virgo": "Mercury",
    "Libra": "Venus",
    "Scorpio": "Mars",
    "Sagittarius": "Jupiter",
    "Capricorn": "Saturn",
    "Aquarius": "Saturn",
    "Pisces": "Jupiter",
}
ZODIAC_LIST = list(ZODIAC_RULER.keys())
PLANET_LIST = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"]


def load_alpha_mask(path: Path) -> np.ndarray:
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(path)
    if im.ndim == 3 and im.shape[2] == 4:
        mask = (im[:, :, 3] > 128).astype(np.uint8)
    else:
        gray = im if im.ndim == 2 else cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        mask = (gray < 180).astype(np.uint8)
    return mask


def tight_crop(mask: np.ndarray, pad: int = 2) -> np.ndarray:
    ys, xs = np.where(mask > 0)
    if len(ys) == 0:
        return mask
    y0, y1 = max(0, ys.min() - pad), min(mask.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(mask.shape[1], xs.max() + pad + 1)
    return mask[y0:y1, x0:x1]


def resize_into_canvas(mask: np.ndarray, size: int = 64, margin: int = 6) -> np.ndarray:
    c = tight_crop(mask, pad=1)
    h, w = c.shape
    avail = size - 2 * margin
    sc = avail / max(h, w, 1)
    nh, nw = max(1, int(round(h * sc))), max(1, int(round(w * sc)))
    rz = cv2.resize(c, (nw, nh), interpolation=cv2.INTER_AREA)
    rz = (rz > 0.25).astype(np.uint8)
    out = np.zeros((size, size), dtype=np.uint8)
    y0 = (size - nh) // 2
    x0 = (size - nw) // 2
    out[y0:y0 + nh, x0:x0 + nw] = rz
    return out


def oriented_channels(mask: np.ndarray, blur_sigma: float = 1.0) -> np.ndarray:
    """5-channel stroke representation: [ink, 0deg, 45deg, 90deg, 135deg] edges."""
    f = mask.astype(np.float32)
    gx = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(f, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    ang = np.mod(np.arctan2(gy, gx), math.pi)  # [0, pi)
    chans = [f]
    for k in range(4):
        center = k * (math.pi / 4.0)
        diff = np.minimum(np.abs(ang - center), math.pi - np.abs(ang - center))
        w = np.maximum(0.0, 1.0 - diff / (math.pi / 4.0))
        ch = mag * w
        if blur_sigma > 0:
            ch = cv2.GaussianBlur(ch, (0, 0), blur_sigma)
        chans.append(ch)
    if blur_sigma > 0:
        chans[0] = cv2.GaussianBlur(chans[0], (0, 0), blur_sigma)
    return np.stack(chans, axis=0)  # (5, H, W)


def build_template_bank(use_jupiter4: bool = False) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    pz = json.load(open(DATA32 / "index.json"))
    by_name = {it["name"]: DATA32.parent / it["png"] for it in pz["items"]}
    z_masks = {z: tight_crop(load_alpha_mask(by_name[z]), pad=1) for z in ZODIAC_LIST}
    p_masks = {}
    for p in PLANET_LIST:
        if p == "Jupiter" and use_jupiter4:
            p_masks[p] = tight_crop(load_alpha_mask(DATA32 / "png/jupiter_4form.png"), pad=1)
        else:
            p_masks[p] = tight_crop(load_alpha_mask(by_name[p]), pad=1)
    return z_masks, p_masks


def precompute_scaled_templates(masks: dict[str, np.ndarray], scales: list[int]) -> dict[str, list[tuple[np.ndarray, float, tuple[int, int]]]]:
    bank = {}
    for name, m in masks.items():
        h, w = m.shape
        entries = []
        for s in scales:
            sc = s / max(h, w, 1)
            nh, nw = max(5, int(round(h * sc))), max(5, int(round(w * sc)))
            rz = (cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA) > 0.25).astype(np.uint8)
            ch = oriented_channels(rz, blur_sigma=0.8)
            # zero-mean? No, L2-normalized positive stroke energy so we score oriented-stroke cosine!
            energy = float(np.sqrt(np.sum(ch * ch)) + 1e-8)
            entries.append((ch / energy, energy, (nh, nw)))
        bank[name] = entries
    return bank


def score_mark_against_bank(mark_canvas: np.ndarray, bank: dict[str, list]) -> tuple[dict[str, float], dict[str, tuple[int, int, int, int]]]:
    """Normalized 5-channel local cosine sub-component match over scales & translations."""
    m_ch = oriented_channels(mark_canvas, blur_sigma=1.0)  # (5, 64, 64)
    m_sq = np.sum(m_ch * m_ch, axis=0)  # (64, 64)
    scores = {}
    boxes = {}
    for name, entries in bank.items():
        best_s = -1.0
        best_box = (0, 0, 1, 1)
        for t_ch, _, (th, tw) in entries:
            # Sum of cross-correlations across 5 channels
            num = None
            for c in range(5):
                corr = cv2.matchTemplate(m_ch[c], t_ch[c], cv2.TM_CCORR)
                num = corr if num is None else (num + corr)
            # Local energy of mark window of size (th, tw)
            win_e = cv2.boxFilter(m_sq, cv2.CV_32F, (tw, th), normalize=False, borderType=cv2.BORDER_CONSTANT)
            # Crop boxFilter output to matchTemplate valid region
            # boxFilter anchor is center (tw//2, th//2); valid top-left (y,x) has center (y + th//2, x + tw//2)
            vh, vw = num.shape
            ey0 = th // 2
            ex0 = tw // 2
            local_norm = np.sqrt(np.maximum(win_e[ey0:ey0 + vh, ex0:ex0 + vw], 1e-5))
            cos_map = num / local_norm
            _, max_v, _, max_loc = cv2.minMaxLoc(cos_map)
            if max_v > best_s:
                best_s = float(max_v)
                best_box = (int(max_loc[0]), int(max_loc[1]), int(tw), int(th))
        scores[name] = best_s
        boxes[name] = best_box
    return scores, boxes


def evaluate_rulership_matrix(Z_raw: np.ndarray, P_raw: np.ndarray, n_perm: int = 5000, seed: int = 144) -> dict:
    """Double-standardized zodiac x planet rulership co-occurrence test."""
    rng = np.random.default_rng(seed)
    N = Z_raw.shape[0]
    # 1. Within-mark z-score
    Z1 = (Z_raw - Z_raw.mean(axis=1, keepdims=True)) / np.maximum(Z_raw.std(axis=1, keepdims=True), 1e-6)
    P1 = (P_raw - P_raw.mean(axis=1, keepdims=True)) / np.maximum(P_raw.std(axis=1, keepdims=True), 1e-6)
    # 2. Across-mark z-score per template
    Z2 = (Z1 - Z1.mean(axis=0, keepdims=True)) / np.maximum(Z1.std(axis=0, keepdims=True), 1e-6)
    P2 = (P1 - P1.mean(axis=0, keepdims=True)) / np.maximum(P1.std(axis=0, keepdims=True), 1e-6)

    # 12 x 7 correlation matrix across N marks
    Cmat = (Z2.T @ P2) / N  # (12, 7)
    rule_idx = [PLANET_LIST.index(ZODIAC_RULER[z]) for z in ZODIAC_LIST]
    rule_mask = np.zeros((12, 7), dtype=bool)
    for zi, pi in enumerate(rule_idx):
        rule_mask[zi, pi] = True

    obs_r_rule = float(Cmat[rule_mask].mean())
    obs_r_non = float(Cmat[~rule_mask].mean())
    obs_diff = obs_r_rule - obs_r_non

    # Top-1 zodiac & top-1 planet per mark (using double-standardized scores)
    z_top = np.argmax(Z2, axis=1)
    p_top = np.argmax(P2, axis=1)
    obs_top1 = float(np.mean([p_top[i] == rule_idx[z_top[i]] for i in range(N)]))

    # Exact permutation test: permute zodiac-to-planet rulership preserving multiplicities (permute zodiac indices)
    perm_diffs = np.zeros(n_perm)
    perm_top1 = np.zeros(n_perm)
    for k in range(n_perm):
        pm = rng.permutation(12)
        rm = rule_mask[pm, :]
        perm_diffs[k] = float(Cmat[rm].mean() - Cmat[~rm].mean())
        r_idx_p = [rule_idx[pm[zi]] for zi in range(12)]
        perm_top1[k] = float(np.mean([p_top[i] == r_idx_p[z_top[i]] for i in range(N)]))

    z_diff = (obs_diff - float(perm_diffs.mean())) / max(float(perm_diffs.std()), 1e-6)
    p_diff = float((np.sum(perm_diffs >= obs_diff) + 1) / (n_perm + 1))
    z_top1 = (obs_top1 - float(perm_top1.mean())) / max(float(perm_top1.std()), 1e-6)
    p_top1 = float((np.sum(perm_top1 >= obs_top1) + 1) / (n_perm + 1))

    return {
        "n_marks": int(N),
        "r_rule_mean": round(obs_r_rule, 4),
        "r_nonrule_mean": round(obs_r_non, 4),
        "r_diff": round(obs_diff, 4),
        "z_diff": round(z_diff, 2),
        "p_diff": round(p_diff, 5),
        "top1_rule_rate": round(obs_top1, 4),
        "top1_chance": round(12 / 84, 4),
        "z_top1": round(z_top1, 2),
        "p_top1": round(p_top1, 5),
        "Cmat": np.round(Cmat, 3).tolist(),
    }


def paste_rotated(canvas: np.ndarray, mask: np.ndarray, box_size: int, cy: int, cx: int, angle: float) -> None:
    h, w = mask.shape
    sc = box_size / max(h, w, 1)
    nh, nw = max(5, int(round(h * sc))), max(5, int(round(w * sc)))
    rz = (cv2.resize(mask, (nw, nh), interpolation=cv2.INTER_AREA) > 0.25).astype(np.uint8)
    M = cv2.getRotationMatrix2D((nw / 2.0, nh / 2.0), angle, 1.0)
    rot = (cv2.warpAffine(rz, M, (nw, nh)) > 0).astype(np.uint8)
    y0 = max(0, min(canvas.shape[0] - nh, cy - nh // 2))
    x0 = max(0, min(canvas.shape[1] - nw, cx - nw // 2))
    canvas[y0:y0 + nh, x0:x0 + nw] = np.maximum(canvas[y0:y0 + nh, x0:x0 + nw], rot)


def synth_hudd_marks(z_masks: dict, p_masks: dict, n: int, coupled: bool, seed: int) -> tuple[list[np.ndarray], list[tuple[str, str]]]:
    rng = np.random.default_rng(seed)
    canvases = []
    truth = []
    for i in range(n):
        c = np.zeros((64, 64), dtype=np.uint8)
        # Central merchant-mark staff + random crossbar distractor
        sx = int(rng.integers(29, 35))
        cv2.line(c, (sx, 6), (sx, 58), 1, thickness=2)
        cy_bar = int(rng.integers(24, 40))
        cv2.line(c, (sx - 8, cy_bar), (sx + 8, cy_bar), 1, thickness=2)
        z_name = ZODIAC_LIST[i % 12]
        p_name = ZODIAC_RULER[z_name] if coupled else PLANET_LIST[int(rng.integers(0, 7))]
        sz_z = int(rng.integers(18, 28))
        sz_p = int(rng.integers(18, 28))
        # Place zodiac & planet in distinct quadrants (top/bottom or left/right)
        if rng.random() < 0.5:
            paste_rotated(c, z_masks[z_name], sz_z, int(rng.integers(14, 24)), int(rng.integers(15, 25)), float(rng.uniform(-6, 6)))
            paste_rotated(c, p_masks[p_name], sz_p, int(rng.integers(40, 52)), int(rng.integers(39, 50)), float(rng.uniform(-6, 6)))
        else:
            paste_rotated(c, p_masks[p_name], sz_p, int(rng.integers(14, 24)), int(rng.integers(39, 50)), float(rng.uniform(-6, 6)))
            paste_rotated(c, z_masks[z_name], sz_z, int(rng.integers(40, 52)), int(rng.integers(15, 25)), float(rng.uniform(-6, 6)))
        canvases.append(c)
        truth.append((z_name, p_name))
    return canvases, truth


def run_arm3_controls() -> dict:
    print("\n=== ARM 3 CONTROLS ===")
    z_masks, p_masks = build_template_bank(use_jupiter4=False)
    scales = [16, 22, 28]
    z_bank = precompute_scaled_templates(z_masks, scales)
    p_bank = precompute_scaled_templates(p_masks, scales)

    def eval_canvases(canvases, truth=None, seed=144):
        Z = np.zeros((len(canvases), 12))
        P = np.zeros((len(canvases), 7))
        for i, c in enumerate(canvases):
            zs, _ = score_mark_against_bank(c, z_bank)
            ps, _ = score_mark_against_bank(c, p_bank)
            for j, zn in enumerate(ZODIAC_LIST):
                Z[i, j] = zs[zn]
            for j, pn in enumerate(PLANET_LIST):
                P[i, j] = ps[pn]
        res = evaluate_rulership_matrix(Z, P, n_perm=5000, seed=seed)
        if truth is not None:
            # Double-standardized recovery accuracy
            Z1 = (Z - Z.mean(axis=1, keepdims=True)) / np.maximum(Z.std(axis=1, keepdims=True), 1e-6)
            P1 = (P - P.mean(axis=1, keepdims=True)) / np.maximum(P.std(axis=1, keepdims=True), 1e-6)
            Z2 = (Z1 - Z1.mean(axis=0, keepdims=True)) / np.maximum(Z1.std(axis=0, keepdims=True), 1e-6)
            P2 = (P1 - P1.mean(axis=0, keepdims=True)) / np.maximum(P1.std(axis=0, keepdims=True), 1e-6)
            z_acc = float(np.mean([ZODIAC_LIST[int(np.argmax(Z2[i]))] == truth[i][0] for i in range(len(truth))]))
            p_acc = float(np.mean([PLANET_LIST[int(np.argmax(P2[i]))] == truth[i][1] for i in range(len(truth))]))
            res["z_recovery_acc"] = round(z_acc, 4)
            res["p_recovery_acc"] = round(p_acc, 4)
        return res

    pc_c, pc_t = synth_hudd_marks(z_masks, p_masks, 120, coupled=True, seed=144)
    pc_res = eval_canvases(pc_c, pc_t, seed=144)
    print(f"  PC-HUDD-RULER: r_diff={pc_res['r_diff']:+.4f} z={pc_res['z_diff']:+.2f} p={pc_res['p_diff']:.5f} top1={pc_res['top1_rule_rate']:.3f} z_acc={pc_res['z_recovery_acc']:.3f} p_acc={pc_res['p_recovery_acc']:.3f}")

    nc_fps = 0
    nc_runs = []
    for s in range(10):
        nc_c, _ = synth_hudd_marks(z_masks, p_masks, 120, coupled=False, seed=200 + s)
        r = eval_canvases(nc_c, None, seed=200 + s)
        nc_runs.append({"seed": 200 + s, "r_diff": r["r_diff"], "z_diff": r["z_diff"], "p_diff": r["p_diff"], "top1": r["top1_rule_rate"]})
        if r["p_diff"] < 0.05:
            nc_fps += 1
    print(f"  NC-HUDD-RAND: fp={nc_fps}/10 seed0_p={nc_runs[0]['p_diff']:.4f} seed0_z={nc_runs[0]['z_diff']:+.2f}")

    passed = (
        pc_res["p_diff"] <= 0.005 and pc_res["z_diff"] >= 3.5 and pc_res["top1_rule_rate"] >= 0.45
        and nc_fps <= 1 and nc_runs[0]["p_diff"] >= 0.05
    )
    print(f"  ARM 3 CONTROLS: {'PASS' if passed else 'FAIL'}")
    return {"passed": passed, "pc_ruler": pc_res, "nc_fp": nc_fps, "nc_runs": nc_runs}


def main():
    a1 = run_arm1_controls()
    a2 = run_arm2_controls()
    a3 = run_arm3_controls()
    all_pass = a1["passed"] and a2["passed"] and a3["passed"]
    summary = {"all_passed": all_pass, "arm1": a1, "arm2": a2, "arm3": a3}
    with open(OUT / "controls_144.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n=== ALL ROUND 144 CONTROLS: {'PASS' if all_pass else 'FAIL'} ===")


if __name__ == "__main__":
    main()
