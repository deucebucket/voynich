#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 59 step 1: part-count tables and rater agreement.
Inputs: results59/counts_raterA.json, results59/counts_raterB.json (blind raters, protocol in the
prereg), Owner's dashboard counts (var/workshop.db, read-only), round 21's hand counts.
Output: results59/counts.json, results59/agreement.json (with sha256 of the count files).
"""
import hashlib
import json
import sys
import pathlib

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common59 as K  # noqa: E402

AGREE_PARTS = K.PARTS + ["draw_share"]


def icc21(a, b):
    Y = np.column_stack([a, b]).astype(float)
    n, k = Y.shape
    gm = Y.mean()
    msr = k * ((Y.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((Y.mean(0) - gm) ** 2).sum() / (k - 1)
    sse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    den = msr + (k - 1) * mse + k * (msc - mse) / n
    return float((msr - mse) / den) if den > 0 else float("nan")


def qwk(a, b, cap=10):
    a = np.minimum(np.round(a).astype(int), cap)
    b = np.minimum(np.round(b).astype(int), cap)
    m = cap + 1
    O = np.zeros((m, m))
    for x, y in zip(a, b):
        O[x, y] += 1
    W = np.array([[(i - j) ** 2 for j in range(m)] for i in range(m)]) / (m - 1) ** 2
    E = np.outer(O.sum(1), O.sum(0)) / O.sum()
    den = (W * E).sum()
    return float(1 - (W * O).sum() / den) if den > 0 else float("nan")


def agree(a, b, part):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = len(a)
    if n < 3:
        return {"n": n}
    out = {"n": n, "mean_a": float(a.mean()), "mean_b": float(b.mean())}
    if part == "draw_share":
        out["icc21"] = icc21(a, b)
        out["within_0.1"] = float(np.mean(np.abs(a - b) <= 0.1001))
    else:
        out["icc21_log1p"] = icc21(np.log1p(a), np.log1p(b))
        out["qwk_cap10"] = qwk(a, b)
        out["exact"] = float(np.mean(a == b))
        out["within1"] = float(np.mean(np.abs(a - b) <= 1))
        out["sd_log_ratio"] = float(np.std(np.log1p(a) - np.log1p(b), ddof=1))
    rho = spearmanr(a, b).statistic if np.ptp(a) > 0 and np.ptp(b) > 0 else float("nan")
    out["spearman"] = float(rho)
    lab = out.get("icc21_log1p", out.get("icc21"))
    out["label"] = ("good" if lab >= 0.75 else "moderate" if lab >= 0.5 else "poor") if np.isfinite(lab) else "undefined"
    return out


def compare(X, Y, parts):
    res = {}
    for k in parts:
        common = [p for p in K.pages() if p in X and p in Y and X[p].get(k) is not None and Y[p].get(k) is not None]
        res[k] = agree([X[p][k] for p in common], [Y[p][k] for p in common], k)
        res[k]["pages"] = len(common)
    return res


def main():
    P = K.pages()
    A, B = K.rater("raterA"), K.rater("raterB")
    sha = {f: hashlib.sha256((K.RES / f).read_bytes()).hexdigest() for f in ("counts_raterA.json", "counts_raterB.json")}
    missing_A = [p for p in P if p not in A]
    r21 = json.loads((K.BASE / "results21/hand_counts.json").read_text())
    R21 = {}
    for key in ("val", "ext"):
        R21.update(r21[key])
    R21.setdefault("f3v", {"leaves": 6, "flowers": 2, "knots": 7})   # Owner's f3v, as round 21
    J = K.owner_counts()
    agreement = {
        "A_vs_B": compare(A, B, AGREE_PARTS),
        "A_vs_round21": compare(A, R21, ["leaves", "flowers", "knots"]),
        "A_vs_owner": compare(A, J, K.PARTS),
        "B_pages": sorted(B, key=P.index),
    }
    tab, src = K.count_table("primary")
    tabA, _ = K.count_table("raterA")
    counts = {
        "pages": P, "sha256": sha, "missing_in_raterA": missing_A,
        "owner": J,
        "primary": {k: tab[k].tolist() for k in K.PARTS},
        "primary_source": {k: {s: src[k].count(s) for s in set(src[k])} for k in K.PARTS},
        "raterA_only": {k: tabA[k].tolist() for k in K.PARTS},
        "summary_primary": {k: {"mean": float(np.nanmean(tab[k])), "median": float(np.nanmedian(tab[k])),
                                "min": float(np.nanmin(tab[k])), "max": float(np.nanmax(tab[k])),
                                "zeros": int(np.sum(tab[k] == 0))} for k in K.PARTS},
    }
    K.jdump(counts, K.RES / "counts.json")
    K.jdump(agreement, K.RES / "agreement.json")
    print(json.dumps(sha, indent=1))
    for name in ("A_vs_B", "A_vs_round21", "A_vs_owner"):
        print(name)
        for k, v in agreement[name].items():
            print("  ", k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()})
    print(json.dumps(counts["summary_primary"], indent=1))


if __name__ == "__main__":
    main()
