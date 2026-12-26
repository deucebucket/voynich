#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 123: Controls pilot for daiin as a terminator (issue #377).

Preregistration: scripts123/PREREG123_DAIIN_TERMINATOR.md
Runs ALL positive and negative controls BEFORE any real Voynich evaluation.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import bisect
import collections
import json
import math
import pathlib
import random
import sys
import time
import zlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts37", "scripts42", "scripts10"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L  # noqa: E402
import sim37  # noqa: E402

# Resolve gitignored data10 path from main repo if missing in worktree
if not (BASE / "data10/corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L.DATA = str(MAIN_REPO / "data10")

RES = BASE / "results123"
RES.mkdir(exist_ok=True)

PER_UNITS = ["#", "."]
PAR_UNITS = ["#", "|"]
PER_WORD = "#."
PAR_WORD = "#|"


def seed_of(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode()) & 0x7FFFFFFF


def split_first_unit(units, mode="dts"):
    """Split dch/tch/sch before any first-unit statistic (per issue #377)."""
    if not units:
        return "$"
    u0 = units[0]
    if mode == "dts" and u0 in ("dch", "tch", "sch"):
        return u0[0]
    if mode == "allch" and len(u0) == 3 and u0.endswith("ch"):
        return u0[0]
    return u0


def par_index(toks):
    P = collections.OrderedDict()
    for i, t in enumerate(toks):
        P.setdefault(t["par"], []).append(i)
    return [ix for ix in P.values() if toks[ix[0]]["pi"]]


def pos_classes(toks):
    """Exact disjoint positional class for every token (preserving OP, PF, LI, LF, MID)."""
    n = len(toks)
    pars = par_index(toks)
    is_op = np.zeros(n, dtype=bool)
    is_pf = np.zeros(n, dtype=bool)
    parof = np.full(n, -1, dtype=np.int64)
    for k, ix in enumerate(pars):
        is_op[ix[0]] = True
        is_pf[ix[-1]] = True
        parof[ix] = k
    is_li = np.array([bool(t["li"]) for t in toks], dtype=bool)
    is_lf = np.array([bool(t["lf"]) for t in toks], dtype=bool)
    cls = []
    for i in range(n):
        if is_op[i] and is_pf[i]:
            cls.append("OP_PF")
        elif is_op[i]:
            cls.append("OP")
        elif is_pf[i]:
            cls.append("PF")
        elif is_li[i] and is_lf[i]:
            cls.append("LI_LF")
        elif is_li[i]:
            cls.append("LI")
        elif is_lf[i]:
            cls.append("LF")
        else:
            cls.append("MID")
    is_mid = np.array([c == "MID" for c in cls], dtype=bool)
    return cls, parof, is_op, is_pf, is_li, is_lf, is_mid


def gaps_from_positions(pos_idx, parof):
    if len(pos_idx) < 3:
        return np.array([], dtype=np.int64)
    p1 = parof[pos_idx[1:]]
    p0 = parof[pos_idx[:-1]]
    same = (p1 == p0) & (p1 >= 0)
    return (np.diff(pos_idx) - 1)[same]


def gap_stats_from_mask(mask, parof):
    pos = np.nonzero(mask)[0]
    g = gaps_from_positions(pos, parof)
    if len(g) < 5:
        return None
    mu = float(g.mean())
    if mu <= 0:
        return None
    sd = float(g.std(ddof=0))
    return {
        "n_gaps": int(len(g)),
        "mean": mu,
        "sd": sd,
        "cv": sd / mu,
        "fano": (sd * sd) / mu,
        "share_gap0": float((g == 0).mean()),
    }


class GroupPermuter:
    """Fast permutation of a boolean/int array within arbitrary group keys."""
    def __init__(self, groups):
        u = {v: k for k, v in enumerate(sorted(set(groups)))}
        g = np.array([u[v] for v in groups], dtype=np.int64)
        self.g = g
        self.base = np.argsort(g, kind="stable")
        # Precompute group slices on sorted array for ultra-fast boolean sampling
        self.sorted_idx = self.base
        # Split into contiguous blocks
        g_sorted = g[self.base]
        splits = np.nonzero(np.diff(g_sorted))[0] + 1
        self.blocks = np.split(self.base, splits)

    def perm_mask_positions(self, rng, mask):
        """Sample exact same number of True entries in each group (hypergeometric exact perm)."""
        # Collect (block_indices, count) for blocks with count > 0
        active = []
        for blk in self.blocks:
            c = int(mask[blk].sum())
            if c > 0:
                active.append((blk, c))
        return active

    def eval_gap_null(self, mask, parof, R, seed):
        rng = np.random.default_rng(seed)
        active = self.perm_mask_positions(rng, mask)
        n_total = sum(c for _, c in active)
        if n_total < 5:
            return []
        # Vectorized generation of (R, n_total) sampled positions across all blocks
        cols = []
        for blk, c in active:
            m = len(blk)
            if c == m:
                cols.append(np.broadcast_to(blk[None, :], (R, m)))
            elif c == 1:
                idx = rng.integers(0, m, size=(R, 1))
                cols.append(blk[idx])
            else:
                # Exact uniform c-subset without replacement for all R trials at once
                keys = rng.random((R, m))
                idx = np.argpartition(keys, c, axis=1)[:, :c]
                cols.append(blk[idx])
        pos = np.concatenate(cols, axis=1)
        pos.sort(axis=1)
        p_id = parof[pos]
        same = (p_id[:, 1:] == p_id[:, :-1]) & (p_id[:, 1:] >= 0)
        diffs = (pos[:, 1:] - pos[:, :-1] - 1).astype(np.float64)
        cnt = same.sum(axis=1)
        valid = cnt >= 5
        if not np.any(valid):
            return []
        same_v = same[valid]
        diffs_v = np.where(same_v, diffs[valid], 0.0)
        cnt_v = cnt[valid].astype(np.float64)
        mean_v = diffs_v.sum(axis=1) / cnt_v
        ok = mean_v > 0
        if not np.any(ok):
            return []
        diffs_ok = diffs_v[ok]
        same_ok = same_v[ok]
        mean_ok = mean_v[ok]
        cnt_ok = cnt_v[ok]
        sq = np.where(same_ok, (diffs_ok - mean_ok[:, None]) ** 2, 0.0).sum(axis=1)
        sd_ok = np.sqrt(sq / cnt_ok)
        return (sd_ok / mean_ok).tolist()


def run_gap_test(mask, parof, permuter, R, seed):
    obs_info = gap_stats_from_mask(mask, parof)
    if obs_info is None:
        return {"na": True}
    obs = obs_info["cv"]
    null = permuter.eval_gap_null(mask, parof, R, seed)
    if len(null) < 10:
        return {"na": True}
    arr = np.asarray(null, dtype=float)
    mu = float(arr.mean())
    sd = float(arr.std(ddof=1))
    z = (obs - mu) / sd if sd > 0 else 0.0
    p = (1 + int((arr <= obs + 1e-12).sum())) / (len(arr) + 1)
    return {
        "na": False,
        "cv_obs": obs,
        "cv_null_mean": mu,
        "cv_null_sd": sd,
        "z_gap": z,
        "ratio_gap": obs / mu if mu > 0 else None,
        "p_gap": p,
        "R": len(arr),
        "n_tok": int(mask.sum()),
        "n_gaps": obs_info["n_gaps"],
        "gap_mean": obs_info["mean"],
        "fano": obs_info["fano"],
        "share_gap0": obs_info["share_gap0"],
    }


def jsd_bits(p, q):
    """Exact Jensen-Shannon divergence in bits."""
    m = 0.5 * (p + q)
    out = 0.0
    mp = p > 0
    if np.any(mp):
        out += 0.5 * float(np.sum(p[mp] * np.log2(p[mp] / m[mp])))
    mq = q > 0
    if np.any(mq):
        out += 0.5 * float(np.sum(q[mq] * np.log2(q[mq] / m[mq])))
    return out


def after_word_first_units(toks, is_mid, split_mode="dts"):
    """Return (word -> list of (page, split_first_unit), page -> Counter(split_first_unit))."""
    acc = collections.defaultdict(list)
    page_all = collections.defaultdict(collections.Counter)
    n = len(toks)
    for i in range(n - 1):
        if is_mid[i] and toks[i + 1]["ln"] == toks[i]["ln"]:
            u1 = split_first_unit(toks[i + 1]["u"], mode=split_mode)
            pg = toks[i]["pg"]
            acc[toks[i]["w"]].append((pg, u1))
            page_all[pg][u1] += 1
    return acc, page_all


def after_distribution_analysis(acc, page_all, target, pool_words, B_mult=400, B_sub=150, seed=123):
    """Page-matched whole first-unit distribution divergence (no line-start score, immune to
    page/section/Currier confounding). Compares each word's after-word distribution p_w against
    its exact page-weighted leave-self-out mid-line successor baseline q_page(w)."""
    all_words = [target] + [w for w in pool_words if w != target]
    all_words = [w for w in all_words if len(acc.get(w, [])) >= 10]
    if target not in all_words or len(all_words) < 4:
        return {"na": True, "n_pool": len(all_words)}

    # Shared alphabet across all mid-line successors on relevant pages
    alph = sorted({u for c in page_all.values() for u in c})
    ui = {u: k for k, u in enumerate(alph)}
    K = len(alph)

    # Pre-build page count vectors
    page_vec = {}
    for pg, cnt in page_all.items():
        v = np.zeros(K, dtype=np.int64)
        for u, n_u in cnt.items():
            v[ui[u]] = n_u
        page_vec[pg] = v

    rng = np.random.default_rng(seed)
    n_sub = min(len(acc[w]) for w in all_words)

    rows = []
    target_pw = None
    target_qw = None
    target_cw = None
    for w in all_words:
        pairs = acc[w]
        nw = len(pairs)
        # Per-page counts of w's successors
        by_pg = collections.defaultdict(lambda: np.zeros(K, dtype=np.int64))
        cw = np.zeros(K, dtype=np.int64)
        for pg, u in pairs:
            idx = ui[u]
            by_pg[pg][idx] += 1
            cw[idx] += 1
        pw = cw / nw

        # Exact page-matched leave-self-out baseline q_page(w)
        # For each page pg where w has m_pg occurrences, subtract w's own m_pg tokens from page_vec[pg]
        q_exp = np.zeros(K, dtype=np.float64)
        pg_terms = []
        for pg, w_pg in by_pg.items():
            m_pg = int(w_pg.sum())
            other_pg = page_vec[pg] - w_pg
            n_other_pg = int(other_pg.sum())
            if n_other_pg > 0:
                p_pg = other_pg / n_other_pg
            else:
                p_pg = page_vec[pg] / max(1, int(page_vec[pg].sum()))
            q_exp += m_pg * p_pg
            pg_terms.append((m_pg, p_pg))
        qw = q_exp / nw
        obs_jsd = jsd_bits(pw, qw)

        # Page-stratified multinomial null (matches exact per-page counts m_pg on each page!)
        draws_tot = np.zeros((B_mult, K), dtype=np.float64)
        for m_pg, p_pg in pg_terms:
            draws_tot += rng.multinomial(m_pg, p_pg, size=B_mult)
        draws = draws_tot / nw
        m_mat = 0.5 * (draws + qw[None, :])
        t1 = np.where(draws > 0, draws * np.log2(np.where(draws > 0, draws / np.where(m_mat > 0, m_mat, 1.0), 1.0)), 0.0).sum(axis=1)
        t2 = np.where(qw[None, :] > 0, qw[None, :] * np.log2(np.where(qw[None, :] > 0, qw[None, :] / np.where(m_mat > 0, m_mat, 1.0), 1.0)), 0.0).sum(axis=1)
        null_jsd = 0.5 * (t1 + t2)
        e_null = float(null_jsd.mean())
        sd_null = float(null_jsd.std(ddof=1))
        jsd_excess = obs_jsd - e_null
        z_jsd = (obs_jsd - e_null) / sd_null if sd_null > 0 else 0.0
        p_mult = (1 + int((null_jsd >= obs_jsd - 1e-12).sum())) / (B_mult + 1)

        # Matched-n subsampled excess JSD (subsample tokens & recompute exact matched page baseline)
        if nw == n_sub:
            jsd_sub = jsd_excess
        else:
            # Fast subsampled raw JSD against qw minus subsampled null
            arr_u = np.repeat(np.arange(K), cw)
            sub_vals = []
            for _ in range(B_sub):
                pick = rng.choice(arr_u, size=n_sub, replace=False)
                ps = np.bincount(pick, minlength=K) / n_sub
                sub_vals.append(jsd_bits(ps, qw))
            # Subtract expected multinomial bias at n_sub
            sub_null = rng.multinomial(n_sub, qw, size=B_sub) / n_sub
            ms = 0.5 * (sub_null + qw[None, :])
            s1 = np.where(sub_null > 0, sub_null * np.log2(np.where(sub_null > 0, sub_null / np.where(ms > 0, ms, 1.0), 1.0)), 0.0).sum(axis=1)
            s2 = np.where(qw[None, :] > 0, qw[None, :] * np.log2(np.where(qw[None, :] > 0, qw[None, :] / np.where(ms > 0, ms, 1.0), 1.0)), 0.0).sum(axis=1)
            jsd_sub = float(np.mean(sub_vals)) - float(0.5 * (s1 + s2).mean())

        if w == target:
            target_pw, target_qw, target_cw = pw, qw, cw

        rows.append({
            "word": w,
            "n_after": nw,
            "jsd_raw": obs_jsd,
            "jsd_null_mean": e_null,
            "jsd_excess": jsd_excess,
            "z_jsd": z_jsd,
            "p_mult": p_mult,
            "jsd_sub": jsd_sub,
        })

    # Rank from highest (most distinct from its own page-matched baseline = rank 1) to lowest
    by_exc = sorted(rows, key=lambda r: (-r["jsd_excess"], r["word"]))
    by_sub = sorted(rows, key=lambda r: (-r["jsd_sub"], r["word"]))
    by_raw = sorted(rows, key=lambda r: (-r["jsd_raw"], r["word"]))

    rank_exc = next(i + 1 for i, r in enumerate(by_exc) if r["word"] == target)
    rank_sub = next(i + 1 for i, r in enumerate(by_sub) if r["word"] == target)
    rank_raw = next(i + 1 for i, r in enumerate(by_raw) if r["word"] == target)
    t_row = next(r for r in rows if r["word"] == target)
    n_pool = len(rows)

    diffs = []
    for k, u in enumerate(alph):
        if target_cw[k] >= 3 or target_qw[k] >= 0.01:
            diffs.append({
                "unit": u,
                "target_n": int(target_cw[k]),
                "target_rate": float(target_pw[k]),
                "page_expected_rate": float(target_qw[k]),
                "diff": float(target_pw[k] - target_qw[k]),
                "ratio": float(target_pw[k] / target_qw[k]) if target_qw[k] > 0 else None,
            })
    diffs.sort(key=lambda d: -d["diff"])

    return {
        "na": False,
        "n_pool": n_pool,
        "n_sub": int(n_sub),
        "target": t_row,
        "rank_excess": rank_exc,
        "pct_excess": rank_exc / n_pool,
        "rank_sub": rank_sub,
        "pct_sub": rank_sub / n_pool,
        "rank_raw": rank_raw,
        "top_by_excess": [{"word": r["word"], "n": r["n_after"], "jsd_excess": round(r["jsd_excess"], 5),
                           "z_jsd": round(r["z_jsd"], 2), "p_mult": round(r["p_mult"], 4)} for r in by_exc[:8]],
        "all_rows_by_excess": [{"word": r["word"], "n": r["n_after"], "jsd_excess": round(r["jsd_excess"], 5),
                                "z_jsd": round(r["z_jsd"], 2), "p_mult": round(r["p_mult"], 4)} for r in by_exc],
        "top_enriched_units": diffs[:8],
        "top_depleted_units": list(reversed(diffs[-8:])),
    }


def gstat_2xK(lab, val, K):
    """2 x K G-statistic."""
    c1 = np.bincount(val[lab == 1], minlength=K).astype(float)
    c0 = np.bincount(val[lab == 0], minlength=K).astype(float)
    n1, n0 = c1.sum(), c0.sum()
    nt = n1 + n0
    if n1 == 0 or n0 == 0:
        return 0.0
    col = c1 + c0
    e1 = col * (n1 / nt)
    e0 = col * (n0 / nt)
    m1 = c1 > 0
    m0 = c0 > 0
    g = 0.0
    if np.any(m1):
        g += float((c1[m1] * np.log(c1[m1] / e1[m1])).sum())
    if np.any(m0):
        g += float((c0[m0] * np.log(c0[m0] / e0[m0])).sum())
    return 2.0 * g


def bifolium_after_gtest(toks, is_mid, bif, target, comp_words, R=1999, seed=123, split_mode="dts"):
    """Secondary bifolium-stratified permutation G-test of target vs comparator pool."""
    cset = set(comp_words)
    inst_u, inst_lab, inst_bif = [], [], []
    for i in range(len(toks) - 1):
        if not is_mid[i] or toks[i + 1]["ln"] != toks[i]["ln"]:
            continue
        w = toks[i]["w"]
        if w == target:
            inst_u.append(split_first_unit(toks[i + 1]["u"], mode=split_mode))
            inst_lab.append(1)
            inst_bif.append(bif[i])
        elif w in cset:
            inst_u.append(split_first_unit(toks[i + 1]["u"], mode=split_mode))
            inst_lab.append(0)
            inst_bif.append(bif[i])
    if sum(inst_lab) < 10 or (len(inst_lab) - sum(inst_lab)) < 10:
        return {"na": True}
    alph = sorted(set(inst_u))
    ui = {u: k for k, u in enumerate(alph)}
    K = len(alph)
    val = np.array([ui[u] for u in inst_u], dtype=np.int64)
    lab = np.array(inst_lab, dtype=np.int64)
    obs = gstat_2xK(lab, val, K)

    # Permute lab within bifolium
    gp = GroupPermuter(inst_bif)
    rng = np.random.default_rng(seed)
    null = np.empty(R, dtype=float)
    for r in range(R):
        # Fast shuffle within blocks
        p = lab.copy()
        for blk in gp.blocks:
            if len(blk) > 1:
                p[blk] = rng.permutation(lab[blk])
        null[r] = gstat_2xK(p, val, K)
    mu = float(null.mean())
    sd = float(null.std(ddof=1))
    pval = (1 + int((null >= obs - 1e-12).sum())) / (R + 1)
    return {
        "na": False,
        "g_obs": obs,
        "g_null_mean": mu,
        "g_null_sd": sd,
        "z": (obs - mu) / sd if sd > 0 else 0.0,
        "p": pval,
        "n_target": int(lab.sum()),
        "n_comp": int((lab == 0).sum()),
    }


def select_c30(toks, is_mid, target, exclude=()):
    """30 word types nearest to target in MID frequency."""
    cm = collections.Counter(toks[i]["w"] for i in np.nonzero(is_mid)[0])
    excl = set(exclude) | {target}
    tc = cm[target]
    cand = [w for w in cm if w not in excl and cm[w] >= 10]
    cand.sort(key=lambda w: (abs(cm[w] - tc), -cm[w], w))
    return cand[:30], cm


def evaluate_corpus(name, toks, target, exclude=(), R_gap=499, R_comp=299, bif=None,
                    do_iin=False, split_mode="dts", seed=123):
    """Run T1, T2, T3a (and optionally T3b for -iin) + naive_E2 diagnostic."""
    cls, parof, is_op, is_pf, is_li, is_lf, is_mid = pos_classes(toks)
    words = np.array([t["w"] for t in toks])
    pages = [t["pg"] for t in toks]
    page_pos = [f"{pg}|{c}" for pg, c in zip(pages, cls)]

    perm_pos = GroupPermuter(page_pos)
    perm_naive = GroupPermuter(pages)

    t_mask = (words == target)
    t1 = run_gap_test(t_mask, parof, perm_pos, R_gap, seed_of(name, target, "T1", seed))
    naive_e2 = run_gap_test(t_mask, parof, perm_naive, R_gap, seed_of(name, target, "naive", seed))

    # T2: 30 nearest mid-line frequency comparators
    c30, cm_mid = select_c30(toks, is_mid, target, exclude=exclude)
    comp_gaps = []
    if not t1.get("na"):
        comp_gaps.append({
            "word": target, "is_target": True, "n_mid": int(cm_mid[target]),
            "n_tok": t1["n_tok"], "cv_obs": t1["cv_obs"], "z_gap": t1["z_gap"],
            "ratio_gap": t1["ratio_gap"], "p_gap": t1["p_gap"], "share_gap0": t1["share_gap0"],
        })
    for w in c30:
        m = (words == w)
        r = run_gap_test(m, parof, perm_pos, R_comp, seed_of(name, w, "T2", seed))
        if not r.get("na"):
            comp_gaps.append({
                "word": w, "is_target": False, "n_mid": int(cm_mid[w]),
                "n_tok": r["n_tok"], "cv_obs": r["cv_obs"], "z_gap": r["z_gap"],
                "ratio_gap": r["ratio_gap"], "p_gap": r["p_gap"], "share_gap0": r["share_gap0"],
            })

    by_z = sorted(comp_gaps, key=lambda r: (r["z_gap"], r["word"]))
    by_cv = sorted(comp_gaps, key=lambda r: (r["cv_obs"], r["word"]))
    by_rat = sorted(comp_gaps, key=lambda r: (r["ratio_gap"], r["word"]))
    rank_z = next((i + 1 for i, r in enumerate(by_z) if r["is_target"]), None)
    rank_cv = next((i + 1 for i, r in enumerate(by_cv) if r["is_target"]), None)
    rank_rat = next((i + 1 for i, r in enumerate(by_rat) if r["is_target"]), None)
    n_gap_pool = len(comp_gaps)

    # T3: whole first-unit distribution after MID occurrences (page-matched)
    acc, page_all = after_word_first_units(toks, is_mid, split_mode=split_mode)
    t3a = after_distribution_analysis(acc, page_all, target, c30, seed=seed_of(name, target, "T3a", seed))

    t3b = None
    t3c_iin = None
    if do_iin:
        c_iin = sorted(w for w in cm_mid if w.endswith("iin") and w != target and w not in exclude and len(acc.get(w, [])) >= 20)
        t3b = after_distribution_analysis(acc, page_all, target, c_iin, seed=seed_of(name, target, "T3b", seed))
        if bif is not None:
            t3c_iin = bifolium_after_gtest(toks, is_mid, bif, target, c_iin, R=R_gap,
                                           seed=seed_of(name, target, "T3c_iin", seed), split_mode=split_mode)

    # Preregistered pass flags (gap leg: lowest 10% on z_gap AND p_gap < 0.05;
    # after-word leg: top quartile <= 25% on JSD_excess AND p_mult < 0.05, plus -iin check when active)
    pass_t1 = (not t1.get("na")) and (t1["p_gap"] < 0.05)
    pass_t2 = (rank_z is not None) and (rank_z <= max(1, int(math.floor(0.10 * n_gap_pool))))
    pass_gap_leg = pass_t1 and pass_t2

    pass_t3a_q25 = (not t3a.get("na")) and (t3a["rank_excess"] <= max(1, int(math.floor(0.25 * t3a["n_pool"])))) and (t3a["target"]["p_mult"] < 0.05)
    pass_t3a_q10 = (not t3a.get("na")) and (t3a["rank_excess"] <= max(1, int(math.floor(0.10 * t3a["n_pool"])))) and (t3a["target"]["p_mult"] < 0.05)
    pass_t3a = pass_t3a_q25
    pass_t3b = True
    if do_iin and t3b is not None and not t3b.get("na"):
        pass_t3b = (t3b["rank_excess"] <= max(1, int(math.floor(0.25 * t3b["n_pool"])))) and (t3b["target"]["p_mult"] < 0.05)
        if t3c_iin is not None and not t3c_iin.get("na"):
            pass_t3b = pass_t3b and (t3c_iin["p"] < 0.05)
    pass_after_leg = pass_t3a and pass_t3b

    if pass_gap_leg and pass_after_leg:
        verdict = "TERMINATOR-LIKE"
    elif pass_gap_leg or pass_after_leg:
        verdict = "PARTIAL"
    else:
        verdict = "NOT_TERMINATOR"

    return {
        "name": name,
        "target": target,
        "T1_gap_posnull": t1,
        "naive_E2_diag": naive_e2,
        "T2_gap_rank": {
            "n_pool": n_gap_pool,
            "rank_z": rank_z,
            "rank_cv": rank_cv,
            "rank_ratio": rank_rat,
            "pct_z": (rank_z / n_gap_pool) if rank_z else None,
            "lowest5_z": [{"word": r["word"], "z_gap": round(r["z_gap"], 3),
                           "cv": round(r["cv_obs"], 3), "p": round(r["p_gap"], 4)} for r in by_z[:5]],
        },
        "T3a_after_c30": t3a,
        "T3b_after_iin": t3b,
        "T3c_g_iin": t3c_iin,
        "gates": {
            "pass_t1": pass_t1,
            "pass_t2": pass_t2,
            "pass_gap_leg": pass_gap_leg,
            "pass_t3a": pass_t3a,
            "pass_t3b": pass_t3b,
            "pass_after_leg": pass_after_leg,
            "naive_e2_fires": (not naive_e2.get("na")) and (naive_e2["p_gap"] < 0.05),
            "verdict": verdict,
        },
    }


# ------------------------------------------------------------------ Control Generators
def _set(t, units):
    t["u"] = list(units)
    t["w"] = "".join(t["u"])


def lay_lang(name, sk):
    ft = L.load_full_text(name)
    words = [list(w) for line in ft for w in line["w"]]
    while len(words) < len(sk):
        words = words + words
    return sim37.lay(words[:len(sk)])


def period_stream(name):
    ft = L.load_full_text(name)
    stream, starts = [], []
    for k, line in enumerate(ft):
        if not line["w"]:
            continue
        starts.append(len(stream))
        stream.extend(list(w) for w in line["w"])
        nxt_pi = (k + 1 < len(ft) and ft[k + 1]["pi"]) or k + 1 == len(ft)
        stream.append(list(PAR_UNITS if nxt_pi else PER_UNITS))
    return stream, starts


def make_pc_period(name, sk, seed):
    stream, starts = period_stream(name)
    rng = random.Random(seed)
    out, p = [], 0
    N = len(stream)
    # Random starting offset per seed so multi-seed tests vary alignment
    p = starts[rng.randrange(len(starts))]
    for t in sk:
        t = dict(t)
        jump = t["pi"] or (t["li"] and rng.random() < 0.3)
        if jump:
            j = bisect.bisect_left(starts, p)
            p = starts[j] if j < len(starts) else starts[0]
        _set(t, stream[p])
        p = (p + 1) % N
        out.append(t)
    for ix in par_index(out):
        if rng.random() < 0.1:
            _set(out[ix[-1]], PAR_UNITS)
    return out


def make_pc_clause(base_toks, seed):
    """Synthetic clause terminator matching daiin frequency (~800 tok, mean gap ~12, CV ~0.45)
    with a distinct clause-start first-unit profile independent of line starts."""
    toks = [dict(t) for t in base_toks]
    rng = random.Random(seed)
    # Collect words starting with 3 specific onset letters to serve as clause starters
    starter_pool = [t["u"] for t in toks if t["u"][0] in ("c", "q", "p") and len(t["u"]) >= 2]
    pars = par_index(toks)
    for ix in pars:
        if len(ix) < 6:
            continue
        pos = rng.randint(5, 16)
        while pos < len(ix) - 2:
            _set(toks[ix[pos]], PER_UNITS)
            # Next word starts a clause: 45% shift toward clause-starter pool
            if pos + 1 < len(ix) and rng.random() < 0.45:
                _set(toks[ix[pos + 1]], rng.choice(starter_pool))
            # Next clause length ~ 8..16 words (mean 12, CV ~0.35-0.45)
            step = max(3, int(round(rng.gauss(12.5, 4.0))))
            pos += step
    return toks


def make_nc_edge(base_toks, edge_rates, n_total, seed):
    """Planted non-terminator word with specified line-edge preference, placed uniformly
    at random WITHIN each (page, pos_class) so it has NO sentence/terminator role."""
    toks = [dict(t) for t in base_toks]
    cls, _, _, _, _, _, _ = pos_classes(toks)
    rng = random.Random(seed)
    by_cls = collections.defaultdict(list)
    for i, c in enumerate(cls):
        by_cls[c].append(i)
    # Assign exact target counts per class
    for c_name, frac in edge_rates.items():
        pool = by_cls.get(c_name, [])
        k = min(len(pool), int(round(n_total * frac)))
        if k > 0:
            for idx in rng.sample(pool, k):
                _set(toks[idx], ["z", "z", "x"])
    return toks


def make_nc_shuf_pos(voy_toks, seed):
    """Permute Voynich tokens within (page, pos_class)."""
    toks = [dict(t) for t in voy_toks]
    cls, _, _, _, _, _, _ = pos_classes(toks)
    rng = random.Random(seed)
    by_gp = collections.defaultdict(list)
    for i, (t, c) in enumerate(zip(toks, cls)):
        by_gp[(t["pg"], c)].append(i)
    orig = [(list(t["u"]), t["w"]) for t in toks]
    for idxs in by_gp.values():
        if len(idxs) > 1:
            perm = idxs[:]
            rng.shuffle(perm)
            for dst, src in zip(idxs, perm):
                toks[dst]["u"] = list(orig[src][0])
                toks[dst]["w"] = orig[src][1]
    return toks


def main():
    t0 = time.time()
    print("=== Round 123 Controls Pilot (BEFORE Voynich) ===", flush=True)
    sk = sim37.skeleton()
    la_base = lay_lang("latin_bede", sk)
    it_base = lay_lang("italian_dante", sk)
    voy = L.load_corpus("voynich_running", version="10b")

    summary = {"pilot_started": time.strftime("%Y-%m-%d %H:%M:%S"), "controls": {}}

    # 1. PC-PERIOD-LA (10 seeds)
    runs = []
    for s in range(10):
        toks = make_pc_period("latin_bede", sk, 123100 + s)
        r = evaluate_corpus(f"PC-PERIOD-LA-{s}", toks, PER_WORD, exclude=(PAR_WORD,),
                            R_gap=499, R_comp=199, seed=123100 + s)
        runs.append(r["gates"] | {
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
            "jsd_exc": r["T3a_after_c30"].get("target", {}).get("jsd_excess"),
        })
    summary["controls"]["PC-PERIOD-LA"] = {
        "n_seeds": 10,
        "power_T1": sum(r["pass_t1"] for r in runs) / 10,
        "power_T2": sum(r["pass_t2"] for r in runs) / 10,
        "power_T3a": sum(r["pass_t3a"] for r in runs) / 10,
        "power_TERMINATOR": sum(r["verdict"] == "TERMINATOR-LIKE" for r in runs) / 10,
        "mean_z_gap": float(np.mean([r["z_gap"] for r in runs])),
        "mean_rank_z": float(np.mean([r["rank_z"] for r in runs])),
        "mean_rank_exc": float(np.mean([r["rank_exc"] for r in runs])),
        "runs": runs,
    }
    print(f"PC-PERIOD-LA: T1={summary['controls']['PC-PERIOD-LA']['power_T1']:.2f} "
          f"T2={summary['controls']['PC-PERIOD-LA']['power_T2']:.2f} "
          f"T3a={summary['controls']['PC-PERIOD-LA']['power_T3a']:.2f} "
          f"TERM={summary['controls']['PC-PERIOD-LA']['power_TERMINATOR']:.2f} "
          f"(z={summary['controls']['PC-PERIOD-LA']['mean_z_gap']:.2f}, "
          f"rk_z={summary['controls']['PC-PERIOD-LA']['mean_rank_z']:.1f}, "
          f"rk_exc={summary['controls']['PC-PERIOD-LA']['mean_rank_exc']:.1f})", flush=True)

    # 2. PC-PERIOD-CLAUSE (10 seeds, daiin-matched rate ~800 & clause-start shift)
    runs = []
    for s in range(10):
        toks = make_pc_clause(la_base, 123200 + s)
        r = evaluate_corpus(f"PC-CLAUSE-{s}", toks, PER_WORD, exclude=(PAR_WORD,),
                            R_gap=499, R_comp=199, seed=123200 + s)
        runs.append(r["gates"] | {
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
            "n_tok": r["T1_gap_posnull"].get("n_tok"),
        })
    summary["controls"]["PC-PERIOD-CLAUSE"] = {
        "n_seeds": 10,
        "power_T1": sum(r["pass_t1"] for r in runs) / 10,
        "power_T2": sum(r["pass_t2"] for r in runs) / 10,
        "power_T3a": sum(r["pass_t3a"] for r in runs) / 10,
        "power_TERMINATOR": sum(r["verdict"] == "TERMINATOR-LIKE" for r in runs) / 10,
        "mean_z_gap": float(np.mean([r["z_gap"] for r in runs])),
        "mean_rank_z": float(np.mean([r["rank_z"] for r in runs])),
        "mean_rank_exc": float(np.mean([r["rank_exc"] for r in runs])),
        "runs": runs,
    }
    print(f"PC-PERIOD-CLAUSE: T1={summary['controls']['PC-PERIOD-CLAUSE']['power_T1']:.2f} "
          f"T2={summary['controls']['PC-PERIOD-CLAUSE']['power_T2']:.2f} "
          f"T3a={summary['controls']['PC-PERIOD-CLAUSE']['power_T3a']:.2f} "
          f"TERM={summary['controls']['PC-PERIOD-CLAUSE']['power_TERMINATOR']:.2f} "
          f"(z={summary['controls']['PC-PERIOD-CLAUSE']['mean_z_gap']:.2f}, "
          f"rk_z={summary['controls']['PC-PERIOD-CLAUSE']['mean_rank_z']:.1f}, "
          f"rk_exc={summary['controls']['PC-PERIOD-CLAUSE']['mean_rank_exc']:.1f})", flush=True)

    # 3. PC-PERIOD-IT (5 seeds, diagnostic long-sentence prose)
    runs = []
    for s in range(5):
        toks = make_pc_period("italian_prose", sk, 123300 + s)
        r = evaluate_corpus(f"PC-PERIOD-IT-{s}", toks, PER_WORD, exclude=(PAR_WORD,),
                            R_gap=499, R_comp=199, seed=123300 + s)
        runs.append(r["gates"] | {
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
        })
    summary["controls"]["PC-PERIOD-IT"] = {
        "n_seeds": 5,
        "power_T1": sum(r["pass_t1"] for r in runs) / 5,
        "power_T2": sum(r["pass_t2"] for r in runs) / 5,
        "power_T3a": sum(r["pass_t3a"] for r in runs) / 5,
        "power_TERMINATOR": sum(r["verdict"] == "TERMINATOR-LIKE" for r in runs) / 5,
        "mean_z_gap": float(np.mean([r["z_gap"] for r in runs])),
        "mean_rank_z": float(np.mean([r["rank_z"] for r in runs])),
        "mean_rank_exc": float(np.mean([r["rank_exc"] for r in runs])),
        "runs": runs,
    }
    print(f"PC-PERIOD-IT (diag): T1={summary['controls']['PC-PERIOD-IT']['power_T1']:.2f} "
          f"T2={summary['controls']['PC-PERIOD-IT']['power_T2']:.2f} "
          f"T3a={summary['controls']['PC-PERIOD-IT']['power_T3a']:.2f} "
          f"TERM={summary['controls']['PC-PERIOD-IT']['power_TERMINATOR']:.2f}", flush=True)

    # 4. NC-EDGE-MATCHED (10 seeds: daiin's exact ~20% LI/OP, ~16% LF/PF, ~64% MID)
    runs = []
    for s in range(10):
        toks = make_nc_edge(la_base, {"OP": 0.02, "LI": 0.18, "LF": 0.14, "PF": 0.02, "MID": 0.64}, 816, 123400 + s)
        r = evaluate_corpus(f"NC-EDGE-MATCHED-{s}", toks, "zzx", R_gap=499, R_comp=199, seed=123400 + s)
        runs.append(r["gates"] | {
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "naive_z": r["naive_E2_diag"].get("z_gap"),
            "naive_p": r["naive_E2_diag"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
        })
    summary["controls"]["NC-EDGE-MATCHED"] = {
        "n_seeds": 10,
        "fpr_T1": sum(r["pass_t1"] for r in runs) / 10,
        "fpr_T2": sum(r["pass_t2"] for r in runs) / 10,
        "fpr_T3a": sum(r["pass_t3a"] for r in runs) / 10,
        "fpr_TERMINATOR": sum(r["verdict"] == "TERMINATOR-LIKE" for r in runs) / 10,
        "naive_E2_fires_rate": sum(r["naive_e2_fires"] for r in runs) / 10,
        "mean_z_gap": float(np.mean([r["z_gap"] for r in runs])),
        "mean_naive_z": float(np.mean([r["naive_z"] for r in runs])),
        "runs": runs,
    }
    print(f"NC-EDGE-MATCHED: T1_fpr={summary['controls']['NC-EDGE-MATCHED']['fpr_T1']:.2f} "
          f"naive_E2={summary['controls']['NC-EDGE-MATCHED']['naive_E2_fires_rate']:.2f} "
          f"(z={summary['controls']['NC-EDGE-MATCHED']['mean_z_gap']:.2f} vs naive_z={summary['controls']['NC-EDGE-MATCHED']['mean_naive_z']:.2f}) "
          f"TERM_fpr={summary['controls']['NC-EDGE-MATCHED']['fpr_TERMINATOR']:.2f}", flush=True)

    # 5. NC-EDGE-STRONG (10 seeds: strong 80% LI, 20% MID — must trigger naive_E2, NOT T1!)
    runs = []
    for s in range(10):
        toks = make_nc_edge(la_base, {"LI": 0.80, "MID": 0.20}, 1000, 123500 + s)
        r = evaluate_corpus(f"NC-EDGE-STRONG-{s}", toks, "zzx", R_gap=499, R_comp=199, seed=123500 + s)
        runs.append(r["gates"] | {
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "naive_z": r["naive_E2_diag"].get("z_gap"),
            "naive_p": r["naive_E2_diag"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
        })
    summary["controls"]["NC-EDGE-STRONG"] = {
        "n_seeds": 10,
        "fpr_T1": sum(r["pass_t1"] for r in runs) / 10,
        "fpr_T2": sum(r["pass_t2"] for r in runs) / 10,
        "fpr_T3a": sum(r["pass_t3a"] for r in runs) / 10,
        "fpr_TERMINATOR": sum(r["verdict"] == "TERMINATOR-LIKE" for r in runs) / 10,
        "naive_E2_fires_rate": sum(r["naive_e2_fires"] for r in runs) / 10,
        "mean_z_gap": float(np.mean([r["z_gap"] for r in runs])),
        "mean_naive_z": float(np.mean([r["naive_z"] for r in runs])),
        "runs": runs,
    }
    print(f"NC-EDGE-STRONG (80% LI): T1_fpr={summary['controls']['NC-EDGE-STRONG']['fpr_T1']:.2f} "
          f"naive_E2={summary['controls']['NC-EDGE-STRONG']['naive_E2_fires_rate']:.2f} "
          f"(z={summary['controls']['NC-EDGE-STRONG']['mean_z_gap']:.2f} vs naive_z={summary['controls']['NC-EDGE-STRONG']['mean_naive_z']:.2f}) "
          f"TERM_fpr={summary['controls']['NC-EDGE-STRONG']['fpr_TERMINATOR']:.2f}", flush=True)

    # 6. NC-ORD-IN-PERIOD (10 seeds: ordinary frequent word inside PC-PERIOD-LA)
    runs = []
    for s in range(10):
        toks = make_pc_period("latin_bede", sk, 123600 + s)
        c = collections.Counter(t["w"] for t in toks)
        per_n = c[PER_WORD]
        ord_w = min((w for w in c if w not in (PER_WORD, PAR_WORD)), key=lambda w: abs(c[w] - per_n))
        r = evaluate_corpus(f"NC-ORD-{s}", toks, ord_w, exclude=(PER_WORD, PAR_WORD),
                            R_gap=499, R_comp=199, seed=123600 + s)
        runs.append(r["gates"] | {
            "word": ord_w,
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
        })
    summary["controls"]["NC-ORD-IN-PERIOD"] = {
        "n_seeds": 10,
        "fpr_T1": sum(r["pass_t1"] for r in runs) / 10,
        "fpr_T2": sum(r["pass_t2"] for r in runs) / 10,
        "fpr_T3a": sum(r["pass_t3a"] for r in runs) / 10,
        "fpr_TERMINATOR": sum(r["verdict"] == "TERMINATOR-LIKE" for r in runs) / 10,
        "runs": runs,
    }
    print(f"NC-ORD-IN-PERIOD: T1_fpr={summary['controls']['NC-ORD-IN-PERIOD']['fpr_T1']:.2f} "
          f"T2_fpr={summary['controls']['NC-ORD-IN-PERIOD']['fpr_T2']:.2f} "
          f"T3a_fpr={summary['controls']['NC-ORD-IN-PERIOD']['fpr_T3a']:.2f} "
          f"TERM_fpr={summary['controls']['NC-ORD-IN-PERIOD']['fpr_TERMINATOR']:.2f}", flush=True)

    # 7. NC-SHUF-POS (10 seeds: Voynich permuted within (page, pos_class))
    import common42 as C42
    zh = C42.zl_headers()
    bf_map = {pg: (f"{h.get('Q')}{h.get('B')}" if h.get("B") else pg) for pg, h in zh.items()}
    voy_bif = [bf_map.get(t["pg"], t["pg"]) for t in voy]
    runs = []
    for s in range(10):
        toks = make_nc_shuf_pos(voy, 123700 + s)
        r = evaluate_corpus(f"NC-SHUF-POS-{s}", toks, "daiin", exclude=("odaiin",),
                            R_gap=499, R_comp=199, bif=voy_bif, do_iin=True, seed=123700 + s)
        runs.append(r["gates"] | {
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
            "rank_iin": r["T3b_after_iin"].get("rank_excess") if r["T3b_after_iin"] else None,
        })
    summary["controls"]["NC-SHUF-POS"] = {
        "n_seeds": 10,
        "fpr_T1": sum(r["pass_t1"] for r in runs) / 10,
        "fpr_T2": sum(r["pass_t2"] for r in runs) / 10,
        "fpr_T3a": sum(r["pass_t3a"] for r in runs) / 10,
        "fpr_T3b": sum(r["pass_t3b"] for r in runs) / 10,
        "fpr_TERMINATOR": sum(r["verdict"] == "TERMINATOR-LIKE" for r in runs) / 10,
        "runs": runs,
    }
    print(f"NC-SHUF-POS: T1_fpr={summary['controls']['NC-SHUF-POS']['fpr_T1']:.2f} "
          f"T2_fpr={summary['controls']['NC-SHUF-POS']['fpr_T2']:.2f} "
          f"T3a_fpr={summary['controls']['NC-SHUF-POS']['fpr_T3a']:.2f} "
          f"T3b_fpr={summary['controls']['NC-SHUF-POS']['fpr_T3b']:.2f} "
          f"TERM_fpr={summary['controls']['NC-SHUF-POS']['fpr_TERMINATOR']:.2f}", flush=True)

    # 8. Plain Latin and Italian single-corpus negatives
    for label, base in (("NC-PLAIN-LA", la_base), ("NC-PLAIN-IT", it_base)):
        c = collections.Counter(t["w"] for t in base)
        w = min(c, key=lambda k: abs(c[k] - 816))
        r = evaluate_corpus(label, base, w, R_gap=999, R_comp=299, seed=123800)
        summary["controls"][label] = {
            "word": w, "count": c[w],
            "z_gap": r["T1_gap_posnull"].get("z_gap"),
            "p_gap": r["T1_gap_posnull"].get("p_gap"),
            "rank_z": r["T2_gap_rank"]["rank_z"],
            "rank_exc": r["T3a_after_c30"].get("rank_excess"),
            "gates": r["gates"],
        }
        print(f"{label} ({w}, n={c[w]}): z={r['T1_gap_posnull'].get('z_gap'):.2f} "
              f"p={r['T1_gap_posnull'].get('p_gap'):.4f} rk_z={r['T2_gap_rank']['rank_z']}/31 "
              f"rk_exc={r['T3a_after_c30'].get('rank_excess')}/31 verdict={r['gates']['verdict']}", flush=True)

    summary["elapsed_sec"] = round(time.time() - t0, 2)
    out_path = RES / "controls_pilot123.json"
    out_path.write_text(json.dumps(summary, indent=2))
    print(f"Saved {out_path} in {summary['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
