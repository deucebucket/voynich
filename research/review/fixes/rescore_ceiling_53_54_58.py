#!/usr/bin/env python3
"""Review fix for rounds 53, 54, 58 (review/REVIEW_37_68.md): re-read the published scores with
two calibration rows the rounds did not have. Reads resultsNN/scores.json only; writes nothing
into resultsNN/. Prints a markdown table.

1. SELF-CEILING: the Voynich FIT half scored against the Voynich EVAL half with the rounds' own
   rule (|z| <= 2, z = (V_eval - V_fit) / sqrt(sd_fit^2 + sd_eval^2), split-half sd of each half).
   A simulator fitted on FIT cannot be expected to reproduce more EVAL metrics than the real FIT
   text does.
2. SD_V-ONLY COUNT: the same |z| <= 2 rule with the simulator's seed sd removed from the
   denominator (z = (V_eval - mean_sim) / sd_V). The published rule lets a setting pass a metric
   by being noisy across seeds; this count does not.

  python3 review/fixes/rescore_ceiling_53_54_58.py
"""
import json, pathlib
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent.parent


def arr(d, keys):
    return np.array([np.nan if d.get(k) is None else float(d[k]) for k in keys])


def main():
    s53 = json.load(open(BASE / "results53" / "scores.json"))
    M = s53["metrics"]
    core = M[:23]
    ve, vf = arr(s53["voynich"]["eval"], M), arr(s53["voynich"]["fit"], M)
    se, sf = arr(s53["sd_voynich_split"]["eval"], M), arr(s53["sd_voynich_split"]["fit"], M)
    z = (ve - vf) / np.sqrt(se ** 2 + sf ** 2)
    rep = np.abs(z) <= 2
    print("## Self-ceiling: Voynich FIT half against Voynich EVAL half\n")
    print(f"M1-M23 reproduced: **{int(rep[:23].sum())} of 23**; all 34: **{int(rep.sum())} of 34**\n")
    print("| metric | FIT | EVAL | z |\n|---|---|---|---|")
    for i, k in enumerate(M):
        if not rep[i]:
            print(f"| {k} | {vf[i]:.3f} | {ve[i]:.3f} | {z[i]:+.1f} |")
    print("\n## Published count vs sd_V-only count (EVAL, M1-M23)\n")
    print("| round | setting | published | sd_V only, abs(z)<=2 | sd_V only, abs(z)<=3 |\n|---|---|---|---|---|")
    for r in (53, 54, 58):
        sc = json.load(open(BASE / f"results{r}" / "scores.json"))
        sdv, V = sc["sd_voynich_split"]["eval"], sc["voynich"]["eval"]
        for n, h in sc["halves"]["eval"].items():
            c2 = c3 = 0
            for k in core:
                m = h["mean"].get(k)
                if m is None or not sdv.get(k):
                    continue
                zz = abs((V[k] - m) / sdv[k])
                c2 += zz <= 2
                c3 += zz <= 3
            print(f"| {r} | {n} | {h['n_rep']} | {c2} | {c3} |")


if __name__ == "__main__":
    main()
