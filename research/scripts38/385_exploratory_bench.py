#!/usr/bin/env python3
"""Round 38, EXPLORATORY (not preregistered; added after seeing T1 and the cth comparator):
is the pharmaceutical ckh excess a ckh-for-cth trade inside the bench gallows?
Same T1 machinery: (a) all bench gallows (ckh+cth+cph+cfh) per 1,000 words; (b) ckh share of
bench-gallows units (one pseudo-token per bench unit).  -> results38/exploratory_bench_swap.json"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common38 as C  # noqa: E402

BENCH = ("ckh", "cth", "cph", "cfh")
IS_PH = lambda t: t["se"] == "pharmaceutical"
CELLS = {"currierA": lambda t: t["cu"] == "A", "hand1": lambda t: t["hd"] == "1",
         "pharma_vs_herbalA_hand1": lambda t: t["hd"] == "1" and t["cu"] == "A"
                                              and t["se"] in ("pharmaceutical", "herbal")}


def main():
    v = C.voynich()
    bench = lambda t: sum(1 for g in t["u"] if g in BENCH)
    btoks = [{"pg": t["pg"], "se": t["se"], "cu": t["cu"], "hd": t["hd"], "g": g}
             for t in v for g in t["u"] if g in BENCH]
    out = {"bench_total_per_1000_words": {k: C.t1(v, bench, IS_PH, f) for k, f in CELLS.items()},
           "ckh_share_of_bench_per_1000_bench_units": {
               k: C.t1(btoks, lambda t: int(t["g"] == "ckh"), IS_PH, f) for k, f in CELLS.items()}}
    C.dump("exploratory_bench_swap.json", out)
    for name, block in out.items():
        for k, r in block.items():
            print(name, k, "pharma %.1f other %.1f p %.4g" % (r["rate_pharma"], r["rate_other"], r["p"]))


if __name__ == "__main__":
    main()
