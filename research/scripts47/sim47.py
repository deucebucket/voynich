#!/usr/bin/env python3
"""Round 47 hybrid simulators: round-37 best families + explicit LINE rules
(prereg scripts47/PREREG47_LINE_HYBRIDS.md, Part B).

make(name, seed) -> token list on the voynich_running 10b skeleton.
Rules: E margin abbreviation, M positional line-end marker (control), O line-start opener,
W within-line self-citation, GSC grille vocabulary + self-citation copying, P paragraph opener.
"""
import random, collections
import numpy as np
import common47 as C47
import sim37 as S

C = C47.C
L = C.L
MARK_P_M = 0.875   # Voynich line-final m : (m + g) proportion (631 : 90)


def skeleton():
    return S.skeleton()


def _lines():
    if "lines47" not in S._CACHE:
        voy = skeleton()
        S._CACHE["lines47"] = [(idx, sum(len(voy[i]["u"]) for i in idx) + len(idx) - 1) for idx in L.groups(voy, "ln")]
    return S._CACHE["lines47"]


def opener_dist():
    """Voynich line-initial excess over line-middle, first unit, non-paragraph-initial lines."""
    if "opener47" in S._CACHE:
        return S._CACHE["opener47"]
    voy = skeleton()
    first, mid = collections.Counter(), collections.Counter()
    for idx, _ in _lines():
        if len(idx) < 3 or voy[idx[0]]["pi"]:
            continue
        first[voy[idx[0]]["u"][0]] += 1
        for i in idx[1:-1]:
            mid[voy[i]["u"][0]] += 1
    nf, nm = sum(first.values()), sum(mid.values())
    w = {u: c - nf * mid[u] / nm for u, c in first.items() if not u.startswith("@")}
    w = {u: x for u, x in w.items() if x > 0}
    units = sorted(w, key=lambda u: -w[u])
    S._CACHE["opener47"] = (units, [w[u] for u in units])
    return S._CACHE["opener47"]


def _mark(rng):
    return "m" if rng.random() < MARK_P_M else "g"


def rule_O(tokens, rng, q=0.5):
    units, wts = opener_dist()
    for idx, _ in _lines():
        t = tokens[idx[0]]
        if t["pi"] or rng.random() >= q:
            continue
        o = rng.choices(units, weights=wts)[0]
        u = list(t["u"])
        u = [o] + u if (rng.random() < 0.5 or len(u) < 2) else [o] + u[1:]
        t["u"], t["w"] = u, "".join(u)
    return tokens


def e_decisions(tokens, tol):
    """For each line: (room, abbreviate?) under the margin rule."""
    out = []
    for idx, cap in _lines():
        pre = sum(len(tokens[i]["u"]) for i in idx[:-1]) + len(idx) - 1
        room = cap + tol - pre
        out.append((idx, room, len(tokens[idx[-1]]["u"]) > room))
    return out


def rule_E(tokens, rng, tol=0):
    n = 0
    for idx, room, ab in e_decisions(tokens, tol):
        if not ab:
            continue
        t = tokens[idx[-1]]
        u = list(t["u"])
        k = max(1, room - 1)
        u = (u[:k] if len(u) >= 2 else []) + [_mark(rng)]
        t["u"], t["w"] = u, "".join(u)
        n += 1
    return tokens, n / len(_lines())


def rule_M(tokens, rng, rate):
    for idx, _ in _lines():
        if rng.random() >= rate:
            continue
        t = tokens[idx[-1]]
        u = list(t["u"])
        u = (u[:-1] if len(u) >= 2 else []) + [_mark(rng)]
        t["u"], t["w"] = u, "".join(u)
    return tokens


def copy_tokens(toks):
    return [dict(t, u=list(t["u"])) for t in toks]


# ------------------------------------------------------------------ new generators
def sc_within(seed, p_fresh=0.10):
    """F3 variant: copy pool = words already on the current line (previous line if empty)."""
    rng = random.Random(seed)
    voy = skeleton()
    out = [None] * len(voy)
    cur_pg, prev = None, []
    for idx, _ in _lines():
        pg = voy[idx[0]]["pg"]
        if pg != cur_pg:
            cur_pg, prev = pg, []
        written = []
        for i in idx:
            pool = written or prev
            if not pool or rng.random() < p_fresh:
                w = S.fresh_word(rng)
            else:
                w = list(rng.choice(pool))
                for _ in range(1 if rng.random() < 0.7 else 2):
                    w = S.edit(rng, w)
            w = w or S.fresh_word(rng)
            out[i] = w
            written.append(w)
        prev = written
    return S.lay(out)


def gsc(seed, k=3, p_fresh=0.30, opener=False, R=40):
    """Grille vocabulary (one R-row table per section x Currier cell, step 1) for fresh words,
    otherwise the F3 line-lookback self-citation generator."""
    rng = random.Random(seed)
    voy = skeleton()
    tables, ptr = {}, {}

    def grille_word(t):
        key = (t.get("se"), t.get("cu"))
        if key not in tables:
            tables[key] = S._table(rng, R)
            ptr[key] = rng.randrange(R)
        rows, d1, d2 = tables[key]
        r = ptr[key]
        ptr[key] = (r + 1) % R
        u = list(rows[r][0]) + list(rows[(r + d1) % R][1]) + list(rows[(r + d2) % R][2])
        return u or list(rows[(r + d2) % R][2]) or ["y"]

    out = [None] * len(voy)
    cur_pg, page_lines = None, []
    for idx, _ in _lines():
        pg = voy[idx[0]]["pg"]
        if pg != cur_pg:
            cur_pg, page_lines = pg, []
        written = []
        for i in idx:
            src = [w for ln in page_lines[-k:] for w in ln]
            if not page_lines or rng.random() < p_fresh:
                w = grille_word(voy[i])
            else:
                pool = src or written
                if not pool:
                    w = grille_word(voy[i])
                else:
                    w = list(rng.choice(pool))
                    for _ in range(1 if rng.random() < 0.7 else 2):
                        w = S.edit(rng, w)
            if opener and voy[i]["pi"]:
                g = rng.choices(["p", "t", "k", "f"], weights=[0.4, 0.3, 0.2, 0.1])[0]
                w = [g] + (w[1:] if rng.random() < 0.5 and len(w) >= 3 else w)
            w = w or grille_word(voy[i])
            out[i] = w
            written.append(w)
        page_lines.append(written)
    return S.lay(out)


# ------------------------------------------------------------------ settings
BASE37 = {"F1": "t9_bede", "F2": "abbr_heavy", "F3": "sc_k3", "F4": "grille_R40_cell"}

# name, base family label, line-rule label, base generator, rules, tol
SETTINGS = [
    ("t9_bede_E", "F1", "E", "t9_bede", "E", 0),
    ("t9_bede_EO", "F1", "EO", "t9_bede", "OE", 0),
    ("abbr_heavy_E", "F2", "E", "abbr_heavy", "E", 0),
    ("abbr_heavy_EO", "F2", "EO", "abbr_heavy", "OE", 0),
    ("sc_k3_E", "F3", "E", "sc_k3", "E", 0),
    ("sc_k3_EO", "F3", "EO", "sc_k3", "OE", 0),
    ("sc_k3_MO", "F3", "MO", "sc_k3", "OM", 0),
    ("sc_within", "F3", "W", "sc_within", "", 0),
    ("sc_within_EO", "F3", "WEO", "sc_within", "OE", 0),
    ("grille_cell_E", "F4", "E", "grille_R40_cell", "E", 0),
    ("grille_cell_EO", "F4", "EO", "grille_R40_cell", "OE", 0),
    ("gsc", "GSC", "none", "gsc", "", 0),
    ("gsc_EO", "GSC", "EO", "gsc", "OE", 0),
    ("gsc_MO", "GSC", "MO", "gsc", "OM", 0),
    ("gsc_EO_t2", "GSC", "EO", "gsc", "OE", 2),
    ("gsc_P_EO", "GSC", "PEO", "gsc_P", "OE", 0),
]
INDEX = {s[0]: i for i, s in enumerate(SETTINGS)}
FAMILY = {s[0]: s[1] for s in SETTINGS}
RULE = {s[0]: s[2] for s in SETTINGS}
for _f, _n in BASE37.items():
    FAMILY[_n] = _f
    RULE[_n] = "none"


def gen_seed(name, seed):
    return 47000 + 100 * INDEX[name] + seed


def base_corpus(base, name, seed):
    if base in S.INDEX:
        return copy_tokens(S.make(base, seed))      # round-37 corpus, same seed
    g = gen_seed(name, seed)
    if base == "sc_within":
        return sc_within(g)
    if base == "gsc":
        return gsc(g)
    if base == "gsc_P":
        return gsc(g, opener=True)
    raise ValueError(base)


def make(name, seed, info=None):
    if name in S.INDEX:          # a round-37 base setting
        return S.make(name, seed)
    _, fam, rule, base, rules, tol = SETTINGS[INDEX[name]]
    toks = base_corpus(base, name, seed)
    rng = random.Random(gen_seed(name, seed) * 7 + 1)
    for r in rules:
        if r == "O":
            toks = rule_O(toks, rng)
        elif r == "E":
            toks, rate = rule_E(toks, rng, tol)
            if info is not None:
                info["e_rate"] = rate
        elif r == "M":
            # same rate as E would have on this base corpus (after O), regardless of room
            ref = copy_tokens(toks)
            _, rate = rule_E(ref, random.Random(0), tol)
            toks = rule_M(toks, rng, rate)
            if info is not None:
                info["m_rate"] = rate
    return toks
