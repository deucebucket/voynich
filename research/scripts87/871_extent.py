#!/usr/bin/env python3
"""Round 87: ink extent (body width, tail) of word-final glyphs by unit and position
(prereg scripts87/PREREG87_INK_EXTENT.md).  -> results87/extent.json"""
import sys, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common87 as C  # noqa: E402

NBOOT = 1000


def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    allv = np.concatenate([pos, neg])
    r = allv.argsort(kind="mergesort").argsort(kind="mergesort").astype(float)
    # average ranks for ties
    _, inv, cnt = np.unique(allv, return_inverse=True, return_counts=True)
    csum = np.cumsum(cnt) - (cnt - 1) / 2.0
    ranks = csum[inv]
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def boot_auc(pages, grp, tail, seed):
    """grp: bool array (True = positive class). Page bootstrap CI of AUC."""
    pages = np.asarray(pages)
    up = np.unique(pages)
    idx = {p: np.where(pages == p)[0] for p in up}
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(NBOOT):
        pick = rng.choice(len(up), len(up), replace=True)
        ii = np.concatenate([idx[up[j]] for j in pick])
        a = auc(tail[ii][grp[ii]], tail[ii][~grp[ii]])
        if not np.isnan(a):
            vals.append(a)
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def main():
    R = C.load_records()
    R = [r for r in R if C.WMIN <= (r["box"][2] - r["box"][0]) / r["xh"] <= C.WMAX]
    out = {"n_records_after_filter": len(R)}
    tails = {th: np.array([C.extent(r, None, th)[2] / r["xh"] for r in R]) for th in C.THETAS}
    wt = np.array([r["mask"].shape[1] / r["xh"] for r in R])
    wb = np.array([C.extent(r)[1] / r["xh"] for r in R])
    tail = tails[C.THETA]
    unit = np.array([r["unit"] for r in R])
    lf = np.array([r["line_final"] for r in R])
    pg = np.array([r["page"] for r in R])
    out["sw_over_xh_median"] = float(np.median([r["sw"] / r["xh"] for r in R]))
    tab = {}
    for pos, sel in (("line_final", lf), ("mid_line", ~lf)):
        for u in sorted(set(unit)):
            s = sel & (unit == u)
            if s.sum() < 20:
                continue
            tab[f"{u}|{pos}"] = dict(n=int(s.sum()), total_xh=float(np.median(wt[s])), body_xh=float(np.median(wb[s])),
                                     tail_xh_median=float(np.median(tail[s])), tail_xh_mean=float(tail[s].mean()),
                                     share_tail_ge_0p2=float((tail[s] >= 0.2).mean()),
                                     tail_sens={str(th): float(np.median(tails[th][s])) for th in C.THETAS})
    out["by_unit_position"] = tab
    isG = np.isin(unit, C.G_UNITS)
    oth = np.isin(unit, ("n", "y", "r", "l", "s", "d", "o"))
    tests = {}
    for pos, sel in (("line_final", lf), ("mid_line", ~lf)):
        s = sel & (isG | oth)
        a = auc(tail[s & isG], tail[s & oth])
        tests[f"mg_vs_other_tail|{pos}"] = dict(n_mg=int((s & isG).sum()), n_other=int((s & oth).sum()), AUC=a,
                                                  CI95=boot_auc(pg[s], isG[s], tail[s], 8711),
                                                  median_mg=float(np.median(tail[s & isG])), median_other=float(np.median(tail[s & oth])))
        for th in C.THETAS:
            tests[f"mg_vs_other_tail|{pos}|theta{th}"] = dict(AUC=auc(tails[th][s & isG], tails[th][s & oth]))
        for u in ("m", "g"):
            su = sel & (unit == u)
            if su.sum() >= 10:
                s2 = s & (oth | (unit == u))
                tests[f"{u}_vs_other_tail|{pos}"] = dict(n=int(su.sum()), AUC=auc(tail[su], tail[s & oth]),
                                                           CI95=boot_auc(pg[s2], (unit == u)[s2], tail[s2], 8712),
                                                           median=float(np.median(tail[su])))
    for u in ("m", "n", "y", "g", "l", "r"):
        a, b = lf & (unit == u), (~lf) & (unit == u)
        if a.sum() >= 10 and b.sum() >= 10:
            s = a | b
            tests[f"{u}_lineEnd_vs_midline_tail"] = dict(n_end=int(a.sum()), n_mid=int(b.sum()), AUC=auc(tail[a], tail[b]),
                                                          CI95=boot_auc(pg[s], a[s], tail[s], 8713))
    out["tests"] = tests
    C.jdump(out, C.RES / "extent.json")
    for k, v in tab.items():
        print(k, {a: round(b, 3) if isinstance(b, float) else b for a, b in v.items() if a != "tail_sens"})
    for k, v in tests.items():
        print(k, v)


if __name__ == "__main__":
    main()
