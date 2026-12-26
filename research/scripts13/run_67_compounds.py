#!/usr/bin/env python3
"""#67 compounds.  Usage: run_67_compounds.py [n_seeds] [n_proc] -> results13/compounds67.json"""
import sys, time, multiprocessing as mp
import numpy as np
from hybrid.common import L, CORPORA, LANGS, save, summ, N_SEEDS
from hybrid import compounds as K, controls as C

RATES = (0.0, 0.01, 0.02, 0.05, 0.10)
_T = {}


def _custom(args):
    name, kind, seed = args
    fn = K.null_long_shuffle if kind == "long_shuffle" else K.null_markov
    return fn(_T[name], seed)


def run_one(name, tokens, pool, n_seeds, light=False):
    """Real statistics + four nulls for one corpus."""
    _T[name] = tokens
    real = K.stats_own(tokens)
    out = {"real": real, "n_tokens": len(tokens),
           "n_pairs": int(L.pair_mask(tokens, 1, "line").sum())}
    # literal brief null: lib10 glyph_within_word (every token shuffled, vocabulary rebuilt)
    out["null_glyph_all"] = L.null_dist(K.stats_nobigram, tokens, "glyph_within_word", n_seeds, pool=pool)
    for kind in ("long_shuffle", "markov"):
        rows = pool.map(_custom, [(name, kind, 6700 + s) for s in range(n_seeds)])
        out["null_" + kind] = {k: summ(real[k], [r[k] for r in rows]) for k in rows[0]}
    if not light:
        for kind in ("within_line", "within_page"):
            nd = L.null_dist(K.stats_own, tokens, kind, n_seeds, pool=pool)
            out["null_" + kind] = {k: v for k, v in nd.items() if "bigram" in k}
    return out


def recall(tokens, mp_=2, lm=4):
    """Share of truly merged tokens that the split test flags."""
    cnt, vocab = K.tables(tokens)
    m = [t for t in tokens if t.get("merged")]
    if not m:
        return None
    hit = sum(K.can_split(tuple(t["u"]), vocab, mp_) and len(t["u"]) >= lm for t in m)
    return {"n_merged": len(m), "recall": hit / len(m),
            "eligible": float(np.mean([len(t["u"]) >= max(lm, 2 * mp_) for t in m]))}


def main():
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else N_SEEDS
    n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    t0 = time.time()
    corp = {c: L.load_corpus(c) for c in CORPORA}
    ctrl = {}
    for c in LANGS:
        for r in RATES[1:]:
            ctrl[f"{c}|merge{r}"] = C.merge_adjacent(corp[c], r, seed=67)
    # sensitivity on the target itself: merges injected into the Voynich text
    for r in RATES[1:]:
        ctrl[f"voynich_running|merge{r}"] = C.merge_adjacent(corp["voynich_running"], r, seed=67)
    _T.update(corp); _T.update(ctrl)
    res = {"n_seeds": n_seeds, "corpora": {}, "merge_controls": {}}
    with mp.get_context("fork").Pool(n_proc) as pool:
        for c, t in corp.items():
            res["corpora"][c] = run_one(c, t, pool, n_seeds)
            print(c, round(time.time() - t0), flush=True)
        for c, t in ctrl.items():
            r = run_one(c, t, pool, n_seeds, light=True)
            r["recall_m2"] = recall(t, 2, 4); r["recall_m3"] = recall(t, 3, 6)
            res["merge_controls"][c] = r
            print(c, round(time.time() - t0), flush=True)
    # examples (strings only, no meanings)
    cnt, vocab = K.tables(corp["voynich_running"])
    pairs = K.adjacent_pairs(corp["voynich_running"])
    ex = []
    for u, c in sorted(cnt.items(), key=lambda kv: -kv[1]):
        if len(u) >= 6:
            s = [x for x in K.two_splits(u, vocab, 3) if x in pairs]
            if s:
                ex.append({"type": "".join(u), "count": c, "split": ["".join(s[0][0]), "".join(s[0][1])],
                           "part_counts": [cnt[s[0][0]], cnt[s[0][1]]]})
    res["voynich_examples_bigram_m3"] = ex[:40]
    save("compounds67.json", res)
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
