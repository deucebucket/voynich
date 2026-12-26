#!/usr/bin/env python3
"""Round 42 shared code (prereg scripts42/PREREG42_SCRIBES.md): page raw-count matrices, pooled
features, page-permutation tests, omnibus chi-square, two-way hand+section model, seriation.

Every page is a row of raw counts R[p, j]; a feature of a set of pages is a function of the summed
row (ratio of sums).  Bootstrap and permutation therefore only re-weight rows.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, math, random, pathlib, collections, itertools
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402

RES = BASE / "results42"
RES.mkdir(exist_ok=True)
VERSION = "10b"
SEED = 42
N_PERM = 10000
ALPHA = 0.01
HANDS = ["1", "2", "3", "4", "5"]
SECTIONS = ["herbal", "pharmaceutical", "biological", "cosmological", "stars", "text_only", "astronomical"]
SKELETON_SEEDS = {"latin_bede": 10101, "latin_caesar": 10102, "italian_dante": 10103,
                  "italian_prose": 10104}

RAW = ["units", "qo", "ch", "sh", "cth", "ckh", "cph", "cfh", "k", "t", "p", "f", "x", "v", "g", "m", "at",
       "lf_n", "lf_mg", "li_n", "li_pf", "words", "wl_sum", "wl_sq", "lines",
       "vf_n", "vf_u", "vf_w", "vp_n", "vp_j", "vcph_n", "vcph_J", "vcfh_n", "vcfh_U", "vk_n", "vk_W"]
RI = {k: i for i, k in enumerate(RAW)}


def _r(X, k):
    return X[..., RI[k]]


def _div(a, b, scale=1.0):
    a = np.asarray(a, float); b = np.asarray(b, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(b > 0, scale * a / np.where(b > 0, b, 1), np.nan)


# feature id -> (numerator fn, denominator fn); value = num/den (x1000 for rates)
FEATS = collections.OrderedDict([
    ("qo", (lambda X: 1000 * _r(X, "qo"), lambda X: _r(X, "units"))),
    ("sh", (lambda X: _r(X, "sh"), lambda X: _r(X, "ch") + _r(X, "sh"))),
    ("ckh", (lambda X: _r(X, "ckh"), lambda X: _r(X, "cth") + _r(X, "ckh"))),
    ("pfb", (lambda X: _r(X, "cph") + _r(X, "cfh"),
             lambda X: _r(X, "cth") + _r(X, "ckh") + _r(X, "cph") + _r(X, "cfh"))),
    ("kt", (lambda X: _r(X, "k"), lambda X: _r(X, "k") + _r(X, "t"))),
    ("pf", (lambda X: _r(X, "p"), lambda X: _r(X, "p") + _r(X, "f"))),
    ("x", (lambda X: 1000 * _r(X, "x"), lambda X: _r(X, "units"))),
    ("v", (lambda X: 1000 * _r(X, "v"), lambda X: _r(X, "units"))),
    ("g", (lambda X: 1000 * _r(X, "g"), lambda X: _r(X, "units"))),
    ("m", (lambda X: 1000 * _r(X, "m"), lambda X: _r(X, "units"))),
    ("at", (lambda X: 1000 * _r(X, "at"), lambda X: _r(X, "units"))),
    ("lfm", (lambda X: _r(X, "lf_mg"), lambda X: _r(X, "lf_n"))),
    ("lip", (lambda X: _r(X, "li_pf"), lambda X: _r(X, "li_n"))),
    ("wl", (lambda X: _r(X, "wl_sum"), lambda X: _r(X, "words"))),
    ("wlsd", None),   # special: sd from sums
    ("wpl", (lambda X: _r(X, "words"), lambda X: _r(X, "lines"))),
    ("Vu", (lambda X: _r(X, "vf_u"), lambda X: _r(X, "vf_n"))),
    ("Vw", (lambda X: _r(X, "vf_w"), lambda X: _r(X, "vf_n"))),
    ("Vj", (lambda X: _r(X, "vp_j"), lambda X: _r(X, "vp_n"))),
    ("VJ", (lambda X: _r(X, "vcph_J"), lambda X: _r(X, "vcph_n"))),
    ("VU", (lambda X: _r(X, "vcfh_U"), lambda X: _r(X, "vcfh_n"))),
    ("VW", (lambda X: _r(X, "vk_W"), lambda X: _r(X, "vk_n"))),
])
S_FULL = list(FEATS)
S_LETTER = ["ckh", "pfb", "x", "v", "g", "at", "Vu", "Vw", "Vj", "VJ", "VU", "VW"]
assert len(S_FULL) == 22  # prereg text said "all 20"; the table expands to 22 (report deviation D1)


def feat_value(X, f, reg=None):
    """X: (..., n_raw) pooled counts -> value of feature f"""
    if reg is not None:
        num, den = reg[f]
        return _div(num(X), den(X))
    if f == "wlsd":
        n = _r(X, "words")
        mu = _div(_r(X, "wl_sum"), n)
        with np.errstate(invalid="ignore"):
            return np.sqrt(np.maximum(_div(_r(X, "wl_sq"), n) - mu ** 2, 0))
    num, den = FEATS[f]
    return _div(num(X), den(X))


def feat_den(X, f, reg=None):
    if reg is not None:
        return reg[f][1](X)
    if f == "wlsd":
        return _r(X, "words")
    return FEATS[f][1](X)


def feat_num(X, f):
    if f == "wlsd":
        return None
    return FEATS[f][0](X)


# ------------------------------------------------------------------ corpora
_C = {}


def voynich():
    if "v" not in _C:
        _C["v"] = [t for t in L.load_corpus("voynich_running", version=VERSION) if t["hd"] in HANDS]
    return _C["v"]


def v101_rows():
    if "r" not in _C:
        _C["r"] = json.load(open(BASE / "results28" / "v101_pairs.json"))["rows"]
    return _C["r"]


def control_with_meta(name):
    """latin_bede / italian_prose with each pseudo page mapped back to the Voynich page whose
    skeleton it copies (round-38 logic); se/cu/hd copied from that page."""
    toks = L.load_corpus(name, version=VERSION)
    old = L.load_corpus("voynich_running")
    skel = L.shuffled_skeleton(L.skeleton_of(old), SKELETON_SEEDS[name])
    meta = {}
    for t in old:
        meta.setdefault(t["pg"], (t["se"], t["cu"], t["hd"]))
    m = {f"ps{p + 1:03d}": meta[page["pg"]] for p, page in enumerate(skel)}
    out = []
    for t in toks:
        t = dict(t)
        t["se"], t["cu"], t["hd"] = m[t["pg"]]
        if t["hd"] in HANDS:
            out.append(t)
    return out


# ------------------------------------------------------------------ page matrices
PF_FIRST = ("p", "f", "cph", "cfh")


def page_matrix(tokens, vrows=None):
    """-> pages (list), meta {pg: (hd, se, cu)}, R (n_pages x n_raw) float"""
    pages, meta, idx = [], {}, {}
    for t in tokens:
        if t["pg"] not in idx:
            idx[t["pg"]] = len(pages); pages.append(t["pg"]); meta[t["pg"]] = (t["hd"], t["se"], t["cu"])
    R = np.zeros((len(pages), len(RAW)))
    par_first_line = {}
    for t in tokens:
        par_first_line.setdefault(t.get("par", t["pg"]), t["ln"])
    for t in tokens:
        r = R[idx[t["pg"]]]
        u = t["u"]
        r[RI["units"]] += len(u)
        for gname in u:
            if gname in ("qo", "ch", "sh", "cth", "ckh", "cph", "cfh", "k", "t", "p", "f", "x", "v", "g", "m"):
                r[RI[gname]] += 1
            if gname.startswith("@") or gname == "'":
                r[RI["at"]] += 1
        r[RI["words"]] += 1
        r[RI["wl_sum"]] += len(u)
        r[RI["wl_sq"]] += len(u) ** 2
        if t["lf"]:
            r[RI["lf_n"]] += 1
            if u and u[-1] in ("m", "g"):
                r[RI["lf_mg"]] += 1
        if t["li"]:
            r[RI["lines"]] += 1
            if par_first_line.get(t.get("par", t["pg"])) != t["ln"]:
                r[RI["li_n"]] += 1
                if u and u[0] in PF_FIRST:
                    r[RI["li_pf"]] += 1
    if vrows is not None:
        for x in vrows:
            if x["page"] not in idx:
                continue
            r = R[idx[x["page"]]]
            L_, c = x["letter"], x["code"]
            if L_ == "f" and c in "fuw":
                r[RI["vf_n"]] += 1; r[RI["vf_u"]] += c == "u"; r[RI["vf_w"]] += c == "w"
            elif L_ == "p" and c in "gj":
                r[RI["vp_n"]] += 1; r[RI["vp_j"]] += c == "j"
            elif L_ == "cph" and c in "GJ":
                r[RI["vcph_n"]] += 1; r[RI["vcph_J"]] += c == "J"
            elif L_ == "cfh" and c in "FU":
                r[RI["vcfh_n"]] += 1; r[RI["vcfh_U"]] += c == "U"
            elif L_ == "k":
                r[RI["vk_n"]] += 1; r[RI["vk_W"]] += c == "W"
    return pages, meta, R


def unit_matrix(tokens, pages, min_total=20, units=None):
    """page x unit counts; units with total < min_total pooled into one column (omnibus)."""
    idx = {p: i for i, p in enumerate(pages)}
    c = collections.Counter(g for t in tokens if t["pg"] in idx for g in t["u"])
    if units is None:
        units = sorted(g for g, n in c.items() if n >= min_total)
    ui = {g: i for i, g in enumerate(units)}
    U = np.zeros((len(pages), len(units) + 1))
    for t in tokens:
        if t["pg"] not in idx:
            continue
        for g in t["u"]:
            U[idx[t["pg"]], ui.get(g, len(units))] += 1
    if U[:, -1].sum() == 0:
        U = U[:, :-1]
    return units, U


# ------------------------------------------------------------------ permutation machinery
def _splits(n, na, n_perm, rng):
    """boolean (M x n) masks with na True each; exact enumeration if C(n,na) <= n_perm"""
    tot = math.comb(n, na)
    if tot <= n_perm:
        M = np.zeros((tot, n), bool)
        for i, comb in enumerate(itertools.combinations(range(n), na)):
            M[i, list(comb)] = True
        return M, True
    M = np.zeros((n_perm, n), bool)
    for i in range(n_perm):
        M[i, rng.choice(n, na, replace=False)] = True
    return M, False


def perm_test_feats(R, ga, gb, feats, n_perm=N_PERM, seed=SEED):
    """two-group page-permutation test of D = value(a) - value(b) for each feature."""
    rng = np.random.default_rng(seed)
    idx = np.array(list(ga) + list(gb))
    Rc = R[idx]
    na = len(ga)
    obs_mask = np.zeros(len(idx), bool); obs_mask[:na] = True
    M, exact = _splits(len(idx), na, n_perm, rng)
    A = M.astype(float) @ Rc
    B = Rc.sum(0)[None, :] - A
    Ao, Bo = Rc[obs_mask].sum(0), Rc[~obs_mask].sum(0)
    out = {}
    for f in feats:
        va, vb = feat_value(Ao, f), feat_value(Bo, f)
        d = va - vb
        dn = feat_value(A, f) - feat_value(B, f)
        dn = dn[~np.isnan(dn)]
        if np.isnan(d) or len(dn) == 0:
            out[f] = {"a": _f(va), "b": _f(vb), "D": None, "p": None,
                      "den_a": float(feat_den(Ao, f)), "den_b": float(feat_den(Bo, f))}
            continue
        if exact:
            p = float(np.mean(np.abs(dn) >= abs(d) - 1e-12))
        else:
            p = float((1 + np.sum(np.abs(dn) >= abs(d) - 1e-12)) / (len(dn) + 1))
        sd = float(dn.std())
        out[f] = {"a": _f(va), "b": _f(vb), "D": _f(d), "ratio": _f(va / vb) if vb else None,
                  "null_mean": _f(dn.mean()), "null_sd": sd, "z": _f((d - dn.mean()) / sd) if sd > 0 else None,
                  "p": p, "n_null": int(len(dn)), "exact": exact,
                  "den_a": float(feat_den(Ao, f)), "den_b": float(feat_den(Bo, f)),
                  "min_p_attainable": float(1 / len(dn)) if exact else float(1 / (len(dn) + 1))}
    holm(out)
    return out


def _f(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else round(x, 6)


def holm(res, key="p", out="p_holm"):
    items = [(k, v[key]) for k, v in res.items() if v.get(key) is not None]
    items.sort(key=lambda kv: kv[1])
    m = len(items)
    prev = 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(prev, (m - i) * p))
        res[k][out] = adj
        prev = adj
    return res


def chi2_table(G):
    """G: (..., groups, units) -> chi-square statistic"""
    tot = G.sum(axis=(-1, -2), keepdims=True)
    rs = G.sum(-1, keepdims=True)
    cs = G.sum(-2, keepdims=True)
    E = rs * cs / np.maximum(tot, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.where(E > 0, (G - E) ** 2 / np.where(E > 0, E, 1), 0.0)
    return q.sum(axis=(-1, -2))


def omnibus(U, labels, n_perm=N_PERM, seed=SEED):
    """labels: array of group ids (one per page row of U).  page-label permutation."""
    rng = np.random.default_rng(seed)
    labels = np.asarray(labels)
    gs = sorted(set(labels.tolist()))
    def stat(lab):
        G = np.stack([U[lab == g].sum(0) for g in gs])
        return float(chi2_table(G))
    obs = stat(labels)
    null = np.empty(n_perm)
    for i in range(n_perm):
        null[i] = stat(rng.permutation(labels))
    p = float((1 + np.sum(null >= obs)) / (n_perm + 1))
    return {"chi2": obs, "null_mean": float(null.mean()), "null_sd": float(null.std()),
            "z": float((obs - null.mean()) / null.std()) if null.std() > 0 else None,
            "ratio": float(obs / null.mean()) if null.mean() > 0 else None, "p": p,
            "groups": {str(g): int((labels == g).sum()) for g in gs}, "n_units": int(U.shape[1])}


# ------------------------------------------------------------------ cells
def cell_pages(pages, meta, hands=None, section=None, cu=None):
    out = []
    for i, p in enumerate(pages):
        h, s, c = meta[p]
        if hands is not None and h not in hands:
            continue
        if section is not None and s != section:
            continue
        if cu is not None and c != cu:
            continue
        out.append(i)
    return out


def contrasts(pages, meta):
    """prereg cells -> {name: (group_a idx, group_b idx, label)}"""
    cp = lambda **k: cell_pages(pages, meta, **k)
    c = collections.OrderedDict()
    c["HB_2v3"] = (cp(hands={"2"}, section="herbal", cu="B"), cp(hands={"3"}, section="herbal", cu="B"))
    c["HB_2v5"] = (cp(hands={"2"}, section="herbal", cu="B"), cp(hands={"5"}, section="herbal", cu="B"))
    c["HB_3v5"] = (cp(hands={"3"}, section="herbal", cu="B"), cp(hands={"5"}, section="herbal", cu="B"))
    c["HAB_1vB"] = (cp(hands={"1"}, section="herbal"), cp(hands={"2", "3", "5"}, section="herbal", cu="B"))
    c["S3_AvB"] = (cp(hands={"3"}, section="stars", cu="A"), cp(hands={"3"}, section="stars", cu="B"))
    c["C24_2v4"] = (cp(hands={"2"}, section="cosmological"), cp(hands={"4"}, section="cosmological"))
    c["P1_pharma_v_herbA"] = (cp(hands={"1"}, section="pharmaceutical"), cp(hands={"1"}, section="herbal"))
    return c


# ------------------------------------------------------------------ two-way model and seriation
def hand_effects(R, meta_rows, feats, w_mult=None, hands=HANDS, currier=False, reg=None):
    """WLS y_p = hand + section (+ Currier).  meta_rows: list of (hd, se, cu) per row.
    Returns (E hands x feats standardised, raw effects, section effects dict)."""
    n = len(meta_rows)
    if w_mult is None:
        w_mult = np.ones(n)
    secs = [s for s in SECTIONS if any(m[1] == s for m in meta_rows)]
    ref = "herbal"
    cols = [("h", h) for h in hands] + [("s", s) for s in secs if s != ref]
    if currier:
        cols.append(("c", "B"))
    X = np.zeros((n, len(cols)))
    ci = {c: i for i, c in enumerate(cols)}
    for i, (h, s, c) in enumerate(meta_rows):
        if h in hands:
            X[i, ci[("h", h)]] = 1
        if s != ref and ("s", s) in ci:
            X[i, ci[("s", s)]] = 1
        if currier and c == "B":
            X[i, ci[("c", "B")]] = 1
    E = np.full((len(hands), len(feats)), np.nan)
    raw = np.full((len(hands), len(feats)), np.nan)
    sec = {}
    for j, f in enumerate(feats):
        den = feat_den(R, f, reg)
        y = feat_value(R, f, reg)
        w = den * w_mult
        ok = (w > 0) & ~np.isnan(y)
        if ok.sum() < 3:
            continue
        sw = np.sqrt(w[ok])
        beta, *_ = np.linalg.lstsq(X[ok] * sw[:, None], y[ok] * sw, rcond=None)
        res = y[ok] - X[ok] @ beta
        # residual sd of a page of average weight: per-unit-weight variance sum(w r^2)/n over mean w
        rsd = math.sqrt(float(np.sum(w[ok] * res ** 2) / ok.sum()) / float(np.mean(w[ok])))
        hb = beta[:len(hands)]
        raw[:, j] = hb
        E[:, j] = (hb - np.mean(hb)) / rsd if rsd > 0 else 0.0
        sec[f] = {c[1]: float(beta[ci[c]]) for c in cols if c[0] != "h"}
    return E, raw, sec


def orders(k):
    for p in itertools.permutations(range(k)):
        if p[0] < p[-1]:
            yield p


def path_len(D, order):
    return float(sum(D[order[i], order[i + 1]] for i in range(len(order) - 1)))


def dist_matrix(E):
    E = np.nan_to_num(E)
    return np.sqrt(((E[:, None, :] - E[None, :, :]) ** 2).sum(-1))


def best_order(E):
    D = dist_matrix(E)
    allo = list(orders(len(E)))
    lens = np.array([path_len(D, o) for o in allo])
    b = int(np.argmin(lens))
    return allo[b], float(lens[b]), float(np.mean(np.delete(lens, b))), allo, lens


def canon(order):
    order = tuple(order)
    return order if order[0] < order[-1] else tuple(reversed(order))


def kendall_abs(order, truth):
    """|tau| between two orders of the same items (positions)"""
    pos_a = {x: i for i, x in enumerate(order)}
    pos_b = {x: i for i, x in enumerate(truth)}
    items = list(order)
    c = d = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            s = (pos_a[items[i]] - pos_a[items[j]]) * (pos_b[items[i]] - pos_b[items[j]])
            c += s > 0; d += s < 0
    return abs(c - d) / max(c + d, 1)


def bootstrap_strata(meta_rows, hands=HANDS):
    strata = collections.defaultdict(list)
    for i, (h, s, c) in enumerate(meta_rows):
        if h in hands:
            strata[(h, s)].append(i)
    return list(strata.values())


def boot_weights(strata, n, rng):
    w = np.zeros(n)
    for ix in strata:
        draw = rng.choice(ix, len(ix), replace=True)
        np.add.at(w, draw, 1)
    return w


def seriate(R, meta_rows, feats, n_boot=1000, seed=SEED, hands=HANDS, currier=False, reg=None):
    """hand seriation with page bootstrap.  -> dict"""
    E, raw, sec = hand_effects(R, meta_rows, feats, hands=hands, currier=currier, reg=reg)
    o, L_best, L_mean_other, allo, lens = best_order(E)
    # linearity: share of variance on first PC
    Ec = np.nan_to_num(E - np.nanmean(E, 0))
    sv = np.linalg.svd(Ec, compute_uv=False)
    pc1 = float(sv[0] ** 2 / max((sv ** 2).sum(), 1e-12))
    rng = np.random.default_rng(seed)
    strata = bootstrap_strata(meta_rows, hands)
    oc = collections.Counter()
    adj = collections.Counter()
    ends = collections.Counter()
    k = len(hands)
    for b in range(n_boot):
        w = boot_weights(strata, len(meta_rows), rng)
        Eb, _, _ = hand_effects(R, meta_rows, feats, w_mult=w, hands=hands, currier=currier, reg=reg)
        ob = canon(best_order(Eb)[0])
        oc[ob] += 1
        for i in range(k - 1):
            adj[tuple(sorted((ob[i], ob[i + 1])))] += 1
        ends[ob[0]] += 1; ends[ob[-1]] += 1
    modal, mcount = oc.most_common(1)[0]
    co = canon(o)
    adj_support = {f"{hands[a]}-{hands[b]}": adj[tuple(sorted((a, b)))] / n_boot
                   for a, b in itertools.combinations(range(k), 2)}
    order_adj = [adj[tuple(sorted((co[i], co[i + 1])))] / n_boot for i in range(k - 1)]
    stable = (oc[co] / n_boot >= 0.5) and min(order_adj) >= 0.7
    return {"feats": feats, "hands": hands, "order": [hands[i] for i in co],
            "path_len": L_best, "mean_other_path_len": L_mean_other,
            "pc1_share": pc1, "order_support": oc[co] / n_boot,
            "modal_order": [hands[i] for i in modal], "modal_support": mcount / n_boot,
            "order_adjacency_support": order_adj, "adjacency_support": adj_support,
            "end_share": {hands[i]: ends[i] / n_boot for i in range(k)},
            "top_orders": [{"order": [hands[i] for i in oo], "share": c / n_boot} for oo, c in oc.most_common(6)],
            "stable": bool(stable),
            "hand_effects_std": {hands[i]: {f: _f(E[i, j]) for j, f in enumerate(feats)} for i in range(k)},
            "hand_effects_raw": {hands[i]: {f: _f(raw[i, j]) for j, f in enumerate(feats)} for i in range(k)},
            "boot_orders": {"-".join(hands[i] for i in oo): c for oo, c in oc.items()}}


def included_feats(R, meta_rows, feats, hands=HANDS, min_den=20, reg=None):
    keep, drop = [], {}
    for f in feats:
        dens = {}
        for h in hands:
            ix = [i for i, m in enumerate(meta_rows) if m[0] == h]
            dens[h] = float(feat_den(R[ix].sum(0), f, reg)) if ix else 0.0
        if min(dens.values()) >= min_den:
            keep.append(f)
        else:
            drop[f] = dens
    return keep, drop


def dump(name, obj):
    with open(RES / name, "w") as fh:
        json.dump(obj, fh, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


def gen_units(tokens, top=15):
    c = collections.Counter(g for t in tokens for g in t["u"])
    return [g for g, _ in c.most_common(top)]


def gen_matrix(tokens, pages, units):
    """S_gen: shares of the top units + word length; rows = pages.  Returns (R_gen, feats) where
    feats are handled by gen_value/gen_den via a small closure-free encoding."""
    idx = {p: i for i, p in enumerate(pages)}
    R = np.zeros((len(pages), len(units) + 3))
    ui = {g: i for i, g in enumerate(units)}
    for t in tokens:
        if t["pg"] not in idx:
            continue
        r = R[idx[t["pg"]]]
        for g in t["u"]:
            if g in ui:
                r[ui[g]] += 1
        r[-3] += len(t["u"]); r[-2] += 1; r[-1] += len(t["u"])
    reg = collections.OrderedDict()
    nu = len(units)
    for i, g in enumerate(units):
        reg["u:" + g] = ((lambda i: lambda X: X[..., i])(i), lambda X: X[..., nu])
    reg["wl"] = (lambda X: X[..., nu + 2], lambda X: X[..., nu + 1])
    return R, reg


# ------------------------------------------------------------------ codicology (ZL headers)
ZL_FILE = BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"


def zl_headers():
    import re
    out = collections.OrderedDict()
    for line in open(ZL_FILE, encoding="utf-8", errors="replace"):
        m = re.match(r"^<(f\d+[rv]\d*)>\s+<!(.*)>", line)
        if not m:
            continue
        d = dict(re.findall(r"\$(\w)=(\S+?)(?=\s|$)", m.group(2)))
        out[m.group(1)] = d
    return out


def spectral_order(D):
    """Fiedler-vector seriation of a distance matrix, refined by 2-opt on open path length."""
    n = len(D)
    off = D[~np.eye(n, dtype=bool)]
    sig = float(np.median(off)) if off.size else 1.0
    S = np.exp(-(D ** 2) / (2 * max(sig, 1e-9) ** 2))
    Lp = np.diag(S.sum(1)) - S
    vals, vecs = np.linalg.eigh(Lp)
    order = list(np.argsort(vecs[:, 1]))
    improved = True
    while improved:
        improved = False
        for i in range(0, n - 1):
            for j in range(i + 1, n):
                new = order[:i] + order[i:j + 1][::-1] + order[j + 1:]
                if path_len(D, new) < path_len(D, order) - 1e-12:
                    order = new; improved = True
    return order
