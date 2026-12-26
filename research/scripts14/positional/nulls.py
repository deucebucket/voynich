"""Shuffle nulls.  The lib10 kinds go through lib10.null_dist; the kinds added here
use the same summary (lib10._summ) and the same seeds.

  within_paragraph     permute words inside each paragraph
  same_line_position   permute words among tokens of the same page in the same
                       line-position class (line-first / line-last / interior)
  within_section       permute words among all tokens of the same section (Voynich;
                       equals `global` where there are no sections)
  pi_swap_section      only paragraph-first words move, among paragraph starts of the
                       same section
"""
import random
from collections import defaultdict

from .common import L, par_ids
from .criteria import N_SEEDS, SEED0

CUSTOM = ("within_paragraph", "same_line_position", "within_section", "pi_swap_section")


def _keys(tokens, kind):
    if kind == "within_paragraph":
        pid = par_ids(tokens)
        return [None if p is None else (t["pg"], p) for t, p in zip(tokens, pid)]
    if kind == "same_line_position":
        return [(t["pg"], "I" if t["li"] else ("F" if t["lf"] else "M")) for t in tokens]
    if kind == "within_section":
        return [("se", t.get("se")) for t in tokens]
    if kind == "pi_swap_section":
        return [("se", t.get("se")) if t["pi"] else None for t in tokens]
    raise ValueError(kind)


def shuffle(tokens, kind, seed):
    """Seeded shuffle; positions and metadata stay, (w, u) move.  Key None = fixed."""
    if kind in L.NULL_KINDS:
        return L.shuffle_tokens(tokens, kind, seed)
    rng = random.Random(seed)
    out = [dict(t) for t in tokens]
    blocks = defaultdict(list)
    for i, k in enumerate(_keys(tokens, kind)):
        if k is not None:
            blocks[k].append(i)
    for idxs in blocks.values():
        perm = idxs[:]
        rng.shuffle(perm)
        for i, j in zip(idxs, perm):
            out[i]["w"], out[i]["u"] = tokens[j]["w"], tokens[j]["u"]
    return out


def _worker(args):
    stat_fn, tokens, kind, seed = args
    return stat_fn(shuffle(tokens, kind, seed))


def against(stat_fn, tokens, kinds, pool, n_seeds=N_SEEDS, seed0=SEED0):
    """stat_fn: tokens -> {name: float}, module-level.  Returns
    {kind: {name: {real, null_mean, null_sd, z, ratio, diff, ...}}}."""
    out = {}
    real = None
    for kind in kinds:
        if kind in L.NULL_KINDS:
            out[kind] = L.null_dist(stat_fn, tokens, kind, n_seeds=n_seeds, seed0=seed0, pool=pool)
            continue
        if real is None:
            real = stat_fn(tokens)
        rows = pool.map(_worker, [(stat_fn, tokens, kind, seed0 + s) for s in range(n_seeds)])
        res = {}
        for k, rv in real.items():
            s = L._summ(rv, [r[k] for r in rows])
            s.update({"kind": kind, "n_seeds": n_seeds})
            res[k] = s
        out[kind] = res
    return out
