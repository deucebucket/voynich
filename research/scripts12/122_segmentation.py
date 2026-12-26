#!/usr/bin/env python3
"""Round 12, step 3: hypothesis A by unsupervised segmentation of de-spaced text.

  1. validation: boundary F1 of both segmenters on the four de-spaced language corpora
     (3 sampler seeds), against a 30-seed random-respacing chance band
  2. positive controls: the same segmentation scored against RESPACED written spaces
     (random, shift, jitter, merge, split, syllable, merge_short), with shift profiles
  3. Voynich: F1 against written spaces, shift profile, recall on certain and uncertain
     spaces, F1 against the uncertain-joined reading, and own-shuffle nulls
     (lib10.null_dist, 30 seeds, within_line and glyph_within_word)
Output: results12/segmentation.json
"""
import multiprocessing as mp
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from spacing import common as C, segmenter as G, tokens_ops as O, transforms as T  # noqa: E402
from spacing.criteria import N_SEEDS  # noqa: E402

L = C.L
SAMPLER_SEEDS = 3
SHIFTS = (-2, -1, 0, 1, 2)


def load(name):
    return C.voynich() if name == C.VOY else L.load_corpus(name)


def dp_job(args):
    name, seed, kw = args
    units, gold, idxs = G.utterances(load(name))
    return name, seed, tuple(sorted(kw.items())), [sorted(b) for b in G.run_dp(units, seed, name, **kw)]


def seg_f_stat(tokens):
    """stat_fn for lib10.null_dist: segment the (shuffled) corpus, score against its spaces."""
    units, gold, idxs = G.utterances(tokens)
    p = G.run_dp(units, 0, "null", **G.DP_DEFAULT)
    s = G.score(p, gold)
    b = G.score(G.run_branching(units), gold)
    return {"dp_f": s["f"], "dp_p": s["p"], "dp_r": s["r"], "be_f": b["f"]}


def respaced_gold(tokens, fn, seed):
    """Gold boundary sets of the same glyph stream under a different spacing."""
    units, gold, _ = G.utterances(O.respace(tokens, fn, seed))
    return gold


def profile(pred, gold):
    return {str(k): G.score(pred, gold, k)["f"] for k in SHIFTS}


def main():
    names = [C.VOY] + C.LANGS
    alt = dict(iters=G.DP_DEFAULT['iters'], alpha=20.0, p_stop=0.2)
    jobs = [(n, s, G.DP_DEFAULT) for n in names for s in range(SAMPLER_SEEDS)]
    jobs += [(n, 0, alt) for n in names]
    out = {"dp_default": G.DP_DEFAULT, "dp_alt": alt, "corpora": {}}
    with mp.Pool(C.N_WORKERS) as pool:
        preds = {}
        for name, seed, kw, p in pool.imap_unordered(dp_job, jobs):
            preds[(name, seed, kw)] = [set(b) for b in p]
            print("dp", name, seed, flush=True)
        dkey, akey = tuple(sorted(G.DP_DEFAULT.items())), tuple(sorted(alt.items()))
        respacers = {"random": T.a_random, "shift+1": T.a_shift(1), "shift-1": T.a_shift(-1),
                     "jitter50": T.a_jitter(0.5), "merge30": T.a_merge(0.3),
                     "split30": T.a_split(0.3), "syllable": T.a_syllable,
                     "merge_short": T.a_merge_short(2)}
        for name in names:
            toks = load(name)
            units, gold, idxs = G.utterances(toks)
            be = G.run_branching(units)
            dps = [preds[(name, s, dkey)] for s in range(SAMPLER_SEEDS)]
            r = {"n_utterances": len(units), "n_gold": sum(len(g) for g in gold),
                 "dp": [G.score(p, gold) for p in dps],
                 "dp_token_f": [G.token_f(p, gold) for p in dps],
                 "dp_alt": G.score(preds[(name, 0, akey)], gold),
                 "branching": G.score(be, gold),
                 "dp_shift_profile": profile(dps[0], gold),
                 "branching_shift_profile": profile(be, gold),
                 "dp_mean_pred_len": sum(len(u) for u in units) /
                 (sum(len(p) for p in dps[0]) + len(units))}
            # chance band: the same prediction against randomly respaced written spaces
            ch_dp, ch_be = [], []
            for s in range(N_SEEDS):
                g2 = respaced_gold(toks, T.a_random, 900 + s)
                ch_dp.append(G.score(dps[0], g2)["f"])
                ch_be.append(G.score(be, g2)["f"])
            r["chance_dp_f"], r["chance_branching_f"] = ch_dp, ch_be
            # positive controls: written spaces replaced by a respacing of the same stream
            r["respaced"] = {}
            for rn, fn in respacers.items():
                if name == C.VOY and rn in ("syllable",):
                    continue
                g2 = respaced_gold(toks, fn, 77)
                r["respaced"][rn] = {"dp": G.score(dps[0], g2), "branching": G.score(be, g2),
                                     "dp_shift_profile": profile(dps[0], g2),
                                     "branching_shift_profile": profile(be, g2)}
            if name == C.VOY:
                flag = lambda t: t.get("sa") or "none"  # noqa: E731
                r["recall_by_certainty_dp"] = [G.recall_by_flag(p, toks, idxs, flag) for p in dps]
                r["recall_by_certainty_branching"] = G.recall_by_flag(be, toks, idxs, flag)
                joined = L.merge_uncertain_spaces(toks)
                ju, jg, _ = G.utterances(joined)
                same = [a == b for a, b in zip(ju, units)]
                r["joined_stream_identical"] = all(same) and len(ju) == len(units)
                if r["joined_stream_identical"]:
                    r["dp_vs_joined"] = [G.score(p, jg) for p in dps]
                    r["branching_vs_joined"] = G.score(be, jg)
                # false-positive rate: cuts placed where no space is written
                n_sites = sum(len(u) - 1 for u in units)
                r["n_interior_sites"] = n_sites
            out["corpora"][name] = r
            print("scored", name, flush=True)
        voy = load(C.VOY)
        out["voynich_nulls"] = {k: L.null_dist(seg_f_stat, voy, k, n_seeds=N_SEEDS, pool=pool)
                                for k in ("within_line", "glyph_within_word")}
    C.save("segmentation.json", out)
    print("done")


if __name__ == "__main__":
    main()
