#!/usr/bin/env python3
"""Round 98 library (prereg scripts98/PREREG98_LINE_START_88B.md; #371, #327).

Round 88b: round 88's three-model comparison (spelling rule / selected set / wrap, and combinations)
rerun with
 - the corrected carving: a word-initial lib10 unit dch / tch / sch is split into d|t|s + ch in every
   word at every position (mid-line and line start alike, so the reference and the line start use the
   same carving); word-internal dch/tch/sch, and pch/fch, are left as they are;
 - prefix sets PFX4 = (s, d, t, y) (primary) and PFX6 = (s, d, t, y, o, sh); the FIT rule check
   (first units with line-start / mid-line share ratio > 1.5) is computed and reported;
 - a spelling rule that may act on ANY line-start word (SPELL: stem-specific prefix rates for the
   mapped FIT stems, a residual stem-independent rate for every other bare word), so its prefixed mass
   is not bounded by the bare mass of ten stems (review 3 section 3);
 - round 88's 10-stem rule kept as a planted positive control (SPELL10);
 - per-scope base corpora (the page set of the scored scope), equivalent in distribution to building on
   the full corpus and filtering lines, because every operation and every null acts within page.
All statistics (C, B, S, P, phi, Cs, D, B18, lambda; length matching; R_prereg) are round 88's
(scripts88/880_lib.py), imported, not reimplemented.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, random, pathlib, collections, importlib.util
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
_spec = importlib.util.spec_from_file_location("l88", BASE / "scripts88" / "880_lib.py")
L = importlib.util.module_from_spec(_spec)
sys.modules["l88"] = L
_spec.loader.exec_module(L)
M, K51 = L.M, L.K51
RES = BASE / "results98"
RES.mkdir(exist_ok=True)
NPROC = 2
N_NULL = 30
N_SEEDS = 30
SPLIT = {"dch": ("d", "ch"), "tch": ("t", "ch"), "sch": ("s", "ch")}
PFX4 = ("s", "d", "t", "y")
PFX6 = ("s", "d", "t", "y", "o", "sh")
PFX4_P = ("s", "d", "t", "y")            # letter corpora (natural texts): the same letters
PFX6_P = ("s", "d", "t", "y", "o", "h")  # sh -> h as in round 72/88
PSETS = {"PFX4": (PFX4, PFX4_P), "PFX6": (PFX6, PFX6_P)}
MODELS = ["SPELL", "SET", "WRAP", "SPELL+WRAP", "SET+WRAP"]
is_p, has_at, eligible, shuffle, add_prefix = L.is_p, L.has_at, L.eligible, L.shuffle, L.add_prefix
line_filter, lines_of, ref_counts, fit_r, stems_lm = L.line_filter, L.lines_of, L.ref_counts, L.fit_r, L.stems_lm
score, jdump, spell10, set_scribe, wrap = L.score, L.jdump, L.spell, L.set_scribe, L.wrap


def recarve_units(u):
    u = list(u)
    if u and u[0] in SPLIT:
        u = list(SPLIT[u[0]]) + u[1:]
    return u


def recarve_tokens(tokens):
    return [dict(t, u=recarve_units(t["u"])) for t in tokens]


def voynich_tokens():
    return recarve_tokens(K51.voynich())


def corp_pages(tokens, pages=None):
    """Corp (and its token list) restricted to a page set (None = all pages)."""
    tk = tokens if pages is None else [t for t in tokens if t["pg"] in pages]
    return M.Corp(tk), tk


def quire_pages(tokens, half):
    qp = M.K53.quire_of_page()
    qs = M.K53.FIT_Q if half == "fit" else M.K53.EVAL_Q
    return {t["pg"] for t in tokens if qp.get(t["pg"]) in qs}


def first_unit_rule(c, lf, thr=1.5, min_n=30):
    """FIT rule check: first units (words of >= 2 units, no @) whose line-start share / mid-line share > thr."""
    lines = lines_of(c, lf)
    ls = collections.Counter(c.words[ix[0]][0] for ix in lines if len(c.words[ix[0]]) >= 2)
    md = collections.Counter(c.words[i][0] for ix in lines for i in ix[1:-1] if len(c.words[i]) >= 2)
    nl, nm = sum(ls.values()), sum(md.values())
    tab = {u: {"ls": ls[u], "mid": md[u], "ls_share": ls[u] / nl, "mid_share": md[u] / nm,
               "ratio": (ls[u] / nl) / (md[u] / nm) if md[u] else None}
           for u in set(ls) | set(md) if not u.startswith("@")}
    sel = sorted(u for u, d in tab.items() if d["ls"] >= min_n and (d["ratio"] is None or d["ratio"] > thr))
    return tuple(sel), tab


# ------------------------------------------------------------------ calibration on FIT
def calibrate(c, lf, pfx):
    """Round-88 calibration (SET, SPELL10, LEX-freq, r_u) plus the any-word spelling rule SPELL."""
    cal = L.calibrate(c, None, pfx) if lf is None else _cal88(c, lf, pfx)
    lines = lines_of(c, lf)
    LS = [c.words[ix[0]] for ix in lines]
    MID = [c.words[i] for ix in lines for i in ix[1:-1]]
    N = len(LS)
    mc = ref_counts(LS, MID, pfx, True)
    Mn = sum(mc.values())
    m = lambda w: mc.get(w, 0.0) / Mn  # noqa: E731
    lc = collections.Counter(LS)
    S40 = stems_lm(mc, Mn, N, pfx)
    amap = {}
    for x in S40:
        o_f = lc[x] + sum(lc[(u,) + x] for u in pfx)
        m_f = m(x) + sum(m((u,) + x) for u in pfx)
        if o_f == 0 or m_f <= 0 or m(x) <= 0:
            continue
        sb = m(x) / m_f
        a = {u: max(0.0, lc[(u,) + x] / o_f - m((u,) + x) / m_f) / sb for u in pfx}
        tot = sum(a.values())
        if tot > 1.0:
            a = {u: v / tot for u, v in a.items()}
        a = {u: v for u, v in a.items() if v > 0}
        if a:
            amap[x] = a
    mapped = set(S40)
    # residual stem-independent rate on every other bare word (words whose stem is not one of the S40)
    o_res = {u: sum(n for w, n in lc.items() if is_p(w, pfx) and w[0] == u and w[1:] not in mapped and not has_at(w))
             for u in pfx}
    m_res = {u: sum(v for w, v in mc.items() if is_p(w, pfx) and w[0] == u and w[1:] not in mapped and not has_at(w)) / Mn
             for u in pfx}
    o_bare = sum(n for w, n in lc.items() if not is_p(w, pfx) and w not in mapped and not has_at(w))
    m_bare = sum(v for w, v in mc.items() if not is_p(w, pfx) and w not in mapped and not has_at(w)) / Mn
    o_tot = o_bare + sum(o_res.values())
    m_tot = m_bare + sum(m_res.values())
    res = {}
    if o_tot > 0 and m_tot > 0 and m_bare > 0:
        sb = m_bare / m_tot
        res = {u: max(0.0, o_res[u] / o_tot - m_res[u] / m_tot) / sb for u in pfx}
        tot = sum(res.values())
        if tot > 1.0:
            res = {u: v / tot for u, v in res.items()}
    cal["spell_any"] = {"map": amap, "res": res, "pfx": tuple(pfx)}
    return cal


def _cal88(c, lf, pfx):
    """L.calibrate takes pages; here the FIT scope is a line filter (pages and/or Currier)."""
    fit_pages, stratum = lf
    if stratum is None:
        return L.calibrate(c, fit_pages, pfx)
    # same body as L.calibrate with a stratum filter
    saved = L.line_filter
    try:
        L.line_filter = lambda cc, pages: lf  # noqa: E731
        return L.calibrate(c, fit_pages, pfx)
    finally:
        L.line_filter = saved


def spell_any(c, sa, seed):
    """Any-word spelling rule: on every eligible line, a bare first word w gets prefix u with probability
    a_w(u) if w is a mapped stem, else with the residual rate r(u). Prefixed or @ words are unchanged.
    Every word stays in its own stem family, so stem mass is conserved by construction."""
    rng = random.Random(seed)
    w = list(c.words)
    amap, res, pfx = sa["map"], sa["res"], set(sa["pfx"])
    for ix in eligible(c):
        x = w[ix[0]]
        if has_at(x) or (len(x) >= 2 and x[0] in pfx):
            continue
        rates = amap.get(x, res)
        r = rng.random()
        acc = 0.0
        for u in sorted(rates):
            acc += rates[u]
            if r < acc:
                w[ix[0]] = (u,) + x
                break
    return c.copy_with(w)


def build(kind, c, meta, cal, seed):
    s = shuffle(c, seed)
    if "WRAP" in kind:
        s = wrap(s, meta)
    if kind in ("SPELL", "SPELL+WRAP"):
        s = spell_any(s, cal["spell_any"], seed + 1)
    elif kind == "SPELL10":
        s = spell10(s, cal["spell"], seed + 1)
    elif kind.startswith("SET"):
        s = set_scribe(s, cal["set_V"], cal["set_w"], cal["set_q"], seed + 2)
    elif kind == "ADD":
        s = add_prefix(s, cal["r_u"], seed + 1)
    elif kind == "LEX_freq":
        s = set_scribe(s, cal["lexfreq_types"], cal["lexfreq_w"], cal["R_prereg"], seed + 3)
    return s


def brief(r):
    o, s = r["obs"], r["summary"]
    return {"N": o["N"], "R": o["R"], "R_code": o["R_code"], "n_stems": o["n_stems"], "measures": r["measures"],
            "z": {k: s[k]["z"] for k in L.STATS + ["Cs"]}, "p": {k: s[k]["p"] for k in L.STATS + ["Cs"]},
            "holm4": s["holm"], "phi": o["phi"], "phi_ex": s["phi_ex"], "rho": s["rho"],
            "D_null_mean": s["D_null_mean"]}
