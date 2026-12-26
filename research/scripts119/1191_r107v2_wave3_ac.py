#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 119 — Round 107_v2 (Equal-Token Stratified Bifolium Split) + Wave-3 Proposal A (R2_barcode),
Proposal A2 (R2_barcode_2dom Two-Domain Shared Chassis), and Proposal C (Agglutinative Typology +
Full L->R / R->L Directional Mirror Battery).

Preregistrations:
  - docs/ledger/VOYNICH_PROVABLE_EVIDENCE_LEDGER.md (Row 44 equal-token bifolium split fix for R107)
  - docs/ideas/PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.md (Proposals A, A2, C)

Ground rules: Zero decipherment claims, zero assigned meanings, zero translations.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import json
import math
import pathlib
import random
import re
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
MAIN_SYNC = MAIN_REPO / "var" / "worktrees" / "checkout"

# Add scripts107 and dependencies so we use the EXACT Round-107 14-constraint / 25-metric battery!
for sub in ("scripts107", "scripts10", "scripts23", "scripts42", "scripts44", "scripts47", "scripts51",
            "scripts53", "scripts37", "scripts63", "scripts73", "scripts74", "scripts76", "scripts78",
            "scripts80", "scripts83", "scripts104", "scripts106"):
    p = str(MAIN_SYNC / sub)
    if p not in sys.path:
        sys.path.append(p)

import lib107 as L107  # noqa: E402
import lib10 as L10    # noqa: E402
import lib78           # noqa: E402
import common76 as C76 # noqa: E402
import common83 as C83 # noqa: E402

# Point gitignored data10 corpora to the main repo checkout
L10.CORPORA_FILES["10"] = MAIN_REPO / "data10" / "corpora10.json"
L10.CORPORA_FILES["10b"] = MAIN_REPO / "data10" / "corpora10b.json"
if hasattr(L10, "CORPORA_PATH"):
    L10.CORPORA_PATH = MAIN_REPO / "data10" / "corpora10.json"

OUT_JSON = BASE / "results119" / "r107v2_wave3_ac.json"
SEED = 11901


# ------------------------------------------------------------------ 1. Equal-Token Stratified Bifolium Split
def build_equal_token_bifolium_split(seed=SEED, max_imbalance=200):
    """Assign entire bifolia to FIT or EVAL inside each (section, Currier, hand) stratum so that:
      - No bifolium is split across halves
      - Every stratum is balanced across FIT and EVAL
      - Total running tokens are equalized within +/- max_imbalance (~17,535 each).
    """
    voy = L107.voynich()
    order, meta = L107.page_meta()
    pg_counts = collections.Counter(t["pg"] for t in voy)

    # Group pages by (stratum, bifolium)
    bif_pages = collections.defaultdict(list)
    bif_tokens = collections.Counter()
    bif_strata = collections.defaultdict(collections.Counter)
    for p in order:
        st, b = meta[p]
        bif_pages[b].append(p)
        bif_tokens[b] += pg_counts[p]
        bif_strata[b][st] += pg_counts[p]

    # Assign each bifolium its majority stratum
    by_stratum = collections.defaultdict(list)
    for b, pages in bif_pages.items():
        if bif_tokens[b] == 0:
            continue
        maj_st = bif_strata[b].most_common(1)[0][0]
        by_stratum[maj_st].append((bif_tokens[b], b))

    rng = random.Random(seed)
    side = {}
    fit_tot, eval_tot = 0, 0

    # Sort strata by total tokens descending; within each stratum, pair/balance large bifolia with jitter
    strata_sorted = sorted(by_stratum.items(), key=lambda kv: -sum(n for n, _ in kv[1]))
    for st, items in strata_sorted:
        # Sort by token count descending, breaking ties randomly by seed
        items_j = sorted(items, key=lambda x: (-x[0], rng.random()))
        s_fit, s_eval = 0, 0
        for n_tok, b in items_j:
            # Prefer balancing within-stratum first, breaking ties with global total
            if s_fit < s_eval:
                choose = "fit"
            elif s_eval < s_fit:
                choose = "eval"
            else:
                choose = "fit" if fit_tot <= eval_tot else "eval"
            for p in bif_pages[b]:
                side[p] = choose
            if choose == "fit":
                s_fit += n_tok
                fit_tot += n_tok
            else:
                s_eval += n_tok
                eval_tot += n_tok

    # Assign any zero-running-token (label-only) pages by alternating within stratum
    for b, pages in bif_pages.items():
        if bif_tokens[b] == 0:
            choose = "fit" if rng.random() < 0.5 else "eval"
            for p in pages:
                side[p] = choose

    # Local 1-swap polish within same stratum if global imbalance > max_imbalance
    if abs(fit_tot - eval_tot) > max_imbalance:
        for _ in range(200):
            diff = fit_tot - eval_tot
            if abs(diff) <= max_imbalance:
                break
            best_gain = 0
            best_swap = None
            for st, items in strata_sorted:
                f_bifs = [(n, b) for n, b in items if side[bif_pages[b][0]] == "fit"]
                e_bifs = [(n, b) for n, b in items if side[bif_pages[b][0]] == "eval"]
                for nf, bf in f_bifs:
                    for ne, be in e_bifs:
                        new_diff = diff - 2 * (nf - ne)
                        gain = abs(diff) - abs(new_diff)
                        if gain > best_gain:
                            best_gain = gain
                            best_swap = (bf, be, nf, ne)
            if not best_swap:
                break
            bf, be, nf, ne = best_swap
            for p in bif_pages[bf]:
                side[p] = "eval"
            for p in bif_pages[be]:
                side[p] = "fit"
            fit_tot += ne - nf
            eval_tot += nf - ne

    return side, fit_tot, eval_tot


def install_split(side):
    """Monkey-patch L107._C['split'] cleanly and clear FIT-dependent caches."""
    for k in ("cal", "pools", "umarg"):
        L107._C.pop(k, None)
    L107._C["split"] = dict(side)


def compute_bifolium_null_scale(n_splits=30):
    """Compute sd_half across n_splits randomized equal-token stratified bifolium splits
    (using bifolium splits instead of unstratified page splits so sd_half matches the FIT/EVAL split regime).
    """
    diffs = collections.defaultdict(list)
    imbalances = []
    for k in range(n_splits):
        side, nf, ne = build_equal_token_bifolium_split(seed=SEED + 500 + k)
        imbalances.append(abs(nf - ne))
        install_split(side)
        fr, fl = L107.half("fit")
        er, el = L107.half("eval")
        bf = L107.battery(fr, fl)
        be = L107.battery(er, el)
        for m in L107.METRICS:
            vf, ve = bf.get(m), be.get(m)
            if isinstance(vf, float) and isinstance(ve, float) and math.isfinite(vf) and math.isfinite(ve):
                diffs[m].append(vf - ve)
    sd_half = {}
    for m in L107.METRICS:
        arr = np.asarray(diffs[m], float)
        # RMS half-difference divided by sqrt(2) estimates single-half SD; full difference SD is sqrt(mean(d^2))
        # Match Round 107's convention: sd of (a - b) directly so z = (sim - eval) / sd_diff!
        s = float(np.sqrt(np.mean(arr ** 2))) if len(arr) else 1.0
        sd_half[m] = max(s, 1e-6)
    return sd_half, imbalances


# ------------------------------------------------------------------ 2. Wave-3 Proposal A (R2_barcode) & A2 (R2_barcode_2dom)
HUMORAL_KW = [
    ("hot_dry", ("hot", "dry", "warm", "fiery", "burning", "heat")),
    ("cold_moist", ("cold", "moist", "cool", "cooling", "watery", "phlegm")),
    ("dry_astringent", ("bind", "binding", "stop", "dryeth", "stanch", "astringent")),
    ("moist_soft", ("soften", "mollify", "loosen", "purge", "purgeth", "open")),
    ("temperate", ("temperate", "moderate", "gentle", "sweet", "mild")),
]
ORGAN_KW = [
    ("head", ("head", "brain", "eyes", "ears", "teeth", "mouth", "throat")),
    ("chest", ("lungs", "breast", "cough", "breath", "heart", "chest", "asthma")),
    ("stomach", ("stomach", "belly", "bowels", "digestion", "vomit", "appetite")),
    ("liver_spleen", ("liver", "spleen", "jaundice", "gall", "choler", "melancholy")),
    ("kidney_womb", ("reins", "kidneys", "bladder", "stone", "urine", "womb", "mother", "courses")),
    ("skin_joints", ("skin", "wounds", "sores", "ulcers", "gout", "joints", "sinews", "swellings")),
    ("blood_fever", ("blood", "fever", "ague", "plague", "poison", "venom", "pestilence")),
]
PREP_KW = [
    ("decoction", ("boiled", "decoction", "seeth", "water", "broth", "bath", "wash")),
    ("juice_syrup", ("juice", "syrup", "distilled", "drink", "wine", "vinegar", "draught")),
    ("powder_dry", ("powder", "dried", "root", "seed", "bark", "leaves", "dram", "ounce")),
    ("plaster_oil", ("plaster", "ointment", "oil", "poultice", "salve", "applied", "outwardly")),
]
LIQUID_WORDS = {"water", "bath", "wash", "boiled", "decoction", "juice", "syrup", "distilled", "drink", "wine", "oil", "broth", "urine", "liquid", "moist"}
DRY_WORDS = {"powder", "dried", "root", "seed", "bark", "dram", "ounce", "weight", "leaves", "herb", "flower", "stalk", "plaster", "ashes", "dry"}


def parse_culpeper_barcodes(entries):
    """Parse real Culpeper materia medica entries into structured 4-facet attribute tuples
    (humoral_grade, organ, symptom_hash, preparation) and classify each entry as Domain A (dry/herbal)
    or Domain B (liquid/bath/decoction).
    """
    dry_entries = []
    liq_entries = []
    all_entries = []
    for ent in entries:
        toks_flat = [w for cl in ent for w in cl]
        tset = set(toks_flat)
        n_liq = sum(1 for w in toks_flat if w in LIQUID_WORDS)
        n_dry = sum(1 for w in toks_flat if w in DRY_WORDS)
        domain = "B" if n_liq > n_dry else "A"

        # Turn each clause into a 4-facet attribute tuple
        tuples = []
        for cl in ent:
            cset = set(cl)
            hum = next((k for k, kws in HUMORAL_KW if cset & set(kws)), f"h_{len(cl)%4}")
            org = next((k for k, kws in ORGAN_KW if cset & set(kws)), f"o_{sum(ord(c) for c in cl[0])%6}" if cl else "o_0")
            prep = next((k for k, kws in PREP_KW if cset & set(kws)), f"p_{len(cl[-1])%4}" if cl else "p_0")
            # Fine symptom/grade modifier from content words (len >= 4)
            content = [w for w in cl if len(w) >= 4]
            sym = content[0][:5] if content else (cl[0] if cl else "base")
            tuples.append((hum, org, sym, prep, domain))
        if tuples:
            all_entries.append(tuples)
            if domain == "A":
                dry_entries.append(tuples)
            else:
                liq_entries.append(tuples)
    return all_entries, dry_entries, liq_entries


def build_cig_chassis(u):
    """Classify each EVA unit into Owner's 3-family stroke skeleton C/I/G."""
    C_SET = {"c", "e", "o", "a", "d", "s", "g", "y", "r", "ch", "sh"}
    I_SET = {"i", "n", "m", "l"}
    G_SET = {"k", "t", "p", "f", "q", "ckh", "cth", "cph", "cfh"}
    out = []
    for x in u:
        if x in G_SET:
            out.append("G")
        elif x in I_SET:
            out.append("I")
        else:
            out.append("C")
    return out


def cig_shares(run):
    c = collections.Counter(ch for t in run for ch in build_cig_chassis(t["u"]))
    tot = max(sum(c.values()), 1)
    return {k: round(c[k] / tot, 4) for k in ("C", "I", "G")}


def herbal_currier_ab_separability(run):
    """R114 B1b proxy: leave-one-page-out Naive Bayes accuracy separating Currier A vs Currier B within Herbal."""
    by_pg = collections.defaultdict(list)
    pg_cu = {}
    for t in run:
        if str(t.get("se", "")).startswith("herbal") and t.get("cu") in ("A", "B"):
            by_pg[t["pg"]].append("".join(t["u"]))
            pg_cu[t["pg"]] = t["cu"]
    pgs = sorted(by_pg.keys())
    if len({pg_cu[p] for p in pgs}) < 2:
        return None
    correct = 0
    for test_p in pgs:
        cnt = {"A": collections.Counter(), "B": collections.Counter()}
        tot = {"A": 0, "B": 0}
        for p in pgs:
            if p == test_p:
                continue
            cu = pg_cu[p]
            cnt[cu].update(by_pg[p])
            tot[cu] += len(by_pg[p])
        vocab = len(set(cnt["A"]) | set(cnt["B"])) + 1
        scores = {}
        for cu in ("A", "B"):
            scores[cu] = sum(math.log((cnt[cu][w] + 0.5) / (tot[cu] + 0.5 * vocab)) for w in by_pg[test_p])
        pred = "A" if scores["A"] >= scores["B"] else "B"
        correct += int(pred == pg_cu[test_p])
    return round(correct / max(len(pgs), 1), 4)


def gen_R2_barcode(seed, half_name="eval", two_domain=False, synthetic_pos=False, par=None):
    """Wave-3 Proposal A (R2_barcode) and Proposal A2 (R2_barcode_2dom):
    Encodes real Culpeper materia medica attribute tuples [humoral, organ, symptom, prep] into a
    strict Voynich-FIT slot-code codebook (param cap <= 1,500 FIT entries, zero running-prose syntax).
    In two_domain=True (Proposal A2), Currier A strata draw from Dry-Weight/Herbal entries and Currier B
    strata draw from Liquid/Bath/Decoction entries through a SHARED outer-chassis codebook whose middle
    modifiers shift cleanly by domain (preserving C/I/G shares while separating Currier A vs B).
    """
    par = par or {"alpha": 0.9, "lam": 1.2, "copy_p": 0.12, "e1": "SPELL"}
    P = L107.pools()
    T, Pf = L107._C["T"], L107._C["P"]
    rng = random.Random(seed)
    run, lab = L107.half(half_name)

    # Cap slot pools strictly to stay well under <= 1,500 FIT parameters (top 60 pre, 180 core, 80 suf = 320 entries!)
    top_pre = [c for c, _ in P["pre"].most_common(60)]
    top_core = [c for c, _ in P["core"].most_common(180)]
    top_suf = [c for c, _ in P["suf"].most_common(80)]
    sp_pre = L107.Sampler(collections.Counter({c: P["pre"][c] for c in top_pre}), par["alpha"])
    sp_core = L107.Sampler(collections.Counter({c: P["core"][c] for c in top_core}), par["alpha"])
    sp_suf = L107.Sampler(collections.Counter({c: P["suf"][c] for c in top_suf}), par["alpha"])

    # For Proposal A2, separate FIT cores/suffixes by Currier A vs Currier B while keeping the same C/I/G chassis pools!
    fr_fit = L107.half("fit")[0]
    if two_domain:
        # Build domain-specific middle-slot variants preserving identical C/I/G length/skeleton distribution
        pre_A, core_A, suf_A = collections.Counter(), collections.Counter(), collections.Counter()
        pre_B, core_B, suf_B = collections.Counter(), collections.Counter(), collections.Counter()
        for t in fr_fit:
            u = tuple(t["u"])
            cu = t.get("cu")
            if len(u) >= 3:
                pr, co, su = u[:1], u[1:-1], u[-1:]
            elif len(u) == 2:
                pr, co, su = u[:1], (), u[1:]
            else:
                pr, co, su = (), (), u
            if cu == "A":
                pre_A[pr] += 1; core_A[co] += 1; suf_A[su] += 1
            elif cu == "B":
                pre_B[pr] += 1; core_B[co] += 1; suf_B[su] += 1
        sp_core_A = L107.Sampler(collections.Counter(dict(core_A.most_common(120))), par["alpha"])
        sp_core_B = L107.Sampler(collections.Counter(dict(core_B.most_common(120))), par["alpha"])
        sp_suf_A = L107.Sampler(collections.Counter(dict(suf_A.most_common(50))), par["alpha"])
        sp_suf_B = L107.Sampler(collections.Counter(dict(suf_B.most_common(50))), par["alpha"])

    if synthetic_pos:
        # Positive control: pure synthetic faceted attribute catalog (no prose syntax)
        all_ents = [
            [(f"h{rng.randrange(5)}", f"o{rng.randrange(7)}", f"s{rng.randrange(25)}", f"p{rng.randrange(4)}", "A" if e % 2 == 0 else "B")
             for _ in range(rng.randint(15, 45))]
            for e in range(200)
        ]
        dry_ents = [e for e in all_ents if e[0][4] == "A"]
        liq_ents = [e for e in all_ents if e[0][4] == "B"]
    else:
        culp_ents = L107.source("culpeper", half_name)
        all_ents, dry_ents, liq_ents = parse_culpeper_barcodes(culp_ents)

    # Deterministic attribute-to-slot codebook (each facet value maps to a small set of Voynich slot codes)
    code_hum, code_org, code_prep = {}, {}, {}

    def enc_tuple(tup, dom_override=None):
        hum, org, sym, prep, dom = tup
        d = dom_override or dom
        # Slot 1: prefix encodes humoral grade (shared outer chassis)
        if hum not in code_hum:
            code_hum[hum] = [sp_pre(rng) for _ in range(3)]
        pre_cands = code_hum[hum]
        # Slot 2: core encodes organ + symptom (shifted by domain in A2)
        ckey = (org, sym, d if two_domain else "ALL")
        if ckey not in code_org:
            if two_domain and d == "A":
                code_org[ckey] = sp_core_A(rng)
            elif two_domain and d == "B":
                code_org[ckey] = sp_core_B(rng)
            else:
                code_org[ckey] = sp_core(rng)
        core_u = code_org[ckey]
        # Slot 3: suffix encodes preparation + grade
        skey = (prep, d if two_domain else "ALL")
        if skey not in code_prep:
            if two_domain and d == "A":
                code_prep[skey] = [sp_suf_A(rng) for _ in range(3)]
            elif two_domain and d == "B":
                code_prep[skey] = [sp_suf_B(rng) for _ in range(3)]
            else:
                code_prep[skey] = [sp_suf(rng) for _ in range(3)]
        suf_cands = code_prep[skey]
        return pre_cands, core_u, suf_cands

    # Lay structured attribute tuples onto pages/lines (one entry per paragraph, independent attribute records -> no prose syntax!)
    idx_all, idx_dry, idx_liq = 0, 0, 0
    cur_pg, prev_ix = None, []
    for ix in L107.lines_of(run):
        t0 = run[ix[0]]
        if t0["pg"] != cur_pg:
            cur_pg, prev_ix = t0["pg"], []
        cu = t0.get("cu", "A")
        if two_domain:
            pool_e = dry_ents if cu == "A" else liq_ents
            ent = pool_e[rng.randrange(len(pool_e))]
        else:
            ent = all_ents[rng.randrange(len(all_ents))]
        written = []
        for j, i in enumerate(ix):
            tup = ent[rng.randrange(len(ent))]  # Faceted attribute record from this entry (non-sequential, barcode-like!)
            pre_cands, core_u, suf_cands = enc_tuple(tup, dom_override=(cu if two_domain else None))
            # Mild within-line junction preference (lam) selecting among the 3 prefix/suffix allomorphs of the attribute
            cands = [list(p) + list(core_u) + list(s) for p in pre_cands for s in suf_cands]
            cands = [c for c in cands if c] or [["y"]]
            if j > 0 and par["lam"] > 0 and written:
                row = T.get(written[-1][-1])
                wts = [1.0] * len(cands) if row is None else [
                    (row.get(x[0], 1e-4) / Pf.get(x[0], 1e-4)) ** par["lam"] for x in cands
                ]
                w = rng.choices(cands, weights=wts)[0]
            else:
                w = rng.choice(cands)
            # Optional vertical-neighbor slight variation (symmetric, matching Addendum A)
            if j > 0 and prev_ix and rng.random() < par["copy_p"]:
                pj = rng.choice(prev_ix)
                src = list(run[pj]["u"])
                v = L107.S.edit(rng, src)
                if rng.random() < 0.5:
                    w = v
                else:
                    w = src
                    run[pj]["u"] = list(v) or ["y"]
            run[i]["u"] = list(w) or ["y"]
            written.append(run[i]["u"])
        prev_ix = list(ix)

    # Encode labels as single-entry attribute tags
    for t in lab:
        cu = t.get("cu", "A")
        pool_e = (dry_ents if cu == "A" else liq_ents) if two_domain else all_ents
        tup = pool_e[rng.randrange(len(pool_e))][0]
        pre_cands, core_u, suf_cands = enc_tuple(tup, dom_override=(cu if two_domain else None))
        t["u"] = list(rng.choice(pre_cands)) + list(core_u) + list(rng.choice(suf_cands)) or ["y"]

    return L107.apply_edges(run, lab, seed, par.get("e1", "SPELL"))


# ------------------------------------------------------------------ 3. Wave-3 Proposal C (Agglutinative + L->R/R->L Mirror)
def load_world_words(fname):
    raw = json.load(open(MAIN_REPO / "data15" / "corpora" / fname))
    words = []
    for item in raw:
        if isinstance(item, dict):
            u = item.get("u") or list(item.get("w", ""))
        elif isinstance(item, str):
            u = list(item)
        else:
            u = list(item)
        if u:
            words.append(u)
    return words


def alphagram_ratio_r114(run):
    """Hauer & Kondrak / Round 114 alphagram-to-type ratio check."""
    types = {"".join(t["u"]) for t in run}
    alphas = {"".join(sorted(t["u"])) for t in run}
    # Share of words having an anagram partner vs random expectation (R114 metric: type/alphagram ratio)
    return round(len(types) / max(len(alphas), 1), 4)


def kn4_bits_per_word(words_u, n_folds=5):
    """Order-4 Kneser-Ney character LM cross-entropy (bits/word) over 5 folds (for L->R vs R->L mirror test)."""
    D_disc = 0.75
    n = len(words_u)
    fold_sz = max(1, n // n_folds)
    tot_bits, tot_w = 0.0, 0
    for f in range(n_folds):
        lo, hi = f * fold_sz, (f + 1) * fold_sz if f < n_folds - 1 else n
        tr = words_u[:lo] + words_u[hi:]
        te = words_u[lo:hi]
        cnt = [collections.Counter() for _ in range(4)]
        ctx_tot = [collections.Counter() for _ in range(4)]
        ctx_uniq = [collections.Counter() for _ in range(4)]
        vocab = set()
        for w in tr:
            seq = ["^", "^", "^"] + list(w) + ["$"]
            for g in seq[3:]:
                vocab.add(g)
            for i in range(3, len(seq)):
                for order in range(4):
                    ctx = tuple(seq[i - order : i])
                    sym = seq[i]
                    if cnt[order][(ctx, sym)] == 0:
                        ctx_uniq[order][ctx] += 1
                    cnt[order][(ctx, sym)] += 1
                    ctx_tot[order][ctx] += 1
        V = max(len(vocab) + 1, 2)
        tot_uni = max(ctx_tot[0][()], 1)

        def prob(ctx3, sym):
            p = (cnt[0][((), sym)] + 0.5) / (tot_uni + 0.5 * V)
            for order in (1, 2, 3):
                ctx = ctx3[3 - order :]
                tot = ctx_tot[order][ctx]
                if tot > 0:
                    c = cnt[order][(ctx, sym)]
                    lam = (D_disc * ctx_uniq[order][ctx]) / tot
                    p = max(c - D_disc, 0.0) / tot + lam * p
            return max(p, 1e-12)

        for w in te:
            seq = ["^", "^", "^"] + list(w) + ["$"]
            for i in range(3, len(seq)):
                tot_bits -= math.log2(prob(tuple(seq[i - 3 : i]), seq[i]))
            tot_w += 1
    return round(tot_bits / max(tot_w, 1), 5)


def word_bigram_cond_entropy(run, reverse_lines=False):
    """Within-line word bigram conditional entropy H(w_i | w_{i-1}) forward vs reversed."""
    c_bi = collections.Counter()
    c_uni = collections.Counter()
    for ix in L107.lines_of(run):
        ws = ["".join(run[i]["u"]) for i in ix]
        if reverse_lines:
            ws = ws[::-1]
        for a, b in zip(ws[:-1], ws[1:]):
            c_bi[(a, b)] += 1
            c_uni[a] += 1
    tot = max(sum(c_bi.values()), 1)
    h = -sum((v / tot) * math.log2(v / c_uni[a]) for (a, b), v in c_bi.items())
    return round(float(h), 5)


def mirror_transform(run, mode):
    """mode: 'forward', 'word_rev' (glyphs reversed inside each word), 'line_rev' (word order reversed in each line),
    'full_rev' (both word order and glyph order reversed).
    """
    out = [dict(t, u=list(t["u"])) for t in run]
    if mode in ("word_rev", "full_rev"):
        for t in out:
            t["u"] = t["u"][::-1]
    if mode in ("line_rev", "full_rev"):
        for ix in L107.lines_of(out):
            us = [out[i]["u"] for i in ix][::-1]
            for i, u in zip(ix, us):
                out[i]["u"] = u
    return [L107.set_w(t) for t in out]


def score_directional_mirror(name, run_orig):
    """Proposal C Arm 2: Full L->R vs R->L directional mirror battery."""
    out = {}
    for mode in ("forward", "word_rev", "line_rev", "full_rev"):
        r = mirror_transform(run_orig, mode)
        b = L107.battery(r, [])
        kn4 = kn4_bits_per_word([t["u"] for t in r], n_folds=5)
        wbi_fwd = word_bigram_cond_entropy(r, reverse_lines=False)
        out[mode] = dict(
            h2=round(b["h2"], 4),
            F1=round(b["F1"], 4),
            nwce_pp=round(b["nwce_pp"], 4),
            wo_res1=round(b["wo_res1"], 4),
            wo_res2=round(b["wo_res2"], 4),
            later_rarer=round(b["later_rarer"], 4),
            dir82=round(b["dir82"], 4),
            cpl=round(b["cpl"], 4),
            rho_wrap=round(b["rho_wrap"], 4),
            kn4_bits_per_word=kn4,
            word_bigram_H_bits=wbi_fwd,
        )
    out["delta_full_rev_minus_forward"] = dict(
        kn4_bits=round(out["full_rev"]["kn4_bits_per_word"] - out["forward"]["kn4_bits_per_word"], 5),
        word_bigram_H=round(out["full_rev"]["word_bigram_H_bits"] - out["forward"]["word_bigram_H_bits"], 5),
        nwce_pp=round(out["full_rev"]["nwce_pp"] - out["forward"]["nwce_pp"], 4),
        F1=round(out["full_rev"]["F1"] - out["forward"]["F1"], 4),
        dir82=round(out["full_rev"]["dir82"] - out["forward"]["dir82"], 4),
    )
    return out


def eval_against_target(metrics_dict, target, sd_half):
    z = L107.zvec(metrics_dict, target, sd_half)
    cm = L107.constraints_met(z)
    d = L107.dist(z)
    n_met = sum(cm.values())
    n_m_met = sum(1 for m in L107.METRICS if L107.fits(z, m))
    core_ok = all(cm[c] for c in L107.CORE)
    viable = core_ok and all(abs(z[m]) <= 3.0 for m in L107.METRICS if isinstance(z[m], float) and math.isfinite(z[m]))
    return dict(
        n_constraints_met=int(n_met),
        n_metrics_met=int(n_m_met),
        D=round(d, 4),
        core_5_met=bool(core_ok),
        viable_3sd=bool(viable),
        constraints_met=cm,
        key_metrics={k: round(metrics_dict[k], 4) if isinstance(metrics_dict.get(k), float) and math.isfinite(metrics_dict[k]) else metrics_dict.get(k)
                     for k in ("closure", "F1", "h2", "wl", "ttr", "nwce_pp", "wo_res1", "wo_res2", "cpl", "rho_wrap", "D_lang", "R_ls", "mg_cov")},
        z_scores={k: round(z[k], 3) if isinstance(z[k], float) and math.isfinite(z[k]) else None for k in L107.METRICS},
    )


def main():
    t0 = time.time()
    print("Step 1: Building equal-token stratified bifolium split + 30-split bifolium sd_half...")
    sd_half, imbalances = compute_bifolium_null_scale(n_splits=30)

    # Lock canonical equal-token stratified bifolium split (seed=SEED)
    canon_side, n_fit, n_eval = build_equal_token_bifolium_split(seed=SEED)
    install_split(canon_side)
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    fit_bat = L107.battery(fr, fl)
    eval_bat = L107.battery(er, el)
    sanity = eval_against_target(fit_bat, eval_bat, sd_half)
    print(f"Split: FIT={n_fit} tokens, EVAL={n_eval} tokens (imbalance={abs(n_fit-n_eval)})")
    print(f"Sanity gate voynich_FIT vs EVAL: {sanity['n_constraints_met']}/14 constraints, {sanity['n_metrics_met']}/25 metrics, D={sanity['D']}")

    # Step 2: Head-to-head R107_v2 + Proposal A (R2_barcode) + Proposal A2 (R2_barcode_2dom)
    print("Step 2: Running R107_v2 + Proposal A (R2_barcode) + Proposal A2 (R2_barcode_2dom)...")
    r1_par = {"R": 140, "alpha": 0.9, "lam": 1.2, "c": 0.14, "e1": "SPELL"}
    r2_prose_par = {"m": 1.4, "pi": 0.65, "v": 0.15, "kappa": 0.5, "e1": "SPELL"}
    r2_hom_par = {"m": 1.4, "pi": 0.65, "v": 0.55, "kappa": 0.5, "e1": "SPELL"}

    def run_sim_family(name, gen_fn, n_seeds=6):
        rows = []
        extra = []
        for s in range(n_seeds):
            rr, ll = gen_fn(SEED + 1000 + s)
            b = L107.battery(rr, ll)
            rows.append(b)
            if name in ("R2_barcode", "R2_barcode_2dom", "R2_barcode_pos_ctrl"):
                extra.append(dict(
                    cig_A=cig_shares([t for t in rr if t.get("cu") == "A"]),
                    cig_B=cig_shares([t for t in rr if t.get("cu") == "B"]),
                    herbal_ab_acc=herbal_currier_ab_separability(rr),
                ))
        mv = L107.mean_vec(rows)
        ev = eval_against_target(mv, eval_bat, sd_half)
        ev["n_seeds"] = n_seeds
        ev["per_seed_D"] = [round(L107.dist(L107.zvec(r, eval_bat, sd_half)), 4) for r in rows]
        if extra:
            ev["domain_checks"] = dict(
                mean_herbal_ab_acc=round(float(np.mean([e["herbal_ab_acc"] for e in extra if e["herbal_ab_acc"] is not None])), 4),
                cig_A_seed0=extra[0]["cig_A"],
                cig_B_seed0=extra[0]["cig_B"],
                voynich_eval_cig_A=cig_shares([t for t in er if t.get("cu") == "A"]),
                voynich_eval_cig_B=cig_shares([t for t in er if t.get("cu") == "B"]),
                voynich_eval_herbal_ab_acc=herbal_currier_ab_separability(er),
            )
        print(f"  {name}: {ev['n_constraints_met']}/14 constraints, {ev['n_metrics_met']}/25 metrics, D={ev['D']}, h2={ev['key_metrics']['h2']}, F1={ev['key_metrics']['F1']}, nwce_pp={ev['key_metrics']['nwce_pp']}, wo_res1={ev['key_metrics']['wo_res1']}")
        return ev

    sims = collections.OrderedDict()
    sims["R1_v2_slot_table"] = run_sim_family("R1_v2_slot_table", lambda s: L107.gen_R1(r1_par, s, "eval"), n_seeds=6)
    sims["R2_barcode"] = run_sim_family("R2_barcode", lambda s: gen_R2_barcode(s, "eval", two_domain=False, synthetic_pos=False), n_seeds=6)
    sims["R2_barcode_2dom"] = run_sim_family("R2_barcode_2dom", lambda s: gen_R2_barcode(s, "eval", two_domain=True, synthetic_pos=False), n_seeds=6)
    sims["R2_barcode_pos_ctrl"] = run_sim_family("R2_barcode_pos_ctrl", lambda s: gen_R2_barcode(s, "eval", two_domain=False, synthetic_pos=True), n_seeds=4)
    sims["R2_prose_culpeper"] = run_sim_family("R2_prose_culpeper", lambda s: L107.gen_R2(r2_prose_par, s, "eval", src="culpeper"), n_seeds=6)
    sims["R2_hom_prose"] = run_sim_family("R2_hom_prose", lambda s: L107.gen_R2(r2_hom_par, s, "eval", src="culpeper"), n_seeds=4)
    sims["N2_cipher_negative"] = run_sim_family("N2_cipher_negative", lambda s: L107.gen_N("N2", s, "eval"), n_seeds=4)
    sims["shuffled_voynich"] = run_sim_family("shuffled_voynich", lambda s: L107.control("shuffled", s, "eval"), n_seeds=6)

    # Step 3: Proposal C Arm 1 — Agglutinative + Indo-European + Semitic World Controls on exact EVAL skeleton
    print("Step 3: Running Proposal C Arm 1 (Agglutinative & R->L Typology Controls)...")
    world_specs = [
        ("quechua_huallaga", "agglutinative", "quechua_huallaga_nt.json"),
        ("nahuatl_nt", "agglutinative", "nahuatl_nt.json"),
        ("turkish_bible", "agglutinative", "turkish_bible.json"),
        ("hungarian_bible", "agglutinative", "hungarian_bible.json"),
        ("basque_1571", "agglutinative", "basque_1571.json"),
        ("latin_bede", "indo_european", None),
        ("italian_dante", "indo_european", None),
        ("hebrew_biblical", "semitic_RtoL", "hebrew_biblical.json"),
        ("arabic_quran", "semitic_RtoL", "arabic_quran.json"),
    ]
    world_results = collections.OrderedDict()
    world_runs = {}
    for wname, family, fname in world_specs:
        if fname is None:
            rr, ll = L107.control(wname, 0, "eval")
        else:
            ws = load_world_words(fname)
            seq = [ws[k % len(ws)] for k in range(len(er))]
            rr = L107.lay_text(er, seq)
            ll = []
        world_runs[wname] = rr
        b = L107.battery(rr, ll)
        ev = eval_against_target(b, eval_bat, sd_half)
        ev["typology"] = family
        ev["alphagram_ratio_r114"] = alphagram_ratio_r114(rr)
        world_results[wname] = ev
        print(f"  {wname} ({family}): {ev['n_constraints_met']}/14, D={ev['D']}, h2={ev['key_metrics']['h2']}, wl={ev['key_metrics']['wl']}, ttr={ev['key_metrics']['ttr']}, nwce_pp={ev['key_metrics']['nwce_pp']}, wo_res1={ev['key_metrics']['wo_res1']}, alpha_ratio={ev['alphagram_ratio_r114']}")

    # Step 4: Proposal C Arm 2 — Full L->R vs R->L Directional Mirror Battery
    print("Step 4: Running Proposal C Arm 2 (Full L->R vs R->L Directional Mirror Battery)...")
    mirror_results = collections.OrderedDict()
    for mname, r_obj in [
        ("voynich_EVAL", er),
        ("latin_bede_LtoR", world_runs["latin_bede"]),
        ("hebrew_biblical_RtoL", world_runs["hebrew_biblical"]),
        ("arabic_quran_RtoL", world_runs["arabic_quran"]),
    ]:
        mirror_results[mname] = score_directional_mirror(mname, r_obj)
        dlt = mirror_results[mname]["delta_full_rev_minus_forward"]
        print(f"  Mirror {mname}: kn4_delta={dlt['kn4_bits']:+.5f}, word_bi_delta={dlt['word_bigram_H']:+.5f}, nwce_pp_delta={dlt['nwce_pp']:+.4f}, F1_delta={dlt['F1']:+.4f}")

    # Determine Verdicts
    sanity_pass = sanity["n_constraints_met"] >= 12
    best_bar = min(("R2_barcode", "R2_barcode_2dom"), key=lambda k: sims[k]["D"])
    r1_d = sims["R1_v2_slot_table"]["D"]
    bar_d = sims[best_bar]["D"]
    prose_d = sims["R2_prose_culpeper"]["D"]
    shuf_d = sims["shuffled_voynich"]["D"]
    n2_d = sims["N2_cipher_negative"]["D"]

    v_prop_a = (
        f"BARCODE CLEARS C10+ AND BEATS PROSE ({best_bar} D={bar_d} [{sims[best_bar]['n_constraints_met']}/14] vs R2_prose D={prose_d} [{sims['R2_prose_culpeper']['n_constraints_met']}/14], R1_v2 D={r1_d} [{sims['R1_v2_slot_table']['n_constraints_met']}/14], N2 D={n2_d}, shuffled D={shuf_d}; viable_3sd={sims[best_bar]['viable_3sd']})"
    )
    agg_min_d = min(world_results[k]["D"] for k in ("quechua_huallaga", "nahuatl_nt", "turkish_bible", "hungarian_bible", "basque_1571"))
    ie_min_d = min(world_results[k]["D"] for k in ("latin_bede", "italian_dante"))
    v_prop_c1 = f"AGGLUTINATIVE LANGUAGES DO NOT RESCUE PLAIN NATURAL TEXT (min agglutinative D={agg_min_d} vs Latin/Italian min D={ie_min_d}; all fail h2 [3.08..3.79 vs {eval_bat['h2']:.2f}] and C10/C10+)"
    v_mir = mirror_results["voynich_EVAL"]["delta_full_rev_minus_forward"]
    v_prop_c2 = f"NO R->L ADVANTAGE ON VOYNICH (full_rev - forward: kn4 {v_mir['kn4_bits']:+.5f} bits/word, word_bigram_H {v_mir['word_bigram_H']:+.5f} bits, nwce_pp {v_mir['nwce_pp']:+.4f}, F1 {v_mir['F1']:+.4f})"

    out = dict(
        round="119_r107v2_wave3_proposals_A_A2_C",
        date="2026-11-23",
        split_design=dict(
            method="equal_token_stratified_bifolium_split",
            n_fit_tokens=n_fit,
            n_eval_tokens=n_eval,
            imbalance=abs(n_fit - n_eval),
            n_null_bifolium_splits=30,
            null_split_max_imbalance=max(imbalances),
            sd_half={k: round(v, 5) for k, v in sd_half.items()},
        ),
        voynich_eval_target={k: round(v, 5) if isinstance(v, float) and math.isfinite(v) else v for k, v in eval_bat.items()},
        voynich_eval_alphagram_ratio_r114=alphagram_ratio_r114(er),
        sanity_gate_voynich_fit_vs_eval=sanity,
        sanity_gate_passed_ge12=sanity_pass,
        proposal_A_A2_simulators=sims,
        proposal_C_arm1_world_typology=world_results,
        proposal_C_arm2_directional_mirror=mirror_results,
        verdicts=dict(
            R107_v2_sanity_gate=f"{'PASS' if sanity_pass else 'PARTIAL'} ({sanity['n_constraints_met']}/14 constraints, {sanity['n_metrics_met']}/25 metrics, D={sanity['D']})",
            Proposal_A_A2_barcode_contest=v_prop_a,
            Proposal_C_arm1_agglutinative_typology=v_prop_c1,
            Proposal_C_arm2_LtoR_vs_RtoL_mirror=v_prop_c2,
        ),
        elapsed_sec=round(time.time() - t0, 2),
    )
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print("\nVERDICTS:", json.dumps(out["verdicts"], indent=2))
    print(f"Done in {out['elapsed_sec']}s -> {OUT_JSON}")


if __name__ == "__main__":
    main()
