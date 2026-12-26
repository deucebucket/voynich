#!/usr/bin/env python3
"""Round 167, exploratory (post hoc, NOT preregistered; written after the G1 numbers were seen).  Reported only; no gate
or verdict depends on it.

Observation: the 30 "random" equal-token stratified bifolium splits of R119 (`build_equal_token_bifolium_split`) are
nearly deterministic: bifolia are assigned greedily in descending token order and the seed only breaks exact token-count
ties and places label-only pages.  This script
  (1) counts the distinct running-text FIT page sets produced by the R119 sd_half seeds (11901+500+k, k<30) and the
      R167 G1 seeds (167200..167229);
  (2) scores 30 genuinely random equal-token page halves (lib107.page_split, i.e. lib104.half_ranks; seeds
      167600..167629) with D_A and the old D against the same sd_half, to show what own-half distance looks like when
      the halves really vary.
Writes results167/split_diag_167.json.
"""
import importlib
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
M = importlib.import_module("1671_capfree")
R119, L107, G = M.R119, M.L107, M.G
SEEDS = list(range(167600, 167630))


def job_page_split(seed):
    (ar, al), (br, bl) = L107.page_split(seed)
    return {"seed": seed, "n_a": len(ar), "n_b": len(br), "a": L107.battery(ar, al), "b": L107.battery(br, bl)}


def main(workers=15):
    M.setup()
    fit_sets = {}
    for tag, seeds in (("R119_sd_half_seeds", [11901 + 500 + k for k in range(30)]), ("R167_G1_seeds", M.SPLIT_SEEDS)):
        s = set()
        for sd in seeds:
            side, _, _ = R119.build_equal_token_bifolium_split(seed=sd)
            run_pages = {t["pg"] for t in L107.voynich()}
            s.add(frozenset(p for p, h in side.items() if h == "fit" and p in run_pages))
        fit_sets[tag] = len(s)
    side, _, _ = R119.build_equal_token_bifolium_split(seed=M.CANON_SEED)
    R119.install_split(side)
    cache = M.WORK / "page_splits.json"
    if cache.exists():
        rows = json.load(open(cache))
    else:
        rows = M.R.run_pool(job_page_split, SEEDS, workers, "random page splits")
        M.R.jdump(rows, cache)
    dA, dO, zabs = [], [], []
    for r in sorted(rows, key=lambda r: r["seed"]):
        z = M.zvec(r["a"], r["b"])
        dA.append(M.d_a(z)); dO.append(M.d_old(z))
        zabs.append([abs(z[m]) for m in M.M24 if z[m] == z[m]])
    za = np.concatenate([np.array(x) for x in zabs])
    out = {"note": "exploratory, post hoc; reported only",
           "distinct_running_FIT_page_sets": fit_sets,
           "random_page_splits": {"n": len(dA), "D_A_mean": float(np.mean(dA)), "D_A_sd": float(np.std(dA, ddof=1)),
                                  "D_A_min": float(np.min(dA)), "D_A_max": float(np.max(dA)),
                                  "D_old_mean": float(np.mean(dO)), "D_old_sd": float(np.std(dO, ddof=1)),
                                  "share_D_A_le_1.5": float(np.mean(np.array(dA) <= 1.5)),
                                  "median_abs_z": float(np.median(za)), "share_abs_z_gt_3": float(np.mean(za > 3)),
                                  "D_A": dA, "D_old": dO}}
    M.R.jdump(out, M.OUT / "split_diag_167.json")
    print(json.dumps({k: v for k, v in out["random_page_splits"].items() if k not in ("D_A", "D_old")}), fit_sets)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 15)
