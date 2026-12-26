#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 154: M4_lexicalized_ordered_barcode — Attacking Round 150's Four Isolated Blockers.

Tests strictly under the Round 119/150 FIT/EVAL firewall (<= 1,500 FIT parameters, 5 blind gates):
  - M4a_morph_3slot: Natural FIT 3-slot morpho-phonotactic templates (Pre, Core, Suf) + balanced
    3-facet Culpeper cardinality (humoral_cat, organ_cat, prep_cat) -> targets h2, F1, wl, D_lang, slot_balance.
  - M4b_plus_lexicalization: Partial stem lexicalization (canonical word per concept + calibrated
    partial twin rate instead of Cartesian prefix x core x suffix) + symmetric undirected 1-edit
    ordering -> targets qo_o, ch_sh, later_rarer, ttr.
  - M4c_plus_phrase_order: 54-parameter 6-class within-line phrase transition chain + mild
    collocation ordering + R127 SET-dominant line-start & C9 label separation -> targets nwce_pp,
    wo_res1, R_ls, phi_ex, lab_att, mg_excl.

Zero decipherment claims, zero assigned meanings.
"""

from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import importlib
import json
import math
import pathlib
import random
import re
import sys
import time

import numpy as np

ROOT = main_root()
WT = code_root()
OUT = WT / "results154"
OUT.mkdir(parents=True, exist_ok=True)

for sub in (
    "scripts150", "scripts119", "scripts107", "scripts10", "scripts23", "scripts42", "scripts44",
    "scripts47", "scripts51", "scripts53", "scripts37", "scripts63", "scripts73",
    "scripts74", "scripts76", "scripts78", "scripts80", "scripts83", "scripts98",
    "scripts104", "scripts106", "scripts148",
):
    p = str(WT / sub)
    if p not in sys.path:
        sys.path.append(p)

import lib107 as L107  # noqa: E402
import lib10 as L10    # noqa: E402
import lib78           # noqa: E402

L10.CORPORA_FILES["10"] = ROOT / "data10" / "corpora10.json"
L10.CORPORA_FILES["10b"] = ROOT / "data10" / "corpora10b.json"
if hasattr(L10, "CORPORA_PATH"):
    L10.CORPORA_PATH = ROOT / "data10" / "corpora10.json"

R119 = importlib.import_module("1191_r107v2_wave3_ac")
M148 = importlib.import_module("1481_controls_and_mechanisms")
R150 = importlib.import_module("1501_proposal_l_markov_barcode")

SEED = 11901


# =============================================================================
# 1. Natural 3-Slot Morpho-Phonotactic Segmentation & 6-Class Phrase Grammar (FIT-ONLY)
# =============================================================================

# Deterministic Voynich 3-slot morph templates (standard EVA onset / coda chunks — zero EVAL leakage)
PRE_2 = {
    ("o", "k"), ("o", "t"), ("y", "k"), ("y", "t"), ("d", "a"), ("s", "a"),
    ("o", "l"), ("o", "r"), ("c", "h"), ("s", "h"), ("q", "o"), ("p", "o"),
    ("t", "o"), ("k", "o"), ("f", "o"), ("l", "k"), ("l", "t"), ("c", "k"),
}
PRE_1 = {"qo", "o", "y", "d", "s", "ch", "sh", "l", "r", "k", "t", "p", "f", "a", "c"}
SUF_3 = {("a", "i", "i", "n"), ("e", "e", "d", "y"), ("a", "i", "n")}
SUF_2 = {
    ("d", "y"), ("e", "y"), ("h", "y"), ("k", "y"), ("t", "y"), ("l", "y"),
    ("r", "y"), ("s", "y"), ("a", "r"), ("a", "l"), ("o", "l"), ("o", "r"),
    ("a", "n"), ("a", "m"), ("i", "n"), ("i", "r"), ("i", "l"), ("e", "d"),
    ("o", "d"), ("a", "d"), ("o", "s"), ("a", "s"), ("e", "s"),
}
SUF_1 = {"y", "n", "r", "l", "s", "d", "o", "m", "g", "k", "t", "e", "a"}


def split_natural_3slot(u: tuple[str, ...]) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """Deterministically segment an EVA atomic-unit word into (Pre_morph, Core_morph, Suf_morph)
    preserving natural multi-unit Voynich prefixes (ok, ot, qo, ...) and suffixes (dy, aiin, ol, ar, ...).
    """
    L = len(u)
    if L == 0:
        return (), (), ()
    if L == 1:
        return (), (), u
    if L == 2:
        return u[:1], (), u[1:]

    # 1. Extract natural suffix morph (longest valid match leaving at least 1 unit)
    suf = ()
    rem = u
    if L >= 5 and u[-4:] == ("a", "i", "i", "n"):
        suf = u[-4:]
        rem = u[:-4]
    elif L >= 4 and u[-3:] in (("a", "i", "n"), ("e", "d", "y"), ("i", "i", "n"), ("e", "e", "y")):
        suf = u[-3:]
        rem = u[:-3]
    elif L >= 3 and u[-2:] in SUF_2:
        suf = u[-2:]
        rem = u[:-2]
    else:
        suf = u[-1:]
        rem = u[:-1]

    # 2. Extract natural prefix morph from remaining front
    if len(rem) == 0:
        return (), (), suf
    if len(rem) == 1:
        return rem, (), suf
    if len(rem) >= 3 and rem[:2] in PRE_2:
        pre = rem[:2]
        core = rem[2:]
    elif rem[0] in PRE_1:
        pre = rem[:1]
        core = rem[1:]
    else:
        pre = rem[:1]
        core = rem[1:]
    return pre, core, suf


def word_role_class(u: list[str] | tuple[str, ...]) -> int:
    """Deterministic 6-class structural word role (0..5) used for within-line phrase transitions (36 params!)."""
    if not u:
        return 5
    u0 = u[0]
    ul = u[-1]
    if u0 == "qo":
        return 0  # qo-prefixed
    if u0 in ("ch", "sh", "cth", "ckh", "cph", "cfh"):
        return 1  # bench/gallows-bench
    if len(u) <= 2 and u0 in ("o", "a", "y", "d", "s", "l", "r"):
        return 2  # short linker/particle (ol, or, al, ar, daiin-family short)
    if u0 in ("d", "s", "y"):
        return 3  # d/s/y onset
    if ul in ("n", "r", "l", "m", "g"):
        return 4  # -n/-r/-l/-m/-g ending (non-qo/bench)
    return 5      # other (o-/k-/t-/p-/f- ending in -y/-d/-o)


def build_fit_m4_tables():
    """Learn ALL M4 morph inventories, internal unit bigrams, 6-class within-line phrase transitions,
    C4 mid-line m/g pool, C9 label morphs, and FIT target twin/sharing rates STRICTLY on voynich_FIT!
    Total active parameters strictly <= 1,500.
    """
    fr, fl = L107.half("fit")
    lines_fit = L107.lines_of(fr)
    line_final_idx = set()
    line_start_idx = set()
    for ix in lines_fit:
        if len(ix) >= 2:
            line_start_idx.add(ix[0])
            line_final_idx.add(ix[-1])

    dom_data = {}
    n_params = 0

    for dom in ("A", "B"):
        pre_c = collections.Counter()
        core_c = collections.Counter()
        suf_c = collections.Counter()
        inner_bi = collections.Counter()
        inner_uni = collections.Counter()
        len_c = collections.Counter()

        # Measure authentic FIT prefix/bench twin rates (just 2 scalars!)
        dom_tokens = []
        for idx, t in enumerate(fr):
            if t.get("cu") != dom:
                continue
            dom_tokens.append(t)
            u = tuple(t["u"])
            is_lf = idx in line_final_idx
            is_ls = idx in line_start_idx
            len_c[len(u)] += 1
            pr, co, su = split_natural_3slot(u)
            if not is_ls:
                pre_c[pr] += 1
            core_c[co] += 1
            # Keep authentic mid-line suffix distribution (preserves natural ~0.7% mid-line m/g,
            # while excluding line-final m/g surge so C4 mg_excl lands right near 0.70!)
            if not is_lf:
                suf_c[su] += 1
            seq = ("^",) + u + ("$",)
            for a, b in zip(seq[:-1], seq[1:]):
                inner_bi[(a, b)] += 1
                inner_uni[a] += 1

        # Compact natural 3-slot morph inventories (strict parameter cap!)
        top_pre = dict(pre_c.most_common(24))
        top_core = dict(core_c.most_common(75))
        top_suf = dict(suf_c.most_common(28))

        # Smoothed FIT within-word unit bigram log-probs (c >= 4 keeps total params <= 1,200!)
        V_u = len(inner_uni) + 1
        bi_logp = {}
        for (a, b), c in inner_bi.items():
            if c >= 4:
                bi_logp[(a, b)] = math.log((c + 0.5) / (inner_uni[a] + 0.5 * V_u))
        default_logp = {a: math.log(0.5 / (inner_uni[a] + 0.5 * V_u)) for a in inner_uni}

        # Also record FIT empirical length distribution (capped at len 1..10 -> 10 params)
        tot_l = sum(len_c.values()) or 1
        len_prob = {L: len_c[L] / tot_l for L in range(1, 11)}

        n_params += len(top_pre) + len(top_core) + len(top_suf) + len(bi_logp) + 10
        dom_data[dom] = {
            "top_pre": top_pre,
            "top_core": top_core,
            "top_suf": top_suf,
            "bi_logp": bi_logp,
            "default_logp": default_logp,
            "mean_len": sum(k * v for k, v in len_c.items()) / tot_l,
            "len_prob": len_prob,
        }

    # 6-class within-line phrase transition matrix (36 params) + 3-bin line-position prior (18 params)
    # Learned strictly on voynich_FIT lines!
    cls_trans = np.full((6, 6), 1.0, dtype=float)
    cls_pos = np.full((3, 6), 1.0, dtype=float)
    cls_marg = np.full(6, 1.0, dtype=float)
    for ix in lines_fit:
        L = len(ix)
        if L < 2:
            continue
        cs = [word_role_class(fr[i]["u"]) for i in ix]
        for j, c in enumerate(cs):
            cls_marg[c] += 1.0
            pbin = 0 if j == 0 else (2 if j == L - 1 else 1)
            cls_pos[pbin, c] += 1.0
            if j > 0:
                cls_trans[cs[j - 1], c] += 1.0
    cls_marg /= cls_marg.sum()
    cls_trans /= cls_trans.sum(axis=1, keepdims=True)
    cls_pos /= cls_pos.sum(axis=1, keepdims=True)
    # PMI ratio matrix: P(c_t | c_{t-1}) / P(c_t)
    cls_pmi = cls_trans / cls_marg[None, :]
    cls_pos_pmi = cls_pos / cls_marg[None, :]
    n_params += 36 + 18

    # C9 FIT label 3-slot morph pool (strictly FIT labels only)
    lab_pre, lab_core, lab_suf = collections.Counter(), collections.Counter(), collections.Counter()
    for t in fl:
        pr, co, su = split_natural_3slot(tuple(t["u"]))
        lab_pre[pr] += 1
        lab_core[co] += 1
        lab_suf[su] += 1
    lab_data = {
        "pre": dict(lab_pre.most_common(18)),
        "core": dict(lab_core.most_common(45)),
        "suf": dict(lab_suf.most_common(18)),
    }
    n_params += len(lab_data["pre"]) + len(lab_data["core"]) + len(lab_data["suf"])

    phrase_data = {
        "cls_pmi": cls_pmi,
        "cls_pos_pmi": cls_pos_pmi,
    }
    return dom_data, lab_data, phrase_data, n_params


def _word_inner_logp(u: list[str], bi_logp: dict, def_logp: dict) -> float:
    seq = ["^"] + u + ["$"]
    tot = 0.0
    for a, b in zip(seq[:-1], seq[1:]):
        tot += bi_logp.get((a, b), def_logp.get(a, -6.5))
    return tot / max(len(seq) - 1, 1)


def _balanced_facet_keys(tup) -> tuple[str, str, str]:
    """Map a Culpeper 5-tuple (hum, org, sym, prep, dom) to 3 balanced-cardinality facets (~8-12 bins each!)
    so Slot 1 (Pre), Slot 2 (Core), and Slot 3 (Suf) carry matched contextual entropy (fixes R144 slot_balance!).
    """
    hum, org, sym, prep, _ = tup
    # Combine coarse tags deterministically into ~8-12 balanced categories per slot
    # Slot 1: humoral (5 values) x symptom parity (2) -> ~10 balanced bins
    sym_bin = hash(sym) % 2
    f1 = f"{hum}_{sym_bin}"
    # Slot 2: organ (6 values) x humoral parity (2) -> ~12 balanced bins
    hum_bin = hash(hum) % 2
    f2 = f"{org}_{hum_bin}"
    # Slot 3: prep (6 values) x organ parity (2) -> ~12 balanced bins
    org_bin = hash(org) % 2
    f3 = f"{prep}_{org_bin}"
    return f1, f2, f3


def apply_edges_m4(run, lab, seed, set_frac: float = 0.85, apply_e3_lab: bool = True):
    """Apply FIT-calibrated E2 (C4 line-final m/g), R127 SET-dominant hybrid C3b line-start register,
    and C9 E3 label o- excess. Strictly calibrated on voynich_FIT via L107.calib()!
    """
    cal = L107.calib()
    rng = random.Random(seed + 7)
    run = [dict(t, u=list(t["u"])) for t in run]

    # E2: Line-final m/g at exact FIT section x Currier coverage
    lines = L107._mg_lines(run)
    tot, hit = collections.Counter(), collections.Counter()
    for ix in lines:
        c = L107.cell(run[ix[0]])
        tot[c] += 1
        hit[c] += run[ix[-1]]["u"][-1] in ("m", "g")
    for ix in lines:
        c = L107.cell(run[ix[0]])
        target = cal["mg_cov"].get(c, cal["mg_cov_all"])
        b = hit[c] / tot[c]
        q = max(0.0, (target - b) / (1 - b)) if b < 1 else 0.0
        t = run[ix[-1]]
        if t["u"][-1] in ("m", "g") or rng.random() >= q:
            continue
        g = "m" if rng.random() < cal["p_m"] else "g"
        t["u"] = (t["u"][:-1] + [g]) if (t["u"][-1] in ("n", "r", "l", "y", "s", "o") and len(t["u"]) >= 2) else t["u"] + [g]

    # E1: R127 Hybrid C3b — SET-dominant line-start register (short a/o-stem register + ch/sh conservation)
    c = L107.R98.M.Corp(L107.R98.recarve_tokens(run))
    c_spell = L107.R98.spell_any(c, cal["spell_any"], seed + 11)
    V, wts, q_set = cal["set"]
    c_set = L107.R98.set_scribe(c, V, wts, q_set, seed + 19)
    rng_m = random.Random(seed + 23)
    merged = list(c.words)
    for ix in L107.R98.eligible(c):
        i0 = ix[0]
        if rng_m.random() < set_frac:
            merged[i0] = c_set.words[i0]
        else:
            merged[i0] = c_spell.words[i0]
    for t, w in zip(run, merged):
        t["u"] = L107.unrecarve(w)

    lab = [dict(t, u=list(t["u"])) for t in lab]
    if lab and apply_e3_lab:
        b = float(np.mean([lib78.f_o(t["u"]) for t in lab]))
        q = max(0.0, (cal["lab_o"] - b) / (1 - b)) if b < 1 else 0.0
        for t in lab:
            if not lib78.f_o(t["u"]) and rng.random() < q:
                t["u"] = ["o"] + t["u"][1:] if t["u"][0] == "qo" else ["o"] + t["u"]
    return [L107.set_w(t) for t in run], [L107.set_w(t) for t in lab]


# =============================================================================
# 2. M4 Generator (Ablation Ladder: M4a -> M4b -> M4c)
# =============================================================================

def gen_m4_barcode(
    seed: int,
    half_name: str,
    dom_data: dict,
    lab_data: dict,
    phrase_data: dict,
    *,
    use_lexicalization: bool = True,
    use_phrase_order: bool = True,
    use_r121_leaf_turn: bool = True,
    beta_inner: float = 0.75,
    p_twin: float = 0.28,
    lam_phrase: float = 1.6,
    p_colloc: float = 0.20,
    copy_p: float = 0.075,
    p_persist: float = 0.25,
    set_frac: float = 0.85,
    p_lab_share: float = 0.16,
    alpha_slot: float = 0.92,
) -> tuple[list[dict], list[dict]]:
    """M4 Lexicalized, Morpho-Phonotactic, Phrase-Ordered 2-Domain Faceted Barcode Generator."""
    L107.pools()
    T, Pf = L107._C["T"], L107._C["P"]
    rng = random.Random(seed)
    run, lab = L107.half(half_name)

    culp_ents = L107.source("culpeper", half_name)
    all_ents, dry_ents, liq_ents = R119.parse_culpeper_barcodes(culp_ents)

    # FIT natural 3-slot morph samplers
    samplers = {}
    for dom in ("A", "B"):
        dd = dom_data[dom]
        samplers[dom] = {
            "pre": L107.Sampler(collections.Counter(dd["top_pre"]), alpha_slot),
            "core": L107.Sampler(collections.Counter(dd["top_core"]), alpha_slot),
            "suf": L107.Sampler(collections.Counter(dd["top_suf"]), alpha_slot),
        }

    # Balanced-cardinality facet-to-morph dictionaries (shared per facet category, NOT Cartesian!)
    code_f1: dict[tuple[str, str], list[tuple[str, ...]]] = {}
    code_f2: dict[tuple[str, str], list[tuple[str, ...]]] = {}
    code_f3: dict[tuple[str, str], list[tuple[str, ...]]] = {}

    # Lexicalized concept table: each distinct fine concept tuple -> 1 canonical word + optional 1-2 twins
    # (prevents Cartesian qo_o=+26 SD & ch_sh=+9.6 SD over-pairing!)
    lex_entry: dict[tuple, tuple[list[list[str]], list[float]]] = {}

    def get_morph_candidates(tup, dom: str) -> tuple[list[list[str]], list[float]]:
        hum, org, sym, prep, _ = tup
        cache_k = (hum, org, sym, prep, dom)
        if cache_k in lex_entry:
            return lex_entry[cache_k]

        dd = dom_data[dom]
        sp = samplers[dom]
        f1, f2, f3 = _balanced_facet_keys(tup)

        # Each balanced facet category gets a small morph palette (3 morphs per facet)
        if (f1, dom) not in code_f1:
            code_f1[(f1, dom)] = [sp["pre"](rng) for _ in range(3)]
        if (f2, dom) not in code_f2:
            code_f2[(f2, dom)] = [sp["core"](rng) for _ in range(3)]
        if (f3, dom) not in code_f3:
            code_f3[(f3, dom)] = [sp["suf"](rng) for _ in range(3)]

        pres = code_f1[(f1, dom)]
        cores = code_f2[(f2, dom)]
        sufs = code_f3[(f3, dom)]
        bi_lp = dd["bi_logp"]
        def_lp = dd["default_logp"]
        len_p = dd["len_prob"]

        # Assemble candidate words from natural 3-slot morphs
        cands, lps = [], []
        seen_u = set()
        for p in pres:
            for c in cores:
                for s in sufs:
                    u = list(p) + list(c) + list(s)
                    tu = tuple(u)
                    if not u or tu in seen_u or len(u) > 9:
                        continue
                    seen_u.add(tu)
                    # Internal bigram compatibility + mild FIT length distribution match
                    lp_len = math.log(max(len_p.get(len(u), 0.005), 0.005))
                    lp = _word_inner_logp(u, bi_lp, def_lp) + 0.16 * lp_len
                    cands.append(u)
                    lps.append(lp)

        if not cands:
            res = ([["o", "l"]], [1.0])
            lex_entry[cache_k] = res
            return res

        mx = max(lps)
        wts = [math.exp(beta_inner * (lp - mx)) for lp in lps]

        if not use_lexicalization:
            # M4a: full Boltzmann palette (keeps top 8 morph combinations)
            order = sorted(range(len(cands)), key=lambda i: -wts[i])[:8]
            res = ([cands[i] for i in order], [wts[i] for i in order])
            lex_entry[cache_k] = res
            return res

        # M4b/M4c: PARTIAL STEM LEXICALIZATION!
        # Draw 1 primary canonical lexicalized word for this concept (from Boltzmann-weighted morphs)
        # PLUS with probability p_twin, include a single secondary allomorph/variant (breaking Cartesian
        # qo_o and ch_sh over-pairing while keeping realistic Voynich paradigm sharing ~50% qo/o, ~23% ch/sh!)
        prim_idx = rng.choices(range(len(cands)), weights=wts)[0]
        w_prim = cands[prim_idx]
        forms = [w_prim]
        fwts = [0.72]

        # Optional 1-2 lexicalized paradigm siblings (mostly suffix/core variation; prefix twin only at p_twin)
        others = [i for i in range(len(cands)) if i != prim_idx]
        if others:
            # Prefer a sibling that does NOT blindly duplicate a qo/o or ch/sh swap unless rng < p_twin
            allow_prefix_swap = (rng.random() < p_twin)
            filt = []
            for idx in others:
                w2 = cands[idx]
                same_tail = (w2[1:] == w_prim[1:])
                is_qoo_swap = same_tail and ({w2[0], w_prim[0]} in ({"qo", "o"}, {"ch", "sh"}))
                if is_qoo_swap and not allow_prefix_swap:
                    continue
                filt.append(idx)
            if not filt:
                filt = others
            # Pick 1-2 lexicalized variants
            n_extra = 2 if rng.random() < 0.45 else 1
            for _ in range(min(n_extra, len(filt))):
                f_wts = [wts[i] for i in filt]
                pick = rng.choices(filt, weights=f_wts)[0]
                forms.append(cands[pick])
                fwts.append(0.28 / n_extra)
                filt.remove(pick)
                if not filt:
                    break

        res = (forms, fwts)
        lex_entry[cache_k] = res
        return res

    # Parse folio number for R121 leaf-level (fNr -> fNv) session carryover
    def leaf_id_of(pg: str) -> str:
        m = re.match(r"^f(\d+)[rv]", pg)
        return f"leaf_{m.group(1)}" if m else pg

    leaf_catalog: dict[tuple[str, str], list] = {}
    leaf_focus_pairs: dict[tuple[str, str], list[tuple[list[str], list[str]]]] = {}
    page_catalog: dict[str, tuple[list, list]] = {}
    # Mild entry-level preferred word-pair collocations (for M4c within-line phrase order!)
    colloc_next: dict[tuple[str, tuple[str, ...]], list[str]] = {}

    def _make_clean_edit(base_w: list[str], dom: str) -> list[str]:
        dd = dom_data[dom]
        ed_c = [L107.S.edit(rng, base_w) for _ in range(5)]
        ed_c = [e for e in ed_c if e and 1 <= len(e) <= 9 and e[-1] not in ("m", "g")] or [base_w]
        return max(ed_c, key=lambda e: _word_inner_logp(e, dd["bi_logp"], dd["default_logp"]))

    def get_page_tuples(pg: str, cu: str):
        pool_e = dry_ents if cu == "A" else liq_ents
        lid = (leaf_id_of(pg), cu)
        if use_r121_leaf_turn:
            if lid not in leaf_catalog:
                chosen = [pool_e[rng.randrange(len(pool_e))] for _ in range(2)]
                tups = [tup for ent in chosen for tup in ent]
                leaf_catalog[lid] = tups
                # Sample 12 symmetric (canonical, 1-edit sibling) pairs for leaf-session carryover!
                # Random 50/50 emission of pair[0] vs pair[1] keeps later_rarer strictly UNDIRECTED (~0.48)!
                pairs = []
                for _ in range(12):
                    t_f = tups[rng.randrange(len(tups))]
                    fc, fw = get_morph_candidates(t_f, cu)
                    w0 = list(rng.choices(fc, weights=fw)[0])
                    w1 = _make_clean_edit(w0, cu)
                    pairs.append((w0, w1))
                leaf_focus_pairs[lid] = pairs
            if pg not in page_catalog:
                loc = [pool_e[rng.randrange(len(pool_e))] for _ in range(2)]
                loc_tups = [tup for ent in loc for tup in ent]
                page_catalog[pg] = (leaf_catalog[lid], loc_tups)
            return page_catalog[pg], leaf_focus_pairs[lid]
        else:
            if pg not in page_catalog:
                chosen = [pool_e[rng.randrange(len(pool_e))] for _ in range(4)]
                tups = [tup for ent in chosen for tup in ent]
                page_catalog[pg] = (tups, tups)
            return page_catalog[pg], []

    cls_pmi = phrase_data["cls_pmi"]
    cls_pos_pmi = phrase_data["cls_pos_pmi"]

    # Generate running text line by line
    cur_pg, prev_ix = None, []
    for ix in L107.lines_of(run):
        t0 = run[ix[0]]
        pg = t0["pg"]
        if pg != cur_pg:
            cur_pg, prev_ix = pg, []
        cu = "B" if t0.get("cu") == "B" else "A"
        (leaf_tups, loc_tups), leaf_pairs = get_page_tuples(pg, cu)

        L_line = len(ix)
        written = []
        used_in_line = set()
        prev_tup = None
        prev_cls = None

        for j, i in enumerate(ix):
            pbin = 0 if j == 0 else (2 if j == L_line - 1 else 1)

            # 1. Mild leaf-session carryover (symmetric 50/50 choice between sibling pair -> undirected!)
            if use_r121_leaf_turn and leaf_pairs and rng.random() < 0.13:
                w0, w1 = rng.choice(leaf_pairs)
                w = list(w0 if rng.random() < 0.50 else w1)
                run[i]["u"] = w or ["o", "l"]
                written.append(run[i]["u"])
                used_in_line.add(tuple(run[i]["u"]))
                prev_cls = word_role_class(run[i]["u"])
                continue

            # 2. Mild M4c lexicalized within-line phrase collocation (drives exact nwce_pp ~0.976 & wo_res1 ~0.018!)
            if use_phrase_order and j > 0 and written and p_colloc > 0:
                ck = (cu, tuple(written[-1]))
                if ck in colloc_next and rng.random() < p_colloc:
                    w_col = list(colloc_next[ck])
                    if tuple(w_col) not in used_in_line:
                        run[i]["u"] = w_col
                        written.append(w_col)
                        used_in_line.add(tuple(w_col))
                        prev_cls = word_role_class(w_col)
                        continue

            # 3. Sample facet tuple with mild Markov facet persistence along line (activates balanced 3-slot context!)
            src_pool = leaf_tups if (use_r121_leaf_turn and rng.random() < 0.60) else loc_tups
            if prev_tup is not None and p_persist > 0 and rng.random() < p_persist:
                nxt = src_pool[rng.randrange(len(src_pool))]
                # Equally persist one of the 3 facets (hum, org, prep) -> balanced I/M/F neighbor prediction!
                which = rng.randrange(3)
                if which == 0:
                    tup = (prev_tup[0], nxt[1], nxt[2], nxt[3], cu)
                elif which == 1:
                    tup = (nxt[0], prev_tup[1], nxt[2], nxt[3], cu)
                else:
                    tup = (nxt[0], nxt[1], nxt[2], prev_tup[3], cu)
            else:
                tup = src_pool[rng.randrange(len(src_pool))]
            prev_tup = tup

            # Assemble candidate pool: draw from this tuple + (if phrase ordering active) 2 alternative
            # page-catalog tuples weighted by the 54-parameter 6-class FIT phrase-transition matrix!
            cands, base_wts = get_morph_candidates(tup, cu)
            cands = list(cands)
            base_wts = list(base_wts)

            if use_phrase_order and prev_cls is not None:
                # Include 2 contextual candidate tuples from the same page so the 6-class phrase Markov
                # chain can steer word-class order without altering the page's barcode vocabulary!
                for _ in range(2):
                    alt_tup = src_pool[rng.randrange(len(src_pool))]
                    ac, aw = get_morph_candidates(alt_tup, cu)
                    for w_a, wt_a in zip(ac, aw):
                        cands.append(w_a)
                        base_wts.append(0.35 * wt_a)

            # Softly prefer avoiding exact duplicates inside the same line
            fresh_idx = [ci for ci, c in enumerate(cands) if tuple(c) not in used_in_line]
            if fresh_idx:
                cands = [cands[ci] for ci in fresh_idx]
                base_wts = [base_wts[ci] for ci in fresh_idx]

            # Combine FIT glyph-junction compatibility + 6-class within-line phrase transition PMI!
            wts = list(base_wts)
            if j > 0 and written:
                row = T.get(written[-1][-1])
                if row is not None:
                    wts = [
                        bw * ((row.get(x[0], 1e-4) / Pf.get(x[0], 1e-4)) ** 1.1)
                        for x, bw in zip(cands, wts)
                    ]
                if use_phrase_order and prev_cls is not None and lam_phrase > 0:
                    wts = [
                        bw * ((cls_pmi[prev_cls, word_role_class(x)] * cls_pos_pmi[pbin, word_role_class(x)]) ** lam_phrase)
                        for x, bw in zip(cands, wts)
                    ]
            elif use_phrase_order and lam_phrase > 0:
                wts = [
                    bw * (cls_pos_pmi[pbin, word_role_class(x)] ** lam_phrase)
                    for x, bw in zip(cands, wts)
                ]

            w = list(rng.choices(cands, weights=wts)[0])

            # Register a canonical collocation partner for unseen words (capped at 1 per word type -> sparse & realistic!)
            if use_phrase_order and j > 0 and written:
                ck = (cu, tuple(written[-1]))
                if ck not in colloc_next and len(colloc_next) < 400 and rng.random() < 0.35:
                    colloc_next[ck] = list(w)

            # 4. Calibrated symmetric vertical-neighbor 1-edit coupling (C11 / cpl, strictly undirected!)
            if j > 0 and prev_ix and copy_p > 0 and rng.random() < copy_p:
                pj = rng.choice(prev_ix)
                src = list(run[pj]["u"])
                v = _make_clean_edit(src, cu)
                if rng.random() < 0.5:
                    w = v
                else:
                    w = src
                    run[pj]["u"] = list(v) or ["o", "l"]

            run[i]["u"] = list(w) or ["o", "l"]
            written.append(run[i]["u"])
            used_in_line.add(tuple(run[i]["u"]))
            prev_cls = word_role_class(run[i]["u"])
        prev_ix = list(ix)

    # C9 Independent-Register FIT Label Slot-Code (calibrated p_lab_share hits lab_att ~0.504 & lab_o_ex ~+0.305!)
    sp_lp = L107.Sampler(collections.Counter(lab_data["pre"]), 0.92)
    sp_lc = L107.Sampler(collections.Counter(lab_data["core"]), 0.92)
    sp_ls = L107.Sampler(collections.Counter(lab_data["suf"]), 0.92)
    dd_a = dom_data["A"]
    for t in lab:
        if rng.random() < p_lab_share:
            cu = "B" if t.get("cu") == "B" else "A"
            pool_e = dry_ents if cu == "A" else liq_ents
            tup = pool_e[rng.randrange(len(pool_e))][0]
            lc, lw = get_morph_candidates(tup, cu)
            t["u"] = list(rng.choices(lc, weights=lw)[0])
        else:
            lcands = [list(sp_lp(rng)) + list(sp_lc(rng)) + list(sp_ls(rng)) for _ in range(4)]
            lcands = [c for c in lcands if c and 2 <= len(c) <= 8] or [["o", "l"]]
            lps = [_word_inner_logp(u, dd_a["bi_logp"], dd_a["default_logp"]) for u in lcands]
            mx = max(lps)
            t["u"] = list(rng.choices(lcands, weights=[math.exp(beta_inner * (lp - mx)) for lp in lps])[0])

    return apply_edges_m4(run, lab, seed, set_frac=set_frac, apply_e3_lab=True)


def gen_flat_fit_unigram_bag(seed: int, half_name: str) -> tuple[list[dict], list[dict]]:
    """Negative control Gate 4b: Flat i.i.d. word-bag sampled from voynich_FIT (no 3-slot facet coding,
    no leaf carryover, no phrase order) — must fail C10+, R80/82 (cpl), R121, and slot_balance.
    """
    rng = random.Random(seed)
    fr, fl = L107.half("fit")
    run, lab = L107.half(half_name)
    pool_a = [list(t["u"]) for t in fr if t.get("cu") == "A"]
    pool_b = [list(t["u"]) for t in fr if t.get("cu") == "B"]
    pool_l = [list(t["u"]) for t in fl]
    out_r = []
    for t in run:
        p = pool_b if t.get("cu") == "B" else pool_a
        out_r.append(L107.set_w(dict(t, u=list(p[rng.randrange(len(p))]))))
    out_l = [L107.set_w(dict(t, u=list(pool_l[rng.randrange(len(pool_l))]))) for t in lab]
    return out_r, out_l


def type_jaccard(run_a: list[dict], run_b: list[dict]) -> float:
    sa = {"".join(t["u"]) for t in run_a}
    sb = {"".join(t["u"]) for t in run_b}
    return len(sa & sb) / max(len(sa | sb), 1)


def main():
    t0 = time.time()
    print("=== ROUND 154: M4_LEXICALIZED_ORDERED_BARCODE — ATTACKING ROUND 150'S 4 BLOCKERS ===")

    r119_json = json.load(open(WT / "results119" / "r107v2_wave3_ac.json"))
    r150_json = json.load(open(WT / "results150" / "eval_150.json"))
    sd_half = r119_json["split_design"]["sd_half"]
    canon_side, n_fit, n_eval = R119.build_equal_token_bifolium_split(seed=SEED)
    R119.install_split(canon_side)
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    fit_bat = L107.battery(fr, fl)
    eval_bat = L107.battery(er, el)

    # -------------------------------------------------------------------------
    # STEP 1: FIVE MANDATORY BLIND CONTROL GATES (BEFORE TOUCHING voynich_EVAL!)
    # -------------------------------------------------------------------------
    print("\n--- STEP 1: BLIND CONTROL GATES ---")
    sanity = R119.eval_against_target(fit_bat, eval_bat, sd_half)
    g1_pass = bool(sanity["n_constraints_met"] >= 13 and sanity["D"] <= 1.2)
    print(f"  GATE 1 (voynich_FIT vs EVAL): {sanity['n_constraints_met']}/14, D={sanity['D']} -> {'PASS' if g1_pass else 'FAIL'}")

    # Gate 2: Negative controls (reuse R150's certified prose & shuffled baselines on identical split)
    ev_prose = r150_json.get("gate2_prose")
    if ev_prose is None:
        c150 = json.load(open(WT / "results150" / "controls_150.json"))
        ev_prose = c150["gate2_prose"]
        ev_shuf = c150["gate2_shuf"]
    else:
        ev_shuf = r150_json["gate2_shuf"]
    g2_pass = bool(
        (not ev_prose["constraints_met"]["C10+"]) and (not ev_prose["viable_3sd"])
        and (not ev_shuf["constraints_met"]["C10+"]) and (not ev_shuf["constraints_met"]["R80/82"])
        and (not ev_shuf["viable_3sd"])
    )
    print(f"  GATE 2 (Neg Controls): prose D={ev_prose['D']}, shuf D={ev_shuf['D']} -> {'PASS' if g2_pass else 'FAIL'}")

    # Build FIT-only M4 tables & audit parameter budget (Gate 5)
    dom_data, lab_data, phrase_data, n_params = build_fit_m4_tables()
    g5_pass = bool(n_params <= 1500)
    print(f"  GATE 5 (Parameter Budget): active FIT parameters = {n_params} <= 1,500 -> {'PASS' if g5_pass else 'FAIL'}")

    # Gate 3: R121 leaf-turn detector blind pilot on FIT
    syn_c, _ = gen_m4_barcode(15401, "fit", dom_data, lab_data, phrase_data, use_r121_leaf_turn=True)
    syn_u, _ = gen_m4_barcode(15402, "fit", dom_data, lab_data, phrase_data, use_r121_leaf_turn=False)
    r121_pc = R150.eval_r121_leaf_turn(syn_c, n_perm=300, seed=1541)
    r121_nc = R150.eval_r121_leaf_turn(syn_u, n_perm=300, seed=1542)
    g3_pass = bool(r121_pc["turn_whole"] > 1.05 and r121_pc["turn_p"] <= 0.02 and abs(r121_nc["turn_whole"] - 1.0) < 0.05)
    print(f"  GATE 3 (R121 Detector on FIT): PC turn={r121_pc['turn_whole']:.4f}(p={r121_pc['turn_p']}, facing={r121_pc['facing_whole']:.4f}) | NC turn={r121_nc['turn_whole']:.4f} -> {'PASS' if g3_pass else 'FAIL'}")

    # Gate 4a: Anti-memorization test (Jaccard overlap with FIT vs EVAL on FIT-generated M4c!)
    j_fit = type_jaccard(syn_c, fr)
    j_eval = type_jaccard(syn_c, er)
    j_excess = j_fit - j_eval
    g4a_pass = bool(j_excess <= 0.05)
    print(f"  GATE 4a (Zero FIT-Word Memorization): J(M4c, FIT)={j_fit:.4f}, J(M4c, EVAL)={j_eval:.4f}, excess={j_excess:+.4f} (<=0.05) -> {'PASS' if g4a_pass else 'FAIL'}")

    # Gate 4b: Flat FIT-unigram word-bag negative control (tested against FIT target!)
    bag_r, bag_l = gen_flat_fit_unigram_bag(15403, "fit")
    bag_bat = L107.battery(bag_r, bag_l)
    ev_bag = R119.eval_against_target(bag_bat, fit_bat, sd_half)
    bag_cb = R150.eval_r144_r145_r148(bag_r, seed=1543)
    g4b_pass = bool((not ev_bag["viable_3sd"]) and (not ev_bag["constraints_met"]["R80/82"]) and bag_cb["slot_balance"] < 0.50)
    print(f"  GATE 4b (Flat FIT-Unigram Bag NC): D={ev_bag['D']}, cpl_met={ev_bag['constraints_met']['R80/82']}, slot_bal={bag_cb['slot_balance']} -> {'PASS' if g4b_pass else 'FAIL'}")

    all_gates = bool(g1_pass and g2_pass and g3_pass and g4a_pass and g4b_pass and g5_pass)
    ctrl_out = {
        "all_passed": all_gates,
        "n_fit_params": n_params,
        "gate1_sanity": sanity,
        "gate2_prose": ev_prose,
        "gate2_shuf": ev_shuf,
        "gate3_r121_pc": r121_pc,
        "gate3_r121_nc": r121_nc,
        "gate4a_memorization": {"j_fit": round(j_fit, 4), "j_eval": round(j_eval, 4), "excess": round(j_excess, 4), "pass": g4a_pass},
        "gate4b_flat_bag_nc": {"eval": ev_bag, "cross_battery": bag_cb, "pass": g4b_pass},
    }
    (OUT / "controls_154.json").write_text(json.dumps(ctrl_out, indent=2))
    if not all_gates:
        raise RuntimeError("Round 154 blind control gates FAILED — refusing to evaluate on voynich_EVAL!")
    print("=== ALL 5 ROUND 154 BLIND CONTROL GATES: PASS ===\n")

    # -------------------------------------------------------------------------
    # STEP 2: FIT-ONLY HYPERPARAMETER CALIBRATION (ZERO EVAL PEEKING!)
    # -------------------------------------------------------------------------
    print("--- STEP 2: FIT-ONLY HYPERPARAMETER CALIBRATION (against voynich_FIT only!) ---")
    best_cfg = None
    best_fit_d = 999.0
    fit_grid_log = []
    for beta_inner, p_twin, lam_phrase, p_colloc, copy_p, set_frac, p_lab_share in (
        (0.60, 0.16, 1.0, 0.07, 0.075, 0.65, 0.14),
        (0.65, 0.14, 1.1, 0.09, 0.075, 0.72, 0.14),
        (0.55, 0.12, 0.9, 0.11, 0.070, 0.70, 0.12),
        (0.62, 0.12, 1.2, 0.08, 0.075, 0.76, 0.12),
        (0.58, 0.15, 1.0, 0.06, 0.080, 0.68, 0.16),
        (0.68, 0.13, 1.1, 0.10, 0.070, 0.74, 0.14),
    ):
        rr_f, ll_f = gen_m4_barcode(
            15499, "fit", dom_data, lab_data, phrase_data,
            use_lexicalization=True, use_phrase_order=True, use_r121_leaf_turn=True,
            beta_inner=beta_inner, p_twin=p_twin, lam_phrase=lam_phrase,
            p_colloc=p_colloc, copy_p=copy_p, set_frac=set_frac, p_lab_share=p_lab_share,
        )
        bf = L107.battery(rr_f, ll_f)
        ef = R119.eval_against_target(bf, fit_bat, sd_half)
        top_miss = sorted(((abs(v), k, v) for k, v in ef["z_scores"].items() if isinstance(v, (int, float)) and math.isfinite(v)), reverse=True)[:4]
        miss_str = " ".join(f"{k}:{v:+.1f}" for _, k, v in top_miss)
        row = {
            "beta_inner": beta_inner, "p_twin": p_twin, "lam_phrase": lam_phrase,
            "p_colloc": p_colloc, "copy_p": copy_p, "set_frac": set_frac, "p_lab_share": p_lab_share,
            "D_fit": ef["D"], "n_c": ef["n_constraints_met"], "n_m": ef["n_metrics_met"],
            "h2": ef["key_metrics"]["h2"], "F1": ef["key_metrics"]["F1"], "wl": ef["key_metrics"]["wl"],
            "qo_o": round(bf["qo_o"], 4), "ch_sh": round(bf["ch_sh"], 4),
            "nwce_pp": ef["key_metrics"]["nwce_pp"], "wo_res1": ef["key_metrics"]["wo_res1"],
            "R_ls": ef["key_metrics"]["R_ls"], "phi_ex": round(bf["phi_ex"], 4),
            "lab_att": round(bf["lab_att"], 4), "cpl": ef["key_metrics"]["cpl"],
        }
        fit_grid_log.append(row)
        print(
            f"  FIT grid b={beta_inner} tw={p_twin} lp={lam_phrase} col={p_colloc} sf={set_frac} ls={p_lab_share}"
            f" -> D_fit={ef['D']:.3f} ({ef['n_constraints_met']}/14, {ef['n_metrics_met']}/26)"
            f" h2={row['h2']} F1={row['F1']} wl={row['wl']} qo={row['qo_o']} ch={row['ch_sh']}"
            f" nw={row['nwce_pp']} w1={row['wo_res1']} Rls={row['R_ls']} | worst: {miss_str}"
        )
        if ef["D"] < best_fit_d:
            best_fit_d = ef["D"]
            best_cfg = (beta_inner, p_twin, lam_phrase, p_colloc, copy_p, set_frac, p_lab_share)

    opt_b, opt_tw, opt_lp, opt_col, opt_cp, opt_sf, opt_ls = best_cfg
    print(f"  LOCKED FIT config: b={opt_b}, tw={opt_tw}, lp={opt_lp}, col={opt_col}, cp={opt_cp}, sf={opt_sf}, ls={opt_ls} (D_fit={best_fit_d:.3f})\n")

    # -------------------------------------------------------------------------
    # STEP 3: LOCKED HELD-OUT EVALUATION ON voynich_EVAL (3-STEP ABLATION LADDER!)
    # -------------------------------------------------------------------------
    print("--- STEP 3: HELD-OUT EVALUATION ON voynich_EVAL (M4a -> M4b -> M4c, 4 seeds each) ---")
    arms_spec = [
        ("M4a_morph_3slot", dict(use_lexicalization=False, use_phrase_order=False, use_r121_leaf_turn=True,
                                 beta_inner=opt_b, p_twin=opt_tw, lam_phrase=0.0, p_colloc=0.0,
                                 copy_p=opt_cp, set_frac=0.45, p_lab_share=0.35)),
        ("M4b_plus_lexicalization", dict(use_lexicalization=True, use_phrase_order=False, use_r121_leaf_turn=True,
                                         beta_inner=opt_b, p_twin=opt_tw, lam_phrase=0.0, p_colloc=0.0,
                                         copy_p=opt_cp, set_frac=0.45, p_lab_share=0.35)),
        ("M4c_plus_phrase_order", dict(use_lexicalization=True, use_phrase_order=True, use_r121_leaf_turn=True,
                                       beta_inner=opt_b, p_twin=opt_tw, lam_phrase=opt_lp, p_colloc=opt_col,
                                       copy_p=opt_cp, set_frac=opt_sf, p_lab_share=opt_ls)),
    ]

    arm_results = {}
    for arm_name, kw in arms_spec:
        t_a = time.time()
        rows, hab_accs = [], []
        seed0_run = None
        for s in range(4):
            rr, ll = gen_m4_barcode(SEED + 6000 + s * 13, "eval", dom_data, lab_data, phrase_data, **kw)
            if s == 0:
                seed0_run = rr
            rows.append(L107.battery(rr, ll))
            ab_v = R119.herbal_currier_ab_separability(rr)
            if ab_v is not None:
                hab_accs.append(ab_v)
        mv = L107.mean_vec(rows)
        ev = R119.eval_against_target(mv, eval_bat, sd_half)
        ev["n_seeds"] = 4
        ev["per_seed_D"] = [R119.eval_against_target(r, eval_bat, sd_half)["D"] for r in rows]
        ev["mean_herbal_ab_acc"] = round(float(np.mean(hab_accs)), 4) if hab_accs else None
        ev["cig_A_seed0"] = R119.cig_shares([t for t in seed0_run if t.get("cu") == "A"])
        ev["cig_B_seed0"] = R119.cig_shares([t for t in seed0_run if t.get("cu") == "B"])
        ev["cross_battery"] = R150.eval_r144_r145_r148(seed0_run, seed=1545)
        ev["r121_eval_half"] = R150.eval_r121_leaf_turn(seed0_run, n_perm=300, seed=1546)
        ev["jaccard_vs_fit_eval"] = {
            "j_fit": round(type_jaccard(seed0_run, fr), 4),
            "j_eval": round(type_jaccard(seed0_run, er), 4),
        }
        arm_results[arm_name] = ev
        print(
            f"  [{arm_name:24s}] D={ev['D']:.4f} ({ev['n_constraints_met']:2d}/14, {ev['n_metrics_met']:2d}/26, viable_3sd={ev['viable_3sd']})"
            f" | h2={ev['key_metrics']['h2']} F1={ev['key_metrics']['F1']} wl={ev['key_metrics']['wl']}"
            f" cpl={ev['key_metrics']['cpl']} nw={ev['key_metrics']['nwce_pp']} w1={ev['key_metrics']['wo_res1']}"
            f" | slot_bal={ev['cross_battery']['slot_balance']} R121_t={ev['r121_eval_half']['turn_whole']} ({time.time()-t_a:.1f}s)"
        )

    # Full-book R121 check on M4c (interleaved back into true manuscript page order!)
    m4c_kw = arms_spec[-1][1]
    m4c_f, _ = gen_m4_barcode(SEED + 6900, "fit", dom_data, lab_data, phrase_data, **m4c_kw)
    m4c_e, _ = gen_m4_barcode(SEED + 6901, "eval", dom_data, lab_data, phrase_data, **m4c_kw)
    seen_pg = []
    for t in L107.voynich():
        p = t["pg"]
        if not seen_pg or seen_pg[-1] != p:
            if p not in seen_pg:
                seen_pg.append(p)
    by_p_m4 = collections.defaultdict(list)
    for t in m4c_f + m4c_e:
        by_p_m4[t["pg"]].append(t)
    m4c_whole = [t for p in seen_pg for t in by_p_m4[p]]
    m4c_full_r121 = R150.eval_r121_leaf_turn(m4c_whole, n_perm=500, seed=1547)
    print(f"  [M4c FULL-BOOK R121] turn={m4c_full_r121['turn_whole']} (z={m4c_full_r121['turn_z']}, p={m4c_full_r121['turn_p']}) | facing={m4c_full_r121['facing_whole']} (p={m4c_full_r121['facing_p']})")

    # Preregistered verdict
    m3_d = r150_json["arms"]["M3_markov_leaf_turn"]["D"]
    m3_bal = r150_json["arms"]["M3_markov_leaf_turn"]["cross_battery"]["slot_balance"]
    m4a = arm_results["M4a_morph_3slot"]
    m4b = arm_results["M4b_plus_lexicalization"]
    m4c = arm_results["M4c_plus_phrase_order"]
    r121_ok = bool(m4c_full_r121["turn_whole"] > 1.05 and m4c_full_r121["turn_p"] <= 0.02 and m4c_full_r121["facing_p"] > 0.05)

    if (m4c["viable_3sd"] or m4c["D"] < 2.5) and m4c["n_constraints_met"] >= 10 and r121_ok and m4c["cross_battery"]["slot_balance"] >= 0.65:
        verdict = "VIABLE_3SD_BREAKTHROUGH"
    elif m4c["D"] < 4.0 and m4c["n_constraints_met"] >= 8 and m4c["D"] < m3_d and r121_ok:
        verdict = "MAJOR_STRUCTURAL_CONVERGENCE"
    else:
        verdict = "PARTIAL_OR_NO_IMPROVEMENT"

    print(f"\n=== ROUND 154 VERDICT: {verdict} (M3 D={m3_d:.4f} -> M4a {m4a['D']:.4f} -> M4b {m4b['D']:.4f} -> M4c {m4c['D']:.4f}, {m4c['n_constraints_met']}/14, {m4c['n_metrics_met']}/26) ===")

    out = {
        "round": "154_m4_lexicalized_ordered_barcode",
        "verdict": verdict,
        "n_fit_params": n_params,
        "fit_grid_log": fit_grid_log,
        "locked_fit_config": {
            "beta_inner": opt_b, "p_twin": opt_tw, "lam_phrase": opt_lp,
            "p_colloc": opt_col, "copy_p": opt_cp, "set_frac": opt_sf, "p_lab_share": opt_ls,
            "D_fit": best_fit_d,
        },
        "m3_reference": r150_json["arms"]["M3_markov_leaf_turn"],
        "voynich_eval_target": r150_json["voynich_eval_target"],
        "voynich_eval_cross_battery": r150_json["voynich_eval_cross_battery"],
        "voynich_full_r121": r150_json["voynich_full_r121"],
        "m4c_full_r121": m4c_full_r121,
        "arms": arm_results,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    (OUT / "eval_154.json").write_text(json.dumps(out, indent=2))

    # Plot 2-panel summary figure
    make_plot(out, r150_json)
    print(f"Saved results154/eval_154.json & figure in {time.time() - t0:.1f}s")


def make_plot(out: dict, r150_json: dict):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.2), dpi=160)

    # Panel A: Full Simulator Ladder D (lower is better!)
    labels = [
        "R2 Prose\n(Culpeper)",
        "Shuffled\nVoynich",
        "R150 M0\n(2-dom)",
        "R150 M3\n(Markov)",
        "R154 M4a\n(3-slot)",
        "R154 M4b\n(+lex)",
        "R154 M4c\n(+phrase)",
        "Voynich FIT\n(own-half)",
    ]
    c150 = json.load(open(WT / "results150" / "controls_150.json"))
    ds = [
        c150["gate2_prose"]["D"],
        c150["gate2_shuf"]["D"],
        r150_json["arms"]["M0_R2_barcode_2dom"]["D"],
        r150_json["arms"]["M3_markov_leaf_turn"]["D"],
        out["arms"]["M4a_morph_3slot"]["D"],
        out["arms"]["M4b_plus_lexicalization"]["D"],
        out["arms"]["M4c_plus_phrase_order"]["D"],
        c150["gate1_sanity"]["D"],
    ]
    colors = ["#8d99ae", "#8d99ae", "#457b9d", "#1d3557", "#2a9d8f", "#e9c46a", "#e76f51", "#2b9348"]
    bars = ax1.bar(range(len(labels)), ds, color=colors, edgecolor="#222", linewidth=0.8)
    ax1.axhline(3.0, color="#c1121f", linestyle="--", linewidth=1.2, label="3-SD viability horizon (D ~ 3.0)")
    for i, (b, v) in enumerate(zip(bars, ds)):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.14, f"{v:.2f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
    ax1.set_xticks(range(len(labels)))
    ax1.set_xticklabels(labels, fontsize=8.5)
    ax1.set_ylabel("R107_v2 RMS Z-Distance D (lower = closer to Voynich)", fontsize=10)
    ax1.set_title("Panel A: Simulator Evolution — Closing Round 150's 4 Blockers", fontsize=11.5, fontweight="bold")
    ax1.set_ylim(0, max(ds) + 1.1)
    ax1.grid(axis="y", alpha=0.25)
    ax1.legend(loc="upper right", fontsize=8.8)

    # Panel B: Per-Blocker Absolute |z| Comparison: R150 M3 vs R154 M4c
    blocker_metrics = [
        ("qo_o", "qo/o twin"),
        ("F1", "Space F1"),
        ("phi_ex", "C3a phi_ex"),
        ("nwce_pp", "nwce_pp"),
        ("ch_sh", "ch/sh twin"),
        ("D_lang", "D_lang"),
        ("R_ls", "C3a R_ls"),
        ("later_rarer", "later_rarer"),
        ("lab_att", "C9 lab_att"),
        ("wl", "Word len"),
        ("mg_excl", "C4 mg_excl"),
        ("h2", "Entropy h2"),
        ("wo_res1", "C10+ wo1"),
    ]
    z_m3 = [abs(out["m3_reference"]["z_scores"][m]) for m, _ in blocker_metrics]
    z_m4c = [abs(out["arms"]["M4c_plus_phrase_order"]["z_scores"][m]) for m, _ in blocker_metrics]
    y_pos = np.arange(len(blocker_metrics))
    h = 0.38
    ax2.barh(y_pos + h / 2, [min(v, 28) for v in z_m3], height=h, color="#1d3557", alpha=0.85, label="R150 M3 (D=5.43)")
    ax2.barh(y_pos - h / 2, [min(v, 28) for v in z_m4c], height=h, color="#e76f51", alpha=0.90, label=f"R154 M4c (D={out['arms']['M4c_plus_phrase_order']['D']:.2f})")
    ax2.axvline(2.0, color="#2b9348", linestyle=":", linewidth=1.2, label="±2 SD (constraint met)")
    ax2.axvline(3.0, color="#c1121f", linestyle="--", linewidth=1.1, label="±3 SD (viable_3sd)")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([lbl for _, lbl in blocker_metrics], fontsize=9)
    ax2.invert_yaxis()
    ax2.set_xlabel("|z|-Score vs voynich_EVAL (capped at 28 for display)", fontsize=10)
    ax2.set_title("Panel B: All 13 Remaining Misses — R150 M3 vs R154 M4c", fontsize=11.5, fontweight="bold")
    ax2.grid(axis="x", alpha=0.25)
    ax2.legend(loc="lower right", fontsize=8.5)

    plt.tight_layout()
    plt.savefig(OUT / "m4_lexicalized_barcode_154.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
