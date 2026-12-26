"""Round 69 tests (PREREG69 sections 2-6): within-group coherence (C1-C9), group beyond flow and height
(G1-G8) with the out-of-sample model comparison, text next to groups (T1, L1, M1), controls.
-> results69/tests.json, results69/models.json, results69/controls.json.  CPU only, numpy.
Usage: 693_tests.py [--part figs|text|all] [--quick]"""
import json, math, sys
from collections import defaultdict, Counter
import numpy as np
import lib69
from lib69 import PAGES, R69

QUICK = "--quick" in sys.argv
PART = sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "all"
NPERM = 1000 if QUICK else 10000
NRUN = 20 if QUICK else 200
NCTL = 300 if QUICK else 2000
NBOOT = 2000

ATTRS = ["A1_headwear", "A2_headwear_type", "A3_holds", "A4_items", "A5_hue", "A6_darkness", "A7_chroma",
         "A8_size", "A9_posture"]
DRAWN = ["A1_headwear", "A3_holds", "A4_items", "A8_size", "A9_posture"]
CATS = ["none", "crown", "scarf", "cap"]


# ---------------------------------------------------------------- data
def load():
    F = [f for f in lib69.figures() if lib69.gid(f)]
    sz = {}
    for p in PAGES:
        s = [math.sqrt((f["box"][2] - f["box"][0]) * (f["box"][3] - f["box"][1])) for f in F if f["page"] == p]
        sz[p] = float(np.median(s)) if s else 1.0
    nets = {p: lib69.lib66.load_net(p) for p in PAGES}
    rows = []
    for f in F:
        t = f["tag"]; hw = t.get("headwear")
        held = t.get("held") or []
        b = f["box"]
        body = next(z for z in nets[f["page"]]["figures"] if z["id"] == f["figure"])["body"]
        a = {
            "A1_headwear": np.nan if hw in (None, "unclear") else float(hw != "none"),
            "A2_headwear_type": None if hw in (None, "unclear") else hw,
            "A3_holds": np.nan if held == ["unclear"] else float(len(held) > 0),
            "A4_items": np.nan if f["items"] is None else float(f["items"]),
            "A5_hue": np.nan if f["hue"] is None else f["hue"],
            "A6_darkness": np.nan if f["darkness"] is None else f["darkness"],
            "A7_chroma": np.nan if f["chroma"] is None else f["chroma"],
            "A8_size": math.sqrt((b[2] - b[0]) * (b[3] - b[1])) / sz[f["page"]],
            "A9_posture": math.log((b[3] - b[1]) / (b[2] - b[0])),
        }
        rows.append({"page": f["page"], "fig": f["figure"], "g": lib69.gid(f), "hops": float(f["hops"]),
                     "height": f["height"], "x": body[0], "y": body[1], **a})
    return rows


def matrix(rows, attr):
    """-> (Y n x k with nan rows for missing, present mask)"""
    if attr == "A2_headwear_type":
        Y = np.array([[float(r[attr] == c) for c in CATS] if r[attr] else [np.nan] * 4 for r in rows])
    else:
        Y = np.array([[r[attr]] for r in rows], float)
    return Y, ~np.isnan(Y[:, 0])


# ---------------------------------------------------------------- eta squared machinery
class EtaPages:
    """pooled within-page eta^2 of Y by group labels, with within-page label permutations."""

    def __init__(self, rows, Y, present, labels=None):
        labels = labels if labels is not None else [r["g"] for r in rows]
        self.pages = []
        for p in PAGES:
            idx = [i for i, r in enumerate(rows) if r["page"] == p and present[i]]
            if len(idx) < 3:
                continue
            lab = [labels[i] for i in idx]
            u = sorted(set(lab))
            if len(u) < 2:
                continue
            M = np.zeros((len(idx), len(u)))
            for j, l in enumerate(lab):
                M[j, u.index(l)] = 1
            self.pages.append({"page": p, "idx": np.array(idx), "M": M, "n_g": M.sum(0)})

    def stat_from(self, Ylist):
        """Ylist: per page arrays (B x n x k) already permuted -> pooled eta (B,)"""
        ssb = sst = 0
        for pg, Yp in zip(self.pages, Ylist):
            Yc = Yp - Yp.mean(axis=-2, keepdims=True)
            sst = sst + (Yc ** 2).sum(axis=(-2, -1))
            S = np.einsum("bnk,ng->bgk", Yc, pg["M"])
            ssb = ssb + ((S ** 2) / pg["n_g"][None, :, None]).sum(axis=(-2, -1))
        return ssb / sst

    def observed(self, Y):
        return float(self.stat_from([Y[pg["idx"]][None] for pg in self.pages])[0])

    def perm(self, Y, B, rng, chunk=2000):
        out = []
        for s in range(0, B, chunk):
            b = min(chunk, B - s)
            Yl = []
            for pg in self.pages:
                n = len(pg["idx"])
                P = np.argsort(rng.random((b, n)), axis=1)
                Yl.append(Y[pg["idx"]][P])
            out.append(self.stat_from(Yl))
        return np.concatenate(out)

    def per_page(self, Y):
        res = {}
        for pg in self.pages:
            e = float(self.stat_from([Y[pg["idx"]][None]][:1] if False else [Y[pg["idx"]][None]])[0]) if False else None
            Yp = Y[pg["idx"]]; Yc = Yp - Yp.mean(0)
            S = pg["M"].T @ Yc
            res[pg["page"]] = {"eta2": float(((S ** 2) / pg["n_g"][:, None]).sum() / max((Yc ** 2).sum(), 1e-12)),
                               "n": len(pg["idx"]), "groups": int(pg["M"].shape[1])}
        return res


def icc1(rows, Y, present):
    """ICC(1) from one-way ANOVA on page-centred values, groups pooled over pages (k = mean group size)."""
    y = Y[:, 0].copy()
    pm = defaultdict(list)
    for i, r in enumerate(rows):
        if present[i]:
            pm[r["page"]].append(y[i])
    gv = defaultdict(list)
    for i, r in enumerate(rows):
        if present[i]:
            gv[r["g"]].append(y[i] - np.mean(pm[r["page"]]))
    G = [np.array(v) for v in gv.values()]
    N = sum(len(v) for v in G); k = len(G)
    if k < 2 or N - k < 1:
        return None
    gm = np.mean(np.concatenate(G))
    msb = sum(len(v) * (v.mean() - gm) ** 2 for v in G) / (k - 1)
    msw = sum(((v - v.mean()) ** 2).sum() for v in G) / (N - k)
    n0 = (N - sum(len(v) ** 2 for v in G) / N) / (k - 1)
    return float((msb - msw) / (msb + (n0 - 1) * msw))


def pval(obs, null, tail="upper"):
    null = np.asarray(null)
    if tail == "upper":
        return float((1 + np.sum(null >= obs - 1e-12)) / (1 + len(null)))
    return float((1 + np.sum(null <= obs + 1e-12)) / (1 + len(null)))


def shuffle30(fn_shuffled, obs):
    v = np.array([fn_shuffled(s) for s in range(30)])
    m, sd = float(v.mean()), float(v.std(ddof=1))
    return {"mean": m, "sd": sd, "z": (obs - m) / sd if sd > 0 else None, "ratio": obs / m if m else None}


# ---------------------------------------------------------------- design (page dummies + covariates)
def design(rows, sel, cov, interact=False):
    """page intercepts + covariates (one pooled slope each; interact=True: one slope per page)."""
    pages = sorted({rows[i]["page"] for i in sel})
    P = len(pages)
    X = np.zeros((len(sel), P + len(cov) * (P if interact else 1)))
    for j, i in enumerate(sel):
        k = pages.index(rows[i]["page"])
        X[j, k] = 1
        for c, name in enumerate(cov):
            X[j, P + (c * P + k if interact else c)] = rows[i][name]
    return X


def resid_maker(X):
    return np.eye(X.shape[0]) - X @ np.linalg.pinv(X)


class GTest:
    """G: eta^2 by group of residuals of y on page + hops + height; Freedman-Lane null."""

    def __init__(self, rows, present, interact=False):
        self.sel = [i for i in range(len(rows)) if present[i]]
        # pages with >= 3 present figures (others: single-figure pages give no residual)
        cnt = Counter(rows[i]["page"] for i in self.sel)
        self.sel = [i for i in self.sel if cnt[rows[i]["page"]] >= 3]
        self.rows = rows
        X = design(rows, self.sel, ["hops", "height"], interact)
        self.M = resid_maker(X)
        sub = [rows[i] for i in self.sel]
        self.eta = EtaPages(sub, np.zeros((len(sub), 1)), np.ones(len(sub), bool))
        self.pidx = defaultdict(list)
        for j, i in enumerate(self.sel):
            self.pidx[rows[i]["page"]].append(j)

    def observed(self, y):
        r = self.M @ y[self.sel]
        return self.eta.observed(r[:, None]), r

    def perm(self, y, B, rng, chunk=1000):
        e = self.M @ y[self.sel]
        out = []
        for s in range(0, B, chunk):
            b = min(chunk, B - s)
            E = np.tile(e, (b, 1))
            for p, js in self.pidx.items():
                js = np.array(js)
                P = np.argsort(rng.random((b, len(js))), axis=1)
                E[:, js] = e[js][P]
            R = E @ self.M.T
            out.append(self.eta.stat_from([R[:, pg["idx"]][:, :, None] for pg in self.eta.pages]))
        return np.concatenate(out)


# ---------------------------------------------------------------- LOO models
def loo_errors(rows, y, present):
    """per-figure LOO squared errors for each model; baseline = page mean of the others."""
    sel = [i for i in range(len(rows)) if present[i]]
    cnt = Counter(rows[i]["page"] for i in sel)
    sel = [i for i in sel if cnt[rows[i]["page"]] >= 3]
    yy = y[sel]
    pages = [rows[i]["page"] for i in sel]
    err = {}
    # baseline and group
    base = np.zeros(len(sel)); grp = np.zeros(len(sel)); knn = np.zeros(len(sel))
    for j, i in enumerate(sel):
        same_p = [k for k in range(len(sel)) if pages[k] == pages[j] and k != j]
        base[j] = yy[same_p].mean()
        same_g = [k for k in same_p if rows[sel[k]]["g"] == rows[i]["g"]]
        grp[j] = yy[same_g].mean() if same_g else base[j]
        d = sorted(same_p, key=lambda k: (rows[sel[k]]["x"] - rows[i]["x"]) ** 2 + (rows[sel[k]]["y"] - rows[i]["y"]) ** 2)
        knn[j] = yy[d[:3]].mean()
    err["page"] = (yy - base) ** 2
    err["group"] = (yy - grp) ** 2
    err["knn"] = (yy - knn) ** 2
    for name, cov in [("height", ["height"]), ("flow", ["hops"]), ("flowheight", ["hops", "height"])]:
        X = design(rows, sel, cov)
        H = X @ np.linalg.pinv(X)
        e = yy - H @ yy
        h = np.clip(np.diag(H), None, 1 - 1e-9)
        err[name] = (e / (1 - h)) ** 2
    # in-sample R2 within page
    def r2in(cov, grp_int=False):
        if grp_int:
            gs = sorted({rows[i]["g"] for i in sel})
            X = np.zeros((len(sel), len(gs)))
            for j, i in enumerate(sel):
                X[j, gs.index(rows[i]["g"])] = 1
        else:
            X = design(rows, sel, cov)
        P0 = design(rows, sel, [])
        e0 = yy - P0 @ np.linalg.pinv(P0) @ yy
        e1 = yy - X @ np.linalg.pinv(X) @ yy
        return 1 - (e1 ** 2).sum() / (e0 ** 2).sum()
    insample = {"group": float(r2in(None, True)), "flowheight": float(r2in(["hops", "height"])),
                "flow": float(r2in(["hops"])), "height": float(r2in(["height"]))}
    return err, pages, insample


def r2_from(err, idx=None):
    b = err["page"] if idx is None else err["page"][idx]
    return {m: float(1 - (e if idx is None else e[idx]).sum() / b.sum()) for m, e in err.items() if m != "page"}


def model_compare(rows, y, present, rng, nboot=NBOOT):
    err, pages, ins = loo_errors(rows, y, present)
    r2 = r2_from(err)
    up = sorted(set(pages)); pidx = {p: [j for j, q in enumerate(pages) if q == p] for p in up}
    diffs = defaultdict(list)
    for _ in range(nboot):
        samp = rng.choice(len(up), len(up))
        idx = np.concatenate([pidx[up[s]] for s in samp])
        r = r2_from(err, idx)
        for m in ("flowheight", "height", "flow", "knn"):
            diffs[m].append(r["group"] - r[m])
    ci = {f"group_minus_{m}": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for m, v in diffs.items()}
    share = ins["flowheight"] / ins["group"] if ins["group"] > 0 else None
    return {"loo_r2": r2, "ci95": ci, "insample_r2": ins, "flowheight_share_of_group": share, "n": len(pages),
            "pages": len(up)}


# ---------------------------------------------------------------- figure tests
def simulate_attr(rows, attr, present, rng, mode="entry"):
    """simulated attribute values on real layout (PREREG69 section 6)."""
    n = len(rows)
    if mode == "entry":
        u = {g: rng.standard_normal() for g in {r["g"] for r in rows}}
        z = np.array([0.6 * u[r["g"]] for r in rows]) + 0.8 * rng.standard_normal(n)
    else:
        key = "hops" if mode == "flow" else "height"
        z = np.zeros(n)
        for p in PAGES:
            idx = [i for i, r in enumerate(rows) if r["page"] == p]
            if not idx:
                continue
            v = np.array([rows[i][key] for i in idx], float)
            z[idx] = (v - v.mean()) / v.std() if v.std() > 0 else 0
        z = 0.6 * z + 0.8 * rng.standard_normal(n)
    if attr == "A2_headwear_type":
        Y = np.full((n, 4), np.nan)
        obs = Counter(r[attr] for r in rows if r[attr])
        tot = sum(obs.values())
        for p in PAGES:
            idx = [i for i, r in enumerate(rows) if r["page"] == p]
            pc = Counter(rows[i][attr] for i in idx if rows[i][attr])
            pt = sum(pc.values()) or 1
            marg = np.array([pc[c] / pt for c in CATS])
            for g in {rows[i]["g"] for i in idx}:
                pr = 0.5 * rng.dirichlet(np.ones(4)) + 0.5 * marg
                for i in idx:
                    if rows[i]["g"] == g and present[i]:
                        Y[i] = np.eye(4)[rng.choice(4, p=pr / pr.sum())]
        return Y
    Y, _ = matrix(rows, attr)
    vals = Y[present, 0]
    if set(np.unique(vals)) <= {0.0, 1.0}:
        q = np.quantile(z[present], 1 - vals.mean())
        out = (z > q).astype(float)
    elif attr == "A4_items":
        # keep the observed count distribution: rank-map z onto the observed values
        out = np.zeros(n); order = np.argsort(z[present]); sv = np.sort(vals)
        tmp = np.zeros(present.sum()); tmp[order] = sv; out[present] = tmp
    else:
        out = z
    o = np.full((n, 1), np.nan); o[present, 0] = out[present]
    return o


def fig_tests(rows):
    res = {"C": {}, "G": {}, "models": {}, "secondary": {}}
    for a in ATTRS:
        Y, pr = matrix(rows, a)
        E = EtaPages(rows, Y, pr)
        obs = E.observed(Y)
        null = E.perm(Y, NPERM, np.random.default_rng(6904))
        sh = shuffle30(lambda s: E.perm(Y, 1, np.random.default_rng(100 + s))[0], obs)
        res["C"][a] = {"stat_eta2": obs, "p": pval(obs, null), "null_mean": float(null.mean()),
                       "pages": len(E.pages), "figures": int(sum(len(pg["idx"]) for pg in E.pages)),
                       "icc1": icc1(rows, Y, pr) if a != "A2_headwear_type" else None,
                       "per_page": E.per_page(Y), "shuffle30": sh}
        print("C", a, round(obs, 3), res["C"][a]["p"], flush=True)
        if a == "A2_headwear_type":
            continue
        y = Y[:, 0]
        G = GTest(rows, pr)
        go, _ = G.observed(y)
        gn = G.perm(y, NPERM, np.random.default_rng(6909))
        gsh = shuffle30(lambda s: G.perm(y, 1, np.random.default_rng(200 + s))[0], go)
        res["G"][a] = {"stat_eta2_resid": go, "p": pval(go, gn), "null_mean": float(gn.mean()),
                       "pages": len(G.eta.pages), "shuffle30": gsh}
        Gi = GTest(rows, pr, interact=True)
        gio, _ = Gi.observed(y)
        res.setdefault("G_page_slopes_exploratory", {})[a] = {"stat_eta2_resid": gio, "p": pval(gio, Gi.perm(y, NPERM, np.random.default_rng(6917)))}
        res["models"][a] = model_compare(rows, y, pr, np.random.default_rng(6908))
        print("G", a, round(go, 3), res["G"][a]["p"], res["models"][a]["loo_r2"], flush=True)
        # secondary: same group beyond spatial distance (pair-level partial Spearman)
        res["secondary"].setdefault("spatial_partial", {})[a] = spatial_partial(rows, y, pr)
    return res


def rankdata(v):
    o = np.argsort(v, kind="mergesort"); r = np.empty(len(v)); r[o] = np.arange(len(v))
    # average ties
    sv = v[o]; i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and sv[j + 1] == sv[i]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2; i = j + 1
    return r


def pcor(a, b, c):
    ra, rb, rc = rankdata(a), rankdata(b), rankdata(c)
    r = np.corrcoef([ra, rb, rc])
    rab, rac, rbc = r[0, 1], r[0, 2], r[1, 2]
    return (rab - rac * rbc) / math.sqrt(max((1 - rac ** 2) * (1 - rbc ** 2), 1e-12))


def spatial_partial(rows, y, pr, B=2000):
    pairs = []
    for p in PAGES:
        idx = [i for i in range(len(rows)) if rows[i]["page"] == p and pr[i]]
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                pairs.append((idx[a], idx[b]))
    if len(pairs) < 10:
        return None
    I, J = np.array(pairs).T
    d = np.abs(y[I] - y[J])
    r = np.hypot(np.array([rows[i]["x"] for i in I]) - np.array([rows[j]["x"] for j in J]),
                 np.array([rows[i]["y"] for i in I]) - np.array([rows[j]["y"] for j in J]))
    lab = [rows[i]["g"] for i in range(len(rows))]
    s = np.array([float(lab[i] == lab[j]) for i, j in pairs])
    obs = -pcor(d, s, r)          # positive = same group -> smaller attribute distance
    rng = np.random.default_rng(6912); null = []
    for _ in range(B):
        l2 = list(lab)
        for p in PAGES:
            idx = [i for i in range(len(rows)) if rows[i]["page"] == p]
            perm = rng.permutation(idx)
            for i, k in zip(idx, perm):
                l2[i] = lab[k]
        s2 = np.array([float(l2[i] == l2[j]) for i, j in pairs])
        null.append(-pcor(d, s2, r))
    return {"partial_spearman": float(obs), "p": pval(obs, null), "pairs": len(pairs)}


def fig_controls(rows):
    out = {"coherence_planted": {}, "coherence_shuffled": {}, "model_entry": {}, "model_flow": {}, "model_height": {}}
    rng = np.random.default_rng(6910)
    for a in ATTRS:
        Y, pr = matrix(rows, a)
        det = fp = 0
        for k in range(NRUN):
            Ys = simulate_attr(rows, a, pr, rng, "entry")
            E = EtaPages(rows, Ys, pr)
            det += pval(E.observed(Ys), E.perm(Ys, NCTL, rng)) < 0.05
            lab = shuffled_labels(rows, rng)
            E2 = EtaPages(rows, Y, pr, lab)
            fp += pval(E2.observed(Y), E2.perm(Y, NCTL, rng)) < 0.05
        out["coherence_planted"][a] = det / NRUN
        out["coherence_shuffled"][a] = fp / NRUN
        print("ctl C", a, det / NRUN, fp / NRUN, flush=True)
        if a == "A2_headwear_type":
            continue
        for mode in ("entry", "flow", "height"):
            g_hit = win = gi_hit = 0
            G = GTest(rows, pr); Gi = GTest(rows, pr, interact=True)
            for k in range(NRUN):
                ys = simulate_attr(rows, a, pr, rng, mode)[:, 0]
                go, _ = G.observed(ys)
                g_hit += pval(go, G.perm(ys, NCTL, rng)) < 0.05
                gio, _ = Gi.observed(ys)
                gi_hit += pval(gio, Gi.perm(ys, NCTL, rng)) < 0.05
                err, _, _ = loo_errors(rows, ys, pr)
                r = r2_from(err)
                win += (r["group"] > r["flowheight"]) if mode == "entry" else (r["flowheight"] >= r["group"])
            out[f"model_{mode}"][a] = {"G_reject_rate": g_hit / NRUN, "G_page_slopes_exploratory_reject_rate": gi_hit / NRUN,
                                       ("group_beats_flowheight" if mode == "entry" else "flowheight_ge_group"): win / NRUN}
            print("ctl G", a, mode, out[f"model_{mode}"][a], flush=True)
    return out


def shuffled_labels(rows, rng):
    lab = [r["g"] for r in rows]
    out = list(lab)
    for p in PAGES:
        idx = [i for i, r in enumerate(rows) if r["page"] == p]
        for i, k in zip(idx, rng.permutation(idx)):
            out[i] = lab[k]
    return out


# ---------------------------------------------------------------- text tests
def cos(a, b):
    num = sum(a[k] * b.get(k, 0) for k in a)
    den = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))
    return num / den if den else 0.0


def bigrams(units):
    u = ["#"] + list(units) + ["#"]
    return {(u[i], u[i + 1]) for i in range(len(u) - 1)}


def dice(a, b):
    return 2 * len(a & b) / (len(a) + len(b)) if (a or b) else 0.0


def trigrams(words_units):
    c = Counter()
    for u in words_units:
        x = ["#"] + list(u) + ["#"]
        for i in range(len(x) - 2):
            c[tuple(x[i:i + 3])] += 1
    return c


class PairTest:
    """same-group minus different-group mean similarity over within-page unit pairs; labels permuted within page."""

    def __init__(self, units, simfn):
        # units: list of dicts {page, g, data}
        self.units = units
        self.pages = defaultdict(list)
        for k, u in enumerate(units):
            self.pages[u["page"]].append(k)
        self.S = {}
        for p, ks in self.pages.items():
            n = len(ks)
            S = np.zeros((n, n))
            for a in range(n):
                for b in range(a + 1, n):
                    S[a, b] = S[b, a] = simfn(units[ks[a]]["data"], units[ks[b]]["data"])
            self.S[p] = S

    def stat(self, labs):
        same = []; diff = []
        for p, ks in self.pages.items():
            L = [labs[k] for k in ks]
            S = self.S[p]
            s1 = [S[a, b] for a in range(len(ks)) for b in range(a + 1, len(ks)) if L[a] == L[b]]
            s2 = [S[a, b] for a in range(len(ks)) for b in range(a + 1, len(ks)) if L[a] != L[b]]
            if s1 and s2:
                same += s1; diff += s2
        if not same or not diff:
            return np.nan, 0, 0
        return float(np.mean(same) - np.mean(diff)), len(same), len(diff)

    def perm(self, B, rng, labs=None):
        labs = labs if labs is not None else [u["g"] for u in self.units]
        out = np.empty(B)
        for b in range(B):
            l2 = list(labs)
            for p, ks in self.pages.items():
                for k, j in zip(ks, rng.permutation(ks)):
                    l2[k] = labs[j]
            out[b] = self.stat(l2)[0]
        return out


def text_data():
    A = json.load(open(R69 / "assign.json"))
    return A


def para_units(A, replace=None):
    U = []
    for u in A["paragraphs"]:
        if u["group"] is None:
            continue
        w = u["words"] if replace is None else replace(u)
        U.append({"page": u["page"], "g": u["group"], "data": Counter(w), "id": u["id"], "order": u["order"]})
    return U


def label_units(A, replace=None):
    U = []
    for u in A["labels"]:
        if u["group"] is None:
            continue
        units = u["units"] if replace is None else replace(u)
        U.append({"page": u["page"], "g": u["group"], "data": set().union(*[bigrams(x) for x in units]), "id": u["id"]})
    return U


def tok(w):
    sys.path.insert(0, str(lib69.BASE / "scripts10"))
    import lib10
    return lib10.tokenize(w, "10b")


def mantel_setup(rows, A, override=None):
    """groups with >= 2 figures and >= 10 assigned word tokens."""
    gtext = defaultdict(list)
    for u in A["paragraphs"] + A["labels"]:
        if u["group"]:
            gtext[u["group"]] += u["words"]
    if override:
        gtext = override
    gsize = Counter(r["g"] for r in rows)
    Z = {}
    for a in DRAWN:
        v = np.array([r[a] for r in rows], float)
        m, s = np.nanmean(v), np.nanstd(v)
        for i, r in enumerate(rows):
            Z.setdefault(r["g"], {}).setdefault(a, []).append((v[i] - m) / s)
    G = [g for g in sorted(gtext) if gsize[g] >= 2 and len(gtext[g]) >= 10]
    prof = {g: np.array([np.nanmean(Z[g][a]) if not all(np.isnan(Z[g][a])) else np.nan for a in DRAWN]) for g in G}
    tri = {g: trigrams([tok(w) for w in gtext[g]]) for g in G}
    return G, prof, tri


def mantel(G, prof, tri, rng, B):
    n = len(G)
    fol = {p: i for i, p in enumerate(PAGES)}
    AD = np.full((n, n), np.nan); TD = np.zeros((n, n)); FD = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            a, b = prof[G[i]], prof[G[j]]
            m = ~np.isnan(a) & ~np.isnan(b)
            AD[i, j] = math.sqrt(((a[m] - b[m]) ** 2).mean()) if m.any() else np.nan
            TD[i, j] = 1 - cos(tri[G[i]], tri[G[j]])
            FD[i, j] = abs(fol[G[i].split(":")[0]] - fol[G[j].split(":")[0]])
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if FD[i, j] > 0 and not np.isnan(AD[i, j])]
    if len(pairs) < 10:
        return None
    I, J = np.array(pairs).T

    def st(perm):
        T = TD[np.ix_(perm, perm)]
        return pcor(AD[I, J], T[I, J], FD[I, J])
    obs = st(np.arange(n))
    null = np.array([st(rng.permutation(n)) for _ in range(B)])
    plain = float(np.corrcoef(rankdata(AD[I, J]), rankdata(TD[I, J]))[0, 1])
    return {"stat_partial_spearman": float(obs), "p": pval(obs, null), "plain_spearman": plain, "groups": n,
            "pairs": len(pairs), "null_mean": float(null.mean()), "null_sd": float(null.std())}


def text_tests(rows):
    A = text_data()
    res = {}
    PU = para_units(A); LU = label_units(A)
    for name, U, sim, seed in [("T1", PU, cos, 6905), ("L1", LU, dice, 6906)]:
        T = PairTest(U, sim)
        obs, ns, nd = T.stat([u["g"] for u in U])
        if np.isnan(obs):
            res[name] = {"stat": None, "note": "no page with both same- and different-group pairs", "units": len(U)}
            continue
        null = T.perm(NPERM, np.random.default_rng(seed))
        sh = shuffle30(lambda s: T.perm(1, np.random.default_rng(300 + s))[0], obs)
        res[name] = {"stat_same_minus_diff": obs, "p": pval(obs, null), "same_pairs": ns, "diff_pairs": nd,
                     "units": len(U), "null_mean": float(np.nanmean(null)), "shuffle30": sh}
        print(name, res[name], flush=True)
    # T1 secondaries: glyph trigram cosine; order-residualised
    TU = [{**u, "data": trigrams([tok(w) for w in u["data"].elements()])} for u in PU]
    T = PairTest(TU, cos)
    obs, ns, nd = T.stat([u["g"] for u in TU])
    if not np.isnan(obs):
        res["T1_trigram_secondary"] = {"stat": obs, "p": pval(obs, T.perm(2000, np.random.default_rng(6913)))}
    T = PairTest(PU, cos)
    for p, ks in T.pages.items():
        n = len(ks)
        if n < 3:
            continue
        od = np.array([[abs(PU[ks[a]]["order"] - PU[ks[b]]["order"]) for b in range(n)] for a in range(n)], float)
        iu = np.triu_indices(n, 1)
        x, yv = od[iu], T.S[p][iu]
        if x.std() > 0:
            beta = np.polyfit(x, yv, 1)
            R = np.zeros((n, n)); R[iu] = yv - np.polyval(beta, x); R = R + R.T
            T.S[p] = R
    obs, ns, nd = T.stat([u["g"] for u in PU])
    if not np.isnan(obs):
        res["T1_order_residualised_secondary"] = {"stat": obs, "p": pval(obs, T.perm(2000, np.random.default_rng(6914)))}
    # L1 secondaries: identical word, shared first/last unit
    same = defaultdict(list); diff = defaultdict(list)
    lab = [u for u in A["labels"] if u["group"]]
    for p in PAGES:
        L = [u for u in lab if u["page"] == p]
        for a in range(len(L)):
            for b in range(a + 1, len(L)):
                x, y = L[a], L[b]
                tgt = same if x["group"] == y["group"] else diff
                tgt["identical"].append(float(bool(set(x["words"]) & set(y["words"]))))
                tgt["first_or_last"].append(float(x["units"][0][0] == y["units"][0][0] or x["units"][-1][-1] == y["units"][-1][-1]))
    res["L1_secondary"] = {k: {"same": float(np.mean(same[k])) if same[k] else None,
                               "diff": float(np.mean(diff[k])) if diff[k] else None} for k in ("identical", "first_or_last")}
    G, prof, tri = mantel_setup(rows, A)
    m = mantel(G, prof, tri, np.random.default_rng(6907), NPERM)
    if m:
        rng = np.random.default_rng(6915)
        vals = [mantel(G, prof, {g: tri[h] for g, h in zip(G, rng.permutation(G))}, np.random.default_rng(1), 1)["stat_partial_spearman"] for _ in range(30)]
        m["shuffle30"] = {"mean": float(np.mean(vals)), "sd": float(np.std(vals, ddof=1)),
                          "z": float((m["stat_partial_spearman"] - np.mean(vals)) / np.std(vals, ddof=1))}
    res["M1"] = m or {"stat": None, "note": "fewer than 10 cross-page group pairs"}
    print("M1", res["M1"], flush=True)
    return res


def text_controls(rows):
    A = text_data()
    rng = np.random.default_rng(6916)
    out = {}
    # paragraphs
    PU0 = [u for u in A["paragraphs"] if u["group"]]
    LU0 = [u for u in A["labels"] if u["group"]]
    all_label_words = sorted({w for u in A["labels"] for w in u["words"]})
    for name, U0, sim, builder in [("T1", PU0, cos, para_units), ("L1", LU0, dice, label_units)]:
        if not U0:
            continue
        det = fp = 0; nrun = 0
        for k in range(NRUN):
            share = {}
            for p in PAGES:
                gs = sorted({u["group"] for u in U0 if u["page"] == p})
                if not gs:
                    continue
                pool = sorted({w for u in (A["paragraphs"] if name == "T1" else []) if u["page"] == p for w in u["words"]}) if name == "T1" else list(all_label_words)
                pool = list(rng.permutation(pool))
                for j, g in enumerate(gs):
                    share[g] = pool[j::len(gs)] or pool
            if name == "T1":
                rep = lambda u: [w if rng.random() >= 0.3 else share[u["group"]][rng.integers(len(share[u["group"]]))] for w in u["words"]]
                U = para_units(A, rep)
            else:
                def rep(u):
                    if rng.random() < 0.5:
                        w = share[u["group"]][rng.integers(len(share[u["group"]]))]
                        return [tok(w)]
                    return u["units"]
                U = label_units(A, rep)
            T = PairTest(U, sim)
            o, _, _ = T.stat([u["g"] for u in U])
            if np.isnan(o):
                continue
            nrun += 1
            det += pval(o, T.perm(NCTL // 4, rng)) < 0.05
            T0 = PairTest(builder(A), sim)
            lab = [u["g"] for u in T0.units]
            l2 = list(lab)
            for p, ks in T0.pages.items():
                for kk, j in zip(ks, rng.permutation(ks)):
                    l2[kk] = lab[j]
            o2, _, _ = T0.stat(l2)
            if not np.isnan(o2):
                fp += pval(o2, T0.perm(NCTL // 4, rng, l2)) < 0.05
        out[name] = {"planted_detection": det / max(nrun, 1), "shuffled_false_positive": fp / max(nrun, 1), "runs": nrun,
                     "null_draws_per_run": NCTL // 4}
        print("ctl", name, out[name], flush=True)
    # Mantel
    G, prof, tri = mantel_setup(rows, A)
    if len(G) >= 5:
        gtext = defaultdict(list)
        for u in A["paragraphs"] + A["labels"]:
            if u["group"]:
                gtext[u["group"]] += u["words"]
        vocab = sorted({w for u in A["paragraphs"] for w in u["words"]})
        X = np.array([np.nan_to_num(prof[g]) for g in G])
        det = fp = 0
        for k in range(NRUN):
            cl = kmeans(X, 3, rng)
            lists = [list(rng.choice(vocab, 30, replace=False)) for _ in range(3)]
            ov = {g: [w if rng.random() >= 0.3 else lists[cl[i]][rng.integers(30)] for w in gtext[g]] for i, g in enumerate(G)}
            G2, p2, t2 = mantel_setup(rows, A, ov)
            m = mantel(G2, p2, t2, rng, NCTL // 4)
            det += m["p"] < 0.05
            perm = rng.permutation(len(G))
            m0 = mantel(G, prof, {g: tri[G[perm[i]]] for i, g in enumerate(G)}, rng, NCTL // 4)
            fp += m0["p"] < 0.05
        out["M1"] = {"planted_detection": det / NRUN, "shuffled_false_positive": fp / NRUN, "runs": NRUN,
                     "null_draws_per_run": NCTL // 4}
        print("ctl M1", out["M1"], flush=True)
    return out


def kmeans(X, k, rng, it=50):
    C = X[rng.choice(len(X), k, replace=False)]
    for _ in range(it):
        lab = np.argmin(((X[:, None] - C[None]) ** 2).sum(-1), 1)
        C = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
    return lab


# ---------------------------------------------------------------- Holm, main
def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m = len(items); out = {}; run = 0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def main():
    R69.mkdir(exist_ok=True)
    rows = load()
    tests_path = R69 / ("tests_quick.json" if QUICK else "tests.json")
    ctl_path = R69 / ("controls_quick.json" if QUICK else "controls.json")
    T = json.load(open(tests_path)) if tests_path.exists() else {}
    C = json.load(open(ctl_path)) if ctl_path.exists() else {}
    if PART in ("figs", "all"):
        T["figs"] = fig_tests(rows)
        json.dump(T, open(tests_path, "w"), indent=1, default=float)
        C["figs"] = fig_controls(rows)
        json.dump(C, open(ctl_path, "w"), indent=1, default=float)
    if PART in ("text", "all"):
        T["text"] = text_tests(rows)
        json.dump(T, open(tests_path, "w"), indent=1, default=float)
        C["text"] = text_controls(rows)
        json.dump(C, open(ctl_path, "w"), indent=1, default=float)
    if "figs" in T and "text" in T:
        fam = {}
        for i, a in enumerate(ATTRS, 1):
            fam[f"C{i} {a}"] = T["figs"]["C"][a]["p"]
        for i, a in enumerate([a for a in ATTRS if a != "A2_headwear_type"], 1):
            fam[f"G{i} {a}"] = T["figs"]["G"][a]["p"]
        for k in ("T1", "L1", "M1"):
            fam[k] = T["text"][k].get("p", 1.0) if T["text"][k] else 1.0
        T["family"] = {"p": fam, "holm": holm(fam)}
        dec = {}
        for a in [a for a in ATTRS if a != "A2_headwear_type"]:
            ci = T["figs"]["models"][a]["ci95"]["group_minus_flowheight"]
            hc = T["family"]["holm"][[k for k in fam if k.startswith("C") and k.endswith(a)][0]]
            hg = T["family"]["holm"][[k for k in fam if k.startswith("G") and k.endswith(a)][0]]
            if hc < 0.05 and hg < 0.05 and ci[0] > 0:
                dec[a] = "group-as-entry"
            elif ci[1] < 0 and hg >= 0.05:
                dec[a] = "flow-sequence"
            else:
                dec[a] = "undecided"
        T["decision"] = dec
        json.dump(T, open(tests_path, "w"), indent=1, default=float)
        print(json.dumps(T["family"], indent=1)); print(dec)


if __name__ == "__main__":
    main()
