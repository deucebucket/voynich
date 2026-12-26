#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 148 (Wave-4 Proposals J & K): Mechanistic Generators & Blind Controls Pilot.

Runs Proposal J (R144 3-slot init/med/fin + R145 U2+S3 / WP_null) and Proposal K (K=15..35 Ward
word-cluster entropy dH_2 / dH_3) on all competing generative mechanisms (M1 Compressed Shorthand,
M2 Faceted 3-Attribute Barcode, M3 Verbose Cipher) + UD natural languages + NC-BAG-WORDS BEFORE Voynich.
"""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = main_root()
WT = code_root()
OUT = WT / "results148"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(WT / "scripts144"))
c144 = importlib.import_module("144_controls")
sys.path.insert(0, str(WT / "scripts145"))
c145 = importlib.import_module("145_controls")

# Voynich-like disjoint slot vocabularies for synthetic slotted tokens (strictly structural, no meanings)
PREF_SLOTS = ["qo", "o", "ch", "sh", "d", "s", "y", "l", "k", "t", "p", "f", "ok", "ot", "ol", "or"]
MED_SLOTS = ["e", "ee", "k", "t", "ke", "te", "ch", "sh", "ckh", "cth", "he", "eo", "oa", "ai", "ed", "ek", "et", "ol"]
SUF_SLOTS = ["y", "dy", "ey", "aiin", "ain", "ol", "or", "ar", "al", "am", "in", "hy", "ky", "ty", "ly", "ry"]


# =============================================================================
# Generative Mechanisms (Matched to Voynich Line Lengths, N = 35,000 tokens)
# =============================================================================

def make_m1_compressed_shorthand(flat_words: list[str], line_lens: list[int], n_target: int = 35000, seed: int = 148) -> list[list[str]]:
    """M1: Fuse 2 consecutive natural-language words (w1, w2) into 1 slotted token [P(w1_edge) + M(w1_stem|w2_head) + S(w2_tail)]."""
    # Map frequent word-features deterministically into our 3 disjoint slot inventories
    p_map, m_map, s_map = {}, {}, {}
    out_flat = []
    # Pair consecutive words (need ~70k source words; wrap with distinct salt if source < 70k)
    src = list(flat_words)
    while len(src) < 2 * n_target + 2:
        src.extend(flat_words)
    for i in range(0, 2 * n_target, 2):
        w1, w2 = src[i], src[i + 1]
        k1 = w1[:2] if len(w1) >= 2 else w1
        k2 = (w1[-2:] + "|" + w2[:2])
        k3 = w2[-2:] if len(w2) >= 2 else w2
        if k1 not in p_map:
            p_map[k1] = PREF_SLOTS[len(p_map) % len(PREF_SLOTS)]
        if k2 not in m_map:
            # 2-unit medial code for rich ~6k type inventory
            idx = len(m_map)
            m_map[k2] = MED_SLOTS[idx % len(MED_SLOTS)] + (MED_SLOTS[(idx // len(MED_SLOTS)) % 6] if idx >= len(MED_SLOTS) else "")
        if k3 not in s_map:
            s_map[k3] = SUF_SLOTS[len(s_map) % len(SUF_SLOTS)]
        out_flat.append(p_map[k1] + m_map[k2] + s_map[k3])
    return c145.pour_onto_lengths(out_flat[:n_target], line_lens)


def make_m2_faceted_barcode(line_lens: list[int], mode: str = "topic", n_target: int = 35000, seed: int = 148) -> list[list[str]]:
    """M2: Faceted 3-attribute slot code (a_init, a_med, a_fin) where ALL 3 slots carry correlated domain state."""
    rng = np.random.default_rng(seed)
    n_topics = 8
    # Expand slot pools slightly with modifiers to hit ~5,500-6,500 types at 30k
    P_pool = PREF_SLOTS + ["qok", "qot", "och", "osh", "ych", "ysh", "dch", "tch"]  # 24
    M_pool = MED_SLOTS + ["kee", "tee", "che", "she", "eey", "eed", "kai", "tai", "kal", "tal", "kor", "tor"]  # 30
    S_pool = SUF_SLOTS + ["edy", "eey", "ody", "ainy", "aiiny", "oly", "ory", "ary"]  # 24

    # Topic-conditioned Dirichlet distributions over each of the 3 slots (all 3 slots equally informative!)
    p_top = np.zeros((n_topics, len(P_pool)))
    m_top = np.zeros((n_topics, len(M_pool)))
    s_top = np.zeros((n_topics, len(S_pool)))
    for t in range(n_topics):
        # Each topic emphasizes a distinct subset of prefixes, medials, AND suffixes equally
        p_w = np.full(len(P_pool), 0.15)
        m_w = np.full(len(M_pool), 0.15)
        s_w = np.full(len(S_pool), 0.15)
        for j in range(5):
            p_w[(t * 3 + j) % len(P_pool)] = 3.5 / (1.0 + 0.35 * j)
            m_w[(t * 4 + j) % len(M_pool)] = 3.5 / (1.0 + 0.35 * j)
            s_w[(t * 3 + j) % len(S_pool)] = 3.5 / (1.0 + 0.35 * j)
        p_top[t] = p_w / p_w.sum()
        m_top[t] = m_w / m_w.sum()
        s_top[t] = s_w / s_w.sum()

    lines = []
    tot = 0
    page_topic = 0
    for li, L in enumerate(line_lens):
        if tot >= n_target:
            break
        if li % 18 == 0:
            page_topic = int(rng.integers(0, n_topics))
        line = []
        # Local line state (Markov across tokens within line, resetting at line break!)
        cur_state = page_topic if mode == "topic" else int(rng.integers(0, n_topics))
        for pos in range(L):
            if mode == "topic":
                # 75% stay in page_topic, 25% step to neighboring topic
                st = page_topic if rng.random() < 0.75 else (page_topic + int(rng.choice([-1, 1]))) % n_topics
            else:
                # Pure within-line Markov state (resets every line break!)
                st = cur_state if rng.random() < 0.65 else (cur_state + 1) % n_topics
                cur_state = st
            pi = int(rng.choice(len(P_pool), p=p_top[st]))
            mi = int(rng.choice(len(M_pool), p=m_top[st]))
            si = int(rng.choice(len(S_pool), p=s_top[st]))
            line.append(P_pool[pi] + M_pool[mi] + S_pool[si])
        lines.append(line)
        tot += L
    return lines


def make_m3_verbose_cipher(flat_words: list[str], line_lens: list[int], unit: str = "char", homophones: int = 3, n_target: int = 35000, seed: int = 148) -> list[list[str]]:
    """M3: Verbose/template cipher expanding 1 plaintext letter (or 2-char bigram) into 1 Voynich-shaped slotted word."""
    rng = np.random.default_rng(seed)
    # Build plaintext stream of chars (or bigrams)
    text = " ".join(flat_words)
    if unit == "char":
        stream = [ch for ch in text if ch.isalpha()][:n_target]
    else:
        # 2-char non-overlapping bigrams inside words
        stream = []
        for w in flat_words:
            for i in range(0, len(w), 2):
                stream.append(w[i:i + 2])
                if len(stream) >= n_target:
                    break
            if len(stream) >= n_target:
                break

    # Assign each plaintext unit `homophones` distinct Voynich-shaped slotted codewords
    all_codewords = [p + m + s for p in PREF_SLOTS for m in MED_SLOTS for s in SUF_SLOTS]
    rng.shuffle(all_codewords)
    codebook: dict[str, list[str]] = {}
    ptr = 0
    out_flat = []
    for sym in stream:
        if sym not in codebook:
            k = min(homophones, max(1, len(all_codewords) - ptr))
            codebook[sym] = all_codewords[ptr:ptr + k] if k > 0 else [all_codewords[ptr % len(all_codewords)]]
            ptr = (ptr + k) % len(all_codewords)
        cands = codebook[sym]
        out_flat.append(cands[int(rng.integers(0, len(cands)))])
    return c145.pour_onto_lengths(out_flat[:n_target], line_lens)


# =============================================================================
# Proposal K — K=15..35 Ward Word-Cluster Entropy Evaluator (dH_2, dH_3, ARI)
# =============================================================================

def eval_proposal_k_clusters(lines: list[list[str]], ks: tuple[int, ...] = (15, 20, 25, 30, 35), n_null: int = 30, seed: int = 148) -> dict:
    """Held-out (even -> odd lines) Ward word-cluster bigram & trigram cross-entropy reduction for K in ks."""
    fit_s = [ln for ln in lines[0::2] if len(ln) >= 2]
    eval_s = [ln for ln in lines[1::2] if len(ln) >= 2]

    def score_one_k(fs, es, K: int) -> tuple[float, float, float, int]:
        rf = c145.induce_roles_ward(fs, K=K, min_freq=5, v_max=400)
        re_ = c145.induce_roles_ward(es, K=K, min_freq=5, v_max=400)
        R = K + 1  # K = <RARE>
        BOS = R
        uni = np.full(R, 0.5, dtype=float)
        bi = np.full((R + 1, R), 0.5, dtype=float)
        tri: dict[tuple[int, int], np.ndarray] = {}
        for s in fs:
            rs = [rf.get(w, K) for w in s]
            p2, p1 = BOS, BOS
            for r in rs:
                uni[r] += 1.0
                bi[p1, r] += 1.0
                key = (p2, p1)
                if key not in tri:
                    tri[key] = np.full(R, 0.25, dtype=float)
                tri[key][r] += 1.0
                p2, p1 = p1, r
        p_uni = uni / uni.sum()
        p_bi = bi / bi.sum(axis=1, keepdims=True)
        p_tri = {k: v / v.sum() for k, v in tri.items()}

        hu = hb = ht = 0.0
        ntok = 0
        for s in es:
            rs = [rf.get(w, K) for w in s]
            p2, p1 = BOS, BOS
            for r in rs:
                hu -= math.log2(float(p_uni[r]))
                pb = float(p_bi[p1, r])
                hb -= math.log2(pb)
                pt_arr = p_tri.get((p2, p1))
                pt = (0.6 * float(pt_arr[r]) + 0.4 * pb) if pt_arr is not None else pb
                ht -= math.log2(pt)
                p2, p1 = p1, r
                ntok += 1
        dh2 = (hu - hb) / max(1, ntok)
        dh3 = (hu - ht) / max(1, ntok)
        shared = sorted(set(rf) & set(re_))
        ari = c145.adjusted_rand_index([rf[w] for w in shared], [re_[w] for w in shared]) if len(shared) >= 15 else 0.0
        return dh2, dh3, ari, len(shared)

    rng = np.random.default_rng(seed)
    out = {}
    for K in ks:
        dh2, dh3, ari, n_sh = score_one_k(fit_s, eval_s, K)
        # 30-seed within-line shuffle null
        n_dh2, n_dh3 = [], []
        for s in range(n_null):
            fs_sh = c145.shuffle_within_seqs(fit_s, rng)
            es_sh = c145.shuffle_within_seqs(eval_s, rng)
            d2s, d3s, _, _ = score_one_k(fs_sh, es_sh, K)
            n_dh2.append(d2s)
            n_dh3.append(d3s)
        z2 = (dh2 - float(np.mean(n_dh2))) / max(float(np.std(n_dh2)), 1e-5)
        z3 = (dh3 - float(np.mean(n_dh3))) / max(float(np.std(n_dh3)), 1e-5)
        out[str(K)] = {
            "dh2": round(dh2, 4),
            "dh3": round(dh3, 4),
            "null_dh2": round(float(np.mean(n_dh2)), 4),
            "z_dh2": round(z2, 2),
            "z_dh3": round(z3, 2),
            "ari": round(ari, 4),
            "n_shared": int(n_sh),
        }
    return out


def eval_proposal_j_profile(lines: list[list[str]], seed: int = 148) -> dict:
    """Proposal J: R144 Arm 2 (init/med/fin) + R144 Arm 1 (n_types, order_dag, edge_nmi) + R145 (U2+S3 OFC, U2+S1 WP_null)."""
    flat = [w for s in lines for w in s]
    toks_char = [list(w) for w in flat]
    a1 = c144.compute_arm1_features(toks_char[:30000], seed=seed)
    a2 = c144.eval_positional_semantics(toks_char, min_freq=5, n_perm=100, seed=seed)
    gi, gm, gf = a2["gain_init"], a2["gain_med"], a2["gain_final"]
    if min(gi, gm, gf) > 0.005 and max(gi, gm, gf) > 0.01:
        bal = min(gi, gm, gf) / max(gi, gm, gf)
    else:
        bal = 0.0

    # R145 U2+S3 & U2+S1 WP_null (fast 15-seed check)
    r_u2s3 = c145.eval_cell_with_null(lines[0::2], lines[1::2], "U2", "S3", n_null=15, seed=seed)
    r_u2s1 = c145.eval_cell_with_null(lines[0::2], lines[1::2], "U2", "S1", n_null=10, seed=seed + 1)

    return {
        "n_types_30k": a1["n_types"],
        "h1_minus_h2": a1["h1_minus_h2"],
        "order_dag": a1["order_dag_consistency"],
        "slot_rigidity": a1["slot_rigidity"],
        "edge_nmi": a1["edge_nmi"],
        "gain_pos": a2["gain_pos"],
        "z_gain": a2["z_gain"],
        "delta_slot": a2["delta_slot"],
        "gain_init": gi,
        "gain_med": gm,
        "gain_final": gf,
        "slot_balance": round(bal, 3),
        "u2s3_ofc": r_u2s3["obs"]["ofc"],
        "u2s3_dh": r_u2s3["obs"]["dh_role"],
        "u2s1_wp_z_fit": r_u2s1["word_preserving_null"]["z_fit"],
        "u2s1_wp_z_ofc": r_u2s1["word_preserving_null"]["z_ofc"],
    }


def main():
    line_lens, _ = c145.get_voynich_skeleton_lengths()
    sw_la, _ = c145.load_conllu(ROOT / "data11/raw/UD_Latin-PROIEL/la_proiel-ud-train.conllu", max_words=80000)
    sw_it, _ = c145.load_conllu(ROOT / "data11/raw/UD_Italian-ISDT/it_isdt-ud-train.conllu", max_words=80000)
    sw_en, _ = c145.load_conllu(ROOT / "data11/raw/UD_English-EWT/en_ewt-ud-train.conllu", max_words=40000)
    flat_la = [w for s in sw_la for w in s]
    flat_it = [w for s in sw_it for w in s]
    flat_en = [w for s in sw_en for w in s]

    rng_nc = np.random.default_rng(1480)
    corpora = {
        "M1_shorthand_latin": make_m1_compressed_shorthand(flat_la, line_lens, 35000, seed=148),
        "M1_shorthand_italian": make_m1_compressed_shorthand(flat_it, line_lens, 35000, seed=149),
        "M2a_barcode_topic": make_m2_faceted_barcode(line_lens, mode="topic", n_target=35000, seed=150),
        "M2b_barcode_markov": make_m2_faceted_barcode(line_lens, mode="markov", n_target=35000, seed=151),
        "M3a_verbose_char_la": make_m3_verbose_cipher(flat_la, line_lens, unit="char", homophones=3, n_target=35000, seed=152),
        "M3a_verbose_char_it": make_m3_verbose_cipher(flat_it, line_lens, unit="char", homophones=3, n_target=35000, seed=153),
        "M3b_verbose_bigram_it": make_m3_verbose_cipher(flat_it, line_lens, unit="bigram", homophones=3, n_target=35000, seed=154),
        "NAT_latin_proiel": c145.pour_onto_lengths(flat_la[:35000], line_lens),
        "NAT_italian_isdt": c145.pour_onto_lengths(flat_it[:35000], line_lens),
        "NAT_english_ewt": c145.pour_onto_lengths(flat_en[:35000], line_lens),
        "NC_bag_of_words": c145.shuffle_within_seqs(c145.pour_onto_lengths(flat_en[:35000], line_lens), rng_nc),
    }

    print("=== WAVE-4 PROPOSALS J & K: MECHANISMS & BLIND CONTROLS ===")
    results = {}
    for i, (nm, lns) in enumerate(corpora.items()):
        j_res = eval_proposal_j_profile(lns, seed=200 + i * 11)
        k_res = eval_proposal_k_clusters(lns, ks=(15, 20, 25, 30, 35), n_null=30, seed=500 + i * 11)
        results[nm] = {"proposal_j": j_res, "proposal_k": k_res}
        k25 = k_res["25"]
        print(
            f"  {nm:22s} | types={j_res['n_types_30k']:5d} gain={j_res['gain_pos']:+.3f} "
            f"[I={j_res['gain_init']:+.3f} M={j_res['gain_med']:+.3f} F={j_res['gain_final']:+.3f}] bal={j_res['slot_balance']:.2f} "
            f"| U2S3_OFC={j_res['u2s3_ofc']:.3f} WP_z={j_res['u2s1_wp_z_fit']:+.1f} "
            f"| K25: dH2={k25['dh2']:.4f}(z={k25['z_dh2']:+.1f}) dH3={k25['dh3']:.4f} ARI={k25['ari']:.3f}"
        )

    # Check Proposal K blind separation gates
    v_la = results["M3a_verbose_char_la"]["proposal_k"]["25"]
    v_it = results["M3a_verbose_char_it"]["proposal_k"]["25"]
    sh_la = results["M1_shorthand_latin"]["proposal_k"]["25"]
    sh_it = results["M1_shorthand_italian"]["proposal_k"]["25"]
    bc_t = results["M2a_barcode_topic"]["proposal_k"]["25"]
    nc_b = results["NC_bag_of_words"]["proposal_k"]["25"]

    pc_verbose = bool(v_la["dh2"] >= 0.25 and v_la["z_dh2"] >= 10.0 and v_it["dh2"] >= 0.25 and v_it["z_dh2"] >= 10.0)
    pc_comp_low = bool(sh_la["dh2"] <= 0.12 and sh_it["dh2"] <= 0.12 and bc_t["dh2"] <= 0.12 and (min(v_la["dh2"], v_it["dh2"]) - max(sh_la["dh2"], sh_it["dh2"], bc_t["dh2"])) >= 0.15)
    nc_pass = bool(nc_b["dh2"] <= 0.01 and abs(nc_b["z_dh2"]) < 2.5)
    all_pass = bool(pc_verbose and pc_comp_low and nc_pass)

    print(f"\n  GATE PC-VERBOSE-SEPARATION: {'PASS' if pc_verbose else 'FAIL'} (la={v_la['dh2']}, it={v_it['dh2']})")
    print(f"  GATE PC-COMPRESSED-LOW-DH : {'PASS' if pc_comp_low else 'FAIL'} (sh_la={sh_la['dh2']}, sh_it={sh_it['dh2']}, bc_t={bc_t['dh2']})")
    print(f"  GATE NC-BAG-WORDS         : {'PASS' if nc_pass else 'FAIL'} (dh2={nc_b['dh2']}, z={nc_b['z_dh2']})")
    print(f"=== ALL ROUND 148 CONTROLS: {'PASS' if all_pass else 'FAIL'} ===")

    out = {
        "all_passed": all_pass,
        "gates": {"pc_verbose": pc_verbose, "pc_comp_low": pc_comp_low, "nc_bag": nc_pass},
        "corpora": results,
    }
    with open(OUT / "controls_148.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
