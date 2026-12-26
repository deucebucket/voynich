#!/usr/bin/env python3
"""Round 72: conservation at the line start (prereg scripts72/PREREG72_LINE_START_CONSERVATION.md, #289).

Library: compact corpora (word tuples + skeleton), within-page shuffle, the prefix operation (ADD),
the operation-model fit (R, r_u from the first-unit margin), the four statistics C, B, S, P, phi,
and the own-shuffle-under-operation null.
Run as a script: Voynich EVAL (primary), full, FIT, strata, PFX_data sensitivity -> results72/voynich.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, time, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts51"))
sys.path.insert(0, str(BASE / "scripts53"))
import common51 as K51  # noqa: E402
import common53 as K53  # noqa: E402

L = K51.L
RES = BASE / "results72"
RES.mkdir(exist_ok=True)
PFX_V = ("s", "d", "t", "o", "sh")
PFX_P = ("s", "d", "t", "o", "h")
N_NULL_VOY = 200
N_NULL = 30
SEED_VOY = 72000
NPROC = 3
MIN_FAM = 10.0
MAX_STEMS = 40
STRATA = {"currier_A": ("cu", "A"), "currier_B": ("cu", "B"), "hand_1": ("hd", "1"),
          "hand_2": ("hd", "2"), "hand_3": ("hd", "3")}


# ------------------------------------------------------------------ compact corpus
class Corp:
    """words: list of unit tuples (move under shuffle); everything else is skeleton (fixed by position)."""

    def __init__(self, tokens):
        self.words = [tuple(t["u"]) for t in tokens]
        self.pg = [t["pg"] for t in tokens]
        self.cu = [t.get("cu") for t in tokens]
        self.hd = [t.get("hd") for t in tokens]
        self.lines = L.groups(tokens, "ln")
        self.lmeta = [(tokens[ix[0]].get("lt", "paragraph") == "paragraph" and len(ix) >= 3
                       and not tokens[ix[0]].get("pi")) for ix in self.lines]
        blocks = collections.OrderedDict()
        for i, p in enumerate(self.pg):
            blocks.setdefault(p, []).append(i)
        self.blocks = list(blocks.values())

    def copy_with(self, words):
        c = object.__new__(Corp)
        c.__dict__.update(self.__dict__)
        c.words = words
        return c


def has_at(w):
    return any(x.startswith("@") for x in w)


def eligible(c):
    """Round 51 eligible lines on the current words."""
    return [ix for ix, ok in zip(c.lines, c.lmeta) if ok and not has_at(c.words[ix[0]])]


def shuffle(c, seed):
    rng = random.Random(seed)
    w = list(c.words)
    for b in c.blocks:
        perm = b[:]
        rng.shuffle(perm)
        for i, j in zip(b, perm):
            w[i] = c.words[j]
    return c.copy_with(w)


def add_prefix(c, r_u, seed):
    """ADD scribe: on every eligible line, unit u is prepended to the first word with probability r_u."""
    rng = random.Random(seed)
    units, probs = list(r_u), [r_u[u] for u in r_u]
    cum = np.cumsum(probs)
    w = list(c.words)
    for ix in eligible(c):
        x = rng.random()
        k = int(np.searchsorted(cum, x, side="right"))
        if k < len(units):
            w[ix[0]] = (units[k],) + w[ix[0]]
    return c.copy_with(w)


def line_filter(c, pages=None, stratum=None):
    """Picklable line filter spec: (pages or None, (key, value) or None)."""
    return (frozenset(pages) if pages is not None else None, stratum)


def _keep(c, ix, spec):
    if spec is None:
        return True
    pages, stratum = spec
    i = ix[0]
    if pages is not None and c.pg[i] not in pages:
        return False
    if stratum is not None:
        key, val = stratum
        if (c.cu[i] if key == "cu" else c.hd[i]) != val:
            return False
    return True


# ------------------------------------------------------------------ the operation model and statistics
def is_p(w, pfx):
    return len(w) >= 2 and w[0] in pfx


def gstat(O, E):
    g = 0.0
    for o, e in zip(O, E):
        if o > 0:
            g += o * math.log(o / max(e, 1e-3))
    return 2.0 * g


def rescale(E, total):
    E = [max(e, 1e-3) for e in E]
    s = sum(E)
    return [e * total / s for e in E]


def fit_model(LS, mc, Mn, pfx):
    N = len(LS)
    lc = collections.Counter(LS)
    m_nonp = sum(c for w, c in mc.items() if not is_p(w, pfx)) / Mn
    ls_nonp = sum(c for w, c in lc.items() if not is_p(w, pfx)) / N
    one_r = ls_nonp / m_nonp if m_nonp > 0 else 1.0
    R = 1.0 - one_r
    r_u = {}
    for u in pfx:
        mu = sum(c for w, c in mc.items() if is_p(w, pfx) and w[0] == u) / Mn
        lu = sum(c for w, c in lc.items() if is_p(w, pfx) and w[0] == u) / N
        r_u[u] = max(0.0, lu - one_r * mu)
    return R, r_u


def stems_of(mc, Mn, N, pfx):
    fam = collections.Counter()
    for w, c in mc.items():
        if has_at(w):
            continue
        if w[0] not in pfx:
            fam[w] += c
        elif len(w) >= 2 and w[1] not in pfx:
            fam[w[1:]] += c
    cand = [(N * c / Mn, x) for x, c in fam.items() if N * c / Mn >= MIN_FAM]
    cand.sort(key=lambda t: (-t[0], t[1]))
    return [x for _, x in cand[:MAX_STEMS]]


def mi_table(pairs):
    n = len(pairs)
    if n == 0:
        return 0.0
    pc = collections.Counter(pairs)
    a = collections.Counter(p[0] for p in pairs)
    b = collections.Counter(p[1] for p in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pc.items())


def mi_adj(pairs, n_perm, seed):
    if not pairs:
        return {"mi": None}
    obs = mi_table(pairs)
    rng = random.Random(seed)
    us = [p[0] for p in pairs]
    xs = [p[1] for p in pairs]
    null = []
    for _ in range(n_perm):
        rng.shuffle(us)
        null.append(mi_table(list(zip(us, xs))))
    return {"mi": obs, "null_mean": float(np.mean(null)), "mi_adj": obs - float(np.mean(null)), "n": len(pairs)}


def stats(c, pfx, lfilter=None, detail=False, mi_perm=0):
    lines = [ix for ix in eligible(c) if _keep(c, ix, lfilter)]
    LS = [c.words[ix[0]] for ix in lines]
    MID = [c.words[i] for ix in lines for i in ix[1:-1]]
    N, Mn = len(LS), len(MID)
    mc = collections.Counter(MID)
    R, r_u = fit_model(LS, mc, Mn, pfx)
    Ru = max(R, 0.0)
    S = stems_of(mc, Mn, N, pfx)
    Sset = set(S)
    m = lambda w: mc[w] / Mn  # noqa: E731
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
    # C conservation
    Of = [bare[x] + pf[x] for x in S]
    Ef = [N * (m(x) + mPX[x] - Ru * mPX[x]) for x in S]
    Oc, Ec = Of + [N - sum(Of)], Ef + [N - sum(Ef)]
    C = gstat(Oc, Ec)
    phi = 0.5 * sum(abs(o - e) for o, e in zip(Oc, Ec)) / N
    # B bare depletion
    Ob = [bare[x] for x in S] + [other_nonp]
    Eb = [N * (1 - Ru) * m(x) for x in S]
    Eb = rescale(Eb + [sum(Ob) - sum(Eb)], sum(Ob))
    B = gstat(Ob, Eb)
    # S stems under the prefix
    Op = [pf[x] for x in S] + [other_p]
    Ep = [N * ((1 - Ru) * mPX[x] + Ru * m(x)) for x in S]
    nP = sum(Op)
    Ep = rescale(Ep + [nP - sum(Ep)], nP) if nP else Ep + [0]
    Sg = gstat(Op, Ep)
    # P prefix predictable from the stem
    keys = [(u, x) for u in pfx for x in S]
    Ok = [cell[k] for k in keys]
    Ek = [N * ((1 - Ru) * m((u,) + x) + r_u[u] * m(x)) for u, x in keys]
    nk = sum(Ok)
    P = gstat(Ok, rescale(Ek, nk)) if nk else 0.0
    out = {"N": N, "n_mid": Mn, "R": R, "r_u": r_u, "n_stems": len(S), "C": C, "B": B, "S": Sg, "P": P,
           "phi": phi, "n_P_initial": nP}
    if detail:
        exc = {x: max(0.0, pf[x] - N * (1 - Ru) * mPX[x]) for x in S}
        te, tm = sum(exc.values()), sum(m(x) for x in S)
        kl = None
        if te > 0 and tm > 0:
            kl = sum((exc[x] / te) * math.log2((exc[x] / te) / max(m(x) / tm, 1e-9)) for x in S if exc[x] > 0)
        out["KL_S_bits"] = Sg / (2 * nP) / math.log(2) if nP else None
        out["KL_excess_vs_mid_bits"] = kl
        out["stems"] = [{"stem": ".".join(x), "mid": mc[x], "mid_pfx": int(round(mPX[x] * Mn)),
                         "O_bare": bare[x], "E_bare": N * (1 - Ru) * m(x),
                         "O_pfx": pf[x], "E_pfx": N * ((1 - Ru) * mPX[x] + Ru * m(x)),
                         "O_fam": bare[x] + pf[x], "E_fam": N * (m(x) + mPX[x] - Ru * mPX[x]),
                         "E_fam_naive": N * (m(x) + mPX[x]),
                         "by_prefix": {u: cell[(u, x)] for u in pfx}} for x in S]
        out["remainder"] = {"O": Oc[-1], "E": Ec[-1]}
        if mi_perm:
            ls_pairs = [(k[0], k[1]) for k in keys for _ in range(cell[k])]
            mid_pairs = [(w[0], w[1:]) for w in MID if is_p(w, pfx) and w[1:] in Sset]
            out["MI_LS"] = mi_adj(ls_pairs, mi_perm, 72900)
            out["MI_MID"] = mi_adj(mid_pairs, mi_perm, 72901)
    return out


STATS = ["C", "B", "S", "P"]


def phi_upper(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for r, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - r)))
        out[k] = run
    return out


def summarize(obs, nulls, nullE=None, empirical=False):
    out = {}
    for k in STATS + ["phi"]:
        a = np.array([n[k] for n in nulls])
        mu, sd = float(a.mean()), float(a.std(ddof=1))
        z = (obs[k] - mu) / sd if sd > 0 else 0.0
        d = {"obs": obs[k], "null_mean": mu, "null_sd": sd, "z": z,
             "ratio": obs[k] / mu if mu else None, "p": phi_upper(z)}
        if empirical:
            d["p_emp"] = (1 + int((a >= obs[k]).sum())) / (len(a) + 1)
        out[k] = d
    out["holm"] = holm({k: out[k]["p"] for k in STATS})
    phi_ex = obs["phi"] - out["phi"]["null_mean"]
    out["phi_ex"] = phi_ex
    out["rho"] = phi_ex / obs["R"] if obs["R"] >= 0.02 else None
    out["rho_lo"] = (phi_ex - 2 * out["phi"]["null_sd"]) / obs["R"] if obs["R"] >= 0.02 else None
    out["rho_hi"] = (phi_ex + 2 * out["phi"]["null_sd"]) / obs["R"] if obs["R"] >= 0.02 else None
    if nullE is not None:
        a = np.array(nullE)
        mu, sd = float(a.mean()), float(a.std(ddof=1))
        out["E"] = {"obs": obs["R"], "null_mean": mu, "null_sd": sd,
                    "z": (obs["R"] - mu) / sd if sd > 0 else 0.0}
    return out


def classify(summ, alpha=0.05):
    c_sig = summ["holm"]["C"] < alpha
    rho = summ["rho"]
    if rho is None:
        return "no line-start operation (R < 0.02)" if not c_sig else "departure without operation (R < 0.02)"
    if not c_sig:
        return "prefix"
    if rho < 0.2:
        return "prefix (small vocabulary component)"
    if rho < 0.5:
        return "mixed"
    return "vocabulary"


# ------------------------------------------------------------------ scoring one corpus with its own null
def _null_one(args):
    c, pfx, lfilter, r_u, seed = args
    s = shuffle(c, seed)
    e = stats(s, pfx, lfilter)["R"]
    a = add_prefix(s, r_u, seed + 500000)
    return stats(a, pfx, lfilter), e


def score(c, pfx, lfilter=None, n_null=N_NULL, seed0=0, pool=None, detail=False, mi_perm=0, empirical=False):
    obs = stats(c, pfx, lfilter, detail=detail, mi_perm=mi_perm)
    jobs = [(c, pfx, lfilter, obs["r_u"], seed0 + j) for j in range(n_null)]
    res = pool.map(_null_one, jobs) if pool is not None else [_null_one(j) for j in jobs]
    nulls = [r[0] for r in res]
    summ = summarize(obs, nulls, nullE=[r[1] for r in res], empirical=empirical)
    summ["class"] = classify(summ)
    summ["null_R_mean"] = float(np.mean([n["R"] for n in nulls]))
    return {"obs": obs, "summary": summ}


# ------------------------------------------------------------------ Voynich helpers
def voynich_corp():
    return Corp(K51.voynich())


def quire_pages(c, half):
    qp = K53.quire_of_page()
    qs = K53.FIT_Q if half == "fit" else K53.EVAL_Q
    return {p for p in set(c.pg) if qp.get(p) in qs}


def pfx_data(c, fit_pages):
    lines = [ix for ix in eligible(c) if c.pg[ix[0]] in fit_pages]
    ls = collections.Counter(c.words[ix[0]][0] for ix in lines if len(c.words[ix[0]]) >= 2)
    mid = collections.Counter(c.words[i][0] for ix in lines for i in ix[1:-1] if len(c.words[i]) >= 2)
    nl, nm = sum(ls.values()), sum(mid.values())
    diff = {u: ls[u] / nl - mid[u] / nm for u in set(ls) | set(mid)}
    return tuple(sorted(u for u, d in diff.items() if d >= 0.01 and not u.startswith("@"))), diff


def jdump(obj, path):
    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    json.dump(clean(obj), open(path, "w"), indent=1, ensure_ascii=False)


def main():
    import multiprocessing as mp
    t0 = time.time()
    v = voynich_corp()
    fit, ev = quire_pages(v, "fit"), quire_pages(v, "eval")
    out = {"fit_pages": len(fit), "eval_pages": len(ev), "PFX": PFX_V}
    with mp.get_context("fork").Pool(NPROC) as pool:
        sets = {"eval": line_filter(v, ev), "full": None, "fit": line_filter(v, fit)}
        for name, lf in sets.items():
            out[name] = score(v, PFX_V, lf, N_NULL_VOY, SEED_VOY, pool, detail=True, mi_perm=200, empirical=True)
            s = out[name]["summary"]
            print(name, f"R {out[name]['obs']['R']:.3f}", {k: round(s[k]['z'], 2) for k in STATS},
                  "rho", s["rho"], s["class"], f"{time.time()-t0:.0f}s", flush=True)
        out["strata"] = {}
        for name, st in STRATA.items():
            lf = line_filter(v, None, st)
            n = sum(1 for ix in eligible(v) if _keep(v, ix, lf))
            if n < 300:
                out["strata"][name] = {"n_lines": n, "tested": False}
                continue
            r = score(v, PFX_V, lf, N_NULL_VOY, SEED_VOY, pool, detail=True, empirical=True)
            r["n_lines"], r["tested"] = n, True
            out["strata"][name] = r
            print(name, n, {k: round(r["summary"][k]["z"], 2) for k in STATS}, "rho", r["summary"]["rho"],
                  r["summary"]["class"], flush=True)
        ps = {f"{s}|{k}": out["strata"][s]["summary"][k]["p"] for s in out["strata"]
              if out["strata"][s].get("tested") for k in STATS}
        out["strata_holm"] = holm(ps)
        pd, diff = pfx_data(v, fit)
        out["pfx_data"] = {"units": pd, "fit_share_diff": diff}
        out["eval_pfx_data"] = score(v, pd, sets["eval"], N_NULL_VOY, SEED_VOY, pool, detail=True, empirical=True)
        s = out["eval_pfx_data"]["summary"]
        print("eval PFX_data", pd, {k: round(s[k]["z"], 2) for k in STATS}, "rho", s["rho"], s["class"], flush=True)
    out["seconds"] = time.time() - t0
    jdump(out, RES / "voynich.json")


if __name__ == "__main__":
    main()
