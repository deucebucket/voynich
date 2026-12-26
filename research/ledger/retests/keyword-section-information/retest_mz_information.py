#!/usr/bin/env python3
"""Retest: Montemurro & Zanette's word-over-sections information.

Published claim (Montemurro & Zanette 2013, PLoS ONE 8(6) e66344): words in the Voynich
text are distributed unevenly over its parts, the information this carries (bits per
word, relative to a shuffled text) is in the range of real languages, and this is
"presence of a genuine linguistic structure".

Their null is the text's own global shuffle, which is sound.  What the paper never ran
is a POSITIVE CONTROL FOR THE INFERENCE: a meaningless text whose vocabulary drifts.
If such a text scores like a language, the statistic cannot support "linguistic".
The statistic also ignores word order completely, so it cannot tell topics from scribe
or dialect blocks (Currier A / B), which the paper did not separate.

Statistic: I(P) = MI(word ; part) for the text cut into P equal parts, plug-in, minus
the mean of the same quantity over global shuffles (the estimator bias cancels).
Reported in bits per word for P = 4 .. 128, with the shuffle sd and z (30 seeds).

Corpora, all cut to the same token count (the statistic depends on length):
  * Voynich running text; Currier A only; Currier B only;
  * four language controls in their natural order;
  * Timm & Schinner's published generator output (meaningless by construction);
  * Naibbe ciphertext of Pliny (meaning present, under a homophonic verbose cipher);
  * IID draw from Caesar's word frequencies (negative control: must be ~0);
  * recency-copy texts (positive control for the hole): each token is, with
    probability c, a copy of a random token among the previous R tokens, otherwise an
    IID draw.  No topics, no syntax, no meaning; c is the planted strength.

Output: results_mz_information.json next to this file.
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
PARTS = (4, 8, 16, 32, 64, 128)


def mz_stats(tokens):
    idx = {}
    ids = np.array([idx.setdefault(t["w"], len(idx)) for t in tokens], dtype=np.int64)
    n, V = len(ids), len(idx)
    pw = np.bincount(ids, minlength=V) / n
    out = {}
    for P in PARTS:
        part = (np.arange(n) * P) // n
        pj = np.bincount(part, minlength=P) / n
        codes, cnt = np.unique(ids * P + part, return_counts=True)
        pwj = cnt / n
        out[f"mi_P{P:03d}"] = float((pwj * np.log2(pwj / (pw[codes // P] * pj[codes % P]))).sum())
    return out


def as_tokens(words):
    return [{"w": w, "u": list(w), "pg": 0, "ln": i // 10, "li": i % 10 == 0, "lf": i % 10 == 9,
             "pi": False, "brk": False, "cu": None, "hd": None, "se": None} for i, w in enumerate(words)]


def iid_text(source_tokens, n, seed):
    rng = random.Random(seed)
    bag = [t["w"] for t in source_tokens]
    return as_tokens([rng.choice(bag) for _ in range(n)])


def recency_copy_text(source_tokens, n, c, R, seed):
    rng = random.Random(seed)
    bag = [t["w"] for t in source_tokens]
    out = []
    for i in range(n):
        if i > 0 and rng.random() < c:
            out.append(out[rng.randrange(max(0, i - R), i)])
        else:
            out.append(rng.choice(bag))
    return as_tokens(out)


def run(name, toks, pool, table):
    res = C.against_nulls(mz_stats, toks, ["global"], pool)["global"]
    row = {"n_tokens": len(toks), "n_types": len({t["w"] for t in toks}), "by_parts": {}}
    for P in PARTS:
        r = res[f"mi_P{P:03d}"]
        row["by_parts"][str(P)] = {"excess_bits_per_word": round(r["diff"], 5), "raw_mi": C.r4(r["real"]),
                                   "shuffle_mean": C.r4(r["null_mean"]), "shuffle_sd": round(r["null_sd"], 5),
                                   "z": C.r4(r["z"])}
    best = max(PARTS, key=lambda P: row["by_parts"][str(P)]["excess_bits_per_word"])
    row["max_excess_bits_per_word"] = row["by_parts"][str(best)]["excess_bits_per_word"]
    row["parts_at_max"] = best
    table[name] = row
    print(f"{name:36s} n={len(toks):6d} max excess {row['max_excess_bits_per_word']:.4f} bits/word at P={best}"
          f"  (P=16: {row['by_parts']['16']['excess_bits_per_word']:.4f}, z={row['by_parts']['16']['z']:+.0f})", flush=True)


def main():
    pool = C.make_pool()
    ts = C.load_timm_schinner()
    N = len(ts)
    out = {"meta": {"n_seeds": C.N_SEEDS, "seed0": C.SEED0, "parts": list(PARTS), "null": "global word shuffle",
                    "matched_token_count": N,
                    "note": "the statistic is invariant to any reordering inside a part, so within-line and "
                            "within-page shuffles cannot serve as nulls for it"}}
    voy = L.load_corpus("voynich_running")
    caesar = L.load_corpus("latin_caesar", seg="natural")

    small = {}
    small_corpora = {
        "voynich_running_first": voy[:N],
        "voynich_currier_A_only": [t for t in voy if t["cu"] == "A"][:N],
        "voynich_currier_B_only": [t for t in voy if t["cu"] == "B"][:N],
        "timm_schinner_generated": ts,
        "naibbe_pliny_ciphertext": C.load_naibbe()[:N],
    }
    for name in L.LANGUAGE_CORPORA:
        small_corpora[name] = L.load_corpus(name, seg="natural")[:N]
    small_corpora["NEG_iid_caesar_vocab"] = iid_text(caesar, N, seed=4242)
    for c in (0.1, 0.3, 0.5, 0.7):
        small_corpora[f"POS_recency_copy_c{c}_R300"] = recency_copy_text(caesar, N, c, 300, seed=4242)
    small_corpora["POS_recency_copy_c0.5_R50"] = recency_copy_text(caesar, N, 0.5, 50, seed=4242)
    small_corpora["POS_recency_copy_c0.5_R2000"] = recency_copy_text(caesar, N, 0.5, 2000, seed=4242)
    for name, toks in small_corpora.items():
        run(name, toks, pool, small)
    out[f"matched_{N}_tokens"] = small

    big = {}
    M = min(len(voy), len(C.load_naibbe()))
    big_corpora = {"voynich_running": voy[:M], "naibbe_pliny_ciphertext": C.load_naibbe()[:M]}
    for name in L.LANGUAGE_CORPORA:
        big_corpora[name] = L.load_corpus(name, seg="natural")[:M]
    big_corpora["NEG_iid_caesar_vocab"] = iid_text(caesar, M, seed=4243)
    big_corpora["POS_recency_copy_c0.5_R300"] = recency_copy_text(caesar, M, 0.5, 300, seed=4243)
    for name, toks in big_corpora.items():
        run(name + f" [{M}]", toks, pool, big)
    out[f"matched_{M}_tokens"] = big

    neg = small["NEG_iid_caesar_vocab"]["by_parts"]
    pos = [small[f"POS_recency_copy_c{c}_R300"]["max_excess_bits_per_word"] for c in (0.1, 0.3, 0.5, 0.7)]
    ok = (all(abs(neg[str(P)]["z"]) < 4 for P in PARTS)
          and all(pos[i] < pos[i + 1] for i in range(3))
          and small["POS_recency_copy_c0.1_R300"]["by_parts"]["16"]["z"] > 4)
    out["controls_check"] = {
        "passed": bool(ok),
        "criterion": "IID text has |z|<4 at every P; recency-copy excess rises with c; c=0.1 is detected (z>4 at P=16)"}
    pool.close()
    (HERE / "results_mz_information.json").write_text(json.dumps(out, indent=1))
    print("controls check passed:", ok)


if __name__ == "__main__":
    main()
