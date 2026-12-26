#!/usr/bin/env python3
"""Round 114 Part 1b (prereg scripts114/PREREG114_RESEARCHER_ALPHABETS.md): how each researcher's alphabet carves
the same ink. Aligns every transliteration to ZL3b word by word (same locus, same word count), fits a monotone
segmental alignment (each code -> 0..4 EVA letters) by EM, decodes by Viterbi and tabulates code -> EVA and
EVA -> code. Checks the Table 1 (voynich.nu) conversions of ZL against Currier's and FSG's own files.
Out: results114/alphabets.json, results114/align_<alpha>.json
"""
import collections
import sys
import time
from multiprocessing import Pool

import lib114 as K

ALPHAS = ["currier", "fsg", "v101", "takahashi", "rf1b"]
FOCUS = ["sh", "ch", "cth", "ckh", "cph", "cfh", "in", "iin", "iiin", "ir", "iir", "ar", "al", "n", "r", "l", "m",
         "ee", "eee", "i", "ii", "k", "t", "p", "f", "y", "o", "a", "d", "s", "q", "e"]


def log(m):
    print(time.strftime("%H:%M:%S ") + m, flush=True)


def run(alpha):
    pairs, info = K.aligned_word_pairs(alpha)
    log(f"{alpha}: {len(pairs)} distinct word pairs, EM ...")
    P = K.align_em(pairs, iters=10)
    code_eva = collections.defaultdict(collections.Counter)
    n_fail = 0
    seg_pairs = collections.Counter()
    for (s, t), cnt in pairs.items():
        v = K.viterbi(s, t, P)
        if v is None:
            n_fail += cnt
            continue
        for c, sub in v:
            code_eva[c][sub] += cnt
            seg_pairs[(c, sub)] += cnt
    eva_code = collections.defaultdict(collections.Counter)
    for (c, sub), n in seg_pairs.items():
        eva_code[sub][c] += n
    inv = {}
    for c, d in sorted(code_eva.items(), key=lambda kv: -sum(kv[1].values())):
        tot = sum(d.values())
        top = d.most_common(6)
        inv[c] = {"n": tot, "modal_eva": top[0][0], "modal_share": round(top[0][1] / tot, 3),
                  "eva": {k: v for k, v in top}}
    focus = {}
    for u in FOCUS:
        d = eva_code.get(u)
        if d:
            tot = sum(d.values())
            focus[u] = {"n": tot, "codes": {k: v for k, v in d.most_common(10)},
                        "n_codes_ge5": sum(1 for v in d.values() if v >= 5)}
    res = {"alphabet": alpha, "file": K.FILES[alpha][0], "coverage": info, "viterbi_failed_tokens": n_fail,
           "inventory": inv, "eva_to_codes": focus}
    K.dump(K.OUT / f"align_{alpha}.json", {"alphabet": alpha,
                                          "pairs": [[c, s, n] for (c, s), n in seg_pairs.most_common()]})
    log(f"{alpha}: done ({len(inv)} codes)")
    return alpha, res


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def table1_check(alpha):
    """convert ZL by Table 1 and compare with the alphabet's own file on aligned word pairs"""
    pairs, _ = K.aligned_word_pairs(alpha)
    n = ex = 0
    ed = ln = 0
    for (s, t), cnt in pairs.items():
        conv, _ = K.table1_convert("".join(t), alpha)
        own = "".join(s)
        n += cnt
        ex += cnt * (conv == own)
        ed += cnt * lev(conv, own)
        ln += cnt * max(len(own), 1)
    return {"word_pairs": n, "exact_word_match": round(ex / n, 4), "code_error_rate": round(ed / ln, 4)}


def main():
    with Pool(2) as pool:
        res = dict(pool.map(run, ALPHAS))
    checks = {a: table1_check(a) for a in ("currier", "fsg")}
    # Bennett: no file on disk; ZL converted by Table 1 (coverage of the conversion)
    zl = K.lines("eva")
    nb = nq = 0
    for _, (lt, t) in zl.items():
        for w in K.words(t):
            b, _ = K.table1_convert(w, "bennett")
            nb += 1
            nq += "?" in b
    res["bennett"] = {"alphabet": "bennett", "file": None, "note": "ZL3b converted by voynich.nu Table 1 (Bennett column)",
                      "words": nb, "words_with_unmapped_letter": nq}
    K.dump(K.OUT / "alphabets.json", {"table1_checks": checks, "alphabets": res})
    for a, c in checks.items():
        log(f"Table 1 check {a}: {c}")


if __name__ == "__main__":
    main()
