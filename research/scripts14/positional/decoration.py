"""Test 2c: are paragraph-first once-only words 'decorated' variants of common words?

Front-edit flags for a once-only word with units u:
    del   u[1:] is a type with count >= COMMON (a bench gallows such as `pch` may also
          reduce to `ch`)
    sub   some type with count >= COMMON has the same units except the first
    front del or sub
    edit  one edit (anywhere) from a type with count >= FREQUENT
Comparison: once-only words of the same unit length drawn from the rest of the text.
De-decoration: enriched initial glyphs are removed from paragraph-first words and the
corpus is recounted (strict = deletion only; generous = deletion, else the commonest
first-glyph substitution that yields an existing type).
"""
import random
from collections import Counter, defaultdict

import numpy as np

from .criteria import N_PERM, SEED0

COMMON = 5
FREQUENT = 10
ENRICH_MIN_SHARE = 0.03
ENRICH_RATIO = 5.0


def _bench(u0):
    return len(u0) > 2 and u0.endswith("ch")


def _type_tables(tokens):
    cnt = Counter(tuple(t["u"]) for t in tokens)
    tails = defaultdict(list)
    for u, c in cnt.items():
        tails[u[1:]].append((u[0], c))
    freq = {u for u, c in cnt.items() if c >= FREQUENT}
    del_f = {u[:i] + u[i + 1:] for u in freq for i in range(len(u))}
    sub_f = {(i, u[:i] + u[i + 1:]) for u in freq for i in range(len(u))}
    return cnt, tails, freq, del_f, sub_f


def _flags(u, tabs):
    cnt, tails, freq, del_f, sub_f = tabs
    u = tuple(u)
    d = len(u) >= 2 and (cnt.get(u[1:], 0) >= COMMON
                         or (_bench(u[0]) and cnt.get(("ch",) + u[1:], 0) >= COMMON))
    s = any(f != u[0] and c >= COMMON for f, c in tails.get(u[1:], ()))
    e = (u in del_f or any(u[:i] + u[i + 1:] in freq for i in range(len(u)))
         or any((i, u[:i] + u[i + 1:]) in sub_f for i in range(len(u))))
    return d, s, d or s, e


def enriched_glyphs(tokens):
    """Initial units with >= 3% of paragraph-first words and >= 5x their overall
    word-initial share.  Returns {unit: (share at paragraph start, overall share)}."""
    allc = Counter(t["u"][0] for t in tokens)
    pic = Counter(t["u"][0] for t in tokens if t["pi"])
    n, npi = len(tokens), sum(pic.values())
    out = {}
    for g, c in pic.items():
        ps, os_ = c / npi, allc[g] / n
        if ps >= ENRICH_MIN_SHARE and ps >= ENRICH_RATIO * os_:
            out[g] = (ps, os_)
    return out


def dedecorate(tokens, glyphs, generous=False):
    """Copy of tokens with the enriched initial glyph removed from paragraph-first
    words (see module docstring)."""
    cnt = Counter(tuple(t["u"]) for t in tokens)
    tails = defaultdict(list)
    for u, c in cnt.items():
        tails[u[1:]].append((c, u[0]))
    out = []
    for t in tokens:
        t = dict(t)
        u = t["u"]
        if t["pi"] and u[0] in glyphs and len(u) >= 2:
            new = (["ch"] if _bench(u[0]) else []) + list(u[1:])
            if generous and cnt.get(tuple(new), 0) == 0:
                alts = sorted((c, f) for c, f in tails.get(tuple(u[1:]), ()) if f != u[0])
                if alts:
                    new = [alts[-1][1]] + list(u[1:])
            t["u"], t["w"] = new, "".join(new)
        out.append(t)
    return out


def _once_share(tokens, pred):
    cnt = Counter(t["w"] for t in tokens)
    sel = [cnt[t["w"]] == 1 for t in tokens if pred(t)]
    return sum(sel) / len(sel) if sel else float("nan")


def decoration_test(tokens, n_perm=N_PERM, seed0=SEED0):
    tabs = _type_tables(tokens)
    wc = Counter(t["w"] for t in tokens)
    hap = [i for i, t in enumerate(tokens) if wc[t["w"]] == 1]
    fl = {i: _flags(tokens[i]["u"], tabs) for i in hap}
    target = [i for i in hap if tokens[i]["pi"]]
    rest = defaultdict(list)
    for i in hap:
        if not tokens[i]["pi"]:
            rest[len(tokens[i]["u"])].append(i)
    lens = sorted(rest)
    names = ["del", "sub", "front", "edit"]

    def rates(idx):
        if not idx:
            return [float("nan")] * 4
        return [sum(fl[i][k] for i in idx) / len(idx) for k in range(4)]

    real = rates(target)
    rng = random.Random(seed0)
    rows = []
    for _ in range(n_perm):
        draw = []
        for i in target:
            ln_ = len(tokens[i]["u"])
            if ln_ not in rest:
                ln_ = min(lens, key=lambda x: abs(x - ln_))
            draw.append(rng.choice(rest[ln_]))
        rows.append(rates(draw))
    rows = np.array(rows)
    res = {"n_target": len(target), "n_hapax": len(hap)}
    for k, nm in enumerate(names):
        sd = float(rows[:, k].std(ddof=1)) if len(target) else 0.0
        res[nm] = {"real": real[k], "null_mean": float(rows[:, k].mean()) if len(target) else None,
                   "null_sd": sd, "z": (real[k] - float(rows[:, k].mean())) / sd if sd > 1e-12 else None}
    for nm, pred in (("line_first_nonpi", lambda t: t["li"] and not t["pi"]),
                     ("line_last", lambda t: t["lf"] and not t["li"]),
                     ("interior", lambda t: not t["li"] and not t["lf"])):
        res["hapax_" + nm] = dict(zip(names, rates([i for i in hap if pred(tokens[i])])))

    glyphs = enriched_glyphs(tokens)
    res["enriched_glyphs"] = {g: {"pi_share": a, "overall_share": b} for g, (a, b) in sorted(glyphs.items())}
    is_pi = lambda t: t["pi"]
    raw = _once_share(tokens, is_pi)
    base = _once_share(tokens, lambda t: t["li"] and not t["pi"])
    res["once_pi_raw"] = raw
    res["once_line_first_nonpi"] = base
    res["once_overall"] = _once_share(tokens, lambda t: True)
    res["pi_with_enriched_glyph"] = (sum(1 for t in tokens if t["pi"] and t["u"][0] in glyphs)
                                     / max(1, sum(1 for t in tokens if t["pi"])))
    for mode, gen in (("strict", False), ("generous", True)):
        dd = dedecorate(tokens, glyphs, generous=gen)
        v = _once_share(dd, is_pi)
        res[f"once_pi_dedecorated_{mode}"] = v
        res[f"excess_removed_{mode}"] = (raw - v) / (raw - base) if raw - base > 1e-9 else None
    # what the same glyphs do away from paragraph starts
    non = [t for t in tokens if not t["pi"] and t["u"][0] in glyphs]
    res["enriched_glyph_elsewhere"] = {
        "n": len(non),
        "once": sum(wc[t["w"]] == 1 for t in non) / len(non) if non else None}
    return res
