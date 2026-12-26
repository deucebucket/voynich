#!/usr/bin/env python3
"""Round 25 positive-control verdict (the gate).  Reads results25/raw/{clean,pc,pcval,neg}.jsonl.

Cell = control language x plant kind x matching mode x frequency level (mid: M1, M2; edge: M1, M4;
join: M3).  In each of 30 seeds the planted pseudo-glyph competes with every real letter (and the
pooled rare letters) muted under the same mode.  Two scores, both required (fixed before the PC run):
  (a) prereg wording: move toward the clean original, D(text, clean) in the battery space;
  (b) the round's test statistic: move in D_near, distance to the nearest pool language
      (the text's own corpus left out of the pool).
The planted glyph must have the strictly largest move in >= 90% of seeds, in every cell.
Real-letter mutes of the planted text are approximated in feature space as
  X_L = F(clean muted L) + F(planted) - F(clean);
pcval checks this against exact runs (seed 0, low and median levels).  Writes results25/pc_verdict.json."""
import collections
import json

import numpy as np

import m25 as M


def main():
    clean = {r["spec"]["base"]: M.vec_of(r["features"]) for r in M.load_stage("clean").values()}
    neg = collections.defaultdict(dict)
    for r in M.load_stage("neg").values():
        s = r["spec"]
        neg[(s["base"], s["mode"])][s["target"]] = M.vec_of(r["features"])
    pcs = collections.defaultdict(dict)
    for r in M.load_stage("pc").values():
        s = r["spec"]
        pcs[(s["base"], s["kind"], s["level"])][s["seed"]] = M.vec_of(r["features"])
    dn = lambda v, b: M.d_near(v, (M.OWN_CORPUS[b],) if b in M.OWN_CORPUS else ())[0]
    cells, ok_all = {}, True
    for b in M.CONTROL_LANGS:
        C = clean[b]
        dnC = dn(C, b)
        for kind, modes in M.PLANT_KINDS.items():
            for lvl in ("low", "median", "high"):
                P_by_seed = pcs[(b, kind, lvl)]
                for m in modes:
                    letters = neg[(b, m)]
                    fa = fb = 0
                    imp_p, best_l, beaters_b = [], [], collections.Counter()
                    for sd, P in sorted(P_by_seed.items()):
                        dPC = M.dist(P, C)
                        X = {L: Ml + P - C for L, Ml in letters.items()}
                        dXC = {L: M.dist(x, C) for L, x in X.items()}
                        fa += int(min(dXC.values()) > 0 and dPC > max(dPC - v for v in dXC.values()))
                        dnP = dn(P, b)
                        ip = dnP - dnC
                        il = {L: dnP - dn(x, b) for L, x in X.items()}
                        top = max(il, key=il.get)
                        fb += int(ip > il[top])
                        if il[top] >= ip:
                            beaters_b[top] += 1
                        imp_p.append(ip)
                        best_l.append(il[top])
                    n = len(P_by_seed)
                    c = {"n_seeds": n, "a_rate": fa / n if n else 0.0, "b_rate": fb / n if n else 0.0,
                         "b_planted_move_median": float(np.median(imp_p)) if imp_p else None,
                         "b_best_letter_move_median": float(np.median(best_l)) if best_l else None,
                         "b_letters_that_won": dict(beaters_b), "n_letters": len(letters), "d_near_clean": dnC}
                    c["pass"] = bool(n >= M.N_SEEDS and c["a_rate"] >= 0.9 and c["b_rate"] >= 0.9)
                    ok_all &= c["pass"]
                    cells[f"{b}|{kind}|{m}|{lvl}"] = c
    # validation of the feature-space approximation against exact plant+mute runs
    val = []
    pcv = M.load_stage("pcval")
    for r in pcv.values():
        s = r["spec"]
        b = s["base"]
        P = pcs[(b, s["kind"], s["level"])].get(0)
        if P is None or s["target"] not in neg[(b, s["mode"])]:
            continue
        C = clean[b]
        Xa = neg[(b, s["mode"])][s["target"]] + P - C
        Xe = M.vec_of(r["features"])
        val.append({"key": f"{b}|{s['kind']}|{s['mode']}|{s['level']}|{s['target']}",
                    "d_exact_approx": M.dist(Xe, Xa), "d_exact_clean": M.dist(Xe, C),
                    "dn_exact": dn(Xe, b), "dn_approx": dn(Xa, b), "dn_clean": dn(C, b)})
    agree = collections.defaultdict(lambda: [True, True])
    for v in val:
        k = v["key"].rsplit("|", 1)[0]
        # rank-1 outcome for (b) under exact vs approx: planted wins iff dn_clean < dn of every letter
        agree[k][0] &= v["dn_exact"] > v["dn_clean"]
        agree[k][1] &= v["dn_approx"] > v["dn_clean"]
    out = {"method_pass": bool(ok_all), "n_cells": len(cells), "n_cells_pass": sum(c["pass"] for c in cells.values()),
           "cells": cells,
           "approx_validation": {"n": len(val),
                                 "median_d_exact_approx": float(np.median([v["d_exact_approx"] for v in val])) if val else None,
                                 "max_d_exact_approx": float(np.max([v["d_exact_approx"] for v in val])) if val else None,
                                 "median_d_exact_clean": float(np.median([v["d_exact_clean"] for v in val])) if val else None,
                                 "seed0_b_outcome_exact_vs_approx": {k: {"planted_first_exact": a, "planted_first_approx": b2}
                                                                     for k, (a, b2) in agree.items()},
                                 "seed0_b_outcome_agreement": float(np.mean([a == b2 for a, b2 in agree.values()])) if agree else None},
           "rule": "every cell: a_rate >= 0.9 and b_rate >= 0.9 over 30 seeds"}
    json.dump(out, open(M.R25 / "pc_verdict.json", "w"), indent=1)
    print("METHOD PASS" if ok_all else "METHOD FAIL", out["n_cells_pass"], "/", out["n_cells"])
    for k, c in cells.items():
        print(f"{k:38s} a={c['a_rate']:.2f} b={c['b_rate']:.2f} planted={c['b_planted_move_median']:+.4f} best_letter={c['b_best_letter_move_median']:+.4f} won={c['b_letters_that_won']}")
    print("approx validation", {k: v for k, v in out["approx_validation"].items() if k != "seed0_b_outcome_exact_vs_approx"})


if __name__ == "__main__":
    main()
