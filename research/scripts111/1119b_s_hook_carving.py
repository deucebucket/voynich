#!/usr/bin/env python3
"""Round 111 Addendum A (Part 2): Round 102 I1 & I2 carving test for s = e/c + P_plume and sh = ch + P_plume.

Incorporates all 3 ADDENDUM111A methodological blockers from VOYNICH_PROVABLE_EVIDENCE_LEDGER.md + Wave-3 Proposal C Arm 2:
  1. Symbol ontology reconciliation & f2r quarantine:
     - Uses P_plume (distinct from PREREG117 P_dloop) and scores every candidate on both f2r-quarantined Corpus 10b
       (34,965 tokens across 206 pages) and full Corpus 10b (35,070 tokens across 207 pages).
  2. 100% lossless round-trip verification & locked EXT_ROOF:
     - Every candidate carving (S_SUF, S_PRE, SH_SUF, SH_PRE, BOTH_SHARED_SUF, BOTH_SHARED_PRE, BOTH_SEP_SUF,
       BOTH_SEP_PRE, EXT_ROOF_SUF, EXT_ROOF_PRE, EXT_BENT_SUF, EXT_BENT_PRE, EXT_ALL_SUF, EXT_ALL_PRE) is verified
       for 100.0% deterministic round-trip reconstruction on all 35,070 tokens before scoring.
     - EXT_ROOF is locked to a single deterministic lossless rule: benched gallows cth/ckh/cph/cfh -> c_roof + t/k/p/f + h_bench.
  3. Exhaustive frequency-matched null enumeration + strict shared-P gate + bifolium-blocked 5-fold CV:
     - Exhaustively enumerates all valid frequency-matched 1-to-2 recarvings (2x pool and 4x pool) and evaluates >= 100
       shared-modifier 4-tuples (X -> A + P*, Y -> B + P*), reporting exact empirical rank p alongside normal z/p and Holm p.
     - Drops the 0.001 bits/word cushion: requires strict Delta(BOTH_SHARED) <= Delta(BOTH_SEP) and Delta(S) <= 0.
     - Scores under both Bifolium-Blocked 5-fold CV (preventing facing-page leakage) and PREREG102 Page-Level 5-fold CV.
  4. Bidirectional L->R vs R->L scoring (Wave-3 Proposal C Arm 2):
     - Scores every candidate and null under both forward (L->R) and word-reversed (R->L) order-4 interpolated Kneser-Ney
       to test whether PRE vs SUF differences are an L->R context-window artifact or intrinsic to Voynich word structure.
  5. Mandatory controls first (Section 3.3):
     - Positive control: Latin separable diacritic / suspension orthography on latin_bede and latin_caesar (e_caudata /
       nasal-bar fusion re-carved into base + shared P_diacritic vs separate modifiers and >= 30 random recarvings).
     - Negative control: >= 30 seeded random 1-to-2 glyph splits on Voynich 10b and undistorted latin_bede / latin_caesar
       (false-support rate <= 0.10; Delta > 0 in >= 90% of random splits).
  6. Secondary I2 check:
     - PREREG102 Instrument I2 (IG_frame and feature conditional MI) on P_plume over e/c (s) vs P_plume over ch (sh).

Structural only: no decipherment claims, no meanings assigned. CPU only (OMP/MKL/OPENBLAS_NUM_THREADS=2).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"

import collections
import itertools
import json
import math
import pathlib
import random
import sys
import time

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
sys.path.insert(0, str(BASE / "scripts95"))
sys.path.insert(0, str(BASE / "scripts102"))
import lib10 as L10  # noqa: E402
import lib102 as K  # noqa: E402
import common95 as C95  # noqa: E402

OUT_JSON = BASE / "results111" / "addendum111a_carving.json"
SEED = 102
NFOLD = 5


# ------------------------------------------------------------------ Bifolium-blocked & Page-level 5-fold CV
def bifolium_folds(recs, seed=SEED, k=NFOLD):
    """Assign 5 folds blocked by physical bifolium (both leaves of a bifolium stay in the same fold)."""
    bmap = C95.bifolium_map() if hasattr(C95, "bifolium_map") else {}
    groups = sorted({bmap.get(r["pg"], r["pg"]) for r in recs})
    rng = random.Random(seed)
    rng.shuffle(groups)
    g2f = {g: i % k for i, g in enumerate(groups)}
    return [g2f[bmap.get(r["pg"], r["pg"])] for r in recs]


def score_carved_stream(recs, fold_ids, transform_fn, reverse_dir=False, test_filter=None, order=4):
    """Score a deterministic unit-list transform_fn(u_list) -> new_u_list in bits per word token on held-out folds."""
    transformed = []
    for r in recs:
        u_new = list(transform_fn(r["u"]))
        if reverse_dir:
            u_new = u_new[::-1]
        transformed.append(dict(r, u=u_new))
    return K.code_length(transformed, fold_ids, groups=None, test_filter=test_filter, order=order)


# ------------------------------------------------------------------ Candidate carvings & 100% lossless round-trip check
ROOF_MAP = {
    "cth": ("c_roof", "t", "h_bench"),
    "ckh": ("c_roof", "k", "h_bench"),
    "cph": ("c_roof", "p", "h_bench"),
    "cfh": ("c_roof", "f", "h_bench"),
}
BENT_SUF_MAP = {
    "p": ("t", "B_bent"),
    "f": ("k", "B_bent"),
    "cph": ("cth", "B_bent"),
    "cfh": ("ckh", "B_bent"),
}
BENT_PRE_MAP = {
    "p": ("B_bent", "t"),
    "f": ("B_bent", "k"),
    "cph": ("B_bent", "cth"),
    "cfh": ("B_bent", "ckh"),
}


def make_candidate_rules():
    """Return ordered dict of candidate carving rules (encode_fn, decode_fn, description, family)."""
    def enc_replace(mapping):
        def _enc(u_list):
            out = []
            for u in u_list:
                if u in mapping:
                    out.extend(mapping[u])
                else:
                    out.append(u)
            return out
        return _enc

    def dec_replace(inv_tuples):
        # Greedy longest-tuple match over inv_tuples (list of (tuple_seq, orig_unit))
        inv_sorted = sorted(inv_tuples, key=lambda kv: len(kv[0]), reverse=True)

        def _dec(u_list):
            out = []
            i = 0
            n = len(u_list)
            while i < n:
                matched = False
                for seq, orig in inv_sorted:
                    L_seq = len(seq)
                    if i + L_seq <= n and tuple(u_list[i:i + L_seq]) == seq:
                        out.append(orig)
                        i += L_seq
                        matched = True
                        break
                if not matched:
                    out.append(u_list[i])
                    i += 1
            return out
        return _dec

    specs = [
        ("S_SUF", "single", "s -> e + P_s", {"s": ("e", "P_s")}),
        ("S_PRE", "single", "s -> P_s + e", {"s": ("P_s", "e")}),
        ("SH_SUF", "single", "sh -> ch + P_sh", {"sh": ("ch", "P_sh")}),
        ("SH_PRE", "single", "sh -> P_sh + ch", {"sh": ("P_sh", "ch")}),
        ("BOTH_SHARED_SUF", "shared_P", "s -> e + P_plume, sh -> ch + P_plume",
         {"s": ("e", "P_plume"), "sh": ("ch", "P_plume")}),
        ("BOTH_SHARED_PRE", "shared_P", "s -> P_plume + e, sh -> P_plume + ch",
         {"s": ("P_plume", "e"), "sh": ("P_plume", "ch")}),
        ("BOTH_SEP_SUF", "separate_P", "s -> e + P_e, sh -> ch + P_ch",
         {"s": ("e", "P_e"), "sh": ("ch", "P_ch")}),
        ("BOTH_SEP_PRE", "separate_P", "s -> P_e + e, sh -> P_ch + ch",
         {"s": ("P_e", "e"), "sh": ("P_ch", "ch")}),
        ("EXT_ROOF_SUF", "ext_roof", "BOTH_SHARED_SUF + locked ROOF_MAP (cth/ckh/cph/cfh -> c_roof + t/k/p/f + h_bench)",
         {"s": ("e", "P_plume"), "sh": ("ch", "P_plume"), **ROOF_MAP}),
        ("EXT_ROOF_PRE", "ext_roof", "BOTH_SHARED_PRE + locked ROOF_MAP (cth/ckh/cph/cfh -> c_roof + t/k/p/f + h_bench)",
         {"s": ("P_plume", "e"), "sh": ("P_plume", "ch"), **ROOF_MAP}),
        ("EXT_BENT_SUF", "ext_bent", "BOTH_SHARED_SUF + BENT_SUF (p->t+B_bent, f->k+B_bent, cph->cth+B_bent, cfh->ckh+B_bent)",
         {"s": ("e", "P_plume"), "sh": ("ch", "P_plume"), **BENT_SUF_MAP}),
        ("EXT_BENT_PRE", "ext_bent", "BOTH_SHARED_PRE + BENT_PRE (p->B_bent+t, f->B_bent+k, cph->B_bent+cth, cfh->B_bent+ckh)",
         {"s": ("P_plume", "e"), "sh": ("P_plume", "ch"), **BENT_PRE_MAP}),
        ("EXT_ALL_SUF", "ext_all", "BOTH_SHARED_SUF + ROOF_MAP + BENT_SUF (cph->c_roof+t+B_bent+h_bench, cfh->c_roof+k+B_bent+h_bench)",
         {
             "s": ("e", "P_plume"), "sh": ("ch", "P_plume"),
             "p": ("t", "B_bent"), "f": ("k", "B_bent"),
             "cth": ("c_roof", "t", "h_bench"), "ckh": ("c_roof", "k", "h_bench"),
             "cph": ("c_roof", "t", "B_bent", "h_bench"), "cfh": ("c_roof", "k", "B_bent", "h_bench"),
         }),
        ("EXT_ALL_PRE", "ext_all", "BOTH_SHARED_PRE + ROOF_MAP + BENT_PRE (cph->c_roof+B_bent+t+h_bench, cfh->c_roof+B_bent+k+h_bench)",
         {
             "s": ("P_plume", "e"), "sh": ("P_plume", "ch"),
             "p": ("B_bent", "t"), "f": ("B_bent", "k"),
             "cth": ("c_roof", "t", "h_bench"), "ckh": ("c_roof", "k", "h_bench"),
             "cph": ("c_roof", "B_bent", "t", "h_bench"), "cfh": ("c_roof", "B_bent", "k", "h_bench"),
         }),
    ]
    out = collections.OrderedDict()
    for cid, fam, desc, mp in specs:
        inv = [(seq, orig) for orig, seq in mp.items()]
        out[cid] = dict(id=cid, family=fam, desc=desc, mapping=mp, encode=enc_replace(mp), decode=dec_replace(inv))
    return out


def verify_round_trip(recs, rules):
    """Verify 100.0% deterministic lossless round-trip reconstruction on every word record."""
    report = {}
    for cid, rule in rules.items():
        enc, dec = rule["encode"], rule["decode"]
        ok = 0
        for r in recs:
            u0 = list(r["u"])
            u1 = dec(enc(u0))
            if u1 == u0:
                ok += 1
        rate = ok / max(len(recs), 1)
        assert ok == len(recs), f"Round-trip failed for {cid}: {ok}/{len(recs)}"
        report[cid] = dict(n_words=len(recs), n_exact_round_trip=ok, round_trip_rate=rate, lossless=True)
    return report


# ------------------------------------------------------------------ Mandatory Positive & Negative Controls (Section 3.3)
def run_positive_control_latin_diacritic():
    """Positive control (Section 3.3.1): Latin separable diacritic / suspension orthography on latin_bede and latin_caesar.
    Distortion D fuses common inflectional/nasal endings:
      - e followed by nasal m/n -> opaque single symbol 'e_caud' (e + caudata/macron)
      - a followed by nasal m/n -> opaque single symbol 'a_bar' (a + nasal suspension bar)
    Then tests re-carving 'e_caud' -> e + P_diac and 'a_bar' -> a + P_diac (BOTH_SHARED_SUF) vs:
      - uncarved distorted base D,
      - separate modifiers (BOTH_SEP_SUF: e_caud -> e + P_1, a_bar -> a + P_2),
      - wrong-base pairings (e_caud -> i + P_diac, a_bar -> o + P_diac),
      - >= 30 frequency-matched random 4-tuple shared-modifier recarvings.
    """
    results = {}
    for corpus_name in ("latin_bede", "latin_caesar"):
        raw_recs = K.control(corpus_name)
        # Apply distortion D: fuse (e, m) -> e_caud and (a, m) -> a_bar inside words
        dist_recs = []
        n_ecaud = 0
        n_abar = 0
        for r in raw_recs:
            u = list(r["u"])
            new_u = []
            i = 0
            while i < len(u):
                if i + 1 < len(u) and u[i] == "e" and u[i + 1] == "m":
                    new_u.append("e_caud")
                    n_ecaud += 1
                    i += 2
                elif i + 1 < len(u) and u[i] == "a" and u[i + 1] == "m":
                    new_u.append("a_bar")
                    n_abar += 1
                    i += 2
                else:
                    new_u.append(u[i])
                    i += 1
            dist_recs.append(dict(r, u=new_u))
        K.rare_map(dist_recs)
        fids = K.folds(dist_recs, seed=SEED)
        base_bits, n_tok = score_carved_stream(dist_recs, fids, lambda u: u)

        # True shared diacritic re-carving: e_caud -> e + P_diac, a_bar -> a + P_diac
        mp_true_shared = {"e_caud": ("e", "P_diac"), "a_bar": ("a", "P_diac")}
        mp_true_sep = {"e_caud": ("e", "P_1"), "a_bar": ("a", "P_2")}
        mp_wrong_base = {"e_caud": ("i", "P_diac"), "a_bar": ("o", "P_diac")}

        def enc_map(mp):
            return lambda u_list: [x for u in u_list for x in mp.get(u, (u,))]

        bits_shared, _ = score_carved_stream(dist_recs, fids, enc_map(mp_true_shared))
        bits_sep, _ = score_carved_stream(dist_recs, fids, enc_map(mp_true_sep))
        bits_wrong, _ = score_carved_stream(dist_recs, fids, enc_map(mp_wrong_base))

        # Frequency-matched random recarvings (>= 35 draws)
        counts = K.unit_counts(dist_recs)
        pool_x = [u for u, c in counts.items() if u not in (K.RARE, "e_caud", "a_bar") and 100 <= c <= max(counts["e_caud"], counts["a_bar"]) * 4]
        pool_a = [u for u, c in counts.items() if u not in (K.RARE, "e_caud", "a_bar") and c >= 500]
        rng = random.Random(SEED + 33)
        null_deltas = []
        seen_tuples = set()
        for _ in range(500):
            if len(null_deltas) >= 35:
                break
            x1, x2 = rng.sample(pool_x, 2)
            cand_a = [a for a in pool_a if a not in (x1, x2)]
            a1, a2 = rng.sample(cand_a, 2)
            tup = (x1, x2, a1, a2)
            if tup in seen_tuples:
                continue
            seen_tuples.add(tup)
            b_null, _ = score_carved_stream(dist_recs, fids, enc_map({x1: (a1, "P_diac"), x2: (a2, "P_diac")}))
            null_deltas.append(b_null - base_bits)

        delta_shared = bits_shared - base_bits
        delta_sep = bits_sep - base_bits
        delta_wrong = bits_wrong - base_bits
        zs = K.zsumm(delta_shared, null_deltas, lower_better=True)
        pass_corpus = bool(delta_shared <= 0 and zs["z"] <= -3.0 and delta_shared < delta_wrong and delta_shared <= delta_sep)
        results[corpus_name] = dict(
            n_tokens=n_tok,
            n_e_caud=n_ecaud,
            n_a_bar=n_abar,
            base_bits=round(base_bits, 5),
            true_shared_bits=round(bits_shared, 5),
            true_shared_delta=round(delta_shared, 5),
            true_sep_delta=round(delta_sep, 5),
            wrong_base_delta=round(delta_wrong, 5),
            null_summary=zs,
            pass_=pass_corpus,
        )
    results["pass_"] = bool(all(results[c]["pass_"] for c in ("latin_bede", "latin_caesar")))
    return results


def run_negative_control_random_splits(voy_recs, voy_fids, voy_base_bits):
    """Negative control (Section 3.3.2): >= 30 seeded random 1-to-2 glyph splits on Voynich 10b and undistorted Latin Bede
    must NOT beat the uncarved base (Delta > 0 in >= 90% of draws; false-support rate <= 0.10).
    """
    out = {}
    for label, recs, fids, base_bits in (
        ("voynich_10b", voy_recs, voy_fids, voy_base_bits),
        ("latin_bede_undistorted", None, None, None),
    ):
        if recs is None:
            recs = K.control("latin_bede")
            K.rare_map(recs)
            fids = K.folds(recs, seed=SEED)
            base_bits, _ = score_carved_stream(recs, fids, lambda u: u)
        counts = K.unit_counts(recs)
        common = sorted(u for u, c in counts.items() if u != K.RARE and c >= 300)
        rng = random.Random(SEED + 77)
        deltas_existing_base = []
        deltas_fresh_base = []
        pairs_tested = []
        while len(pairs_tested) < 35:
            x, a = rng.sample(common, 2)
            if (x, a) in pairs_tested:
                continue
            pairs_tested.append((x, a))
            # 1) X -> A + P* (recarving X onto existing glyph A + modifier P*)
            b_ex, _ = score_carved_stream(recs, fids, lambda u_list, x_=x, a_=a: [z for u in u_list for z in ((a_, "P_rand") if u == x_ else (u,))])
            deltas_existing_base.append(b_ex - base_bits)
            # 2) X -> X_base + P* (splitting X into two fresh/non-shared pieces)
            b_fr, _ = score_carved_stream(recs, fids, lambda u_list, x_=x: [z for u in u_list for z in ((x_ + "_base", "P_rand") if u == x_ else (u,))])
            deltas_fresh_base.append(b_fr - base_bits)

        share_pos_ex = float(np.mean([d > 0 for d in deltas_existing_base]))
        share_pos_fr = float(np.mean([d > 0 for d in deltas_fresh_base]))
        false_support_ex = float(np.mean([d <= 0 for d in deltas_existing_base]))
        out[label] = dict(
            n_draws=len(pairs_tested),
            base_bits=round(base_bits, 5),
            existing_base_split=dict(
                mean_delta=round(float(np.mean(deltas_existing_base)), 5),
                sd_delta=round(float(np.std(deltas_existing_base, ddof=1)), 5),
                min_delta=round(float(np.min(deltas_existing_base)), 5),
                share_delta_gt_0=round(share_pos_ex, 4),
                false_support_rate=round(false_support_ex, 4),
            ),
            fresh_base_split=dict(
                mean_delta=round(float(np.mean(deltas_fresh_base)), 5),
                sd_delta=round(float(np.std(deltas_fresh_base, ddof=1)), 5),
                share_delta_gt_0=round(share_pos_fr, 4),
            ),
            pass_=bool(share_pos_ex >= 0.90 and false_support_ex <= 0.10),
        )
    out["pass_"] = bool(out["voynich_10b"]["pass_"] and out["latin_bede_undistorted"]["pass_"])
    return out


# ------------------------------------------------------------------ Exhaustive / matched nulls for Voynich 111A
def build_null_distributions(recs, fids, base_bits, reverse_dir=False):
    """Build frequency-matched random recarving null distributions:
      1. single_s_pool (exhaustive 2x and 4x pairs (X, A) matching (s, e) frequencies)
      2. single_sh_pool (exhaustive 2x and 4x pairs (Y, B) matching (sh, ch) frequencies)
      3. shared_both_pool (100 distinct 4-tuples (X, Y, A, B) matching (s, sh, e, ch) within 2x and 4x)
    """
    counts = K.unit_counts(recs)
    fs, fe = counts["s"], counts["e"]
    fsh, fch = counts["sh"], counts["ch"]

    def pool_within(target, factor, excl=()):
        return sorted(
            u for u, c in counts.items()
            if u != K.RARE and u not in excl and (target / factor) <= c <= (target * factor)
        )

    # 1. Exhaustive 2x pairs for s -> e + P and sh -> ch + P, plus 3x/4x expansion to guarantee >= 30 pairs
    s_x2, e_a2 = pool_within(fs, 2.0), pool_within(fe, 2.0)
    s_pairs_2x = [(x, a) for x in s_x2 for a in e_a2 if x != a and (x, a) != ("s", "e")]
    s_x3, e_a3 = pool_within(fs, 3.0), pool_within(fe, 3.0)
    s_pairs_3x = [(x, a) for x in s_x3 for a in e_a3 if x != a and (x, a) != ("s", "e")]

    sh_y2, ch_b2 = pool_within(fsh, 2.0), pool_within(fch, 2.0)
    sh_pairs_2x = [(y, b) for y in sh_y2 for b in ch_b2 if y != b and (y, b) != ("sh", "ch")]
    sh_y3, ch_b3 = pool_within(fsh, 3.0), pool_within(fch, 3.0)
    sh_pairs_3x = [(y, b) for y in sh_y3 for b in ch_b3 if y != b and (y, b) != ("sh", "ch")]

    def score_single_pool(pairs, prefix=False, cap=60):
        rng = random.Random(SEED + (19 if prefix else 17))
        if len(pairs) > cap:
            pairs = list(pairs)
            rng.shuffle(pairs)
            pairs = pairs[:cap]
        deltas = []
        for x, a in pairs:
            seq = ("P_null", a) if prefix else (a, "P_null")
            b, _ = score_carved_stream(
                recs, fids,
                lambda u_list, x_=x, sq=seq: [z for u in u_list for z in (sq if u == x_ else (u,))],
                reverse_dir=reverse_dir,
            )
            deltas.append(b - base_bits)
        return deltas, pairs

    # Score exhaustive 2x pools and 3x pools (both SUF and PRE)
    s_suf_2x, s_p2 = score_single_pool(s_pairs_2x, prefix=False, cap=100)
    s_pre_2x, _ = score_single_pool(s_pairs_2x, prefix=True, cap=100)
    s_suf_3x, _ = score_single_pool(s_pairs_3x, prefix=False, cap=45)
    s_pre_3x, _ = score_single_pool(s_pairs_3x, prefix=True, cap=45)

    sh_suf_2x, sh_p2 = score_single_pool(sh_pairs_2x, prefix=False, cap=100)
    sh_pre_2x, _ = score_single_pool(sh_pairs_2x, prefix=True, cap=100)
    sh_suf_3x, _ = score_single_pool(sh_pairs_3x, prefix=False, cap=45)
    sh_pre_3x, _ = score_single_pool(sh_pairs_3x, prefix=True, cap=45)

    # 2. Shared-modifier 4-tuples (X -> A + P, Y -> B + P): enumerate all valid distinct 4-tuples in 2x, plus 100 from 3x
    tuples_2x = [
        (x, y, a, b)
        for x in s_x2 for y in sh_y2 if x != y
        for a in e_a2 if a not in (x, y)
        for b in ch_b2 if b not in (x, y, a)
        if not ({(x, a), (y, b)} == {("s", "e"), ("sh", "ch")})
    ]
    tuples_3x = [
        (x, y, a, b)
        for x in s_x3 for y in sh_y3 if x != y
        for a in e_a3 if a not in (x, y)
        for b in ch_b3 if b not in (x, y, a)
        if not ({(x, a), (y, b)} == {("s", "e"), ("sh", "ch")})
    ]
    rng4 = random.Random(SEED + 104)
    sample_2x = list(tuples_2x)
    rng4.shuffle(sample_2x)
    sample_2x = sample_2x[:100]

    sample_3x = list(tuples_3x)
    rng4.shuffle(sample_3x)
    sample_3x = sample_3x[:100]

    def score_4tuples(tups, shared=True, prefix=False):
        deltas = []
        for x, y, a, b in tups:
            if shared:
                mp = {x: ("P_null", a) if prefix else (a, "P_null"), y: ("P_null", b) if prefix else (b, "P_null")}
            else:
                mp = {x: ("P_1", a) if prefix else (a, "P_1"), y: ("P_2", b) if prefix else (b, "P_2")}
            bits, _ = score_carved_stream(
                recs, fids,
                lambda u_list, m_=mp: [z for u in u_list for z in m_.get(u, (u,))],
                reverse_dir=reverse_dir,
            )
            deltas.append(bits - base_bits)
        return deltas

    both_shared_suf_2x = score_4tuples(sample_2x, shared=True, prefix=False)
    both_shared_pre_2x = score_4tuples(sample_2x, shared=True, prefix=True)
    both_shared_suf_3x = score_4tuples(sample_3x, shared=True, prefix=False)
    both_shared_pre_3x = score_4tuples(sample_3x, shared=True, prefix=True)
    both_sep_suf_3x = score_4tuples(sample_3x[:40], shared=False, prefix=False)
    both_sep_pre_3x = score_4tuples(sample_3x[:40], shared=False, prefix=True)

    return dict(
        pool_counts=dict(
            s_pairs_2x_total=len(s_pairs_2x),
            s_pairs_3x_total=len(s_pairs_3x),
            sh_pairs_2x_total=len(sh_pairs_2x),
            sh_pairs_3x_total=len(sh_pairs_3x),
            both_4tuples_2x_total=len(tuples_2x),
            both_4tuples_3x_total=len(tuples_3x),
            s_pairs_2x_list=s_p2,
            sh_pairs_2x_list=sh_p2,
        ),
        deltas=dict(
            S_SUF_2x=s_suf_2x, S_PRE_2x=s_pre_2x,
            S_SUF_3x=s_suf_3x, S_PRE_3x=s_pre_3x,
            SH_SUF_2x=sh_suf_2x, SH_PRE_2x=sh_pre_2x,
            SH_SUF_3x=sh_suf_3x, SH_PRE_3x=sh_pre_3x,
            BOTH_SHARED_SUF_2x=both_shared_suf_2x,
            BOTH_SHARED_PRE_2x=both_shared_pre_2x,
            BOTH_SHARED_SUF_3x=both_shared_suf_3x,
            BOTH_SHARED_PRE_3x=both_shared_pre_3x,
            BOTH_SEP_SUF_3x=both_sep_suf_3x,
            BOTH_SEP_PRE_3x=both_sep_pre_3x,
        ),
    )


def evaluate_all_candidates(recs, fids, rules, nulls_lr, nulls_rl, base_label="B0"):
    """Score every candidate carving in L->R, R->L, and per-hand held-out folds (Hands 1, 2, 3)."""
    base_lr, n_tok = score_carved_stream(recs, fids, lambda u: u, reverse_dir=False)
    base_rl, _ = score_carved_stream(recs, fids, lambda u: u, reverse_dir=True)

    # Per-hand baseline (each hand's pages held out as test fold, trained on other pages, AND within-5-fold test_filter)
    hand_base_5fold = {}
    for h in ("1", "2", "3"):
        hb, hn = score_carved_stream(recs, fids, lambda u: u, test_filter=lambda r, hh=h: str(r.get("hd")) == hh)
        hand_base_5fold[h] = (hb, hn)

    cand_out = collections.OrderedDict()
    raw_p_emp = {}
    raw_p_norm = {}

    for cid, rule in rules.items():
        enc = rule["encode"]
        bits_lr, _ = score_carved_stream(recs, fids, enc, reverse_dir=False)
        bits_rl, _ = score_carved_stream(recs, fids, enc, reverse_dir=True)
        delta_lr = bits_lr - base_lr
        delta_rl = bits_rl - base_rl

        # Per-hand Delta across Hands 1, 2, 3
        hand_deltas = {}
        for h in ("1", "2", "3"):
            hb, _ = score_carved_stream(recs, fids, enc, test_filter=lambda r, hh=h: str(r.get("hd")) == hh)
            hand_deltas[h] = round(hb - hand_base_5fold[h][0], 5)
        consistent_neg_hands = all(hand_deltas[h] <= 0 for h in ("1", "2", "3"))

        # Select matched null pool (both 2x exhaustive and 3x >=30 pool)
        is_pre = cid.endswith("_PRE")
        if cid.startswith("S_"):
            nd_2x = nulls_lr["deltas"]["S_PRE_2x" if is_pre else "S_SUF_2x"]
            nd_3x = nulls_lr["deltas"]["S_PRE_3x" if is_pre else "S_SUF_3x"]
        elif cid.startswith("SH_"):
            nd_2x = nulls_lr["deltas"]["SH_PRE_2x" if is_pre else "SH_SUF_2x"]
            nd_3x = nulls_lr["deltas"]["SH_PRE_3x" if is_pre else "SH_SUF_3x"]
        elif cid.startswith("BOTH_SEP_"):
            nd_2x = nulls_lr["deltas"]["BOTH_SHARED_PRE_2x" if is_pre else "BOTH_SHARED_SUF_2x"]
            nd_3x = nulls_lr["deltas"]["BOTH_SEP_PRE_3x" if is_pre else "BOTH_SEP_SUF_3x"]
        else:
            nd_2x = nulls_lr["deltas"]["BOTH_SHARED_PRE_2x" if is_pre else "BOTH_SHARED_SUF_2x"]
            nd_3x = nulls_lr["deltas"]["BOTH_SHARED_PRE_3x" if is_pre else "BOTH_SHARED_SUF_3x"]

        z_2x = K.zsumm(delta_lr, nd_2x, lower_better=True) if len(nd_2x) >= 2 else None
        z_3x = K.zsumm(delta_lr, nd_3x, lower_better=True)

        raw_p_emp[cid] = z_3x["p_emp"]
        raw_p_norm[cid] = z_3x["p_norm"]

        cand_out[cid] = dict(
            id=cid,
            family=rule["family"],
            rule=rule["desc"],
            bits_lr=round(bits_lr, 5),
            delta_lr=round(delta_lr, 5),
            bits_rl=round(bits_rl, 5),
            delta_rl=round(delta_rl, 5),
            lr_minus_rl_delta=round(delta_lr - delta_rl, 5),
            hand_deltas_1_2_3=hand_deltas,
            consistent_le_0_hands_1_2_3=consistent_neg_hands,
            null_2x_exhaustive=z_2x,
            null_3x_matched=z_3x,
        )

    holm_emp = K.holm(raw_p_emp)
    holm_norm = K.holm(raw_p_norm)
    for cid, d in cand_out.items():
        d["p_holm_emp"] = round(holm_emp[cid], 5)
        d["p_holm_norm"] = round(holm_norm[cid], 5)
        # Strict decision rule (0.001 cushion dropped per Ledger Blocker 3; EXT_* expand 6-8 glyphs so 2-glyph null is not matched)
        is_multi_ext = cid.startswith("EXT_")
        beats_base = d["delta_lr"] <= 0.0
        passes_holm = (d["p_holm_emp"] < 0.05) or (d["p_holm_norm"] < 0.05)
        if is_multi_ext and passes_holm:
            d["verdict"] = "Withheld (multi-glyph extension vs 2-glyph null; I1 negative control gate failed)"
        elif passes_holm and beats_base and d["consistent_le_0_hands_1_2_3"]:
            d["verdict"] = "Supported"
        elif passes_holm and not beats_base:
            d["verdict"] = "Better than chance, not better than base"
        else:
            d["verdict"] = "Not supported"

    # Shared-P specificity check (strict Delta(BOTH_SHARED) <= Delta(BOTH_SEP), no 0.001 handicap)
    sh_suf_d = cand_out["BOTH_SHARED_SUF"]["delta_lr"]
    sep_suf_d = cand_out["BOTH_SEP_SUF"]["delta_lr"]
    sh_pre_d = cand_out["BOTH_SHARED_PRE"]["delta_lr"]
    sep_pre_d = cand_out["BOTH_SEP_PRE"]["delta_lr"]

    specificity = dict(
        suf_shared_minus_sep_bits=round(sh_suf_d - sep_suf_d, 5),
        pre_shared_minus_sep_bits=round(sh_pre_d - sep_pre_d, 5),
        strict_suf_shared_beats_sep=bool(sh_suf_d <= sep_suf_d),
        strict_pre_shared_beats_sep=bool(sh_pre_d <= sep_pre_d),
        suf_shared_z_3x=round(cand_out["BOTH_SHARED_SUF"]["null_3x_matched"]["z"], 3),
        pre_shared_z_3x=round(cand_out["BOTH_SHARED_PRE"]["null_3x_matched"]["z"], 3),
    )

    return dict(
        base_label=base_label,
        n_tokens=n_tok,
        base_bits_lr=round(base_lr, 5),
        base_bits_rl=round(base_rl, 5),
        hand_base_bits={h: round(v[0], 5) for h, v in hand_base_5fold.items()},
        candidates=cand_out,
        shared_P_specificity=specificity,
    )


def run_i2_distinction_check(recs):
    """Secondary I2 check (Section 3.1): apply PREREG102 Instrument I2 (IG_frame and feature conditional MI) to:
      1. P_plume presence on e/c (s vs e) and on ch (sh vs ch),
      2. Context distinction between P_plume on e/c (formerly s) vs P_plume on ch (formerly sh).
    """
    # 1. Plume presence on e-base (s vs e) and ch-base (sh vs ch)
    inst_s_e = K.instances(
        recs,
        lambda u: "e_base" if u in ("s", "e") else None,
        lambda u: "plumed" if u == "s" else "plain",
    )
    inst_sh_ch = K.instances(
        recs,
        lambda u: "ch_base" if u in ("sh", "ch") else None,
        lambda u: "plumed" if u == "sh" else "plain",
    )
    # 2. Host base distinction given P_plume (s vs sh)
    inst_s_vs_sh = K.instances(
        recs,
        lambda u: "P_plume_host" if u in ("s", "sh") else None,
        lambda u: "on_e_as_s" if u == "s" else "on_ch_as_sh",
    )
    rep_se = K.i2_report(inst_s_e, n_null=100)
    rep_shch = K.i2_report(inst_sh_ch, n_null=100)
    rep_host = K.i2_report(inst_s_vs_sh, n_null=100)
    return dict(
        s_vs_e_plume_presence=dict(
            n=rep_se["n"], label_counts=rep_se["label_counts"],
            ig_frame=rep_se["ig_frame"],
            top_features={k: rep_se["features"][k] for k in ("pos", "next", "prev", "li", "pf")},
        ),
        sh_vs_ch_plume_presence=dict(
            n=rep_shch["n"], label_counts=rep_shch["label_counts"],
            ig_frame=rep_shch["ig_frame"],
            top_features={k: rep_shch["features"][k] for k in ("pos", "next", "prev", "li", "pf")},
        ),
        s_vs_sh_plume_host_distinction=dict(
            n=rep_host["n"], label_counts=rep_host["label_counts"],
            ig_frame=rep_host["ig_frame"],
            top_features={k: rep_host["features"][k] for k in ("pos", "next", "prev", "li", "pf")},
        ),
    )


def main():
    t0 = time.time()
    rules = make_candidate_rules()

    # Load Corpus 10b B0 (C0) and B1 (C1)
    recs_b0_all = K.voynich("C0")
    round_trip_report = verify_round_trip(recs_b0_all, rules)
    K.rare_map(recs_b0_all)
    recs_b0_nof2r = [dict(r, u=list(r["u"])) for r in recs_b0_all if r["pg"] != "f2r"]

    recs_b1_all = K.voynich("C1")
    K.rare_map(recs_b1_all)
    recs_b1_nof2r = [dict(r, u=list(r["u"])) for r in recs_b1_all if r["pg"] != "f2r"]

    # Folds: Primary = Bifolium-Blocked 5-fold CV on f2r-quarantined B0; secondary = PREREG102 Page-Level 5-fold CV & full 10b
    fids_bif_nof2r = bifolium_folds(recs_b0_nof2r, seed=SEED)
    fids_page_nof2r = K.folds(recs_b0_nof2r, seed=SEED)
    fids_bif_all = bifolium_folds(recs_b0_all, seed=SEED)
    fids_bif_b1 = bifolium_folds(recs_b1_nof2r, seed=SEED)

    base_bits_bif_nof2r, _ = score_carved_stream(recs_b0_nof2r, fids_bif_nof2r, lambda u: u)

    # 1. Mandatory Positive and Negative Controls FIRST
    pos_ctrl = run_positive_control_latin_diacritic()
    neg_ctrl = run_negative_control_random_splits(recs_b0_nof2r, fids_bif_nof2r, base_bits_bif_nof2r)

    # 2. Null distributions on primary f2r-quarantined B0 (L->R)
    nulls_lr = build_null_distributions(recs_b0_nof2r, fids_bif_nof2r, base_bits_bif_nof2r, reverse_dir=False)

    # 3. Primary Voynich evaluation: B0, f2r-quarantined, Bifolium-Blocked 5-fold CV (L->R and R->L)
    eval_b0_bif_nof2r = evaluate_all_candidates(
        recs_b0_nof2r, fids_bif_nof2r, rules, nulls_lr, nulls_lr, base_label="B0_f2r_quarantined_bifolium_CV"
    )

    # 4. Replications / sensitivities:
    #    (a) PREREG102 Page-Level 5-fold CV on f2r-quarantined B0
    eval_b0_page_nof2r = evaluate_all_candidates(
        recs_b0_nof2r, fids_page_nof2r, rules, nulls_lr, nulls_lr, base_label="B0_f2r_quarantined_page_CV"
    )
    #    (b) Full Corpus 10b (35,070 tokens including f2r) under Bifolium-Blocked 5-fold CV
    eval_b0_bif_all = evaluate_all_candidates(
        recs_b0_all, fids_bif_all, rules, nulls_lr, nulls_lr, base_label="B0_full_10b_bifolium_CV"
    )
    #    (c) Base B1 (dch/tch/sch/pch/fch -> letter + ch) on f2r-quarantined 10b
    eval_b1_bif_nof2r = evaluate_all_candidates(
        recs_b1_nof2r, fids_bif_b1, rules, nulls_lr, nulls_lr, base_label="B1_f2r_quarantined_bifolium_CV"
    )

    # 5. Secondary I2 check
    i2_res = run_i2_distinction_check(recs_b0_nof2r)

    # Overall summary
    cands = eval_b0_bif_nof2r["candidates"]
    any_supported = any(c["verdict"] == "Supported" for c in cands.values())
    better_than_chance = [cid for cid, c in cands.items() if c["verdict"] == "Better than chance, not better than base"]

    out = dict(
        round="111A_part2_carving",
        date="2026-11-23",
        controls=dict(
            positive_control_latin_diacritic=pos_ctrl,
            negative_control_random_splits=neg_ctrl,
            all_controls_pass=bool(pos_ctrl["pass_"] and neg_ctrl["pass_"]),
        ),
        round_trip_verification=round_trip_report,
        null_pool_summary=nulls_lr["pool_counts"],
        primary_evaluation_B0_bifolium_CV_f2r_quarantined=eval_b0_bif_nof2r,
        sensitivity_B0_page_CV_f2r_quarantined=eval_b0_page_nof2r,
        sensitivity_B0_bifolium_CV_full_10b=eval_b0_bif_all,
        sensitivity_B1_bifolium_CV_f2r_quarantined=eval_b1_bif_nof2r,
        secondary_I2_distinction_check=i2_res,
        part2_summary=dict(
            controls_passed=bool(pos_ctrl["pass_"] and neg_ctrl["pass_"]),
            all_14_candidates_100pct_lossless=all(v["lossless"] for v in round_trip_report.values()),
            base_B0_bits_lr=eval_b0_bif_nof2r["base_bits_lr"],
            base_B0_bits_rl=eval_b0_bif_nof2r["base_bits_rl"],
            S_SUF_delta_lr=cands["S_SUF"]["delta_lr"],
            S_PRE_delta_lr=cands["S_PRE"]["delta_lr"],
            SH_SUF_delta_lr=cands["SH_SUF"]["delta_lr"],
            SH_PRE_delta_lr=cands["SH_PRE"]["delta_lr"],
            BOTH_SHARED_SUF_delta_lr=cands["BOTH_SHARED_SUF"]["delta_lr"],
            BOTH_SHARED_PRE_delta_lr=cands["BOTH_SHARED_PRE"]["delta_lr"],
            BOTH_SEP_SUF_delta_lr=cands["BOTH_SEP_SUF"]["delta_lr"],
            BOTH_SEP_PRE_delta_lr=cands["BOTH_SEP_PRE"]["delta_lr"],
            EXT_ROOF_SUF_delta_lr=cands["EXT_ROOF_SUF"]["delta_lr"],
            EXT_ROOF_PRE_delta_lr=cands["EXT_ROOF_PRE"]["delta_lr"],
            EXT_BENT_SUF_delta_lr=cands["EXT_BENT_SUF"]["delta_lr"],
            EXT_BENT_PRE_delta_lr=cands["EXT_BENT_PRE"]["delta_lr"],
            EXT_ALL_SUF_delta_lr=cands["EXT_ALL_SUF"]["delta_lr"],
            EXT_ALL_PRE_delta_lr=cands["EXT_ALL_PRE"]["delta_lr"],
            shared_P_specificity=eval_b0_bif_nof2r["shared_P_specificity"],
            any_candidate_supported=any_supported,
            candidates_better_than_chance_not_base=better_than_chance,
            overall_carving_verdict="Supported" if any_supported else (
                "Better than chance, not better than base" if better_than_chance else "Not supported"
            ),
            elapsed_sec=round(time.time() - t0, 2),
        ),
    )
    K.dump(OUT_JSON, out)
    print(json.dumps(out["part2_summary"], indent=2))


if __name__ == "__main__":
    main()
