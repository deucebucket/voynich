"""Round 69, EXPLORATORY (not preregistered; added after the G tests' flow-data negative control failed):
group beyond flow and height as a nested-model F test (lack of fit).
Full model: group intercepts + height (pooled slope). Reduced: page intercepts + hops + height.
Hops are constant within a group, so the reduced model is nested in the full one; F with its parametric p.
Calibration checked on the same simulated entry / flow / height data as PREREG69 section 6 (200 runs each).
-> results69/lackfit_exploratory.json"""
import importlib.util, json, sys
import numpy as np
from math import lgamma, exp, log
import lib69

spec = importlib.util.spec_from_file_location("t693", lib69.BASE / "scripts69/693_tests.py")
t = importlib.util.module_from_spec(spec); sys.argv = sys.argv[:1]; spec.loader.exec_module(t)


def betainc(a, b, x, it=300):
    """regularised incomplete beta (continued fraction, Numerical Recipes)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log(1 - x))
    if x > (a + 1) / (a + b + 2):
        return 1 - betainc(b, a, 1 - x)
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / d if abs(d) > 1e-30 else 1e30
    h = d
    for m in range(1, it):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / d if abs(d) > 1e-30 else 1e30
        c = 1 + aa / c if abs(c) > 1e-30 else 1e30
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / d if abs(d) > 1e-30 else 1e30
        c = 1 + aa / c if abs(c) > 1e-30 else 1e30
        de = d * c; h *= de
        if abs(de - 1) < 1e-12:
            break
    return bt * h / a


def fsf(F, d1, d2):
    return betainc(d2 / 2, d1 / 2, d2 / (d2 + d1 * F)) if F > 0 else 1.0


def lackfit(rows, y, present, slopes=False):
    """slopes=False: pooled hops and height slopes; True: one hops and one height slope per page."""
    sel = [i for i in range(len(rows)) if present[i]]
    yy = y[sel]
    Xr = t.design(rows, sel, ["hops", "height"], slopes)
    gs = sorted({rows[i]["g"] for i in sel})
    H = t.design(rows, sel, ["height"], slopes)
    npg = len({rows[i]["page"] for i in sel})
    H = H[:, npg:]
    Xf = np.zeros((len(sel), len(gs)))
    for j, i in enumerate(sel):
        Xf[j, gs.index(rows[i]["g"])] = 1
    Xf = np.hstack([Xf, H])
    rr = np.linalg.matrix_rank
    pr, pf = rr(Xr), rr(Xf)
    rss = lambda X: float(((yy - X @ np.linalg.pinv(X) @ yy) ** 2).sum())
    Rr, Rf = rss(Xr), rss(Xf)
    d1, d2 = pf - pr, len(sel) - pf
    F = ((Rr - Rf) / d1) / (Rf / d2)
    return {"F": F, "df1": d1, "df2": d2, "p": fsf(F, d1, d2), "n": len(sel)}


def main():
    rows = t.load()
    out = {"note": "EXPLORATORY, not preregistered", "observed": {}, "calibration": {}}
    rng = np.random.default_rng(6930)
    for a in [a for a in t.ATTRS if a != "A2_headwear_type"]:
        Y, pr = t.matrix(rows, a)
        out["observed"][a] = {"pooled_slopes": lackfit(rows, Y[:, 0], pr), "page_slopes": lackfit(rows, Y[:, 0], pr, True)}
        cal = {}
        for mode in ("entry", "flow", "height"):
            h1 = []; h2 = []
            for _ in range(200):
                ys = t.simulate_attr(rows, a, pr, rng, mode)[:, 0]
                h1.append(lackfit(rows, ys, pr)["p"] < 0.05); h2.append(lackfit(rows, ys, pr, True)["p"] < 0.05)
            cal[mode] = {"pooled_slopes": float(np.mean(h1)), "page_slopes": float(np.mean(h2))}
        out["calibration"][a] = cal
        print(a, cal, flush=True)
    json.dump(out, open(lib69.R69 / "lackfit_exploratory.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
