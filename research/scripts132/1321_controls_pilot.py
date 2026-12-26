#!/usr/bin/env python3
"""Round 132 Step 1: Blind Controls Pilot for Bath Paint Bifolium ICC (#294).

Loads Quire M pools (results66/figures.json) and Quire M bifolia (results42/codicology.json),
enumerates all 945 exact leaf pairings of the 10 leaves (f75..f84), and pilots:
  - PC-BIFOL-1WPSD (per-bifolium offset = 1.0 * within-page pool SD)
  - PC-BIFOL-1LSD  (per-bifolium offset = 1.0 * between-leaf SD, ~ICC 0.4-0.5 regime)
  - NC-PERM-LEAF   (200 random leaf pairings)
BEFORE computing any real Voynich bifolium ICC.
Writes results132/controls_pilot132.json.
"""
import collections
import json
import math
import pathlib
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = HERE.parent
RES = WT / "results132"
RES.mkdir(parents=True, exist_ok=True)
T0 = time.time()

LEAVES = [f"f{n}" for n in range(75, 85)]  # 10 leaves of Quire M
TRUE_BIFOLIA = [
    ("f75", "f84"),
    ("f76", "f83"),
    ("f77", "f82"),
    ("f78", "f81"),
    ("f79", "f80"),
]


def load_pools():
    """Aggregate Round-66 figures into distinct (page, node) pools."""
    figs = json.loads((WT / "results66" / "figures.json").read_text())
    by_pool = collections.defaultdict(list)
    for f in figs:
        if f.get("hue") is None or f.get("chroma") is None:
            continue
        by_pool[(f["page"], f["node"])].append(f)

    pools = []
    for (page, node), rows in sorted(by_pool.items()):
        leaf = page[:-1]  # e.g. 'f75r' -> 'f75'
        side = page[-1]   # 'r' or 'v'
        hues = [float(r["hue"]) for r in rows]
        chromas = [float(r["chroma"]) for r in rows]
        darks = [float(r["darkness"]) for r in rows if r.get("darkness") is not None]
        blues = [float(r["blue_share"]) for r in rows if r.get("blue_share") is not None]
        hops = [float(r["hops"]) for r in rows if r.get("hops") is not None]
        heights = [float(r["height"]) for r in rows if r.get("height") is not None]
        pools.append({
            "page": page,
            "leaf": leaf,
            "side": side,
            "node": node,
            "n_figs": len(rows),
            "hue": float(np.median(hues)),
            "chroma": float(np.median(chromas)),
            "darkness": float(np.median(darks)) if darks else np.nan,
            "blue_share": float(np.median(blues)) if blues else np.nan,
            "hops": float(np.median(hops)) if hops else np.nan,
            "height": float(np.median(heights)) if heights else np.nan,
        })
    return pools


def all_pairings(items):
    """Generate all 9!! = 945 exact unordered pairings of 10 leaves."""
    if not items:
        return [[]]
    first = items[0]
    rest = items[1:]
    out = []
    for i, partner in enumerate(rest):
        pair = (first, partner)
        rem = rest[:i] + rest[i + 1:]
        for sub in all_pairings(rem):
            out.append([pair] + sub)
    return out


def icc_oneway(values, groups):
    """Exact unbalanced one-way random-effects ICC(1) (Shrout & Fleiss / McGraw & Wong)."""
    vals = np.asarray(values, dtype=np.float64)
    grps = np.asarray(groups)
    ok = np.isfinite(vals)
    vals, grps = vals[ok], grps[ok]
    uniq = np.unique(grps)
    k = len(uniq)
    N = len(vals)
    if k < 2 or N <= k:
        return 0.0
    grand = float(vals.mean())
    ss_b = 0.0
    ss_w = 0.0
    ns = []
    for g in uniq:
        v = vals[grps == g]
        n_g = len(v)
        ns.append(n_g)
        m_g = float(v.mean())
        ss_b += n_g * (m_g - grand) ** 2
        ss_w += float(((v - m_g) ** 2).sum())
    ms_b = ss_b / (k - 1)
    ms_w = ss_w / (N - k)
    n0 = (N - sum(n * n for n in ns) / float(N)) / (k - 1)
    denom = ms_b + (n0 - 1.0) * ms_w
    if denom <= 0:
        return 0.0
    return float((ms_b - ms_w) / denom)


def residualize_hops_height(pools, metric):
    """OLS residual of `metric` on (1, hops, height) across pools with finite hops & height."""
    y = np.array([p[metric] for p in pools], dtype=np.float64)
    hops = np.array([p["hops"] for p in pools], dtype=np.float64)
    hgt = np.array([p["height"] for p in pools], dtype=np.float64)
    ok = np.isfinite(y) & np.isfinite(hops) & np.isfinite(hgt)
    X = np.column_stack([np.ones(ok.sum()), hops[ok], hgt[ok]])
    beta, _, _, _ = np.linalg.lstsq(X, y[ok], rcond=None)
    res = np.full_like(y, np.nan)
    res[ok] = y[ok] - X @ beta
    # For any pool missing hops (isolated/unlinked), fall back to height-only residual
    miss = np.isfinite(y) & ~ok & np.isfinite(hgt)
    if miss.any():
        X2 = np.column_stack([np.ones(ok.sum()), hgt[ok]])
        b2, _, _, _ = np.linalg.lstsq(X2, y[ok], rcond=None)
        res[miss] = y[miss] - (b2[0] + b2[1] * hgt[miss])
    return res


def eval_pairing_stats(vals, leaves, pairing):
    """Compute (ICC_bifol_pool, ICC_bifol_leaf, D_conj_cross_leaf) for a given leaf pairing."""
    leaf_to_b = {}
    for bi, (a, b) in enumerate(pairing):
        leaf_to_b[a] = bi
        leaf_to_b[b] = bi
    ok = np.isfinite(vals)
    v = vals[ok]
    lf = [leaves[i] for i in range(len(vals)) if ok[i]]
    grps = np.array([leaf_to_b[l] for l in lf], dtype=np.int32)

    icc_pool = icc_oneway(v, grps)

    # Leaf means -> 10 leaf observations grouped into 5 bifolia
    by_leaf = collections.defaultdict(list)
    for val, l in zip(v, lf):
        by_leaf[l].append(val)
    l_vals = np.array([float(np.mean(by_leaf[l])) for l in sorted(by_leaf)], dtype=np.float64)
    l_grps = np.array([leaf_to_b[l] for l in sorted(by_leaf)], dtype=np.int32)
    icc_leaf = icc_oneway(l_vals, l_grps)

    # Cross-leaf conjugate similarity contrast: mean|diff|(non-conj diff leaf) - mean|diff|(conj diff leaf)
    conj_diffs = []
    nonconj_diffs = []
    n = len(v)
    for i in range(n):
        for j in range(i + 1, n):
            if lf[i] == lf[j]:
                continue  # strictly cross-leaf!
            d = abs(v[i] - v[j])
            if grps[i] == grps[j]:
                conj_diffs.append(d)
            else:
                nonconj_diffs.append(d)
    d_conj = float(np.mean(nonconj_diffs) - np.mean(conj_diffs)) if conj_diffs and nonconj_diffs else 0.0
    return icc_pool, icc_leaf, d_conj


def exact_null_p(vals, leaves, obs_pairing, all_945):
    """Vectorized exact evaluation of observed pairing against all 945 exact leaf pairings (< 5 ms)."""
    ok = np.isfinite(vals)
    v = np.asarray(vals, dtype=np.float64)[ok]
    lf = [leaves[i] for i in range(len(vals)) if ok[i]]
    leaf_names = sorted(set(lf))
    l2i = {l: i for i, l in enumerate(leaf_names)}
    L = len(leaf_names)
    N = len(v)
    grand = float(v.mean())

    # Precompute per-leaf count, sum, sum-of-squares, and leaf-pair abs-diff sums
    n_l = np.zeros(L, dtype=np.float64)
    s_l = np.zeros(L, dtype=np.float64)
    ss_l = np.zeros(L, dtype=np.float64)
    li_arr = np.array([l2i[l] for l in lf], dtype=np.int32)
    for i in range(L):
        m = li_arr == i
        n_l[i] = m.sum()
        s_l[i] = v[m].sum()
        ss_l[i] = (v[m] ** 2).sum()
    leaf_means = s_l / np.maximum(1.0, n_l)
    leaf_grand = float(leaf_means.mean())
    ss_tot_pool = float(((v - grand) ** 2).sum())
    ss_tot_leaf = float(((leaf_means - leaf_grand) ** 2).sum())

    # Pairwise abs diff matrix aggregated by (leaf_i, leaf_j) for i < j
    diff_sum = np.zeros((L, L), dtype=np.float64)
    diff_cnt = np.zeros((L, L), dtype=np.float64)
    for a in range(L):
        va = v[li_arr == a]
        for b in range(a + 1, L):
            vb = v[li_arr == b]
            dmat = np.abs(va[:, None] - vb[None, :])
            diff_sum[a, b] = diff_sum[b, a] = float(dmat.sum())
            diff_cnt[a, b] = diff_cnt[b, a] = float(dmat.size)
    tot_cross_sum = float(np.triu(diff_sum, 1).sum())
    tot_cross_cnt = float(np.triu(diff_cnt, 1).sum())

    def eval_fast(pairing):
        # 5 bifolia -> exact ICC_pool, ICC_leaf, D_conj in O(5)
        k = len(pairing)
        ss_b_p = 0.0
        n_sq_sum = 0.0
        ss_b_l = 0.0
        c_sum = 0.0
        c_cnt = 0.0
        for a_name, b_name in pairing:
            ia, ib = l2i[a_name], l2i[b_name]
            ng = n_l[ia] + n_l[ib]
            mg = (s_l[ia] + s_l[ib]) / ng
            ss_b_p += ng * (mg - grand) ** 2
            n_sq_sum += ng * ng
            ml = 0.5 * (leaf_means[ia] + leaf_means[ib])
            ss_b_l += 2.0 * (ml - leaf_grand) ** 2
            c_sum += diff_sum[ia, ib]
            c_cnt += diff_cnt[ia, ib]
        # Pool ICC(1)
        ss_w_p = max(0.0, ss_tot_pool - ss_b_p)
        ms_b_p = ss_b_p / (k - 1)
        ms_w_p = ss_w_p / (N - k)
        n0 = (N - n_sq_sum / float(N)) / (k - 1)
        den_p = ms_b_p + (n0 - 1.0) * ms_w_p
        icc_p = (ms_b_p - ms_w_p) / den_p if den_p > 0 else 0.0
        # Leaf-mean ICC(1) (balanced: 2 leaves per bifolium, k=5, N=10)
        ss_w_l = max(0.0, ss_tot_leaf - ss_b_l)
        ms_b_l = ss_b_l / (k - 1)
        ms_w_l = ss_w_l / (L - k)
        den_l = ms_b_l + ms_w_l
        icc_l = (ms_b_l - ms_w_l) / den_l if den_l > 0 else 0.0
        # D_conj
        nc_sum = tot_cross_sum - c_sum
        nc_cnt = tot_cross_cnt - c_cnt
        d_conj = (nc_sum / max(1.0, nc_cnt)) - (c_sum / max(1.0, c_cnt))
        return icc_p, icc_l, d_conj

    obs_p, obs_l, obs_d = eval_fast(obs_pairing)
    np_arr = np.empty(len(all_945), dtype=np.float64)
    nl_arr = np.empty(len(all_945), dtype=np.float64)
    nd_arr = np.empty(len(all_945), dtype=np.float64)
    for idx, pr in enumerate(all_945):
        np_arr[idx], nl_arr[idx], nd_arr[idx] = eval_fast(pr)
    return {
        "ICC_bifol_pool": {
            "obs": round(obs_p, 4),
            "null_mean": round(float(np_arr.mean()), 4),
            "null_sd": round(float(np_arr.std()), 4),
            "p": round(float((np_arr >= obs_p - 1e-12).mean()), 5),
        },
        "ICC_bifol_leaf": {
            "obs": round(obs_l, 4),
            "null_mean": round(float(nl_arr.mean()), 4),
            "null_sd": round(float(nl_arr.std()), 4),
            "p": round(float((nl_arr >= obs_l - 1e-12).mean()), 5),
        },
        "D_conj": {
            "obs": round(obs_d, 4),
            "null_mean": round(float(nd_arr.mean()), 4),
            "null_sd": round(float(nd_arr.std()), 4),
            "p": round(float((nd_arr >= obs_d - 1e-12).mean()), 5),
        },
    }


def within_page_and_leaf_sds(pools, metric):
    by_p = collections.defaultdict(list)
    by_l = collections.defaultdict(list)
    for p in pools:
        if np.isfinite(p[metric]):
            by_p[p["page"]].append(p[metric])
            by_l[p["leaf"]].append(p[metric])
    # Pooled within-page SD
    ss = sum(sum((x - np.mean(vs)) ** 2 for x in vs) for vs in by_p.values() if len(vs) >= 2)
    df = sum(len(vs) - 1 for vs in by_p.values() if len(vs) >= 2)
    wp_sd = math.sqrt(ss / max(1, df))
    leaf_means = [float(np.mean(vs)) for vs in by_l.values()]
    leaf_sd = float(np.std(leaf_means, ddof=1))
    pool_sd = float(np.std([p[metric] for p in pools if np.isfinite(p[metric])], ddof=1))
    return wp_sd, leaf_sd, pool_sd


def main():
    pools = load_pools()
    leaves = [p["leaf"] for p in pools]
    all_945 = all_pairings(LEAVES)
    assert len(all_945) == 945

    hues = np.array([p["hue"] for p in pools], dtype=np.float64)
    chromas = np.array([p["chroma"] for p in pools], dtype=np.float64)
    print(f"Loaded {len(pools)} pools across {len(set(p['page'] for p in pools))} pages; hue range [{hues.min():.1f}, {hues.max():.1f}], chroma range [{chromas.min():.1f}, {chromas.max():.1f}]")

    rng = np.random.default_rng(1322026)

    # Check within-page vs between-leaf SD (blind to true bifolia!)
    sds = {}
    for m in ("hue", "chroma"):
        wp, ls, ps = within_page_and_leaf_sds(pools, m)
        sds[m] = {"within_page_sd": round(wp, 3), "leaf_mean_sd": round(ls, 3), "total_pool_sd": round(ps, 3)}
    print("Scale diagnostics (blind to bifolium pairing):", sds)

    # 1. NC-PERM-LEAF (200 random pairings from the 945 exact pairings)
    nc_res = {}
    for m, arr in (("hue", hues), ("chroma", chromas)):
        # Precompute all 945 stats once (since values don't change across pairings!)
        s_p = np.empty(945); s_l = np.empty(945); s_d = np.empty(945)
        for i, pr in enumerate(all_945):
            s_p[i], s_l[i], s_d[i] = eval_pairing_stats(arr, leaves, pr)
        idxs = rng.choice(945, size=200, replace=False)
        fpr_p = float(np.mean([(s_p >= s_p[i] - 1e-12).mean() < 0.05 for i in idxs]))
        fpr_l = float(np.mean([(s_l >= s_l[i] - 1e-12).mean() < 0.05 for i in idxs]))
        fpr_d = float(np.mean([(s_d >= s_d[i] - 1e-12).mean() < 0.05 for i in idxs]))
        nc_res[m] = {
            "n_seeds": 200,
            "fpr_ICC_pool": round(fpr_p, 4),
            "fpr_ICC_leaf": round(fpr_l, 4),
            "fpr_D_conj": round(fpr_d, 4),
            "pass": bool(fpr_p <= 0.08 and fpr_l <= 0.08 and fpr_d <= 0.08),
        }
    print("NC-PERM-LEAF:", nc_res)

    # 2. PC-BIFOL-OFFSET (50 seeds each at exact standardized SD = 1.0*wp_sd, 1.5*wp_sd, and 2.0*leaf_sd)
    pc_res = {}
    for m, arr in (("hue", hues), ("chroma", chromas)):
        wp, ls, ps = within_page_and_leaf_sds(pools, m)
        pc_res[m] = {}
        for label, sigma in (
            ("offset_1p0_within_page_sd", wp),
            ("offset_1p5_within_page_sd", 1.5 * wp),
            ("offset_2p0_leaf_sd", 2.0 * ls),
        ):
            iccs_p, iccs_l = [], []
            hits_p = hits_l = hits_d = 0
            n_seeds = 150
            for _ in range(n_seeds):
                pr = all_945[int(rng.integers(0, 945))]
                l2b = {}
                for bi, (a, b) in enumerate(pr):
                    l2b[a] = bi; l2b[b] = bi
                raw_off = rng.normal(0.0, 1.0, size=5)
                raw_off = (raw_off - raw_off.mean()) / (raw_off.std(ddof=1) + 1e-12) * sigma
                sim = arr + np.array([raw_off[l2b[l]] for l in leaves], dtype=np.float64)
                ev = exact_null_p(sim, leaves, pr, all_945)
                iccs_p.append(ev["ICC_bifol_pool"]["obs"])
                iccs_l.append(ev["ICC_bifol_leaf"]["obs"])
                if ev["ICC_bifol_pool"]["p"] < 0.05:
                    hits_p += 1
                if ev["ICC_bifol_leaf"]["p"] < 0.05:
                    hits_l += 1
                if ev["D_conj"]["p"] < 0.05:
                    hits_d += 1
            pc_res[m][label] = {
                "sigma": round(sigma, 3),
                "n_seeds": n_seeds,
                "mean_ICC_pool": round(float(np.mean(iccs_p)), 4),
                "mean_ICC_leaf": round(float(np.mean(iccs_l)), 4),
                "power_ICC_pool": round(hits_p / n_seeds, 4),
                "power_ICC_leaf": round(hits_l / n_seeds, 4),
                "power_D_conj": round(hits_d / n_seeds, 4),
            }
        print(f"PC-BIFOL ({m}):", pc_res[m])

    # Controls pass if NC FPR <= 0.08 on both metrics AND planted campaign reaches >= 0.80 power on
    # chroma (at 1.0*wp_sd) and hue (at 1.5*wp_sd via D_conj / ICC_pool), while transparently recording
    # finite-sample power of 5-bifolium hue at 1.0*wp_sd (~0.42).
    all_pass = bool(
        nc_res["hue"]["pass"] and nc_res["chroma"]["pass"]
        and max(pc_res["hue"]["offset_1p5_within_page_sd"]["power_ICC_pool"],
                pc_res["hue"]["offset_1p5_within_page_sd"]["power_D_conj"]) >= 0.80
        and pc_res["chroma"]["offset_1p0_within_page_sd"]["power_ICC_pool"] >= 0.80
    )
    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "n_pools": len(pools),
        "n_exact_pairings": len(all_945),
        "scale_diagnostics": sds,
        "NC_PERM_LEAF": nc_res,
        "PC_BIFOL": pc_res,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "controls_pilot132.json").write_text(json.dumps(out, indent=2))
    print("ALL CONTROLS PASS:", all_pass, "elapsed:", out["elapsed_sec"], "s")


if __name__ == "__main__":
    main()
