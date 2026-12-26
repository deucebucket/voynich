"""Round 66: tests F/H/P/W and controls (PREREG66 sections 3-4).  CPU only.
  python3 scripts66/664_tests.py            # tests + controls -> results66/tests.json, results66/controls.json
"""
import sys, json, pathlib, time
import numpy as np
from scipy.stats import rankdata, spearmanr
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts24"))
from lib66 import *
import paintlib24 as P

NPERM = 10000
NCTRL = 100
NNULL_CTRL = 2000
COLOUR = ("hue", "darkness", "chroma")
SIGN = dict(hue=-1, darkness=+1, chroma=-1, items=-1)        # predicted sign vs hops / height (height grows downward)


# ---------------------------------------------------------------- statistics
def _corr_rows(X, y):
    """X (B,n), y (n): Pearson of each row with y."""
    Xc = X - X.mean(1, keepdims=True); yc = y - y.mean()
    den = np.sqrt((Xc ** 2).sum(1) * (yc ** 2).sum())
    return np.where(den > 0, (Xc @ yc) / np.where(den > 0, den, 1), 0.0)


def groups(F, outcome, pred):
    """per page: (rank_pred, rank_outcome) for figures with both; pages with >= 4 and >= 2 distinct pred values."""
    out = []
    for p in PAGES:
        rows = [f for f in F if f["page"] == p and f.get(outcome) is not None and f.get(pred) is not None]
        if len(rows) < 4:
            continue
        x = np.array([f[pred] for f in rows], float); y = np.array([f[outcome] for f in rows], float)
        if len(set(x)) < 2 or len(set(y)) < 2:
            continue
        out.append((p, rankdata(x), rankdata(y)))
    return out


def stat_sp(G, rng=None, B=0):
    """pooled within-page Spearman; with B > 0 also null draws (outcome permuted within page)."""
    if not G:
        return np.nan, None
    N = sum(len(x) for _, x, _ in G)
    obs = sum(len(x) * np.corrcoef(x, y)[0, 1] for _, x, y in G) / N
    if not B:
        return obs, None
    null = np.zeros(B)
    for _, x, y in G:
        Y = np.array([rng.permutation(y) for _ in range(B)])
        null += len(x) * _corr_rows(Y, x)
    return obs, null / N


def groups_partial(F, outcome):
    out = []
    for p in PAGES:
        rows = [f for f in F if f["page"] == p and f.get(outcome) is not None and f.get("hops") is not None]
        if len(rows) < 4:
            continue
        x = rankdata([f["hops"] for f in rows]); h = rankdata([f["height"] for f in rows]); y = rankdata([f[outcome] for f in rows])
        Z = np.c_[np.ones(len(h)), h]
        proj = Z @ np.linalg.pinv(Z)
        ex = x - proj @ x
        if np.allclose(ex, 0) or len(set(y)) < 2:
            continue
        fit = proj @ y; ey = y - fit
        out.append((p, ex, ey, proj))
    return out


def stat_partial(G, rng=None, B=0):
    if not G:
        return np.nan, None
    N = sum(len(ex) for _, ex, _, _ in G)
    obs = sum(len(ex) * np.corrcoef(ex, ey)[0, 1] for _, ex, ey, _ in G) / N
    if not B:
        return obs, None
    null = np.zeros(B)
    for _, ex, ey, proj in G:
        E = np.array([rng.permutation(ey) for _ in range(B)])      # Freedman-Lane: fit + permuted residuals,
        R = E - E @ proj.T                                         # re-residualised on height (fit cancels)
        null += len(ex) * _corr_rows(R, ex)
    return obs, null / N


def groups_w(F, outcome, hwkey="headwear"):
    out = []
    for p in PAGES:
        rows = [f for f in F if f["page"] == p and f.get(outcome) is not None and f.get(hwkey) is not None]
        g = np.array([f[hwkey] for f in rows])
        if len(rows) < 4 or g.sum() == 0 or g.sum() == len(g):
            continue
        r = rankdata([f[outcome] for f in rows]) / len(rows)
        n1, n0 = g.sum(), len(g) - g.sum()
        out.append((p, g.astype(bool), r, 2 / (1 / n1 + 1 / n0)))
    return out


def stat_w(G, rng=None, B=0):
    if not G:
        return np.nan, None
    Wt = sum(w for *_, w in G)
    obs = sum(w * (r[g].mean() - r[~g].mean()) for _, g, r, w in G) / Wt
    if not B:
        return obs, None
    null = np.zeros(B)
    for _, g, r, w in G:
        Gm = np.array([rng.permutation(g) for _ in range(B)])
        n1 = g.sum()
        null += w * ((Gm * r).sum(1) / n1 - ((~Gm) * r).sum(1) / (len(g) - n1))
    return obs, null / Wt


def pval(obs, null, sign):
    if obs is None or np.isnan(obs) or null is None:
        return np.nan
    return float((1 + np.sum(sign * null >= sign * obs)) / (1 + len(null)))


TESTS = {}
for i, m in enumerate(("hue", "darkness", "chroma", "items"), 1):
    TESTS[f"F{i}"] = ("sp", m, "hops", SIGN[m])
    TESTS[f"H{i}"] = ("sp", m, "height", SIGN[m])
    TESTS[f"P{i}"] = ("partial", m, "hops", SIGN[m])
TESTS["W1"] = ("w", "hue", "headwear", +1)
TESTS["W2"] = ("w", "darkness", "headwear", -1)


def run_test(F, name, rng, B, spec=None):
    kind, m, pred, sign = spec or TESTS[name]
    if kind == "sp":
        G = groups(F, m, pred); obs, null = stat_sp(G, rng, B); npg = len(G); nf = sum(len(x) for _, x, _ in G)
    elif kind == "partial":
        G = groups_partial(F, m); obs, null = stat_partial(G, rng, B); npg = len(G); nf = sum(len(x) for _, x, _, _ in G)
    else:
        G = groups_w(F, m, pred); obs, null = stat_w(G, rng, B); npg = len(G); nf = sum(len(g) for _, g, _, _ in G)
    p = pval(obs, null, sign)
    p_opp = pval(obs, null, -sign)          # exploratory (not preregistered): one-sided p in the opposite direction
    res = dict(p_opposite_exploratory=p_opp, outcome=m, predictor=pred, kind=kind, sign=sign, stat=None if np.isnan(obs) else float(obs), p=p,
               pages=npg, figures=nf)
    if null is not None:
        res.update(null_mean=float(null.mean()), null_sd=float(null.std()),
                   z=float((obs - null.mean()) / null.std()) if null.std() > 0 else None)
    return res


def holm(ps):
    names = [k for k in ps if not np.isnan(ps[k])]
    order = sorted(names, key=lambda k: ps[k])
    m = len(order); adj = {}; run = 0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k])); adj[k] = run
    return adj


# ---------------------------------------------------------------- controls
def load_windows():
    W = {}
    for p in PAGES:
        z = np.load(VAR / "win" / f"{p}.npz")
        for k in z.files:
            W[(p, k)] = z[k]
    return W


def sim_colour(win, dh, dl, dc):
    """shortcut measurement: shift original water pixels, re-threshold with the classifier's rules."""
    cls, hue, dL, C = win
    w = (cls == P.GREEN) | (cls == P.BLUE)
    h2, L2, C2 = hue[w] - dh, dL[w] - dl, np.maximum(C[w] - dc, 0)
    cfg = P.CFG
    ink = (L2 < cfg["ink_dL"]) & ((C2 < cfg["ink_chroma_max"]) | (L2 < cfg["ink_dL_hard"]))
    keep = (C2 >= cfg["chroma_min"]) & ~ink & (h2 >= 100) & (h2 < 300)
    n = int(keep.sum())
    if n < 150:
        return dict(hue=None, darkness=None, chroma=None)
    return dict(hue=float(h2[keep].mean()), darkness=float(-L2[keep].mean()), chroma=float(C2[keep].mean()))


def zwithin(F, key):
    z = np.zeros(len(F))
    for p in PAGES:
        idx = [i for i, f in enumerate(F) if f["page"] == p and f.get(key) is not None]
        if len(idx) < 2:
            continue
        v = np.array([F[i][key] for i in idx], float)
        if v.std() > 0:
            z[idx] = (v - v.mean()) / v.std()
    return z


def z_hops_resid(F):
    z = np.zeros(len(F))
    for p in PAGES:
        idx = [i for i, f in enumerate(F) if f["page"] == p and f.get("hops") is not None]
        if len(idx) < 3:
            continue
        x = np.array([F[i]["hops"] for i in idx], float); h = np.array([F[i]["height"] for i in idx])
        Z = np.c_[np.ones(len(h)), h]
        e = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
        if e.std() > 0:
            z[idx] = (e - e.mean()) / e.std()
    return z


def within_sd(F, m):
    dev = []
    for p in PAGES:
        v = [f[m] for f in F if f["page"] == p and f.get(m) is not None]
        if len(v) >= 2:
            dev += list(np.array(v) - np.mean(v))
    return float(np.std(dev)) if dev else 0.0


def planted_colour(F, W, z, A, rng):
    e = rng.standard_normal(len(F))
    t = 0.5 * z + np.sqrt(0.75) * e
    G = []
    for i, f in enumerate(F):
        g = dict(f)
        if A is not None:
            s = sim_colour(W[(f["page"], f["figure"])], A["hue"] * t[i], A["darkness"] * t[i], A["chroma"] * t[i])
        else:
            s = sim_colour(W[(f["page"], f["figure"])], 0, 0, 0)
        g.update(s); G.append(g)
    return G


def planted_items(F, z, rng, rates, beta=0.7):
    G = []
    lg = lambda p: np.log(p / (1 - p))
    for i, f in enumerate(F):
        g = dict(f)
        ph = 1 / (1 + np.exp(-(lg(rates["ph"]) - beta * z[i])))
        po = 1 / (1 + np.exp(-(lg(rates["po"]) - beta * z[i])))
        hw = int(rng.random() < ph)
        if rng.random() < rates["flip_h"]:
            hw = 1 - hw
        oth = int(rng.binomial(3, po))
        if rng.random() < rates["flip_i"]:
            oth = max(0, oth + rng.choice([-1, 1]))
        g["headwear"] = hw; g["items"] = hw + oth
        G.append(g)
    return G


def det_rate(runs, names, rng, B=None, reverse=False):
    B = B or NNULL_CTRL
    out = {n: [] for n in names}
    for G in runs:
        for n in names:
            out[n].append(run_test(G, n, rng, B)["p_opposite_exploratory" if reverse else "p"])
    return {n: dict(rate=float(np.mean(np.array(v) < 0.05)), n=len(v)) for n, v in out.items()}


def main():
    t0 = time.time()
    F = json.load(open(R66 / "figures.json"))
    rng = np.random.default_rng(6604)
    # ---- observed
    res = {n: run_test(F, n, rng, NPERM) for n in TESTS}
    adj = holm({n: r["p"] for n, r in res.items()})
    for n in res:
        res[n]["p_holm"] = adj.get(n)
    # own-shuffle 30-seed summary
    for n in TESTS:
        vals = []
        for s in range(30):
            r2 = np.random.default_rng(7000 + s)
            G = shuffle_outcome(F, TESTS[n], r2)
            vals.append(run_test(G, n, r2, 0)["stat"])
        v = np.array([x for x in vals if x is not None])
        o = res[n]["stat"]
        res[n]["shuffle30"] = dict(mean=float(v.mean()), sd=float(v.std()),
                                   z=float((o - v.mean()) / v.std()) if o is not None and v.std() > 0 else None,
                                   ratio=float(o / v.mean()) if o is not None and v.mean() != 0 else None)
    # ---- secondary
    sec = {}
    sec["F4_items_secondary"] = run_test(F, None, rng, NPERM, ("sp", "items_secondary", "hops", -1))
    sec["H4_items_secondary"] = run_test(F, None, rng, NPERM, ("sp", "items_secondary", "height", -1))
    sec["F_blue_share"] = run_test(F, None, rng, NPERM, ("sp", "blue_share", "hops", -1))
    sec["H_blue_share"] = run_test(F, None, rng, NPERM, ("sp", "blue_share", "height", -1))
    for kind in ("scarf", "crown"):
        G = [dict(f, **{f"hw_{kind}": (None if f["tag"] is None or f["tag"].get("headwear") in (None, "unclear") or
                                      f["tag"]["headwear"] not in (kind, "none") else int(f["tag"]["headwear"] == kind))}) for f in F]
        n1 = sum(1 for g in G if g[f"hw_{kind}"] == 1)
        if n1 >= 10:
            sec[f"W1_{kind}"] = run_test(G, None, rng, NPERM, ("w", "hue", f"hw_{kind}", +1))
            sec[f"W2_{kind}"] = run_test(G, None, rng, NPERM, ("w", "darkness", f"hw_{kind}", -1))
        else:
            sec[f"W_{kind}"] = dict(skipped=f"{n1} figures < 10")
    G = [dict(f, in_water=int(f["node"] != "none")) for f in F]
    sec["items_inwater_vs_none"] = run_test(G, None, rng, NPERM, ("w", "items", "in_water", -1))
    sec["items_inwater_vs_none"]["note"] = "stat = mean rank of items in-water minus not-in-water; sign -1 = fewer items in water"
    # mixed-effects check: page intercepts, outcome ~ hops_z + height
    mix = {}
    for m in ("hue", "darkness", "chroma", "items"):
        rows = [f for f in F if f.get(m) is not None and f.get("hops") is not None]
        pg = sorted(set(f["page"] for f in rows))
        X = np.array([[1.0 if f["page"] == q else 0.0 for q in pg] + [f["hops"], f["height"]] for f in rows])
        y = np.array([f[m] for f in rows], float)
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        r = y - X @ b; dof = len(y) - X.shape[1]
        cov = np.linalg.pinv(X.T @ X) * (r @ r) / max(dof, 1)
        mix[m] = dict(n=len(y), pages=len(pg), hops_coef=float(b[-2]), hops_se=float(np.sqrt(cov[-2, -2])),
                      height_coef=float(b[-1]), height_se=float(np.sqrt(cov[-1, -1])))
    sec["fixed_page_effects_ols"] = mix
    json.dump(dict(tests=res, secondary=sec, family="F1-F4 H1-H4 P1-P4 W1-W2, Holm 0.05", nperm=NPERM, seed=6604),
              open(R66 / "tests.json", "w"), indent=1, default=float)
    print("tests done", round(time.time() - t0), "s", flush=True)
    for n, r in res.items():
        print(n, r["outcome"], r["predictor"], r["stat"], r["p"], r.get("p_holm"), r["pages"], r["figures"])
    controls(F, rng)


def shuffle_outcome(F, spec, rng):
    kind, m, pred, _ = spec
    key = pred if kind == "w" else m
    G = [dict(f) for f in F]
    for p in PAGES:
        idx = [i for i, f in enumerate(G) if f["page"] == p and f.get(key) is not None]
        vals = [G[i][key] for i in idx]
        for i, v in zip(idx, rng.permutation(np.array(vals, dtype=object))):
            G[i][key] = v
    return G


def controls(F, rng):
    t0 = time.time()
    W = load_windows()
    A = {m: within_sd(F, m) for m in COLOUR}
    zh, zy, zr = zwithin(F, "hops"), zwithin(F, "height"), z_hops_resid(F)
    ctrl = dict(amplitudes=A)
    # observed rates for item simulation
    hw = [f["headwear"] for f in F if f["headwear"] is not None]
    oth = [f["items"] - (f["headwear"] or 0) for f in F if f["items"] is not None]
    kap = json.load(open(R66 / "kappa.json")) if (R66 / "kappa.json").exists() else {}
    rates = dict(ph=min(max(np.mean(hw), 0.05), 0.95), po=min(max(np.mean(oth) / 3, 0.02), 0.95),
                 flip_h=kap.get("headwear_binary", {}).get("disagreement", 0.1),
                 flip_i=kap.get("items", {}).get("disagreement", 0.2))
    ctrl["item_rates"] = rates
    Fc, Hc, Pc = ["F1", "F2", "F3"], ["H1", "H2", "H3"], ["P1", "P2", "P3"]
    # colour: planted on hops, on height, none, height-only (for P), hops-resid (for P)
    ctrl["colour_planted_hops"] = det_rate([planted_colour(F, W, zh, A, rng) for _ in range(NCTRL)], Fc + Pc, rng)
    print("c1", round(time.time() - t0), flush=True)
    ctrl["colour_planted_height"] = det_rate([planted_colour(F, W, zy, A, rng) for _ in range(NCTRL)], Hc + Pc, rng)
    print("c2", round(time.time() - t0), flush=True)
    ctrl["colour_unplanted"] = det_rate([planted_colour(F, W, zh, None, rng) for _ in range(NCTRL)], Fc + Hc + Pc + ["W1", "W2"], rng)
    # exploratory (added after a debugging dry run showed the real data run opposite to the planted direction):
    # the same gradient planted in the OPPOSITE direction (bluer / lighter / brighter downstream), detection one-sided in that direction
    Ar = {m: -v for m, v in A.items()}
    ctrl["exploratory_colour_reverse_planted_hops"] = det_rate([planted_colour(F, W, zh, Ar, rng) for _ in range(NCTRL)], Fc + Pc, rng, reverse=True)
    ctrl["exploratory_colour_reverse_planted_height"] = det_rate([planted_colour(F, W, zy, Ar, rng) for _ in range(NCTRL)], Hc, rng, reverse=True)
    ctrl["exploratory_colour_reverse_unplanted"] = det_rate([planted_colour(F, W, zh, None, rng) for _ in range(NCTRL)], Fc + Hc + Pc, rng, reverse=True)
    ctrl["colour_planted_hops_resid"] = det_rate([planted_colour(F, W, zr, A, rng) for _ in range(NCTRL)], Pc, rng)
    print("c3", round(time.time() - t0), flush=True)
    ctrl["items_planted_hops"] = det_rate([planted_items(F, zh, rng, rates) for _ in range(200)], ["F4", "P4"], rng)
    ctrl["items_planted_height"] = det_rate([planted_items(F, zy, rng, rates) for _ in range(200)], ["H4", "P4"], rng)
    ctrl["items_planted_hops_resid"] = det_rate([planted_items(F, zr, rng, rates) for _ in range(200)], ["P4"], rng)
    ctrl["items_unplanted"] = det_rate([planted_items(F, np.zeros(len(F)), rng, rates) for _ in range(200)], ["F4", "H4", "P4"], rng)
    print("c4", round(time.time() - t0), flush=True)
    # negative: shuffled positions (hops, height pairs) within page
    runs = []
    for _ in range(NCTRL):
        G = [dict(f) for f in F]
        for p in PAGES:
            idx = [i for i, f in enumerate(G) if f["page"] == p]
            perm = rng.permutation(idx)
            for i, j in zip(idx, perm):
                G[i]["hops"], G[i]["height"] = F[j]["hops"], F[j]["height"]
        runs.append(G)
    ctrl["negative_shuffled_positions"] = det_rate(runs, list(TESTS), rng)
    print("c5", round(time.time() - t0), flush=True)
    ctrl["full_render_check"] = full_render_check(F, W, A, zh, rng)
    json.dump(ctrl, open(R66 / "controls.json", "w"), indent=1, default=float)
    print(json.dumps(ctrl, indent=1, default=float)[:4000])


def full_render_check(F, W, A, z, rng, nrun=5):
    """5 planted runs rendered at image level (RGB recoloured in windows, full classify rerun)."""
    import cv2
    out = []
    for run in range(nrun):
        e = rng.standard_normal(len(F)); t = 0.5 * z + np.sqrt(0.75) * e
        short = {m: [] for m in COLOUR}; full = {m: [] for m in COLOUR}
        for p in PAGES:
            idx = [i for i, f in enumerate(F) if f["page"] == p]
            rgb = P.load_rgb(image_for(p)).copy()
            r = P.classify(rgb)
            cls, hue, dL, C, field = r["cls"], r["hue"], r["dL"], r["C"], r["field"]
            Hh, Ww = cls.shape
            lab = r["lab"].copy()
            boxes = {}
            for i in idx:
                f = F[i]
                bw, bh = f["box"][2] - f["box"][0], f["box"][3] - f["box"][1]
                x0, y0 = int(max(0, f["box"][0] - .25 * bw) * Ww), int(max(0, f["box"][1] - .25 * bh) * Hh)
                x1, y1 = int(np.ceil(min(1, f["box"][2] + .25 * bw) * Ww)), int(np.ceil(min(1, f["box"][3] + .25 * bh) * Hh))
                boxes[i] = (x0, y0, x1, y1)
                sl = (slice(y0, y1), slice(x0, x1))
                w = (cls[sl] == P.GREEN) | (cls[sl] == P.BLUE)
                h2 = np.radians(hue[sl] - A["hue"] * t[i]); L2 = dL[sl] - A["darkness"] * t[i]; C2 = np.maximum(C[sl] - A["chroma"] * t[i], 0)
                fl = field[sl]
                new = np.stack([fl[..., 0] + L2, fl[..., 1] + C2 * np.cos(h2), fl[..., 2] + C2 * np.sin(h2)], -1)
                lab[sl][w] = new[w]
                s = sim_colour(W[(p, f["figure"])], A["hue"] * t[i], A["darkness"] * t[i], A["chroma"] * t[i])
                for m in COLOUR:
                    short[m].append(s[m])
            small = np.clip(cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_Lab2RGB) * 255, 0, 255).astype(np.uint8)
            changed = np.any(np.abs(lab - r["lab"]) > 1e-6, -1)
            up = cv2.resize(small, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_NEAREST)
            upm = cv2.resize(changed.astype(np.uint8), (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)
            rgb[upm] = up[upm]
            r2 = P.classify(rgb)
            for i in idx:
                x0, y0, x1, y1 = boxes[i]; sl = (slice(y0, y1), slice(x0, x1))
                c2 = r2["cls"][sl]; wm = (c2 == P.GREEN) | (c2 == P.BLUE)
                ok = wm.sum() >= 150
                full["hue"].append(float(r2["hue"][sl][wm].mean()) if ok else None)
                full["darkness"].append(float(-r2["dL"][sl][wm].mean()) if ok else None)
                full["chroma"].append(float(r2["C"][sl][wm].mean()) if ok else None)
        rr = {}
        for m in COLOUR:
            pr = [(a, b) for a, b in zip(short[m], full[m]) if a is not None and b is not None]
            rr[m] = dict(n=len(pr), spearman=float(spearmanr(*zip(*pr)).correlation) if len(pr) > 3 else None)
        out.append(rr)
        print("render run", run, rr, flush=True)
    return out


if __name__ == "__main__":
    main()
