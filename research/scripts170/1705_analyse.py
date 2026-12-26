#!/usr/bin/env python3
"""Round 170 Arm A analysis: Cochran Q per metric, V-RECUT gamma null, Holm, controls, power gate, constraint verdicts.
Design: PREREG170 section 3.  Reads data170/sets/*.json, writes results170/arm_a_summary.json.
"""
import glob
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib170 as X  # noqa: E402

SETS = X.SETS


def load(fam):
    out = {}
    for f in sorted(glob.glob(str(SETS / f"{fam}_*.json"))):
        d = json.load(open(f))
        out[d["seed"]] = d
    return out


def gammainc_q(a, x):
    """Regularised upper incomplete gamma Q(a, x) (Numerical Recipes series / continued fraction)."""
    if x <= 0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(1000):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-14:
                break
        return 1.0 - s * math.exp(-x + a * math.log(x) - gln)
    b = x + 1 - a
    c = 1e300
    d = 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


class Gam:
    def __init__(self, xs):
        xs = np.asarray(xs, float)
        m, v = float(xs.mean()), float(xs.var(ddof=1))
        self.k = m * m / v if v > 0 else 1.0
        self.th = v / m if m > 0 else 1.0

    def sf(self, x):
        return gammainc_q(self.k, x / self.th)

    def q(self, p):                          # upper-tail quantile by bisection
        lo, hi = 0.0, 1e6
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if self.sf(mid) > p:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out = [0.0] * len(ps)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        out[i] = run
    return out


def qs_of(d):
    return X.q_all(d["hands"])


def flag_set(qs, gams):
    """p per metric (gamma upper tail), Holm over the metrics present; returns {metric: (p, p_holm)}."""
    ms = [m for m in X.METRICS if m in qs and m in gams]
    ps = [gams[m].sf(qs[m]["Q"]) for m in ms]
    ph = holm(ps)
    return {m: (p, h) for m, p, h in zip(ms, ps, ph)}


def main():
    recut, real = load("recut"), load("real")
    seeds = sorted(recut)
    Qr = {s: qs_of(recut[s]) for s in seeds}
    errs = {}
    gams, calib = {}, {}
    for m in X.METRICS:
        a = [Qr[s][m]["Q"] for s in seeds if m in Qr[s] and s < 100]
        b = [Qr[s][m]["Q"] for s in seeds if m in Qr[s] and s >= 100]
        allq = [Qr[s][m]["Q"] for s in seeds if m in Qr[s]]
        if len(a) < 60 or len(allq) < 150:
            continue
        g0 = Gam(a)
        thr = g0.q(0.01)
        calib[m] = {"n_fit": len(a), "n_check": len(b), "exceed_check": (float(np.mean([x > thr for x in b])) if b else None),
                    "mean_Q": float(np.mean(allq)), "sd_Q": float(np.std(allq, ddof=1))}
        calib[m]["calibrated"] = bool(calib[m]["exceed_check"] is not None and calib[m]["exceed_check"] <= 0.04)
        gams[m] = Gam(allq)
    calib_ok = float(np.mean([c["calibrated"] for c in calib.values()])) if calib else float("nan")

    # ---- real
    R = real[0]
    Qreal = qs_of(R)
    fl = flag_set(Qreal, gams)
    # A1 own-scale
    a1 = {}
    for h in X.HANDS:
        rows = R["hands"][h]
        for m in X.METRICS:
            f = [r["fit"].get(m) for r in rows]
            e = [r["eval"].get(m) for r in rows]
            if any(v is None for v in f + e) or m not in R["full"][h]:
                a1.setdefault(m, {})[h] = None
                continue
            tgt = float(np.mean(e))
            sd = math.sqrt(float(np.mean(np.square(np.array(f) - np.array(e)))))
            z = (R["full"][h][m] - tgt) / sd if sd > 0 else float("nan")
            a1.setdefault(m, {})[h] = z
    # ---- controls
    def rates(fam):
        d = load(fam)
        out = {m: 0 for m in X.METRICS}
        n = 0
        nerr = 0
        for s, dd in d.items():
            n += 1
            if any(dd.get("errors", {}).get(h) for h in dd.get("errors", {})):
                nerr += 1
            f = flag_set(qs_of(dd), gams)
            for m, (p, ph) in f.items():
                out[m] += int(ph < 0.05)
        return {"n": n, "n_with_battery_errors": nerr, "flag_rate": {m: out[m] / n for m in out} if n else None}

    ctrl = {fam: rates(fam) for fam in ("latin", "italian", "enc", "timm", "shuf")}
    plants = {fam: rates(fam) for fam in ("ORDER50", "ORDER100", "FORM50", "FORM100", "LINE50", "LINE100", "SPLICE33")}
    recut_fpr = rates("recut")
    layout_rate = {}
    for m in X.METRICS:
        v = [ctrl[f]["flag_rate"][m] for f in ("latin", "italian", "enc") if ctrl[f]["n"] and ctrl[f]["flag_rate"]]
        layout_rate[m] = float(np.mean(v)) if v else None
    powered = {}
    for m in X.METRICS:
        best = max([plants[f]["flag_rate"][m] for f in ("ORDER50", "FORM50", "LINE50", "SPLICE33")
                    if plants[f]["n"] and plants[f]["flag_rate"]] or [0.0])
        full = max([plants[f]["flag_rate"][m] for f in ("ORDER100", "FORM100", "LINE100")
                    if plants[f]["n"] and plants[f]["flag_rate"]] or [0.0])
        powered[m] = {"best_rate_at_half_strength": best, "best_rate_full_strength": full, "POWERED": bool(best >= 27 / 30 and calib.get(m, {}).get("calibrated", False))}
    exceed = set()
    for fam in ("latin", "italian", "enc", "timm"):
        for m, r in ctrl[fam]["flag_rate"].items():
            if r > 2 / 30:
                exceed.add(m)
    # ---- constraint verdicts
    cons = {}
    for c, ms in X.CONSTRAINTS.items():
        rows = []
        verdict = "PER_HAND_INVARIANT"
        why = []
        for m in ms:
            if m not in Qreal or m not in a1 or any(v is None or v != v for v in a1[m].values()):
                rows.append({"metric": m, "status": "NOT_EVALUABLE"})
                verdict = "NOT_EVALUABLE" if verdict == "PER_HAND_INVARIANT" else verdict
                continue
            bad_a1 = [h for h, z in a1[m].items() if abs(z) > 2]
            p, ph = fl[m]
            if not calib[m]["calibrated"]:
                ph = 1.0
            dev = Qreal[m]["dev"]
            hand = X.HANDS[int(np.argmax(np.abs(dev)))]
            flagged = ph < 0.05
            neg_exceed = m in exceed
            if neg_exceed:
                flagged = False          # a negative control flags this metric on its own: A2 not interpretable (BLIND)
            lay = layout_rate.get(m)
            tag = "LAYOUT_CONFOUNDED" if (flagged and lay is not None and lay >= 0.5) else ""
            rows.append({"metric": m, "Q": Qreal[m]["Q"], "p": p, "p_holm": ph, "theta": Qreal[m]["theta"],
                         "se": Qreal[m]["se"], "dev": dev, "hand_named": hand if flagged else None,
                         "A1_z": a1[m], "A1_fail_hands": bad_a1, "A2_flag": bool(flagged), "tag": tag,
                         "layout_flag_rate": lay, "powered": powered[m]["POWERED"], "neg_control_exceeds": neg_exceed})
            if bad_a1 or flagged:
                verdict = "MIXTURE"
                why.append(f"{m}: A1 fail {bad_a1}" if bad_a1 else f"{m}: Q flag, hand {hand} {tag}")
            elif (neg_exceed or not powered[m]["POWERED"]) and verdict == "PER_HAND_INVARIANT":
                verdict = "INVARIANT_UNPROVEN"
        cons[c] = {"verdict": verdict, "why": why, "metrics": rows}
    # gate (iii): shuffled Voynich word-order metrics sit at their null value in every hand
    shuf = load("shuf")
    gate3 = {}
    for m, null in (("wo_res1", 0.0), ("wo_res2", 0.0), ("nwce_pp", 1.0), ("cpl", 1.0)):
        per = {}
        for hi, h in enumerate(X.HANDS):
            th = [qs_of(d)[m]["theta"][hi] for d in shuf.values() if m in qs_of(d)]
            se = [qs_of(d)[m]["se"][hi] for d in shuf.values() if m in qs_of(d)]
            per[h] = {"mean_theta": float(np.mean(th)), "mean_se": float(np.mean(se)), "null": null,
                      "within_2se": bool(abs(np.mean(th) - null) <= 2 * np.mean(se)),
                      "real_theta": Qreal[m]["theta"][hi]}
        gate3[m] = per
    # gate (ii) and (iv)
    gate2 = {}
    for fam in ("latin", "italian", "enc", "timm"):
        fr = ctrl[fam]["flag_rate"]
        ok = [m for m in fr if fr[m] <= 2 / 30]
        gate2[fam] = {"metrics_unflagged_in_28of30": len(ok), "metrics": len(fr),
                      "fraction": len(ok) / len(fr), "exceeders": sorted(m for m in fr if fr[m] > 2 / 30)}
    gate4 = {}
    for fam, ms in (("ORDER100", ("wo_res1", "nwce_pp")), ("FORM100", ("h2", "F1")), ("LINE100", ("closure", "R_ls")),
                    ("SPLICE33", ("h2", "wl"))):
        gate4[fam] = {m: plants[fam]["flag_rate"][m] for m in ms}
    summary = {"gate_ii_neg_controls": gate2, "gate_iii_shuffled": gate3, "gate_iv_plants": gate4, "n_recut": len(seeds), "calibration_check_pass_fraction": calib_ok, "calib": calib,
               "controls": ctrl, "plants": plants, "recut_flag_rate": recut_fpr, "layout_rate": layout_rate,
               "powered": powered, "constraints": cons,
               "real_errors": R["errors"]}
    X.save_json(summary, X.RES / "arm_a_summary.json")
    print("calibration pass fraction", calib_ok)
    for c, v in cons.items():
        print(c, v["verdict"], v["why"])


if __name__ == "__main__":
    main()
