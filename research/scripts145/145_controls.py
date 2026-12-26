#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 145 (#158 / 23b): Blind Control Pilot for Certified Sentence Frames & Cross-Book Role Grammar.

Runs BEFORE any Voynich evaluation. Certifies each (U, S) cell on masked UD Latin PROIEL,
Italian ISDT, English EWT, plus NC-BAG-OF-WORDS and NC-TIMM-COPY negative controls.
"""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist

ROOT = main_root()
WT = code_root()
RAW11 = ROOT / "data11/raw"
OUT = WT / "results145"
OUT.mkdir(parents=True, exist_ok=True)

UPOS_7 = {
    "NOUN": 0, "PROPN": 0,
    "VERB": 1, "AUX": 1,
    "ADJ": 2,
    "ADV": 3,
    "DET": 4, "PRON": 4,
    "ADP": 5, "CCONJ": 5, "SCONJ": 5,
}


def load_conllu(path: Path, max_words: int = 35000) -> tuple[list[list[str]], list[list[int]]]:
    """Return list of sentences of lowercase alpha words and collapsed 7-class UPOS IDs."""
    sents_w: list[list[str]] = []
    sents_p: list[list[int]] = []
    cur_w: list[str] = []
    cur_p: list[int] = []
    total = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                if cur_w:
                    sents_w.append(cur_w)
                    sents_p.append(cur_p)
                    cur_w, cur_p = [], []
                    if total >= max_words:
                        break
                continue
            if line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 4 or "-" in parts[0] or "." in parts[0]:
                continue
            form = re.sub(r"[^a-zA-Z\u00c0-\u024f]", "", parts[1]).lower()
            upos = parts[3]
            if not form or upos == "PUNCT" or upos == "SYM":
                continue
            cur_w.append(form)
            cur_p.append(UPOS_7.get(upos, 6))
            total += 1
    if cur_w and total < max_words:
        sents_w.append(cur_w)
        sents_p.append(cur_p)
    return sents_w, sents_p


def get_voynich_skeleton_lengths() -> tuple[list[int], list[int]]:
    """Extract real Voynich paragraph line lengths and paragraph lengths (layout skeleton only, zero Voynich text!)."""
    line_lens = Counter()
    para_lens = Counter()
    line_order = []
    para_order = []
    with open(WT / "data/eva_words.jsonl") as f:
        for line in f:
            row = json.loads(line)
            if row.get("line_type") != "paragraph":
                continue
            lid = row["line_id"]
            pid = row["paragraph_id"]
            if lid not in line_lens:
                line_order.append(lid)
            if pid not in para_lens:
                para_order.append(pid)
            line_lens[lid] += 1
            para_lens[pid] += 1
    return [line_lens[k] for k in line_order], [para_lens[k] for k in para_order]


def pour_onto_lengths(flat_words: list[str], lengths: list[int]) -> list[list[str]]:
    out = []
    idx = 0
    n = len(flat_words)
    for L in lengths:
        if idx >= n:
            break
        seg = flat_words[idx:idx + L]
        if seg:
            out.append(seg)
        idx += L
    return out


def split_word_parts(w: str) -> list[str]:
    """Round-23 dev split: 1-char prefix, medial core, 2-char suffix (generalized for any word)."""
    L = len(w)
    if L <= 2:
        return [f"W:{w}"]
    if L == 3:
        return [f"P:{w[0]}", f"S:{w[1:]}"]
    return [f"P:{w[0]}", f"M:{w[1:-2]}", f"S:{w[-2:]}"]


def transform_sequences(word_seqs: list[list[str]], unit_mode: str, sent_mode: str) -> list[list[str]]:
    """Convert word sequences into unit sequences according to (U, S)."""
    if sent_mode == "S3":
        # Single word = sentence
        flat_w = [w for s in word_seqs for w in s]
        if unit_mode == "U2":
            return [list(w) for w in flat_w if len(w) >= 3]
        elif unit_mode == "U3":
            return [split_word_parts(w) for w in flat_w if len(w) >= 4]
        else:
            raise ValueError("Incompatible U1+S3")
    else:
        if unit_mode == "U1":
            return [s for s in word_seqs if len(s) >= 2]
        elif unit_mode == "U2":
            return [[c for w in s for c in w] for s in word_seqs if sum(len(w) for w in s) >= 4]
        elif unit_mode == "U3":
            return [[p for w in s for p in split_word_parts(w)] for s in word_seqs if len(s) >= 2]
        else:
            raise ValueError(unit_mode)


# =============================================================================
# Core Blind Spectral Ward Role Induction & Held-Out Frame Metrics
# =============================================================================

def adjusted_rand_index(labels_a: list[int], labels_b: list[int]) -> float:
    n = len(labels_a)
    if n < 2:
        return 0.0
    ca = Counter(labels_a)
    cb = Counter(labels_b)
    cab = Counter(zip(labels_a, labels_b))
    sum_comb_c = sum(v * (v - 1) / 2.0 for v in cab.values())
    sum_comb_a = sum(v * (v - 1) / 2.0 for v in ca.values())
    sum_comb_b = sum(v * (v - 1) / 2.0 for v in cb.values())
    tot = n * (n - 1) / 2.0
    expected = sum_comb_a * sum_comb_b / max(tot, 1e-12)
    max_idx = 0.5 * (sum_comb_a + sum_comb_b)
    denom = max_idx - expected
    if abs(denom) < 1e-12:
        return 0.0
    return float((sum_comb_c - expected) / denom)


def normalized_mutual_info(labels_a: list[int], labels_b: list[int]) -> float:
    n = len(labels_a)
    if n < 2:
        return 0.0
    ca = Counter(labels_a)
    cb = Counter(labels_b)
    cab = Counter(zip(labels_a, labels_b))
    ha = -sum((v / n) * math.log2(v / n) for v in ca.values())
    hb = -sum((v / n) * math.log2(v / n) for v in cb.values())
    mi = 0.0
    for (a, b), v in cab.items():
        mi += (v / n) * math.log2((v * n) / (ca[a] * cb[b]))
    denom = math.sqrt(max(ha * hb, 1e-12))
    return float(mi / denom) if denom > 1e-9 else 0.0


def induce_roles_ward(seqs: list[list[str]], K: int = 7, min_freq: int = 5, v_max: int = 300) -> dict[str, int]:
    """Deterministic Ward clustering on directional PPMI-SVD(12) left-1/right-1 context vectors."""
    wf = Counter(u for s in seqs for u in s)
    vocab = [u for u, c in wf.most_common(v_max) if c >= min_freq]
    if len(vocab) <= K + 2:
        return {u: i % K for i, u in enumerate(vocab)}
    v_idx = {u: i for i, u in enumerate(vocab)}
    ctx_words = [u for u, _ in wf.most_common(150)]
    c_idx = {u: i for i, u in enumerate(ctx_words)}
    C = len(ctx_words) + 1  # +1 for boundary ^ or $
    V = len(vocab)
    M = np.zeros((V, 2 * C), dtype=float)
    for s in seqs:
        L = len(s)
        for i, u in enumerate(s):
            vi = v_idx.get(u)
            if vi is None:
                continue
            # Left context
            if i == 0:
                M[vi, C - 1] += 1.0
            else:
                li = c_idx.get(s[i - 1])
                if li is not None:
                    M[vi, li] += 1.0
            # Right context
            if i == L - 1:
                M[vi, 2 * C - 1] += 1.0
            else:
                ri = c_idx.get(s[i + 1])
                if ri is not None:
                    M[vi, C + ri] += 1.0

    tot = M.sum()
    if tot <= 0:
        return {u: i % K for i, u in enumerate(vocab)}
    rs = M.sum(axis=1, keepdims=True)
    cs = M.sum(axis=0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log2(np.maximum(M * tot / np.maximum(rs * cs, 1e-12), 1e-12))
    ppmi = np.maximum(pmi, 0.0)
    ppmi[M == 0] = 0.0
    U, S, _ = np.linalg.svd(ppmi, full_matrices=False)
    d = min(12, len(S))
    emb = U[:, :d] * np.sqrt(np.maximum(S[:d], 1e-12))
    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    emb = emb / np.maximum(norms, 1e-8)

    # Deterministic Ward clustering on Euclidean distance of unit vectors (= cosine geometry)
    Z = linkage(pdist(emb, metric="euclidean"), method="ward")
    cl = fcluster(Z, t=K, criterion="maxclust") - 1
    return {u: int(cl[i]) for i, u in enumerate(vocab)}


def fit_and_score_pair(
    fit_seqs: list[list[str]],
    eval_seqs: list[list[str]],
    K: int = 7,
    min_freq: int = 5,
    v_max: int = 300,
    min_ofc_len: int = 4,
    gold_map: dict[str, int] | None = None,
    seed: int = 145,
) -> dict[str, float]:
    """Fit blind Ward roles + role bigram grammar on FIT, score held-out metrics on EVAL."""
    rng = np.random.default_rng(seed)
    roles_fit = induce_roles_ward(fit_seqs, K=K, min_freq=min_freq, v_max=v_max)
    roles_eval = induce_roles_ward(eval_seqs, K=K, min_freq=min_freq, v_max=v_max)

    R = K + 1  # role K = <RARE>
    BOS = R
    EOS = R

    # Estimate FIT role unigrams & bigrams (with BOS and EOS)
    uni = np.full(R, 0.5, dtype=float)
    bi = np.full((R + 1, R + 1), 0.5, dtype=float)  # row BOS=R for start, col EOS=R for end
    for s in fit_seqs:
        if not s:
            continue
        rs = [roles_fit.get(u, K) for u in s]
        for r in rs:
            uni[r] += 1.0
        bi[BOS, rs[0]] += 1.0
        for a, b in zip(rs, rs[1:]):
            bi[a, b] += 1.0
        bi[rs[-1], EOS] += 1.0

    log_p_uni = np.log2(uni / uni.sum())
    # Normalize bigram transitions per conditioning state (BOS -> 0..R-1; r -> 0..R where R is EOS)
    log_p_bi = np.zeros_like(bi)
    log_p_bi[BOS, :R] = np.log2(bi[BOS, :R] / bi[BOS, :R].sum())
    for r in range(R):
        log_p_bi[r, :] = np.log2(bi[r, :] / bi[r, :].sum())

    # 1. Held-out Predictive Fit (Delta H in bits/unit) & 2. Order-Sensitive Frame Completeness (OFC)
    h_uni_num = 0.0
    h_bi_num = 0.0
    n_tok = 0
    # Unigram baseline also needs sentence-length (EOS) probability to be apples-to-apples!
    # Cleanest exact comparison: evaluate internal token transitions P(r_t | r_{t-1}) vs P(r_t) + BOS->r_1 vs P(r_1)
    # Using exact normalized next-token distribution (excluding EOS from both unigram and bigram H, while keeping EOS in OFC!)
    bi_tok = bi[:R + 1, :R]
    log_p_bi_tok = np.log2(bi_tok / bi_tok.sum(axis=1, keepdims=True))

    ofc_wins = []
    eval_sub = eval_seqs
    if len(eval_sub) > 2500:
        idx_s = rng.choice(len(eval_sub), size=2500, replace=False)
        eval_sub = [eval_sub[i] for i in idx_s]

    for s in eval_seqs:
        if not s:
            continue
        rs = [roles_fit.get(u, K) for u in s]
        prev = BOS
        for r in rs:
            h_uni_num -= float(log_p_uni[r])
            h_bi_num -= float(log_p_bi_tok[prev, r])
            prev = r
            n_tok += 1

    for s in eval_sub:
        if len(s) < min_ofc_len:
            continue
        rs = [roles_fit.get(u, K) for u in s]
        # Skip degenerate all-identical role sequences (e.g. all <RARE>)
        if len(set(rs)) < 2:
            continue

        def seq_ll(seq_r):
            ll = float(log_p_bi[BOS, seq_r[0]])
            for a, b in zip(seq_r, seq_r[1:]):
                ll += float(log_p_bi[a, b])
            ll += float(log_p_bi[seq_r[-1], EOS])
            return ll

        ll_real = seq_ll(rs)
        wins = 0.0
        arr = np.array(rs, dtype=int)
        for _ in range(20):
            perm = rng.permutation(arr)
            ll_p = seq_ll(perm)
            if ll_real > ll_p + 1e-9:
                wins += 1.0
            elif abs(ll_real - ll_p) <= 1e-9:
                wins += 0.5
        ofc_wins.append(wins / 20.0)

    dh_role = (h_uni_num - h_bi_num) / max(1, n_tok)
    ofc = float(np.mean(ofc_wins)) if ofc_wins else 0.5

    # 3. Cross-Half Role Stability (ARI & NMI on shared frequent units)
    shared = sorted(set(roles_fit) & set(roles_eval))
    if len(shared) >= 10:
        la = [roles_fit[u] for u in shared]
        lb = [roles_eval[u] for u in shared]
        ari_sp = adjusted_rand_index(la, lb)
        nmi_sp = normalized_mutual_info(la, lb)
    else:
        ari_sp, nmi_sp = 0.0, 0.0

    # 4. Gold POS Agreement (when gold_map provided)
    nmi_gold, ari_gold = 0.0, 0.0
    if gold_map is not None:
        g_shared = [u for u in roles_fit if u in gold_map]
        if len(g_shared) >= 10:
            rf = [roles_fit[u] for u in g_shared]
            rg = [gold_map[u] for u in g_shared]
            nmi_gold = normalized_mutual_info(rf, rg)
            ari_gold = adjusted_rand_index(rf, rg)

    return {
        "dh_role": round(dh_role, 5),
        "ofc": round(ofc, 4),
        "n_ofc_sents": int(len(ofc_wins)),
        "ari_split": round(ari_sp, 4),
        "nmi_split": round(nmi_sp, 4),
        "n_shared": int(len(shared)),
        "nmi_gold": round(nmi_gold, 4),
        "ari_gold": round(ari_gold, 4),
    }


def shuffle_within_seqs(seqs: list[list[str]], rng: np.random.Generator) -> list[list[str]]:
    out = []
    for s in seqs:
        if len(s) <= 1:
            out.append(list(s))
        else:
            idx = rng.permutation(len(s))
            out.append([s[i] for i in idx])
    return out


def eval_cell_with_null(
    fit_word_seqs: list[list[str]],
    eval_word_seqs: list[list[str]],
    unit_mode: str,
    sent_mode: str,
    gold_map: dict[str, int] | None = None,
    n_null: int = 30,
    seed: int = 145,
) -> dict:
    min_f, v_max = (5, 300) if unit_mode == "U1" else ((20, 60) if unit_mode == "U2" else (10, 180))
    min_ofc = 3 if sent_mode == "S3" else 4

    fit_u = transform_sequences(fit_word_seqs, unit_mode, sent_mode)
    eval_u = transform_sequences(eval_word_seqs, unit_mode, sent_mode)
    obs = fit_and_score_pair(fit_u, eval_u, K=7, min_freq=min_f, v_max=v_max, min_ofc_len=min_ofc, gold_map=gold_map if unit_mode == "U1" else None, seed=seed)

    rng = np.random.default_rng(seed + 1000)
    null_dh, null_ofc, null_ari, null_gold = [], [], [], []
    for k in range(n_null):
        fs = shuffle_within_seqs(fit_u, rng)
        es = shuffle_within_seqs(eval_u, rng)
        r = fit_and_score_pair(fs, es, K=7, min_freq=min_f, v_max=v_max, min_ofc_len=min_ofc, gold_map=gold_map if unit_mode == "U1" else None, seed=seed + 2000 + k)
        null_dh.append(r["dh_role"])
        null_ofc.append(r["ofc"])
        null_ari.append(r["ari_split"])
        null_gold.append(r["nmi_gold"])

    def zscore(val, arr):
        mu, sd = float(np.mean(arr)), float(np.std(arr))
        return round((val - mu) / max(sd, 1e-5), 2), round(mu, 4), round(sd, 4)

    z_fit, mu_fit, _ = zscore(obs["dh_role"], null_dh)
    z_ofc, mu_ofc, _ = zscore(obs["ofc"], null_ofc)
    z_ari, mu_ari, _ = zscore(obs["ari_split"], null_ari)
    z_gold, mu_gold, _ = zscore(obs["nmi_gold"], null_gold)

    out = {
        "obs": obs,
        "null_unit": {"dh_mean": mu_fit, "ofc_mean": mu_ofc, "ari_mean": mu_ari, "gold_mean": mu_gold},
        "z_unit": {"fit": z_fit, "ofc": z_ofc, "ari": z_ari, "gold": z_gold},
    }

    # Diagnostic word-preserving shuffle for subword-in-line cells (U2+S1, U3+S1)
    if unit_mode in ("U2", "U3") and sent_mode in ("S1", "S2"):
        wp_dh, wp_ofc = [], []
        for k in range(15):
            fw_s = shuffle_within_seqs(fit_word_seqs, rng)
            ew_s = shuffle_within_seqs(eval_word_seqs, rng)
            fu_s = transform_sequences(fw_s, unit_mode, sent_mode)
            eu_s = transform_sequences(ew_s, unit_mode, sent_mode)
            r = fit_and_score_pair(fu_s, eu_s, K=7, min_freq=min_f, v_max=v_max, min_ofc_len=min_ofc, seed=seed + 5000 + k)
            wp_dh.append(r["dh_role"])
            wp_ofc.append(r["ofc"])
        z_wp_fit, mu_wp_fit, _ = zscore(obs["dh_role"], wp_dh)
        z_wp_ofc, mu_wp_ofc, _ = zscore(obs["ofc"], wp_ofc)
        out["word_preserving_null"] = {"dh_mean": mu_wp_fit, "ofc_mean": mu_wp_ofc, "z_fit": z_wp_fit, "z_ofc": z_wp_ofc}
    return out


def build_timm_copy_corpus(line_lens: list[int], n_words: int = 35000, seed: int = 145) -> list[list[str]]:
    """Simple local copy-and-vary line generator without grammatical sentence frames."""
    rng = np.random.default_rng(seed)
    # 600 base pseudo-words
    alpha = list("acdehiklnopqrsty")
    vocab = ["".join(rng.choice(alpha, size=int(rng.integers(3, 7)))) for _ in range(600)]
    buf = list(rng.choice(vocab, size=40))
    lines = []
    tot = 0
    for L in line_lens:
        if tot >= n_words:
            break
        line = []
        for _ in range(L):
            if rng.random() < 0.70:
                base = buf[int(rng.integers(0, len(buf)))]
                # 1-char local edit half the time
                if rng.random() < 0.45 and len(base) >= 3:
                    pos = int(rng.integers(0, len(base)))
                    w = base[:pos] + rng.choice(alpha) + base[pos + 1:]
                else:
                    w = base
            else:
                w = vocab[int(rng.integers(0, len(vocab)))]
            line.append(w)
            buf.append(w)
            if len(buf) > 50:
                buf.pop(0)
        lines.append(line)
        tot += L
    return lines


def main():
    line_lens, para_lens = get_voynich_skeleton_lengths()
    lang_paths = {
        "latin_proiel": RAW11 / "UD_Latin-PROIEL/la_proiel-ud-train.conllu",
        "italian_isdt": RAW11 / "UD_Italian-ISDT/it_isdt-ud-train.conllu",
        "english_ewt": RAW11 / "UD_English-EWT/en_ewt-ud-train.conllu",
    }

    langs = {}
    for nm, p in lang_paths.items():
        sw, sp = load_conllu(p, max_words=35000)
        # Majority gold UPOS per word type
        w_pos_c: dict[str, Counter] = {}
        for s_w, s_p in zip(sw, sp):
            for w, pos in zip(s_w, s_p):
                w_pos_c.setdefault(w, Counter())[pos] += 1
        gmap = {w: cnt.most_common(1)[0][0] for w, cnt in w_pos_c.items()}
        flat = [w for s in sw for w in s][:35000]
        langs[nm] = {
            "S_nat": sw,
            "S1": pour_onto_lengths(flat, line_lens),
            "S2": pour_onto_lengths(flat, para_lens),
            "gold": gmap,
        }
        print(f"Loaded {nm}: {len(flat)} words, {len(sw)} nat sents, {len(langs[nm]['S1'])} lines, {len(langs[nm]['S2'])} paras")

    # Build NC-BAG-OF-WORDS (English EWT with each line & nat sentence shuffled once)
    rng_nc = np.random.default_rng(999)
    nc_bow = {
        "S_nat": shuffle_within_seqs(langs["english_ewt"]["S_nat"], rng_nc),
        "S1": shuffle_within_seqs(langs["english_ewt"]["S1"], rng_nc),
        "S2": shuffle_within_seqs(langs["english_ewt"]["S2"], rng_nc),
        "gold": langs["english_ewt"]["gold"],
    }
    timm_lines = build_timm_copy_corpus(line_lens, n_words=35000, seed=145)

    cells = [
        ("U1+S_nat", "U1", "S_nat"),
        ("U1+S1", "U1", "S1"),
        ("U1+S2", "U1", "S2"),
        ("U2+S1", "U2", "S1"),
        ("U2+S3", "U2", "S3"),
        ("U3+S1", "U3", "S1"),
        ("U3+S3", "U3", "S3"),
    ]

    results = {"cells": {}, "certified_cells": [], "nc_timm": None}
    print("\n=== ROUND 145 (23b) BLIND CONTROL CERTIFICATION ===")
    for cid, um, sm in cells:
        print(f"\n--- Cell {cid} ---")
        cell_res = {"langs": {}, "nc_bow": None, "certified": False}
        n_lang_pass = 0
        src_key = "S1" if sm == "S3" else sm
        for li, nm in enumerate(lang_paths):
            seqs = langs[nm][src_key]
            # Interleaved even/odd split (matches H1)
            fit_s = seqs[0::2]
            eval_s = seqs[1::2]
            r = eval_cell_with_null(fit_s, eval_s, um, sm, gold_map=langs[nm]["gold"], n_null=30, seed=145 + li * 17)
            cell_res["langs"][nm] = r
            obs = r["obs"]
            zu = r["z_unit"]
            ok_fit = (obs["dh_role"] >= 0.04 and zu["fit"] >= 3.0)
            ok_ofc = (obs["ofc"] >= 0.58 and zu["ofc"] >= 3.0)
            ok_ari = (obs["ari_split"] >= 0.15 and zu["ari"] >= 3.0)
            ok_gold = True if um != "U1" else (obs["nmi_gold"] >= 0.15 and zu["gold"] >= 3.0)
            l_pass = ok_fit and ok_ofc and ok_ari and ok_gold
            if l_pass:
                n_lang_pass += 1
            wp_str = ""
            if "word_preserving_null" in r:
                wp = r["word_preserving_null"]
                wp_str = f" | WP_null: z_fit={wp['z_fit']:+.1f} z_ofc={wp['z_ofc']:+.1f}"
            g_str = f" gold={obs['nmi_gold']:.3f}(z={zu['gold']:+.1f})" if um == "U1" else ""
            print(f"  {nm:13s}: dH={obs['dh_role']:.4f}(z={zu['fit']:+.1f}) OFC={obs['ofc']:.3f}(z={zu['ofc']:+.1f}) ARI={obs['ari_split']:.3f}(z={zu['ari']:+.1f}){g_str}{wp_str} -> {'PASS' if l_pass else 'FAIL'}")

        # NC-BAG-OF-WORDS check (applies to word-order cells U1+*)
        nc_ok = True
        if um == "U1":
            nc_seqs = nc_bow[src_key]
            rn = eval_cell_with_null(nc_seqs[0::2], nc_seqs[1::2], um, sm, gold_map=nc_bow["gold"], n_null=30, seed=777)
            cell_res["nc_bow"] = rn
            no, nz = rn["obs"], rn["z_unit"]
            nc_ok = (0.47 <= no["ofc"] <= 0.53 and abs(nz["fit"]) < 2.5 and abs(nz["ofc"]) < 2.5)
            print(f"  NC-BAG-WORDS : dH={no['dh_role']:.4f}(z={nz['fit']:+.1f}) OFC={no['ofc']:.3f}(z={nz['ofc']:+.1f}) ARI={no['ari_split']:.3f}(z={nz['ari']:+.1f}) -> {'PASS' if nc_ok else 'FAIL'}")

        certified = (n_lang_pass >= 2 and nc_ok)
        cell_res["n_lang_pass"] = n_lang_pass
        cell_res["nc_ok"] = nc_ok
        cell_res["certified"] = certified
        results["cells"][cid] = cell_res
        if certified:
            results["certified_cells"].append(cid)
        print(f"  CELL {cid} CERTIFICATION: {'CERTIFIED' if certified else 'REJECTED'} ({n_lang_pass}/3 langs, nc_ok={nc_ok})")

    # NC-TIMM-COPY diagnostic on U1+S1
    rt = eval_cell_with_null(timm_lines[0::2], timm_lines[1::2], "U1", "S1", n_null=30, seed=888)
    results["nc_timm_U1S1"] = rt
    print(f"\n  NC-TIMM-COPY (U1+S1): dH={rt['obs']['dh_role']:.4f}(z={rt['z_unit']['fit']:+.1f}) OFC={rt['obs']['ofc']:.3f}(z={rt['z_unit']['ofc']:+.1f}) ARI={rt['obs']['ari_split']:.3f}(z={rt['z_unit']['ari']:+.1f})")

    with open(OUT / "controls_145.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nCertified cells ({len(results['certified_cells'])}/{len(cells)}): {results['certified_cells']}")


if __name__ == "__main__":
    main()
