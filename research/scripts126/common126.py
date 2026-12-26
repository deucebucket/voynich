#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 126 shared alignment loader & statistical engine (issue #370).

Builds and caches word-enriched Round-81 ink-gap junction records for Voynich (90 pages)
and Ollanta 1875 print (4 pages), plus fast vectorized G, P, W, TWIN statistics.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import importlib.util
import json
import math
import pathlib
import sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()

for sub in ("tools", "scripts10", "scripts22", "scripts81", "scripts82"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L  # noqa: E402
if not (BASE / "data10/corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L.DATA = str(MAIN_REPO / "data10")

import common82 as C82  # noqa: E402

_spec81 = importlib.util.spec_from_file_location("r81", str(BASE / "scripts81/811_ink_gaps.py"))
R81 = importlib.util.module_from_spec(_spec81)
sys.modules["r81"] = R81
_spec81.loader.exec_module(R81)

# Point Round 81 Ollanta paths to MAIN_REPO when running inside worktree
if not (R81.R22 / "work/control_print/transcription_auto.json").exists():
    R81.R22 = MAIN_REPO / "results22"
if not (R81.OLL / "ocr").exists():
    R81.OLL = MAIN_REPO / "data15/raw/americas_scans/ollanta_1875"

RES = BASE / "results126"
RES.mkdir(exist_ok=True)


def build_word_junctions(lines, model, labels, is_voynich=True):
    """Build junction records enriched with full flanking words (w_left, w_right),
    penultimate/second units (pen_l, sec_r), word lengths, and line breaks (BRK)."""
    recs = []
    by_page_lines = collections.defaultdict(list)
    for ln in lines:
        a = [c for c, _ in ln["pieces"]]
        b = ln["units"]
        if not a or len(b) < 2:
            continue
        ops = model.align(a, b)
        own = R81.owners(ops, len(b))
        opi = R81.op_index(ops, len(b))
        boxes = [bx for _, bx in ln["pieces"]]
        widths = [bx[2] - bx[0] for bx in boxes]
        medw = float(np.median(widths)) if widths else 1.0
        gaps = [boxes[i + 1][0] - boxes[i][2] for i in range(len(boxes) - 1)]

        # Reconstruct words & unit->word mapping from jlab (boundary whenever jlab[j] != 'N')
        words = []
        w_starts = [0]
        for j, lb in enumerate(ln["jlab"]):
            if lb != "N":
                words.append(tuple(b[w_starts[-1]:j + 1]))
                w_starts.append(j + 1)
        words.append(tuple(b[w_starts[-1]:]))
        # Map boundary unit index j -> (left_word_idx, right_word_idx)
        w_end_to_wi = {}
        cur = 0
        for wi, w in enumerate(words):
            end_j = cur + len(w) - 1
            if wi < len(words) - 1:
                w_end_to_wi[end_j] = wi
            cur += len(w)

        pg = str(ln["key"][0])
        lid = str(ln["key"][1])
        by_page_lines[pg].append((lid, words, ln.get("meta", {})))

        for j in range(len(b) - 1):
            if own[j] is None or own[j + 1] is None:
                continue
            le, ri = own[j][1], own[j + 1][0]
            if ri <= le:
                g = R81.JOINED
            else:
                g = float(max(gaps[le:ri])) / medw
            anch = False
            o1, o2 = opi[j], opi[j + 1]
            if o1[1] == 1 and o1[2] == 1 and o2[1] == 1 and o2[2] == 1:
                l1 = labels.get(o1[3][0])
                l2 = labels.get(o2[3][0])
                anch = bool(l1 and l2 and l1[0] == (b[j],) and l2[0] == (b[j + 1],))

            lab = ln["jlab"][j]
            wi = w_end_to_wi.get(j)
            if wi is not None:
                wl = words[wi]
                wr = words[wi + 1]
            else:
                wl = (b[j],)
                wr = (b[j + 1],)
            pen_l = wl[-2] if len(wl) >= 2 else "_"
            sec_r = wr[1] if len(wr) >= 2 else "_"

            recs.append({
                "page": pg,
                "lid": lid,
                "j": j,
                "n_units": len(b),
                "lab": lab,
                "g": float(g),
                "joined": bool(g == R81.JOINED),
                "anch": anch,
                "left": b[j],
                "right": b[j + 1],
                "pen_l": pen_l,
                "sec_r": sec_r,
                "wl": list(wl),
                "wr": list(wr),
                "len_l": len(wl),
                "len_r": len(wr),
                "cu": ln.get("meta", {}).get("cu"),
                "se": ln.get("meta", {}).get("se"),
                "hd": ln.get("meta", {}).get("hd"),
            })

    # Build line-break (BRK) records on the exact same pages
    brk_recs = []
    for pg, lns in by_page_lines.items():
        # Sort by numeric line number if possible
        def lnum(item):
            s = item[0].split(":")[-1]
            m = "".join(ch for ch in s if ch.isdigit())
            return int(m) if m else 0
        lns_sorted = sorted(lns, key=lnum)
        for i in range(len(lns_sorted) - 1):
            lid1, w1, meta1 = lns_sorted[i]
            lid2, w2, _ = lns_sorted[i + 1]
            if not w1 or not w2:
                continue
            wl, wr = w1[-1], w2[0]
            brk_recs.append({
                "page": pg,
                "lid": f"{lid1}->{lid2}",
                "j": -1,
                "n_units": 0,
                "lab": "BRK",
                "g": 99.0,
                "joined": False,
                "anch": True,
                "left": wl[-1],
                "right": wr[0],
                "pen_l": wl[-2] if len(wl) >= 2 else "_",
                "sec_r": wr[1] if len(wr) >= 2 else "_",
                "wl": list(wl),
                "wr": list(wr),
                "len_l": len(wl),
                "len_r": len(wr),
                "cu": meta1.get("cu"),
                "se": meta1.get("se"),
                "hd": meta1.get("hd"),
            })
    return recs, brk_recs


def load_or_build_cache():
    cache_path = RES / "junctions_cache126.json"
    if cache_path.exists():
        return json.loads(cache_path.read_text())

    print("Building Round-81 aligned word-junction cache (Voynich 90pp + Ollanta 4pp)...", flush=True)
    v_lines, v_stats = R81.voynich_lines()
    vm = R81.train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in v_lines])
    v_labels, _ = vm.class_labels()
    v_recs, v_brk = build_word_junctions(v_lines, vm, v_labels, is_voynich=True)

    p_lines = R81.print_lines()
    pm = R81.train_m2m([([c for c, _ in l["pieces"]], l["units"]) for l in p_lines])
    p_labels, _ = pm.class_labels()
    p_recs, p_brk = build_word_junctions(p_lines, pm, p_labels, is_voynich=False)

    data = {
        "voynich_stats": v_stats,
        "voynich_recs": v_recs,
        "voynich_brk": v_brk,
        "ollanta_recs": p_recs,
        "ollanta_brk": p_brk,
    }
    cache_path.write_text(json.dumps(data))
    print(f"Cached Voynich ({len(v_recs)} junctions, {len(v_brk)} breaks) + Ollanta ({len(p_recs)} junctions, {len(p_brk)} breaks)", flush=True)
    return data


def residualize_gaps(recs):
    """Joint OLS additive flanking-glyph residualization: g_res = g - (mu + alpha_left + beta_right).
    Avoids the double-subtraction bug of naive (g - med_L - med_R + med_all) when left and right
    glyphs co-occur at narrow gaps (caught by PC-SPLIT in the blind controls pilot)."""
    n = len(recs)
    g = np.array([r["g"] for r in recs], dtype=np.float64)
    ls = sorted({r["left"] for r in recs})
    rs = sorted({r["right"] for r in recs})
    li = {u: k for k, u in enumerate(ls)}
    ri = {u: k for k, u in enumerate(rs)}
    p = 1 + len(ls) + len(rs)
    X = np.zeros((n, p), dtype=np.float64)
    X[:, 0] = 1.0
    for i, r in enumerate(recs):
        X[i, 1 + li[r["left"]]] = 1.0
        X[i, 1 + len(ls) + ri[r["right"]]] = 1.0
    # Tiny ridge (1e-6) on non-intercept columns for exact identifiability & stability
    XtX = X.T @ X
    reg = np.diag([0.0] + [1e-6] * (p - 1))
    beta = np.linalg.solve(XtX + reg, X.T @ g)
    return g - (X @ beta)


# ------------------------------------------------------------------ Fast Statistics Engine
def mi_int(x, y, nx, ny):
    c = np.bincount(x * ny + y, minlength=nx * ny).astype(np.float64)
    n = c.sum()
    if n == 0:
        return 0.0
    c = c.reshape(nx, ny) / n
    px = c.sum(axis=1, keepdims=True)
    py = c.sum(axis=0, keepdims=True)
    nz = c > 0
    return float((c[nz] * np.log2(c[nz] / (px @ py)[nz])).sum())


class AttestationIndex:
    """Leave-one-page-out word-pair attestation built from all ordinary S pairs."""
    def __init__(self, s_recs, n_stop=10):
        self.tot = collections.Counter()
        self.per_pg = collections.defaultdict(collections.Counter)
        wc = collections.Counter()
        for r in s_recs:
            wl, wr = tuple(r["wl"]), tuple(r["wr"])
            key = (wl, wr)
            self.tot[key] += 1
            self.per_pg[r["page"]][key] += 1
            wc[wl] += 1
            wc[wr] += 1
        self.stop = frozenset(w for w, _ in wc.most_common(n_stop))

    def is_attested(self, pg, wl, wr):
        key = (wl, wr)
        return 1.0 if (self.tot.get(key, 0) - self.per_pg[pg].get(key, 0)) >= 1 else 0.0

    def is_twin(self, wl, wr):
        if wl in self.stop or wr in self.stop:
            return 0.0
        if wl == wr:
            return 1.0
        return 1.0 if C82.ed1(wl, wr) else 0.0


def eval_bin_metrics(recs, att_idx, n_perm=399, seed=126):
    """Evaluate G, P, W (leave-one-page-out attested), and TWIN against within-page permutation."""
    n = len(recs)
    if n < 30:
        return {"n": n, "na": True}

    def enc(vals):
        d = {}
        arr = np.array([d.setdefault(v, len(d)) for v in vals], dtype=np.int64)
        return arr, max(1, len(d))

    gx, ngx = enc([r["left"] for r in recs])
    gy, ngy = enc([r["right"] for r in recs])
    px, npx = enc([r["pen_l"] for r in recs])
    py, npy = enc([r["sec_r"] for r in recs])
    pages = [r["page"] for r in recs]
    wls = [tuple(r["wl"]) for r in recs]
    wrs = [tuple(r["wr"]) for r in recs]

    # Group indices by page
    by_pg = collections.defaultdict(list)
    for i, pg in enumerate(pages):
        by_pg[pg].append(i)
    pg_blocks = [np.array(ix, dtype=np.int64) for ix in by_pg.values()]

    # Precompute within-page pairwise W and TWIN matrices for ultra-fast permutation!
    w_mats = []
    t_mats = []
    for blk in pg_blocks:
        k = len(blk)
        pg = pages[blk[0]]
        wm = np.zeros((k, k), dtype=np.float64)
        tm = np.zeros((k, k), dtype=np.float64)
        for a in range(k):
            wla = wls[blk[a]]
            for b in range(k):
                wrb = wrs[blk[b]]
                wm[a, b] = att_idx.is_attested(pg, wla, wrb)
                tm[a, b] = att_idx.is_twin(wla, wrb)
        w_mats.append(wm)
        t_mats.append(tm)

    obs_g = mi_int(gx, gy, ngx, ngy)
    obs_p = mi_int(px, py, npx, npy)
    obs_w = sum(float(np.trace(wm)) for wm in w_mats) / n
    obs_t = sum(float(np.trace(tm)) for tm in t_mats) / n

    rng = np.random.default_rng(seed)
    null_g = np.empty(n_perm, dtype=np.float64)
    null_p = np.empty(n_perm, dtype=np.float64)
    null_w = np.empty(n_perm, dtype=np.float64)
    null_t = np.empty(n_perm, dtype=np.float64)

    for r_i in range(n_perm):
        perm_idx = np.empty(n, dtype=np.int64)
        w_sum = 0.0
        t_sum = 0.0
        for blk, wm, tm in zip(pg_blocks, w_mats, t_mats):
            k = len(blk)
            if k == 1:
                perm_idx[blk[0]] = blk[0]
                w_sum += wm[0, 0]
                t_sum += tm[0, 0]
            else:
                ord_b = rng.permutation(k)
                perm_idx[blk] = blk[ord_b]
                idx_a = np.arange(k)
                w_sum += float(wm[idx_a, ord_b].sum())
                t_sum += float(tm[idx_a, ord_b].sum())
        null_g[r_i] = mi_int(gx, gy[perm_idx], ngx, ngy)
        null_p[r_i] = mi_int(px, py[perm_idx], npx, npy)
        null_w[r_i] = w_sum / n
        null_t[r_i] = t_sum / n

    def summ(obs, nv):
        mu = float(nv.mean())
        sd = float(nv.std(ddof=1))
        return {
            "obs": float(obs),
            "null_mean": mu,
            "null_sd": sd,
            "excess": float(obs - mu),
            "z": float((obs - mu) / sd) if sd > 0 else 0.0,
            "ratio": float(obs / mu) if mu > 0 else None,
            "p": float((1 + int((nv >= obs - 1e-12).sum())) / (n_perm + 1)),
        }

    return {
        "n": n,
        "na": False,
        "med_g": float(np.median([r["g"] for r in recs])),
        "G": summ(obs_g, null_g),
        "P": summ(obs_p, null_p),
        "W": summ(obs_w, null_w),
        "TWIN": summ(obs_t, null_t),
    }


def eval_5bin_curve(s_recs, scores, att_idx, n_perm=399, n_trend=299, seed=126):
    """Split s_recs into 5 equal quintiles by scores, evaluate G/P/W/TWIN per bin,
    and run within-line/within-page score permutation test for monotone decay Q1 > Q5."""
    n = len(s_recs)
    qs = np.quantile(scores, [0.2, 0.4, 0.6, 0.8])
    bin_id = np.digitize(scores, qs)  # 0..4
    bins = {}
    for b in range(5):
        sub = [r for r, bi in zip(s_recs, bin_id) if bi == b]
        bins[f"Q{b + 1}"] = eval_bin_metrics(sub, att_idx, n_perm=n_perm, seed=seed + b * 17)

    # Observed Q1 - Q5 excess and rank trend
    def extract_trend(bdict):
        out = {}
        for m in ("G", "P", "W", "TWIN"):
            excs = [bdict[f"Q{i + 1}"][m]["excess"] for i in range(5)]
            # Linear slope across bins 0..4 (negative = monotone decay with gap width!)
            xs = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
            slope = float(np.dot(xs, excs) / np.dot(xs, xs))
            out[m] = {
                "excess_by_bin": [round(v, 5) for v in excs],
                "q1_minus_q5": float(excs[0] - excs[4]),
                "slope": slope,
                "monotone_noninc": all(excs[i] >= excs[i + 1] - 1e-9 for i in range(4)),
            }
        return out

    obs_tr = extract_trend(bins)

    # Fast trend permutation test: permute scores within page (or line) and recompute Q1 - Q5 raw obs!
    # Note: because each bin has identical n (~N/5) and page mix under within-page score perm,
    # the null mean of each bin is invariant, so comparing obs_raw(Q1) - obs_raw(Q5) directly
    # is exact and 50x faster!
    def enc(vals):
        d = {}
        arr = np.array([d.setdefault(v, len(d)) for v in vals], dtype=np.int64)
        return arr, max(1, len(d))

    gx, ngx = enc([r["left"] for r in s_recs])
    gy, ngy = enc([r["right"] for r in s_recs])
    px, npx = enc([r["pen_l"] for r in s_recs])
    py, npy = enc([r["sec_r"] for r in s_recs])
    w_arr = np.array([att_idx.is_attested(r["page"], tuple(r["wl"]), tuple(r["wr"])) for r in s_recs], dtype=np.float64)
    t_arr = np.array([att_idx.is_twin(tuple(r["wl"]), tuple(r["wr"])) for r in s_recs], dtype=np.float64)

    by_pg = collections.defaultdict(list)
    for i, r in enumerate(s_recs):
        by_pg[r["page"]].append(i)
    pg_blocks = [np.array(ix, dtype=np.int64) for ix in by_pg.values()]

    def q1_q5_raw_diffs(bid):
        m0 = (bid == 0)
        m4 = (bid == 4)
        dg = mi_int(gx[m0], gy[m0], ngx, ngy) - mi_int(gx[m4], gy[m4], ngx, ngy)
        dp = mi_int(px[m0], py[m0], npx, npy) - mi_int(px[m4], py[m4], npx, npy)
        dw = float(w_arr[m0].mean() - w_arr[m4].mean())
        dt = float(t_arr[m0].mean() - t_arr[m4].mean())
        return dg, dp, dw, dt

    obs_raw_d = q1_q5_raw_diffs(bin_id)
    rng = np.random.default_rng(seed + 999)
    null_d = np.empty((n_trend, 4), dtype=np.float64)
    for k in range(n_trend):
        pb = bin_id.copy()
        for blk in pg_blocks:
            if len(blk) > 1:
                pb[blk] = bin_id[rng.permutation(blk)]
        null_d[k] = q1_q5_raw_diffs(pb)

    for idx_m, m in enumerate(("G", "P", "W", "TWIN")):
        nv = null_d[:, idx_m]
        o = obs_raw_d[idx_m]
        mu = float(nv.mean())
        sd = float(nv.std(ddof=1))
        obs_tr[m]["raw_q1_minus_q5"] = float(o)
        obs_tr[m]["perm_z_q1_gt_q5"] = float((o - mu) / sd) if sd > 0 else 0.0
        obs_tr[m]["perm_p_q1_gt_q5"] = float((1 + int((nv >= o - 1e-12).sum())) / (n_trend + 1))

    return {"bins": bins, "trend": obs_tr, "quintile_cuts": [float(x) for x in qs]}
