#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 34, P6 (EXPLORATORY, added 2026-11-21 on Owner's question, not part of the
verdict rule): a weekday-marker check.  If qo marked a Jupiter / Thursday entry, there
should be a small set of mutually exclusive word-initial markers, each opening about one
entry in seven, rarely two in one line/entry, cycling in a 7-step order.

Candidate initials (Voynich, sim, Timm): qo o ch sh d y s e.  Language controls: the
letters at the same word-initial frequency ranks.
Per line (and per paragraph) the "first marker" is the initial of the first word that
starts with a candidate.
  shares   share of lines whose first marker is each candidate (1/7 = 0.143 expected
           under a 7-marker week)
  E        exclusivity: sum over lines of C(k, 2), k = number of distinct candidates that
           open words in the line; lower than a within-page word shuffle = exclusive
  T        MI between consecutive first markers within section vs a within-section
           order shuffle (upper tail)
  peak7    agreement at 7 minus the mean at 6 and 8, vs the block shuffle (the
           period-7 test that smooth drift cannot pass; added after the Timm fake
           passed lag7 through drift, 2026-11-21)
  lag7     agreement P(M_l = M_{l+k}) for k = 1..14; z at k = 7 vs the within-section
           shuffle and vs a 3-line block shuffle (keeps short-range drift); max-statistic
           correction over k = 2..14 (shuffle) and k = 6..14 (block)
Controls: sim with seven planted weekday initials (must detect E, T and lag 7), the
round's sim without weekday markers, Bede, Italian (must not), Timm.
Writes results34/p6_weekday.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, pathlib, collections, multiprocessing as mp
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common34 as C  # noqa: E402
from importlib import import_module  # noqa: E402
P5 = import_module("342_p5_moon")
L = C.L
NP = C.N_PERM
CAND_V = ["qo", "o", "ch", "sh", "d", "y", "s", "e"]
KS = np.arange(1, 15)


def candidates(name, tokens):
    if name in ("voynich", "timm") or name.startswith("sim"):
        return CAND_V
    vi, ci = C.ranked_initials(C.voynich()), C.ranked_initials(tokens)
    return [ci[vi.index(g)] for g in CAND_V]


def unit_ids(tokens, level):
    if level == "line":
        return C.ids(tokens, "ln")
    return np.cumsum([1 if (t["pi"] or i == 0) else 0 for i, t in enumerate(tokens)]) - 1


def first_markers(tokens, cand, level):
    uid = unit_ids(tokens, level)
    ci = {g: k for k, g in enumerate(cand)}
    first, sec = {}, {}
    for i, t in enumerate(tokens):
        u = uid[i]
        sec.setdefault(u, t["se"] or "_")
        if u not in first and t["u"] and t["u"][0] in ci:
            first[u] = ci[t["u"][0]]
    us = sorted(first)
    return np.array([first[u] for u in us]), C.encode([sec[u] for u in us])


def excl_stat(code, uid):
    """sum over units of C(k,2), k = distinct candidate initials in the unit"""
    m = code >= 0
    pairs = set(zip(uid[m].tolist(), code[m].tolist()))
    k = collections.Counter(u for u, _ in pairs)
    return float(sum(v * (v - 1) / 2 for v in k.values()))


def run(args):
    name, cell, level, seed = args
    toks = C.split_cells(CORP[name], C.IS_LANG.get(name, False))[cell]
    cand = candidates(name, CORP[name])
    rng = np.random.default_rng(seed)
    ci = {g: k for k, g in enumerate(cand)}
    code = np.array([ci.get(t["u"][0], -1) if t["u"] else -1 for t in toks])
    uid = unit_ids(toks, level)
    pg = C.ids(toks, "pg")
    # E (word shuffle within page; units keep their sizes)
    e_real = excl_stat(code, uid)
    e_null = np.array([excl_stat(code[C.within_perm(pg, rng)], uid) for _ in range(NP)])
    # first-marker sequence
    M, S = first_markers(toks, cand, level)
    o = np.argsort(S, kind="stable")
    M, S = M[o], S[o]
    ok1 = S[1:] == S[:-1]

    def tstat(mm):
        return C.mi(mm[:-1][ok1], mm[1:][ok1])

    def agree(mm):
        out = np.full(len(KS), np.nan)
        for j, k in enumerate(KS):
            okk = S[k:] == S[:-k]
            if okk.sum() > 10:
                out[j] = float((mm[k:] == mm[:-k])[okk].mean())
        return out
    t_real, a_real = tstat(M), agree(M)
    t_null, a_null, a_blk = np.empty(NP), np.empty((NP, len(KS))), np.empty((NP, len(KS)))
    for k in range(NP):
        mp_ = M[C.within_perm(S, rng)]
        t_null[k], a_null[k] = tstat(mp_), agree(mp_)
        a_blk[k] = agree(M[P5.block_perm(S, rng)])
    za, pa, pca = P5.corrected(a_real, a_null, list(range(1, len(KS))))
    zb, pb, pcb = P5.corrected(a_real, a_blk, [i for i, k in enumerate(KS) if k >= 6])
    sh = collections.Counter(M.tolist())
    i7 = int(np.flatnonzero(KS == 7)[0])
    # period-7 peak: agreement at 7 minus the mean at 6 and 8 (drift raises all three)
    pk = lambda a: a[..., i7] - (a[..., i7 - 1] + a[..., i7 + 1]) / 2  # noqa: E731
    pk_real, pk_null = float(pk(a_real)), pk(a_blk)
    return (name, cell, level), {
        "candidates": cand, "n_units": int(uid.max() + 1), "n_marked_units": int(len(M)),
        "shares": {cand[k]: sh.get(k, 0) / len(M) for k in range(len(cand))},
        "E": e_real, "E_null_mean": float(e_null.mean()), "E_ratio": e_real / float(e_null.mean()),
        "E_z": float((e_real - e_null.mean()) / e_null.std(ddof=1)),
        "E_p_exclusive": float(((e_null <= e_real).sum() + 1) / (NP + 1)),
        "mean_distinct_per_unit": float(len(set(zip(uid[code >= 0].tolist(), code[code >= 0].tolist())))
                                        / (uid.max() + 1)),
        "T_mi": t_real, "T_null_mean": float(t_null.mean()),
        "T_z": float((t_real - t_null.mean()) / t_null.std(ddof=1)),
        "T_p": float(((t_null >= t_real).sum() + 1) / (NP + 1)),
        "agree": a_real.tolist(), "agree_z_shuffle": za.tolist(), "agree_pc_shuffle": pca.tolist(),
        "agree_z_block3": zb.tolist(), "agree_pc_block3": pcb.tolist(),
        "lag7_z_shuffle": float(za[i7]), "lag7_pc_shuffle": float(pca[i7]),
        "lag7_z_block3": float(zb[i7]), "lag7_pc_block3": float(pcb[i7]),
        "peak7": pk_real, "peak7_z_block3": float((pk_real - pk_null.mean()) / pk_null.std(ddof=1)),
        "peak7_p_block3": float(((pk_null >= pk_real).sum() + 1) / (NP + 1))}


CORP = None


def init():
    global CORP
    v = C.voynich()
    CORP = {"voynich": v, "sim_week": C.sim_log(v, week=True), "sim": C.sim_log(v),
            "timm": C.timm_tokens(v, C.SEED),
            "bede": L.load_corpus("latin_bede", version=C.VERSION),
            "italian": L.load_corpus("italian_prose", version=C.VERSION)}
    C.IS_LANG.update({"sim_week": False})


def main():
    init()
    names = ["sim_week", "sim", "bede", "italian", "timm", "voynich"]
    jobs, s = [], 345000
    for n in names:
        for cell in ("A", "B", "all"):
            for level in ("line", "paragraph"):
                s += 1
                jobs.append((n, cell, level, s))
    with mp.Pool(14, initializer=init) as pool:
        res = pool.map(run, jobs)
    out = {"lags": KS.tolist(), "n_perm": NP, "cells": {},
           "context_qo_word_share_voynich": sum(1 for t in CORP["voynich"] if t["u"][0] == "qo") / len(CORP["voynich"])}
    for (n, cell, level), v in res:
        out["cells"].setdefault(n, {}).setdefault(cell, {})[level] = v
    C.dump(out, "p6_weekday.json")
    for n in names:
        for cell in ("A", "B", "all"):
            for level in ("line", "paragraph"):
                v = out["cells"][n][cell][level]
                top = sorted(v["shares"].items(), key=lambda x: -x[1])[:4]
                print(f"{n:9s} {cell:3s} {level:9s} E ratio {v['E_ratio']:.3f} p {v['E_p_exclusive']:.3f} | "
                      f"T mi {v['T_mi']:.4f}/{v['T_null_mean']:.4f} p {v['T_p']:.3f} | lag7 z {v['lag7_z_shuffle']:+.1f} "
                      f"pc {v['lag7_pc_shuffle']:.3f} blk z {v['lag7_z_block3']:+.1f} pc {v['lag7_pc_block3']:.3f} | pk7 z {v['peak7_z_block3']:+.1f} p {v['peak7_p_block3']:.3f} | "
                      + " ".join(f"{g}:{x:.2f}" for g, x in top))
    print("qo share", out["context_qo_word_share_voynich"])


if __name__ == "__main__":
    main()
