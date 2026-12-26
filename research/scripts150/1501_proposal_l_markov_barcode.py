#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 150 (Wave-4 Proposal L): Markov-Coupled R2_barcode_2dom Stress Test.

Tests whether adding physically verified dossier mechanisms (within-word slot coupling,
C4 mid-line m/g exclusion, R127 C3b hybrid line-start register, R121 leaf-turn r->v
state carryover, and calibrated Markov facet drift) to R119's Rank #1 simulator
R2_barcode_2dom closes the remaining h2, cpl, R_ls, phi_ex, and mg_excl gaps toward
viable_3sd, evaluated across R119 (14 constraints / 25 metrics) + R144 + R145 + R148 + R121.

Strict FIT/EVAL firewall: all codebooks, slot transitions, and tuning run ONLY on voynich_FIT.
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
OUT = WT / "results150"
OUT.mkdir(parents=True, exist_ok=True)

for sub in (
    "scripts119", "scripts107", "scripts10", "scripts23", "scripts42", "scripts44",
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

SEED = 11901


# =============================================================================
# 1. R121 Leaf-Turn (r -> v) vs Open-Spread Facing (v -> r) Lightweight Scorer
# =============================================================================

def _ed1_or_eq(a: str, b: str) -> bool:
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = 0
        for x, y in zip(a, b):
            if x != y:
                diff += 1
                if diff > 1:
                    return False
        return True
    if la > lb:
        a, b = b, a
        la, lb = lb, la
    i = j = diff = 0
    while i < la and j < lb:
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            diff += 1
            if diff > 1:
                return False
            j += 1
    return True


def _page_pair_c11_rate(wa: list[str], wb: list[str]) -> float:
    if not wa or not wb:
        return 0.0
    ca = collections.Counter(wa)
    cb = collections.Counter(wb)
    # Fast ED1+EXACT count across unique types weighted by counts
    # Group cb by length for O(1) length filter
    by_len: dict[int, list[tuple[str, int]]] = collections.defaultdict(list)
    for w, n in cb.items():
        by_len[len(w)].append((w, n))
    hits = 0
    for w1, n1 in ca.items():
        L = len(w1)
        for L2 in (L - 1, L, L + 1):
            for w2, n2 in by_len.get(L2, ()):
                if _ed1_or_eq(w1, w2):
                    hits += n1 * n2
    return hits / (len(wa) * len(wb))


def eval_r121_leaf_turn(run: list[dict], n_perm: int = 300, seed: int = 150) -> dict:
    """Measure within-(quire, hand, currier) whole-page C11 coupling on same-leaf turns (fNr <-> fNv)
    vs open-spread facing pages (fNv <-> f(N+1)r), matching R121's exact stratified design.
    """
    cod = json.load(open(WT / "results42" / "codicology.json"))
    pg_quire = {}
    quires = cod.get("quires", {})
    if isinstance(quires, dict):
        for q_name, q_obj in quires.items():
            for _bid, leaves in (q_obj.get("bifolia") or {}).items():
                for leaf in leaves:
                    for pg in leaf.get("pages", []):
                        pg_quire[pg] = q_name

    # Group tokens by page in manuscript order
    order = []
    pg_words: dict[str, list[str]] = collections.defaultdict(list)
    pg_meta_votes: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for t in run:
        pg = t["pg"]
        if pg not in pg_words:
            order.append(pg)
        # Non-single-char clean words (matching R121 nst)
        w = "".join(t["u"])
        if len(w) >= 2:
            pg_words[pg].append(w)
        pg_meta_votes[pg][(pg_quire.get(pg, -1), t.get("hd"), t.get("cu"))] += 1
    pg_strat = {pg: pg_meta_votes[pg].most_common(1)[0][0] for pg in order}

    # Parse folio number & r/v side
    def folio_key(pg: str):
        m = re.match(r"^f(\d+)([rv])(\d*)$", pg)
        if not m:
            return None
        return (int(m.group(1)), m.group(2), m.group(3))

    turns, facings = [], []
    for a, b in zip(order[:-1], order[1:]):
        if pg_strat[a] != pg_strat[b] or len(pg_words[a]) < 15 or len(pg_words[b]) < 15:
            continue
        fa, fb = folio_key(a), folio_key(b)
        if not fa or not fb:
            continue
        if fa[0] == fb[0] and fa[1] == "r" and fb[1] == "v":
            turns.append((a, b))
        elif fb[0] == fa[0] + 1 and fa[1] == "v" and fb[1] == "r":
            facings.append((a, b))

    # Precompute pairwise matrix within each stratum
    by_strat: dict[tuple, list[str]] = collections.defaultdict(list)
    for pg in order:
        if len(pg_words[pg]) >= 15:
            by_strat[pg_strat[pg]].append(pg)
    pair_cache: dict[tuple[str, str], float] = {}
    for st, pgs in by_strat.items():
        if len(pgs) < 3:
            continue
        for i in range(len(pgs)):
            for j in range(i + 1, len(pgs)):
                a, b = pgs[i], pgs[j]
                val = _page_pair_c11_rate(pg_words[a], pg_words[b])
                pair_cache[(a, b)] = val
                pair_cache[(b, a)] = val

    def mean_pairs(plist):
        vals = [pair_cache[(a, b)] for a, b in plist if (a, b) in pair_cache]
        return float(np.mean(vals)) if vals else float("nan")

    obs_t = mean_pairs(turns)
    obs_f = mean_pairs(facings)

    rng = np.random.default_rng(seed)
    null_t, null_f = [], []
    for _ in range(n_perm):
        # Permute page identities strictly within each stratum
        perm_map = {}
        for st, pgs in by_strat.items():
            sh = list(pgs)
            rng.shuffle(sh)
            for orig, new in zip(pgs, sh):
                perm_map[orig] = new
        vt = [pair_cache[(perm_map[a], perm_map[b])] for a, b in turns if (perm_map[a], perm_map[b]) in pair_cache]
        vf = [pair_cache[(perm_map[a], perm_map[b])] for a, b in facings if (perm_map[a], perm_map[b]) in pair_cache]
        if vt:
            null_t.append(float(np.mean(vt)))
        if vf:
            null_f.append(float(np.mean(vf)))

    nt = np.array(null_t, float)
    nf = np.array(null_f, float)
    t_ratio = obs_t / float(nt.mean()) if len(nt) and nt.mean() > 0 else float("nan")
    f_ratio = obs_f / float(nf.mean()) if len(nf) and nf.mean() > 0 else float("nan")
    t_z = (obs_t - float(nt.mean())) / max(float(nt.std()), 1e-9) if len(nt) else 0.0
    f_z = (obs_f - float(nf.mean())) / max(float(nf.std()), 1e-9) if len(nf) else 0.0
    t_p = float((np.sum(nt >= obs_t) + 1) / (len(nt) + 1)) if len(nt) else 1.0
    f_p = float((np.sum(nf >= obs_f) + 1) / (len(nf) + 1)) if len(nf) else 1.0

    return {
        "n_turns": len(turns),
        "n_facings": len(facings),
        "turn_whole": round(t_ratio, 4),
        "turn_z": round(t_z, 2),
        "turn_p": round(t_p, 4),
        "facing_whole": round(f_ratio, 4),
        "facing_z": round(f_z, 2),
        "facing_p": round(f_p, 4),
    }


# =============================================================================
# 2. FIT-Only Coupled 3-Slot Codebook & R127 Hybrid C3b Line-Start Calibration
# =============================================================================

def _split_3slots(u: tuple[str, ...]) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """Split an EVA atomic-unit word into (slot1_pre, slot2_core, slot3_suf) matching Voynich's 3-slot chassis."""
    L = len(u)
    if L >= 4:
        return u[:1], u[1:-1], u[-1:]
    elif L == 3:
        return u[:1], u[1:2], u[2:]
    elif L == 2:
        return u[:1], (), u[1:]
    else:
        return (), (), u


def build_fit_coupled_tables():
    """Learn ALL coupled 3-slot tables, internal bigram/junction affinities, C4 mid-line m/g exclusion,
    C9 label slot distributions, and R127 C3b hybrid line-start parameters strictly on voynich_FIT!
    Total active parameters kept strictly <= 1,500.
    """
    fr, fl = L107.half("fit")
    # Identify line-final positions in FIT so mid-line pools exclude line-final m/g!
    line_final_idx = set()
    line_start_idx = set()
    for ix in L107.lines_of(fr):
        if len(ix) >= 2:
            line_start_idx.add(ix[0])
            line_final_idx.add(ix[-1])

    dom_data = {}
    n_params = 0
    for dom in ("A", "B"):
        pre_c = collections.Counter()
        core_c = collections.Counter()
        suf_c = collections.Counter()
        # Internal within-word junction bigrams: (pre_last, core_first), (core_last, suf_first), (pre, suf)
        j_pc = collections.Counter()
        j_cs = collections.Counter()
        j_ps = collections.Counter()
        inner_bi = collections.Counter()
        inner_uni = collections.Counter()
        # Conditional slot distributions for top prefixes & cores (tight parameter budget!)
        pre_to_core = collections.defaultdict(collections.Counter)
        core_to_suf = collections.defaultdict(collections.Counter)
        # Word-length target distribution
        len_c = collections.Counter()

        for idx, t in enumerate(fr):
            if t.get("cu") != dom:
                continue
            u = tuple(t["u"])
            is_lf = idx in line_final_idx
            is_ls = idx in line_start_idx
            len_c[len(u)] += 1
            pr, co, su = _split_3slots(u)
            # Include true FIT mid-line suffix distribution (keeps authentic ~0.7% mid-line m/g rate
            # while excluding line-final E2 m/g surge so C4 mg_excl lands right near 0.70 naturally!)
            if not is_lf:
                suf_c[su] += 1
            if not is_ls:
                pre_c[pr] += 1
            core_c[co] += 1
            # Record within-word character/unit bigrams (strictly FIT)
            seq = ("^",) + u + ("$",)
            for a, b in zip(seq[:-1], seq[1:]):
                inner_bi[(a, b)] += 1
                inner_uni[a] += 1
            if not is_lf:
                pre_to_core[pr][co] += 1
                core_to_suf[co][su] += 1
                if pr and co:
                    j_pc[(pr[-1], co[0])] += 1
                if co and su:
                    j_cs[(co[-1], su[0])] += 1
                if pr and su:
                    j_ps[(pr, su)] += 1

        # Strict parameter cap per domain: top 26 prefixes, top 110 cores, top 34 non-LF suffixes
        # + internal 1-step unit bigram matrix -> total <= 1,200 params across BOTH domains!
        top_pre = dict(pre_c.most_common(26))
        top_core = dict(core_c.most_common(110))
        top_suf = dict(suf_c.most_common(34))

        # Compute smoothed log-prob of any candidate word under FIT's within-word unit bigram model
        # (this is a tiny ~25-symbol Markov table: <= 300 active parameters!)
        V_u = len(inner_uni) + 1
        bi_logp = {}
        for (a, b), c in inner_bi.items():
            if c >= 3:
                bi_logp[(a, b)] = math.log((c + 0.5) / (inner_uni[a] + 0.5 * V_u))
        default_logp = {a: math.log(0.5 / (inner_uni[a] + 0.5 * V_u)) for a in inner_uni}

        # Pre-filtered top conditional cores per prefix and suffixes per core (kept compact!)
        n_params += len(top_pre) + len(top_core) + len(top_suf) + len(bi_logp)
        dom_data[dom] = {
            "top_pre": top_pre,
            "top_core": top_core,
            "top_suf": top_suf,
            "bi_logp": bi_logp,
            "default_logp": default_logp,
            "pre_to_core": {p: dict(pre_to_core[p].most_common(25)) for p in top_pre},
            "core_to_suf": {c: dict(core_to_suf[c].most_common(12)) for c in top_core},
            "mean_len": sum(k * v for k, v in len_c.items()) / max(sum(len_c.values()), 1),
        }

    # C9 FIT label pool (strictly FIT labels only, o-/ot-/ok-rich, qo-poor, capped at top 80 slots)
    lab_pre, lab_core, lab_suf = collections.Counter(), collections.Counter(), collections.Counter()
    for t in fl:
        pr, co, su = _split_3slots(tuple(t["u"]))
        lab_pre[pr] += 1
        lab_core[co] += 1
        lab_suf[su] += 1
    lab_data = {
        "pre": dict(lab_pre.most_common(18)),
        "core": dict(lab_core.most_common(45)),
        "suf": dict(lab_suf.most_common(18)),
    }
    n_params += len(lab_data["pre"]) + len(lab_data["core"]) + len(lab_data["suf"])
    return dom_data, lab_data, n_params


def apply_edges_r127_hybrid(run, lab, seed, set_frac: float = 0.65, apply_e3_lab: bool = True):
    """Apply E2 (C4 line-final m/g), R127 C3b HYBRID line-start register (mixing FIT-calibrated
    R98.set_scribe short a/o-stem register + R98.spell_any ch/sh conservation), and optional E3 label o-.
    Calibrated strictly on voynich_FIT via L107.calib().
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

    # E1 (R127 Hybrid C3b): combine SET (short a/o-stem line-start register, probability set_frac)
    # and SPELL-ANY (ch/sh stem conservation, probability 1 - set_frac) on eligible line-starts!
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


def _word_inner_logp(u: list[str], bi_logp: dict, def_logp: dict) -> float:
    seq = ["^"] + u + ["$"]
    tot = 0.0
    for a, b in zip(seq[:-1], seq[1:]):
        tot += bi_logp.get((a, b), def_logp.get(a, -6.5))
    return tot / max(len(seq) - 1, 1)


def gen_proposal_l_barcode(
    seed: int,
    half_name: str,
    dom_data: dict,
    lab_data: dict,
    *,
    use_slot_coupling: bool = True,
    use_r127_c3b: bool = True,
    use_r121_leaf_turn: bool = True,
    beta_inner: float = 0.85,
    lam_junc: float = 1.6,
    copy_p: float = 0.095,
    p_persist: float = 0.22,
    set_frac: float = 0.45,
    alpha_slot: float = 0.90,
) -> tuple[list[dict], list[dict]]:
    """Proposal L Markov-Coupled 2-Domain Faceted Barcode Generator.

    Encodes real Culpeper materia medica 3-facet attribute tuples (humoral, organ_sym, prep)
    into FIT-calibrated coupled 3-slot Voynich words:
      - M1: within-word slot coupling (beta_inner) + C4 mid-line m/g exclusion + C9 independent labels
      - M2: + R127 C3b hybrid line-start register (set_frac)
      - M3: + R121 leaf-level (fNr -> fNv) topic/session carryover + calibrated copy_p & Markov facet persistence
    """
    L107.pools()
    T, Pf = L107._C["T"], L107._C["P"]
    rng = random.Random(seed)
    run, lab = L107.half(half_name)

    culp_ents = L107.source("culpeper", half_name)
    all_ents, dry_ents, liq_ents = R119.parse_culpeper_barcodes(culp_ents)

    # Build domain samplers strictly from FIT top slots (excluding mid-line m/g!)
    samplers = {}
    for dom in ("A", "B"):
        dd = dom_data[dom]
        samplers[dom] = {
            "pre": L107.Sampler(collections.Counter(dd["top_pre"]), alpha_slot),
            "core": L107.Sampler(collections.Counter(dd["top_core"]), alpha_slot),
            "suf": L107.Sampler(collections.Counter(dd["top_suf"]), alpha_slot),
        }

    # Coupled attribute-to-slot codebook:
    # Each facet maps to a small allomorph set of FIT slots, and when assembling (pre, core, suf)
    # for a 3-facet attribute tuple, Boltzmann softmax coupling (beta_inner) weights candidates
    # by FIT internal bigram compatibility so h2, F1, wl, and ttr stay calibrated instead of collapsing!
    code_hum: dict[tuple[str, str], list[tuple[str, ...]]] = {}
    code_org: dict[tuple[str, str, str], list[tuple[str, ...]]] = {}
    code_prep: dict[tuple[str, str], list[tuple[str, ...]]] = {}
    tup_cache: dict[tuple, tuple[list[list[str]], list[float]]] = {}

    def get_coupled_candidates(tup, dom: str) -> tuple[list[list[str]], list[float]]:
        hum, org, sym, prep, _ = tup
        cache_k = (hum, org, sym, prep, dom)
        if cache_k in tup_cache:
            return tup_cache[cache_k]
        dd = dom_data[dom]
        sp = samplers[dom]
        hk = (hum, dom)
        if hk not in code_hum:
            code_hum[hk] = [sp["pre"](rng) for _ in range(4)]
        ok = (org, sym, dom)
        if ok not in code_org:
            code_org[ok] = [sp["core"](rng) for _ in range(3)]
        pk = (prep, dom)
        if pk not in code_prep:
            code_prep[pk] = [sp["suf"](rng) for _ in range(4)]

        pres = code_hum[hk]
        cores = code_org[ok]
        sufs = code_prep[pk]
        if not use_slot_coupling:
            cands = [list(p) + list(cores[0]) + list(s) for p in pres for s in sufs]
            cands = [c for c in cands if c] or [["y"]]
            res = (cands, [1.0] * len(cands))
            tup_cache[cache_k] = res
            return res

        bi_lp = dd["bi_logp"]
        def_lp = dd["default_logp"]
        cands, lps = [], []
        seen_u = set()
        for p in pres:
            for c in cores:
                for s in sufs:
                    u = list(p) + list(c) + list(s)
                    tu = tuple(u)
                    if not u or tu in seen_u:
                        continue
                    seen_u.add(tu)
                    # Mild length anchor toward FIT mean (~4.25 units)
                    lp = _word_inner_logp(u, bi_lp, def_lp) - 0.18 * abs(len(u) - dd["mean_len"])
                    cands.append(u)
                    lps.append(lp)
        if not cands:
            res = ([["y"]], [1.0])
        else:
            mx = max(lps)
            wts = [math.exp(beta_inner * (lp - mx)) for lp in lps]
            # Keep top 10 Boltzmann-weighted realizations for fast within-line sampling
            order = sorted(range(len(cands)), key=lambda i: -wts[i])[:10]
            res = ([cands[i] for i in order], [wts[i] for i in order])
        tup_cache[cache_k] = res
        return res

    # Parse folio number for R121 leaf-level (fNr -> fNv) session carryover!
    def leaf_id_of(pg: str) -> str:
        m = re.match(r"^f(\d+)[rv]", pg)
        return f"leaf_{m.group(1)}" if m else pg

    # Assign each leaf a focused session state (1 primary Culpeper entry + a leaf-scoped active
    # subset of 14 preferred core tuples shared across fNr <-> fNv, reset independently across
    # facing pages fNv -> f(N+1)r -> reproduces R121 leaf-turn coupling without facing-page leakage!).
    leaf_catalog: dict[tuple[str, str], list] = {}
    leaf_focus_words: dict[tuple[str, str], list[list[str]]] = {}
    page_catalog: dict[str, tuple[list, list]] = {}

    def get_page_tuples(pg: str, cu: str):
        pool_e = dry_ents if cu == "A" else liq_ents
        lid = (leaf_id_of(pg), cu)
        if use_r121_leaf_turn:
            if lid not in leaf_catalog:
                chosen = [pool_e[rng.randrange(len(pool_e))] for _ in range(2)]
                tups = [tup for ent in chosen for tup in ent]
                leaf_catalog[lid] = tups
                # Sample 12 leaf-scoped session barcode realizations shared between r & v of this leaf
                focus = []
                for _ in range(12):
                    t_f = tups[rng.randrange(len(tups))]
                    fc, fw = get_coupled_candidates(t_f, cu)
                    focus.append(rng.choices(fc, weights=fw)[0])
                leaf_focus_words[lid] = focus
            if pg not in page_catalog:
                loc = [pool_e[rng.randrange(len(pool_e))] for _ in range(2)]
                loc_tups = [tup for ent in loc for tup in ent]
                page_catalog[pg] = (leaf_catalog[lid], loc_tups)
            return page_catalog[pg], leaf_focus_words[lid]
        else:
            if pg not in page_catalog:
                chosen = [pool_e[rng.randrange(len(pool_e))] for _ in range(4)]
                tups = [tup for ent in chosen for tup in ent]
                page_catalog[pg] = (tups, tups)
            return page_catalog[pg], []

    # Generate running text line by line
    cur_pg, prev_ix = None, []
    for ix in L107.lines_of(run):
        t0 = run[ix[0]]
        pg = t0["pg"]
        if pg != cur_pg:
            cur_pg, prev_ix = pg, []
        cu = "B" if t0.get("cu") == "B" else "A"
        (leaf_tups, loc_tups), leaf_focus = get_page_tuples(pg, cu)

        written = []
        used_in_line = set()
        prev_tup = None
        for j, i in enumerate(ix):
            # Mild leaf-session carryover (12% chance to draw/vary from this leaf's shared session vocabulary)
            if use_r121_leaf_turn and leaf_focus and rng.random() < 0.14:
                base_w = list(rng.choice(leaf_focus))
                if rng.random() < 0.45 and use_slot_coupling:
                    dd = dom_data[cu]
                    ed_c = [L107.S.edit(rng, base_w) for _ in range(4)]
                    ed_c = [e for e in ed_c if e and e[-1] not in ("m", "g")] or [base_w]
                    w = max(ed_c, key=lambda e: _word_inner_logp(e, dd["bi_logp"], dd["default_logp"]))
                else:
                    w = base_w
                run[i]["u"] = list(w) or ["y"]
                written.append(run[i]["u"])
                used_in_line.add(tuple(run[i]["u"]))
                continue

            # Mild Markov facet persistence along a line (shares 1 facet with previous tuple at rate p_persist!)
            src_pool = leaf_tups if (use_r121_leaf_turn and rng.random() < 0.62) else loc_tups
            if prev_tup is not None and p_persist > 0 and rng.random() < p_persist:
                # Keep 1 facet (humoral or prep) from previous word, draw new organ/symptom from page catalog
                nxt = src_pool[rng.randrange(len(src_pool))]
                if rng.random() < 0.5:
                    tup = (prev_tup[0], nxt[1], nxt[2], nxt[3], cu)
                else:
                    tup = (nxt[0], nxt[1], nxt[2], prev_tup[3], cu)
            else:
                tup = src_pool[rng.randrange(len(src_pool))]
            prev_tup = tup

            cands, base_wts = get_coupled_candidates(tup, cu)
            # Softly prefer avoiding exact duplicates inside the same line (keeps cpl & ttr realistic)
            fresh_idx = [ci for ci, c in enumerate(cands) if tuple(c) not in used_in_line]
            if fresh_idx:
                cands = [cands[ci] for ci in fresh_idx]
                base_wts = [base_wts[ci] for ci in fresh_idx]

            if j > 0 and lam_junc > 0 and written:
                row = T.get(written[-1][-1])
                if row is None:
                    wts = base_wts
                else:
                    wts = [
                        bw * ((row.get(x[0], 1e-4) / Pf.get(x[0], 1e-4)) ** lam_junc)
                        for x, bw in zip(cands, base_wts)
                    ]
                w = rng.choices(cands, weights=wts)[0]
            else:
                w = rng.choices(cands, weights=base_wts)[0]

            # Calibrated symmetric vertical-neighbor 1-edit coupling (C11 / cpl)
            if j > 0 and prev_ix and copy_p > 0 and rng.random() < copy_p:
                pj = rng.choice(prev_ix)
                src = list(run[pj]["u"])
                if use_slot_coupling:
                    dd = dom_data[cu]
                    ed_cands = [L107.S.edit(rng, src) for _ in range(4)]
                    ed_cands = [e for e in ed_cands if e and e[-1] not in ("m", "g")] or [src]
                    elps = [_word_inner_logp(e, dd["bi_logp"], dd["default_logp"]) for e in ed_cands]
                    emx = max(elps)
                    ewts = [math.exp(beta_inner * (lp - emx)) for lp in elps]
                    v = rng.choices(ed_cands, weights=ewts)[0]
                else:
                    v = L107.S.edit(rng, src)
                if rng.random() < 0.5:
                    w = v
                else:
                    w = src
                    run[pj]["u"] = list(v) or ["y"]

            run[i]["u"] = list(w) or ["y"]
            written.append(run[i]["u"])
            used_in_line.add(tuple(run[i]["u"]))
        prev_ix = list(ix)

    # Labels: C9 independent-register FIT label slot-code (distinct from running text!)
    if use_slot_coupling:
        sp_lp = L107.Sampler(collections.Counter(lab_data["pre"]), 0.9)
        sp_lc = L107.Sampler(collections.Counter(lab_data["core"]), 0.9)
        sp_ls = L107.Sampler(collections.Counter(lab_data["suf"]), 0.9)
        dd_a = dom_data["A"]
        for t in lab:
            if rng.random() < 0.35:
                cu = "B" if t.get("cu") == "B" else "A"
                pool_e = dry_ents if cu == "A" else liq_ents
                tup = pool_e[rng.randrange(len(pool_e))][0]
                lc, lw = get_coupled_candidates(tup, cu)
                t["u"] = rng.choices(lc, weights=lw)[0]
            else:
                lcands = [list(sp_lp(rng)) + list(sp_lc(rng)) + list(sp_ls(rng)) for _ in range(4)]
                lcands = [c for c in lcands if c] or [["o", "l"]]
                lps = [_word_inner_logp(u, dd_a["bi_logp"], dd_a["default_logp"]) for u in lcands]
                mx = max(lps)
                t["u"] = rng.choices(lcands, weights=[math.exp(beta_inner * (lp - mx)) for lp in lps])[0]
    else:
        for t in lab:
            cu = "B" if t.get("cu") == "B" else "A"
            pool_e = dry_ents if cu == "A" else liq_ents
            tup = pool_e[rng.randrange(len(pool_e))][0]
            lc, lw = get_coupled_candidates(tup, cu)
            t["u"] = rng.choices(lc, weights=lw)[0]

    if use_r127_c3b:
        return apply_edges_r127_hybrid(run, lab, seed, set_frac=set_frac, apply_e3_lab=True)
    return L107.apply_edges(run, lab, seed, "SPELL")


# =============================================================================
# 3. Cross-Battery Adapter (R144 slot_balance + R145 U1+S1/U2+S3 + R148 K=25 dH2)
# =============================================================================

def eval_r144_r145_r148(run: list[dict], seed: int = 150) -> dict:
    """Evaluate any token stream on our certified R144/R145/R148 metrics (reusing scripts148!)."""
    lines = []
    for ix in L107.lines_of(run):
        ws = ["".join(run[i]["u"]) for i in ix]
        if ws:
            lines.append(ws)
    res_j = M148.eval_proposal_j_profile(lines, seed=seed)
    res_k = M148.eval_proposal_k_clusters(lines, ks=(25,), n_null=15, seed=seed + 10)
    k25 = res_k["25"]
    return {
        "slot_gain_full": res_j["gain_pos"],
        "slot_gain_init": res_j["gain_init"],
        "slot_gain_med": res_j["gain_med"],
        "slot_gain_fin": res_j["gain_final"],
        "slot_balance": res_j["slot_balance"],
        "k25_dH2": k25["dh2"],
        "k25_dH3": k25["dh3"],
        "k25_ari": k25["ari"],
        "r145_u2s3_dH": res_j["u2s3_dh"],
        "r145_u2s3_OFC": res_j["u2s3_ofc"],
        "r145_wp_z": res_j["u2s1_wp_z_fit"],
    }


def main():
    t0 = time.time()
    print("=== ROUND 150 (WAVE-4 PROPOSAL L): MARKOV-COUPLED R2_BARCODE_2DOM STRESS TEST ===")

    # Load R119's exact 30-split bifolium sd_half & install identical canonical split (SEED=11901)
    r119_json = json.load(open(WT / "results119" / "r107v2_wave3_ac.json"))
    sd_half = r119_json["split_design"]["sd_half"]
    canon_side, n_fit, n_eval = R119.build_equal_token_bifolium_split(seed=SEED)
    R119.install_split(canon_side)
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    fit_bat = L107.battery(fr, fl)
    eval_bat = L107.battery(er, el)

    # -------------------------------------------------------------------------
    # STEP 1: BLIND CONTROL GATES (MUST ALL PASS BEFORE EVALUATING M1..M3 ON EVAL!)
    # -------------------------------------------------------------------------
    print("\n--- STEP 1: BLIND CONTROL GATES ---")
    sanity = R119.eval_against_target(fit_bat, eval_bat, sd_half)
    g1_pass = bool(sanity["n_constraints_met"] >= 13 and sanity["D"] <= 1.2)
    print(f"  GATE 1 (voynich_FIT vs EVAL): {sanity['n_constraints_met']}/14, {sanity['n_metrics_met']}/25, D={sanity['D']} -> {'PASS' if g1_pass else 'FAIL'}")

    # Negative controls: R2_prose_culpeper & shuffled_voynich (2 seeds each)
    r2_prose_par = {"m": 1.4, "pi": 0.65, "v": 0.15, "kappa": 0.5, "e1": "SPELL"}
    prose_rows = [L107.battery(*L107.gen_R2(r2_prose_par, SEED + 2000 + s, "eval", src="culpeper")) for s in range(2)]
    shuf_rows = [L107.battery(*L107.control("shuffled", SEED + 2100 + s, "eval")) for s in range(2)]
    ev_prose = R119.eval_against_target(L107.mean_vec(prose_rows), eval_bat, sd_half)
    ev_shuf = R119.eval_against_target(L107.mean_vec(shuf_rows), eval_bat, sd_half)
    g2_pass = bool(
        (not ev_prose["constraints_met"]["C10+"]) and (not ev_prose["viable_3sd"])
        and (not ev_shuf["constraints_met"]["C10+"]) and (not ev_shuf["constraints_met"]["R80/82"])
        and (not ev_shuf["viable_3sd"])
    )
    print(f"  GATE 2 (Neg Controls): prose D={ev_prose['D']}(C10+={ev_prose['constraints_met']['C10+']}), shuf D={ev_shuf['D']}(C10+={ev_shuf['constraints_met']['C10+']}, cpl={ev_shuf['constraints_met']['R80/82']}) -> {'PASS' if g2_pass else 'FAIL'}")

    # Build FIT-only coupled codebook & check parameter cap
    dom_data, lab_data, n_params = build_fit_coupled_tables()
    print(f"  FIT-only coupled codebook built: total active parameters = {n_params} (cap <= 1,500)")

    # Gate 3: R121 leaf-turn detector blind pilot (on full voynich skeleton via FIT-calibrated leaf-coupled vs uncoupled synthetic!)
    # Use FIT-half pages only for blind detector calibration (zero EVAL peeking!)
    syn_coupled, _ = gen_proposal_l_barcode(15001, "fit", dom_data, lab_data, use_r121_leaf_turn=True, copy_p=0.04, p_persist=0.14)
    syn_uncoupled, _ = gen_proposal_l_barcode(15002, "fit", dom_data, lab_data, use_r121_leaf_turn=False, copy_p=0.04, p_persist=0.14)
    r121_pc = eval_r121_leaf_turn(syn_coupled, n_perm=300, seed=151)
    r121_nc = eval_r121_leaf_turn(syn_uncoupled, n_perm=300, seed=152)
    g3_pass = bool(r121_pc["turn_whole"] > 1.05 and r121_pc["turn_p"] <= 0.02 and abs(r121_nc["turn_whole"] - 1.0) < 0.05)
    print(f"  GATE 3 (R121 Detector on FIT): PC turn={r121_pc['turn_whole']:.4f}(p={r121_pc['turn_p']}, facing={r121_pc['facing_whole']:.4f}) | NC turn={r121_nc['turn_whole']:.4f}(p={r121_nc['turn_p']}) -> {'PASS' if g3_pass else 'FAIL'}")

    all_gates = bool(g1_pass and g2_pass and g3_pass and n_params <= 1500)
    ctrl_out = {
        "all_passed": all_gates,
        "n_fit_params": n_params,
        "gate1_sanity": sanity,
        "gate2_prose": ev_prose,
        "gate2_shuf": ev_shuf,
        "gate3_r121_pc": r121_pc,
        "gate3_r121_nc": r121_nc,
    }
    (OUT / "controls_150.json").write_text(json.dumps(ctrl_out, indent=2))
    if not all_gates:
        raise RuntimeError("Round 150 blind control gates FAILED — refusing to evaluate on voynich_EVAL!")
    print("=== ALL ROUND 150 BLIND CONTROL GATES: PASS ===\n")

    # -------------------------------------------------------------------------
    # STEP 2: FIT-ONLY HYPERPARAMETER CALIBRATION (ZERO EVAL PEEKING!)
    # -------------------------------------------------------------------------
    print("--- STEP 2: FIT-ONLY HYPERPARAMETER CALIBRATION (against voynich_FIT only!) ---")
    best_cfg = None
    best_fit_d = 999.0
    fit_grid_log = []
    for beta_inner, copy_p, set_frac, p_persist in (
        (0.65, 0.095, 0.45, 0.20),
        (0.95, 0.095, 0.45, 0.20),
        (1.25, 0.095, 0.45, 0.20),
        (0.95, 0.115, 0.40, 0.30),
        (0.80, 0.085, 0.48, 0.25),
    ):
        rr_f, ll_f = gen_proposal_l_barcode(
            15099, "fit", dom_data, lab_data,
            use_slot_coupling=True, use_r127_c3b=True, use_r121_leaf_turn=True,
            beta_inner=beta_inner, copy_p=copy_p, set_frac=set_frac, p_persist=p_persist,
        )
        bf = L107.battery(rr_f, ll_f)
        ef = R119.eval_against_target(bf, fit_bat, sd_half)
        row = {"beta_inner": beta_inner, "copy_p": copy_p, "set_frac": set_frac, "p_persist": p_persist, "D_fit": ef["D"], "n_c": ef["n_constraints_met"], "n_m": ef["n_metrics_met"], "h2": ef["key_metrics"]["h2"], "F1": ef["key_metrics"]["F1"], "cpl": ef["key_metrics"]["cpl"], "R_ls": ef["key_metrics"]["R_ls"], "ttr": ef["key_metrics"]["ttr"]}
        fit_grid_log.append(row)
        print(f"  FIT grid beta={beta_inner} copy_p={copy_p} set={set_frac} pers={p_persist} -> D_fit={ef['D']:.3f} ({ef['n_constraints_met']}/14, {ef['n_metrics_met']}/{len(L107.METRICS)}, h2={ef['key_metrics']['h2']}, F1={ef['key_metrics']['F1']}, cpl={ef['key_metrics']['cpl']}, R_ls={ef['key_metrics']['R_ls']}, ttr={ef['key_metrics']['ttr']})")
        if ef["D"] < best_fit_d:
            best_fit_d = ef["D"]
            best_cfg = (beta_inner, copy_p, set_frac, p_persist)

    opt_beta, opt_copy_p, opt_set_frac, opt_p_persist = best_cfg
    print(f"  Locked FIT-selected config: beta={opt_beta}, copy_p={opt_copy_p}, set_frac={opt_set_frac}, p_persist={opt_p_persist} (D_fit={best_fit_d:.3f})\n")

    # -------------------------------------------------------------------------
    # STEP 3: LOCKED HELD-OUT EVALUATION ON voynich_EVAL (4-STEP ABLATION LADDER!)
    # -------------------------------------------------------------------------
    print("--- STEP 3: HELD-OUT EVALUATION ON voynich_EVAL (4-STEP ABLATION LADDER) ---")
    arms = collections.OrderedDict([
        ("M0_R2_barcode_2dom", lambda s: R119.gen_R2_barcode(s, "eval", two_domain=True, synthetic_pos=False)),
        ("M1_slot_coupled_C4", lambda s: gen_proposal_l_barcode(
            s, "eval", dom_data, lab_data,
            use_slot_coupling=True, use_r127_c3b=False, use_r121_leaf_turn=False,
            beta_inner=opt_beta, copy_p=0.12, p_persist=0.0,
        )),
        ("M2_plus_R127_C3b", lambda s: gen_proposal_l_barcode(
            s, "eval", dom_data, lab_data,
            use_slot_coupling=True, use_r127_c3b=True, use_r121_leaf_turn=False,
            beta_inner=opt_beta, copy_p=0.12, set_frac=opt_set_frac, p_persist=0.0,
        )),
        ("M3_markov_leaf_turn", lambda s: gen_proposal_l_barcode(
            s, "eval", dom_data, lab_data,
            use_slot_coupling=True, use_r127_c3b=True, use_r121_leaf_turn=True,
            beta_inner=opt_beta, copy_p=opt_copy_p, set_frac=opt_set_frac, p_persist=opt_p_persist,
        )),
    ])

    # Voynich EVAL cross-battery reference
    voy_cross = eval_r144_r145_r148(er, seed=1500)
    voy_r121 = eval_r121_leaf_turn(L107.voynich(), n_perm=300, seed=1500)
    print(f"  [voynich_EVAL target] slot_bal={voy_cross['slot_balance']:.3f}, k25_dH2={voy_cross['k25_dH2']:+.4f}, U2S3_OFC={voy_cross['r145_u2s3_OFC']:.3f}, WP_z={voy_cross['r145_wp_z']:+.2f} | full R121 turn={voy_r121['turn_whole']:.4f}(p={voy_r121['turn_p']}) vs facing={voy_r121['facing_whole']:.4f}")

    arm_results = collections.OrderedDict()
    n_seeds = 4
    for aname, gen_fn in arms.items():
        rows_b = []
        ab_accs = []
        cigs_a, cigs_b = [], []
        seed0_run = None
        for s in range(n_seeds):
            rr, ll = gen_fn(SEED + 3000 + s)
            if s == 0:
                seed0_run = rr
            rows_b.append(L107.battery(rr, ll))
            ab_accs.append(R119.herbal_currier_ab_separability(rr))
            cigs_a.append(R119.cig_shares([t for t in rr if t.get("cu") == "A"]))
            cigs_b.append(R119.cig_shares([t for t in rr if t.get("cu") == "B"]))

        mv = L107.mean_vec(rows_b)
        ev = R119.eval_against_target(mv, eval_bat, sd_half)
        ev["n_seeds"] = n_seeds
        ev["per_seed_D"] = [round(L107.dist(L107.zvec(r, eval_bat, sd_half)), 4) for r in rows_b]
        ev["mean_herbal_ab_acc"] = round(float(np.mean([x for x in ab_accs if x is not None])), 4)
        ev["cig_A_seed0"] = cigs_a[0]
        ev["cig_B_seed0"] = cigs_b[0]
        ev["cross_battery"] = eval_r144_r145_r148(seed0_run, seed=1550)
        ev["r121_eval_half"] = eval_r121_leaf_turn(seed0_run, n_perm=300, seed=1560)
        arm_results[aname] = ev

        km = ev["key_metrics"]
        cb = ev["cross_battery"]
        r121 = ev["r121_eval_half"]
        print(
            f"  {aname:20s}: {ev['n_constraints_met']:2d}/14, {ev['n_metrics_met']:2d}/25, D={ev['D']:.4f} "
            f"(viable_3sd={ev['viable_3sd']}, core5={ev['core_5_met']}) | "
            f"h2={km['h2']:.3f} wl={km['wl']:.3f} cpl={km['cpl']:.3f} R_ls={km['R_ls']:.3f} "
            f"nwce={km['nwce_pp']:.3f} wo1={km['wo_res1']:.4f} | "
            f"bal={cb['slot_balance']:.3f} dH2(25)={cb['k25_dH2']:+.4f} WPz={cb['r145_wp_z']:+.1f} | "
            f"turn={r121['turn_whole']:.3f} vs face={r121['facing_whole']:.3f}"
        )

    # Also test M3 on FULL corpus skeleton for full-power R121 leaf-turn check (strictly using FIT-trained codebook!)
    m3_full_run, _ = gen_proposal_l_barcode(
        SEED + 9999, "eval", dom_data, lab_data,
        use_slot_coupling=True, use_r127_c3b=True, use_r121_leaf_turn=True,
        beta_inner=opt_beta, copy_p=opt_copy_p, set_frac=opt_set_frac, p_persist=opt_p_persist,
    )
    # Build combined FIT+EVAL generated stream for full-codex R121 check
    m3_fit_run, _ = gen_proposal_l_barcode(
        SEED + 9998, "fit", dom_data, lab_data,
        use_slot_coupling=True, use_r127_c3b=True, use_r121_leaf_turn=True,
        beta_inner=opt_beta, copy_p=opt_copy_p, set_frac=opt_set_frac, p_persist=opt_p_persist,
    )
    # Interleave back into manuscript page order
    pg_order = [t["pg"] for t in L107.voynich()]
    seen_pg = []
    for p in pg_order:
        if not seen_pg or seen_pg[-1] != p:
            if p not in seen_pg:
                seen_pg.append(p)
    by_p_m3 = collections.defaultdict(list)
    for t in m3_fit_run + m3_full_run:
        by_p_m3[t["pg"]].append(t)
    m3_whole = [t for p in seen_pg for t in by_p_m3[p]]
    m3_r121_full = eval_r121_leaf_turn(m3_whole, n_perm=500, seed=1599)
    print(f"\n  [M3 full-codex R121 check] n_turns={m3_r121_full['n_turns']}, turn_whole={m3_r121_full['turn_whole']:.4f}(z={m3_r121_full['turn_z']:+.2f}, p={m3_r121_full['turn_p']}) vs facing={m3_r121_full['facing_whole']:.4f}(z={m3_r121_full['facing_z']:+.2f}, p={m3_r121_full['facing_p']})")

    # Determine pre-specified verdict
    m3 = arm_results["M3_markov_leaf_turn"]
    if m3["viable_3sd"]:
        verdict = "VIABLE_3SD_ACHIEVED"
    elif m3["D"] < 3.5 and m3["n_constraints_met"] >= 8:
        verdict = "MAJOR_GAP_CLOSURE_NOT_YET_VIABLE"
    else:
        verdict = "PARTIAL_OR_NO_IMPROVEMENT"

    out = {
        "round": "150_wave4_proposal_l_markov_barcode",
        "verdict": verdict,
        "n_fit_params": n_params,
        "fit_grid_log": fit_grid_log,
        "locked_fit_config": {"beta_inner": opt_beta, "copy_p": opt_copy_p, "set_frac": opt_set_frac, "p_persist": opt_p_persist, "D_fit": round(best_fit_d, 4)},
        "voynich_eval_target": {k: round(v, 5) if isinstance(v, float) and math.isfinite(v) else v for k, v in eval_bat.items()},
        "voynich_eval_cross_battery": voy_cross,
        "voynich_full_r121": voy_r121,
        "m3_full_r121": m3_r121_full,
        "arms": arm_results,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    (OUT / "eval_150.json").write_text(json.dumps(out, indent=2))
    print(f"\nVERDICT: {verdict} | Elapsed: {out['elapsed_sec']}s -> {OUT / 'eval_150.json'}")


if __name__ == "__main__":
    main()
