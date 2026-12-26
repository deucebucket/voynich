"""Shuffle and permutation nulls that keep every draw (README method rule 10).

    from lib_r10 import nulls as N
    res = N.run_null(stat, frame_or_tokens, kind="within_page")          # 200 seeds by default
    res = N.permutation_test(stat, data, labels, n_perm=1000)             # label permutation, p-value

Every result is a dict (or {name: dict} when the statistic returns a dict) with:
    observed, null_mean, null_sd, z, ratio, diff, null_min, null_max,
    p_emp (empirical, (1 + #as-extreme) / (n + 1)), p_floor (1 / (n + 1)), direction,
    n_seeds (= len(null_values)), null_kind, seed0, null_values (every draw, in seed order)
This is the shape tools/ledger reads: observed + null_mean + null_sd + n_seeds is a Numbers record,
and the null_values list next to them becomes a Null Draws set (10 to 5,000 draws per list).

Defaults: N_SEEDS = 200 shuffle seeds for a main statistic, N_PERM = 1000 permutations for any p-value.
Fewer draws are allowed (self-tests, CI) but the result then carries "below_rule10": true, and
results.validate() refuses to write it unless the run is declared a pilot.

Input may be a token list (statistic takes tokens; draws via lib10.shuffle_tokens, so the null is
bit-identical to lib10.null_dist with the same seeds) or a frame.Frame (statistic takes a Frame;
draws via Frame.permuted, much faster).  `pool` is an optional multiprocessing pool; the statistic
must then be a module-level function.
"""
import math

import numpy as np

from . import paths
from .frame import Frame

N_SEEDS = 200
N_PERM = 1000
MIN_CONTROL_SEEDS = 30
DIRECTIONS = ("greater", "less", "two-sided")


def _as_dict(v):
    return v if isinstance(v, dict) else {"value": v}


def empirical_p(observed, values, direction="greater"):
    """(1 + number of draws at least as extreme) / (n + 1).  two-sided: distance from the null mean."""
    v = np.asarray(values, dtype=np.float64)
    v = v[np.isfinite(v)]
    n = len(v)
    if n == 0 or observed is None or not math.isfinite(observed):
        return None
    if direction == "greater":
        k = int(np.sum(v >= observed))
    elif direction == "less":
        k = int(np.sum(v <= observed))
    elif direction == "two-sided":
        m = float(v.mean())
        k = int(np.sum(np.abs(v - m) >= abs(observed - m)))
    else:
        raise ValueError(f"direction must be one of {DIRECTIONS}")
    return (1 + k) / (n + 1)


def p_from_z(z, direction="greater"):
    """Normal-approximation p-value from a z score (parametric; reported next to p_emp as p_z, never in
    place of it).  Needed when a Holm family is so large that 1 / (n + 1) cannot reach alpha / m."""
    if z is None or not math.isfinite(z):
        return None
    up = 0.5 * math.erfc(z / math.sqrt(2))
    if direction == "greater":
        return up
    if direction == "less":
        return 1.0 - up
    return min(1.0, math.erfc(abs(z) / math.sqrt(2)))


def draws_for_holm(m, alpha=0.05):
    """Smallest number of null draws whose empirical p floor 1 / (n + 1) is below alpha / m, i.e. the draws
    a Holm family of m tests needs before its smallest p can pass at all."""
    return int(math.ceil(m / alpha))


def summarize(observed, values, direction="greater", kind=None, seed0=None, min_draws=N_SEEDS):
    """The standard null record from an observed value and its draws."""
    vals = [float(x) if x is not None and math.isfinite(float(x)) else None for x in values]
    fin = np.array([x for x in vals if x is not None], dtype=np.float64)
    obs = float(observed) if observed is not None and math.isfinite(float(observed)) else None
    n = len(fin)
    mean = float(fin.mean()) if n else None
    sd = float(fin.std(ddof=1)) if n > 1 else None
    out = {
        "observed": obs, "null_mean": mean, "null_sd": sd,
        "z": (obs - mean) / sd if (obs is not None and sd and sd > 1e-12) else None,
        "ratio": obs / mean if (obs is not None and mean is not None and abs(mean) > 1e-12) else None,
        "diff": obs - mean if (obs is not None and mean is not None) else None,
        "null_min": float(fin.min()) if n else None, "null_max": float(fin.max()) if n else None,
        "p_emp": empirical_p(obs, fin, direction) if obs is not None else None,
        "p_floor": 1.0 / (n + 1) if n else None,
        "p_z": None,
        "direction": direction, "n_seeds": len(vals), "n_finite": n,
        "null_kind": kind, "seed0": seed0,
        "saturated": bool(n and sd is not None and sd <= 1e-12),
        "below_rule10": len(vals) < min_draws,
        "null_values": vals,
    }
    out["p_z"] = p_from_z(out["z"], direction)
    return out


def _token_worker(args):
    stat_fn, tokens, kind, seed = args
    L = paths.ensure_lib10()
    return _as_dict(stat_fn(L.shuffle_tokens(tokens, kind, seed)))


def _frame_worker(args):
    stat_fn, F, kind, seed = args
    return _as_dict(stat_fn(F.permuted(kind, seed)))


def draws(stat_fn, data, kind="within_page", n_seeds=N_SEEDS, seed0=1000, pool=None):
    """(observed dict, list of per-seed dicts).  Seeds are seed0, seed0 + 1, ... (fixed)."""
    obs = _as_dict(stat_fn(data))
    worker = _frame_worker if isinstance(data, Frame) else _token_worker
    jobs = [(stat_fn, data, kind, seed0 + s) for s in range(n_seeds)]
    rows = pool.map(worker, jobs) if pool is not None else [worker(j) for j in jobs]
    return obs, rows


def run_null(stat_fn, data, kind="within_page", n_seeds=N_SEEDS, seed0=1000, pool=None,
             direction="greater", min_draws=N_SEEDS):
    """Statistic vs its own-shuffle null, every draw kept.  Returns a record, or {name: record} when the
    statistic returns a dict.  direction may be a dict {name: direction}."""
    obs, rows = draws(stat_fn, data, kind, n_seeds, seed0, pool)
    out = {}
    for k, v in obs.items():
        d = direction.get(k, "greater") if isinstance(direction, dict) else direction
        out[k] = summarize(v, [r.get(k) for r in rows], d, kind, seed0, min_draws)
    return out["value"] if list(out) == ["value"] else out


def permute_labels(labels, seed, blocks=None):
    """Seeded permutation of a label array, optionally only inside blocks (same block id)."""
    labels = np.asarray(labels)
    rng = np.random.default_rng(seed)
    if blocks is None:
        return labels[rng.permutation(len(labels))]
    blocks = np.asarray(blocks)
    order = np.lexsort((rng.random(len(labels)), blocks))
    base = np.lexsort((np.arange(len(labels)), blocks))
    out = labels.copy()
    out[base] = labels[order]
    return out


def permutation_test(stat_fn, data, labels, n_perm=N_PERM, seed0=7000, blocks=None, direction="greater",
                     min_draws=N_PERM):
    """stat_fn(data, labels) -> float or dict.  Labels are permuted (inside `blocks` if given) n_perm
    times; every permuted statistic is kept.  Returns records as run_null (null_kind "label_permutation")."""
    obs = _as_dict(stat_fn(data, np.asarray(labels)))
    rows = [_as_dict(stat_fn(data, permute_labels(labels, seed0 + s, blocks))) for s in range(n_perm)]
    out = {}
    for k, v in obs.items():
        d = direction.get(k, "greater") if isinstance(direction, dict) else direction
        out[k] = summarize(v, [r.get(k) for r in rows], d, "label_permutation", seed0, min_draws)
    return out["value"] if list(out) == ["value"] else out


def holm(pvals):
    """Holm step-down adjusted p-values, same order as input; None entries stay None."""
    idx = [i for i, p in enumerate(pvals) if p is not None]
    m = len(idx)
    adj = [None] * len(pvals)
    running = 0.0
    for rank, i in enumerate(sorted(idx, key=lambda i: pvals[i])):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        adj[i] = running
    return adj
