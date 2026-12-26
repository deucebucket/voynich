"""Positive controls as power curves, and sample sizes for 90% power (README method rule 10).

    from lib_r10 import power as P
    curve = P.power_curve(plant, detect, base, effects=(0.10, 0.25, 0.50, 1.00), n_seeds=30)
    P.n_for_power_from_pilot(z_pilot=3.1, n_pilot=120)           # items needed for 90% power
    P.n_for_power_proportions(0.15, 0.25)                         # per group, two-sided alpha 0.05

power_curve: for every effect size e and seed s, `plant(base, e, seed)` returns a planted copy of the base
data and `detect(planted, seed)` returns True/False (or a dict with "detected" and optionally "stat").
Effect 0 is always run as well (plant(base, 0.0, seed); the planter must return an unplanted re-draw or
the base itself): its detection rate is the false-positive rate.  `negatives` (name -> data) are run
through detect() on the same seeds and give one false-positive rate each.  Nothing is pooled across
effects or controls, and every per-seed outcome is returned.

A curve is "certified" at an effect only if the detection rate is >= target (default 0.9) on >= 30 seeds;
the smallest such effect is min_detectable_effect.  The false-positive rate must be <= fpr_max (default
0.10, on the same seeds) for the curve to count.  These are reported, never used to pick a run.
"""
import math
from statistics import NormalDist

MIN_SEEDS = 30
TARGET_POWER = 0.90
_ND = NormalDist()


def wilson(k, n, z=1.959964):
    """Wilson 95% interval for k successes in n."""
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def _outcome(r):
    if isinstance(r, dict):
        return bool(r["detected"]), r.get("stat")
    return bool(r), None


def _run(detect, data_fn, seeds):
    det, stats = [], []
    for s in seeds:
        d, st = _outcome(detect(data_fn(s), s))
        det.append(d)
        stats.append(st)
    return det, stats


def _row(effect, seeds, det, stats):
    k, n = sum(det), len(det)
    lo, hi = wilson(k, n)
    row = {"effect": effect, "n_seeds": n, "detected": k, "rate": k / n if n else None,
           "wilson_lo": lo, "wilson_hi": hi, "seeds": list(seeds), "detected_by_seed": det}
    if any(s is not None for s in stats):
        row["planted_stat"] = [None if s is None else float(s) for s in stats]
    return row


def power_curve(plant, detect, base, effects, n_seeds=MIN_SEEDS, seed0=30000, negatives=None,
                target=TARGET_POWER, fpr_max=0.10):
    """Detection rate per effect size (with effect 0 = false-positive rate) over n_seeds seeds each."""
    seeds = range(seed0, seed0 + n_seeds)
    rows = []
    for e in [0.0] + [float(x) for x in effects if float(x) != 0.0]:
        det, stats = _run(detect, lambda s, e=e: plant(base, e, s), seeds)
        rows.append(_row(e, seeds, det, stats))
    fp = rows[0]
    neg = {}
    for name, data in (negatives or {}).items():
        det, stats = _run(detect, lambda s, d=data: d, seeds)
        neg[name] = _row(None, seeds, det, stats)
    certified = [r["effect"] for r in rows[1:] if r["n_seeds"] >= MIN_SEEDS and r["rate"] >= target]
    fpr_ok = fp["rate"] <= fpr_max and all(v["rate"] <= fpr_max for v in neg.values())
    return {"target_power": target, "fpr_max": fpr_max, "n_seeds": n_seeds, "seed0": seed0,
            "curve": rows[1:], "false_positive": fp, "negatives": neg,
            "min_detectable_effect": min(certified) if certified and fpr_ok else None,
            "fpr_ok": fpr_ok, "below_rule10": n_seeds < MIN_SEEDS}


# ------------------------------------------------------------------ sample size for 90% power
def _za(alpha, two_sided):
    return _ND.inv_cdf(1 - alpha / 2) if two_sided else _ND.inv_cdf(1 - alpha)


def n_for_power_from_pilot(z_pilot, n_pilot, power=TARGET_POWER, alpha=0.05, two_sided=True):
    """Items needed for `power` when a pilot of n_pilot items gave z_pilot, assuming z grows with sqrt(n)
    (a fixed effect measured with sd/sqrt(n) noise):  n = n_pilot * ((z_alpha + z_power) / z_pilot)^2.
    Returns {"n": int, ...}.  A pilot z near 0 gives n = inf (no effect worth powering)."""
    za, zb = _za(alpha, two_sided), _ND.inv_cdf(power)
    if not z_pilot:
        return {"n": math.inf, "z_alpha": za, "z_power": zb, "rule": "pilot z is 0"}
    n = n_pilot * ((za + zb) / abs(z_pilot)) ** 2
    return {"n": int(math.ceil(n)), "z_alpha": za, "z_power": zb, "n_pilot": n_pilot, "z_pilot": z_pilot,
            "power": power, "alpha": alpha, "two_sided": two_sided,
            "rule": "n = n_pilot * ((z_alpha + z_power) / z_pilot)^2"}


def n_for_power_mean(delta, sd, power=TARGET_POWER, alpha=0.05, two_sided=True, groups=1):
    """n per group to detect a mean shift `delta` with per-item sd `sd` (one-sample when groups=1,
    two independent equal groups when groups=2): n = k * ((z_a + z_b) * sd / delta)^2, k = groups."""
    za, zb = _za(alpha, two_sided), _ND.inv_cdf(power)
    n = groups * ((za + zb) * sd / abs(delta)) ** 2
    return {"n": int(math.ceil(n)), "per": "group" if groups == 2 else "sample", "z_alpha": za, "z_power": zb}


def n_for_power_proportions(p0, p1, power=TARGET_POWER, alpha=0.05, two_sided=True):
    """n per group to tell two proportions apart (normal approximation, pooled variance under H0)."""
    za, zb = _za(alpha, two_sided), _ND.inv_cdf(power)
    pbar = (p0 + p1) / 2
    num = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p0 * (1 - p0) + p1 * (1 - p1))) ** 2
    n = num / (p1 - p0) ** 2
    return {"n": int(math.ceil(n)), "per": "group", "p0": p0, "p1": p1, "z_alpha": za, "z_power": zb}


def n_for_power_from_curve(curve_by_n, target=TARGET_POWER):
    """Smallest n whose simulated detection rate reaches target: curve_by_n = {n: rate} or a list of
    power_curve()["curve"]-like rows with an "n" key.  None if no n reaches it."""
    items = curve_by_n.items() if isinstance(curve_by_n, dict) else [(r["n"], r["rate"]) for r in curve_by_n]
    ok = sorted(n for n, r in items if r is not None and r >= target)
    return ok[0] if ok else None
