#!/usr/bin/env python3
"""Round 73 shared code (prereg scripts73/PREREG73_ROOM_GRADIENT.md).

Within-page tightness thirds, the within-page trend statistic with a vectorised within-page
permutation null, the page-fixed-effect logistic odds ratio per third with a page bootstrap,
Voynich line / box loading (round 47 code reused unchanged), page capacities and the reflow
layout engine used by the controls and by the reflow simulation.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, random, pathlib, importlib.util, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for d in ("scripts37", "scripts47", "scripts51", "scripts53"):
    sys.path.insert(0, str(BASE / d))
import common47 as C47  # noqa: E402
import common51 as K  # noqa: E402

L = C47.L
RES = BASE / "results73"
RES.mkdir(exist_ok=True)
_spec = importlib.util.spec_from_file_location("le47", BASE / "scripts47" / "471_lineend.py")
LE47 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LE47)
G_UNITS = ("m", "g")
_CACHE = {}


def jdump(obj, path):
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=conv)


# ------------------------------------------------------------------ statistics
def thirds(tight, pages, order=None):
    """Tightness thirds within page by rank (0 = most room, 2 = least). Pages with < 3 lines -> -1."""
    tight = np.asarray(tight, float)
    pages = np.asarray(pages)
    order = np.arange(len(tight)) if order is None else np.asarray(order)
    t = np.full(len(tight), -1, int)
    bypg = collections.defaultdict(list)
    for i, p in enumerate(pages):
        bypg[p].append(i)
    for p, idx in bypg.items():
        idx = np.array(idx)
        n = len(idx)
        if n < 3:
            continue
        o = np.lexsort((order[idx], tight[idx]))
        rank = np.empty(n, int)
        rank[o] = np.arange(n)
        t[idx] = (3 * rank) // n
    return t


class PermNull:
    """Within-page permutation orders, built once for a fixed set of lines (pages, thirds)."""

    def __init__(self, t, pages, n_perm, seed):
        t = np.asarray(t, float)
        pages = np.asarray(pages)
        _, pid = np.unique(pages, return_inverse=True)
        self.pid = pid
        self.srt = np.argsort(pid, kind="stable")
        tc = t - (np.bincount(pid, t) / np.bincount(pid))[pid]
        self.tc = tc
        self.tcs = tc[self.srt]
        rng = np.random.default_rng(seed)
        self.orders = []
        left = n_perm
        while left > 0:
            b = min(500, left)
            keys = pid[None, :] + rng.random((b, len(pid)))
            self.orders.append(np.argsort(keys, axis=1).astype(np.int32))
            left -= b
        self.n_perm = n_perm

    def test(self, y):
        y = np.asarray(y, float)
        obs = float(np.dot(y, self.tc))
        null = np.concatenate([(y[o] * self.tcs[None, :]).sum(1) for o in self.orders])
        mu, sd = float(null.mean()), float(null.std(ddof=1))
        z = (obs - mu) / sd if sd > 0 else float("nan")
        p1 = float((np.sum(null >= obs - 1e-12) + 1) / (len(null) + 1))
        return dict(T=obs, null_mean=mu, null_sd=sd, z=float(z), ratio_obs_over_sd=float(obs / sd) if sd > 0 else None,
                    p_one=p1, n_perm=len(null))


def fe_logit(y, t, pages, iters=100):
    """Odds ratio per third, logistic with page fixed effects (pages with constant y drop out)."""
    y = np.asarray(y, float)
    t = np.asarray(t, float)
    _, pid = np.unique(np.asarray(pages), return_inverse=True)
    n = np.bincount(pid)
    s = np.bincount(pid, y)
    keep_pg = (s > 0) & (s < n)
    keep = keep_pg[pid]
    if keep.sum() < 10 or np.ptp(t[keep]) == 0:
        return float("nan")
    y, t = y[keep], t[keep]
    _, pid = np.unique(pid[keep], return_inverse=True)
    m = (np.bincount(pid, y) / np.bincount(pid)).clip(0.02, 0.98)
    a = np.log(m / (1 - m))
    b = 0.0
    for _ in range(iters):
        for _k in range(3):
            eta = a[pid] + b * t
            p = 1 / (1 + np.exp(-eta))
            w = p * (1 - p)
            a = a + np.bincount(pid, y - p) / np.maximum(np.bincount(pid, w), 1e-9)
        eta = a[pid] + b * t
        p = 1 / (1 + np.exp(-eta))
        w = p * (1 - p)
        g = np.sum((y - p) * t)
        sw = np.bincount(pid, w)
        swt = np.bincount(pid, w * t)
        h = np.sum(w * t * t) - np.sum(swt ** 2 / np.maximum(sw, 1e-9))
        if h <= 1e-9:
            break
        step = g / h
        b += step
        if abs(step) < 1e-8:
            break
    return float(math.exp(b)) if abs(b) < 30 else float("nan")


def page_boot(pages, fn, n_boot, seed):
    """fn(idx, newpages) on page-bootstrap resamples; duplicated pages get distinct ids."""
    pages = np.asarray(pages)
    up = np.unique(pages)
    bypg = {p: np.where(pages == p)[0] for p in up}
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_boot):
        pick = rng.choice(len(up), len(up), replace=True)
        idx = np.concatenate([bypg[up[j]] for j in pick])
        newp = np.concatenate([np.full(len(bypg[up[j]]), k) for k, j in enumerate(pick)])
        out.append(fn(idx, newp))
    return np.array(out, float)


def gradient(tight, y, pages, n_perm, seed, n_boot=0, order=None):
    """Full gradient test on one set of lines."""
    t = thirds(tight, pages, order)
    keep = t >= 0
    tk, yk, pk = t[keep], np.asarray(y, float)[keep], np.asarray(pages)[keep]
    pn = PermNull(tk, pk, n_perm, seed)
    res = pn.test(yk)
    res["OR_per_third"] = fe_logit(yk, tk, pk)
    res["P_by_third"] = [float(yk[tk == k].mean()) if (tk == k).any() else float("nan") for k in range(3)]
    res["monotone"] = bool(res["P_by_third"][0] < res["P_by_third"][1] < res["P_by_third"][2])
    res["n_lines"] = int(keep.sum())
    res["n_pages"] = int(len(np.unique(pk)))
    res["share"] = float(yk.mean())
    if n_boot:
        bo = page_boot(pk, lambda idx, npg: fe_logit(yk[idx], tk[idx], npg), n_boot, seed + 1)
        bo = bo[~np.isnan(bo)]
        res["OR_ci95"] = [float(np.percentile(bo, 2.5)), float(np.percentile(bo, 97.5))]
        res["OR_boot_sd"] = float(np.std(bo, ddof=1))
        pb = page_boot(pk, lambda idx, npg: [yk[idx][tk[idx] == k].mean() for k in range(3)], n_boot, seed + 2)
        res["P_by_third_ci95"] = [[float(np.nanpercentile(pb[:, k], 2.5)), float(np.nanpercentile(pb[:, k], 97.5))]
                                  for k in range(3)]
    return res, (tk, yk, pk)


def holm(pvals):
    keys = list(pvals)
    ps = np.array([pvals[k] for k in keys])
    o = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i])
        adj[i] = min(1.0, run)
    return {k: float(a) for k, a in zip(keys, adj)}


# ------------------------------------------------------------------ Voynich data
def voynich():
    if "voy" not in _CACHE:
        voy = K.voynich()
        rows = C47.line_table(voy)
        _CACHE["voy"] = (voy, rows)
    return _CACHE["voy"]


def image_recs():
    """Round 47 A1 boxed eligible lines (indent <= 3), unchanged; plus all recs."""
    if "img" not in _CACHE:
        voy, rows = voynich()
        allrecs = LE47.image_lines(voy, rows)
        _CACHE["img"] = ([x for x in allrecs if x["indent"] <= 3.0], allrecs)
    return _CACHE["img"]


def page_structure():
    """Per page (corpus order): paragraphs as lists of lines; each line a list of token indices
    (paragraph text only); capacities in Voynich units (boxes on boxed pages, P90 otherwise)."""
    if "pstruct" in _CACHE:
        return _CACHE["pstruct"]
    voy, rows = voynich()
    man = json.load(open(BASE / "results22/work/voynich_manifest.json"))
    _, allrecs = image_recs()
    wpage = collections.defaultdict(list)
    for x in allrecs:
        wpage[x["pg"]].append(x["w"])
    boxcaps = {}
    for pg in man["pages"]:
        if pg["id"] not in wpage or len(pg["lines"]) < 3:
            continue
        E = float(np.percentile([ln["x1"] for ln in pg["lines"]], 90))
        w = float(np.median(wpage[pg["id"]]))
        boxcaps[pg["id"]] = [max(5.0, (E - ln["x0"]) / w) for ln in pg["lines"]]
    pages = collections.OrderedDict()
    for r in rows:
        t0 = voy[r["idx"][0]]
        if t0.get("lt", "paragraph") != "paragraph":
            continue
        pg = pages.setdefault(r["pg"], collections.OrderedDict())
        pg.setdefault(t0.get("par"), []).append(r["idx"])
    out = []
    for p, pars in pages.items():
        el = [r["tot_raw"] for r in rows if r["pg"] == p and r["eligible"]]
        if not el:
            el = [r["tot_raw"] for r in rows if r["pg"] == p]
        p90 = float(np.percentile(el, 90))
        nl = sum(len(v) for v in pars.values())
        caps = boxcaps.get(p)
        out.append(dict(pg=p, pars=list(pars.values()), n_lines=nl, boxed=caps is not None,
                        caps=caps if caps is not None else [p90], p90=p90))
    _CACHE["pstruct"] = out
    return out


def cap_at(page, k):
    c = page["caps"]
    return c[k] if k < len(c) else c[-1]


# ------------------------------------------------------------------ layout engine
def wrap(words, page, k0, rng, abbr=None, p_abbr=0.0, kappa=1.0, jitter=1.0):
    """Lay `words` (list of (units, meta)) on page capacities starting at capacity index k0.
    abbr: None | "latin" | "voynich". Returns (lines, k_next); line = dict(words, cap_nom, abbr_last)."""
    lines = []
    k = k0
    cur, used = [], 0
    cap_nom = cap_at(page, k) * kappa
    cap = cap_nom + rng.normal(0, jitter)
    i = 0
    abbr_flag = False
    while i < len(words):
        u, meta = words[i]
        if not cur:
            cur, used = [(u, meta)], len(u)
            i += 1
            continue
        r = cap - used - 1
        if len(u) <= r:
            cur.append((u, meta))
            used += len(u) + 1
            i += 1
            continue
        done = False
        if abbr == "latin" and len(u) >= 4 and r >= 3 and rng.random() < p_abbr:
            kk = int(min(len(u) - 1, math.floor(r) - 1))
            if kk >= 2:
                cur.append((list(u[:kk]) + ["~"], meta))
                used += kk + 2
                i += 1
                done = True
        elif abbr == "voynich" and len(u) >= 2 and r >= 2:
            kk = int(min(len(u) - 1, math.floor(r) - 1))
            if kk >= max(1, len(u) - 3) and rng.random() < p_abbr:
                cur.append((list(u[:kk]) + ["m"], meta))
                used += kk + 2
                i += 1
                done = True
        lines.append(dict(words=cur, cap_nom=cap_nom, abbr_last=done))
        k += 1
        cap_nom = cap_at(page, k) * kappa
        cap = cap_nom + rng.normal(0, jitter)
        cur, used = [], 0
    if cur:
        lines.append(dict(words=cur, cap_nom=cap_nom, abbr_last=False))
        k += 1
    return lines, k


def measure_layout(page_lines, cls_fn):
    """page_lines: list of (pg, lines-of-paragraph list). Returns per eligible line records:
    pg, pre, gap, y (cls_fn(last units, line)), meta of the last word, used."""
    recs = []
    for pg, pars in page_lines:
        prow = []
        for lines in pars:
            for j, ln in enumerate(lines):
                ws = ln["words"]
                lens = [len(u) for u, _ in ws]
                n = len(ws)
                tot = sum(lens) + n - 1
                el = n >= 3 and j != len(lines) - 1
                prow.append(dict(pg=pg, el=el, tot=tot, pre_raw=sum(lens[:-1]) + n - 1, gap=ln["cap_nom"] - tot,
                                 last=ws[-1][0], meta=ws[-1][1], ln=ln, order=len(recs) + len(prow)))
        el = [r["tot"] for r in prow if r["el"]]
        if not el:
            continue
        med = float(np.median(el))
        for r in prow:
            if r["el"]:
                r["pre"] = r["pre_raw"] / med
                r["y"] = cls_fn(r["last"], r["ln"])
                recs.append(r)
    return recs
