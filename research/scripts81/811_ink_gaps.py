#!/usr/bin/env python3
"""Round 81 (prereg scripts81/PREREG81_INK_SPACES.md, issue #326): are the word-end spaces in the ink?

Pixel gaps between consecutive round-22 image glyph pieces, aligned to corpus 10b with word spaces
removed from both sides (so neither space labels nor gaps enter the alignment).  Junction labels
S (certain space), U (uncertain comma space), N (inside a word), D (ZL drawing gap <->).

Q1 bimodality of image-only gaps (GMM 1 vs 2, Ashman's D, label-free threshold)
Q2 gaps after final-class glyphs: S vs N per class, spaces after F vs after non-F, issue AUCs
Q3 transcriber disagreement (ZL uncertain, RF1b, v101)
Q4 ink-based boundary F1 (threshold fitted on half the pages) and K43 (one-glyph rule) on ink
Controls: Ollanta 1875 print (round 15/22) clean, degraded to Voynich-level alignment noise, and
with planted habit spaces; negatives: within-line label permutation, fake boundaries at random
word-internal positions.

Out: results81/ink_gaps.json, results81/gaps.png
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "3"
import collections
import json
import math
import pathlib
import random
import re
import sys
from multiprocessing import Pool

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "tools"))
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts22"))
from glyphs import align  # noqa: E402
import lib10 as L  # noqa: E402

R22 = BASE / "results22"
OUT = BASE / "results81"
SRC = BASE / "ledger" / "sources" / "voynich_nu_transliterations"
OLL = BASE / "data15" / "raw" / "americas_scans" / "ollanta_1875"
OLL_PAGES = ["0090", "0114", "0120", "0130"]
SEED = 20261121
N_NULL = 30
N_SPLITS = 10
SPLIT = {"qo": ["q", "o"], "pch": ["p", "ch"], "tch": ["t", "ch"], "fch": ["f", "ch"], "dch": ["d", "ch"], "sch": ["s", "ch"]}
JOINED = -1.0


def written(units):
    out = []
    for u in units:
        out += SPLIT.get(u, [u])
    return out


# ------------------------------------------------------------------ statistics
def auc(pos, neg):
    """P(pos > neg) + 0.5 P(tie), Mann-Whitney."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return None
    allv = np.concatenate([pos, neg])
    order = allv.argsort(kind="mergesort")
    ranks = np.empty(len(allv))
    sv = allv[order]
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    rp = ranks[:len(pos)].sum()
    return float((rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def f1(pred, true):
    pred, true = np.asarray(pred, bool), np.asarray(true, bool)
    tp = (pred & true).sum()
    p = tp / max(pred.sum(), 1)
    r = tp / max(true.sum(), 1)
    return float(2 * p * r / (p + r)) if p + r > 0 else 0.0


def best_threshold(g, y):
    """Threshold on g maximising F1 of g > t against y."""
    g, y = np.asarray(g, float), np.asarray(y, bool)
    cand = np.unique(np.quantile(g, np.linspace(0.02, 0.98, 193)))
    best = (-1, None)
    for t in cand:
        s = f1(g > t, y)
        if s > best[0]:
            best = (s, float(t))
    return best[1], best[0]


def nullstat(real, vals):
    vals = np.asarray([v for v in vals if v is not None], float)
    mu, sd = float(vals.mean()), float(vals.std(ddof=1))
    return dict(real=real, null_mean=mu, null_sd=sd, z=(real - mu) / sd if sd > 0 else None,
                ratio=real / mu if mu else None, n_seeds=len(vals))


def gmm_fit(x):
    from sklearn.mixture import GaussianMixture
    x = np.clip(np.asarray(x, float), -1, 6).reshape(-1, 1)
    g1 = GaussianMixture(1, random_state=SEED).fit(x)
    g2 = GaussianMixture(2, n_init=10, random_state=SEED).fit(x)
    mu = g2.means_.ravel()
    sd = np.sqrt(g2.covariances_.ravel())
    w = g2.weights_.ravel()
    o = mu.argsort()
    mu, sd, w = mu[o], sd[o], w[o]
    grid = np.linspace(mu[0], mu[1], 2001)
    pdf = lambda k: w[k] * np.exp(-0.5 * ((grid - mu[k]) / sd[k]) ** 2) / sd[k]
    diff = pdf(0) - pdf(1)
    idx = np.where(np.diff(np.sign(diff)) != 0)[0]
    theta = float(grid[idx[0]]) if len(idx) else float((mu[0] + mu[1]) / 2)
    return dict(n=int(len(x)), dbic_per_1000=float((g1.bic(x) - g2.bic(x)) / len(x) * 1000),
                means=mu.tolist(), sds=sd.tolist(), weights=w.tolist(),
                ashman_d=float(math.sqrt(2) * abs(mu[1] - mu[0]) / math.sqrt(sd[0] ** 2 + sd[1] ** 2)),
                theta_gmm=theta)


# ------------------------------------------------------------------ alignment helpers
def owners(ops, nb):
    """ops from align._dp over (a, b); returns for each b index the (first, last) a index, or None."""
    own = [None] * nb
    i = j = 0
    for ca, ub in ops:
        for t in range(len(ub)):
            own[j + t] = (i, i + len(ca) - 1) if ca else None
        i += len(ca)
        j += len(ub)
    return own


def op_index(ops, nb):
    """For each b index: (op number, len(ca), len(ub), ca)."""
    out = [None] * nb
    j = 0
    for k, (ca, ub) in enumerate(ops):
        for t in range(len(ub)):
            out[j + t] = (k, len(ca), len(ub), ca)
        j += len(ub)
    return out


def train_m2m(pairs):
    """pairs: [(a sequence, b sequence)] without spaces."""
    return align.M2M().train([([list(a)], [list(b)]) for a, b in pairs], iters=5)


# ------------------------------------------------------------------ junction building
def line_pieces(ln):
    pcs = []
    for w in ln["words"]:
        for g in w["glyphs"]:
            pcs.append((g["cls"], g["box"]))
    return pcs


def build_junctions(lines, model, labels):
    """lines: list of dict(key, pieces, units, jlab (len(units)-1), meta).  Returns junction records."""
    recs = []
    for ln in lines:
        a = [c for c, _ in ln["pieces"]]
        b = ln["units"]
        if not a or len(b) < 2:
            continue
        ops = model.align(a, b)
        own = owners(ops, len(b))
        opi = op_index(ops, len(b))
        boxes = [bx for _, bx in ln["pieces"]]
        widths = [bx[2] - bx[0] for bx in boxes]
        medw = float(np.median(widths)) if widths else 1.0
        gaps = [boxes[i + 1][0] - boxes[i][2] for i in range(len(boxes) - 1)]
        for j in range(len(b) - 1):
            if own[j] is None or own[j + 1] is None:
                continue
            le, ri = own[j][1], own[j + 1][0]
            if ri <= le:
                g = JOINED
                gpx = JOINED
            else:
                gpx = float(max(gaps[le:ri]))
                g = gpx / medw
            anch = False
            o1, o2 = opi[j], opi[j + 1]
            if o1[1] == 1 and o1[2] == 1 and o2[1] == 1 and o2[2] == 1:
                l1 = labels.get(o1[3][0])
                l2 = labels.get(o2[3][0])
                anch = bool(l1 and l2 and l1[0] == (b[j],) and l2[0] == (b[j + 1],))
            recs.append(dict(key=ln["key"], page=ln["key"][0], j=j, left=b[j], right=b[j + 1], lab=ln["jlab"][j],
                             g=g, gpx=gpx, joined=g == JOINED, anch=anch, **ln.get("meta", {}),
                             **{k: v[j] for k, v in ln.get("other", {}).items()}))
    return recs


def all_piece_gaps(lines):
    out = []
    for ln in lines:
        boxes = [bx for _, bx in ln["pieces"]]
        if len(boxes) < 2:
            continue
        medw = float(np.median([bx[2] - bx[0] for bx in boxes]))
        out += [(boxes[i + 1][0] - boxes[i][2]) / medw for i in range(len(boxes) - 1)]
    return out


# ------------------------------------------------------------------ Voynich data
def ivtff_rows(fname):
    rx = re.compile(r"<(f[0-9]+[rv][0-9]*)\.([0-9a-z]+),([^>]*)>\s*(.*)")
    rows = {}
    for line in open(SRC / fname, encoding="latin-1"):
        m = rx.match(line.rstrip("\r\n"))
        if m:
            rows[f"{m.group(1)}:{m.group(2)}"] = m.group(4)
    return rows


def ivtff_words(raw):
    """-> list of (word, separator after) with separator in '.', ',', '|' (drawing gap), None (end)."""
    t = raw.replace("<->", "|")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    parts = re.split(r"([.,|])", t)
    out = []
    for p in parts:
        if p in (".", ",", "|"):
            if out and out[-1][1] is None:
                out[-1] = (out[-1][0], p)
        elif p.strip():
            out.append((p.strip(), None))
    return out


def lev_ops(a, b):
    n, m = len(a), len(b)
    D = np.zeros((n + 1, m + 1), int)
    D[:, 0] = range(n + 1)
    D[0, :] = range(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    pairs = {}
    i, j = n, m
    while i and j:
        if D[i, j] == D[i - 1, j - 1] + (a[i - 1] != b[j - 1]):
            pairs[j - 1] = i - 1        # b index -> a index
            i, j = i - 1, j - 1
        elif D[i, j] == D[i - 1, j] + 1:
            i -= 1
        else:
            j -= 1
    return pairs


def project_other(zl_units, other_units, other_sep_after, mapping):
    """mapping: zl index -> other index (aligned 1:1 or chunk-first/last).  Returns label per ZL junction."""
    out = []
    for j in range(len(zl_units) - 1):
        r1, r2 = mapping.get(j), mapping.get(j + 1)
        if r1 is None or r2 is None or r2 != r1 + 1:
            out.append(None)
            continue
        s = other_sep_after[r1]
        out.append("S" if s in (".", "|") else "U" if s == "," else "N")
    return out


def voynich_lines():
    tr = json.loads((R22 / "transcription_auto.json").read_text())
    refj = json.loads((R22 / "reference.json").read_text())
    toks = collections.defaultdict(list)
    for t in L.load_corpus("voynich_running", version="10b"):
        toks[t["ln"]].append(t)
    zl = ivtff_rows("ZL3b-n.txt")
    rf = ivtff_rows("RF1b-e.txt")
    gc = ivtff_rows("GC2a-n.txt")
    lines, gc_pairs, stats = [], [], collections.Counter()
    for pg in tr["pages"]:
        for ln in pg["lines"]:
            lid = ln["line"]
            key = (pg["page"], lid)
            rk = f"{pg['page']}|{lid}"
            if rk not in refj["lines"]:
                continue
            words = refj["lines"][rk]
            tk = toks[lid]
            if len(tk) != len(words):
                stats["token_mismatch"] += 1
                continue
            units, jlab = [], []
            for wi, w in enumerate(words):
                for ui, u in enumerate(w):
                    units.append(u)
                    if ui < len(w) - 1:
                        jlab.append("N")
                if wi < len(words) - 1:
                    jlab.append("S" if tk[wi]["sa"] == "certain" else "U" if tk[wi]["sa"] == "uncertain" else "S")
            # drawing gaps from ZL raw
            zw = ivtff_words(zl.get(lid, ""))
            if len(zw) == len(words):
                pos = -1
                for wi, w in enumerate(words[:-1]):
                    pos += len(w)
                    if zw[wi][1] == "|":
                        jlab[pos] = "D"
            else:
                stats["zl_wordcount_mismatch"] += 1
            other = {}
            # RF1b
            rw = ivtff_words(rf.get(lid, ""))
            if rw:
                ru, rsep = [], []
                for w, s in rw:
                    u = written(L.tokenize(w, "10b"))
                    ru += u
                    rsep += [None] * (len(u) - 1) + [s]
                mp = lev_ops(ru, units)
                other["rf"] = project_other(units, ru, rsep, mp)
            else:
                other["rf"] = [None] * (len(units) - 1)
            gw = ivtff_words(gc.get(lid, ""))
            gu, gsep = [], []
            for w, s in gw:
                gu += list(w)
                gsep += [None] * (len(w) - 1) + [s]
            lines.append(dict(key=key, pieces=line_pieces(ln), units=units, jlab=jlab, other=other,
                              meta=dict(hd=refj["meta"][lid]["hd"], cu=refj["meta"][lid]["cu"], se=refj["meta"][lid]["se"]),
                              gc=(gu, gsep)))
    # v101 projection through the M2M aligner (different alphabet), spaces removed
    keep = [l for l in lines if l["gc"][0]]
    m = train_m2m([(l["gc"][0], l["units"]) for l in keep])
    for l in lines:
        gu, gsep = l["gc"]
        if not gu:
            l["other"]["gc"] = [None] * (len(l["units"]) - 1)
            continue
        own = owners(m.align(gu, l["units"]), len(l["units"]))
        mapping = {}
        for j, o in enumerate(own):
            if o is not None:
                mapping[j] = o
        lab = []
        for j in range(len(l["units"]) - 1):
            o1, o2 = mapping.get(j), mapping.get(j + 1)
            if o1 is None or o2 is None or o2[0] != o1[1] + 1:
                lab.append(None)
                continue
            s = gsep[o1[1]]
            lab.append("S" if s in (".", "|") else "U" if s == "," else "N")
        l["other"]["gc"] = lab
    return lines, dict(stats)


def final_class():
    """Written units with P(space after | not line-final) > 0.5, corpus 10b running, S and U as spaces."""
    cnt, sp = collections.Counter(), collections.Counter()
    for t in L.load_corpus("voynich_running", version="10b"):
        u = written(t["u"])
        for i, x in enumerate(u[:-1]):
            cnt[x] += 1
        if not t["lf"]:
            cnt[u[-1]] += 1
            sp[u[-1]] += 1
    tab = {u: dict(n=cnt[u], p_space=sp[u] / cnt[u]) for u in cnt if cnt[u] >= 1}
    F = sorted(u for u, d in tab.items() if d["p_space"] > 0.5)
    return F, tab


# ------------------------------------------------------------------ print control data
def print_lines():
    trp = json.loads((R22 / "work" / "control_print" / "transcription_auto.json").read_text())
    import common22 as C
    auto = align.auto_lines(trp)
    pcs = {(str(pg["page"]), str(ln["line"])): line_pieces(ln) for pg in trp["pages"] for ln in pg["lines"]}
    lines = []
    for page in OLL_PAGES:
        keys = sorted((k for k in auto if k[0] == page), key=lambda k: int(k[1]))
        txt = (OLL / "ocr" / f"p{page}.txt").read_text().split("=====COL=====")[0]
        ol = [[list(w) for w in s.strip().split()] for s in txt.splitlines() if s.strip()]
        mt = C.match_lines([sum(len(w) for w in auto[k]) for k in keys], [sum(len(w) for w in l) for l in ol])
        for i, j in mt:
            words = ol[j]
            units, jlab = [], []
            for wi, w in enumerate(words):
                for ui, u in enumerate(w):
                    units.append(u)
                    if ui < len(w) - 1:
                        jlab.append("N")
                if wi < len(words) - 1:
                    jlab.append("S")
            lines.append(dict(key=keys[i], pieces=pcs[keys[i]], units=units, jlab=jlab, words=words))
    return lines


# ------------------------------------------------------------------ metric blocks
def gvals(recs, lab, cond=lambda r: True):
    return [r["g"] for r in recs if r["lab"] == lab and cond(r)]


def q4_f1(recs, seeds=N_SPLITS, onegly=True):
    """Ink F1 with threshold fitted on half the pages; one-glyph rule against transcription and ink."""
    recs = [r for r in recs if r["lab"] in ("S", "U", "N")]
    pages = sorted({r["page"] for r in recs})
    out = collections.defaultdict(list)
    thetas = []
    for s in range(seeds):
        rng = random.Random(SEED + s)
        pp = pages[:]
        rng.shuffle(pp)
        half = set(pp[:len(pp) // 2])
        for d in (0, 1):
            tr = [r for r in recs if (r["page"] in half) != bool(d)]
            te = [r for r in recs if (r["page"] in half) == bool(d)]
            gt = np.array([r["g"] for r in tr])
            yt = np.array([r["lab"] != "N" for r in tr])
            th, _ = best_threshold(gt, yt)
            thetas.append(th)
            ge = np.array([r["g"] for r in te])
            ye = np.array([r["lab"] != "N" for r in te])
            out["ink_f1"].append(f1(ge > th, ye))
            if onegly:
                inkt = gt > th
                c, bt, bi = collections.Counter(), collections.Counter(), collections.Counter()
                for r, yb, ib in zip(tr, yt, inkt):
                    c[r["left"]] += 1
                    bt[r["left"]] += yb
                    bi[r["left"]] += ib
                rt = {u for u in c if bt[u] / c[u] > 0.5}
                ri = {u for u in c if bi[u] / c[u] > 0.5}
                out["onegly_trans_f1"].append(f1([r["left"] in rt for r in te], ye))
                out["onegly_ink_f1"].append(f1([r["left"] in ri for r in te], ge > th))
                out["onegly_trans_rule_vs_ink_f1"].append(f1([r["left"] in rt for r in te], ge > th))
    res = {k: dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)), n_fits=len(v)) for k, v in out.items()}
    res["theta_median"] = float(np.median(thetas))
    res["theta_range"] = [float(min(thetas)), float(max(thetas))]
    return res


def neg_controls(recs, seeds=N_NULL):
    recs = [r for r in recs if r["lab"] in ("S", "U", "N")]
    byline = collections.defaultdict(list)
    for r in recs:
        byline[r["key"]].append(r)
    real = auc(gvals(recs, "S"), gvals(recs, "N"))
    perm, fake = [], []
    for s in range(seeds):
        rng = random.Random(SEED + 100 + s)
        pS, pN, fS, fN = [], [], [], []
        for key, rs in byline.items():
            labs = [r["lab"] for r in rs]
            rng.shuffle(labs)
            for r, l in zip(rs, labs):
                (pS if l == "S" else pN if l == "N" else []).append(r["g"])
            ns = sum(r["lab"] == "S" for r in rs)
            nn = [r for r in rs if r["lab"] == "N"]
            k = min(ns, len(nn) // 2)
            pick = set(rng.sample(range(len(nn)), k)) if k else set()
            for i, r in enumerate(nn):
                (fS if i in pick else fN).append(r["g"])
        perm.append(auc(pS, pN))
        fake.append(auc(fS, fN))
    return dict(auc_S_vs_N=real, label_permuted=nullstat(real, perm),
                fake_internal_boundaries=dict(mean=float(np.mean(fake)), sd=float(np.std(fake, ddof=1)), n_seeds=seeds))


def q2_block(recs, F):
    isF = lambda r: r["left"] in F
    notF = lambda r: r["left"] not in F
    out = dict(
        n=dict(S_F=len(gvals(recs, "S", isF)), N_F=len(gvals(recs, "N", isF)), S_nonF=len(gvals(recs, "S", notF)),
               N_nonF=len(gvals(recs, "N", notF)), U=len(gvals(recs, "U"))),
        auc_S_vs_N=auc(gvals(recs, "S"), gvals(recs, "N")),
        auc_S_vs_N_after_F=auc(gvals(recs, "S", isF), gvals(recs, "N", isF)),
        auc_S_vs_N_after_nonF=auc(gvals(recs, "S", notF), gvals(recs, "N", notF)),
        auc_FS=auc(gvals(recs, "S", isF), gvals(recs, "S", notF)),
        median=dict(S_F=_med(gvals(recs, "S", isF)), S_nonF=_med(gvals(recs, "S", notF)),
                    N_F=_med(gvals(recs, "N", isF)), N_nonF=_med(gvals(recs, "N", notF)),
                    S=_med(gvals(recs, "S")), U=_med(gvals(recs, "U")), N=_med(gvals(recs, "N"))),
        share_joined=dict(S=_share([r["joined"] for r in recs if r["lab"] == "S"]),
                          N=_share([r["joined"] for r in recs if r["lab"] == "N"])),
    )
    alljn = [r for r in recs if r["lab"] in ("S", "U", "N")]
    yF = [isF(r) for r in alljn]
    out["issue_auc_gap_to_F"] = auc([r["g"] for r, y in zip(alljn, yF) if y], [r["g"] for r, y in zip(alljn, yF) if not y])
    sp = [1.0 if r["lab"] != "N" else 0.0 for r in alljn]
    out["issue_auc_ceiling_transcription"] = auc([s for s, y in zip(sp, yF) if y], [s for s, y in zip(sp, yF) if not y])
    out["issue_auc_N_only_F_vs_nonF"] = auc(gvals(recs, "N", isF), gvals(recs, "N", notF))
    out["auc_U_vs_N"] = auc(gvals(recs, "U"), gvals(recs, "N"))
    out["auc_S_vs_U"] = auc(gvals(recs, "S"), gvals(recs, "U"))
    return out


def _med(v):
    return float(np.median(v)) if len(v) else None


def _share(v):
    return float(np.mean(v)) if len(v) else None


def per_unit(recs, nmin=30):
    by = collections.defaultdict(lambda: dict(S=[], N=[]))
    for r in recs:
        if r["lab"] in ("S", "N"):
            by[r["left"]][r["lab"]].append(r["g"])
    out = {}
    for u, d in by.items():
        if len(d["S"]) >= nmin and len(d["N"]) >= nmin:
            out[u] = dict(nS=len(d["S"]), nN=len(d["N"]), medS=_med(d["S"]), medN=_med(d["N"]), auc=auc(d["S"], d["N"]))
    return out


def unit_rank_corr(recs, theta, nmin=30):
    from scipy.stats import spearmanr
    c, bt, bi = collections.Counter(), collections.Counter(), collections.Counter()
    for r in recs:
        if r["lab"] not in ("S", "U", "N"):
            continue
        c[r["left"]] += 1
        bt[r["left"]] += r["lab"] != "N"
        bi[r["left"]] += r["g"] > theta
    us = sorted(u for u in c if c[u] >= nmin)
    pt = [bt[u] / c[u] for u in us]
    pi = [bi[u] / c[u] for u in us]
    rho, p = spearmanr(pt, pi)
    return dict(n_units=len(us), spearman=float(rho), p=float(p),
                units={u: dict(n=c[u], p_trans=bt[u] / c[u], p_ink=bi[u] / c[u]) for u in us})


def q3_block(recs, theta):
    def cls(r):
        out = []
        z, rf, gc = r["lab"], r.get("rf"), r.get("gc")
        b = lambda x: None if x is None else (x != "N")
        if z == "U":
            out.append("ZL_uncertain")
        if rf is not None and b(rf) != b(z):
            out.append("ZL_vs_RF1b_differ")
        if gc is not None and b(gc) != b(z):
            out.append("ZL_vs_v101_differ")
        if rf is not None and gc is not None:
            if z == "S" and rf == "S" and gc == "S":
                out.append("all_three_S")
            if z == "N" and rf == "N" and gc == "N":
                out.append("all_three_N")
        return out
    recs = [r for r in recs if r["lab"] in ("S", "U", "N")]
    groups = collections.defaultdict(list)
    for r in recs:
        for c in cls(r):
            groups[c].append(r)
    res = {c: dict(n=len(v), median_g=_med([r["g"] for r in v]), share_wide=_share([r["g"] > theta for r in v]))
           for c, v in groups.items()}
    # ZL vs RF1b differ, split by direction
    for name, key in (("rf", "RF1b"), ("gc", "v101")):
        for zl_sp in (True, False):
            v = [r for r in recs if r.get(name) is not None and (r[name] != "N") != (r["lab"] != "N") and (r["lab"] != "N") == zl_sp]
            res[f"ZL_{'space' if zl_sp else 'nospace'}_{key}_{'nospace' if zl_sp else 'space'}"] = dict(
                n=len(v), median_g=_med([r["g"] for r in v]), share_wide=_share([r["g"] > theta for r in v]))
    # majority vs minority among three binarized readings
    side = collections.Counter()
    by_minority = collections.Counter()
    for r in recs:
        if r.get("rf") is None or r.get("gc") is None:
            continue
        v = {"ZL": r["lab"] != "N", "RF1b": r["rf"] != "N", "v101": r["gc"] != "N"}
        if len(set(v.values())) == 1:
            continue
        maj = sum(v.values()) >= 2
        minority = [k for k, x in v.items() if x != maj][0]
        ink = r["g"] > theta
        side["majority" if ink == maj else "minority"] += 1
        by_minority[(minority, "ink_with_majority" if ink == maj else "ink_with_minority")] += 1
    res["one_differs"] = dict(n=sum(side.values()), ink_with_majority=side["majority"],
                              share_with_majority=side["majority"] / max(sum(side.values()), 1),
                              by_minority={f"{a}|{b}": v for (a, b), v in sorted(by_minority.items())})
    # U alone: share wide vs S and N
    return res


# ------------------------------------------------------------------ print control
def degrade_job(args):
    rate, seed, lines, classes, model_iters_check, wsizes = args
    _PRINT_WORDS.update(wsizes)
    rng = random.Random(seed)
    dl = []
    for l in lines:
        pcs = [((rng.choice(classes) if rng.random() < rate else c), bx) for c, bx in l["pieces"]]
        dl.append(dict(l, pieces=pcs))
    m = train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in dl])
    labels, _ = m.class_labels()
    recs = build_junctions(dl, m, labels)
    out = dict(rate=rate, seed=seed, auc_S_vs_N=auc(gvals(recs, "S"), gvals(recs, "N")), n=len(recs))
    out["ink_f1"] = q4_f1(recs, seeds=3, onegly=False)["ink_f1"]["mean"]
    if model_iters_check:
        # held-out decoding error as in round 22 (image words kept), to calibrate the rate
        auto = {l["key"]: _words_from(l, dl) for l in dl}
        ref = {l["key"]: l["words"] for l in dl}
        keys = sorted(auto)
        out["cer"] = align.heldout_error(auto, ref, keys, lambda k: k[0], folds=2, iters=5, seed=0)["cer"]
    return out


_PRINT_WORDS = {}


def _words_from(l, dl):
    sizes = _PRINT_WORDS[l["key"]]
    cl = [c for c, _ in l["pieces"]]
    out, i = [], 0
    for s in sizes:
        out.append(cl[i:i + s])
        i += s
    return out


def print_control():
    lines = print_lines()
    trp = json.loads((R22 / "work" / "control_print" / "transcription_auto.json").read_text())
    for pg in trp["pages"]:
        for ln in pg["lines"]:
            _PRINT_WORDS[(str(pg["page"]), str(ln["line"]))] = [len(w["glyphs"]) for w in ln["words"]]
    m = train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in lines])
    labels, _ = m.class_labels()
    recs = build_junctions(lines, m, labels)
    res = dict(n_lines=len(lines), n_junctions=len(recs),
               n=dict(S=len(gvals(recs, "S")), N=len(gvals(recs, "N"))),
               auc_S_vs_N=auc(gvals(recs, "S"), gvals(recs, "N")),
               auc_S_vs_N_anchored=auc(gvals([r for r in recs if r["anch"]], "S"), gvals([r for r in recs if r["anch"]], "N")),
               auc_S_vs_N_rawpx=auc([r["gpx"] for r in recs if r["lab"] == "S"], [r["gpx"] for r in recs if r["lab"] == "N"]),
               median=dict(S=_med(gvals(recs, "S")), N=_med(gvals(recs, "N"))))
    res["gmm_image_only"] = gmm_fit(all_piece_gaps(lines))
    res["q4"] = q4_f1(recs, onegly=False)
    tg = res["gmm_image_only"]["theta_gmm"]
    yy = [r["lab"] != "N" for r in recs]
    res["f1_theta_gmm_label_free"] = f1([r["g"] > tg for r in recs], yy)
    res["negatives"] = neg_controls(recs)
    # planted habit spaces: two letters with most word-final occurrences
    fin = collections.Counter(w[-1] for l in lines for w in l["words"])
    letters = [c for c, _ in fin.most_common() if c.isalpha()][:2]
    planted = []
    for l in lines:
        jl = list(l["jlab"])
        for j in range(len(jl)):
            if jl[j] == "N" and l["units"][j] in letters:
                jl[j] = "P"
        planted.append(dict(l, jlab=jl))
    precs = build_junctions(planted, m, labels)
    res["planted_habit"] = dict(letters=letters, n_planted=len(gvals(precs, "P")),
                                auc_real_S_vs_planted=auc(gvals(precs, "S"), gvals(precs, "P")),
                                median_planted=_med(gvals(precs, "P")))
    # degraded print: pick the class-replacement rate whose held-out error is nearest Voynich's 0.567
    classes = sorted({c for l in lines for c, _ in l["pieces"]})
    with Pool(3) as pool:
        cal = pool.map(degrade_job, [(r, SEED, lines, classes, True, _PRINT_WORDS) for r in (0.2, 0.35, 0.5, 0.65)])
        best = min(cal, key=lambda d: abs(d["cer"] - 0.567))
        deg = pool.map(degrade_job, [(best["rate"], SEED + 1 + s, lines, classes, False, _PRINT_WORDS) for s in range(10)])
    res["degraded"] = dict(calibration=cal, rate=best["rate"],
                           auc_S_vs_N=dict(mean=float(np.mean([d["auc_S_vs_N"] for d in deg])), sd=float(np.std([d["auc_S_vs_N"] for d in deg], ddof=1))),
                           ink_f1=dict(mean=float(np.mean([d["ink_f1"] for d in deg])), sd=float(np.std([d["ink_f1"] for d in deg], ddof=1))),
                           n_seeds=len(deg))
    return res, recs


# ------------------------------------------------------------------ main
def main():
    OUT.mkdir(exist_ok=True)
    res = dict(prereg="scripts81/PREREG81_INK_SPACES.md", seed=SEED)
    print("print control ...", flush=True)
    pres, precs = print_control()
    res["print_control"] = pres
    print(json.dumps({k: v for k, v in pres.items() if k not in ("q4", "degraded", "negatives", "gmm_image_only")}, default=float), flush=True)

    print("voynich lines ...", flush=True)
    F, ftab = final_class()
    res["final_class"] = dict(F=F, table={u: ftab[u] for u in sorted(ftab, key=lambda u: -ftab[u]["n"])[:40]})
    lines, st = voynich_lines()
    res["build_stats"] = st
    res["n_lines"] = len(lines)
    m = train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in lines])
    labels, _ = m.class_labels()
    recs = build_junctions(lines, m, labels)
    anch = [r for r in recs if r["anch"]]
    res["counts"] = dict(junctions_measured=len(recs), anchored=len(anch),
                         labels_all=dict(collections.Counter(r["lab"] for r in recs)),
                         labels_anchored=dict(collections.Counter(r["lab"] for r in anch)),
                         total_reference_junctions=sum(len(l["units"]) - 1 for l in lines))
    gaps_img = all_piece_gaps(lines)
    res["q1"] = gmm_fit(gaps_img)
    th_g = res["q1"]["theta_gmm"]
    for name, rs in (("all", recs), ("anchored", anch)):
        rs = [r for r in rs if r["lab"] != "D"]
        blk = dict(q2=q2_block(rs, F), per_unit=per_unit(rs), negatives=neg_controls(rs), q4=q4_f1(rs))
        blk["q1_U_between"] = dict(
            medians=dict(N=_med(gvals(rs, "N")), U=_med(gvals(rs, "U")), S=_med(gvals(rs, "S"))),
            share_above_theta_gmm=dict(N=_share([g > th_g for g in gvals(rs, "N")]), U=_share([g > th_g for g in gvals(rs, "U")]),
                                       S=_share([g > th_g for g in gvals(rs, "S")])))
        y = [r["lab"] != "N" for r in rs if r["lab"] in ("S", "U", "N")]
        blk["f1_theta_gmm_label_free"] = f1([r["g"] > th_g for r in rs if r["lab"] in ("S", "U", "N")], y)
        th = blk["q4"]["theta_median"]
        blk["unit_rank_corr"] = unit_rank_corr(rs, th)
        blk["q3"] = q3_block(rs, th)
        blk["rawpx"] = dict(auc_S_vs_N=auc([r["gpx"] for r in rs if r["lab"] == "S"], [r["gpx"] for r in rs if r["lab"] == "N"]),
                            auc_S_vs_N_after_F=auc([r["gpx"] for r in rs if r["lab"] == "S" and r["left"] in F],
                                                   [r["gpx"] for r in rs if r["lab"] == "N" and r["left"] in F]),
                            auc_S_vs_N_after_nonF=auc([r["gpx"] for r in rs if r["lab"] == "S" and r["left"] not in F],
                                                      [r["gpx"] for r in rs if r["lab"] == "N" and r["left"] not in F]))
        # per hand
        ph = {}
        for hd in sorted({r["hd"] for r in rs}):
            h = [r for r in rs if r["hd"] == hd]
            q = q2_block(h, F)
            yh = [r["lab"] != "N" for r in h if r["lab"] in ("S", "U", "N")]
            ph[hd] = dict(n_junctions=len(h), n_lines=len({r["key"] for r in h}), n=q["n"], auc_S_vs_N=q["auc_S_vs_N"],
                          auc_S_vs_N_after_F=q["auc_S_vs_N_after_F"], auc_S_vs_N_after_nonF=q["auc_S_vs_N_after_nonF"],
                          auc_FS=q["auc_FS"], issue_auc_gap_to_F=q["issue_auc_gap_to_F"],
                          ink_f1_at_global_theta=f1([r["g"] > th for r in h if r["lab"] in ("S", "U", "N")], yh))
        blk["per_hand"] = ph
        blk["drawing_gaps_D"] = dict(n=len([r for r in (recs if name == "all" else anch) if r["lab"] == "D"]),
                                     median_g=_med([r["g"] for r in (recs if name == "all" else anch) if r["lab"] == "D"]))
        res[name] = blk
        q = blk["q2"]
        print(name, "AUC S/N", round(q["auc_S_vs_N"], 3), "F", q["auc_S_vs_N_after_F"], "nonF", q["auc_S_vs_N_after_nonF"],
              "FS", q["auc_FS"], "issue", q["issue_auc_gap_to_F"], "ceil", q["issue_auc_ceiling_transcription"],
              "q4", {k: v for k, v in blk["q4"].items()}, flush=True)

    # verdict (anchored)
    pc = res["print_control"]
    gate = dict(print_auc=pc["auc_S_vs_N"] >= 0.90, print_f1=pc["q4"]["ink_f1"]["mean"] >= 0.85,
                print_dbic=pc["gmm_image_only"]["dbic_per_1000"] > 0,
                planted=pc["planted_habit"]["auc_real_S_vs_planted"] is not None and pc["planted_habit"]["auc_real_S_vs_planted"] >= 0.80)
    for name in ("print", "anchored"):
        ng = pc["negatives"] if name == "print" else res["anchored"]["negatives"]
        gate[f"{name}_perm_null"] = abs(ng["label_permuted"]["null_mean"] - 0.5) <= 0.03
        gate[f"{name}_fake_internal"] = abs(ng["fake_internal_boundaries"]["mean"] - 0.5) <= 0.03
    a = res["anchored"]
    q = a["q2"]
    ub = a["q1_U_between"]
    u_between = (ub["medians"]["N"] < ub["medians"]["U"] < ub["medians"]["S"]) and \
                (ub["share_above_theta_gmm"]["N"] < ub["share_above_theta_gmm"]["U"] < ub["share_above_theta_gmm"]["S"])
    A_ink = res["q1"]["dbic_per_1000"] > 0 and res["q1"]["ashman_d"] > 2 and q["issue_auc_gap_to_F"] >= 0.85 and u_between
    A_conv = q["issue_auc_gap_to_F"] <= 0.70 and (q["auc_S_vs_N_after_F"] <= 0.70 or q["auc_FS"] <= 0.35)
    B_ink = q["auc_S_vs_N_after_F"] >= 0.80 and q["auc_FS"] >= 0.40 and a["q4"]["onegly_ink_f1"]["mean"] >= 0.75
    B_conv = (q["auc_S_vs_N_after_F"] <= 0.70 and q["auc_S_vs_N_after_nonF"] >= 0.80) or q["auc_FS"] <= 0.35
    A = "in the ink" if A_ink else "convention" if A_conv else "mixed"
    B = "in the ink" if B_ink else "partly convention" if B_conv else "mixed"
    if not all(gate.values()):
        overall = "inconclusive (instrument)"
    elif A == "in the ink" and B == "in the ink":
        overall = "the word-end spaces are in the ink"
    elif A == "convention" or B == "partly convention":
        overall = "partly transcriber convention"
    else:
        overall = "mixed"
    res["verdict"] = dict(gate=gate, A=A, B=B, U_between=u_between, overall=overall,
                          degraded_print_reference=pc["degraded"]["auc_S_vs_N"])
    print("VERDICT", json.dumps(res["verdict"], default=float), flush=True)
    (OUT / "ink_gaps.json").write_text(json.dumps(res, indent=1, default=float))
    figure(gaps_img, res, recs, precs, F)


def figure(gaps_img, res, recs, precs, F):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    bins = np.linspace(-1, 4, 81)
    fig, ax = plt.subplots(2, 2, figsize=(12, 8.5))
    c = dict(S="#2b6cb0", N="#c05621", U="#6b46c1")
    a = ax[0, 0]
    a.hist(np.clip(gaps_img, -1, 4), bins=bins, color="#718096", density=True)
    q1 = res["q1"]
    x = np.linspace(-1, 4, 400)
    for k in range(2):
        a.plot(x, q1["weights"][k] * np.exp(-0.5 * ((x - q1["means"][k]) / q1["sds"][k]) ** 2) / (q1["sds"][k] * math.sqrt(2 * math.pi)), color="k", lw=1)
    a.axvline(q1["theta_gmm"], ls="--", color="k", lw=1)
    a.set_title(f"Voynich: all consecutive image-piece gaps (no transcription)\nAshman D {q1['ashman_d']:.2f}, label-free threshold {q1['theta_gmm']:.2f}")
    a.set_xlabel("gap / median piece width of the line")
    a = ax[0, 1]
    anch = [r for r in recs if r["anch"] and r["lab"] in ("S", "U", "N") and not r["joined"]]
    for lab in ("N", "U", "S"):
        a.hist(np.clip([r["g"] for r in anch if r["lab"] == lab], -1, 4), bins=bins, density=True, histtype="step", lw=1.6, color=c[lab],
               label={"S": "certain space (S)", "U": "uncertain space (U)", "N": "no space (N)"}[lab])
    a.legend()
    a.set_title("Voynich, anchored junctions, by ZL label (joined pieces omitted)")
    a.set_xlabel("gap / median piece width")
    a = ax[1, 0]
    for lab, isf, ls in (("S", True, "-"), ("N", True, "-"), ("S", False, ":"), ("N", False, ":")):
        v = [r["g"] for r in anch if r["lab"] == lab and (r["left"] in F) == isf]
        a.hist(np.clip(v, -1, 4), bins=bins, density=True, histtype="step", lw=1.6, ls=ls, color=c[lab],
               label=f"{lab} after {'final-class' if isf else 'other'} glyph (n {len(v)})")
    a.legend(fontsize=8)
    q = res["anchored"]["q2"]
    a.set_title(f"After final-class glyphs vs other glyphs\nAUC S vs N: F {q['auc_S_vs_N_after_F']:.2f}, other {q['auc_S_vs_N_after_nonF']:.2f}")
    a.set_xlabel("gap / median piece width")
    a = ax[1, 1]
    pr = [r for r in precs if not r["joined"]]
    for lab in ("N", "S"):
        a.hist(np.clip([r["g"] for r in pr if r["lab"] == lab], -1, 4), bins=bins, density=True, histtype="step", lw=1.6, color=c[lab],
               label={"S": "space", "N": "no space"}[lab])
    a.legend()
    pc = res["print_control"]
    a.set_title(f"Positive control: Ollanta 1875 print\nAUC S vs N {pc['auc_S_vs_N']:.2f}, ink F1 {pc['q4']['ink_f1']['mean']:.2f}")
    a.set_xlabel("gap / median piece width")
    fig.tight_layout()
    fig.savefig(OUT / "gaps.png", dpi=110)


if __name__ == "__main__":
    main()
