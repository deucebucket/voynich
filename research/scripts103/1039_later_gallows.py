#!/usr/bin/env python3
"""Round 103, out-of-sample check of a round-93 observation (coordinator, after the prereg):
round 93 found that a split-bench bar ends over a gallows in a later word in 8 of 13 openers, against
2 of 163 ordinary roofed openers.  Here: on the round-103 bars that are NOT paragraph openers
(not the first word of a paragraph-first line) and on bars outside paragraph-first lines, how often does
the traced bar end lie over a gallows glyph box (p f t k cth ckh cph cfh, or a split half) of a LATER word?
Nulls: slide and type x hand shuffle (100 seeds), as in 1034.  Exploratory (not preregistered).
Writes results103/later_gallows.json."""
import sys, pathlib, importlib.util, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np

spec = importlib.util.spec_from_file_location("t1034", pathlib.Path(__file__).resolve().parent / "1034_tests.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
GSET = set(c.GALL) | set(c.SPLIT)


def over_later_gallows(l, b, xr):
    p = l["p"]
    for j, (a, z) in enumerate(l["_g"]):
        if l["_wi"][j] > b["w"] and l["_u"][j] in GSET and a - 0.05 * p <= xr <= z + 0.05 * p:
            return True
    return False


def rate(L, bars, xr):
    return float(np.mean([over_later_gallows(L[b["li"]], b, x) for b, x in zip(bars, xr)]))


def run(L, bars, seed, n=100):
    rng = np.random.default_rng(seed)
    obs = rate(L, bars, [b["xr"] for b in bars])
    sl, sh = [], []
    for _ in range(n):
        x, xs = T.slide_xr(L, bars, rng)
        # slid bar keeps its offset; the word index of the slid start is used for "later"
        bb = []
        for b, q in zip(bars, xs):
            l = L[b["li"]]
            starts = [g[0] for g in l["_g"]]
            k = max(0, int(np.searchsorted(starts, q)) - 1)
            bb.append(dict(b, w=l["_wi"][min(k, len(l["_wi"]) - 1)]))
        sl.append(rate(L, bb, x))
        sh.append(rate(L, bars, T.shuffle_xr(bars, rng)))
    return dict(n=len(bars), observed=obs, slide=T.summ(obs, sl), shuffle=T.summ(obs, sh))


def main():
    Lall = T.prep_lines(c.jload("measure.json")["lines"])
    out = {}
    for name, types in (("p_f_cph_cfh", c.TEST), ("t_k_cth_ckh", c.REF)):
        bars = T.bar_list(Lall, types, 0.0)
        non_opener = [b for b in bars if not (Lall[b["li"]]["first"] and b["w"] == 0)]
        not_first = [b for b in bars if not Lall[b["li"]]["first"]]
        long_non_opener = [b for b in non_opener if b["O"] >= 0.3]
        for sub, bs in (("non_opener", non_opener), ("outside_paragraph_first_lines", not_first),
                        ("non_opener_O>=0.3", long_non_opener), ("openers_only", [b for b in bars if Lall[b["li"]]["first"] and b["w"] == 0])):
            if len(bs) >= 5:
                out[f"{name}:{sub}"] = run(Lall, bs, c.SEED + 30)
                r = out[f"{name}:{sub}"]
                print(name, sub, r["n"], round(r["observed"], 3), "slide", round(r["slide"]["mean"], 3), round(r["slide"]["z"], 2),
                      "shuffle", round(r["shuffle"]["mean"], 3), round(r["shuffle"]["z"], 2))
    c.jdump(out, "later_gallows.json")


if __name__ == "__main__":
    main()
