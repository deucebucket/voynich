#!/usr/bin/env python3
"""Round 171 engine: pooled in-line-minus-break step on the round-126 collider-immune statistic P
(and the attestation statistic W), page-cluster bootstrap, planted-step machinery.

P and W definitions are those of scripts126/common126.py (mi_int, AttestationIndex semantics).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import collections
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts126"))
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import common126 as C126  # noqa: E402
import lib10 as L  # noqa: E402

RES = BASE / "results171"
RES.mkdir(exist_ok=True)
C126.RES = RES  # junction cache goes to results171, not results126
mi_int = C126.mi_int


# ----------------------------------------------------------------- junction records
# A junction record: dict(page, pen, sec, wl, wr) with wl/wr tuples of units.
def mk(page, wl, wr):
    wl, wr = tuple(wl), tuple(wr)
    return {"page": page, "wl": wl, "wr": wr,
            "pen": wl[-2] if len(wl) >= 2 else "_", "sec": wr[1] if len(wr) >= 2 else "_"}


def text_junctions(tokens, only_certain=True):
    """Arm 2: from a token list (lib10 format). Returns (inline, brk), each a list of records
    with an extra key hd/cu taken from the LEFT token."""
    inl, brk = [], []
    for a, b in zip(tokens, tokens[1:]):
        if b.get("brk") or a["pg"] != b["pg"]:
            continue
        if a["ln"] == b["ln"]:
            if only_certain and a.get("sa", "certain") != "certain":
                continue
            r = mk(a["pg"], a["u"], b["u"])
            r["cu"], r["hd"] = a.get("cu"), a.get("hd")
            inl.append(r)
        elif a["lf"] and b["li"]:
            r = mk(a["pg"], a["u"], b["u"])
            r["cu"], r["hd"] = a.get("cu"), a.get("hd")
            brk.append(r)
    return inl, brk


def arm1_junctions():
    data = C126.load_or_build_cache()
    inl, brk = [], []
    for r in data["voynich_recs"]:
        if r["lab"] == "S" and not r["joined"]:
            q = mk(r["page"], r["wl"], r["wr"]); q["cu"], q["hd"] = r.get("cu"), r.get("hd"); inl.append(q)
    for r in data["voynich_brk"]:
        q = mk(r["page"], r["wl"], r["wr"]); q["cu"], q["hd"] = r.get("cu"), r.get("hd"); brk.append(q)
    return inl, brk


# ----------------------------------------------------------------- statistics
def encode(vals):
    d = {}
    return np.array([d.setdefault(v, len(d)) for v in vals], dtype=np.int64), max(1, len(d))


class Att:
    """Leave-one-page-out attestation index over a reference in-line set (C126.AttestationIndex semantics)."""
    def __init__(self, ref_inline):
        self.tot = collections.Counter()
        self.per = collections.defaultdict(collections.Counter)
        for r in ref_inline:
            k = (r["wl"], r["wr"])
            self.tot[k] += 1
            self.per[r["page"]][k] += 1

    def ok(self, pg, wl, wr):
        k = (wl, wr)
        return 1.0 if self.tot.get(k, 0) - self.per[pg].get(k, 0) >= 1 else 0.0


class PageSet:
    """A junction set grouped by page: per-page P code arrays and per-page exact W excess numerators."""
    def __init__(self, recs, att, pen_codes, sec_codes):
        by = collections.defaultdict(list)
        for i, r in enumerate(recs):
            by[r["page"]].append(i)
        self.pages = sorted(by)
        self.pen = {}
        self.sec = {}
        self.wnum = {}
        self.wm = {}
        self.k = {}
        for pg in self.pages:
            ix = by[pg]
            self.pen[pg] = np.array([pen_codes[recs[i]["pen"]] for i in ix], dtype=np.int64)
            self.sec[pg] = np.array([sec_codes[recs[i]["sec"]] for i in ix], dtype=np.int64)
            k = len(ix)
            self.k[pg] = k
            if att is None or k < 2:
                self.wnum[pg] = 0.0
            else:
                wl = [recs[i]["wl"] for i in ix]
                wr = [recs[i]["wr"] for i in ix]
                wm = np.array([[att.ok(pg, wl[a], wr[b]) for b in range(k)] for a in range(k)], dtype=np.float64)
                self.wm[pg] = wm
                self.wnum[pg] = float(np.trace(wm) - wm.sum() / k)  # exact: obs trace minus its permutation expectation
        self.n = sum(self.k.values())


def _cat(ps, pages):
    pen = np.concatenate([ps.pen[p] for p in pages]) if pages else np.zeros(0, np.int64)
    sec = np.concatenate([ps.sec[p] for p in pages]) if pages else np.zeros(0, np.int64)
    # block id = the ORIGINAL page, so duplicate copies from a bootstrap resample share one permutation block
    pid = {p: j for j, p in enumerate(sorted(set(pages)))}
    blk = np.concatenate([np.full(ps.k[p], pid[p], np.int64) for p in pages]) if pages else np.zeros(0, np.int64)
    return pen, sec, blk


def p_excess_arrays(pen, sec, blk, npen, nsec, rng, R):
    """Observed MI minus the mean MI under within-block permutation of sec. Returns (obs, null_vals)."""
    if len(pen) < 5:
        return 0.0, np.zeros(R)
    obs = mi_int(pen, sec, npen, nsec)
    nv = np.empty(R)
    for i in range(R):
        order = np.lexsort((rng.random(len(blk)), blk))
        nv[i] = mi_int(pen, sec[order], npen, nsec)
    return obs, nv


def p_obs_test(ps, npen, nsec, seed, R=499):
    pen, sec, blk = _cat(ps, ps.pages)
    rng = np.random.default_rng(seed)
    obs, nv = p_excess_arrays(pen, sec, blk, npen, nsec, rng, R)
    mu, sd = float(nv.mean()), float(nv.std(ddof=1)) if R > 1 else 0.0
    return {"n": int(len(pen)), "obs": float(obs), "null_mean": mu, "null_sd": sd, "excess": float(obs - mu),
            "z": float((obs - mu) / sd) if sd > 0 else 0.0,
            "ratio": float(obs / mu) if mu > 0 else None,
            "p": float((1 + int((nv >= obs - 1e-12).sum())) / (R + 1))}


def w_obs_test(ps, seed, R=499):
    """Observed W excess against within-page right-word permutations (matrices precomputed)."""
    rng = np.random.default_rng(seed)
    pgs = [p for p in ps.pages if p in ps.wm]
    n = ps.n
    obs = sum(float(np.trace(ps.wm[p])) for p in pgs) / n
    nv = np.empty(R)
    for i in range(R):
        t = 0.0
        for p in pgs:
            k = ps.k[p]
            t += ps.wm[p][np.arange(k), rng.permutation(k)].sum()
        nv[i] = t / n
    mu, sd = float(nv.mean()), float(nv.std(ddof=1))
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd, "excess": float(obs - mu),
            "z": float((obs - mu) / sd) if sd > 0 else 0.0,
            "p": float((1 + int((nv >= obs - 1e-12).sum())) / (R + 1))}


def w_excess(ps, pages=None):
    pages = ps.pages if pages is None else pages
    n = sum(ps.k[p] for p in pages)
    return (sum(ps.wnum[p] for p in pages) / n) if n else 0.0


def step_bootstrap(pin, pbk, npen, nsec, n_boot=600, R=12, seed=1):
    """Page-cluster half-sampling interval for step = excess(in-line) - excess(break), for P and for W.
    A with-replacement page bootstrap duplicates pages, which inflates the plug-in MI above what a
    within-page permutation null can reproduce (checked in round 171: the bootstrap mean sat 0.05-0.1 bits
    off the observed value), so pages are drawn WITHOUT replacement, half of them per replicate. For m = n/2 the
    variance of the half-sample estimate equals the variance of the full-sample estimate (finite-population
    factor 1/m - 1/n = 1/n), so the sd of the replicate steps is the standard error of the full step.
    Interval = observed step +- 1.96 sd. The half-sample means are reported to show absence of bias."""
    rng = np.random.default_rng(seed)
    allp = sorted(set(pin.pages) | set(pbk.pages))
    m = len(allp) // 2
    out_p, out_w, out_in, out_bk = [], [], [], []
    for _ in range(n_boot):
        samp = [allp[i] for i in rng.choice(len(allp), m, replace=False)]
        vals = {}
        for nm, ps in (("in", pin), ("bk", pbk)):
            pages = [p for p in samp if p in ps.k]
            pen, sec, blk = _cat(ps, pages)
            obs, nv = p_excess_arrays(pen, sec, blk, npen, nsec, rng, R)
            vals[nm] = (float(obs - nv.mean()) if len(pen) >= 5 else 0.0, w_excess(ps, pages) if pages else 0.0)
        out_in.append(vals["in"][0]); out_bk.append(vals["bk"][0])
        out_p.append(vals["in"][0] - vals["bk"][0])
        out_w.append(vals["in"][1] - vals["bk"][1])
    return {"sd_step_P": float(np.std(out_p, ddof=1)), "sd_step_W": float(np.std(out_w, ddof=1)),
            "sd_in_P": float(np.std(out_in, ddof=1)), "sd_brk_P": float(np.std(out_bk, ddof=1)),
            "half_mean_step_P": float(np.mean(out_p)), "half_mean_in_P": float(np.mean(out_in)),
            "half_mean_brk_P": float(np.mean(out_bk)), "half_mean_step_W": float(np.mean(out_w))}


def analyse(inl, brk, att, seed=7, n_boot=600, R_obs=499, R_boot=12):
    """Full pooled analysis of one stratum. Codes are built jointly on in-line + break so both sets share an alphabet."""
    _, npen = encode([r["pen"] for r in inl + brk])
    pen_codes = {}
    for r in inl + brk:
        pen_codes.setdefault(r["pen"], len(pen_codes))
    sec_codes = {}
    for r in inl + brk:
        sec_codes.setdefault(r["sec"], len(sec_codes))
    npen, nsec = max(1, len(pen_codes)), max(1, len(sec_codes))
    pin = PageSet(inl, att, pen_codes, sec_codes)
    pbk = PageSet(brk, att, pen_codes, sec_codes)
    out = {"n_inline": pin.n, "n_break": pbk.n, "n_pages_inline": len(pin.pages), "n_pages_break": len(pbk.pages)}
    if pin.n < 30 or pbk.n < 30:
        out["na"] = True
        return out
    out["na"] = False
    out["P_inline"] = p_obs_test(pin, npen, nsec, seed, R_obs)
    out["P_break"] = p_obs_test(pbk, npen, nsec, seed + 1, R_obs)
    out["W_inline"] = w_obs_test(pin, seed + 3, R_obs)
    out["W_break"] = w_obs_test(pbk, seed + 4, R_obs)
    out["W_inline_excess"] = w_excess(pin)
    out["W_break_excess"] = w_excess(pbk)
    out["step_P"] = out["P_inline"]["excess"] - out["P_break"]["excess"]
    out["step_W"] = out["W_inline_excess"] - out["W_break_excess"]
    if n_boot:
        out.update(step_bootstrap(pin, pbk, npen, nsec, n_boot=n_boot, R=R_boot, seed=seed + 2))
        out["step_P_ci"] = [out["step_P"] - 1.96 * out["sd_step_P"], out["step_P"] + 1.96 * out["sd_step_P"]]
        out["step_W_ci"] = [out["step_W"] - 1.96 * out["sd_step_W"], out["step_W"] + 1.96 * out["sd_step_W"]]
        out["rule_step_P"] = bool(out["step_P_ci"][0] > 0 and out["P_break"]["p"] >= 0.05 and out["P_inline"]["p"] < 0.05)
        out["rule_step_W"] = bool(out["step_W_ci"][0] > 0 and out["W_break"]["p"] >= 0.05 and out["W_inline"]["p"] < 0.05)
    return out


# ----------------------------------------------------------------- shuffles and plants
def shuffle_right(recs, rng):
    """Within-page permutation of the right-hand words (the round-126 null)."""
    by = collections.defaultdict(list)
    for i, r in enumerate(recs):
        by[r["page"]].append(i)
    out = [None] * len(recs)
    for ix in by.values():
        perm = ix[:]
        rng.shuffle(perm)
        for i, j in zip(ix, perm):
            out[i] = mk(recs[i]["page"], recs[i]["wl"], recs[j]["wr"])
            for key in ("cu", "hd"):
                if key in recs[i]:
                    out[i][key] = recs[i][key]
    return out


class Planter:
    """Plants dependence into the in-line set only.
    P-plant: with prob q the right word is redrawn from a real word whose second unit is sampled from the
    empirical conditional of (second unit | penultimate unit) of a reference in-line set (Currier B).
    W-plant: with prob q the whole pair is replaced by a real in-line pair from another page of the reference."""
    def __init__(self, ref_inline):
        self.cond = collections.defaultdict(list)
        self.by_sec = collections.defaultdict(list)
        self.pairs = [(r["page"], r["wl"], r["wr"]) for r in ref_inline]
        for r in ref_inline:
            self.cond[r["pen"]].append(r["sec"])
            self.by_sec[r["sec"]].append(r["wr"])

    def plant_p(self, recs, q, rng):
        out = []
        for r in recs:
            r2 = r
            if rng.random() < q:
                c = self.cond.get(r["pen"])
                if c:
                    s = c[rng.randrange(len(c))]
                    wr = self.by_sec[s][rng.randrange(len(self.by_sec[s]))]
                    r2 = mk(r["page"], r["wl"], wr)
                    for key in ("cu", "hd"):
                        if key in r:
                            r2[key] = r[key]
            out.append(r2)
        return out

    def plant_w(self, recs, q, rng):
        out = []
        for r in recs:
            r2 = r
            if rng.random() < q:
                for _ in range(20):
                    pg, wl, wr = self.pairs[rng.randrange(len(self.pairs))]
                    if pg != r["page"]:
                        r2 = mk(r["page"], wl, wr)
                        for key in ("cu", "hd"):
                            if key in r:
                                r2[key] = r[key]
                        break
            out.append(r2)
        return out
