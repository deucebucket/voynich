#!/usr/bin/env python3
"""Retest: do similar words cluster locally, as a copy-and-modify process predicts?

Published claim (Timm 2014, arXiv:1407.6639; Timm & Schinner 2020, Cryptologia 44(1)):
the text was made by copying earlier words from the same page and changing them, so a
word's one-glyph-different relatives are found close before it, and the effect decays
with distance.  Their evidence is counts on the Voynich text and a generator whose
output looks similar; it has no own-shuffle null by distance and no language control
run through the same code.

Statistics, for distance d = 1..20 words back on the same page:
    sim_d   share of pairs (i-d, i) whose unit sequences are exactly one edit apart
    same_d  share of pairs that are the identical word
and the window forms sim_w20 / same_w20: share of tokens with at least one such
partner among the previous 20 tokens of the page.

Nulls (30 seeds each): global (kills page clustering and locality), within_page (keeps
each page's word bag: what is left is locality INSIDE the page), within_line (keeps the
line's bag: what is left is order inside the line).

Controls
  * language controls on the Voynich skeleton (expected: no positive excess);
  * Timm & Schinner's own published generator output (mechanism present by design);
  * Naibbe ciphertext (a cipher of Latin: mechanism absent by design);
  * POSITIVE CONTROL: a copy-and-mutate process of known rate q is planted in globally
    shuffled Latin; q = 0 must sit in the null and the excess must rise with q.

Output: results_local_similarity.json next to this file.
"""
import json
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import retest_common as C  # noqa: E402

L = C.L
DMAX = 20
KINDS = ["global", "within_page", "within_line"]
_NB_CACHE = {}


def neighbor_codes(types):
    """types: list of unit tuples (index = type id).  Returns a sorted int64 array of
    codes a*T+b for every ordered pair (a, b) of types exactly one edit apart."""
    T = len(types)
    sub, dele = {}, {}
    full = {u: i for i, u in enumerate(types)}
    for i, u in enumerate(types):
        for k in range(len(u)):
            red = u[:k] + u[k + 1:]
            sub.setdefault((k, red), []).append(i)      # same length, differ at position k
            dele.setdefault(red, set()).add(i)           # u minus one unit
    codes = set()
    for ids in sub.values():
        if len(ids) > 1:
            for a in ids:
                for b in ids:
                    if a != b:
                        codes.add(a * T + b)
    for red, longer in dele.items():
        b = full.get(red)
        if b is not None:
            for a in longer:
                if a != b:
                    codes.add(a * T + b)
                    codes.add(b * T + a)
    return np.array(sorted(codes), dtype=np.int64)


def _prep(tokens):
    """Type ids and neighbour codes depend only on the word bag, so cache per bag."""
    idx = {}
    ids = np.array([idx.setdefault(tuple(t["u"]), len(idx)) for t in tokens], dtype=np.int64)
    key = (len(idx), hash(frozenset(idx)))
    if key not in _NB_CACHE:
        types = [None] * len(idx)
        for u, i in idx.items():
            types[i] = u
        # canonical ids so that the cached codes are valid for any ordering of the bag
        canon = {u: i for i, u in enumerate(sorted(idx))}
        _NB_CACHE[key] = (canon, neighbor_codes(sorted(idx)))
    canon, codes = _NB_CACHE[key]
    remap = np.empty(len(idx), dtype=np.int64)
    for u, i in idx.items():
        remap[i] = canon[u]
    return remap[ids], len(idx), codes


def similarity_stats(tokens):
    ids, T, codes = _prep(tokens)
    pg = L._run_ids(tokens, "pg")
    n = len(tokens)
    out = {}
    any_sim = np.zeros(n, dtype=bool)
    any_same = np.zeros(n, dtype=bool)
    for d in range(1, DMAX + 1):
        m = pg[d:] == pg[:-d]
        a, b = ids[:-d], ids[d:]
        sim = np.isin(a * T + b, codes, assume_unique=False) & m
        same = (a == b) & m
        tot = max(int(m.sum()), 1)
        out[f"sim_d{d:02d}"] = float(sim.sum() / tot)
        out[f"same_d{d:02d}"] = float(same.sum() / tot)
        any_sim[d:] |= sim
        any_same[d:] |= same
    out["sim_w20"] = float(any_sim.mean())
    out["same_w20"] = float(any_same.mean())
    return out


def plant_copy_mutate(tokens, q, seed, window=DMAX):
    """Globally shuffle, then with probability q replace token i by a one-unit mutation
    (substitute / delete / insert, equal odds) of a token drawn from the previous
    `window` tokens of the same page."""
    base = L.shuffle_tokens(tokens, "global", seed)
    rng = random.Random(seed + 1)
    alphabet = sorted({u for t in base for u in t["u"]})
    out = [dict(t) for t in base]
    start = 0
    for i, t in enumerate(out):
        if i and out[i]["pg"] != out[i - 1]["pg"]:
            start = i
        lo = max(start, i - window)
        if i > lo and rng.random() < q:
            src = list(out[rng.randrange(lo, i)]["u"])
            op = rng.randrange(3)
            if op == 0 or len(src) == 1:
                k = rng.randrange(len(src))
                src[k] = rng.choice([a for a in alphabet if a != src[k]])
            elif op == 1:
                del src[rng.randrange(len(src))]
            else:
                src.insert(rng.randrange(len(src) + 1), rng.choice(alphabet))
            t["u"], t["w"] = src, "".join(src)
    return out


def pick(res, keys):
    return {kind: {k: {kk: (C.r4(vv) if kk != "n_seeds" else vv) for kk, vv in d[k].items()} for k in keys}
            for kind, d in res.items()}


def profile(res, kind, stem):
    """Excess over the null by distance, as (diff, z) lists for d = 1..DMAX."""
    return {"diff": [round(res[kind][f"{stem}_d{d:02d}"]["diff"], 5) for d in range(1, DMAX + 1)],
            "z": [C.r4(res[kind][f"{stem}_d{d:02d}"]["z"]) for d in range(1, DMAX + 1)],
            "real": [round(res[kind][f"{stem}_d{d:02d}"]["real"], 5) for d in range(1, DMAX + 1)]}


def main():
    pool = C.make_pool()
    out = {"meta": {"n_seeds": C.N_SEEDS, "seed0": C.SEED0, "dmax": DMAX, "nulls": KINDS,
                    "one_edit": "one substitution, insertion or deletion of a glyph unit (lib10.one_edit definition)",
                    "pairs": "same page; brk gaps are not excluded for d>1 windows"}}
    # the hashed neighbour finder must agree with lib10.one_edit
    voy = L.load_corpus("voynich_running")
    ids, T, codes = _prep(voy)
    m = L.pair_mask(voy, 1, "page")
    fast = float((np.isin(ids[:-1] * T + ids[1:], codes) & m).sum() / m.sum())
    slow = L.one_edit_adjacent_rate(voy, "page")
    assert abs(fast - slow) < 1e-12, (fast, slow)
    out["meta"]["check_vs_lib10_one_edit_adjacent_rate"] = [fast, slow]

    corpora = C.standard_corpora()
    out["corpora"] = {}
    heads = ["sim_w20", "same_w20", "sim_d01", "same_d01"]
    for name, toks in corpora.items():
        res = C.against_nulls(similarity_stats, toks, KINDS, pool)
        out["corpora"][name] = {
            "n_tokens": len(toks), "headline": pick(res, heads),
            "sim_profile_vs_within_page": profile(res, "within_page", "sim"),
            "same_profile_vs_within_page": profile(res, "within_page", "same"),
            "sim_profile_vs_global": profile(res, "global", "sim"),
        }
        w, g = res["within_page"]["sim_w20"], res["global"]["sim_w20"]
        d1 = res["within_page"]["sim_d01"]
        print(f"{name:32s} sim_w20={w['real']:.4f} page-null {w['null_mean']:.4f} z={w['z']:+.1f} | global-null "
              f"{g['null_mean']:.4f} z={g['z']:+.1f} | sim_d1 {d1['real']:.4f} vs {d1['null_mean']:.4f} z={d1['z']:+.1f}",
              flush=True)

    out["positive_control"] = {}
    base = L.load_corpus("latin_caesar")
    rows = []
    for q in (0.0, 0.01, 0.03, 0.1, 0.3):
        planted = plant_copy_mutate(base, q, seed=4242)
        res = C.against_nulls(similarity_stats, planted, ["within_page"], pool)["within_page"]
        rows.append({"planted_q": q, "sim_w20": C.r4(res["sim_w20"]["real"]),
                     "null_mean": C.r4(res["sim_w20"]["null_mean"]), "null_sd": C.r4(res["sim_w20"]["null_sd"]),
                     "z": C.r4(res["sim_w20"]["z"]), "diff": C.r4(res["sim_w20"]["diff"])})
        print(f"positive control q={q}: sim_w20={res['sim_w20']['real']:.4f} null {res['sim_w20']['null_mean']:.4f} "
              f"z={res['sim_w20']['z']:+.1f}", flush=True)
    out["positive_control"]["latin_caesar_shuffled_plus_copy_mutate"] = rows
    ok = abs(rows[0]["z"]) < 4 and rows[1]["z"] > 4 and all(rows[i]["diff"] < rows[i + 1]["diff"] for i in range(4))
    out["positive_control"]["passed"] = bool(ok)
    out["positive_control"]["criterion"] = "q=0 gives |z|<4, q=0.01 gives z>4, excess rises with q"
    pool.close()
    (HERE / "results_local_similarity.json").write_text(json.dumps(out, indent=1))
    print("positive control passed:", ok)


if __name__ == "__main__":
    main()
