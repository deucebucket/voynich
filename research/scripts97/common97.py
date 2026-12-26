#!/usr/bin/env python3
"""Round 97 shared code (prereg scripts97/PREREG97_CLOSURE_DISTANCE.md, issues #370 #325).

Is the closure at line breaks (K42 / C1) and at drawing gaps (round 86 / C1b) a distance effect?

Data: round 81 junction records (scripts81/811_ink_gaps.py; 90 image pages, aligner trained with
spaces removed).  In-line junctions carry an ink gap g in median piece widths of the line.  This
module adds line-break junctions on the same pages (round 51 breaks: consecutive lines of one
paragraph), with the geometry of the last aligned glyph of the line and the first aligned glyph
of the next line.

Contents
  build()            -> dict(recs=[...], meta) ; record types 'S' (certain space), 'U', 'D' (drawing gap), 'B' (break)
  adjust()           page + left-glyph + right-glyph additive model of the in-line S gap (kerning control)
  Sets / excess      G (and P) excess over a within-group permutation null, page bootstrap
  fit_m1()           decay curve y = c + a exp(-x / lam) on bin points (lam grid, linear a, c)
  analyse()          the full preregistered analysis of one record set (Voynich or control)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, random, pathlib, collections, importlib.util
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts10", "scripts51", "scripts78"):
    sys.path.insert(0, str(BASE / sub))
import lib10 as L          # noqa: E402
import common51 as K       # noqa: E402

RES = BASE / "results97"
RES.mkdir(exist_ok=True)
CACHE = pathlib.Path(os.environ.get("R97_CACHE", str(RES / "_cache97.json")))   # own derived data, JSON
SEED = 970
N_BINS = 5
LAM_GRID = np.exp(np.linspace(np.log(0.10), np.log(1.0), 50))   # decay length bounded to the in-line range
EDGE_RIGHT = ("y", "s", "d", "t")     # round 86 undecorated filter (next word starts with)
EDGE_LEFT = ("m", "g")                # previous word ends with


def _load81():
    spec = importlib.util.spec_from_file_location("r81", BASE / "scripts81" / "811_ink_gaps.py")
    R = importlib.util.module_from_spec(spec)
    sys.modules["r81"] = R
    spec.loader.exec_module(R)
    return R


# ------------------------------------------------------------------ data
def build(force=False):
    if CACHE.exists() and not force:
        out = json.loads(CACHE.read_text())
        for r in out["recs"]:
            r["key"] = tuple(r["key"])
            if "keyprev" in r:
                r["keyprev"] = tuple(r["keyprev"])
        for l in out["lines"]:
            l["key"] = tuple(l["key"])
        if out["recs"] and "dt" not in out["recs"][0]:
            text_gaps(out["recs"])
            CACHE.write_text(json.dumps(out))
        return out
    R = _load81()
    lines, st = R.voynich_lines()
    m = R.train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in lines])
    labels, _ = m.class_labels()
    byk = {l["key"]: l for l in lines}
    recs = []
    for ln in lines:
        # round 81 build_junctions logic, plus the full span between the two owners' facing edges
        a = [c for c, _ in ln["pieces"]]
        u, jl = ln["units"], ln["jlab"]
        if not a or len(u) < 2:
            continue
        ops = m.align(a, u)
        own = R.owners(ops, len(u))
        opi = R.op_index(ops, len(u))
        boxes = [bx for _, bx in ln["pieces"]]
        medw = float(np.median([bx[2] - bx[0] for bx in boxes]))
        gaps = [boxes[i + 1][0] - boxes[i][2] for i in range(len(boxes) - 1)]
        for j in range(len(u) - 1):
            lab = jl[j]
            if lab not in ("S", "U", "D") or own[j] is None or own[j + 1] is None:
                continue
            le, ri = own[j][1], own[j + 1][0]
            joined = ri <= le
            g81 = R.JOINED if joined else float(max(gaps[le:ri])) / medw
            span = R.JOINED if joined else (boxes[ri][0] - boxes[le][2]) / medw
            o1, o2 = opi[j], opi[j + 1]
            anch = False
            if o1[1] == 1 and o1[2] == 1 and o2[1] == 1 and o2[2] == 1:
                l1, l2_ = labels.get(o1[3][0]), labels.get(o2[3][0])
                anch = bool(l1 and l2_ and l1[0] == (u[j],) and l2_[0] == (u[j + 1],))
            l2 = u[j - 1] if j >= 1 and jl[j - 1] == "N" else "_"
            r2 = u[j + 2] if j + 2 < len(u) and jl[j + 1] == "N" else "_"
            recs.append(dict(type=lab, page=ln["key"][0], key=ln["key"], j=j, left=u[j], right=u[j + 1],
                             left2=l2, right2=r2, d=float(span), g81=float(g81), n_between=int(max(0, ri - le - 1)),
                             wi=int(sum(x != "N" for x in jl[:j])), medw=medw,
                             box_l=list(boxes[le]), box_r=list(boxes[ri]),
                             own_l=list(own[j]), own_r=list(own[j + 1]),
                             between=[list(boxes[k]) for k in range(own[j][0], own[j + 1][1] + 1)],
                             joined=bool(joined), anch=anch, hd=ln["meta"]["hd"], cu=ln["meta"]["cu"], se=ln["meta"]["se"]))
    # ---- line breaks on the same pages
    tokens = L.load_corpus("voynich_running", version="10b")
    pairs = [(tokens[a]["ln"], tokens[b]["ln"]) for a, b in K.breaks(tokens)]
    lid2key = {l["key"][1]: l["key"] for l in lines}
    stats = collections.Counter()
    for la, lb in pairs:
        ka, kb = lid2key.get(la), lid2key.get(lb)
        if ka is None or kb is None:
            stats["break_line_not_imaged"] += 1
            continue
        A, B = byk[ka], byk[kb]
        if ka[0] != kb[0]:
            stats["break_page_mismatch"] += 1
            continue
        own = {}
        anch = True
        for tag, ln, pos in (("a", A, -1), ("b", B, 0)):
            a = [c for c, _ in ln["pieces"]]
            b = ln["units"]
            if not a or not b:
                own[tag] = None
                continue
            ops = m.align(a, b)
            o = R.owners(ops, len(b))
            oi = R.op_index(ops, len(b))
            jj = len(b) - 1 if pos == -1 else 0
            own[tag] = o[jj]
            if o[jj] is not None:
                op = oi[jj]
                lab = labels.get(op[3][0]) if op[1] == 1 and op[2] == 1 else None
                anch = anch and bool(lab and lab[0] == (b[jj],))
        if own["a"] is None or own["b"] is None:
            stats["break_unmeasured"] += 1
            continue
        ba = A["pieces"][own["a"][1]][1]
        bb = B["pieces"][own["b"][0]][1]
        wa = float(np.median([bx[2] - bx[0] for _, bx in A["pieces"]]))
        wb = float(np.median([bx[2] - bx[0] for _, bx in B["pieces"]]))
        medw = (wa + wb) / 2
        # facing-edge separation (boxes x0, y0, x1, y1): horizontal from next line's first glyph right edge
        # to previous line's last glyph left edge, vertical from previous glyph bottom to next glyph top
        dx = max(0.0, ba[0] - bb[2])
        dy = max(0.0, bb[1] - ba[3])
        dv = abs(((bb[1] + bb[3]) / 2) - ((ba[1] + ba[3]) / 2))     # centre-to-centre vertical (line pitch)
        ua, ub = A["units"], B["units"]
        ja = A["jlab"]
        jb = B["jlab"]
        l2 = ua[-2] if len(ua) >= 2 and ja[-1] == "N" else "_"
        r2 = ub[1] if len(ub) >= 2 and jb[0] == "N" else "_"
        recs.append(dict(type="B", page=ka[0], key=kb, keyprev=ka, j=-1, box_l=list(ba), box_r=list(bb), medw=medw, left=ua[-1], right=ub[0], left2=l2, right2=r2,
                         d=math.hypot(dx, dy) / medw, d_pitch=dv / medw, d_sweep=(ba[2] - bb[0]) / medw,
                         joined=False, anch=anch, hd=B["meta"]["hd"], cu=B["meta"]["cu"], se=B["meta"]["se"]))
        stats["breaks_measured"] += 1
    line_table = [dict(key=l["key"], nwords=1 + sum(x != "N" for x in l["jlab"])) for l in lines]
    out = dict(recs=recs, lines=line_table, stats=dict(stats), build81=st, n_lines=len(lines))
    text_gaps(recs)
    CACHE.write_text(json.dumps(out))
    return out


def prepare(recs, measure="text", drop_types=("U",)):
    """Primary distance x per record (in median piece widths of the line):
       measure 'text': S/U -> dt (text-free run around the junction; dt == 0 i.e. touching ink -> dropped),
                       D -> dtD (drawing-anchored text-free run; missing -> dropped), B -> facing-edge distance d.
       measure 'span': S/U/D -> round-81 owner span d (non-joined), B -> d.
    Returns new list (copies) of usable records with r['x'] set."""
    out = []
    for r in recs:
        if r["type"] in drop_types:
            continue
        q = dict(r)
        if r["type"] == "B":
            q["x"] = r["d"]
        elif measure == "span":
            if r["joined"]:
                continue
            q["x"] = r["d"]
        elif r["type"] == "D":
            if r.get("dtD") is None or r["joined"]:
                continue
            q["x"] = r["dtD"]
        else:
            if r["joined"] or not r.get("dt"):
                continue
            q["x"] = r["dt"]
        q["joined"] = False
        out.append(q)
    return out


def adjust(recs, fit_on=lambda r: r["type"] == "S", iters=30):
    """Additive model g = mu + page + left + right fitted on in-line S gaps (backfitting, means).
    Adds r['xa'] = x - (page + left + right effects) for every record (effects of unseen levels = 0)."""
    fit = [r for r in recs if fit_on(r)]
    g = np.array([r["x"] for r in fit])
    mu = float(g.mean())
    eff = {k: collections.defaultdict(float) for k in ("page", "left", "right")}
    for _ in range(iters):
        for k in ("page", "left", "right"):
            acc = collections.defaultdict(list)
            for r, gi in zip(fit, g):
                pred = mu + sum(eff[o][r[o]] for o in eff if o != k)
                acc[r[k]].append(gi - pred)
            eff[k] = collections.defaultdict(float, {lv: float(np.mean(v)) for lv, v in acc.items()})
    for r in recs:
        r["xa"] = r["x"] - sum(eff[o].get(r[o], 0.0) for o in eff)
    return {k: dict(v) for k, v in eff.items()}, mu


# ------------------------------------------------------------------ MI machinery
def mi_int(x, y, nx, ny):
    c = np.bincount(x * ny + y, minlength=nx * ny).astype(float)
    n = c.sum()
    if n == 0:
        return 0.0
    c = c.reshape(nx, ny) / n
    px = c.sum(1, keepdims=True)
    py = c.sum(0, keepdims=True)
    nz = c > 0
    return float((c[nz] * np.log2(c[nz] / (px @ py)[nz])).sum())


class Codes:
    def __init__(self, recs):
        self.recs = recs
        def enc(vals):
            d = {}
            return np.array([d.setdefault(v, len(d)) for v in vals], dtype=np.int64), max(1, len(d))
        self.x, self.nx = enc([r["left"] for r in recs])
        self.y, self.ny = enc([r["right"] for r in recs])
        self.x2, self.nx2 = enc([r["left2"] for r in recs])
        self.y2, self.ny2 = enc([r["right2"] for r in recs])

    def stat(self, idx, yidx, which="G"):
        if which == "G":
            return mi_int(self.x[idx], self.y[yidx], self.nx, self.ny)
        return mi_int(self.x2[idx], self.y2[yidx], self.nx2, self.ny2)


def perm_within(groups, rng):
    """groups: int array; returns a permutation of positions that only moves items within a group."""
    order = np.lexsort((rng.random(len(groups)), groups))
    srt = np.argsort(groups, kind="stable")
    out = np.empty(len(groups), dtype=np.int64)
    out[srt] = order
    return out


def excess(C, idx, groups, n_perm, rng, which="G"):
    """obs, null mean, null sd for the records idx; partners permuted within groups (same length as idx)."""
    idx = np.asarray(idx, dtype=np.int64)
    if len(idx) < 30:
        return dict(n=int(len(idx)))
    obs = C.stat(idx, idx, which)
    null = np.array([C.stat(idx, idx[perm_within(groups, rng)], which) for _ in range(n_perm)])
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return dict(n=int(len(idx)), obs=obs, null_mean=mu, null_sd=sd, excess=obs - mu,
                z=(obs - mu) / sd if sd > 0 else float("nan"), ratio=obs / mu if mu else float("nan"),
                p=float((1 + np.sum(null >= obs - 1e-12)) / (n_perm + 1)))


# ------------------------------------------------------------------ decay curve
def fit_m1(x, y):
    """y = c + a exp(-x / lam), a >= 0 (monotone non-increasing), c free; lam on a bounded log grid,
    (a, c) by least squares.  Returns (a, c, lam)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    best = None
    for lam in LAM_GRID:
        X = np.column_stack([np.exp(-x / lam), np.ones_like(x)])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        if coef[0] < 0:
            coef = np.array([0.0, y.mean()])
        sse = float(((X @ coef - y) ** 2).sum())
        if best is None or sse < best[0]:
            best = (sse, float(coef[0]), float(coef[1]), float(lam))
    return best[1], best[2], best[3]


def m1(x, a, c, lam):
    return c + a * np.exp(-np.asarray(x, float) / lam)


def fit_lin(x, y):
    b, a = np.polyfit(np.asarray(x, float), np.asarray(y, float), 1)
    return float(a), float(b)


# ------------------------------------------------------------------ analysis
def bin_edges(v, k=N_BINS):
    return np.quantile(v, np.linspace(0, 1, k + 1)[1:-1])


def holm(ps):
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, run, out = len(items), 0.0, {}
    for r, (k, p) in enumerate(items):
        run = max(run, min(1.0, p * (m - r)))
        out[k] = run
    return out


def match_targets(recs, tgt_idx, pool_idx, seed, key="xa"):
    """One in-line S reference per target junction: same page, nearest adjusted gap, without replacement;
    fallback same section x Currier cell."""
    rng = random.Random(seed)
    byp, byc = collections.defaultdict(list), collections.defaultdict(list)
    for i in pool_idx:
        r = recs[i]
        byp[r["page"]].append(i)
        byc[(r["se"], r["cu"])].append(i)
    used, out = set(), []
    order = list(tgt_idx)
    rng.shuffle(order)
    pick_of = {}
    for t in order:
        r = recs[t]
        pick = None
        for cand in (byp.get(r["page"], []), byc.get((r["se"], r["cu"]), [])):
            free = [c for c in cand if c not in used]
            if free:
                pick = min(free, key=lambda c: (abs(recs[c][key] - r[key]), rng.random()))
                break
        if pick is not None:
            used.add(pick)
        pick_of[t] = pick
    return [pick_of[t] for t in tgt_idx]


def analyse(recs, *, n_perm=1000, n_boot=1000, n_boot_perm=20, n_point_perm=200, seed=SEED, group_of=None,
            xkey="xa", do_boot=True, which=("G", "P")):
    """recs: records with 'da' set.  Curve on in-line S (non-joined); targets D and B.
    group_of: page -> null group (bifolium); default page."""
    rng = np.random.default_rng(seed)
    C = Codes(recs)
    grp_name = [group_of[r["page"]] if group_of else r["page"] for r in recs]
    gcode = {g: i for i, g in enumerate(sorted(set(grp_name)))}
    G = np.array([gcode[g] for g in grp_name], dtype=np.int64)
    pages = sorted({r["page"] for r in recs})
    pidx = {p: i for i, p in enumerate(pages)}
    P = np.array([pidx[r["page"]] for r in recs], dtype=np.int64)
    S = np.array([i for i, r in enumerate(recs) if r["type"] == "S" and not r["joined"]], dtype=np.int64)
    D = np.array([i for i, r in enumerate(recs) if r["type"] == "D" and not r["joined"]], dtype=np.int64)
    B = np.array([i for i, r in enumerate(recs) if r["type"] == "B"], dtype=np.int64)
    xs = np.array([recs[i][xkey] for i in S])
    edges = bin_edges(xs)
    binof = np.searchsorted(edges, xs, side="right")
    bins = [S[binof == b] for b in range(N_BINS)]
    xt = {"D": np.array([recs[i][xkey] for i in D]), "B": np.array([recs[i][xkey] for i in B])}
    match = match_targets(recs, list(D), list(S), seed + 1, key=xkey) if len(D) else []
    Dm = np.array([d for d, m_ in zip(D, match) if m_ is not None], dtype=np.int64)
    Mm = np.array([m_ for m_ in match if m_ is not None], dtype=np.int64)
    widest = bins[-1]
    out = dict(n=dict(S=int(len(S)), D=int(len(D)), B=int(len(B)), D_matched=int(len(Dm))),
               edges=[float(e) for e in edges])
    sets = {f"bin{b + 1}": bins[b] for b in range(N_BINS)}
    sets.update(D=D, B=B, D_matched_pairs=Dm, M_inline_matched=Mm, S_all=S)
    full = {}
    for w in which:
        full[w] = {k: excess(C, v, G[v], n_perm, rng, w) for k, v in sets.items()}
    out["full"] = full
    out["x"] = dict(bins=[float(np.mean([recs[i][xkey] for i in b])) for b in bins],
                    bins_raw_median=[float(np.median([recs[i]["x"] for i in b])) for b in bins],
                    D_mean=float(xt["D"].mean()) if len(D) else None, D_median=float(np.median(xt["D"])) if len(D) else None,
                    D_quantiles=[float(q) for q in np.quantile(xt["D"], [0.1, 0.25, 0.5, 0.75, 0.9])] if len(D) else None,
                    B_median=float(np.median(xt["B"])) if len(B) else None,
                    B_pitch_median=float(np.median([recs[i]["d_pitch"] for i in B])) if len(B) else None,
                    M_mean=float(np.mean([recs[i][xkey] for i in Mm])) if len(Mm) else None)
    yb = [full["G"][f"bin{b + 1}"]["excess"] for b in range(N_BINS)]
    a, c, lam = fit_m1(out["x"]["bins"], yb)
    la, lb = fit_lin(out["x"]["bins"], yb)
    out["curve"] = dict(m1=dict(a=a, c=c, lam=lam), lin=dict(a=la, b=lb))
    pred = {}
    for t in ("D", "B"):
        if len(xt[t]):
            pred[t] = dict(m1=float(np.mean(m1(xt[t], a, c, lam))),
                           lin=float(np.mean(np.maximum(0.0, la + lb * xt[t]))),
                           flat_last=float(yb[-1]),
                           obs=full["G"][t].get("excess"))
            if t == "B":
                pitch = np.array([recs[i]["d_pitch"] for i in B])
                pred[t]["m1_pitch"] = float(np.mean(m1(pitch, a, c, lam)))
    out["pred"] = pred
    if not do_boot:
        return out
    # ---- page half-sampling (delete-half jackknife): plug-in MI cannot be bootstrapped with duplicated
    # pages (duplicates inflate the observed MI against a within-copy null), so each replicate draws half of
    # the pages without replacement; sd = sd(half) / sqrt(2); point estimate = full-data value.
    page_members = collections.defaultdict(list)
    for i in range(len(recs)):
        page_members[P[i]].append(i)
    pm = {k: np.array(v, dtype=np.int64) for k, v in page_members.items()}
    brng = np.random.default_rng(seed + 7)
    bin_full = np.full(len(recs), -1); bin_full[S] = binof
    inS = np.zeros(len(recs), bool); inS[S] = True
    inD = np.zeros(len(recs), bool); inD[D] = True
    inB = np.zeros(len(recs), bool); inB[B] = True
    mpair = {int(d): int(m_) for d, m_ in zip(Dm, Mm)}
    xall = np.array([r[xkey] for r in recs])
    pitch_all = np.array([r.get("d_pitch", np.nan) for r in recs])

    def quantities(pk, nperm):
        idx = np.concatenate([pm[p] for p in pk])
        grp = P[idx]
        q = {}

        def ex(mask):
            ii, gg = idx[mask], grp[mask]
            if len(ii) < 30:
                return np.nan
            return C.stat(ii, ii) - np.mean([C.stat(ii, ii[perm_within(gg, brng)]) for _ in range(nperm)])
        yb = [ex(bin_full[idx] == k) for k in range(N_BINS)]
        xb = [float(xall[idx][bin_full[idx] == k].mean()) for k in range(N_BINS)]
        for k in range(N_BINS):
            q[f"E{k + 1}"] = yb[k]
        far = 0.5 * (yb[-1] + yb[-2])          # F: mean of the two widest in-line bins
        q["far"] = far
        q["trend"] = yb[0] - far
        q["upper_slope"] = yb[1] - far
        q["S_all"] = ex(inS[idx])
        fit_ok = np.all(np.isfinite(yb))
        if fit_ok:
            a_, c_, l_ = fit_m1(xb, yb)
            q["c"] = c_
        for t, msk in (("D", inD), ("B", inB)):
            sel = msk[idx]
            if sel.sum() < 30:
                continue
            e = ex(sel)
            q[f"{t}_obs"] = e
            if fit_ok:
                p1 = float(np.mean(m1(xall[idx][sel], a_, c_, l_)))
                q[f"{t}_pred_m1"] = p1
                q[f"{t}_delta_m1"] = e - p1
                if t == "B":
                    q["B_delta_m1_pitch"] = e - float(np.mean(m1(pitch_all[idx][sel], a_, c_, l_)))
            q[f"{t}_minus_far"] = e - far
        dsel = [int(i) for i in idx if int(i) in mpair]
        if len(dsel) >= 30:
            dsel = np.array(dsel)
            msel = np.array([mpair[int(i)] for i in dsel])
            g_ = P[dsel]
            eD = C.stat(dsel, dsel) - np.mean([C.stat(dsel, dsel[perm_within(g_, brng)]) for _ in range(nperm)])
            eM = C.stat(msel, msel) - np.mean([C.stat(msel, msel[perm_within(g_, brng)]) for _ in range(nperm)])
            q["D_matched_obs"] = eD
            q["M_matched_obs"] = eM
            q["D_minus_matched"] = eD - eM
        return q

    allp = np.arange(len(pages))
    point = quantities(allp, n_point_perm)
    reps = collections.defaultdict(list)
    for _ in range(n_boot):
        pk = brng.choice(allp, size=len(allp) // 2, replace=False)
        for k, v in quantities(pk, n_boot_perm).items():
            reps[k].append(v)
    boot = {}
    for k, est in point.items():
        v = np.asarray(reps.get(k, []), float)
        v = v[np.isfinite(v)]
        if len(v) < 10 or not np.isfinite(est):
            continue
        sd = float(v.std(ddof=1) / math.sqrt(2))
        z = est / sd if sd > 0 else float("nan")
        boot[k] = dict(mean=float(est), sd=sd, z=z, lo95=float(est - 1.96 * sd), hi95=float(est + 1.96 * sd),
                       p_le0=float(0.5 * math.erfc(z / math.sqrt(2))),      # H1: quantity > 0
                       p_ge0=float(0.5 * math.erfc(-z / math.sqrt(2))),     # H1: quantity < 0
                       n_rep=int(len(v)))
    out["boot"] = boot
    return out


def verdict(res):
    """Preregistered per-target reading (prereg section 6).
    F = mean of the two widest in-line bins (E4, E5).  Holm family: decay (E1 > F), far (F > 0),
    D_free (D below its distance-matched in-line references), B_free (B below F).
    BELOW also needs a plateau (F >= 0.5 E2, point estimates) or the M1 extrapolation (target below the
    fitted curve, raw p < 0.05)."""
    b = res["boot"]
    ps = {"decay": b["trend"]["p_le0"], "far": b["far"]["p_le0"]}
    if b.get("D_minus_matched"):
        ps["D_free"] = b["D_minus_matched"]["p_ge0"]
    if b.get("B_minus_far"):
        ps["B_free"] = b["B_minus_far"]["p_ge0"]
    hp = holm(ps)
    plateau = b["far"]["mean"] >= 0.5 * b["E2"]["mean"]
    out = dict(p=ps, holm=hp, plateau=bool(plateau), decay=bool(hp["decay"] < 0.05), far=bool(hp["far"] < 0.05))
    for t in ("D", "B"):
        key = f"{t}_free"
        if key not in ps:
            out[t] = "n/a"
            continue
        m1_below = bool(b.get(f"{t}_delta_m1") and b[f"{t}_delta_m1"]["p_ge0"] < 0.05)
        out[f"{t}_m1_below"] = m1_below
        if not out["far"] and out["decay"]:
            out[t] = "ON"
        elif out["far"] and hp[key] < 0.05 and (plateau or m1_below):
            out[t] = "BELOW"
        elif out["far"] and hp[key] < 0.05:
            out[t] = "BELOW-WIDEST"      # below the widest in-line level, extrapolation open
        else:
            out[t] = "INCONCLUSIVE"
    lab = (out["D"], out["B"])
    if lab == ("BELOW", "BELOW"):
        out["closure"] = "UNIT"
    elif lab == ("ON", "ON"):
        out["closure"] = "DISTANCE"
    elif "INCONCLUSIVE" in lab or "n/a" in lab or "BELOW-WIDEST" in lab:
        out["closure"] = "INCONCLUSIVE"
    else:
        out["closure"] = "MIXED"
    return out

# ------------------------------------------------------------------ controls (all on the Voynich record skeleton)
PROSE_TEXTS = ["latin_bede", "pliny_la", "herbarium_de"]
# planted laws pi(d) = pi_f + pi_0 exp(-d / lam0) (d = kerning-adjusted distance in piece widths)
LAWS = {"DIST": dict(pi_f=0.0, pi_0=1.0, lam0=0.5),    # dependence decays to zero with distance, everywhere
        "UNIT": dict(pi_f=0.5, pi_0=0.5, lam0=0.4)}    # floor inside runs of writing; pi = 0 at breaks and drawing gaps


def prose_stream(name):
    if name == "latin_bede":
        return [t["w"] for t in L.load_corpus("latin_bede", seg="natural", version="10b")]
    return [t["w"] for t in K.real_text(name)]


def prose_records(recs, lines, words, seed):
    """Running prose laid word by word on the imaged Voynich lines (same word counts, page order),
    running on across line breaks and drawing gaps.  Each Voynich junction keeps its type, page and
    distances; its glyph pair becomes the prose pair at the same place (last letter, first letter)."""
    rng = random.Random(seed)
    need = sum(l["nwords"] for l in lines)
    start = rng.randrange(0, max(1, len(words) - need - 1))
    pos, lw = start, {}
    for l in lines:
        lw[l["key"]] = [words[(pos + i) % len(words)] for i in range(l["nwords"])]
        pos += l["nwords"]
    out = []
    for r in recs:
        q = dict(r)
        if r["type"] == "B":
            a, b = lw[r["keyprev"]][-1], lw[r["key"]][0]
        else:
            ws = lw[r["key"]]
            if r["wi"] + 1 >= len(ws):
                continue
            a, b = ws[r["wi"]], ws[r["wi"] + 1]
        q.update(left=a[-1], right=b[0], left2=a[-2] if len(a) > 1 else "_", right2=b[1] if len(b) > 1 else "_")
        out.append(q)
    return out


Q_TARGET_BITS = 0.40     # plug-in MI of the planted pairing law (pilot narrow-third excess was 0.31 bits)
_QCACHE = {}


def tempered_q(recs, target=Q_TARGET_BITS):
    """Q_beta(r | l) proportional to P(r) * exp(beta * PMI(l, r)) from pooled in-line S pairs (add-0.5 smoothed),
    beta chosen by bisection so that the plug-in MI of (P(l), Q_beta) equals target bits.  Only the
    strength of the law is set; its shape (which pairs attract) follows the pooled pairs."""
    key = (id(recs), target)
    if key in _QCACHE:
        return _QCACHE[key]
    S = [r for r in recs if r["type"] == "S"]
    L_ = sorted({r["left"] for r in S}); R_ = sorted({r["right"] for r in S})
    li = {u: i for i, u in enumerate(L_)}; ri = {u: i for i, u in enumerate(R_)}
    c = np.full((len(L_), len(R_)), 0.5)
    for r in S:
        c[li[r["left"]], ri[r["right"]]] += 1
    pj = c / c.sum(); pl = pj.sum(1); pr = pj.sum(0)
    pmi = np.log(pj / np.outer(pl, pr))

    def q_of(beta):
        q = pr[None, :] * np.exp(beta * pmi)
        return q / q.sum(1, keepdims=True)

    def mi(q):
        joint = pl[:, None] * q
        m = joint.sum(0)
        return float((joint * np.log2(q / m[None, :])).sum())
    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if mi(q_of(mid)) < target:
            lo = mid
        else:
            hi = mid
    q = q_of((lo + hi) / 2)
    tab = {u: (R_, q[li[u]]) for u in L_}
    _QCACHE[key] = tab
    return tab


def gen_records(recs, mode, seed, law=None, xkey="xa"):
    """Voynich left glyphs kept; right glyph drawn from Q(.|left) (pooled Voynich in-line S pairs) with
    probability pi(d), else the right glyph of a within-page permutation (no dependence).
    mode 'DIST': the same law at every junction, breaks and drawing gaps at their own distance.
    mode 'UNIT': the same law inside runs of writing, pi = 0 at breaks and drawing gaps (closure)."""
    law = law or LAWS[mode]
    rng = np.random.default_rng(seed)
    tab = tempered_q(recs)
    pages = collections.defaultdict(list)
    for i, r in enumerate(recs):
        pages[r["page"]].append(i)
    perm_right = [None] * len(recs)
    for idx in pages.values():
        sh = list(rng.permutation(idx))
        for i, j in zip(idx, sh):
            perm_right[i] = (recs[j]["right"], recs[j]["right2"])
    out = []
    for i, r in enumerate(recs):
        q = dict(r)
        d = max(0.0, r[xkey])
        pi = min(1.0, law["pi_f"] + law["pi_0"] * math.exp(-d / law["lam0"]))
        if mode == "UNIT" and r["type"] in ("B", "D"):
            pi = 0.0
        if r["left"] in tab and rng.random() < pi:
            us, ps = tab[r["left"]]
            q["right"] = us[rng.choice(len(us), p=ps)]
            q["right2"] = "_"
        else:
            q["right"], q["right2"] = perm_right[i]
        out.append(q)
    return out


def shuffle_widths(recs, seed, xkey="xa"):
    """Negative: in-line S distances permuted among S junctions within page (pairs untouched)."""
    rng = random.Random(seed)
    out = [dict(r) for r in recs]
    pages = collections.defaultdict(list)
    for i, r in enumerate(out):
        if r["type"] == "S" and not r["joined"]:
            pages[r["page"]].append(i)
    for idx in pages.values():
        vals = [out[i][xkey] for i in idx]
        rng.shuffle(vals)
        for i, v in zip(idx, vals):
            out[i][xkey] = v
    return out


def relabel_d(recs, seed):
    """Negative: the real drawing-gap junctions are dropped and the same number of ordinary in-line S
    junctions, drawn from the same pages where possible, are relabelled 'D' (with their own widths)."""
    rng = random.Random(seed)
    need = collections.Counter(r["page"] for r in recs if r["type"] == "D")
    byp = collections.defaultdict(list)
    for i, r in enumerate(recs):
        if r["type"] == "S":
            byp[r["page"]].append(i)
    pick = set()
    short = 0
    for pg, k in need.items():
        c = byp.get(pg, [])
        take = rng.sample(c, min(k, len(c)))
        pick.update(take)
        short += k - len(take)
    rest = [i for v in byp.values() for i in v if i not in pick]
    pick.update(rng.sample(rest, short))
    out = []
    for i, r in enumerate(recs):
        if r["type"] == "D":
            continue
        q = dict(r)
        if i in pick:
            q["type"] = "D"
        out.append(q)
    return out


def collider_bins(recs, eff, n_perm, seed, groups_key="page"):
    """Secondary: bins on the RAW distance d with a collider-aware null.  Under the null the right glyph
    is permuted within page and the gap is recomputed with the right glyph's kerning effect swapped,
    so selection on the gap can induce G under the null as it can in the data."""
    rng = np.random.default_rng(seed)
    S = [r for r in recs if r["type"] == "S" and not r["joined"]]
    C = Codes(S)
    d = np.array([r["x"] for r in S])
    effr = np.array([eff["right"].get(r["right"], 0.0) for r in S])
    edges = bin_edges(d)
    b_obs = np.searchsorted(edges, d, side="right")
    pg = collections.defaultdict(list)
    for i, r in enumerate(S):
        pg[r[groups_key]].append(i)
    gcodes = np.zeros(len(S), dtype=np.int64)
    for k, idx in enumerate(pg.values()):
        gcodes[idx] = k
    ar = np.arange(len(S))
    obs = [C.stat(ar[b_obs == b], ar[b_obs == b]) for b in range(N_BINS)]
    null = []
    for _ in range(n_perm):
        p = perm_within(gcodes, rng)
        dn = d - effr + effr[p]
        bn = np.searchsorted(edges, dn, side="right")
        null.append([C.stat(ar[bn == b], p[bn == b]) for b in range(N_BINS)])
    null = np.array(null)
    return dict(edges=edges.tolist(), x=[float(np.median(d[b_obs == b])) for b in range(N_BINS)],
                obs=obs, null_mean=null.mean(0).tolist(), null_sd=null.std(0, ddof=1).tolist(),
                excess=(np.array(obs) - null.mean(0)).tolist(), z=((np.array(obs) - null.mean(0)) / null.std(0, ddof=1)).tolist())


# ------------------------------------------------------------------ text-only gap width (drawing ink removed)
DARK = BASE / "results17" / "cache" / "dark"
TG = dict(body=0.6, win=3.0, draw_h=3.0, draw_w=5.0, reach=12.0, anchor=3.0)


def _run(txt, c, w):
    if txt[c]:
        return 0.0
    lo = hi = c
    while lo > 0 and not txt[lo - 1]:
        lo -= 1
    while hi < len(txt) - 1 and not txt[hi + 1]:
        hi += 1
    return (hi - lo + 1) / w


def text_gaps(recs, P=TG):
    """Adds r['dt'] (in median piece widths) to in-line records: the width of the run of columns, around the
    junction, that hold no TEXT ink in the line's body zone (cy +- body*xh).  Text ink = ink components
    (darkness > the line's round-22 threshold, 8-connected, in a window cy +- win*xh) that are not drawing:
    a component taller than draw_h*xh or wider than draw_w piece widths counts as drawing and is ignored.
    The run is searched up to reach piece widths each side.  dt = 0 when the junction column holds text ink.
    Same rule for S, U and D junctions, so drawing gaps are measured on the scale of word spaces."""
    import cv2
    tr = json.loads((BASE / "results22" / "transcription_auto.json").read_text())
    linfo = {(pg["page"], ln["line"]): (float(ln["cy"]), float(ln["xh"]), float(ln["thr"]))
             for pg in tr["pages"] for ln in pg["lines"]}
    cache = {}
    for r in recs:
        if r["type"] == "B" or r["joined"] or r["key"] not in linfo:
            r["dt"] = None if r["type"] != "B" else r.get("dt")
            continue
        pg = r["page"]
        if pg not in cache:
            cache.clear()
            cache[pg] = np.load(DARK / f"{pg}.npz")["d"]
        im = cache[pg]
        cy, xh, thr = linfo[r["key"]]
        w = r["medw"]
        xc = 0.5 * (r["box_l"][2] + r["box_r"][0])
        x0 = int(max(0, xc - P["reach"] * w)); x1 = int(min(im.shape[1], xc + P["reach"] * w))
        y0 = int(max(0, cy - P["win"] * xh)); y1 = int(min(im.shape[0], cy + P["win"] * xh))
        ink = (im[y0:y1, x0:x1] > thr * 255).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
        draw = (st[:, cv2.CC_STAT_HEIGHT] > P["draw_h"] * xh) | (st[:, cv2.CC_STAT_WIDTH] > P["draw_w"] * w)
        draw[0] = True
        b0, b1 = int(max(0, cy - P["body"] * xh - y0)), int(min(y1 - y0, cy + P["body"] * xh - y0 + 1))
        body = lab[b0:b1]
        txt = (~draw[body]).any(axis=0)
        c = int(round(xc - x0))
        c = min(max(c, 0), len(txt) - 1)
        r["dt"] = _run(txt, c, w)
        if r["type"] == "D":
            # drawing-anchored width: the drawing component that crosses the body zone nearest the junction,
            # widened to the text-free run around it (independent of where the aligner put the junction)
            dcols = []
            for k in np.unique(body):
                if k == 0 or not draw[k]:
                    continue
                cols = np.where((body == k).any(axis=0))[0]
                dcols.append((float(np.min(np.abs(cols - c))), cols))
            if dcols:
                dist, cols = min(dcols, key=lambda t: t[0])
                if dist <= P["anchor"] * w:
                    lo, hi = int(cols.min()), int(cols.max())
                    while lo > 0 and not txt[lo - 1]:
                        lo -= 1
                    while hi < len(txt) - 1 and not txt[hi + 1]:
                        hi += 1
                    r["dtD"] = (hi - lo + 1) / w
                    r["dtD_capped"] = bool(lo == 0 or hi == len(txt) - 1)
    return recs


def jdump(obj, path):
    K.jdump(obj, path)
