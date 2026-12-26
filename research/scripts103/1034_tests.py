#!/usr/bin/env python3
"""Round 103 stage 4: layout model (section 2), scope tests T1-T5 with slide and shuffle nulls
(section 3), synthetic positive / negative controls and the five text controls (section 4).
Reads results103/measure.json; writes results103/layout_model.json, scope_tests.json, controls.json.
Usage: 1034_tests.py [--eye]   (--eye: also run the eye-confirmed sensitivity set)"""
import sys, json, pathlib, collections, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor

N_SEEDS = int(__import__("os").environ.get("N103_SEEDS", 100))
N_SEEDS_SEC = int(__import__("os").environ.get("N103_SEEDS_SEC", 50))
N_T5 = int(__import__("os").environ.get("N103_T5", 30))
REPEATS = int(__import__("os").environ.get("N103_REP", 20))
LOG = open(c.RES / "log_1034.txt", "a")
CK = {}
CKNAME = "checkpoint_1034.json"
PREV = {}


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s); LOG.write(s + "\n"); LOG.flush()


# ------------------------------------------------------------------ data model
def flat(l):
    g = [b for w in l["glyphs"][:l["nv"]] for b in w]
    u = [x for w in l["units"][:l["nv"]] for x in w]
    wi = [i for i, w in enumerate(l["units"][:l["nv"]]) for _ in w]
    return g, u, wi


def prep_lines(lines):
    for l in lines:
        l["_g"], l["_u"], l["_wi"] = flat(l)
        l["_blobs"] = l["blobs"][:l["nv"]]
    return lines


def edge_landing(l, xr):
    p, bl = l["p"], l["_blobs"]
    if xr >= bl[-1][1] - c.EDGE_TOL * p:
        return True
    for j, (a, b) in enumerate(bl):
        if abs(xr - b) <= c.EDGE_TOL * p:
            return True
        if j + 1 < len(bl) and b < xr < bl[j + 1][0]:
            return True
    return False


def covered(l, k, xs, xr):
    """flat indices of glyphs (other than k) whose centre lies in (xs, xr]."""
    out = []
    for j, (a, b) in enumerate(l["_g"]):
        m = (a + b) / 2
        if m > xr:
            break
        if m > xs and j != k:
            out.append(j)
    return out


def unit_end(l, cov):
    """span ends at a word edge, or the rest of the word after the span is a frequent ending."""
    if not cov:
        return False
    j = cov[-1]
    w = l["_wi"][j]
    rest = [l["_u"][x] for x in range(j + 1, len(l["_u"])) if l["_wi"][x] == w]
    if not rest:
        return True
    return "".join(rest) in l.get("_endings", c.ENDINGS)


def covered_words(l, wg, xr):
    p = l["p"]
    return [j for j in range(wg + 1, len(l["_blobs"])) if l["_blobs"][j][1] <= xr + c.EDGE_TOL * p]


def simpson(items):
    if not items:
        return 0.0
    cnt = collections.Counter(items)
    n = sum(cnt.values())
    return sum((v / n) ** 2 for v in cnt.values())


# ------------------------------------------------------------------ statistics
def stats(lines, bars, xr, which=("T1", "T2", "T3", "T4"), spans=None, bigram=None):
    out = {}
    if "T1" in which:
        out["T1"] = float(np.mean([edge_landing(lines[b["li"]], x) for b, x in zip(bars, xr)]))
    covs = [covered(lines[b["li"]], b["k"], b["xb"], x) for b, x in zip(bars, xr)] if spans is None else spans
    if "T2" in which:
        out["T2"] = float(np.mean([edge_landing(lines[b["li"]], x) or unit_end(lines[b["li"]], cv)
                                   for b, x, cv in zip(bars, xr, covs)]))
    if "T3" in which:
        seqs = [tuple(lines[b["li"]]["_u"][j] for j in cv) for b, cv in zip(bars, covs) if cv]
        out["T3"] = simpson([s[-1] for s in seqs]) + simpson(seqs)
        out["T3_n"] = len(seqs)
    if "T4" in which and bigram is not None:
        sur = []
        for b, x in zip(bars, xr):
            l = lines[b["li"]]
            for j in covered_words(l, b["w"], x):
                if j + 1 < len(l["words"]):
                    sur.append(bigram(l["words"][j], l["words"][j + 1]))
        out["T4"] = float(np.mean(sur)) if sur else float("nan")
        out["T4_n"] = len(sur)
    return out


def slide_xr(lines, bars, rng):
    xr, xs = [], []
    for b in bars:
        l = lines[b["li"]]
        Lp = b["xr"] - b["leg"]
        lo, hi = l["x0"], max(l["x0"], l["x1"] - Lp)
        leg = rng.uniform(lo, hi)
        xr.append(leg + Lp); xs.append(leg + (b["xb"] - b["leg"]))
    return np.array(xr), xs


def slide_spans(lines, bars, covs, rng):
    """T3 null: uncovered spans of the same glyph count at random positions on the same lines."""
    out = []
    for b, cv in zip(bars, covs):
        l = lines[b["li"]]
        n = len(cv)
        if n == 0:
            out.append([]); continue
        st = int(rng.integers(0, max(1, len(l["_g"]) - n + 1)))
        out.append(list(range(st, min(len(l["_g"]), st + n))))
    return out


def shuffle_xr(bars, rng, key=lambda b: (b["type"], b["hd"])):
    L = np.array([(b["xr"] - b["leg"]) / b["p"] for b in bars])
    grp = collections.defaultdict(list)
    for i, b in enumerate(bars):
        grp[key(b)].append(i)
    newL = L.copy()
    for ids in grp.values():
        newL[ids] = L[rng.permutation(ids)]
    return np.array([b["leg"] + Lx * b["p"] for b, Lx in zip(bars, newL)])


def summ(obs, vals, two_sided=False):
    if isinstance(obs, float) and math.isnan(obs):
        return dict(obs=None, mean=None, sd=None, z=None, p=1.0, n_seeds=0, ratio=None, note="not testable: no covered word (n = 0)")
    v = np.array([x for x in vals if not (isinstance(x, float) and math.isnan(x))], float)
    m, sd = float(v.mean()), float(v.std(ddof=1)) if len(v) > 1 else 0.0
    z = (obs - m) / sd if sd > 0 else float("nan")
    if two_sided:
        pv = (1 + np.sum(np.abs(v - m) >= abs(obs - m))) / (len(v) + 1)
    else:
        pv = (1 + np.sum(v >= obs)) / (len(v) + 1)
    return dict(obs=float(obs), mean=m, sd=sd, z=float(z), p=float(pv), n_seeds=len(v), ratio=float(obs / m) if m else None)


def run_nulls(lines, bars, xr_obs, seed, bigram=None, which=("T1", "T2", "T3", "T4"), shuffle_key=None, n_seeds=None):
    rng = np.random.default_rng(seed)
    obs = stats(lines, bars, xr_obs, which, bigram=bigram)
    untestable = {}
    if "T4" in which and obs.get("T4_n", 0) == 0:
        which = tuple(t for t in which if t != "T4")
        untestable["T4"] = dict(slide=None, shuffle=None, p=None, n=0, note="not testable: no bar covers a whole following word")
    covs = [covered(lines[b["li"]], b["k"], b["xb"], x) for b, x in zip(bars, xr_obs)]
    sl, sh = collections.defaultdict(list), collections.defaultdict(list)
    bars_sh = [dict(b, xr=x) for b, x in zip(bars, xr_obs)]
    for s in range(n_seeds or N_SEEDS):
        x, xs = slide_xr(lines, bars_sh, rng)
        r = {}
        for t in ("T1", "T2"):
            if t in which:
                r[t] = stats(lines, [dict(b, xb=q) for b, q in zip(bars, xs)], x, (t,))[t]
        if "T3" in which:
            r["T3"] = stats(lines, bars, x, ("T3",), spans=slide_spans(lines, bars, covs, rng))["T3"]
        if "T4" in which and bigram is not None:
            r["T4"] = stats(lines, [dict(b, w=lines[b["li"]]["_wi"][min(len(lines[b["li"]]["_wi"]) - 1, max(0, int(np.searchsorted([g[0] for g in lines[b["li"]]["_g"]], q)) - 1))]) for b, q in zip(bars, xs)], x, ("T4",), bigram=bigram)["T4"]
        for k, v in r.items():
            sl[k].append(v)
        x2 = shuffle_xr(bars_sh, rng, key=shuffle_key or (lambda b: (b["type"], b["hd"])))
        r2 = stats(lines, bars, x2, which, bigram=bigram)
        for k in which:
            if k in r2:
                sh[k].append(r2[k])
    out = {}
    for t in which:
        if t not in obs:
            continue
        two = t == "T4"
        a = summ(obs[t], sl[t], two) if sl.get(t) else None
        b2 = summ(obs[t], sh[t], two) if sh.get(t) else None
        ps = [z["p"] for z in (a, b2) if z]
        decide = b2["p"] if t == "T4" else max(ps)
        out[t] = dict(slide=a, shuffle=b2, p=float(decide), n=obs.get(t + "_n", len(bars)))
    out.update(untestable)
    return out


def holm(ps):
    keys = sorted(ps, key=lambda k: ps[k])
    m, out, run = len(keys), {}, 0.0
    for i, k in enumerate(keys):
        run = max(run, min(1.0, (m - i) * ps[k]))
        out[k] = run
    return out


# ------------------------------------------------------------------ layout model and T5
def features(lines, bars, text=False):
    cat = {}
    rows = []
    for b in bars:
        l = lines[b["li"]]
        p = l["p"]
        f = dict(xshare=(b["xa"] - l["x0"]) / max(1.0, l["x1"] - l["x0"]), space_end=(l["x1"] - b["xb"]) / p,
                 wi=b["w"], line_init=float(b["w"] == 0), first=float(l["first"]), page_first=float(l["tidx"] == 0),
                 free=float(b.get("space_above", 0.0) or 0.0), clipped=float(b.get("clipped", False)), pitch=p,
                 mgw=l["mean_glyph_w"] or 0.0, own_w=(b["xb"] - b["xa"]) / p, asc3=b.get("asc_next3", 0))
        for key in ("type", "hd", "se", "cu"):
            f[f"{key}={b.get(key) if key in b else l.get(key)}"] = 1.0
        if text:
            bl = l["_blobs"]
            ends = [(bl[j][1] - b["xb"]) / p if j < len(bl) else 20.0 for j in (b["w"], b["w"] + 1, b["w"] + 2)]
            f.update(d_own=ends[0], d_next=ends[1], d_next2=ends[2], d_end=dist_ending(l, b) / p)
        rows.append(f)
    keys = sorted({k for r in rows for k in r})
    return np.array([[r.get(k, 0.0) for k in keys] for r in rows], float), keys


def dist_ending(l, b):
    """distance from the gallows' right edge to the onset of the nearest following frequent ending."""
    us, g, wi = l["_u"], l["_g"], l["_wi"]
    best = 20.0 * l["p"]
    ends = l.get("_endings", c.ENDINGS)
    for j in range(b["k"] + 1, len(us)):
        w = wi[j]
        rest = "".join(us[x] for x in range(j, len(us)) if wi[x] == w)
        if rest in ends:
            return g[j][0] - b["xb"]
    return best


def cv_pred(X, y, groups, seed, model="gbr"):
    pages = sorted(set(groups))
    rng = np.random.default_rng(seed)
    perm = {pg: i % 5 for i, pg in enumerate(rng.permutation(pages))}
    fold = np.array([perm[g] for g in groups])
    pred = np.zeros(len(y))
    for k in range(5):
        tr, te = fold != k, fold == k
        if te.sum() == 0:
            continue
        if model == "ridge":
            mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
            m = Ridge(alpha=3.0).fit((X[tr] - mu) / sd, y[tr]); pred[te] = m.predict((X[te] - mu) / sd)
        else:
            m = GradientBoostingRegressor(n_estimators=150, max_depth=3, learning_rate=0.05, subsample=0.8,
                                          random_state=int(seed)).fit(X[tr], y[tr]); pred[te] = m.predict(X[te])
    return pred


def layout_model(lines, bars, reps=REPEATS):
    y = np.array([(b["xr"] - b["leg"]) / b["p"] for b in bars])
    groups = [lines[b["li"]]["page"] for b in bars]
    X, keys = features(lines, bars)
    Xt = np.array([[1.0 if k == f"type={b['type']}" else 0.0 for k in keys if k.startswith("type=")] for b in bars])
    res = dict(n=len(y))
    preds = []
    for name, XX in (("type", Xt), ("layout", X)):
        for model in ("ridge", "gbr"):
            ms, r2 = [], []
            for r in range(reps):
                pr = cv_pred(XX, y, groups, c.SEED + r, model)
                ms.append(np.mean(np.abs(pr - y))); r2.append(1 - np.sum((pr - y) ** 2) / np.sum((y - y.mean()) ** 2))
                if name == "layout" and model == "gbr":
                    preds.append(pr)
            res[f"{name}_{model}"] = dict(mae=float(np.mean(ms)), r2=float(np.mean(r2)))
    res["median_only_mae"] = float(np.mean(np.abs(y - np.median(y))))
    pred = np.mean(preds, 0)
    return res, pred, y


def t5(lines, bars, seed, n_null=N_T5, reps=3):
    y = np.array([(b["xr"] - b["leg"]) / b["p"] for b in bars])
    groups = [lines[b["li"]]["page"] for b in bars]
    X0, _ = features(lines, bars)
    X1, k1 = features(lines, bars, text=True)
    tcols = [i for i, k in enumerate(k1) if k in ("d_own", "d_next", "d_next2", "d_end")]

    def gain(X1x):
        g = []
        for r in range(reps):
            a = cv_pred(X0, y, groups, seed + r); b = cv_pred(X1x, y, groups, seed + r)
            g.append(np.mean(np.abs(a - y)) - np.mean(np.abs(b - y)))
        return float(np.mean(g))
    obs = gain(X1)
    rng = np.random.default_rng(seed)
    grp = collections.defaultdict(list)
    for i, b in enumerate(bars):
        grp[(b["type"], b.get("hd"))].append(i)
    null = []
    for s in range(n_null):
        Xp = X1.copy()
        for ids in grp.values():
            pi = rng.permutation(ids)
            Xp[np.ix_(ids, tcols)] = X1[np.ix_(pi, tcols)]
        null.append(gain(Xp))
    return dict(summ(obs, null), mae_gain=obs)


# ------------------------------------------------------------------ bigram for T4
def make_bigram(corpus_tokens, exclude):
    """add-0.5 bigram P(next | word) on running 10b, leaving out the covered (line, word index) pairs."""
    cnt, uni = collections.Counter(), collections.Counter()
    V = len({t["w"] for t in corpus_tokens})
    byline = collections.defaultdict(list)
    for t in corpus_tokens:
        byline[t["ln"]].append(t["w"])
    for ln, ws in byline.items():
        for j in range(len(ws) - 1):
            if (ln, j) in exclude:
                continue
            cnt[(ws[j], ws[j + 1])] += 1; uni[ws[j]] += 1

    def f(a, b):
        return -math.log2((cnt[(a, b)] + 0.5) / (uni[a] + 0.5 * V))
    return f


# ------------------------------------------------------------------ main runs
def bar_list(lines, types, min_O=0.0, free_only=False):
    out = []
    for li, l in enumerate(lines):
        for b in l["bars"]:
            if not b["traced"] or b["type"] not in types:
                continue
            O = (b["xr"] - b["xb"]) / l["p"]
            if O <= min_O or (free_only and b["clipped"]):
                continue
            out.append(dict(b, li=li, p=l["p"], hd=l["hd"], se=l["se"], cu=l["cu"], O=O))
    return out


def full_battery(lines, bars, seed, bigram=None, label="", do_t5=True, n_seeds=None):
    if label in PREV:                                      # resume from this part's checkpoint
        CK[label] = PREV[label]
        log(label, "(resumed from checkpoint)")
        return PREV[label]
    r = run_nulls(lines, bars, np.array([b["xr"] for b in bars]), seed, bigram=bigram, n_seeds=n_seeds,
                  which=("T1", "T2", "T3", "T4") if bigram else ("T1", "T2", "T3"))
    if do_t5:
        r["T5"] = t5(lines, bars, seed)
        r["T5"]["p"] = r["T5"]["p"]
    ps = {k: v["p"] for k, v in r.items() if v.get("p") is not None}
    hh = holm(ps)
    for k in r:
        r[k]["p_holm"] = hh.get(k)

    def z(d):
        return None if not isinstance(d, dict) or d.get("z") is None else round(d["z"], 2)
    log(label, json.dumps({k: dict(z_slide=z(v.get("slide")), z_shuffle=z(v.get("shuffle")) if "shuffle" in v else z(v),
                                   p_holm=v["p_holm"]) for k, v in r.items()}))
    CK[label] = r
    c.jdump(CK, CKNAME)
    return r


def synthetic(lines, bars, mode, pred, resid, rng):
    out = []
    obs_k = [len(covered_words(lines[b["li"]], b["w"], b["xr"])) for b in bars]
    for i, b in enumerate(bars):
        l = lines[b["li"]]
        if mode == "scope":
            k = obs_k[rng.integers(len(obs_k))]
            j = min(len(l["_blobs"]) - 1, b["w"] + k)
            xr = l["_blobs"][j][1] + rng.normal(0, 0.10) * b["p"]
        else:
            L = max(0.05, pred[i] + resid[rng.integers(len(resid))])
            xr = b["leg"] + L * b["p"]
        out.append(dict(b, xr=float(max(xr, b["xb"] - 0.2 * b["p"]))))
    return out


# --- text controls laid out on the Voynich skeleton with nominal widths
UNIT_P = 0.35   # one nominal glyph unit = 0.35 line heights (round 17 PX_PER_UNIT)


def control_lines(tokens, n_lines, endings):
    byln = collections.OrderedDict()
    for t in tokens:
        byln.setdefault(t["ln"], []).append(t)
    lines = []
    p = 100.0
    for ln, ts in byln.items():
        if len(ts) < 4:
            continue
        x = 0.0
        glyphs, blobs, units = [], [], []
        for t in ts:
            us = list(t["u"])
            wg = []
            a = x
            for u in us:
                w = c.W.NOMINAL_W[u] * UNIT_P * p
                wg.append([x, x + w]); x += w
            glyphs.append(wg); blobs.append([a, x]); units.append(us)
            x += 0.45 * p
        l = dict(page=ts[0]["pg"], line_id=ln, x0=0.0, x1=x - 0.45 * p, p=p, nv=len(ts), units=units, words=[t["w"] for t in ts],
                 glyphs=glyphs, blobs=blobs, first=bool(ts[0]["pi"]), tidx=0, hd=None, se=None, cu=None,
                 mean_glyph_w=UNIT_P, _endings=endings)
        lines.append(l)
        if len(lines) >= n_lines:
            break
    return prep_lines(lines)


def control_bars(clines, vbars, vlines, Ls, mode, rng, obs_k):
    bars = []
    for i, vb in enumerate(vbars):
        li = i % len(clines)
        l = clines[li]
        share = (vb["xa"] - vlines[vb["li"]]["x0"]) / max(1.0, vlines[vb["li"]]["x1"] - vlines[vb["li"]]["x0"])
        xt = l["x0"] + share * (l["x1"] - l["x0"])
        k = int(np.argmin([abs(g[0] - xt) for g in l["_g"]]))
        xa, xb = l["_g"][k]
        w = l["_wi"][k]
        if mode == "scope":
            kk = obs_k[rng.integers(len(obs_k))]
            j = min(len(l["_blobs"]) - 1, w + kk)
            xr = l["_blobs"][j][1] + rng.normal(0, 0.10) * l["p"]
        else:
            xr = xa + Ls[rng.integers(len(Ls))] * l["p"]
        bars.append(dict(li=li, k=k, w=w, i=0, xa=xa, xb=xb, leg=xa, xr=float(max(xr, xb - 0.2 * l["p"])), type="g", hd=None,
                         p=l["p"], space_above=1.0, clipped=False, asc_next3=0))
    return bars


def top_endings(tokens, k=7):
    cnt = collections.Counter()
    for t in tokens:
        if len(t["w"]) >= 4:
            cnt[t["w"][-2:]] += 1
    return tuple(e for e, _ in cnt.most_common(k))


def main():
    eye = "--eye" in sys.argv
    L = prep_lines([l for l in c.jload("measure.json")["lines"] if l["tier"] == "count"])
    D = bar_list(L, c.TEST, 0.30, free_only=True)
    deciding = "extended_free"
    if len(D) < 40:
        D = bar_list(L, c.TEST, 0.0)
        deciding = "test_set_O>0 (fallback: fewer than 40 extended free bars)"
    R = bar_list(L, c.REF, 0.0)
    log("deciding set", deciding, len(D), "reference", len(R))
    allb = bar_list(L, c.GALL, -99)
    lm, pred_all, y_all = layout_model(L, allb)
    resid_all = y_all - pred_all
    idx = {(b["li"], b["k"]): i for i, b in enumerate(allb)}
    dpred = np.array([pred_all[idx[(b["li"], b["k"])]] for b in D])
    dres = np.array([resid_all[idx[(b["li"], b["k"])]] for b in D])
    for b, r_ in zip(D, dres):
        b["resid"] = float(r_)
    lm["deciding_mae_layout"] = float(np.mean(np.abs(dres)))
    lm["deciding_mae_median"] = float(np.mean(np.abs(y_all[[idx[(b['li'], b['k'])] for b in D]] - np.median(y_all[[idx[(b['li'], b['k'])] for b in D]]))))
    lm["by_type_median_L"] = {t: float(np.median([y for b, y in zip(allb, y_all) if b["type"] == t])) for t in c.GALL if any(b["type"] == t for b in allb)}
    c.jdump(dict(model=lm, residuals=[dict(line_id=L[b["li"]]["line_id"], type=b["type"], w=b["w"], k=b["k"], L=float(y), pred=float(pr))
                                       for b, y, pr in zip(allb, y_all, pred_all)]), "layout_model.json")
    log("layout model", json.dumps(lm))

    toks = L_ = None
    import lib10 as LL
    vt = LL.load_corpus("voynich_running", version="10b")
    excl = set()
    for b in D:
        l = L[b["li"]]
        for j in covered_words(l, b["w"], b["xr"]):
            excl.add((l["line_id"], j))
    big = make_bigram(vt, excl)

    part = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
    global CKNAME
    CKNAME = f"checkpoint_1034_{part}.json"
    if "--resume" in sys.argv and (c.RES / CKNAME).exists():
        PREV.update(c.jload(CKNAME))
    if part == "controls":
        return run_controls(L, D, dpred, dres, vt)
    res = dict(deciding=deciding, n_deciding=len(D), n_reference=len(R), n_seeds=N_SEEDS, n_seeds_secondary=N_SEEDS_SEC)
    res["voynich"] = full_battery(L, D, c.SEED, bigram=big, label="VOYNICH deciding")
    res["reference"] = full_battery(L, R, c.SEED + 1, bigram=big, label="reference t/k/cth/ckh", do_t5=False, n_seeds=N_SEEDS_SEC)
    # secondary sets (no Holm across them)
    sec = {}
    q = np.quantile([b["resid"] for b in D], 0.75)
    sec["resid_top_quartile"] = [b for b in D if b["resid"] >= q]
    sec["free_only"] = [b for b in D if not b["clipped"]]
    sec["extended_O>=0.3"] = [b for b in D if b["O"] >= 0.3]
    for h in sorted({b["hd"] for b in D if b["hd"]}):
        sec[f"hand_{h}"] = [b for b in D if b["hd"] == h]
    if eye:
        ok = set(tuple(x) for x in c.jload("eye_extended.json")["confirmed"])
        sec["eye_confirmed_extended"] = [b for b in D if (L[b["li"]]["line_id"], b["k"]) in ok]
    res["secondary"] = {}
    for k, bs in sec.items():
        if len(bs) >= 10:
            res["secondary"][k] = dict(n=len(bs), tests=full_battery(L, bs, c.SEED + 7, label="secondary " + k, do_t5=False, n_seeds=N_SEEDS_SEC))
    # prefix-tier sensitivity
    Lp = prep_lines([l for l in c.jload("measure.json")["lines"]])
    Dp = bar_list(Lp, c.TEST, 0.0)
    res["secondary"]["count+prefix_tiers"] = dict(n=len(Dp), tests=full_battery(Lp, Dp, c.SEED + 8, label="count+prefix", do_t5=False, n_seeds=N_SEEDS_SEC))
    c.jdump(res, "scope_tests.json")
    if part == "all":
        run_controls(L, D, dpred, dres, vt)


def run_controls(L, D, dpred, dres, vt):
    import lib10 as LL
    rng = np.random.default_rng(c.SEED + 50)
    ctl = {}
    ctl["PC_syn_scope"] = full_battery(L, synthetic(L, D, "scope", dpred, dres, rng), c.SEED + 51, label="PC-syn scope")
    ctl["NC_syn_layout"] = full_battery(L, synthetic(L, D, "layout", dpred, dres, rng), c.SEED + 52, label="NC-syn layout")
    obs_k = [len(covered_words(L[b["li"]], b["w"], b["xr"])) for b in D]
    Ls = [(b["xr"] - b["leg"]) / b["p"] for b in D]
    import importlib
    sys.path.insert(0, str(c.BASE / "scripts23"))
    nulls = importlib.import_module("sf23.nulls")
    bede = LL.load_corpus("latin_bede", version="10b")
    texts = {"latin_bede": bede, "italian_dante": LL.load_corpus("italian_dante", version="10b"),
             "encrypted_latin": LL.substitution_encrypt(bede, seed=1)[0],
             "timm_generated": nulls.timm_tokens(LL.load_corpus("voynich_running"), 8),
             "shuffled_voynich": LL.shuffle_tokens(vt, "within_page", 20261117)}
    for name, tk in texts.items():
        endings = top_endings(tk) if name in ("latin_bede", "italian_dante", "encrypted_latin") else c.ENDINGS
        cl = control_lines(tk, 600, endings)
        for mode in ("layout", "scope"):
            bs = control_bars(cl, D, L, Ls, mode, rng, obs_k)
            ctl[f"{name}_{mode}"] = full_battery(cl, bs, c.SEED + 60, label=f"control {name} {mode}")
    c.jdump(ctl, "controls.json")


if __name__ == "__main__":
    main()
