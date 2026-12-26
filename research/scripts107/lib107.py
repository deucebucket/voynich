#!/usr/bin/env python3
"""Round 107 library (prereg scripts107/PREREG107_RANK2_SIMULATOR.md; Gemini second look test #5).

Data and halves, the 19-metric battery (every metric imported from earlier round code), the shared
edge rules E1-E3, the generators R1 (slot/table + coupling), R2 (line-bounded entries under a syllabic
encoding), R3 (nomenclator/shorthand hybrid), N1/N2 (round-104 ciphers, rank-mapped), the controls,
and the distance / criterion helpers.

Glue that is not a function call (disclosed in the report): the C9 page contrast and attestation share
(round-78 / round-85 definitions on token lists), the R106 text-room table on a token list (the
`natural()` room rule of scripts106/1064), the R79 distance with the round-79 scale rule (median of the
own-pair raw distances; `793_verdict.raw` imported).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, json, math, random, pathlib, collections, importlib.util
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
RES = BASE / "results107"
RES.mkdir(exist_ok=True)
for sub in ("scripts10", "scripts23", "scripts42", "scripts44", "scripts47", "scripts51", "scripts53", "scripts37",
            "scripts63", "scripts73", "scripts74", "scripts76", "scripts78", "scripts80", "scripts83", "scripts104",
            "scripts106"):
    p = str(BASE / sub)
    if p not in sys.path:
        sys.path.append(p)


def _load(name, rel):
    if name in sys.modules:
        return sys.modules[name]
    sp = importlib.util.spec_from_file_location(name, str(BASE / rel))
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    sp.loader.exec_module(m)
    return m


import lib10 as L  # noqa: E402
import common53 as K53  # noqa: E402
import common51 as K51  # noqa: E402
import common76 as C76  # noqa: E402
import common83 as C83  # noqa: E402
import lib104  # noqa: E402
import lib63  # noqa: E402
import lib78  # noqa: E402
import common37 as C37  # noqa: E402
import sim37 as S  # noqa: E402
R98 = _load("l98", "scripts98/980_lib.py")
T513 = _load("t513", "scripts51/513_twins.py")
P79 = _load("p79", "scripts79/791_profile.py")
V79 = _load("v79", "scripts79/793_verdict.py")
T4 = _load("t1064", "scripts106/1064_t4_wrap.py")

VERSION = "10b"
CONSTRAINTS = collections.OrderedDict([
    ("C1", ["closure"]), ("C2", ["F1"]), ("C3a", ["R_ls", "bare_ratio"]), ("C4", ["mg_cov", "mg_excl"]),
    ("C5", ["h2", "wl", "ttr"]), ("C6", ["qo_o", "ch_sh", "later_rarer", "dir82"]), ("C7", ["D_lang"]),
    ("C9", ["lab_o_ex", "lab_att"]), ("C10", ["nwce_pp"]), ("C10+", ["wo_res1", "wo_res2"]),
    ("R80/82", ["cpl"]), ("SPEC", ["sp_ed1_lex1", "sp_lex_tail", "sp_ed1_tail", "pd_ed1_across"]),
    ("R98", ["phi_ex"]), ("R106", ["rho_wrap"])])   # addendum A: 14 constraints, 25 metrics
METRICS = [m for ms in CONSTRAINTS.values() for m in ms]
REPORTED = ["nwce"]          # original C10 metric, reported only (addendum A change 5)
CORE = ["C1", "C2", "C3a", "C5", "C10"]   # Gemini viability gate
ONE_SIDED = {"D_lang"}
ZCAP = 10.0
SPLIT_SEEDS = list(range(107001, 107031))
PFX4 = R98.PFX4
_C = {}


# ------------------------------------------------------------------ data
def voynich():
    if "voy" not in _C:
        _C["voy"] = K51.with_par(L.load_corpus("voynich_running", version=VERSION))
    return _C["voy"]


def labels_all():
    if "lab" not in _C:
        _C["lab"] = [t for t in L.load_corpus("voynich_all", version=VERSION) if lib78.layout_of(t) == "LABEL"]
    return _C["lab"]


def page_meta():
    """page -> (stratum (section, Currier, hand) by majority over voynich_all tokens, bifolium)."""
    if "pmeta" not in _C:
        allv = L.load_corpus("voynich_all", version=VERSION)
        votes = collections.defaultdict(collections.Counter)
        order = []
        for t in allv:
            if t["pg"] not in votes:
                order.append(t["pg"])
            votes[t["pg"]][(t.get("se"), t.get("cu"), t.get("hd"))] += 1
        bif, _ = lib78.bifolium_map(order)
        _C["pmeta"] = (order, {p: (votes[p].most_common(1)[0][0], bif[p]) for p in order})
    return _C["pmeta"]


def half_pages(half):
    """Addendum A change 3: inside each stratum, bifolia in order of first appearance alternate FIT/EVAL."""
    if "split" not in _C:
        order, meta = page_meta()
        seen = collections.defaultdict(list)
        side = {}
        for p in order:
            st, b = meta[p]
            if b not in seen[st]:
                seen[st].append(b)
            side[p] = "fit" if seen[st].index(b) % 2 == 0 else "eval"
        _C["split"] = side
    return {p for p, h in _C["split"].items() if h == half}


def half(half_name):
    """(running tokens, label tokens) of a quire half (copies)."""
    pg = half_pages(half_name)
    return ([dict(t, u=list(t["u"])) for t in voynich() if t["pg"] in pg],
            [dict(t, u=list(t["u"])) for t in labels_all() if t["pg"] in pg])


def page_split(seed):
    """Two random equal-token page halves of the full corpus (lib104.half_ranks), labels by page."""
    voy = voynich()
    a, b = lib104.half_ranks(voy, seed)
    order, seen = lib104.page_order(voy)
    out = []
    for ranks in (a, b):
        pages = {order[k] for k in ranks}
        out.append(([t for t in voy if t["pg"] in pages], [t for t in labels_all() if t["pg"] in pages]))
    return out


def set_w(t):
    t["w"] = "".join(t["u"])
    return t


# ------------------------------------------------------------------ battery
def _r79():
    if "r79" not in _C:
        P = json.load(open(BASE / "results79" / "profile.json"))
        prof = {k: v["profile"] for k, v in P["corpora"].items()}
        seeds = sorted({int(n[3:7]) for n in prof if n.startswith("V_s79")})
        own = [(prof[f"V_s{s}a"], prof[f"V_s{s}b"]) for s in seeds]
        scale = {}
        for m in V79.MEAS:
            r = np.array([V79.raw(a, b, m) for a, b in own])
            s = float(np.median(r))
            scale[m] = s if s > 0 else float(np.mean(r))
        _C["r79"] = (scale, {n: prof[n] for n in P["langs"]})
    return _C["r79"]


def d_lang(run):
    scale, langs = _r79()
    words = [list(t["u"]) for t in run]
    if len(words) < P79.N:
        return float("nan"), None
    p = P79.profile(words)
    ds = {n: float(np.mean([V79.raw(p, q, m) / scale[m] for m in V79.MEAS])) for n, q in langs.items()}
    nm = min(ds, key=ds.get)
    return ds[nm], nm


def label_metrics(run, lab):
    if not lab:
        return float("nan"), float("nan")
    bypg = collections.defaultdict(list)
    for t in run:
        bypg[t["pg"]].append(t)
    lbp = collections.defaultdict(list)
    for t in lab:
        lbp[t["pg"]].append(t)
    diffs = []
    for p, ls in lbp.items():
        if bypg.get(p):
            diffs.append(np.mean([lib78.f_o(t["u"]) for t in ls]) - np.mean([lib78.f_o(t["u"]) for t in bypg[p]]))
    cnt = collections.Counter((t["pg"], "".join(t["u"])) for t in run)
    tot = collections.Counter("".join(t["u"]) for t in run)
    att = [tot["".join(t["u"])] - cnt[(t["pg"], "".join(t["u"]))] > 0 for t in lab]
    return (float(np.mean(diffs)) if diffs else float("nan")), float(np.mean(att))


def rho_wrap(run):
    lines = collections.OrderedDict()
    for t in run:
        lines.setdefault(t["ln"], []).append(t)
    ls = list(lines.values())
    ln_len = [sum(len(t["u"]) for t in l) + len(l) - 1 for l in ls]
    bypg = collections.defaultdict(list)
    for l, n in zip(ls, ln_len):
        bypg[l[0]["pg"]].append(n)
    p90 = {p: float(np.percentile(v, 90)) for p, v in bypg.items()}
    R, N, P = [], [], []
    for i in range(len(ls) - 1):
        a, b = ls[i], ls[i + 1]
        if a[0]["pg"] != b[0]["pg"] or a[0].get("par") != b[0].get("par") or b[0].get("pi"):
            continue
        R.append(p90[a[0]["pg"]] - ln_len[i]); N.append(len(b[0]["u"])); P.append(a[0]["pg"])
    R, N, P = np.asarray(R, float), np.asarray(N, float), np.asarray(P)
    keep = np.array([(P == p).sum() >= 3 for p in P])
    return T4.rho_w(R[keep], N[keep], P[keep])


def pos_class(run):
    cls = [None] * len(run)
    for ix in lines_of(run):
        for j, i in enumerate(ix):
            cls[i] = "F" if j == 0 else ("L" if j == len(ix) - 1 else "M")
    return cls


def shuffle_groups(run, keyfn, seed):
    """Copy of run with words (u, w) permuted inside groups keyed by keyfn(i, token) (lib10 shuffle style)."""
    rng = random.Random(seed)
    g = collections.defaultdict(list)
    for i, t in enumerate(run):
        g[keyfn(i, t)].append(i)
    out = [dict(t) for t in run]
    for k in sorted(g, key=str):
        idx = g[k]
        perm = idx[:]
        rng.shuffle(perm)
        for i, j in zip(idx, perm):
            out[i]["u"], out[i]["w"] = run[j]["u"], run[j]["w"]
    return out


def spectrum(run):
    """Addendum A change 8: LEX vs ED1 spectrum to lag 20 (common80.analyze, MAXLAG 20 for this call),
    round-82 PARDROP_ED1 across ratio and DIR (common82.measure)."""
    import common80 as C80
    import common82 as C82
    lines = C80.lines_from_tokens(run, cap=10 ** 9)
    old = C80.MAXLAG
    C80.MAXLAG = 20
    try:
        r = C80.analyze(lines, block="pg", strat=True, n_null=100, seed=8001)
    finally:
        C80.MAXLAG = old
    ex = {}
    for m in ("LEX", "ED1"):
        ex[m] = {p["k"]: (p["obs"] / p["null"] - 1) if p["null"] > 0 else float("nan") for p in r["measures"][m]["profile"]}
    tail = lambda d: float(np.nanmean([d[k] for k in range(4, 21) if k in d])) if any(k in d for k in range(4, 21)) else float("nan")  # noqa: E731
    out = {"sp_ed1_lex1": ex["ED1"].get(1, float("nan")) - ex["LEX"].get(1, float("nan")),
           "sp_lex_tail": tail(ex["LEX"]), "sp_ed1_tail": tail(ex["ED1"])}
    m = C82.measure(lines, n_null=100, boot=False)
    pd = m["stats"].get("PARDROP_ED1")
    out["pd_ed1_across"] = float(pd["across_ratio"]) if pd else float("nan")
    out["dir82"] = float(m["DIR"]["DIR"]) if m.get("DIR") and m["DIR"].get("DIR") is not None else float("nan")
    return out


def battery(run, lab, fast_null=False):
    """All 19 metrics for one text (running tokens of a half + its label tokens)."""
    run = [set_w(dict(t, u=list(t["u"]))) for t in run]
    lab = [set_w(dict(t, u=list(t["u"]))) for t in lab]
    out = {}
    out["closure"] = lib104.closure_ratio(run)
    m = C76.metrics(C76.text_from_tokens(run), C76.Skel(run))
    out.update({k: float(m[k]) for k in ("F1", "h2", "wl", "ttr")})
    c = R98.M.Corp(R98.recarve_tokens(run))
    r = R98.score(c, PFX4, None, 30, 98000, None, lm=True)
    out["R_ls"], out["phi_ex"] = float(r["obs"]["R_prereg"]), float(r["summary"]["phi_ex"])
    out["bare_ratio"] = float(K53.y_linestart(run)[2])
    cs = lib63.column_stats([l[3] for l in lib63.lines_from_tokens(run)], member=lambda w, u: u in ("m", "g"))
    out["mg_cov"], out["mg_excl"] = float(cs["C1_coverage"]), float(cs["C3_exclusivity"])
    pr = C37.S36.find_pairs(run, C37.SWAPS2)
    out["qo_o"] = len(pr["qo/o"][0]) / pr["qo/o"][1] if pr["qo/o"][1] else float("nan")
    out["ch_sh"] = len(pr["ch/sh"][0]) / pr["ch/sh"][1] if pr["ch/sh"][1] else float("nan")
    out["later_rarer"] = float(T513.analyse(run)["obs"]["later_rarer_share"])
    out["D_lang"], out["nearest_lang"] = d_lang(run)
    out["lab_o_ex"], out["lab_att"] = label_metrics(run, lab)
    out["nwce"] = float(L.null_dist(L.next_word_cond_entropy, run, "within_page", n_seeds=30)["ratio"])
    cls = pos_class(run)
    real = L.next_word_cond_entropy(run, within="page")
    nul = [L.next_word_cond_entropy(shuffle_groups(run, lambda i, t: (t["pg"], cls[i]), 107400 + s), within="page")
           for s in range(30)]
    out["nwce_pp"] = float(real / np.mean(nul))
    key = lambda i, t: (t["pg"], cls[i], t["u"][0], t["u"][-1])  # noqa: E731
    sh = [shuffle_groups(run, key, 107450 + s) for s in range(30)]
    for d in (1, 2):
        r0 = L.word_mi(run, d, within="line", top_k=50)
        out[f"wo_res{d}"] = float(r0 - np.mean([L.word_mi(x, d, within="line", top_k=50) for x in sh]))
    out["cpl"] = float(C83.line_metrics(run, n_null=100)["cpl"])
    out.update(spectrum(run))
    out["rho_wrap"] = float(rho_wrap(run))
    return {k: (float(v) if isinstance(v, (int, float, np.floating)) and v == v else v) for k, v in out.items()}


# ------------------------------------------------------------------ yardstick
def zvec(x, target, sd):
    z = {}
    for m in METRICS:
        v = x.get(m)
        if v is None or not isinstance(v, float) or v != v or not sd.get(m):
            z[m] = float("nan")
            continue
        zz = (v - target[m]) / sd[m]
        z[m] = min(0.0, zz) if m in ONE_SIDED else zz
    return z


def dist(z):
    v = [min(abs(z[m]), ZCAP) if z[m] == z[m] else ZCAP for m in METRICS]
    return float(np.sqrt(np.mean(np.square(v))))


def fits(z, m, k=2.0):
    return z[m] == z[m] and abs(z[m]) <= k


def constraints_met(z):
    return {c: all(fits(z, m) for m in ms) for c, ms in CONSTRAINTS.items()}


def mean_vec(rows):
    out = {}
    for m in METRICS:
        a = np.array([r.get(m, float("nan")) if isinstance(r.get(m), float) else float("nan") for r in rows], float)
        out[m] = float(np.nanmean(a)) if np.isfinite(a).any() else float("nan")
    return out


def ref():
    if "ref" not in _C:
        _C["ref"] = json.load(open(RES / "voynich_ref.json"))
    return _C["ref"]


# ------------------------------------------------------------------ shared edge rules (FIT calibration)
def unrecarve(u):
    u = list(u)
    if len(u) >= 2 and u[0] in ("d", "t", "s") and u[1] == "ch":
        return [u[0] + "ch"] + u[2:]
    return u


def cell(t):
    return (t.get("se"), t.get("cu"))


def _mg_lines(run):
    lines = collections.OrderedDict()
    for i, t in enumerate(run):
        lines.setdefault(t["ln"], []).append(i)
    return [ix for ix in lines.values() if len(ix) >= 2]


def calib():
    if "cal" in _C:
        return _C["cal"]
    fr, fl = half("fit")
    full = R98.calibrate(R98.M.Corp(R98.recarve_tokens(fr)), None, PFX4)
    sa = full["spell_any"]
    tot, hit, mg = collections.Counter(), collections.Counter(), collections.Counter()
    for ix in _mg_lines(fr):
        c = cell(fr[ix[0]])
        tot[c] += 1
        u = fr[ix[-1]]["u"][-1]
        if u in ("m", "g"):
            hit[c] += 1
            mg[u] += 1
    cov = {c: hit[c] / tot[c] for c in tot}
    cov_all = sum(hit.values()) / sum(tot.values())
    p_m = mg["m"] / (mg["m"] + mg["g"])
    s_o = float(np.mean([lib78.f_o(t["u"]) for t in fl]))
    _C["cal"] = {"spell_any": sa, "set": (full["set_V"], full["set_w"], full["set_q"]), "mg_cov": cov, "mg_cov_all": cov_all, "p_m": p_m, "lab_o": s_o}
    return _C["cal"]


def apply_edges(run, lab, seed, e1="SPELL"):
    """E2 (line-final m/g), E1 (round-98 SPELL), E3 (label o-). In place on copies; returns new lists."""
    cal = calib()
    rng = random.Random(seed + 7)
    run = [dict(t, u=list(t["u"])) for t in run]
    lines = _mg_lines(run)
    tot, hit = collections.Counter(), collections.Counter()
    for ix in lines:
        c = cell(run[ix[0]])
        tot[c] += 1
        hit[c] += run[ix[-1]]["u"][-1] in ("m", "g")
    for ix in lines:
        c = cell(run[ix[0]])
        target = cal["mg_cov"].get(c, cal["mg_cov_all"])
        b = hit[c] / tot[c]
        q = max(0.0, (target - b) / (1 - b)) if b < 1 else 0.0
        t = run[ix[-1]]
        if t["u"][-1] in ("m", "g") or rng.random() >= q:
            continue
        g = "m" if rng.random() < cal["p_m"] else "g"
        t["u"] = (t["u"][:-1] + [g]) if (t["u"][-1] in ("n", "r", "l", "y", "s", "o") and len(t["u"]) >= 2) else t["u"] + [g]
    c = R98.M.Corp(R98.recarve_tokens(run))
    if e1 == "SPELL":
        c2 = R98.spell_any(c, cal["spell_any"], seed + 11)
    else:
        V, wts, q = cal["set"]
        c2 = R98.set_scribe(c, V, wts, q, seed + 11)
    for t, w in zip(run, c2.words):
        t["u"] = unrecarve(w)
    lab = [dict(t, u=list(t["u"])) for t in lab]
    if lab:
        b = float(np.mean([lib78.f_o(t["u"]) for t in lab]))
        q = max(0.0, (cal["lab_o"] - b) / (1 - b)) if b < 1 else 0.0
        for t in lab:
            if not lib78.f_o(t["u"]) and rng.random() < q:
                t["u"] = ["o"] + t["u"][1:] if t["u"][0] == "qo" else ["o"] + t["u"]
    return [set_w(t) for t in run], [set_w(t) for t in lab]


# ------------------------------------------------------------------ generator material (Voynich FIT only)
def pools():
    if "pools" not in _C:
        S._CACHE.pop("pools", None)
        S._CACHE["voy"] = half("fit")[0]
        _C["pools"] = S.pools()
        tab = json.load(open(BASE / "results53" / "fit.json"))["tables"]
        _C["T"], _C["P"] = tab["T"], tab["P"]
    return _C["pools"]


class Sampler:
    """Weighted sampling from a Counter with weights count**alpha (deterministic order)."""

    def __init__(self, counter, alpha=1.0, k=None):
        items = sorted(((c, n) for c, n in counter.items() if k is None or len(c) == k), key=lambda x: (-x[1], x[0]))
        self.items = [c for c, _ in items]
        w = np.array([n for _, n in items], float) ** alpha
        self.cum = np.cumsum(w).tolist()

    def __call__(self, rng):
        return self.items[__import__("bisect").bisect_left(self.cum, rng.random() * self.cum[-1])]

    def unique(self, rng, used, tries=200):
        for _ in range(tries):
            c = self(rng)
            if c not in used:
                used.add(c)
                return c
        return self(rng)


def lines_of(run):
    lines = collections.OrderedDict()
    for i, t in enumerate(run):
        lines.setdefault(t["ln"], []).append(i)
    return list(lines.values())


# ------------------------------------------------------------------ R1
R1_SPACE = {"R": (10, 400, "log"), "alpha": (0.2, 1.5, "lin"), "lam": (0.0, 3.0, "lin"), "c": (0.0, 0.5, "lin")}
N_CAND = 8


def gen_R1(par, seed, half_name):
    P = pools()
    T, Pf = _C["T"], _C["P"]
    rng = random.Random(seed)
    run, lab = half(half_name)
    R = max(2, int(round(par["R"])))
    sp = {k: Sampler(P[k], par["alpha"]) for k in ("pre", "core", "suf")}
    tables, ptr = {}, {}

    def table(key):
        if key not in tables:
            rows = [(sp["pre"](rng), sp["core"](rng), sp["suf"](rng)) for _ in range(R)]
            tables[key] = (rows, rng.randrange(1, R), rng.randrange(1, R))
            ptr[key] = rng.randrange(R)
        return tables[key]

    def read(key, j):
        rows, d1, d2 = table(key)
        r = (ptr[key] + j) % R
        u = list(rows[r][0]) + list(rows[(r + d1) % R][1]) + list(rows[(r + d2) % R][2])
        return u or list(rows[(r + d2) % R][2]) or ["y"]

    def advance(key):
        ptr[key] = (ptr[key] + 1) % R

    cur_pg, prev_ix = None, []
    for ix in lines_of(run):
        t0 = run[ix[0]]
        if t0["pg"] != cur_pg:
            cur_pg, prev_ix = t0["pg"], []
        key = cell(t0)
        written = []
        for j, i in enumerate(ix):
            if j == 0:
                w = read(key, 0)
                advance(key)
            else:
                cands = [read(key, q) for q in range(N_CAND if par["lam"] > 0 else 1)]
                advance(key)
                if len(cands) > 1:
                    row = T.get(written[-1][-1])
                    wts = [1.0] * len(cands) if row is None else \
                        [(row.get(x[0], 1e-4) / Pf.get(x[0], 1e-4)) ** par["lam"] for x in cands]
                    w = rng.choices(cands, weights=wts)[0]
                else:
                    w = cands[0]
                if prev_ix and rng.random() < par["c"]:
                    pj = rng.choice(prev_ix)
                    src = list(run[pj]["u"])
                    v = S.edit(rng, src)
                    if par.get("directed") or rng.random() < 0.5:
                        w = v                       # variant in the later line (R1d: always)
                    else:
                        w = src                     # addendum A change 4: the earlier line takes the variant
                        run[pj]["u"] = list(v) or ["y"]
            run[i]["u"] = list(w) or ["y"]
            written.append(run[i]["u"])
        prev_ix = list(ix)
    for t in lab:
        key = ("LABEL", t["pg"])
        t["u"] = read(key, 0)
        advance(key)
    return apply_edges(run, lab, seed, par.get("e1", "SPELL"))


# ------------------------------------------------------------------ sources (R2 / R3)
VOW = set("aeiouy")


def syllabify(w):
    if not w.isalpha() or not any(c in VOW for c in w):
        return [w]
    nuc = []
    i = 0
    while i < len(w):
        if w[i] in VOW:
            j = i
            while j < len(w) and w[j] in VOW:
                j += 1
            nuc.append((i, j))
            i = j
        else:
            i += 1
    cuts = []
    for (a, b), (c, d) in zip(nuc[:-1], nuc[1:]):
        k = c - b
        cuts.append(b if k <= 1 else b + 1)
    out, s = [], 0
    for c in cuts:
        out.append(w[s:c])
        s = c
    out.append(w[s:])
    return [x for x in out if x]


def culpeper(half_name):
    """Entries as lists of clauses (addendum A change 4; data107/culpeper_clauses.json, 1074)."""
    key = ("culp", half_name)
    if key not in _C:
        E = [e["clauses"] for e in json.load(open(BASE / "data107" / "culpeper_clauses.json"))]
        _C[key] = [e for k, e in enumerate(E) if (k % 2 == 0) == (half_name == "fit")]
    return _C[key]


PLINY = (BASE / "ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/"
         "data/meaningful/texts/Historical - Latin - Technical - Pliny's Natural History.txt")


def pliny(half_name):
    key = ("pliny", half_name)
    if key not in _C:
        import re
        raw = open(PLINY, encoding="utf-8").read().split("\n")[38000:51500]
        ents, cur = [], [[]]
        for line in raw:
            if not line.strip():
                cur = [c for c in cur if c]
                if cur:
                    ents.append(cur)
                cur = [[]]
                continue
            for tok in re.findall(r"[A-Za-z]+|[.,;:?!]", line):
                if tok in ".,;:?!":
                    if cur[-1]:
                        cur.append([])
                else:
                    cur[-1].append(tok.lower().replace("v", "u").replace("j", "i"))
        cur = [c for c in cur if c]
        if cur:
            ents.append(cur)
        _C[key] = [e for k, e in enumerate(ents) if (k % 2 == 0) == (half_name == "fit")]
    return _C[key]


def source(name, half_name):
    return culpeper(half_name) if name == "culpeper" else pliny(half_name)


def flat(entries):
    return [[w for c in e for w in c] for e in entries]


def lay_entries(run, entries, kappa, rng, mode="clause"):
    """Words (strings) for every running token.  mode 'clause' (addendum A): every line starts at a clause
    start; a clause cut by the line end is dropped; the next line takes the next clause (kappa) or the next
    entry; a paragraph start begins a new entry; lines never span entries.  mode 'word' (original R2, arm
    R2w): the line continues word by word (kappa) or begins the next entry."""
    ne = len(entries)
    e, c, pos, first = rng.randrange(ne), 0, 0, True
    out = [None] * len(run)
    for ix in lines_of(run):
        n = len(ix)
        t0 = run[ix[0]]
        if not first and (t0.get("pi") or rng.random() >= kappa):
            e, c, pos = (e + 1) % ne, 0, 0
        first = False
        for guard in range(ne + 2):
            if mode == "clause":
                ws, k = [], c
                while len(ws) < n and k < len(entries[e]):
                    ws += entries[e][k]
                    k += 1
                if len(ws) >= n:
                    c = k
                    break
            else:
                fl = [w for cl in entries[e] for w in cl]
                if len(fl) - pos >= n:
                    ws = fl[pos:pos + n]
                    pos += n
                    break
            e, c, pos = (e + 1) % ne, 0, 0
        else:
            raise RuntimeError("no entry long enough")
        for k, i in enumerate(ix):
            out[i] = ws[k]
    return out


def headwords(entries):
    out = []
    for e in flat(entries):
        out += [w for w in e[:3] if w.isalpha() and len(w) >= 4]
    return out


def edit_unit(rng, code, unit_sampler):
    """R2cf homophone variant: one random unit substituted (no Voynich edit rule)."""
    code = list(code)
    j = rng.randrange(len(code))
    for _ in range(20):
        u = unit_sampler(rng)
        if u != code[j]:
            break
    code[j] = u
    return code


class Homo:
    """Persistent homophone choice: variant kept with probability 1 - v, else switched."""

    def __init__(self, v, rng, variant=None):
        self.v, self.rng, self.state, self.var = v, rng, {}, {}
        self.variant = variant or (lambda r, c: S.edit(r, list(c)))

    def pick(self, key, code):
        if self.v <= 0:
            return code
        if key not in self.var:
            self.var[key] = [code, self.variant(self.rng, code)]
            self.state[key] = 0
        if self.rng.random() < self.v:
            self.state[key] ^= 1
        return self.var[key][self.state[key]]


def code_len(m, rng):
    if m <= 2:
        return 1 if rng.random() < 2 - m else 2
    return 2 if rng.random() < 3 - m else 3


def unit_marginals():
    """R2cf material: FIT unit unigram and first / interior / last unit marginals (words without @)."""
    if "umarg" not in _C:
        fr = half("fit")[0]
        allu, fu, mu, lu = (collections.Counter() for _ in range(4))
        for t in fr:
            u = t["u"]
            if any(x.startswith("@") or x == "'" for x in u):
                continue
            allu.update((x,) for x in u)
            fu[(u[0],)] += 1
            lu[(u[-1],)] += 1
            mu.update((x,) for x in u[1:-1])
        _C["umarg"] = {"all": allu, "ini": fu, "med": mu, "fin": lu}
    return _C["umarg"]


# ------------------------------------------------------------------ R2 / R2cf
R2_SPACE = {"m": (1.0, 3.0, "lin"), "pi": (0.0, 1.0, "lin"), "v": (0.0, 0.6, "lin"), "kappa": (0.0, 1.0, "lin")}


def gen_R2(par, seed, half_name, src="culpeper", chunk_free=False, mode="clause"):
    P = pools()
    rng = random.Random(seed)
    run, lab = half(half_name)
    entries = source(src, half_name)
    words = lay_entries(run, entries, par["kappa"], rng, mode)
    heads = headwords(entries)
    lab_words = [rng.choice(heads) for _ in lab]
    syl = {w: syllabify(w) for w in set(words) | set(lab_words)}
    freq = collections.Counter(s for w in words for s in syl[w])
    for w in lab_words:
        freq.update(syl[w])
    used = collections.defaultdict(set)
    if chunk_free:
        U = unit_marginals()
        us = {pk: Sampler(U[pk], 1.0) for pk in ("ini", "med", "fin", "all")}

        def draw(pk, k):
            for _ in range(200):
                if pk == "ini":
                    c = us["ini"](rng) + tuple(us["med"](rng)[0] for _ in range(k - 1))
                elif pk == "fin":
                    c = tuple(us["med"](rng)[0] for _ in range(k - 1)) + us["fin"](rng)
                else:
                    c = tuple(us[pk](rng)[0] for _ in range(k))
                if c not in used[(pk, k)]:
                    break
            used[(pk, k)].add(c)
            return list(c)
        homo = Homo(par["v"], rng, variant=lambda r, c: edit_unit(r, c, lambda rr: us["all"](rr)[0]))
    else:
        samp = {(pk, k): Sampler(P[pk], 1.0, k) for pk in ("ini", "med", "fin", "all") for k in (1, 2, 3)}

        def draw(pk, k):
            return list(samp[(pk, k)].unique(rng, used[(pk, k)]))
        homo = Homo(par["v"], rng)
    pre = Sampler(P["pre"], 1.0)
    book, mono = {}, {}
    for s, _ in sorted(freq.items(), key=lambda x: (-x[1], x[0])):
        k = code_len(par["m"], rng)
        if rng.random() < par["pi"]:
            for pos, pk in (("i", "ini"), ("m", "med"), ("f", "fin")):
                book[(s, pos)] = draw(pk, k)
        else:
            c = draw("all", k)
            for pos in ("i", "m", "f"):
                book[(s, pos)] = c
        mono[s] = [] if chunk_free else list(pre(rng))

    def enc(w):
        ss = syl[w]
        if len(ss) == 1:
            return mono[ss[0]] + homo.pick((ss[0], "f"), book[(ss[0], "f")])
        u = []
        for j, s in enumerate(ss):
            pos = "i" if j == 0 else ("f" if j == len(ss) - 1 else "m")
            u += homo.pick((s, pos), book[(s, pos)])
        return u

    for t, w in zip(run, words):
        t["u"] = enc(w) or ["y"]
    for t, w in zip(lab, lab_words):
        t["u"] = enc(w) or ["y"]
    return apply_edges(run, lab, seed, par.get("e1", "SPELL"))


def gen_R2cf(par, seed, half_name, src="culpeper"):
    return gen_R2(par, seed, half_name, src=src, chunk_free=True)


# ------------------------------------------------------------------ R3
R3_SPACE = {"cov": (0.1, 0.8, "lin"), "trunc": (1.0, 3.0, "lin"), "v": (0.0, 0.6, "lin"), "kappa": (0.0, 1.0, "lin")}


def gen_R3(par, seed, half_name, src="culpeper"):
    P = pools()
    rng = random.Random(seed)
    run, lab = half(half_name)
    entries = source(src, half_name)
    words = lay_entries(run, entries, par["kappa"], rng)
    heads = headwords(entries)
    lab_words = [rng.choice(heads) for _ in lab]
    wc = collections.Counter(words)
    wc.update(lab_words)
    tot = sum(wc.values())
    sp = {k: Sampler(P[k], 1.0) for k in ("pre", "core", "suf")}
    nom, used, acc = {}, set(), 0
    for w, n in sorted(wc.items(), key=lambda x: (-x[1], x[0])):
        if acc / tot >= par["cov"]:
            break
        for _ in range(200):
            c = sp["pre"](rng) + sp["core"](rng) + sp["suf"](rng)
            if c and c not in used:
                break
        used.add(c)
        nom[w] = list(c) or ["y"]
        acc += n
    last = collections.Counter(w[-1] for w in wc.elements())
    sufs = [c for c, _ in sorted(P["suf"].items(), key=lambda x: (-x[1], x[0])) if c]
    fmap = {ch: list(sufs[k % len(sufs)]) for k, (ch, _) in enumerate(sorted(last.items(), key=lambda x: (-x[1], x[0])))}
    s1, s2 = Sampler(P["all"], 1.0, 1), Sampler(P["all"], 1.0, 2)
    used1, used2 = set(), set()
    sylf = collections.Counter(s for w in wc.elements() if w not in nom for s in syllabify(w))
    scode = {}
    for s, _ in sorted(sylf.items(), key=lambda x: (-x[1], x[0])):
        scode[s] = list(s1.unique(rng, used1) if rng.random() < 0.5 else s2.unique(rng, used2))
    fl = math.floor(par["trunc"])
    short = {}
    for w in wc:
        if w in nom:
            continue
        t = fl + (1 if rng.random() < par["trunc"] - fl else 0)
        ss = syllabify(w)[:t]
        short[w] = [x for s in ss for x in scode[s]] + fmap[w[-1]]
    homo = Homo(par["v"], rng)

    def enc(w):
        return homo.pick(w, nom[w]) if w in nom else short[w]

    for t, w in zip(run, words):
        t["u"] = enc(w) or ["y"]
    for t, w in zip(lab, lab_words):
        t["u"] = enc(w) or ["y"]
    return apply_edges(run, lab, seed, par.get("e1", "SPELL"))


# ------------------------------------------------------------------ effective fitted parameters (addendum A change 6)
def effective_params(fam):
    """Distinct Voynich-FIT-derived numbers each generator draws on (non-zero table entries), plus the
    shared E1-E3 calibrations (both E1 arms counted separately) and the 4 knobs + E1 arm."""
    P = pools()
    cal = calib()
    n = lambda c: sum(1 for v in c.values() if v)  # noqa: E731
    spell_n = sum(len(a) for a in cal["spell_any"]["map"].values()) + len(cal["spell_any"]["res"])
    set_n = len(cal["set"][0]) + 1
    shared = {"E1_SPELL": spell_n, "E1_SET": set_n, "E2": len(cal["mg_cov"]) + 2, "E3": 1}
    edit_tables = n(P["pre"]) + n(P["suf"])   # sim37.edit draws prefix / suffix replacements from these
    if fam in ("R1", "R1d"):
        own = {"slot_pools": n(P["pre"]) + n(P["core"]) + n(P["suf"]),
               "junction_T": sum(len(r) for r in _C["T"].values()), "junction_P": len(_C["P"])}
    elif fam in ("R2", "R2w"):
        own = {"chunk_pools": sum(n(P[k]) for k in ("ini", "med", "fin")) + n(P["all"]), "pre_pool": n(P["pre"]),
               "edit_tables": edit_tables}
    elif fam == "R2cf":
        U = unit_marginals()
        own = {"unit_marginals": sum(n(U[k]) for k in ("all", "ini", "med", "fin"))}
    elif fam == "R3":
        own = {"slot_pools": n(P["pre"]) + n(P["core"]) + n(P["suf"]),
               "chunk_pools_1_2": sum(1 for c, v in P["all"].items() if v and len(c) <= 2), "edit_tables": edit_tables}
    else:
        own = {"unit_ranks": n(P["unit"])}
    return {"own": own, "shared": shared, "knobs": 5 if fam not in ("N1", "N2") else 0,
            "total_SPELL": sum(own.values()) + spell_n + shared["E2"] + 1 + 5,
            "total_SET": sum(own.values()) + set_n + shared["E2"] + 1 + 5}


# ------------------------------------------------------------------ negatives N1 / N2 and controls
NEG = {"N1": {"homo": "lavinde"}, "N2": {"nomen": {"cov": 0.10, "len": 2, "var": 1}}}


def lay_text(run, words_u):
    out = []
    for t, u in zip(run, words_u):
        out.append(set_w(dict(t, u=list(u))))
    return out


def bede_words(name="latin_bede"):
    return [list(t["u"]) for t in L.load_corpus(name, version=VERSION)]


def gen_N(name, seed, half_name, e1="SPELL"):
    rng = random.Random(seed)
    run, lab = half(half_name)
    bw = bede_words()
    off = rng.randrange(len(bw))
    seq = [bw[(off + k) % len(bw)] for k in range(len(run))]
    labw = [rng.choice(bw) for _ in lab]
    plain = [{"w": "".join(u), "u": u} for u in seq + labw]
    enc = lib104.encipher(plain, NEG[name], 1040000 + seed, "latin")
    sig = collections.Counter(x for t in enc for x in t["u"])
    vu = [c for c, _ in sorted(pools()["unit"].items(), key=lambda x: (-x[1], x[0]))]
    order = [s for s, _ in sorted(sig.items(), key=lambda x: (-x[1], x[0]))]
    mp = {s: (vu[k] if k < len(vu) else vu[len(vu) - 1 - (k - len(vu)) % len(vu)]) for k, s in enumerate(order)}
    us = [[mp[x] for x in t["u"]] or ["y"] for t in enc]
    run = lay_text(run, us[:len(run)])
    lab = lay_text(lab, us[len(run):])
    return apply_edges(run, lab, seed, e1)


def control(name, seed=0, half_name="eval"):
    run, lab = half(half_name)
    if name in ("latin_bede", "italian_dante"):
        return lay_text(run, bede_words(name)), []
    if name == "encrypted_bede":
        enc = L.substitution_encrypt(L.load_corpus("latin_bede", version=VERSION), seed=1)[0]
        return lay_text(run, [t["u"] for t in enc]), []
    if name == "timm":
        tm = K51.control("timm")
        pg = half_pages(half_name)
        sub = [t for t in tm if t["pg"] in pg]
        if len(sub) == len(run):
            return lay_text(run, [t["u"] for t in sub]), []
        return lay_text(run, [t["u"] for t in tm]), []
    if name == "shuffled":
        return L.shuffle_tokens(run, "within_page", 107300 + seed), lab
    raise ValueError(name)


GEN = {"R1": gen_R1, "R2": gen_R2, "R2cf": gen_R2cf, "R3": gen_R3}
SPACE = {"R1": R1_SPACE, "R2": R2_SPACE, "R2cf": R2_SPACE, "R3": R3_SPACE}


def from_unit(space, x):
    out = {}
    for (k, (lo, hi, kind)), u in zip(space.items(), x):
        out[k] = math.exp(math.log(lo) + u * (math.log(hi) - math.log(lo))) if kind == "log" else lo + u * (hi - lo)
    return out


def jdump(obj, path):
    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else round(float(o), 6)
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    with open(path, "w") as f:
        json.dump(clean(obj), f, indent=1, ensure_ascii=False)
