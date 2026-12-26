#!/usr/bin/env python3
"""Round 88 library (prereg scripts88/PREREG88_LINE_START_72B.md, #327).

Round-72 machinery (scripts72/721_conservation.py: Corp, eligible, shuffle, add_prefix, stems, G) with
 - R_prereg = sum of the clipped r_u (round 72 prereg line 30); R_code = 1 - one_r reported beside it;
 - length matching (LM): mid-line reference reweighted by unit length to the non-P line-start lengths;
 - measures M1 lambda, M2 S (z vs shuffle + operation null), M3 stem conservation Cs (z vs shuffle null),
   M4 family-ratio dispersion D, M5 band share B18;
 - simulated scribes SPELL, SET, WRAP (and combinations), ADD, LEX-freq, calibrated on FIT.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, random, pathlib, collections, importlib.util
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
_spec = importlib.util.spec_from_file_location("c721", BASE / "scripts72" / "721_conservation.py")
M = importlib.util.module_from_spec(_spec)
sys.modules["c721"] = M
_spec.loader.exec_module(M)
K51 = M.K51
RES = BASE / "results88"
RES.mkdir(exist_ok=True)
PFX_V, PFX_P = M.PFX_V, M.PFX_P
NPROC = 3
K_STEMS = 18
N_NULL = 30
STATS = ["C", "B", "S", "P"]
eligible, shuffle, add_prefix, is_p, has_at, gstat, rescale = (M.eligible, M.shuffle, M.add_prefix, M.is_p,
                                                                M.has_at, M.gstat, M.rescale)
line_filter, _keep, holm, phi_upper, jdump = M.line_filter, M._keep, M.holm, M.phi_upper, M.jdump


def ref_counts(LS, MID, pfx, lm):
    raw = collections.Counter(MID)
    if not lm:
        return {w: float(n) for w, n in raw.items()}
    ls_len = collections.Counter(len(w) for w in LS if not is_p(w, pfx))
    md_len = collections.Counter(len(w) for w in MID if not is_p(w, pfx))
    nl, nm = sum(ls_len.values()), sum(md_len.values())
    f = {L: (ls_len[L] / nl) / (md_len[L] / nm) for L in md_len if md_len[L]} if nl and nm else {}
    return {w: n * f.get(len(w), 1.0) for w, n in raw.items()}


def fit_r(LS, mc, Mn, pfx):
    """r_u from the first-unit margin; returns clipped r_u, R_prereg (sum clipped), R_code (1 - one_r)."""
    N = len(LS)
    lc = collections.Counter(LS)
    m_nonp = sum(c for w, c in mc.items() if not is_p(w, pfx)) / Mn
    ls_nonp = sum(c for w, c in lc.items() if not is_p(w, pfx)) / N
    one_r = ls_nonp / m_nonp if m_nonp > 0 else 1.0
    r_u = {}
    for u in pfx:
        mu = sum(c for w, c in mc.items() if is_p(w, pfx) and w[0] == u) / Mn
        lu = sum(c for w, c in lc.items() if is_p(w, pfx) and w[0] == u) / N
        r_u[u] = max(0.0, lu - one_r * mu)
    return r_u, sum(r_u.values()), 1.0 - one_r


def stems_lm(mc, Mn, N, pfx):
    fam = collections.defaultdict(float)
    for w, c in mc.items():
        if has_at(w):
            continue
        if w[0] not in pfx:
            fam[w] += c
        elif len(w) >= 2 and w[1] not in pfx:
            fam[w[1:]] += c
    cand = [(N * c / Mn, x) for x, c in fam.items() if N * c / Mn >= M.MIN_FAM]
    cand.sort(key=lambda t: (-t[0], t[1]))
    return [x for _, x in cand[:M.MAX_STEMS]]


def lines_of(c, lfilter):
    return [ix for ix in eligible(c) if _keep(c, ix, lfilter)]


def stats(c, pfx, lfilter=None, lm=True, detail=False, R_mode="prereg"):
    """Round-72 C/B/S/P/phi with R_prereg (or R_code) and LM; plus Cs, D, B18, lambda."""
    lines = lines_of(c, lfilter)
    LS = [c.words[ix[0]] for ix in lines]
    MID = [c.words[i] for ix in lines for i in ix[1:-1]]
    N = len(LS)
    mc = ref_counts(LS, MID, pfx, lm)
    Mn = sum(mc.values())
    r_u, R_pre, R_code = fit_r(LS, mc, Mn, pfx)
    Ru = max(R_pre if R_mode == "prereg" else R_code, 0.0)
    S = stems_lm(mc, Mn, N, pfx)
    Sset = set(S)
    m = lambda w: mc.get(w, 0.0) / Mn  # noqa: E731
    mPX = {x: sum(m((u,) + x) for u in pfx) for x in S}
    bare, pf, cell = collections.Counter(), collections.Counter(), collections.Counter()
    other_nonp = other_p = 0
    for w in LS:
        if is_p(w, pfx):
            x = w[1:]
            if x in Sset:
                pf[x] += 1
                cell[(w[0], x)] += 1
            else:
                other_p += 1
        else:
            if w in Sset:
                bare[w] += 1
            else:
                other_nonp += 1
    Of = [bare[x] + pf[x] for x in S]
    Ef = [N * (m(x) + mPX[x] - Ru * mPX[x]) for x in S]
    Oc, Ec = Of + [N - sum(Of)], Ef + [N - sum(Ef)]
    C = gstat(Oc, Ec)
    phi = 0.5 * sum(abs(o - e) for o, e in zip(Oc, Ec)) / N
    Ob = [bare[x] for x in S] + [other_nonp]
    Eb = [N * (1 - Ru) * m(x) for x in S]
    Eb = rescale(Eb + [sum(Ob) - sum(Eb)], sum(Ob))
    B = gstat(Ob, Eb)
    Op = [pf[x] for x in S] + [other_p]
    Ep = [N * ((1 - Ru) * mPX[x] + Ru * m(x)) for x in S]
    nP = sum(Op)
    Ep = rescale(Ep + [nP - sum(Ep)], nP) if nP else Ep + [0]
    Sg = gstat(Op, Ep)
    keys = [(u, x) for u in pfx for x in S]
    Ok = [cell[k] for k in keys]
    Ek = [N * ((1 - Ru) * m((u,) + x) + r_u[u] * m(x)) for u, x in keys]
    nk = sum(Ok)
    P = gstat(Ok, rescale(Ek, nk)) if nk else 0.0
    # Part B measures on the top-K stems, naive (no-operation) LM family expectation
    T = S[:K_STEMS]
    Ofk = [bare[x] + pf[x] for x in T]
    Efk = [N * (m(x) + mPX[x]) for x in T]
    Cs = gstat(Ofk + [N - sum(Ofk)], Efk + [N - sum(Efk)])
    lr = [math.log((o + 0.5) / (e + 0.5)) for o, e in zip(Ofk, Efk)]
    D = float(np.std(lr, ddof=1)) if len(lr) > 1 else 0.0
    ratios = [o / e if e > 0 else None for o, e in zip(Ofk, Efk)]
    B18 = sum(1 for r in ratios if r is not None and 0.7 <= r <= 1.4)
    ls_np = [len(w) for w in LS if not is_p(w, pfx)]
    md_np = [len(w) for w in MID if not is_p(w, pfx)]
    lam = (np.mean(ls_np) / np.mean(md_np)) if ls_np and md_np else None
    out = {"N": N, "n_mid": len(MID), "R": Ru, "R_prereg": R_pre, "R_code": R_code, "r_u": r_u,
           "n_stems": len(S), "n_top": len(T), "C": C, "B": B, "S": Sg, "P": P, "phi": phi,
           "Cs": Cs, "D": D, "B18": B18, "lambda": float(lam) if lam is not None else None, "n_P_initial": nP}
    if detail:
        midf = collections.Counter(MID)
        rs = [r for r in ratios]
        if len(T) >= 3:
            fr = [math.log(midf[x] + sum(midf[(u,) + x] for u in pfx) + 0.5) for x in T]
            out["spearman_ratio_freq"] = spearman(lr, fr)
        out["stems"] = []
        for x, o, e, r in zip(T, Ofk, Efk, rs):
            byp = {u: cell[(u, x)] for u in pfx}
            pref = max(byp, key=lambda u: byp[u]) if pf[x] else None
            out["stems"].append({"stem": ".".join(x), "O_bare": bare[x], "O_pfx": pf[x], "O_fam": o,
                                 "E_fam_LM": e, "E_fam_LM_opcorr": N * (m(x) + mPX[x] - Ru * mPX[x]),
                                 "ratio": r, "poisson_sd_ratio": (math.sqrt(e) / e) if e > 0 else None,
                                 "pref": pref, "pref_share": (byp[pref] / pf[x]) if pref else None,
                                 "by_prefix": byp})
    return out


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    if ra.std() == 0 or rb.std() == 0:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


# ------------------------------------------------------------------ nulls and scoring
def _null_one(args):
    c, pfx, lf, r_u, seed, lm = args
    s = shuffle(c, seed)
    sh = stats(s, pfx, lf, lm)
    a = add_prefix(s, r_u, seed + 500000)
    op = stats(a, pfx, lf, lm)
    return {k: op[k] for k in STATS + ["phi", "R"]}, {k: sh[k] for k in ("Cs", "D", "R", "lambda")}


def zs(obs, arr):
    a = np.array(arr, dtype=float)
    mu, sd = float(a.mean()), float(a.std(ddof=1))
    z = (obs - mu) / sd if sd > 0 else 0.0
    return {"obs": obs, "null_mean": mu, "null_sd": sd, "z": z, "p": phi_upper(z)}


def score(c, pfx, lf=None, n_null=N_NULL, seed0=0, pool=None, lm=True, detail=False, empirical=False):
    obs = stats(c, pfx, lf, lm, detail=detail)
    jobs = [(c, pfx, lf, obs["r_u"], seed0 + j, lm) for j in range(n_null)]
    res = pool.map(_null_one, jobs) if pool is not None else [_null_one(j) for j in jobs]
    ops, shs = [r[0] for r in res], [r[1] for r in res]
    summ = {k: zs(obs[k], [n[k] for n in ops]) for k in STATS + ["phi"]}
    summ["Cs"] = zs(obs["Cs"], [n["Cs"] for n in shs])
    summ["D_null_mean"] = float(np.mean([n["D"] for n in shs]))
    summ["E"] = zs(obs["R_prereg"], [n["R"] for n in shs])
    if empirical:
        for k in STATS + ["Cs"]:
            arr = np.array([n[k] for n in (shs if k == "Cs" else ops)])
            summ[k]["p_emp"] = (1 + int((arr >= obs[k]).sum())) / (len(arr) + 1)
    summ["holm"] = holm({k: summ[k]["p"] for k in STATS})
    summ["phi_ex"] = obs["phi"] - summ["phi"]["null_mean"]
    summ["rho"] = summ["phi_ex"] / obs["R"] if obs["R"] >= 0.02 else None
    meas = {"M1": obs["lambda"], "M2": summ["S"]["z"], "M3": summ["Cs"]["z"], "M4": obs["D"], "M5": obs["B18"]}
    return {"obs": obs, "summary": summ, "measures": meas}


# ------------------------------------------------------------------ corpora
def voynich_corp():
    return M.voynich_corp()


def quire_pages(c, half):
    return M.quire_pages(c, half)


def first_pages_with(c, n_lines):
    pages, cnt, seen = [], 0, set()
    per = collections.Counter(c.pg[ix[0]] for ix in eligible(c))
    for p in c.pg:
        if p in seen:
            continue
        seen.add(p)
        pages.append(p)
        cnt += per[p]
        if cnt >= n_lines:
            break
    return set(pages)


# ------------------------------------------------------------------ calibration on FIT
def calibrate(v, fit_pages, pfx=PFX_V, n_map=10):
    lf = line_filter(v, fit_pages)
    lines = lines_of(v, lf)
    LS = [v.words[ix[0]] for ix in lines]
    MID = [v.words[i] for ix in lines for i in ix[1:-1]]
    N = len(LS)
    mc = ref_counts(LS, MID, pfx, True)
    Mn = sum(mc.values())
    r_u, R_pre, R_code = fit_r(LS, mc, Mn, pfx)
    lc = collections.Counter(LS)
    m = lambda w: mc.get(w, 0.0) / Mn  # noqa: E731
    S40 = stems_lm(mc, Mn, N, pfx)
    exc = {x: {u: max(0.0, lc[(u,) + x] - N * m((u,) + x)) for u in pfx} for x in S40}
    tot = sorted(S40, key=lambda x: (-sum(exc[x].values()), x))

    def spell_map(k):
        out = {}
        for x in tot[:k]:
            t = sum(exc[x].values())
            if t <= 0:
                continue
            pi = min(1.0, t / (N * m(x))) if m(x) > 0 else 0.0
            out[x] = {"pi": pi, "dist": {u: exc[x][u] / t for u in pfx if exc[x][u] > 0}}
        return out
    sexc = {w: max(0.0, lc[w] - N * m(w)) for w in lc if is_p(w, pfx) and not has_at(w)}
    V = sorted((w for w, e in sexc.items() if e > 0), key=lambda w: (-sexc[w], w))
    q = sum(sexc[w] for w in V) / N
    raw = collections.Counter(MID)
    ptypes = sorted((w for w in raw if is_p(w, pfx) and not has_at(w)), key=lambda w: (-raw[w], w))
    return {"N_fit": N, "r_u": r_u, "R_prereg": R_pre, "R_code": R_code,
            "spell": spell_map(n_map), "spell5": spell_map(5), "spell20": spell_map(20),
            "set_V": V, "set_w": [sexc[w] for w in V], "set_q": q,
            "lexfreq_types": ptypes, "lexfreq_w": [raw[w] for w in ptypes]}


# ------------------------------------------------------------------ simulated scribes
def spell(c, smap, seed):
    rng = random.Random(seed)
    w = list(c.words)
    for ix in eligible(c):
        x = w[ix[0]]
        if x in smap and rng.random() < smap[x]["pi"]:
            us = list(smap[x]["dist"])
            u = rng.choices(us, weights=[smap[x]["dist"][k] for k in us])[0]
            w[ix[0]] = (u,) + x
    return c.copy_with(w)


def set_scribe(c, V, wts, q, seed):
    rng = random.Random(seed)
    w = list(c.words)
    cum = np.cumsum(wts)
    for ix in eligible(c):
        if rng.random() < q:
            k = int(np.searchsorted(cum, rng.random() * cum[-1], side="right"))
            w[ix[0]] = V[min(k, len(V) - 1)]
    return c.copy_with(w)


def wrap(c, meta):
    """Greedy word wrap of each page's (current, e.g. shuffled) word stream into the real line widths.
    meta: per-line list of dicts (pg, width, pi, cu, hd) in corpus order (from the real corpus)."""
    toks = []
    bypage = collections.OrderedDict()
    for ix, md in zip(c.lines, meta):
        bypage.setdefault(md["pg"], []).append((ix, md))
    for pg, lst in bypage.items():
        stream = [c.words[i] for ix, _ in lst for i in ix]
        widths = [md["width"] for _, md in lst]
        med = float(np.median(widths))
        k, li = 0, 0
        while k < len(stream):
            if li < len(lst):
                md, W = lst[li][1], lst[li][1]["width"]
            else:
                md, W = dict(lst[-1][1], pi=False), med
            cur, used = [], 0
            while k < len(stream):
                add = len(stream[k]) + (1 if cur else 0)
                if cur and used + add > W:
                    break
                cur.append(stream[k])
                used += add
                k += 1
            for j, wd in enumerate(cur):
                toks.append({"u": list(wd), "pg": pg, "ln": f"{pg}:w{li}", "pi": bool(md["pi"]) and j == 0,
                             "lt": "paragraph", "cu": md["cu"], "hd": md["hd"]})
            li += 1
    return M.Corp(toks)


def line_meta(c, tokens):
    out = []
    for ix in c.lines:
        t = tokens[ix[0]]
        out.append({"pg": t["pg"], "width": sum(len(c.words[i]) for i in ix) + len(ix) - 1,
                    "pi": bool(t.get("pi")), "cu": t.get("cu"), "hd": t.get("hd")})
    return out


MODELS = ["SPELL", "SET", "WRAP", "SPELL+WRAP", "SET+WRAP"]


def build(kind, v, meta, cal, seed):
    s = shuffle(v, seed)
    if "WRAP" in kind:
        s = wrap(s, meta)
    if kind.startswith("SPELL"):
        mp = cal["spell"] if kind != "SPELL5" and kind != "SPELL20" else cal[kind.lower()]
        s = spell(s, mp, seed + 1)
    elif kind.startswith("SET"):
        s = set_scribe(s, cal["set_V"], cal["set_w"], cal["set_q"], seed + 2)
    elif kind == "ADD":
        s = add_prefix(s, cal["r_u"], seed + 1)
    elif kind == "LEX_freq":
        s = set_scribe(s, cal["lexfreq_types"], cal["lexfreq_w"], cal["R_prereg"], seed + 3)
    return s
