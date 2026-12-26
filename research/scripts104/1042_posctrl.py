#!/usr/bin/env python3
"""Round 104 step 2: positive control (prereg 'Positive control').  Hidden Lavinde-type settings,
off-grid parameters, held-out seeds 9001+, blind nearest-grid fit (standardised by the grid-wide SD
of each metric).  Same-source (Bede on the Bede grid, Dante on the Dante grid) and cross-text
(Caesar on the Bede grid).  -> results104/posctrl.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import lib104 as X

HIDDEN = [
    ("A", {}, "A plain substitution"),
    ("B", {"nulls": {"rate": 0.13, "mode": "edge", "n": 6}}, "nulls edge 0.13"),
    ("B", {"nulls": {"rate": 0.22, "mode": "uniform", "n": 9}}, "nulls uniform 0.22, 9 null signs"),
    ("C", {"homo": {"vowel": 3, "nr": 2}}, "vowel3 + n r"),
    ("C", {"homo": {"flat": 50}}, "flat50"),
    ("D", {"abbr": 2}, "abbr level 2 (on-grid, held-out seeds)"),
    ("D", {"abbr": 3}, "abbr level 3 (on-grid, held-out seeds)"),
    ("E", {"nomen": {"cov": 0.25, "len": 2, "var": 1}}, "nomenclator cov 0.25 len 2"),
    ("E", {"nomen": {"cov": 0.15, "len": 1, "var": 2}}, "nomenclator cov 0.15 len 1 var 2"),
]
SEEDS = (9001, 9002)


def fit(vec, grid, sdv):
    names = list(grid)
    best = []
    for n in names:
        d = [((vec[m] - grid[n]["mean"][m]) / sdv[m]) ** 2 for m in X.PANEL if sdv[m] > 0 and not np.isnan(vec[m])]
        best.append((float(np.sqrt(np.mean(d))), n))
    best.sort()
    return best


def run(src, gridtext):
    grid = X.load_grid(gridtext)
    sdv = {m: float(np.nanstd([g["mean"][m] for g in grid.values()], ddof=1)) for m in X.PANEL}
    plain, lang = X.source(src)
    rows = []
    for fam, spec, label in HIDDEN:
        for sd in SEEDS:
            # A has no parameter, repeat with the two extra seeds so it also has 4 texts
            vec = X.panel(X.encipher(plain, spec, sd, lang))
            b = fit(vec, grid, sdv)
            rows.append({"true_family": fam, "label": label, "seed": sd, "call": grid[b[0][1]]["setting"]["family"],
                         "nearest": b[0][1], "dist": b[0][0], "top3": b[:3]})
    return rows


def main():
    out = {}
    for src, g in (("bede", "bede"), ("dante", "dante"), ("caesar", "bede")):
        rows = run(src, g)
        fams = sorted({r["true_family"] for r in rows})
        conf = {a: collections.Counter(r["call"] for r in rows if r["true_family"] == a) for a in fams}
        acc = sum(r["call"] == r["true_family"] for r in rows) / len(rows)
        out[f"{src}_on_{g}"] = {"rows": rows, "accuracy": acc, "confusion": {a: dict(c) for a, c in conf.items()}}
        print(src, g, "accuracy", round(acc, 3), {a: dict(c) for a, c in conf.items()}, flush=True)
    X.jdump(out, X.RES / "posctrl.json")

if __name__ == "__main__":
    main()
