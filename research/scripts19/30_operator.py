#!/usr/bin/env python3
"""Round 19, test 3: operator decay vs scope (#99).  Criteria: results19/criteria.json (test3) + amendments.

  python3 scripts19/30_operator.py controls ; python3 scripts19/30_operator.py voynich
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common19 import *  # noqa
from common19 import _G

NSEEDS = 30
SEED0 = 193000
K = 20
NF = 5
LAM_P = [0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 0.8, 1.2, 2.0]
LAM_M = [0.1, 0.2, 0.35, 0.6, 1.0, 1.6, 2.5]
KS = [1, 2, 3, 4, 6, 8, 10, 12, 16]
GALL = {"p", "t", "k", "f", "cth", "ckh", "cph", "cfh"}
BENCH = {"ch", "sh"}
VOW_V = {"a", "o", "e", "i"}
VOW_L = set("aeiou")
EM_IT = 15


# ------------------------------------------------------------------ properties
def type_props(T, voy):
    cnt = np.bincount(T.wid, minlength=T.V)

    def enc(sel):
        c = collections.Counter()
        for v, t in enumerate(T.types):
            c[sel(t)] += cnt[v]
        top = [u for u, _ in c.most_common(8)]
        return np.array([top.index(sel(t)) if sel(t) in top else 8 for t in T.types]), top
    P = {}
    e, top = enc(lambda t: t[-1]); P["ending"] = ("cat", 9, e, top)
    e, top = enc(lambda t: t[0]); P["prefix"] = ("cat", 9, e, top)
    if voy:
        P["gallows_use"] = ("cat", 2, np.array([int(any(u in GALL for u in t)) for t in T.types]), None)
        P["share_gallows"] = ("gauss", 0, np.array([sum(u in GALL for u in t) / len(t) for t in T.types]), None)
        P["share_bench"] = ("gauss", 0, np.array([sum(u in BENCH for u in t) / len(t) for t in T.types]), None)
        P["share_vowel"] = ("gauss", 0, np.array([sum(u in VOW_V for u in t) / len(t) for t in T.types]), None)
    else:
        P["share_vowel"] = ("gauss", 0, np.array([sum(u in VOW_L for u in t) / len(t) for t in T.types]), None)
    P["length"] = ("gauss", 0, np.array([len(t) for t in T.types], dtype=float), None)
    P["once_only"] = ("cat", 2, (cnt == 1).astype(int), None)
    return P


def page_group(T, seed=77):
    g = np.random.default_rng(seed).integers(0, 2, T.npages)
    return g[T.pg]


def pmi_lift(T, wid, grp, a=2.0):
    n, V = T.n, T.V
    out = np.full(n, np.nan)
    ok = (T.pg[1:] == T.pg[:-1]) & ~T.brk[1:]
    prev, w = wid[:-1], wid[1:]
    key = prev * V + w
    gt = grp[1:]
    uni = [np.bincount(wid[grp == h], minlength=V).astype(float) for h in (0, 1)]
    Nh = [uni[h].sum() for h in (0, 1)]
    for g in (0, 1):
        h = 1 - g  # counts from the other group
        m_h = ok & (gt == h)
        uk, uc = np.unique(key[m_h], return_counts=True)
        cprev = np.bincount(prev[m_h], minlength=V).astype(float)
        sel = np.nonzero(ok & (gt == g))[0]
        k = key[sel]
        pos = np.searchsorted(uk, k)
        pos[pos >= len(uk)] = max(len(uk) - 1, 0)
        cp = np.where(uk[pos] == k, uc[pos], 0) if len(uk) else np.zeros(len(sel))
        q = (uni[h][w[sel]] + 0.5) / (Nh[h] + 0.5 * V)
        out[sel + 1] = np.log2((cp + a * q) / (cprev[prev[sel]] + a) / q)
    return out


def token_y(T, wid, P, grp):
    Y = {}
    for k, (kind, C, arr, _) in P.items():
        Y[k] = arr[wid].astype(float if kind == "gauss" else np.int64)
    Y["pmi_lift"] = pmi_lift(T, wid, grp)
    return Y


KIND = lambda k, P: ("gauss", 0) if k in ("pmi_lift", "pmi_noD1") else (P[k][0], P[k][1])


# ------------------------------------------------------------------ fits
def fit_cat(y, x, C, binary, a=0.5):
    if x is None:
        pf = (np.bincount(y, minlength=C) + a) / (len(y) + C * a)
        return pf, pf
    if binary:
        m = x > 0.5
        pn = (np.bincount(y[m], minlength=C) + a) / (m.sum() + C * a)
        pf = (np.bincount(y[~m], minlength=C) + a) / ((~m).sum() + C * a)
        return pn, pf
    pn = (np.bincount(y[x > 0.5], minlength=C) + a) / ((x > 0.5).sum() + C * a)
    pf = (np.bincount(y[x <= 0.5], minlength=C) + a) / ((x <= 0.5).sum() + C * a)
    for _ in range(EM_IT):
        an, af = x * pn[y], (1 - x) * pf[y]
        r = an / np.maximum(an + af, 1e-300)
        pn = (np.bincount(y, weights=r, minlength=C) + a) / (r.sum() + C * a)
        pf = (np.bincount(y, weights=1 - r, minlength=C) + a) / ((1 - r).sum() + C * a)
    return pn, pf


def ll_cat(par, y, x):
    pn, pf = par
    if x is None:
        return np.log(pf[y])
    return np.log(x * pn[y] + (1 - x) * pf[y])


def fit_gauss(y, x):
    if x is None:
        m = y.mean()
        return (m, 0.0, max(y.var(), 1e-6))
    xm, ym = x.mean(), y.mean()
    vx = ((x - xm) ** 2).sum()
    b = ((x - xm) * (y - ym)).sum() / vx if vx > 1e-12 else 0.0
    a0 = ym - b * xm
    return (a0, b, max(((y - a0 - b * x) ** 2).mean(), 1e-6))


def ll_gauss(par, y, x):
    a0, b, s2 = par
    mu = a0 + (b * x if x is not None else 0.0)
    return -0.5 * (np.log(2 * np.pi * s2) + (y - mu) ** 2 / s2)


def cv_models(kind, C, y, valid, cl, ncl, fold, designs):
    """designs: model -> list of (hp, x or None, binary).  Returns per-cluster held-out LL per model,
    chosen hp per fold, and hp chosen on all data."""
    fit = (lambda yy, xx, b: fit_cat(yy, xx, C, b)) if kind == "cat" else (lambda yy, xx, b: fit_gauss(yy, xx))
    ll = ll_cat if kind == "cat" else ll_gauss
    per = {m: np.zeros(ncl) for m in designs}
    hps = {m: [] for m in designs}
    for f in range(NF):
        tr, te = valid & (fold != f), valid & (fold == f)
        if not te.any():
            continue
        for m, cands in designs.items():
            best = None
            for hp, x, b in cands:
                par = fit(y[tr], None if x is None else x[tr], b)
                l = ll(par, y[tr], None if x is None else x[tr]).sum()
                if best is None or l > best[0]:
                    best = (l, hp, par, x)
            l_te = ll(best[2], y[te], None if best[3] is None else best[3][te])
            np.add.at(per[m], cl[te], l_te)
            hps[m].append(best[1])
    full = {}
    for m, cands in designs.items():
        if len(cands) > 1:
            bl = None
            for hp, x, b in cands:
                par = fit(y[valid], None if x is None else x[valid], b)
                l = ll(par, y[valid], None if x is None else x[valid]).sum()
                if bl is None or l > bl[0]:
                    bl = (l, hp, par)
            full[m] = {"hp": bl[1], "params": [np.asarray(p).tolist() for p in bl[2]]}
    return per, hps, full


def paired(a, b, used):
    d = (a - b)[used]
    if len(d) < 3 or d.std(ddof=1) == 0:
        return {"mean": float(d.mean()) if len(d) else 0.0, "z": 0.0}
    return {"mean": float(d.mean()), "z": float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), "sum": float(d.sum())}


# ------------------------------------------------------------------ windows
def para_windows(T, anchors, Kmax=K):
    para = T.para_ids()
    last = np.zeros(para.max() + 1, dtype=np.int64)
    last[para] = np.arange(T.n)  # last index per paragraph
    tok, d, xl, cl = [], [], [], []
    for j, a in enumerate(anchors):
        e = min(a + Kmax, last[para[a]])
        if e <= a:
            continue
        idx = np.arange(a + 1, e + 1)
        tok.append(idx); d.append(idx - a); xl.append((T.ln[idx] == T.ln[a]).astype(float)); cl.append(np.full(len(idx), j))
    return (np.concatenate(tok), np.concatenate(d), np.concatenate(xl), np.concatenate(cl))


def mid_windows(T, anchors, W=4):
    tok, d, cl = [], [], []
    for j, a in enumerate(anchors):
        for dd in list(range(-W, 0)) + list(range(1, W + 1)):
            b = a + dd
            if b < 0 or b >= T.n or T.ln[b] != T.ln[a]:
                continue
            lo, hi = min(a, b), max(a, b)
            if T.cbrk[hi] - T.cbrk[lo] != 0:
                continue
            tok.append(b); d.append(dd); cl.append(j)
    return np.array(tok), np.array(d), np.array(cl)


def para_designs(d, xl):
    des = {"null": [(None, None, False)], "step_line": [(None, xl, True)],
           "step_k": [(k, (d <= k).astype(float), True) for k in KS],
           "decay": [(l, np.exp(-l * (d - 1.0)), False) for l in LAM_P]}
    return des


def mid_designs(d):
    ad = np.abs(d)
    des = {"null": [(None, None, False)],
           "decay_right": [(l, np.where(d > 0, np.exp(-l * (d - 1.0)), 0.0), False) for l in LAM_M],
           "decay_left": [(l, np.where(d < 0, np.exp(-l * (-d - 1.0)), 0.0), False) for l in LAM_M],
           "decay_sym": [(l, np.exp(-l * (ad - 1.0)), False) for l in LAM_M],
           "step_sym": [(k, (ad <= k).astype(float), True) for k in (1, 2, 3)]}
    return des


def run_props(T, wid, P, grp, win, designs_fn, ncl, fold_cl, cl, dwin=None, plist=None, keep_params=True):
    Y = token_y(T, wid, P, grp)
    Y["pmi_noD1"] = Y["pmi_lift"]
    out = {}
    for k in (plist or list(Y)):
        kind, C = KIND(k, P)
        y_obs = Y[k][win]
        valid = ~np.isnan(y_obs) if kind == "gauss" else np.ones(len(y_obs), bool)
        if k == "pmi_noD1":
            valid = valid & (dwin != 1)
        if kind == "cat":
            y_obs = y_obs.astype(np.int64)
        else:
            y_obs = np.where(valid, y_obs, 0.0)
        fold = fold_cl[cl]
        per, hps, full = cv_models(kind, C, y_obs, valid, cl, ncl, fold, designs_fn())
        out[k] = (per, hps, full)
    return out


def verdict_para(per, ncl_used):
    tot = {m: float(v.sum()) for m, v in per.items()}
    used = ncl_used
    stepk, stepl, dec = per["step_k"], per["step_line"], per["decay"]
    step_best_name = "step_line" if tot["step_line"] >= tot["step_k"] else "step_k"
    step_best = per[step_best_name]
    bn = max(["step_line", "step_k", "decay"], key=lambda m: tot[m])
    v = {"total_ll": tot, "best_nonnull": bn, "dLL_best_minus_null": tot[bn] - tot["null"],
         "z_best_vs_null": paired(per[bn], per["null"], used)["z"],
         "z_decay_vs_null": paired(dec, per["null"], used)["z"], "z_step_vs_null": paired(step_best, per["null"], used)["z"],
         "z_decay_minus_step_best": paired(dec, step_best, used)["z"], "z_decay_minus_step_line": paired(dec, stepl, used)["z"],
         "step_best": step_best_name}
    ex = max(v["z_decay_vs_null"], v["z_step_vs_null"]) >= 3
    if not ex:
        v["verdict"] = "no_effect"
    elif v["z_decay_vs_null"] >= 3 and v["z_decay_minus_step_best"] >= 2:
        v["verdict"] = "decay"
    elif v["z_step_vs_null"] >= 3 and v["z_decay_minus_step_best"] <= -2:
        v["verdict"] = "step"
    else:
        v["verdict"] = "ambiguous"
    return v


def verdict_mid(per, used):
    tot = {m: float(v.sum()) for m, v in per.items()}
    nn = [m for m in per if m != "null"]
    bn = max(nn, key=lambda m: tot[m])
    return {"total_ll": tot, "best_nonnull": bn, "dLL_best_minus_null": tot[bn] - tot["null"], "z_best_vs_null": paired(per[bn], per["null"], used)["z"],
            "z_right_minus_left": paired(per["decay_right"], per["decay_left"], used)["z"],
            "z_right_vs_null": paired(per["decay_right"], per["null"], used)["z"], "z_left_vs_null": paired(per["decay_left"], per["null"], used)["z"],
            "z_sym_vs_null": paired(per["decay_sym"], per["null"], used)["z"], "z_step_vs_null": paired(per["step_sym"], per["null"], used)["z"]}


# ------------------------------------------------------------------ paragraph analysis
def _para_seed(s):
    g = _G["para"]
    T, P, grp, anchors = g["T"], g["P"], g["grp"], g["anchors"]
    wid = shuffled_wid(T, SEED0 + s)
    res = run_props(T, wid, P, grp, g["win"][0], lambda: para_designs(g["win"][1], g["win"][2]), len(anchors), g["fold_cl"], g["win"][3], dwin=g["win"][1])
    out = {}
    for k, (per, hps, full) in res.items():
        tot = {m: float(v.sum()) for m, v in per.items()}
        out[k] = max(tot[m] for m in tot if m != "null") - tot["null"]
    return out


def analyze_para(T, anchors, name, voy, nseeds=NSEEDS, do_null=True, pseudo=True):
    anchors = np.asarray(anchors)
    P = type_props(T, voy)
    grp = page_group(T)
    win = para_windows(T, anchors)
    ncl = len(anchors)
    used = np.zeros(ncl, bool)
    used[np.unique(win[3])] = True
    fold_cl = np.random.default_rng(5).integers(0, NF, T.npages)[T.pg[anchors]]
    res = run_props(T, T.wid, P, grp, win[0], lambda: para_designs(win[1], win[2]), ncl, fold_cl, win[3], dwin=win[1])
    out = {"name": name, "n_anchors": int(ncl), "n_obs": int(len(win[0])), "props": {}}
    for k, (per, hps, full) in res.items():
        v = verdict_para(per, used)
        v["fitted_all_data"] = {m: {"hp": f["hp"]} for m, f in full.items()}
        if k == "ending":
            v["fitted_all_data_params"] = full
        out["props"][k] = v
    if do_null:
        set_globals(para=dict(T=T, P=P, grp=grp, anchors=anchors, win=win, fold_cl=fold_cl))
        rows = pmap(_para_seed, range(nseeds))
        for k in out["props"]:
            real = out["props"][k]["dLL_best_minus_null"]
            out["props"][k]["existence_null"] = summ(real, [r[k] for r in rows])
            z = out["props"][k]["existence_null"]["z"]
            out["props"][k]["credited"] = bool(z is not None and z >= 4 and out["props"][k]["verdict"] != "no_effect")
        out["n_seeds"] = nseeds
    if do_null and pseudo:
        add_pseudo_para(out, T, P, grp, ncl)
    return out


def _pseudo_para_seed(s):
    g = _G["pp"]
    T, P, grp = g["T"], g["P"], g["grp"]
    rng = np.random.default_rng(SEED0 + 9000 + s)
    pool = np.nonzero(T.li & ~T.pi)[0]
    anchors = np.sort(rng.choice(pool, size=g["n"], replace=False))
    win = para_windows(T, anchors)
    ncl = len(anchors)
    fold_cl = np.random.default_rng(5).integers(0, NF, T.npages)[T.pg[anchors]]
    res = run_props(T, T.wid, P, grp, win[0], lambda: para_designs(win[1], win[2]), ncl, fold_cl, win[3], dwin=win[1])
    out = {}
    for k, (per, hps, full) in res.items():
        tot = {m: float(v.sum()) for m, v in per.items()}
        out[k] = max(tot[m] for m in tot if m != "null") - tot["null"]
    return out


def add_pseudo_para(out, T, P, grp, n, ndraw=30):
    set_globals(pp=dict(T=T, P=P, grp=grp, n=n))
    rows = pmap(_pseudo_para_seed, range(ndraw))
    for k in out["props"]:
        out["props"][k]["posthoc_pseudo_anchor_null"] = summ(out["props"][k]["dLL_best_minus_null"], [r[k] for r in rows])
        z = out["props"][k]["posthoc_pseudo_anchor_null"]["z"]
        out["props"][k]["posthoc_credited"] = bool(out["props"][k].get("credited") and z is not None and z >= 4)


def anchors_voy(T, which):
    idx = np.nonzero(T.pi)[0]
    if which == "gallows_pi":
        idx = np.array([i for i in idx if T.types[T.wid[i]][0] in GALL])
    return idx


def anchors_lineinit_baseline(T, n, seed):
    idx = np.nonzero(T.li & ~T.pi)[0]
    rng = np.random.default_rng(seed)
    return np.sort(rng.choice(idx, size=min(n, len(idx)), replace=False))


# ------------------------------------------------------------------ mid-text analysis
def _stratum(T):
    chg = np.nonzero(np.concatenate([[True], T.ln[1:] != T.ln[:-1]]))[0]
    lens = np.diff(np.concatenate([chg, [T.n]]))
    st = np.repeat(chg, lens)
    last = np.repeat(chg + lens - 1, lens)
    i = np.arange(T.n)
    return np.minimum(i - st, 6) * 10 + np.minimum(last - i, 6)


def _pseudo_mid_seed(s):
    g = _G["pm"]
    T, P, grp, strat, cnt = g["T"], g["P"], g["grp"], g["strat"], g["cnt"]
    rng = np.random.default_rng(SEED0 + 7000 + s)
    pool_ok = ~T.pi & ~T.li
    chosen = []
    for st, c in cnt.items():
        cand = np.nonzero(pool_ok & (strat == st))[0]
        if len(cand):
            chosen.append(rng.choice(cand, size=min(c, len(cand)), replace=False))
    anchors = np.sort(np.concatenate(chosen))
    r = mid_core(T, T.wid, P, grp, anchors)
    return {"best": r["dll"], "right": r["dll_right"], "left": r["dll_left"]}


def add_pseudo_mid(out, T, P, grp, anchors, ndraw=30):
    strat = _stratum(T)
    cnt = collections.Counter(strat[anchors].tolist())
    set_globals(pm=dict(T=T, P=P, grp=grp, strat=strat, cnt=dict(cnt)))
    rows = pmap(_pseudo_mid_seed, range(ndraw))
    for k in out["props"]:
        ex = summ(out["props"][k]["dLL_best_minus_null"], [r["best"][k] for r in rows])
        out["props"][k]["posthoc_pseudo_anchor_null"] = ex
        out["props"][k]["posthoc_pseudo_right_only"] = summ(out["props"][k]["dLL_right_minus_null"], [r["right"][k] for r in rows])
        out["props"][k]["posthoc_pseudo_left_only"] = summ(out["props"][k]["dLL_left_minus_null"], [r["left"][k] for r in rows])
        out["props"][k]["posthoc_credited"] = bool(out["props"][k].get("credited") and ex["z"] is not None and ex["z"] >= 4)


def _mid_seed(s):
    g = _G["mid"]
    T, P, grp = g["T"], g["P"], g["grp"]
    wid = shuffled_wid(T, SEED0 + 5000 + s)
    anchors = mid_anchor_positions(T, wid, g["firstset"])
    if g.get("nsub") and len(anchors) > g["nsub"]:
        anchors = np.sort(np.random.default_rng(s).choice(anchors, g["nsub"], replace=False))
    r = mid_core(T, wid, P, grp, anchors)
    return {k: v for k, v in r["dll"].items()}


def mid_anchor_positions(T, wid, firstset):
    first = np.array([t[0] for t in T.types], dtype=object)
    ism = np.array([f in firstset for f in first])
    return np.nonzero(ism[wid] & ~T.pi & ~T.li)[0]


def mid_core(T, wid, P, grp, anchors):
    tok, d, cl = mid_windows(T, anchors)
    ncl = len(anchors)
    used = np.zeros(ncl, bool)
    used[np.unique(cl)] = True
    fold_cl = np.random.default_rng(6).integers(0, NF, T.npages)[T.pg[anchors]]
    res = run_props(T, wid, P, grp, tok, lambda: mid_designs(d), ncl, fold_cl, cl, dwin=d)
    out = {"verdicts": {}, "dll": {}, "dll_right": {}, "dll_left": {}}
    for k, (per, hps, full) in res.items():
        out["dll_right"][k] = float(per["decay_right"].sum() - per["null"].sum())
        out["dll_left"][k] = float(per["decay_left"].sum() - per["null"].sum())
        v = verdict_mid(per, used)
        v["dLL_right_minus_null"], v["dLL_left_minus_null"] = out["dll_right"][k], out["dll_left"][k]
        v["fitted"] = {m: f["hp"] for m, f in full.items()}
        out["verdicts"][k] = v
        out["dll"][k] = v["dLL_best_minus_null"]
    out["n_anchors"], out["n_obs"] = int(ncl), int(len(tok))
    return out


def analyze_mid(T, firstset, name, voy, nsub=None, nseeds=NSEEDS, do_null=True, seed=0, pseudo=True):
    P = type_props(T, voy)
    grp = page_group(T)
    anchors = mid_anchor_positions(T, T.wid, firstset)
    if nsub and len(anchors) > nsub:
        anchors = np.sort(np.random.default_rng(seed).choice(anchors, nsub, replace=False))
    r = mid_core(T, T.wid, P, grp, anchors)
    out = {"name": name, "n_anchors": r["n_anchors"], "n_obs": r["n_obs"], "props": r["verdicts"]}
    if do_null:
        set_globals(mid=dict(T=T, P=P, grp=grp, firstset=firstset, nsub=nsub))
        rows = pmap(_mid_seed, range(nseeds))
        for k in out["props"]:
            ex = summ(r["dll"][k], [x[k] for x in rows])
            out["props"][k]["existence_null"] = ex
            out["props"][k]["credited"] = bool(ex["z"] is not None and ex["z"] >= 4 and out["props"][k]["z_best_vs_null"] >= 3)
        out["n_seeds"] = nseeds
        if pseudo:
            add_pseudo_mid(out, T, P, grp, anchors)
    return out


# ------------------------------------------------------------------ synthetic texts
def _rep_last(w, rng):
    return w[:-1] + "x"


def synth_para(kind, seed):
    toks = bede_tokens()
    rng = random.Random(seed)
    w = [t["w"] for t in toks]
    T0 = Text(toks)
    para = T0.para_ids()
    anchors = np.nonzero(T0.pi)[0]
    last = np.zeros(para.max() + 1, dtype=np.int64)
    last[para] = np.arange(T0.n)
    for a in anchors:
        e = last[para[a]]
        for i in range(a + 1, e + 1):
            d = i - a
            if kind == "decay":
                p = 0.8 ** (d - 1)
            elif kind == "step":
                p = 0.7 if T0.ln[i] == T0.ln[a] else 0.0
            else:
                p = 0.0
            if p > 0 and rng.random() < p:
                w[i] = _rep_last(w[i], rng)
    return Text(tokens_like(toks, w), f"bede_{kind}")


def synth_mid(seed, with_op=True):
    toks = bede_tokens()
    rng = random.Random(seed)
    w = [t["w"] for t in toks]
    T0 = Text(toks)
    ok = np.array([t["w"][0] in "pf" for t in toks]) & ~T0.pi & ~T0.li
    for a in np.nonzero(ok)[0]:
        if not with_op:
            break
        for dd in range(1, 9):
            i = a + dd
            if i >= T0.n or T0.ln[i] != T0.ln[a]:
                break
            if rng.random() < 0.7 ** (dd - 1):
                w[i] = _rep_last(w[i], rng)
    return Text(tokens_like(toks, w), "bede_mid_op" if with_op else "bede_mid_none")


# ------------------------------------------------------------------ drivers
def status_para(a, want):
    e = a["props"]["ending"]
    others = {k: v for k, v in a["props"].items() if k in ("prefix", "length")}
    other_ok = all((v["verdict"] == "no_effect") or not v.get("credited", False) for v in others.values())
    lam_ok = None
    if want == "decay":
        lam = e["fitted_all_data"]["decay"]["hp"]
        lam_ok = bool(0.223 / 2 <= lam <= 0.223 * 2)
    ok = e.get("posthoc_credited", True) and (e["verdict"] == want) and (e["z_decay_minus_step_line"] >= 3 if want == "decay" else e["z_decay_minus_step_line"] <= -3) and other_ok and (lam_ok if lam_ok is not None else True)
    return {"pass": bool(ok), "ending_verdict": e["verdict"], "z_decay_minus_step_line": e["z_decay_minus_step_line"], "lambda_fitted": e["fitted_all_data"]["decay"]["hp"],
            "lambda_true": 0.223 if want == "decay" else None, "other_properties_clean": other_ok, "ending_existence": e.get("existence_null")}


def controls():
    res = {"texts": {}}
    for kind in ("none", "decay", "step"):
        T = synth_para(kind, 19201)
        a = analyze_para(T, anchors_voy(T, "all_pi"), f"bede_{kind}", voy=False)
        res["texts"][f"para_{kind}"] = a
        print(kind, {k: (v["verdict"], v.get("credited")) for k, v in a["props"].items()}, flush=True)
    st = {"PC3a_decay": status_para(res["texts"]["para_decay"], "decay"), "PC3b_step": status_para(res["texts"]["para_step"], "step")}
    n = res["texts"]["para_none"]
    st["negative_unmodified_bede"] = {"pass": all((not v.get("credited", False)) for v in n["props"].values()), "verdicts": {k: (v["verdict"], v.get("credited")) for k, v in n["props"].items()}}
    # mid-text
    Tm = synth_mid(19202)
    am = analyze_mid(Tm, {"p", "f"}, "bede_mid_op", voy=False, nsub=None)
    res["texts"]["mid_op"] = am
    Tn = synth_mid(19202, with_op=False)
    an = analyze_mid(Tn, {"p", "f"}, "bede_mid_none", voy=False)
    res["texts"]["mid_none"] = an
    e = am["props"]["ending"]
    st["PC3c_mid"] = {"pass": bool(e["credited"] and e.get("posthoc_credited", False) and e["best_nonnull"] == "decay_right" and e["z_right_minus_left"] >= 3), "ending": {k: e[k] for k in ("best_nonnull", "z_best_vs_null", "z_right_minus_left", "existence_null")}}
    st["negative_mid_unmodified"] = {"pass": all(not v.get("credited", False) for v in an["props"].values()), "credited": {k: v.get("credited") for k, v in an["props"].items()}}
    res["control_status"] = st
    res["all_pass"] = bool(all(v["pass"] for v in st.values()))
    dump(res, "operator_controls.json")
    print(json.dumps({k: v["pass"] for k, v in st.items()}), res["all_pass"])


def voynich():
    T = load_text("voynich_running")
    res = {"texts": {}}
    A = anchors_voy(T, "gallows_pi")
    res["texts"]["para_gallows_pi"] = analyze_para(T, A, "voynich gallows paragraph-initial", True)
    print("primary", {k: (v["verdict"], v.get("credited")) for k, v in res["texts"]["para_gallows_pi"]["props"].items()}, flush=True)
    dump(res, "operator_voynich.json")
    res["texts"]["para_all_pi"] = analyze_para(T, anchors_voy(T, "all_pi"), "voynich all paragraph-initial", True)
    base = []
    for s in range(3):
        b = analyze_para(T, anchors_lineinit_baseline(T, len(A), 400 + s), f"line-initial baseline {s}", True, do_null=False, pseudo=False)
        base.append(b)
    res["texts"]["line_geometry_baseline"] = base
    dump(res, "operator_voynich.json")
    res["texts"]["mid_pf"] = analyze_mid(T, {"p", "f", "cph", "cfh"}, "mid-text p/f-initial", True)
    print("mid pf done", flush=True)
    res["texts"]["mid_tk"] = analyze_mid(T, {"t", "k", "cth", "ckh"}, "mid-text t/k-initial", True)
    res["texts"]["mid_ref_n_tk"] = analyze_mid(T, {"ch", "sh", "d"}, "mid-text ch/sh/d-initial reference (same n as t/k)", True, nsub=res["texts"]["mid_tk"]["n_anchors"])
    res["texts"]["mid_ref_n_pf"] = analyze_mid(T, {"ch", "sh", "d"}, "mid-text ch/sh/d-initial reference (same n as p/f)", True, nsub=res["texts"]["mid_pf"]["n_anchors"])
    dump(res, "operator_voynich.json")
    for k, v in res["texts"].items():
        if isinstance(v, dict):
            print(k, {p: (q.get("verdict", q.get("best_nonnull")), q.get("credited")) for p, q in v["props"].items()})


if __name__ == "__main__":
    {"controls": controls, "voynich": voynich}[sys.argv[1]]()
