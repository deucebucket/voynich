#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 34, P5 (EXPLORATORY, added 2026-11-21 on Owner's request, not part of the
verdict rule): crescent glyph runs as possible moon-phase pieces.

Crescent units: e (runs e, ee, eee) and the c-crescent units (ch, sh, cth, ckh, cph,
cfh, tch, pch, fch, dch, sch, c).  Language controls: letters e (runs) and c.

(a) Periodic / ordered structure of two per-line series (crescent fraction of the
    line's units; mean e-run length on lines that have an e-run) and the same two per
    paragraph, along the text within each section.  Statistics: pooled within-section
    autocorrelation at lags 1-40 and per-section periodogram power at periods 2-40.
    Null: within-section order shuffle of the series (1000); secondary nulls: within page,
    and (added 2026-11-21 after the first run showed the Timm fake "detecting" through
    smooth local drift) a within-section BLOCK shuffle of 3-line blocks, which keeps drift
    over a few lines and tests only lags / periods >= 6.
    Correction: max-statistic over lags 2-40 within each (series, level, statistic)
    family, then Bonferroni over the 8 families; lag 1 ("ordered") Bonferroni over 4.
(b) zodiac / star pages vs others:
    b1 sky sections (stars, astronomical, cosmological) vs the rest of the paragraph
       text, inside Currier A and inside B; page-label permutation (1000), two-sided.
    b2 zodiac circle+label tokens (voynich_all) vs label/circle/radius tokens on all
       other pages; page-label permutation, two-sided.
    b3 periodicity of the crescent fraction along each zodiac page's token order,
       lags 2-15, within-page permutation, max-statistic correction.
Controls: sim with planted moon piece (must detect in (a)), sim without the moon cycle,
sim with the moon piece on sky pages only (must detect in b1), Bede and Italian prose
(must not detect), Timm fake.
Writes results34/p5_moon.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, pathlib, multiprocessing as mp
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common34 as C  # noqa: E402
L = C.L

NP = C.N_PERM
LAGS = np.arange(1, 41)
PERIODS = np.arange(2, 41)
CRES_V = {"ch", "sh", "cth", "ckh", "cph", "cfh", "tch", "pch", "fch", "dch", "sch", "c"}


def crescent_counts(units, lang):
    if lang:
        cres = sum(1 for g in units if g in ("e", "c"))
    else:
        cres = sum(1 for g in units if g == "e" or g in CRES_V)
    return cres


def eruns(units):
    out, k = [], 0
    for g in list(units) + ["#"]:
        if g == "e":
            k += 1
        elif k:
            out.append(k)
            k = 0
    return out


def series(tokens, lang, level):
    """rows: (section, page, frac, erun or nan) per line / paragraph, text order"""
    if level == "line":
        key = C.ids(tokens, "ln")
    else:
        key = np.cumsum([1 if (t["pi"] or i == 0) else 0 for i, t in enumerate(tokens)])
    rows, cur, acc = [], None, None
    for i, t in enumerate(tokens):
        if key[i] != cur:
            if acc:
                rows.append(acc)
            cur = key[i]
            acc = {"se": t["se"] or "_", "pg": t["pg"], "nu": 0, "cr": 0, "runs": []}
        acc["nu"] += len(t["u"])
        acc["cr"] += crescent_counts(t["u"], lang)
        acc["runs"] += eruns(t["u"])
    if acc:
        rows.append(acc)
    se = C.encode([r["se"] for r in rows])
    pg = C.encode([r["pg"] for r in rows])
    frac = np.array([r["cr"] / r["nu"] if r["nu"] else 0.0 for r in rows])
    er = np.array([np.mean(r["runs"]) if r["runs"] else np.nan for r in rows])
    return se, pg, frac, er


def prep(x, grp):
    """drop nan, group-contiguous order (stable), z-score within group"""
    ok = ~np.isnan(x)
    x, grp = x[ok], grp[ok]
    o = np.argsort(grp, kind="stable")
    x, grp = x[o], grp[o]
    z = np.empty_like(x)
    for g in np.unique(grp):
        m = grp == g
        s = x[m].std()
        z[m] = (x[m] - x[m].mean()) / s if s > 0 else 0.0
    return z, grp


def acf_stats(z, grp):
    out = np.full(len(LAGS), np.nan)
    for j, k in enumerate(LAGS):
        if k >= len(z):
            continue
        ok = grp[k:] == grp[:-k]
        if ok.sum() > 10:
            out[j] = float((z[k:] * z[:-k])[ok].mean())
    return out


_BASES = {}


def spec_stats(z, grp):
    """pooled periodogram power at each period: sum_g |sum_t z_t e^{-2pi i t/P}|^2 / sum_g n_g
    over sections with n_g >= 2P"""
    key = (len(z), grp.tobytes())
    if key not in _BASES:
        bl = []
        for g in np.unique(grp):
            m = np.flatnonzero(grp == g)
            n = len(m)
            t = np.arange(n)
            E = np.exp(-2j * np.pi * np.outer(1.0 / PERIODS, t))
            valid = n >= 2 * PERIODS
            bl.append((m, E, valid, n))
        _BASES.clear()
        _BASES[key] = bl
    out = np.zeros(len(PERIODS))
    wsum = np.zeros(len(PERIODS))
    for m, E, valid, n in _BASES[key]:
        pw = np.abs(E @ z[m]) ** 2
        out += np.where(valid, pw, 0.0)
        wsum += np.where(valid, n, 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(wsum > 0, out / wsum, np.nan)


BLOCK = 3


def block_perm(grp, rng, b=BLOCK):
    """within each contiguous group, cut into consecutive blocks of b and permute the
    block order (keeps short-range drift up to ~b lines, destroys longer periods)"""
    out = []
    starts = np.flatnonzero(np.r_[True, grp[1:] != grp[:-1]])
    ends = np.r_[starts[1:], len(grp)]
    for a, e in zip(starts, ends):
        blocks = [np.arange(i, min(i + b, e)) for i in range(a, e, b)]
        order = rng.permutation(len(blocks))
        out += [blocks[k] for k in order]
    return np.concatenate(out)


def perm_family(z, grp, null_grp, rng, n_perm=NP, block=False):
    """real + null for ACF and spectrum; null permutes z within null_grp blocks
    (null_grp aligned to z)."""
    ra, rs = acf_stats(z, grp), spec_stats(z, grp)
    NA, NS = np.empty((n_perm, len(LAGS))), np.empty((n_perm, len(PERIODS)))
    for k in range(n_perm):
        zp = z[block_perm(null_grp, rng) if block else C.within_perm(null_grp, rng)]
        NA[k], NS[k] = acf_stats(zp, grp), spec_stats(zp, grp)
    return ra, NA, rs, NS


def corrected(real, null, idx):
    """max-statistic corrected one-sided p over the columns idx"""
    mu, sd = np.nanmean(null, 0), np.nanstd(null, 0, ddof=1)
    zr = (real - mu) / sd
    zn = (null - mu) / sd
    mx = np.nanmax(zn[:, idx], 1)
    pc = np.array([((mx >= zr[i]).sum() + 1) / (len(mx) + 1) if i in idx else np.nan
                   for i in range(len(real))])
    praw = np.array([((null[:, i] >= real[i]).sum() + 1) / (len(null) + 1) for i in range(len(real))])
    return zr, praw, pc


def run_a(args):
    name, cell, level, which, nullkind, seed = args
    toks = C.split_cells(CORP[name], C.IS_LANG.get(name, False))[cell]
    se, pg, frac, er = series(toks, C.IS_LANG.get(name, False), level)
    x = frac if which == "frac" else er
    ok = ~np.isnan(x)
    # order: group by section, keep text order; null groups section or page
    z, grp = prep(x, se)
    pgo = pg[ok][np.argsort(se[ok], kind="stable")]
    null_grp = grp if nullkind in ("section", "block3") else grp * 100000 + pgo
    # page blocks must be contiguous for within_perm: they are (text order inside section)
    rng = np.random.default_rng(seed)
    blk = nullkind == "block3"
    ra, NA, rs, NS = perm_family(z, grp, null_grp, rng, block=blk)
    # block null keeps drift up to BLOCK lines, so it only tests lags / periods >= 2*BLOCK
    lag_idx = [i for i, k in enumerate(LAGS) if k >= (2 * BLOCK if blk else 2)]
    per_idx = [i for i, P in enumerate(PERIODS) if P >= (2 * BLOCK if blk else 2)]
    za, pa, pca = corrected(ra, NA, lag_idx)
    zs, ps, pcs = corrected(rs, NS, per_idx)
    return (name, cell, level, which, nullkind), {
        "n": int(len(z)), "acf": ra.tolist(), "acf_z": za.tolist(), "acf_p_raw": pa.tolist(),
        "acf_p_maxcorr": pca.tolist(), "spec": rs.tolist(), "spec_z": zs.tolist(),
        "spec_p_raw": ps.tolist(), "spec_p_maxcorr": pcs.tolist(),
        "lag1_acf": float(ra[0]), "lag1_z": float(za[0]), "lag1_p": float(pa[0]),
        "acf_min_pcorr": float(np.nanmin(pca)), "acf_best_lag": int(LAGS[int(np.nanargmin(pca))]),
        "spec_min_pcorr": float(np.nanmin(pcs)), "spec_best_period": int(PERIODS[int(np.nanargmin(pcs))])}


# ------------------------------------------------------------------ (b)
def tok_stats(toks, lang):
    runs = [r for t in toks for r in eruns(t["u"])]
    nu = sum(len(t["u"]) for t in toks)
    cr = sum(crescent_counts(t["u"], lang) for t in toks)
    return (np.mean(runs) if runs else np.nan), cr / nu


def page_perm_test(toks, is_g, lang, rng, n_perm=NP):
    """is_g: page -> bool.  stat = group mean - other mean for mean e-run and crescent
    fraction; null permutes page labels."""
    pages = list(dict.fromkeys(t["pg"] for t in toks))
    by = {p: [] for p in pages}
    for t in toks:
        by[t["pg"]].append(t)
    # per page sums for speed
    R = np.array([[sum(r for t in by[p] for r in eruns(t["u"])),
                   sum(len(eruns(t["u"])) for t in by[p]),
                   sum(crescent_counts(t["u"], lang) for t in by[p]),
                   sum(len(t["u"]) for t in by[p])] for p in pages], dtype=float)
    lab = np.array([bool(is_g(p)) for p in pages])

    def stat(lb):
        a, b = R[lb].sum(0), R[~lb].sum(0)
        return np.array([a[0] / a[1] - b[0] / b[1], a[2] / a[3] - b[2] / b[3]])
    real = stat(lab)
    null = np.array([stat(rng.permutation(lab)) for _ in range(n_perm)])
    p2 = [float(((np.abs(null[:, j] - null[:, j].mean()) >= abs(real[j] - null[:, j].mean())).sum() + 1)
                / (n_perm + 1)) for j in range(2)]
    g = R[lab].sum(0)
    o = R[~lab].sum(0)
    return {"n_pages_group": int(lab.sum()), "n_pages_other": int((~lab).sum()),
            "erun_group": g[0] / g[1], "erun_other": o[0] / o[1],
            "frac_group": g[2] / g[3], "frac_other": o[2] / o[3],
            "d_erun": float(real[0]), "p_erun": p2[0], "d_frac": float(real[1]), "p_frac": p2[1]}


def run_b1(args):
    name, cell, seed = args
    rng = np.random.default_rng(seed)
    lang = C.IS_LANG.get(name, False)
    toks = C.split_cells(CORP[name], lang)[cell]
    if lang:
        pages = list(dict.fromkeys(t["pg"] for t in toks))
        voy_cell = C.split_cells(C.voynich(), False)[cell]
        vp = list(dict.fromkeys(t["pg"] for t in voy_cell))
        frac_sky = len({t["pg"] for t in voy_cell if t["se"] in C.SKY}) / len(vp)
        pr = np.random.default_rng(seed + 1)
        k = max(1, int(round(frac_sky * len(pages))))
        sky = set(pr.choice(pages, k, replace=False).tolist())
        is_g = lambda p: p in sky  # noqa: E731
    else:
        pse = {t["pg"]: t["se"] for t in toks}
        is_g = lambda p: pse[p] in C.SKY  # noqa: E731
    return (name, cell), page_perm_test(toks, is_g, lang, rng)


def run_b2b3():
    rng = np.random.default_rng(34502)
    va = L.load_corpus("voynich_all", version=C.VERSION)
    lab = [t for t in va if t["lt"] in ("label", "circle", "radius")]
    pse = {t["pg"]: t["se"] for t in lab}
    b2 = page_perm_test(lab, lambda p: pse[p] == "zodiac", False, rng)
    zod = [t for t in lab if t["se"] == "zodiac"]
    pg = C.encode([t["pg"] for t in zod])
    x = np.array([crescent_counts(t["u"], False) / max(1, len(t["u"])) for t in zod])
    z = np.empty_like(x)
    for g in np.unique(pg):
        m = pg == g
        z[m] = (x[m] - x[m].mean()) / (x[m].std() or 1)
    lags = np.arange(2, 16)

    def acf(zz):  # noqa: E306
        return np.array([(zz[k:] * zz[:-k])[pg[k:] == pg[:-k]].mean() for k in lags])
    real = acf(z)
    null = np.array([acf(z[C.within_perm(pg, rng)]) for _ in range(NP)])
    mu, sd = null.mean(0), null.std(0, ddof=1)
    zr, zn = (real - mu) / sd, (null - mu) / sd
    mx = zn.max(1)
    pc = [float(((mx >= v).sum() + 1) / (NP + 1)) for v in zr]
    keep = [i for i, k in enumerate(lags) if k >= 2 * BLOCK]
    nullb = np.array([acf(z[block_perm(pg, rng)]) for _ in range(NP)])
    mub, sdb = nullb.mean(0), nullb.std(0, ddof=1)
    zrb, znb = (real - mub) / sdb, (nullb - mub) / sdb
    mxb = znb[:, keep].max(1)
    pcb = [float(((mxb >= zrb[i]).sum() + 1) / (NP + 1)) if i in keep else None for i in range(len(lags))]
    b3 = {"block3_z": zrb.tolist(), "block3_p_maxcorr": pcb,
          "block3_min_p": min(v for v in pcb if v is not None), "n_tokens": len(zod), "n_pages": int(pg.max() + 1), "lags": lags.tolist(),
          "acf": real.tolist(), "z": zr.tolist(), "p_maxcorr": pc, "min_p": min(pc)}
    return b2, b3


CORP = None


def init():
    global CORP
    v = C.voynich()
    CORP = {"voynich": v, "sim_moon": C.sim_log(v, moon="all"),
            "sim_nomoon": C.sim_log(v, moon="none"), "sim_sky": C.sim_log(v, moon="sky"),
            "timm": C.timm_tokens(v, C.SEED),
            "bede": L.load_corpus("latin_bede", version=C.VERSION),
            "italian": L.load_corpus("italian_prose", version=C.VERSION)}
    C.IS_LANG.update({"sim_moon": False, "sim_nomoon": False, "sim_sky": False})


def main():
    init()
    names_a = ["sim_moon", "sim_nomoon", "bede", "italian", "timm", "voynich"]
    jobs, s = [], 342000
    for n in names_a:
        for cell in ("A", "B", "all"):
            for level in ("line", "paragraph"):
                for which in ("frac", "erun"):
                    for nk in (("section", "block3", "page") if cell == "all" else ("section", "block3")):
                        s += 1
                        jobs.append((n, cell, level, which, nk, s))
    b1_jobs = [(n, cell, 343000 + i) for i, (n, cell) in enumerate(
        [(n, c) for n in ["sim_sky", "sim_moon", "bede", "italian", "timm", "voynich"] for c in ("A", "B", "all")])]
    with mp.Pool(14, initializer=init) as pool:
        ra = pool.map(run_a, jobs)
        rb = pool.map(run_b1, b1_jobs)
    b2, b3 = run_b2b3()
    out = {"a": {}, "b1": {}, "b2_zodiac_vs_other_labels": b2, "b3_zodiac_periodicity": b3,
           "lags": LAGS.tolist(), "periods": PERIODS.tolist(), "n_perm": NP,
           "n_families_a": 8, "n_families_lag1": 4}
    for (n, cell, level, which, nk), v in ra:
        out["a"].setdefault(n, {}).setdefault(cell, {})[f"{level}/{which}/{nk}"] = v
    for (n, cell), v in rb:
        out["b1"].setdefault(n, {})[cell] = v
    C.dump(out, "p5_moon.json")
    for n in names_a:
        for cell in ("A", "B", "all"):
            for key, v in sorted(out["a"][n][cell].items()):
                print(f"{n:10s} {cell:3s} {key:28s} n {v['n']:5d} lag1 {v['lag1_acf']:+.3f} p {v['lag1_p']:.3f} "
                      f"| acf min pc {v['acf_min_pcorr']:.3f} @ {v['acf_best_lag']:2d} | spec min pc "
                      f"{v['spec_min_pcorr']:.3f} @ {v['spec_best_period']:2d}")
    for n, d in out["b1"].items():
        for cell, v in d.items():
            print("b1", n, cell, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in v.items()})
    print("b2", b2)
    print("b3 min p", b3["min_p"], "block3 min p", b3["block3_min_p"])


if __name__ == "__main__":
    main()
