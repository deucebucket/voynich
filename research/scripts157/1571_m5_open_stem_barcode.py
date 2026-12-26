#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 157 (Proposal P, Wave 5b): M5 open-stem, medial-aware ordered barcode simulator.

Prereg: scripts157/PREREG157_PROPOSAL_P_M5_OPEN_STEM_BARCODE.md + PREREG157_ADDENDUM_A.md (both before any EVAL).
Builds on Round 154 (scripts154/1541_m4_lexicalized_barcode.py), imported, not reimplemented:
split, R107_v2 battery, R119 yardstick, R150 R121 / cross-battery, R154 morph tables and edges.

Ablation: M5a (medial-class phrase order) -> M5b (+ Pitman-Yor open stem bank) -> M5c (+ FIT line-start
stem register replacing the SET/SPELL blend).  Controls -> results157/controls_157.json BEFORE any
voynich_EVAL generation; evaluation -> results157/eval_157.json.
No meanings are assigned: facet / concept / stem name generator parts only.
"""
from __future__ import annotations
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, code_root  # noqa: E402  (portability: no hard-coded paths)

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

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

HERE = pathlib.Path(__file__).resolve().parent
ROOT = main_root()
WT = code_root()          # R154 imports resolve against checkout (same as R154)
sys.path.insert(0, str(WT / "scripts154"))
M4 = importlib.import_module("1541_m4_lexicalized_barcode")
L107, R119, R150 = M4.L107, M4.R119, M4.R150
R98 = L107.R98

OUT = HERE.parent / "results157"
OUT.mkdir(exist_ok=True)
SEED = 11901            # same split seed as R154
M4C_D = 5.0678
PFX4 = ("s", "d", "t", "y")

# R154 locked values (eval_154.json locked_fit_config)
R154_LOCK = dict(beta_inner=0.62, p_twin=0.12, lam_phrase=1.2, p_colloc=0.08, copy_p=0.075, set_frac=0.76, p_lab_share=0.12)


# =============================================================================
# FIT-only tables for M5
# =============================================================================
def core_key(u):
    pr, co, su = M4.split_natural_3slot(tuple(u))
    return co if co else su


def kmeans(X, k, seed, iters=50):
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), k, replace=False)].copy()
    lab = np.zeros(len(X), int)
    for _ in range(iters):
        d = ((X[:, None, :] - C[None, :, :]) ** 2).sum(-1)
        lab = d.argmin(1)
        for j in range(k):
            if np.any(lab == j):
                C[j] = X[lab == j].mean(0)
    return lab


def build_fit_m5_tables():
    dom_data, lab_data, phrase_data, n_params = M4.build_fit_m4_tables()
    fr, fl = L107.half("fit")
    lines_fit = L107.lines_of(fr)

    # --- M5a medial classes (60 map + 36 trans + 18 pos)
    kc = collections.Counter(core_key(t["u"]) for t in fr)
    top60 = [k for k, _ in kc.most_common(60)]
    top20 = {k: i for i, (k, _) in enumerate(kc.most_common(20))}
    prof = collections.defaultdict(lambda: np.zeros(21))
    for ix in lines_fit:
        ks = [core_key(fr[i]["u"]) for i in ix]
        for a, b in zip(ks[:-1], ks[1:]):
            prof[a][top20.get(b, 20)] += 1
    X = np.array([prof[k] / max(prof[k].sum(), 1) for k in top60])
    lab = kmeans(X, 6, 157)
    medial_map = {k: int(c) for k, c in zip(top60, lab)}

    def medial_class(u):
        return medial_map.get(core_key(u), 5)

    trans = np.ones((6, 6)); pos = np.ones((3, 6)); marg = np.ones(6)
    for ix in lines_fit:
        L = len(ix)
        if L < 2:
            continue
        cs = [medial_class(fr[i]["u"]) for i in ix]
        for j, c in enumerate(cs):
            marg[c] += 1
            pos[0 if j == 0 else (2 if j == L - 1 else 1), c] += 1
            if j:
                trans[cs[j - 1], c] += 1
    marg /= marg.sum(); trans /= trans.sum(1, keepdims=True); pos /= pos.sum(1, keepdims=True)
    medial = {"map": medial_map, "fn": medial_class, "pmi": trans / marg[None, :], "pos_pmi": pos / marg[None, :],
              "class_sizes": collections.Counter(medial_map.values())}
    n_params += 60 + 36 + 18

    # --- M5b core Markov chain per domain (bigrams c>=4) + core length probs 0..6
    chains = {}
    for dom in ("A", "B"):
        bi = collections.Counter(); lc = collections.Counter()
        for t in fr:
            if t.get("cu") != dom:
                continue
            _, co, _ = M4.split_natural_3slot(tuple(t["u"]))
            lc[min(len(co), 6)] += 1
            seq = ("^",) + co + ("$",)
            for a, b in zip(seq[:-1], seq[1:]):
                bi[(a, b)] += 1
        nxt = collections.defaultdict(dict)
        for (a, b), c in bi.items():
            if c >= 4:
                nxt[a][b] = c
        tot = sum(lc.values())
        chains[dom] = {"next": {a: dict(v) for a, v in nxt.items()},
                       "len_p": [lc[i] / tot for i in range(7)]}
        n_params += sum(len(v) for v in nxt.values()) + 7
    n_params += 3  # theta, d, p_open

    # --- M5c FIT line-start register (<=12 types) + q_reg, q_l, s_spell
    ls_c, md_c = collections.Counter(), collections.Counter()
    for ix in lines_fit:
        if len(ix) < 2:
            continue
        ls_c[tuple(fr[ix[0]]["u"])] += 1
        for i in ix[1:-1]:
            md_c[tuple(fr[i]["u"])] += 1
    nls, nmd = sum(ls_c.values()), sum(md_c.values())
    reg = []
    for w, n in ls_c.items():
        # Addendum A: PFX4 prefix + short a/o stem (R127 register), 2..4 units, FIT ls count >= 10
        if (n < 10 or not (2 <= len(w) <= 4) or w[0] not in PFX4 or w[1] not in ("a", "o")
                or len(w) - 1 > 3 or any("@" in x for x in w)):
            continue
        r_ls, r_md = n / nls, md_c[w] / nmd
        if r_md == 0 or r_ls / r_md > 1.2:
            reg.append((r_ls - r_md, w, n, (r_ls / r_md) if r_md else None))
    reg.sort(reverse=True)
    reg = reg[:12]
    register = {"words": [list(w) for _, w, _, _ in reg], "wts": [e for e, _, _, _ in reg],
                "table": [{"w": "".join(w), "excess": round(e, 5), "ls_n": n, "ratio": r and round(r, 3)} for e, w, n, r in reg]}
    n_params += len(reg) + 3
    return dom_data, lab_data, phrase_data, medial, chains, register, n_params


class PYBank:
    """Pitman-Yor (Chinese restaurant) bank of cores; new cores minted by the FIT core Markov chain."""

    def __init__(self, chain, theta, d, rng):
        self.chain, self.theta, self.d, self.rng = chain, theta, d, rng
        self.cores, self.counts = [], []

    def mint(self):
        rng, ch = self.rng, self.chain
        L = rng.choices(range(7), weights=ch["len_p"])[0]
        out, prev = [], "^"
        for _ in range(L):
            opts = {b: c for b, c in ch["next"].get(prev, {}).items() if b != "$"}
            if not opts:
                break
            prev = rng.choices(list(opts), weights=list(opts.values()))[0]
            out.append(prev)
        return tuple(out)

    def draw(self):
        n, K = sum(self.counts), len(self.cores)
        if K == 0 or self.rng.random() < (self.theta + self.d * K) / (n + self.theta):
            c = self.mint()
            self.cores.append(c); self.counts.append(1)
            return c
        i = self.rng.choices(range(K), weights=[x - self.d for x in self.counts])[0]
        self.counts[i] += 1
        return self.cores[i]


# =============================================================================
# M5 generator (R154 gen_m4_barcode with the three preregistered changes)
# =============================================================================
def gen_m5(seed, half_name, T5, *, medial_order=True, open_stem=False, register=False,
           use_r121_leaf_turn=True, beta_inner=0.62, p_twin=0.12, lam_phrase=1.2, p_colloc=0.08,
           copy_p=0.075, p_persist=0.25, set_frac=0.76, p_lab_share=0.12, alpha_slot=0.92,
           theta=8.0, d=0.5, p_open=0.15, q_reg=0.25, q_l=0.5, s_spell=1.0):
    dom_data, lab_data, phrase_data, medial, chains, reg, _ = T5
    L107.pools()
    T, Pf = L107._C["T"], L107._C["P"]
    rng = random.Random(seed)
    run, lab = L107.half(half_name)
    culp_ents = L107.source("culpeper", half_name)
    _, dry_ents, liq_ents = R119.parse_culpeper_barcodes(culp_ents)

    if medial_order:
        cls_fn, cls_pmi, cls_pos_pmi = medial["fn"], medial["pmi"], medial["pos_pmi"]
    else:
        cls_fn, cls_pmi, cls_pos_pmi = M4.word_role_class, phrase_data["cls_pmi"], phrase_data["cls_pos_pmi"]

    samplers = {dom: {k: L107.Sampler(collections.Counter(dom_data[dom]["top_" + k]), alpha_slot) for k in ("pre", "core", "suf")}
                for dom in ("A", "B")}
    banks = {}

    def bank(f2, dom):
        if (f2, dom) not in banks:
            banks[(f2, dom)] = PYBank(chains[dom], theta, d, rng)
        return banks[(f2, dom)]

    code_f1, code_f2, code_f3, lex_entry = {}, {}, {}, {}

    def get_morph_candidates(tup, dom):
        hum, org, sym, prep, _ = tup
        ck = (hum, org, sym, prep, dom)
        if ck in lex_entry:
            return lex_entry[ck]
        dd, sp = dom_data[dom], samplers[dom]
        f1, f2, f3 = M4._balanced_facet_keys(tup)
        if (f1, dom) not in code_f1:
            code_f1[(f1, dom)] = [sp["pre"](rng) for _ in range(3)]
        if open_stem:
            cores = [bank(f2, dom).draw() for _ in range(3)]
        else:
            if (f2, dom) not in code_f2:
                code_f2[(f2, dom)] = [sp["core"](rng) for _ in range(3)]
            cores = code_f2[(f2, dom)]
        if (f3, dom) not in code_f3:
            code_f3[(f3, dom)] = [sp["suf"](rng) for _ in range(3)]
        cands, lps, seen = [], [], set()
        for p in code_f1[(f1, dom)]:
            for c in cores:
                for s in code_f3[(f3, dom)]:
                    u = list(p) + list(c) + list(s)
                    if not u or tuple(u) in seen or len(u) > 9:
                        continue
                    seen.add(tuple(u))
                    lp = M4._word_inner_logp(u, dd["bi_logp"], dd["default_logp"]) + 0.16 * math.log(max(dd["len_prob"].get(len(u), 0.005), 0.005))
                    cands.append(u); lps.append(lp)
        if not cands:
            lex_entry[ck] = ([["o", "l"]], [1.0])
            return lex_entry[ck]
        mx = max(lps)
        wts = [math.exp(beta_inner * (lp - mx)) for lp in lps]
        prim = rng.choices(range(len(cands)), weights=wts)[0]
        forms, fwts = [cands[prim]], [0.72]
        others = [i for i in range(len(cands)) if i != prim]
        if others:
            allow = rng.random() < p_twin
            filt = [i for i in others if not ((cands[i][1:] == cands[prim][1:]) and ({cands[i][0], cands[prim][0]} in ({"qo", "o"}, {"ch", "sh"})) and not allow)] or others
            n_extra = 2 if rng.random() < 0.45 else 1
            for _ in range(min(n_extra, len(filt))):
                pick = rng.choices(filt, weights=[wts[i] for i in filt])[0]
                forms.append(cands[pick]); fwts.append(0.28 / n_extra); filt.remove(pick)
                if not filt:
                    break
        lex_entry[ck] = (forms, fwts)
        return lex_entry[ck]

    def reopen(w, tup, dom):
        pr, co, su = M4.split_natural_3slot(tuple(w))
        nc = bank(M4._balanced_facet_keys(tup)[1], dom).draw()
        u = list(pr) + list(nc) + list(su)
        return u if 1 <= len(u) <= 9 else list(w)

    def leaf_id_of(pg):
        m = re.match(r"^f(\d+)[rv]", pg)
        return f"leaf_{m.group(1)}" if m else pg

    leaf_catalog, leaf_pairs_d, page_catalog, colloc_next = {}, {}, {}, {}

    def clean_edit(base_w, dom):
        dd = dom_data[dom]
        ed = [L107.S.edit(rng, base_w) for _ in range(5)]
        ed = [e for e in ed if e and 1 <= len(e) <= 9 and e[-1] not in ("m", "g")] or [base_w]
        return max(ed, key=lambda e: M4._word_inner_logp(e, dd["bi_logp"], dd["default_logp"]))

    def page_tuples(pg, cu):
        pool_e = dry_ents if cu == "A" else liq_ents
        lid = (leaf_id_of(pg), cu)
        if use_r121_leaf_turn:
            if lid not in leaf_catalog:
                tups = [tup for ent in [pool_e[rng.randrange(len(pool_e))] for _ in range(2)] for tup in ent]
                leaf_catalog[lid] = tups
                pairs = []
                for _ in range(12):
                    fc, fw = get_morph_candidates(tups[rng.randrange(len(tups))], cu)
                    w0 = list(rng.choices(fc, weights=fw)[0])
                    pairs.append((w0, clean_edit(w0, cu)))
                leaf_pairs_d[lid] = pairs
            if pg not in page_catalog:
                page_catalog[pg] = (leaf_catalog[lid], [tup for ent in [pool_e[rng.randrange(len(pool_e))] for _ in range(2)] for tup in ent])
            return page_catalog[pg], leaf_pairs_d[lid]
        if pg not in page_catalog:
            tups = [tup for ent in [pool_e[rng.randrange(len(pool_e))] for _ in range(4)] for tup in ent]
            page_catalog[pg] = (tups, tups)
        return page_catalog[pg], []

    cur_pg, prev_ix = None, []
    for ix in L107.lines_of(run):
        t0 = run[ix[0]]
        pg = t0["pg"]
        if pg != cur_pg:
            cur_pg, prev_ix = pg, []
        cu = "B" if t0.get("cu") == "B" else "A"
        (leaf_tups, loc_tups), leaf_pairs = page_tuples(pg, cu)
        Ln, written, used, prev_tup, prev_cls = len(ix), [], set(), None, None
        for j, i in enumerate(ix):
            pbin = 0 if j == 0 else (2 if j == Ln - 1 else 1)
            if use_r121_leaf_turn and leaf_pairs and rng.random() < 0.13:
                w0, w1 = rng.choice(leaf_pairs)
                run[i]["u"] = list(w0 if rng.random() < 0.5 else w1) or ["o", "l"]
                written.append(run[i]["u"]); used.add(tuple(run[i]["u"])); prev_cls = cls_fn(run[i]["u"])
                continue
            if j > 0 and written and p_colloc > 0:
                ck = (cu, tuple(written[-1]))
                if ck in colloc_next and rng.random() < p_colloc and tuple(colloc_next[ck]) not in used:
                    run[i]["u"] = list(colloc_next[ck])
                    written.append(run[i]["u"]); used.add(tuple(run[i]["u"])); prev_cls = cls_fn(run[i]["u"])
                    continue
            src = leaf_tups if (use_r121_leaf_turn and rng.random() < 0.60) else loc_tups
            if prev_tup is not None and p_persist > 0 and rng.random() < p_persist:
                nx = src[rng.randrange(len(src))]
                wh = rng.randrange(3)
                tup = ((prev_tup[0], nx[1], nx[2], nx[3], cu) if wh == 0 else
                       (nx[0], prev_tup[1], nx[2], nx[3], cu) if wh == 1 else (nx[0], nx[1], nx[2], prev_tup[3], cu))
            else:
                tup = src[rng.randrange(len(src))]
            prev_tup = tup
            cands, bw = get_morph_candidates(tup, cu)
            cands, bw = list(cands), list(bw)
            if prev_cls is not None:
                for _ in range(2):
                    ac, aw = get_morph_candidates(src[rng.randrange(len(src))], cu)
                    cands += ac; bw += [0.35 * x for x in aw]
            fresh = [k for k, c in enumerate(cands) if tuple(c) not in used]
            if fresh:
                cands, bw = [cands[k] for k in fresh], [bw[k] for k in fresh]
            wts = list(bw)
            if j > 0 and written:
                row = T.get(written[-1][-1])
                if row is not None:
                    wts = [b * ((row.get(x[0], 1e-4) / Pf.get(x[0], 1e-4)) ** 1.1) for x, b in zip(cands, wts)]
                if prev_cls is not None and lam_phrase > 0:
                    wts = [b * ((cls_pmi[prev_cls, cls_fn(x)] * cls_pos_pmi[pbin, cls_fn(x)]) ** lam_phrase) for x, b in zip(cands, wts)]
            elif lam_phrase > 0:
                wts = [b * (cls_pos_pmi[pbin, cls_fn(x)] ** lam_phrase) for x, b in zip(cands, wts)]
            w = list(rng.choices(cands, weights=wts)[0])
            if open_stem and p_open > 0 and rng.random() < p_open:
                w = reopen(w, tup, cu)
            if j > 0 and written:
                ck = (cu, tuple(written[-1]))
                if ck not in colloc_next and len(colloc_next) < 400 and rng.random() < 0.35:
                    colloc_next[ck] = list(w)
            if j > 0 and prev_ix and copy_p > 0 and rng.random() < copy_p:
                pj = rng.choice(prev_ix)
                srcw = list(run[pj]["u"])
                v = clean_edit(srcw, cu)
                if rng.random() < 0.5:
                    w = v
                else:
                    w = srcw
                    run[pj]["u"] = list(v) or ["o", "l"]
            run[i]["u"] = list(w) or ["o", "l"]
            written.append(run[i]["u"]); used.add(tuple(run[i]["u"])); prev_cls = cls_fn(run[i]["u"])
        prev_ix = list(ix)

    # C9 labels (R154 code path)
    sp_lp, sp_lc, sp_ls = (L107.Sampler(collections.Counter(lab_data[k]), 0.92) for k in ("pre", "core", "suf"))
    dd_a = dom_data["A"]
    for t in lab:
        if rng.random() < p_lab_share:
            cu = "B" if t.get("cu") == "B" else "A"
            pool_e = dry_ents if cu == "A" else liq_ents
            lc_, lw_ = get_morph_candidates(pool_e[rng.randrange(len(pool_e))][0], cu)
            t["u"] = list(rng.choices(lc_, weights=lw_)[0])
        else:
            lcs = [list(sp_lp(rng)) + list(sp_lc(rng)) + list(sp_ls(rng)) for _ in range(4)]
            lcs = [c for c in lcs if c and 2 <= len(c) <= 8] or [["o", "l"]]
            lps = [M4._word_inner_logp(u, dd_a["bi_logp"], dd_a["default_logp"]) for u in lcs]
            mx = max(lps)
            t["u"] = list(rng.choices(lcs, weights=[math.exp(beta_inner * (lp - mx)) for lp in lps])[0])

    if not register:
        return M4.apply_edges_m4(run, lab, seed, set_frac=set_frac, apply_e3_lab=True)
    return apply_edges_m5(run, lab, seed, reg, q_reg=q_reg, q_l=q_l, s_spell=s_spell)


def apply_edges_m5(run, lab, seed, reg, q_reg, q_l, s_spell):
    """R154 E2 (C4 line-final m/g) and E3 (C9 label o-) unchanged; E1 replaced by the M5c register."""
    cal = L107.calib()
    rng = random.Random(seed + 7)
    run = [dict(t, u=list(t["u"])) for t in run]
    lines = L107._mg_lines(run)
    tot, hit = collections.Counter(), collections.Counter()
    for ix in lines:
        c = L107.cell(run[ix[0]]); tot[c] += 1; hit[c] += run[ix[-1]]["u"][-1] in ("m", "g")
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

    # E1 (M5c): FIT stem register at line start, l-depletion, then scaled any-word spelling rule
    c = R98.M.Corp(R98.recarve_tokens(run))
    words = list(c.words)
    rr = random.Random(seed + 29)
    regw = [tuple(R98.recarve_units(w)) for w in reg["words"]]
    if regw:
        for ix in R98.eligible(c):
            i0 = ix[0]
            x = words[i0]
            if rr.random() < q_reg or (x and x[0] == "l" and rr.random() < q_l):
                words[i0] = rr.choices(regw, weights=reg["wts"])[0]
    c2 = c.copy_with(words)
    sa = cal["spell_any"]
    sa_s = {"map": {k: {u: v * s_spell for u, v in a.items()} for k, a in sa["map"].items()},
            "res": {u: v * s_spell for u, v in sa["res"].items()}, "pfx": sa["pfx"]}
    c3 = R98.spell_any(c2, sa_s, seed + 11)
    for t, w in zip(run, c3.words):
        t["u"] = L107.unrecarve(w)

    lab = [dict(t, u=list(t["u"])) for t in lab]
    if lab:
        b = float(np.mean([M4.lib78.f_o(t["u"]) for t in lab]))
        q = max(0.0, (cal["lab_o"] - b) / (1 - b)) if b < 1 else 0.0
        for t in lab:
            if not M4.lib78.f_o(t["u"]) and rng.random() < q:
                t["u"] = ["o"] + t["u"][1:] if t["u"][0] == "qo" else ["o"] + t["u"]
    return [L107.set_w(t) for t in run], [L107.set_w(t) for t in lab]


# =============================================================================
# Main
# =============================================================================
GRID = [  # fixed 2^(5-2) fraction: factors lam, (theta,d), p_open, q_reg=lam*thd, s_spell=lam*p_open
    dict(lam_phrase=lam, theta=th, d=dd, p_open=po, q_reg=qr, s_spell=ss, p_colloc=0.08, q_l=0.5)
    for lam, (th, dd), po, qr, ss in [
        (1.0, (8, 0.5), 0.15, 0.40, 1.0), (1.0, (8, 0.5), 0.30, 0.40, 0.6),
        (1.0, (20, 0.6), 0.15, 0.25, 1.0), (1.0, (20, 0.6), 0.30, 0.25, 0.6),
        (1.2, (8, 0.5), 0.15, 0.25, 0.6), (1.2, (8, 0.5), 0.30, 0.25, 1.0),
        (1.2, (20, 0.6), 0.15, 0.40, 0.6), (1.2, (20, 0.6), 0.30, 0.40, 1.0),
    ]
]
GATE_CFG = dict(lam_phrase=1.2, p_colloc=0.08, theta=8.0, d=0.5, p_open=0.15, q_reg=0.25, q_l=0.5, s_spell=1.0)


def main():
    t0 = time.time()
    print("=== ROUND 157: M5 OPEN-STEM MEDIAL-AWARE BARCODE ===", flush=True)
    r119 = json.load(open(WT / "results119" / "r107v2_wave3_ac.json"))
    r150 = json.load(open(WT / "results150" / "eval_150.json"))
    c150 = json.load(open(WT / "results150" / "controls_150.json"))
    sd_half = r119["split_design"]["sd_half"]
    canon, _, _ = R119.build_equal_token_bifolium_split(seed=SEED)
    R119.install_split(canon)
    fr, fl = L107.half("fit")
    er, el = L107.half("eval")
    fit_bat = L107.battery(fr, fl)
    eval_bat = L107.battery(er, el)

    T5 = build_fit_m5_tables()
    n_params = T5[-1]
    print(f"  params={n_params}; medial class sizes={dict(T5[3]['class_sizes'])}; register={T5[5]['table']}", flush=True)

    # ---------------- gates (no EVAL generation) ----------------
    sanity = R119.eval_against_target(fit_bat, eval_bat, sd_half)
    g1 = bool(sanity["n_constraints_met"] >= 13 and sanity["D"] <= 1.2)
    ev_prose = r150.get("gate2_prose") or c150["gate2_prose"]
    ev_shuf = r150.get("gate2_shuf") or c150["gate2_shuf"]
    g2 = bool(not ev_prose["constraints_met"]["C10+"] and not ev_prose["viable_3sd"]
              and not ev_shuf["constraints_met"]["C10+"] and not ev_shuf["viable_3sd"])
    kw_gate = dict(R154_LOCK, **GATE_CFG)
    kw_gate.pop("set_frac")
    syn_c, _ = gen_m5(15701, "fit", T5, open_stem=True, register=True, use_r121_leaf_turn=True, **kw_gate)
    syn_u, _ = gen_m5(15702, "fit", T5, open_stem=True, register=True, use_r121_leaf_turn=False, **kw_gate)
    j_fit, j_eval = M4.type_jaccard(syn_c, fr), M4.type_jaccard(syn_c, er)
    g3 = bool(j_fit - j_eval <= 0.05)
    pc, nc = R150.eval_r121_leaf_turn(syn_c, n_perm=300, seed=1571), R150.eval_r121_leaf_turn(syn_u, n_perm=300, seed=1572)
    g3b = bool(pc["turn_whole"] > 1.05 and pc["turn_p"] <= 0.02 and abs(nc["turn_whole"] - 1.0) < 0.05)
    bag_r, bag_l = M4.gen_flat_fit_unigram_bag(15703, "fit")
    ev_bag = R119.eval_against_target(L107.battery(bag_r, bag_l), fit_bat, sd_half)
    bag_cb = R150.eval_r144_r145_r148(bag_r, seed=1573)
    g4 = bool(not ev_bag["viable_3sd"] and not ev_bag["constraints_met"]["R80/82"] and bag_cb["slot_balance"] < 0.50)
    g5 = bool(n_params <= 1500)
    gates = {"G1": g1, "G2": g2, "G3": g3, "G3b": g3b, "G4": g4, "G5": g5}
    print("  GATES:", gates, f"(sanity D={sanity['D']}, J excess={j_fit - j_eval:+.4f}, R121 pc={pc['turn_whole']:.3f} p={pc['turn_p']}, nc={nc['turn_whole']:.3f}, bag D={ev_bag['D']} sb={bag_cb['slot_balance']})", flush=True)
    ctrl = {"all_passed": all(gates.values()), "gates": gates, "n_fit_params": n_params,
            "medial_class_sizes": dict(T5[3]["class_sizes"]), "register": T5[5]["table"],
            "gate1_sanity": sanity, "gate2_prose": ev_prose, "gate2_shuf": ev_shuf,
            "gate3_memorization": {"j_fit": round(j_fit, 4), "j_eval": round(j_eval, 4), "excess": round(j_fit - j_eval, 4)},
            "gate3b_r121": {"pc": pc, "nc": nc},
            "gate4_flat_bag": {"eval": ev_bag, "cross_battery": bag_cb}}
    (OUT / "controls_157.json").write_text(json.dumps(ctrl, indent=1, default=str))
    if not ctrl["all_passed"]:
        raise SystemExit("Round 157 gates FAILED: refusing to evaluate on voynich_EVAL")
    print("=== ALL GATES PASS ===", flush=True)

    # ---------------- FIT-only calibration of M5c ----------------
    grid_log, best, best_d = [], None, 9e9
    for g in GRID:
        kw = dict(R154_LOCK, **g); kw.pop("set_frac")
        rr, ll = gen_m5(15799, "fit", T5, open_stem=True, register=True, **kw)
        ef = R119.eval_against_target(L107.battery(rr, ll), fit_bat, sd_half)
        row = dict(g, D_fit=ef["D"], n_c=ef["n_constraints_met"], ttr=ef["key_metrics"]["ttr"],
                   R_ls=ef["key_metrics"]["R_ls"], z_ttr=ef["z_scores"].get("ttr"), z_Rls=ef["z_scores"].get("R_ls"),
                   z_phi=ef["z_scores"].get("phi_ex"))
        grid_log.append(row)
        print("  FIT grid", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
        if ef["D"] < best_d:
            best_d, best = ef["D"], g
    print(f"  LOCKED: {best} D_fit={best_d:.4f}", flush=True)

    # ---------------- held-out EVAL ----------------
    base = dict(R154_LOCK)
    lock = dict(base, **best)
    arms_spec = [
        ("M5a_medial_order", dict(medial_order=True, open_stem=False, register=False,
                                  **{k: v for k, v in base.items()})),
        ("M5b_plus_open_stem", dict(medial_order=True, open_stem=True, register=False,
                                    **{k: v for k, v in base.items()}, theta=best["theta"], d=best["d"], p_open=best["p_open"])),
        ("M5c_plus_register", dict(medial_order=True, open_stem=True, register=True,
                                   **{k: v for k, v in lock.items() if k != "set_frac"})),
    ]
    for _, kw in arms_spec[:2]:
        kw["lam_phrase"] = best["lam_phrase"]
    tgt = eval_bat
    arms = {}
    for name, kw in arms_spec:
        ta = time.time()
        rows, accs, run0 = [], [], None
        for s in range(4):
            rr, ll = gen_m5(SEED + 7000 + s * 13, "eval", T5, **kw)
            run0 = run0 or rr
            rows.append(L107.battery(rr, ll))
            a = R119.herbal_currier_ab_separability(rr)
            if a is not None:
                accs.append(a)
        mv = L107.mean_vec(rows)
        ev = R119.eval_against_target(mv, tgt, sd_half)
        ev["per_seed_D"] = [R119.eval_against_target(r, tgt, sd_half)["D"] for r in rows]
        ev["mean_herbal_ab_acc"] = float(np.mean(accs)) if accs else None
        ev["cross_battery"] = R150.eval_r144_r145_r148(run0, seed=1575)
        ev["jaccard"] = {"j_fit": round(M4.type_jaccard(run0, fr), 4), "j_eval": round(M4.type_jaccard(run0, er), 4)}
        z = ev["z_scores"]
        ev["blockers"] = {"B1": bool(ev["cross_battery"]["slot_balance"] >= 0.65 and ev["constraints_met"]["C10+"]),
                          "B2": bool(abs(z["ttr"]) <= 3), "B3": bool(abs(z["R_ls"]) <= 3 and abs(z["phi_ex"]) <= 3)}
        arms[name] = ev
        print(f"  [{name}] D={ev['D']:.4f} ({ev['n_constraints_met']}/14, {ev['n_metrics_met']}/26) ttr={ev['key_metrics']['ttr']} "
              f"z_ttr={z['ttr']:+.2f} z_Rls={z['R_ls']:+.2f} z_phi={z['phi_ex']:+.2f} slot_bal={ev['cross_battery']['slot_balance']} "
              f"C10+={ev['constraints_met']['C10+']} blockers={ev['blockers']} ({time.time()-ta:.0f}s)", flush=True)

    kwc = arms_spec[-1][1]
    mf, _ = gen_m5(SEED + 7900, "fit", T5, **kwc)
    me, _ = gen_m5(SEED + 7901, "eval", T5, **kwc)
    order = []
    for t in L107.voynich():
        if t["pg"] not in order:
            order.append(t["pg"])
    byp = collections.defaultdict(list)
    for t in mf + me:
        byp[t["pg"]].append(t)
    full = R150.eval_r121_leaf_turn([t for p in order for t in byp[p]], n_perm=500, seed=1577)
    m5c = arms["M5c_plus_register"]
    z = m5c["z_scores"]
    nb = sum(m5c["blockers"].values())
    no_regress = bool(full["turn_whole"] > 1.05 and full["turn_p"] <= 0.02 and full["facing_p"] > 0.05
                      and (m5c["mean_herbal_ab_acc"] or 0) >= 0.99)
    if m5c["D"] < 4.0 and nb == 3:
        verdict = "STRONG_BREAKTHROUGH"
    elif m5c["D"] < M4C_D and nb >= 2 and no_regress:
        verdict = "PARTIAL_IMPROVEMENT"
    else:
        verdict = "NULL_NO_IMPROVEMENT"
    print(f"=== ROUND 157 VERDICT: {verdict} (M5c D={m5c['D']:.4f}, blockers {nb}/3, R121 turn={full['turn_whole']} p={full['turn_p']} facing_p={full['facing_p']}, herbal A/B={m5c['mean_herbal_ab_acc']}) ===", flush=True)
    out = {"round": "157_m5_open_stem_barcode", "verdict": verdict, "n_fit_params": n_params,
           "fit_grid_log": grid_log, "locked": best, "D_fit": best_d, "arms": arms, "m5c_full_r121": full,
           "no_regress": no_regress, "m4c_reference_D": M4C_D, "elapsed_sec": round(time.time() - t0, 1)}
    (OUT / "eval_157.json").write_text(json.dumps(out, indent=1, default=str))
    print(f"saved results157 in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
