"""Round 51r shared code (prereg rounds_rerun/R51r/PREREG51R_LINE_START_RERUN.md).

The statistics are round 51's own (scripts51/511_lineinit.py: A2Data, a3 pieces, mi, zrow, enrich;
scripts51/515_alternation.py: line_rows, first_unit, EXCESS).  The *_draws functions below are the same
computations as 515.repeat_test, 511.a2 and 511.a3, with the same seeds and the same permutation calls, but they
return every draw (method rule 10).  check_equivalence() runs the original functions next to them.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import importlib.util
import json
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts51"))
from lib_r10 import controls as KC, nulls as N, strata as S, transcriptions as T, results as W  # noqa: E402
from lib_r10.fixhash import stable_hash  # noqa: E402
import common51 as K  # noqa: E402


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts51" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = _load("li51", "511_lineinit.py")
ALT = _load("alt51", "515_alternation.py")
L = K.L

ROUND = "51r"
PREREG = "rounds_rerun/R51r/PREREG51R_LINE_START_RERUN.md"
RES = REPO / "results51r"
N_PERM_VOY = 2000
N_PERM_CTRL = 1000
MIN_LINES = 60
SEED_ALT, SEED_A2, SEED_A3 = 5150, 5110, 5120
PRIMARY = {"ALT1": ["all", "currier=A", "currier=B", "hand=1", "hand=2"],
           "PSTRIP": ["all", "currier=A", "currier=B", "hand=1", "hand=2", "hand=3"]}
PRIMARY_STRATA = [("all", None, "all"), ("currier", "A", "currier=A"), ("currier", "B", "currier=B"),
                  ("hand", "1", "hand=1"), ("hand", "2", "hand=2"), ("hand", "3", "hand=3")]
A3_STRATA = PRIMARY_STRATA
DIRECTION = {"ALT1": "two-sided", "ALT2": "two-sided", "ALT1_pi": "two-sided", "ALT1_noexc": "two-sided",
             "ALT1_rem": "two-sided", "PSTRIP": "greater", "VNEW": "greater", "PLINE": "greater",
             "C1_MI": "greater", "C2_join": "greater", "C3_copy": "greater"}
ROUND_DIGITS = 7


def load_voynich(tid, carving, spaces="split"):
    return K.with_par(T.load(tid, "running", carving, spaces))


def control_set(tid, carving, spaces, voy):
    sets = KC.load_set(tid, carving, spaces, voynich=voy)
    return {k: K.with_par(v) for k, v in sets.items()}


def record(obs, values, seed, n_items, direction):
    vals = [round(float(v), ROUND_DIGITS) for v in values]
    r = N.summarize(float(obs), vals, direction, kind="label_permutation", seed0=seed)
    r["n_items"] = n_items
    return r


# ------------------------------------------------------------------ ALT (515.repeat_test with draws)
def repeat_draws(pages, lag=1, seed=SEED_ALT, n_perm=N_PERM_VOY):
    groups = []
    for pg, rows in pages.items():
        ks = [k for k, _ in rows]
        pos = {k: i for i, k in enumerate(ks)}
        pp = [(pos[k], pos[k + lag]) for k in ks if k + lag in pos]
        if not pp:
            continue
        vals = np.array([stable_hash(str(v)) for _, v in rows], dtype=np.uint64)
        groups.append((vals, np.array(pp)))
    n = sum(len(p) for _, p in groups)
    if n < 30:
        return None, n

    def stat(perms):
        s = 0
        for (vals, pp), pm in zip(groups, perms):
            v = vals if pm is None else vals[pm]
            s += int((v[pp[:, 0]] == v[pp[:, 1]]).sum())
        return s / n

    obs = stat([None] * len(groups))
    rng = np.random.default_rng(seed + lag)
    null = np.array([stat([rng.permutation(len(v)) for v, _ in groups]) for _ in range(n_perm)])
    return (obs, null), n


def alt_stats(tokens, full=True):
    """name -> (lag, line_rows pages)."""
    out = {"ALT1": (1, ALT.line_rows(tokens, ALT.first_unit)), "ALT2": (2, ALT.line_rows(tokens, ALT.first_unit))}
    if full:
        out["ALT1_pi"] = (1, ALT.line_rows(tokens, ALT.first_unit, include_pi=True))
        out["ALT1_noexc"] = (1, ALT.line_rows(tokens, lambda t, i: None if t[i[0]]["u"][0] in ALT.EXCESS
                                               else t[i[0]]["u"][0]))
        out["ALT1_rem"] = (1, ALT.line_rows(tokens, lambda t, i: t[i[0]]["u"][1] if len(t[i[0]]["u"]) >= 2
                                             else None))
    return out


# ------------------------------------------------------------------ A2 (511.a2 with draws)
def a2_draws(tokens, seed=SEED_A2, n_perm=N_PERM_VOY):
    D = A.A2Data(tokens)
    if len(D.lines) < 30:
        return None, len(D.lines)
    vnew, pstrip, pline, _ = D.observed()
    rng = np.random.default_rng(seed)
    null = np.empty((n_perm, 3))
    for t in range(n_perm):
        a, b, c, _ = D.perm(rng)
        null[t] = (a, b, c)
    return (np.array([vnew, pstrip, pline]), null), len(D.lines)


# ------------------------------------------------------------------ A3 (511.a3 with draws)
def a3_draws(tokens, seed=SEED_A3, n_perm=N_PERM_VOY):
    br = K.breaks(tokens)
    if len(br) < 30:
        return None, len(br)
    vocab = collections.Counter(tuple(t["u"]) for t in tokens)
    att = {u for u, c in vocab.items() if c >= 2}
    pg = [tokens[a]["pg"] for a, _ in br]
    groups = collections.defaultdict(list)
    for k, p in enumerate(pg):
        groups[p].append(k)
    groups = [np.array(v) for v in groups.values()]
    Aw = [tuple(tokens[a]["u"]) for a, _ in br]
    Bw = [tuple(tokens[b]["u"]) for _, b in br]
    lastu = np.array([stable_hash(a[-1]) for a in Aw], dtype=np.uint64)
    firstu = np.array([stable_hash(b[0]) for b in Bw], dtype=np.uint64)
    J, Cm = [], []
    for g in groups:
        J.append(np.array([[Aw[i] + Bw[j] in att for j in g] for i in g]))
        Cm.append(np.array([[Aw[i] == Bw[j] or L.one_edit(list(Aw[i]), list(Bw[j])) for j in g] for i in g]))
    nb = len(br)

    def stat_perm(perms):
        fu = np.empty(nb, firstu.dtype)
        j_ = c_ = 0
        for g, pm, Jm, Cc in zip(groups, perms, J, Cm):
            fu[g] = firstu[g[pm]]
            ar = np.arange(len(g))
            j_ += Jm[ar, pm].sum()
            c_ += Cc[ar, pm].sum()
        return A.mi(lastu, fu), j_ / nb, c_ / nb

    obs = np.array(stat_perm([np.arange(len(g)) for g in groups]))
    rng = np.random.default_rng(seed)
    null = np.array([stat_perm([rng.permutation(len(g)) for g in groups]) for _ in range(n_perm)])
    return (obs, null), nb


# ------------------------------------------------------------------ one stratum, all statistics
def stratum_records(tokens, n_perm, full_alt=True, with_a3=False, stats=None):
    """{statistic: record or {"n_items", "skipped"}} for one token list."""
    out = {}
    n_lines = len(K.eligible_lines(tokens))
    if n_lines < MIN_LINES:
        names = list(alt_stats([], full_alt)) + ["PSTRIP", "VNEW", "PLINE"] + (["C1_MI", "C2_join", "C3_copy"]
                                                                              if with_a3 else [])
        return {k: {"n_items": n_lines, "skipped": f"below {MIN_LINES} eligible lines"} for k in names}
    for name, (lag, pages) in alt_stats(tokens, full_alt).items():
        if stats and name not in stats:
            continue
        res, n = repeat_draws(pages, lag, SEED_ALT, n_perm)
        out[name] = (record(res[0], res[1], SEED_ALT + lag, n, DIRECTION[name]) if res
                     else {"n_items": n, "skipped": "below 30 pairs"})
    if not stats or any(s in stats for s in ("PSTRIP", "VNEW", "PLINE")):
        res, n = a2_draws(tokens, SEED_A2, n_perm)
        for k, name in enumerate(("VNEW", "PSTRIP", "PLINE")):
            if stats and name not in stats:
                continue
            out[name] = (record(res[0][k], res[1][:, k], SEED_A2, n, DIRECTION[name]) if res
                         else {"n_items": n, "skipped": "below 30 lines"})
    if with_a3:
        res, n = a3_draws(tokens, SEED_A3, n_perm)
        for k, name in enumerate(("C1_MI", "C2_join", "C3_copy")):
            out[name] = (record(res[0][k], res[1][:, k], SEED_A3, n, DIRECTION[name]) if res
                         else {"n_items": n, "skipped": "below 30 breaks"})
    return out


# ------------------------------------------------------------------ plants (round 51 scribes, rate as a parameter)
SIGN_UNITS, SIGN_W = K.SIGN_UNITS, K.SIGN_W


def shuffled_base(voy, seed):
    return K.with_par(L.shuffle_tokens(voy, "within_page", seed))


def plant_alt(voy, e, seed):
    """Round 51 ALT scribe (515.alt_scribe) at rate e on a within-page shuffle (shuffle seed = seed)."""
    toks = shuffled_base(voy, seed)
    rng = random.Random(seed + 13)
    prev_first, prev_pg = None, None
    for idx in L.groups(toks, "ln"):
        t = toks[idx[0]]
        if t["pg"] != prev_pg:
            prev_first, prev_pg = None, t["pg"]
        if not t.get("pi") and len(idx) >= 3 and rng.random() < e:
            choices = [u for u in SIGN_UNITS if u != prev_first]
            w = [SIGN_W[SIGN_UNITS.index(u)] for u in choices]
            t["u"] = [rng.choices(choices, weights=w)[0]] + t["u"]
            t["w"] = "".join(t["u"])
        prev_first = t["u"][0]
    return toks


def plant_sign(voy, e, seed):
    """Round 51 SIGN scribe (common51.sign_scribe) at rate e."""
    toks = shuffled_base(voy, seed)
    rng = random.Random(seed + 11)
    for idx in K.eligible_lines(toks):
        if rng.random() < e:
            t = toks[idx[0]]
            t["u"] = [rng.choices(SIGN_UNITS, weights=SIGN_W)[0]] + t["u"]
            t["w"] = "".join(t["u"])
    return toks


def plant_lex(voy, seed, rate=0.3):
    """Round 51 LEX scribe (common51.lex_scribe): line-start vocabulary, negative control for PSTRIP."""
    import sim37 as S37
    toks = shuffled_base(voy, seed)
    lrng = random.Random(K.LEX_SEED)
    lex, seen = [], set()
    while len(lex) < 24:
        w = S37.fresh_word(lrng)
        if w and tuple(w) not in seen:
            seen.add(tuple(w))
            lex.append(w)
    wts = [1.0 / (r + 1) for r in range(24)]
    rng = random.Random(seed + 12)
    for idx in K.eligible_lines(toks):
        if rng.random() < rate:
            t = toks[idx[0]]
            t["u"] = list(rng.choices(lex, weights=wts)[0])
            t["w"] = "".join(t["u"])
    return toks


def check_equivalence(tokens, n_perm=200):
    """The draw-keeping versions give the original functions' numbers (same seeds)."""
    pg = ALT.line_rows(tokens, ALT.first_unit)
    o = ALT.repeat_test(pg, 1, n_perm=n_perm)
    (obs, null), n = repeat_draws(pg, 1, SEED_ALT, n_perm)
    assert abs(o["obs"] - obs) < 1e-12 and abs(o["null_mean"] - null.mean()) < 1e-12, ("ALT", o, obs)
    o2 = A.a2(tokens, n_perm=n_perm)
    (obs2, null2), _ = a2_draws(tokens, SEED_A2, n_perm)
    assert abs(o2["PSTRIP"]["obs"] - obs2[1]) < 1e-12 and abs(o2["PSTRIP"]["null_mean"] - null2[:, 1].mean()) < 1e-12
    return True


def write_compact(path, doc):
    path = pathlib.Path(path)
    doc = W._clean(doc)
    W.validate(doc)
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    tmp.replace(path)
    return path


def jdump(obj, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(W._clean(obj), f, ensure_ascii=False, separators=(",", ":"))
