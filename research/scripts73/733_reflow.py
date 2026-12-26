#!/usr/bin/env python3
"""Round 73 test ii: reflow the Voynich text at its own page widths (prereg PREREG73).

Base text: paragraph text in reading order; observed line-final m/g words written back as
X + tail (tail = last 2 units of a random mid-line non-G word). Each paragraph re-wrapped on
its page's capacities (boxes on 90 pages, P90 of line length elsewhere; jitter N(0,1) unit).
Models: S+ (suspension + m at the wrap point, probability p calibrated), S~ (weak space rule,
OR 1.5 per third), PM (one global marker rate), PMc (marker rate per section x Currier cell,
reference). Outcomes O1-O6 over 30 seeds against Voynich (page-bootstrap sd, 1,000).

  python3 scripts73/733_reflow.py   -> results73/reflow.json
"""
import sys, pathlib, collections
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common73 as M  # noqa: E402
import common53 as C53  # noqa: E402

SEEDS = list(range(7310, 7340))
CAL_SEEDS = list(range(7300, 7305))
N_PERM = 1000
N_BOOT = 1000
MODELS = ("S+", "S~", "PM", "PMc")
_ST = {}


def setup():
    if "fit" in _ST:
        return
    voy, rows = M.voynich()
    _ST["fit"] = C53.half_pages("fit")
    _ST["eval"] = C53.half_pages("eval")
    pool = []
    for r in rows:
        idx = r["idx"]
        for i in idx[1:-1]:
            u = voy[i]["u"]
            if u[-1] not in M.G_UNITS:
                pool.append(u[-2:] if len(u) >= 3 else u[-1:])
    _ST["pool"] = pool
    E = [r for r in rows if r["eligible"]]
    cell = [f"{voy[r['idx'][-1]].get('se')}|{voy[r['idx'][-1]].get('cu')}" for r in E]
    cnt = collections.Counter(cell)
    _ST["cells"] = sorted(c for c, n in cnt.items() if n >= 150)
    y = [r["cls"] == "G" for r in E]
    _ST["cell_share"] = {c: float(np.mean([yy for yy, cc in zip(y, cell) if cc == c])) for c in cnt}
    _ST["target"] = float(np.mean(y))


def base_text(seed):
    """Per page: list of paragraphs, each a list of (units, meta) with line-final G de-abbreviated."""
    voy, _ = M.voynich()
    rng = np.random.default_rng(seed + 500)
    pool = _ST["pool"]
    pages = []
    for page in M.page_structure():
        pars = []
        for par in page["pars"]:
            words = []
            for idx in par:
                for j, i in enumerate(idx):
                    t = voy[i]
                    u = list(t["u"])
                    if j == len(idx) - 1 and u[-1] in M.G_UNITS:
                        u = u[:-1] + list(pool[int(rng.integers(len(pool)))])
                    words.append((u, (t.get("se"), t.get("cu"))))
            pars.append(words)
        pages.append((page, pars))
    return pages


def layout(seed, abbr, p_abbr):
    rng = np.random.default_rng(seed)
    out = []
    for page, pars in base_text(seed):
        k = 0
        laid = []
        for words in pars:
            lines, k = M.wrap(words, page, k, rng, abbr=abbr, p_abbr=p_abbr, kappa=1.0, jitter=1.0)
            laid.append(lines)
        out.append((page["pg"], laid))
    return M.measure_layout(out, lambda last, ln: float(last[-1] in M.G_UNITS))


def cell_of(r):
    se, cu = r["meta"]
    return f"{se}|{cu}"


def outcomes(pg, pre, gap, y, cells, n_perm=N_PERM, seed=0, grad=True):
    pg, pre, gap, y = np.asarray(pg), np.asarray(pre, float), np.asarray(gap, float), np.asarray(y, float)
    fit = np.array([p in _ST["fit"] for p in pg])
    ev = np.array([p in _ST["eval"] for p in pg])
    o = {"O1_share": float(y.mean()), "O2_fit": float(y[fit].mean()), "O2_eval": float(y[ev].mean())}
    o["O2_diff"] = o["O2_fit"] - o["O2_eval"]
    o["O3_dispersion"] = dispersion(pg, y)
    cells = np.asarray(cells)
    cs = {c: float(y[cells == c].mean()) for c in _ST["cells"] if (cells == c).sum() >= 20}
    o["cell_share"] = cs
    o["O4_rms_cell"] = float(np.sqrt(np.mean([(cs[c] - _ST["cell_share"][c]) ** 2 for c in cs]))) if cs else float("nan")
    g = y == 1
    o["O6_X1"] = float(pre[g].mean() - pre[~g].mean())
    if grad:
        order = np.arange(len(y))
        rt, _ = M.gradient(pre, y, pg, n_perm, seed + 11, 0, order)
        rg, _ = M.gradient(-gap, y, pg, n_perm, seed + 12, 0, order)
        o["O5_txt"] = {k: rt[k] for k in ("z", "p_one", "OR_per_third", "P_by_third")}
        o["O5_gap"] = {k: rg[k] for k in ("z", "p_one", "OR_per_third", "P_by_third")}
    return o


def dispersion(pg, y):
    pg = np.asarray(pg)
    y = np.asarray(y, float)
    up, inv = np.unique(pg, return_inverse=True)
    n = np.bincount(inv)
    s = np.bincount(inv, y)
    keep = n >= 5
    gbar = s[keep].sum() / n[keep].sum()
    chi = np.sum((s[keep] - n[keep] * gbar) ** 2 / (n[keep] * gbar * (1 - gbar)))
    return float(chi / (keep.sum() - 1))


def relabel(recs, model, seed, q=None, qc=None):
    """PM / PMc / S~ labels on a plain layout (length unchanged)."""
    rng = np.random.default_rng(seed + 77)
    y0 = np.array([r["y"] for r in recs])
    pg = np.array([r["pg"] for r in recs])
    if model == "PM":
        return np.where(y0 == 1, 1.0, (rng.random(len(y0)) < q).astype(float))
    if model == "PMc":
        qq = np.array([qc.get(cell_of(r), q) for r in recs])
        return np.where(y0 == 1, 1.0, (rng.random(len(y0)) < qq).astype(float))
    if model == "S~":
        t = M.thirds([r["pre"] for r in recs], pg, np.arange(len(recs))).astype(float)
        t[t < 0] = 1.0
        beta = np.log(1.5)
        lo, hi = -20.0, 20.0
        for _ in range(80):
            a = (lo + hi) / 2
            p = 1 / (1 + np.exp(-(a + beta * t)))
            exp_share = np.mean(np.where(y0 == 1, 1.0, p))
            lo, hi = (a, hi) if exp_share < _ST["target"] else (lo, a)
        p = 1 / (1 + np.exp(-(a + beta * t)))
        return np.where(y0 == 1, 1.0, (rng.random(len(y0)) < p).astype(float))
    raise ValueError(model)


def calibrate():
    tgt = _ST["target"]
    hist = []
    lo, hi = 0.0, 1.0
    sh1 = np.mean([np.mean([r["y"] for r in layout(s, "voynich", 1.0)]) for s in CAL_SEEDS])
    hist.append((1.0, float(sh1)))
    if sh1 < tgt:
        p = 1.0
    else:
        for _ in range(14):
            p = (lo + hi) / 2
            sh = np.mean([np.mean([r["y"] for r in layout(s, "voynich", p)]) for s in CAL_SEEDS])
            hist.append((p, float(sh)))
            lo, hi = (p, hi) if sh < tgt else (lo, p)
        p = (lo + hi) / 2
    plain = [layout(s, None, 0.0) for s in CAL_SEEDS]
    base = float(np.mean([np.mean([r["y"] for r in rr]) for rr in plain]))
    q = (tgt - base) / (1 - base)
    cb = collections.defaultdict(list)
    for rr in plain:
        for r in rr:
            cb[cell_of(r)].append(r["y"])
    qc = {}
    for c, v in cb.items():
        if len(v) >= 30 * len(CAL_SEEDS) and c in _ST["cell_share"]:
            b = float(np.mean(v))
            qc[c] = float(np.clip((_ST["cell_share"][c] - b) / (1 - b), 0, 1))
    return {"p_Splus": float(p), "Splus_history": hist, "plain_base_share": base, "q_PM": float(q), "q_PMc": qc,
            "Splus_reaches_target": bool(sh1 >= tgt)}


def _init(cal):
    setup()
    _ST["cal"] = cal


def job(a):
    model, seed = a
    cal = _ST["cal"]
    if model == "S+":
        recs = layout(seed, "voynich", cal["p_Splus"])
        y = np.array([r["y"] for r in recs])
    else:
        recs = layout(seed, None, 0.0)
        y = relabel(recs, model, seed, q=cal["q_PM"], qc=cal["q_PMc"])
    o = outcomes([r["pg"] for r in recs], [r["pre"] for r in recs], [r["gap"] for r in recs], y,
                 [cell_of(r) for r in recs], seed=seed)
    o["n_lines"] = len(recs)
    return model, seed, o


def voynich_values():
    voy, rows = M.voynich()
    E = [r for r in rows if r["eligible"]]
    recs_img, _ = M.image_recs()
    pg = np.array([r["pg"] for r in E])
    pre = np.array([r["pre"] for r in E])
    y = np.array([r["cls"] == "G" for r in E], float)
    cells = np.array([f"{voy[r['idx'][-1]].get('se')}|{voy[r['idx'][-1]].get('cu')}" for r in E])
    gap = np.zeros(len(E))  # gap is not defined for unboxed lines; O5_gap taken from gradient.json
    obs = outcomes(pg, pre, gap, y, cells, grad=False)
    t = M.thirds(pre, pg, np.array([r["k"] for r in E]))
    keep = t >= 0
    obs["O5_txt_OR"] = M.fe_logit(y[keep], t[keep], pg[keep])

    def bfn(idx, npg):
        o = outcomes(pg[idx], pre[idx], gap[idx], y[idx], cells[idx], grad=False)
        tt = t[idx]
        kk = tt >= 0
        return [o["O1_share"], o["O2_fit"], o["O2_eval"], o["O2_diff"], o["O3_dispersion"], o["O4_rms_cell"],
                o["O6_X1"], M.fe_logit(y[idx][kk], tt[kk], npg[kk])]

    # bootstrap pages keep their ids for the half split; the FE logit uses distinct ids
    def bfn2(idx, npg):
        return bfn(idx, npg)
    B = M.page_boot(pg, bfn2, N_BOOT, 7390)
    names = ["O1_share", "O2_fit", "O2_eval", "O2_diff", "O3_dispersion", "O4_rms_cell", "O6_X1", "O5_txt_OR"]
    sd = {n: float(np.nanstd(B[:, i], ddof=1)) for i, n in enumerate(names)}
    # O4 for Voynich: sampling level of the cell shares = mean bootstrap RMS (own value is 0 by definition)
    obs["O4_rms_cell"] = float(np.nanmean(B[:, 5]))
    return obs, sd


def main():
    setup()
    cal = calibrate()
    print("calibration", {k: v for k, v in cal.items() if k != "q_PMc"}, flush=True)
    obs, sd = voynich_values()
    print("voynich", {k: obs[k] for k in obs if k != "cell_share"}, sd, flush=True)
    jobs = [(m, s) for m in MODELS for s in SEEDS]
    res = collections.defaultdict(dict)
    with Pool(3, initializer=_init, initargs=(cal,)) as pool:
        for k, (model, seed, o) in enumerate(pool.imap_unordered(job, jobs)):
            res[model][str(seed)] = o
            if k % 15 == 0:
                print(k, len(jobs), model, seed, flush=True)
    summ = {}
    keys = ["O1_share", "O2_fit", "O2_eval", "O2_diff", "O3_dispersion", "O4_rms_cell", "O6_X1"]
    for m in MODELS:
        v = list(res[m].values())
        d = {}
        for kk in keys:
            a = np.array([x[kk] for x in v], float)
            d[kk] = {"mean": float(np.nanmean(a)), "sd": float(np.nanstd(a, ddof=1))}
        for meas in ("O5_txt", "O5_gap"):
            z = np.array([x[meas]["z"] for x in v])
            orr = np.array([x[meas]["OR_per_third"] for x in v])
            d[meas] = {"z_mean": float(np.nanmean(z)), "z_sd": float(np.nanstd(z, ddof=1)),
                       "frac_p_lt_0.05": float(np.mean([x[meas]["p_one"] < 0.05 for x in v])),
                       "OR_mean": float(np.nanmean(orr)), "OR_sd": float(np.nanstd(orr, ddof=1)),
                       "P_by_third_mean": np.nanmean([x[meas]["P_by_third"] for x in v], 0).tolist()}
        rep = {}
        for kk in ("O1_share", "O2_fit", "O2_eval", "O2_diff", "O3_dispersion", "O4_rms_cell", "O6_X1"):
            diff = obs[kk] - d[kk]["mean"]
            lim = 2 * np.sqrt(d[kk]["sd"] ** 2 + sd[kk] ** 2)
            rep[kk] = {"voynich": obs[kk], "model": d[kk]["mean"], "z": float(diff / (lim / 2)) if lim > 0 else None,
                       "reproduced": bool(abs(diff) <= lim)}
        diff = obs["O5_txt_OR"] - d["O5_txt"]["OR_mean"]
        lim = 2 * np.sqrt(d["O5_txt"]["OR_sd"] ** 2 + sd["O5_txt_OR"] ** 2)
        rep["O5_txt_OR"] = {"voynich": obs["O5_txt_OR"], "model": d["O5_txt"]["OR_mean"], "z": float(diff / (lim / 2)),
                            "reproduced": bool(abs(diff) <= lim)}
        d["reproduce"] = rep
        summ[m] = d
        print(m, {k: (round(r["voynich"], 3), round(r["model"], 3), r["reproduced"]) for k, r in rep.items()}, flush=True)
    out = {"calibration": cal, "voynich": obs, "voynich_boot_sd": sd, "summary": summ, "seeds": res,
           "instrument_Splus_gradient_pass": bool(summ["S+"]["O5_txt"]["frac_p_lt_0.05"] >= 0.9)}
    M.jdump(out, M.RES / "reflow.json")


if __name__ == "__main__":
    main()
