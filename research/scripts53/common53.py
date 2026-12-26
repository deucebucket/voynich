#!/usr/bin/env python3
"""Round 53 shared code (prereg scripts53/PREREG53_LINE_GRAMMAR.md).

Quire split (FIT / EVAL), the new fingerprint entries Y1-Y7, FIT-half estimation of the
line-grammar tables, and the scoring vector helpers. Reuses round 37 (fingerprint M1-M23),
round 47 (X1-X4) and round 51 (eligible lines, breaks, alternation test) unchanged.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts51", "scripts47", "scripts37", "scripts42"):
    sys.path.insert(0, str(BASE / sub))
import common51 as K  # noqa: E402
import common47 as C47  # noqa: E402

C = C47.C
L = C.L
ALT51 = C._load("alt51", BASE / "scripts51" / "515_alternation.py")
LI51 = C._load("lineinit51", BASE / "scripts51" / "511_lineinit.py")
RES = BASE / "results53"
RES.mkdir(exist_ok=True)

FIT_Q = set("DEGNOST")
EVAL_Q = set("ABCFHIJMQ")
QUIRE_FIX = {"fRos": "N"}
PREFIX = ["s", "d", "t", "o", "sh"]
STEMS = ["aiin", "ain", "air", "ar", "or", "ol", "shedy", "o"]
STEM_UNITS = {"aiin": ["a", "i", "i", "n"], "ain": ["a", "i", "n"], "air": ["a", "i", "r"], "ar": ["a", "r"],
              "or": ["o", "r"], "ol": ["o", "l"], "shedy": ["sh", "e", "d", "y"], "o": ["o"]}
YMETRICS = ["y_brk_z", "y_wl_z", "y_ps_share", "y_ps_ratio", "y_bare_ratio", "y_alt1", "y_alt2"]
YLABELS = {"y_brk_z": "Y1 cross-line word-edge dependence (z)",
           "y_wl_z": "Y2 within-line word-edge dependence (z)",
           "y_ps_share": "Y3 line-start prefix+stem share",
           "y_ps_ratio": "Y4 prefix+stem line-start / line-middle ratio",
           "y_bare_ratio": "Y5 bare-stem line-start / line-middle ratio",
           "y_alt1": "Y6 same first glyph, lag 1 (obs/null)",
           "y_alt2": "Y7 same first glyph, lag 2 (obs/null)"}
N_PERM_BRK, N_PERM_WL, N_PERM_ALT = 200, 100, 200
_CACHE = {}


def quire_of_page():
    if "qp" not in _CACHE:
        import common42 as C42
        zh = C42.zl_headers()
        pages = {t["pg"] for t in K.voynich()}
        _CACHE["qp"] = {p: (zh[p]["Q"] if p in zh else QUIRE_FIX.get(p)) for p in pages}
    return _CACHE["qp"]


def half_pages(half):
    qp = quire_of_page()
    qs = FIT_Q if half == "fit" else EVAL_Q
    return {p for p, q in qp.items() if q in qs}


def subset(tokens, half):
    if half == "full":
        return tokens
    pg = half_pages(half)
    return [t for t in tokens if t["pg"] in pg]


# ------------------------------------------------------------------ Y metrics
def _mi(a, b):
    return LI51.mi(np.asarray(a), np.asarray(b))


def _z(obs, null):
    null = np.asarray(null, float)
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return (obs - mu) / sd if sd > 0 else float("nan"), mu, sd


def y_break(tokens, seed=5301, n_perm=N_PERM_BRK):
    br = K.breaks(tokens)
    if len(br) < 30:
        return float("nan"), float("nan")
    last = np.array([hash(tokens[a]["u"][-1]) for a, _ in br])
    first = np.array([hash(tokens[b]["u"][0]) for _, b in br])
    groups = collections.defaultdict(list)
    for k, (a, _) in enumerate(br):
        groups[tokens[a]["pg"]].append(k)
    groups = [np.array(v) for v in groups.values()]
    obs = _mi(last, first)
    rng = np.random.default_rng(seed)
    null = []
    f2 = first.copy()
    for _ in range(n_perm):
        for g in groups:
            f2[g] = first[g[rng.permutation(len(g))]]
        null.append(_mi(last, f2))
    z, mu, _ = _z(obs, null)
    return z, obs - mu


def _wl_pairs(lines_u):
    a = [hash(u[k][-1]) for u in lines_u for k in range(len(u) - 1)]
    b = [hash(u[k + 1][0]) for u in lines_u for k in range(len(u) - 1)]
    return a, b


def y_within(tokens, seed=5302, n_perm=N_PERM_WL):
    lines_u = [[tokens[i]["u"] for i in idx] for idx in L.groups(tokens, "ln") if len(idx) >= 2]
    obs = _mi(*_wl_pairs(lines_u))
    rng = np.random.default_rng(seed)
    null = []
    for _ in range(n_perm):
        perm = [[u[q] for q in rng.permutation(len(u))] for u in lines_u]
        null.append(_mi(*_wl_pairs(perm)))
    z, mu, _ = _z(obs, null)
    return z, obs - mu


def wl_excess(tokens, n_perm=10, seed=5303):
    """Calibration statistic for lambda: within-line MI minus within-line permutation mean."""
    return y_within(tokens, seed=seed, n_perm=n_perm)[1]


def is_ps(u):
    return len(u) >= 2 and u[0] in PREFIX and "".join(u[1:]) in STEMS


def y_linestart(tokens):
    first, mid = [], []
    for idx in K.eligible_lines(tokens):
        first.append(tokens[idx[0]]["u"])
        mid += [tokens[i]["u"] for i in idx[1:-1]]
    nf, nm = len(first), len(mid)
    if nf == 0 or nm == 0:
        return float("nan"), float("nan"), float("nan")
    psf = sum(is_ps(u) for u in first)
    psm = sum(is_ps(u) for u in mid)
    bf = sum("".join(u) in STEMS for u in first)
    bm = sum("".join(u) in STEMS for u in mid)
    return psf / nf, ((psf + 0.5) / nf) / ((psm + 0.5) / nm), ((bf + 0.5) / nf) / ((bm + 0.5) / nm)


def y_alt(tokens, lag, n_perm=N_PERM_ALT):
    r = ALT51.repeat_test(ALT51.line_rows(tokens, ALT51.first_unit), lag, n_perm=n_perm)
    return r.get("ratio") if r.get("ratio") is not None else float("nan")


def ymetrics(tokens):
    t = K.with_par(tokens) if not all(x.get("par") for x in tokens) else tokens
    out = {}
    out["y_brk_z"], out["y_brk_excess"] = y_break(t)
    out["y_wl_z"], out["y_wl_excess"] = y_within(t)
    out["y_ps_share"], out["y_ps_ratio"], out["y_bare_ratio"] = y_linestart(t)
    out["y_alt1"] = y_alt(t, 1)
    out["y_alt2"] = y_alt(t, 2)
    return {k: (float(v) if v is not None else float("nan")) for k, v in out.items()}


# ------------------------------------------------------------------ FIT tables
def _excess_map(first_units, mid_units):
    """Deficit/excess remap: change[u] = deficit/middle share; excess distribution (units, weights)."""
    f, m = collections.Counter(first_units), collections.Counter(mid_units)
    nf, nm = sum(f.values()), sum(m.values())
    units = set(f) | set(m)
    ex, change = {}, {}
    for u in units:
        if u.startswith("@") or u == "'":
            continue
        d = f[u] / nf - m[u] / nm
        if d > 0:
            ex[u] = d
        elif m[u] > 0:
            change[u] = min(1.0, -d / (m[u] / nm))
    eu = sorted(ex, key=lambda u: -ex[u])
    return {"change": change, "ex_units": eu, "ex_w": [ex[u] for u in eu], "rate": float(sum(ex.values()))}


def fit_tables(fit_tokens):
    """All directly estimated line-grammar tables from the Voynich FIT half."""
    t = fit_tokens
    lines = L.groups(t, "ln")
    # J: within-line junction table
    pair = collections.Counter()
    for idx in lines:
        for a, b in zip(idx[:-1], idx[1:]):
            pair[(t[a]["u"][-1], t[b]["u"][0])] += 1
    lasts = sorted({a for a, _ in pair})
    firsts = sorted({b for _, b in pair})
    Pf = collections.Counter()
    for (a, b), n in pair.items():
        Pf[b] += n
    tot = sum(Pf.values())
    T = {}
    for a in lasts:
        row = {b: pair[(a, b)] + 0.5 for b in firsts}
        s = sum(row.values())
        T[a] = {b: v / s for b, v in row.items()}
    P = {b: (Pf[b] + 0.5) / (tot + 0.5 * len(firsts)) for b in firsts}
    # LS: prefix+stem excess table, bare-stem conversion, first-unit map
    el = K.eligible_lines(t)
    first = [t[idx[0]]["u"] for idx in el]
    mid = [t[i]["u"] for idx in el for i in idx[1:-1]]
    nf, nm = len(first), len(mid)
    fc = collections.Counter(tuple(u) for u in first)
    mc = collections.Counter(tuple(u) for u in mid)
    table = []
    for p in PREFIX:
        for s in STEMS:
            w = tuple([p] + STEM_UNITS[s])
            e = fc[w] - nf * mc[w] / nm
            if e > 0:
                table.append([p, s, float(e)])
    q = sum(e for _, _, e in table) / nf
    pm = collections.Counter()
    for p, _, e in table:
        pm[p] += e
    obs_b = sum(fc[tuple(STEM_UNITS[s])] for s in STEMS)
    exp_b = sum(nf * mc[tuple(STEM_UNITS[s])] / nm for s in STEMS)
    c = max(0.0, 1.0 - obs_b / exp_b) if exp_b > 0 else 0.0
    fu = _excess_map([u[0] for u in first if not is_ps(u)], [u[0] for u in mid if not is_ps(u)])
    # LE: line-end map (round-47 eligible lines)
    rows = C47.line_table(t)
    E = [r for r in rows if r["eligible"]]
    le = _excess_map([t[r["idx"][-1]]["u"][-1] for r in E], [t[i]["u"][-1] for r in E for i in r["idx"][1:-1]])
    return {"T": T, "P": P, "ls_table": table, "q": float(q), "prefix_marg": {k: float(v) for k, v in pm.items()},
            "c": float(c), "fu_map": fu, "le_map": le, "n_first": nf, "n_mid": nm,
            "bare_obs": int(obs_b), "bare_exp": float(exp_b)}


def jdump(obj, path):
    K.jdump(obj, path)


def on_skeleton(tokens):
    """Lay a control's running words onto the Voynich 10b skeleton (pages, lines, quires), cycling
    if the control is shorter (deviation D2: controls on the quire halves)."""
    voy = K.voynich()
    n = len(tokens)
    out = []
    for i, t in enumerate(voy):
        s = tokens[i % n]
        out.append(dict(t, u=list(s["u"]), w=s["w"]))
    return out


SKELETON_CONTROLS = ("latin_bede", "italian_dante", "encrypted_bede")
