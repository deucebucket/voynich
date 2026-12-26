#!/usr/bin/env python3
"""Round 12, step 2: the Voynich numbers.

  a. statistic suite with own-shuffle nulls (lib10.null_dist, 30 seeds, three kinds)
  b. hypothesis A on Voynich itself: own random respacing and shifted spaces (30 seeds)
  c. uncertain spaces: MI, transition classifier, joined forms, collocations split/joined
Output: results12/voynich.json
"""
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from spacing import common as C, stats as S, tokens_ops as O, transforms as T, uncertain as U  # noqa: E402
from spacing.criteria import N_SEEDS  # noqa: E402

L = C.L


def respace_job(args):
    corpus, kind, seed = args
    toks = C.voynich() if corpus == C.VOY else L.load_corpus(corpus)
    fn = {"random": T.a_random, "shift+1": T.a_shift(1), "shift-1": T.a_shift(-1),
          "jitter20": T.a_jitter(0.2), "jitter50": T.a_jitter(0.5)}[kind]
    return corpus, kind, seed, S.light(O.respace(toks, fn, seed))


def main():
    voy = C.voynich()
    out = {"n_tokens": len(voy)}
    with mp.Pool(C.N_WORKERS) as pool:
        # a. suite + nulls
        out["suite"] = S.suite(voy, perms=N_SEEDS, seed=0)
        out["wl_dist"] = S.length_distribution(voy)
        out["nulls"] = {k: L.null_dist(S.suite_no_null, voy, k, n_seeds=N_SEEDS, pool=pool)
                        for k in ("within_page", "within_line", "glyph_within_word")}
        joined = L.merge_uncertain_spaces(voy)
        out["suite_joined"] = S.suite(joined, perms=N_SEEDS, seed=0)
        out["n_tokens_joined"] = len(joined)
        out["nulls_joined"] = {k: L.null_dist(S.suite_no_null, joined, k, n_seeds=N_SEEDS, pool=pool)
                               for k in ("within_page", "glyph_within_word")}
        # b. own respacing, Voynich and the four matched controls
        jobs = [(c, k, s) for c in [C.VOY] + C.LANGS
                for k in ("random", "shift+1", "shift-1", "jitter20", "jitter50")
                for s in (range(N_SEEDS) if k in ("random", "jitter20", "jitter50") else [0])]
        resp = {}
        for corpus, kind, seed, st in pool.imap_unordered(respace_job, jobs):
            d = resp.setdefault(corpus, {}).setdefault(kind, {})
            for k, v in st.items():
                d.setdefault(k, []).append(v)
        out["respace"] = resp
        out["respace_real"] = {c: S.light(C.voynich() if c == C.VOY else L.load_corpus(c))
                               for c in [C.VOY] + C.LANGS}
        # c. uncertain spaces
        unc = {"matched_mi": U.matched_mi(voy, N_SEEDS),
               "classifier": U.transition_classifier(voy),
               "joined_attested": U.joined_attested(voy),
               "joined_attested_null": L.null_dist(U.joined_stat, voy, "within_line",
                                                   n_seeds=N_SEEDS, pool=pool),
               "collocations_split": U.top_collocations(voy, N_SEEDS),
               "collocations_joined": U.top_collocations(joined, N_SEEDS)}
        allv = L.load_corpus("voynich_all")
        unc["voynich_all"] = {"n_tokens": len(allv),
                              "n_uncertain": sum(t.get("sa") == "uncertain" for t in allv),
                              "matched_mi": U.matched_mi(allv, N_SEEDS),
                              "classifier": U.transition_classifier(allv),
                              "joined_attested": U.joined_attested(allv)}
        out["uncertain"] = unc
    C.save("voynich.json", out)
    print("done")


if __name__ == "__main__":
    main()
