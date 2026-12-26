#!/usr/bin/env python3
"""Round 132 Step 2: Real Voynich Bath Paint Bifolium ICC & Campaign Test (#294).

Requires results132/controls_pilot132.json with all_controls_pass == True.
Computes:
  1) Exact 945-leaf-pairing null tests on hue, chroma (primary) and darkness, blue_share (secondary),
     both raw and hop+height-residualized.
  2) Secondary geometric clustering: within-page ICC, within-leaf ICC, unfolded bifolium sheet-side,
     and open facing spreads.
  3) Round-66 chroma/hue vs height robustness with bifolium and page fixed effects.
Writes results132/bath_paint_bifolium132.json.
"""
import collections
import importlib.util
import json
import pathlib
import sys
import time
import numpy as np
from scipy.stats import spearmanr

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("p132", HERE / "1321_controls_pilot.py")
P132 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P132)

RES = P132.RES
T0 = time.time()

# Unfolded sheet-side pairs (9 pairs with both pages illustrated; f76r is text-only)
SHEET_SIDES = [
    ("f75r", "f84v"), ("f75v", "f84r"),
    ("f76v", "f83r"),
    ("f77r", "f82v"), ("f77v", "f82r"),
    ("f78r", "f81v"), ("f78v", "f81r"),
    ("f79r", "f80v"), ("f79v", "f80r"),
]
# Open facing spreads (8 spreads with both pages illustrated; f75v-f76r skipped because f76r is text-only)
OPEN_SPREADS = [
    ("f76v", "f77r"), ("f77v", "f78r"), ("f78v", "f79r"), ("f79v", "f80r"),
    ("f80v", "f81r"), ("f81v", "f82r"), ("f82v", "f83r"), ("f83v", "f84r"),
]


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [0.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        out[i] = min(1.0, max(prev, pvals[i] * (m - rank)))
        prev = out[i]
    return out


def pair_similarity_perm(page_means, pairs, n_perm=5000, seed=132901):
    """Test whether pairs of pages (sheet-sides or open spreads) have smaller |diff| than random cross-leaf page pairs."""
    pages = sorted(page_means)
    rng = np.random.default_rng(seed)
    valid = [(a, b) for a, b in pairs if a in page_means and b in page_means]
    obs_diff = float(np.mean([abs(page_means[a] - page_means[b]) for a, b in valid]))
    # All cross-leaf pairs
    all_cross = [(pages[i], pages[j]) for i in range(len(pages)) for j in range(i + 1, len(pages))
                 if pages[i][:-1] != pages[j][:-1]]
    null_diffs = np.empty(n_perm, dtype=np.float64)
    for k in range(n_perm):
        perm = rng.permutation(pages)
        mp = dict(zip(pages, perm))
        null_diffs[k] = float(np.mean([abs(page_means[mp[a]] - page_means[mp[b]]) for a, b in valid]))
    p_val = float((np.sum(null_diffs <= obs_diff + 1e-12) + 1) / (n_perm + 1))
    # Also Pearson r across the pairs (symmetrized)
    xs = [page_means[a] for a, b in valid] + [page_means[b] for a, b in valid]
    ys = [page_means[b] for a, b in valid] + [page_means[a] for a, b in valid]
    r_sym = float(np.corrcoef(xs, ys)[0, 1]) if len(valid) >= 3 else 0.0
    return {
        "n_pairs": len(valid),
        "obs_mean_abs_diff": round(obs_diff, 4),
        "null_mean_abs_diff": round(float(null_diffs.mean()), 4),
        "null_sd": round(float(null_diffs.std()), 4),
        "r_sym": round(r_sym, 4),
        "p_more_alike": round(p_val, 5),
    }


def main():
    pilot = json.loads((RES / "controls_pilot132.json").read_text())
    assert pilot["all_controls_pass"], "Controls pilot did not pass!"

    pools = P132.load_pools()
    leaves = [p["leaf"] for p in pools]
    pages = [p["page"] for p in pools]
    all_945 = P132.all_pairings(P132.LEAVES)

    bifol_res = {}
    for m in ("hue", "chroma", "darkness", "blue_share"):
        raw = np.array([p[m] for p in pools], dtype=np.float64)
        res = P132.residualize_hops_height(pools, m)
        ev_raw = P132.exact_null_p(raw, leaves, P132.TRUE_BIFOLIA, all_945)
        ev_res = P132.exact_null_p(res, leaves, P132.TRUE_BIFOLIA, all_945)
        # Also page-level and leaf-level ICC (descriptive)
        icc_page = P132.icc_oneway(raw, pages)
        icc_leaf_within = P132.icc_oneway(raw, leaves)
        # Leaf means per bifolium for inspection
        by_leaf = collections.defaultdict(list)
        by_page = collections.defaultdict(list)
        for p, v in zip(pools, raw):
            if np.isfinite(v):
                by_leaf[p["leaf"]].append(v)
                by_page[p["page"]].append(v)
        leaf_means = {l: round(float(np.mean(vs)), 3) for l, vs in sorted(by_leaf.items())}
        page_means = {pg: float(np.mean(vs)) for pg, vs in sorted(by_page.items())}
        sheet_side = pair_similarity_perm(page_means, SHEET_SIDES, n_perm=5000, seed=132901)
        open_spread = pair_similarity_perm(page_means, OPEN_SPREADS, n_perm=5000, seed=132902)
        bifol_res[m] = {
            "raw": ev_raw,
            "residualized_hops_height": ev_res,
            "ICC_page_descriptive": round(icc_page, 4),
            "ICC_leaf_descriptive": round(icc_leaf_within, 4),
            "sheet_side_pairs": sheet_side,
            "open_spread_pairs": open_spread,
            "leaf_means": leaf_means,
        }

    # Holm correction across primary metrics (hue, chroma)
    prim = ("hue", "chroma")
    for mode in ("raw", "residualized_hops_height"):
        for stat in ("ICC_bifol_pool", "ICC_bifol_leaf", "D_conj"):
            pvals = [bifol_res[m][mode][stat]["p"] for m in prim]
            ph = holm(pvals)
            for m, hv in zip(prim, ph):
                bifol_res[m][mode][stat]["p_holm"] = round(hv, 5)

    # Check Round-66 chroma/hue vs height robustness with bifolium FE vs page FE (at pool level)
    l2b = {l: bi for bi, (a, b) in enumerate(P132.TRUE_BIFOLIA) for l in (a, b)}
    r66_check = {}
    for m in ("chroma", "hue", "darkness"):
        rows = [(p["height"], p[m], l2b[p["leaf"]], p["page"]) for p in pools if np.isfinite(p["height"]) and np.isfinite(p[m])]
        h = np.array([r[0] for r in rows])
        y = np.array([r[1] for r in rows])
        b_id = np.array([r[2] for r in rows])
        pg_id = [r[3] for r in rows]
        # Pooled raw Spearman
        rho_raw, p_raw = spearmanr(h, y)
        # Bifolium-demeaned Spearman
        y_bd = y - np.array([y[b_id == b].mean() for b in b_id])
        h_bd = h - np.array([h[b_id == b].mean() for b in b_id])
        rho_bfe, p_bfe = spearmanr(h_bd, y_bd)
        # Page-demeaned Spearman
        y_pd = y - np.array([np.mean([y[j] for j in range(len(y)) if pg_id[j] == pg]) for pg in pg_id])
        h_pd = h - np.array([np.mean([h[j] for j in range(len(h)) if pg_id[j] == pg]) for pg in pg_id])
        rho_pfe, p_pfe = spearmanr(h_pd, y_pd)
        r66_check[m] = {
            "n_pools": len(rows),
            "raw_spearman": {"rho": round(float(rho_raw), 4), "p": round(float(p_raw), 5)},
            "bifolium_demeaned_spearman": {"rho": round(float(rho_bfe), 4), "p": round(float(p_bfe), 5)},
            "page_demeaned_spearman": {"rho": round(float(rho_pfe), 4), "p": round(float(p_pfe), 5)},
        }

    # Preregistered verdict
    campaign = any(
        bifol_res[m]["raw"]["ICC_bifol_pool"]["p_holm"] < 0.05
        and bifol_res[m]["raw"]["ICC_bifol_pool"]["obs"] >= 0.30
        and bifol_res[m]["residualized_hops_height"]["ICC_bifol_pool"]["p_holm"] < 0.05
        for m in prim
    )
    verdict = "PAINTING_CAMPAIGN_BIFOLIUM" if campaign else "CONTENT_OR_PAGE_LOCAL_NO_BIFOLIUM_CAMPAIGN"

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "verdict": verdict,
        "n_pools": len(pools),
        "metrics": bifol_res,
        "r66_height_robustness_at_pool_level": r66_check,
        "elapsed_sec": round(time.time() - T0, 2),
    }
    (RES / "bath_paint_bifolium132.json").write_text(json.dumps(out, indent=2))
    print("VERDICT:", verdict)
    for m in ("hue", "chroma", "darkness", "blue_share"):
        r = bifol_res[m]["raw"]
        rs = bifol_res[m]["residualized_hops_height"]
        print(f"=== {m.upper()} (ICC_page={bifol_res[m]['ICC_page_descriptive']:.3f}, ICC_leaf={bifol_res[m]['ICC_leaf_descriptive']:.3f}) ===")
        print(f"  RAW : ICC_pool={r['ICC_bifol_pool']['obs']:+.3f} (p={r['ICC_bifol_pool']['p']:.4f}, p_holm={r['ICC_bifol_pool'].get('p_holm')}) | ICC_leaf={r['ICC_bifol_leaf']['obs']:+.3f} (p={r['ICC_bifol_leaf']['p']:.4f}) | D_conj={r['D_conj']['obs']:+.3f} (p={r['D_conj']['p']:.4f})")
        print(f"  RES : ICC_pool={rs['ICC_bifol_pool']['obs']:+.3f} (p={rs['ICC_bifol_pool']['p']:.4f}, p_holm={rs['ICC_bifol_pool'].get('p_holm')}) | ICC_leaf={rs['ICC_bifol_leaf']['obs']:+.3f} (p={rs['ICC_bifol_leaf']['p']:.4f}) | D_conj={rs['D_conj']['obs']:+.3f} (p={rs['D_conj']['p']:.4f})")
        print(f"  SHEET-SIDE: diff={bifol_res[m]['sheet_side_pairs']['obs_mean_abs_diff']:.2f} vs {bifol_res[m]['sheet_side_pairs']['null_mean_abs_diff']:.2f} (r={bifol_res[m]['sheet_side_pairs']['r_sym']:+.3f}, p={bifol_res[m]['sheet_side_pairs']['p_more_alike']:.4f})")
        print(f"  SPREAD    : diff={bifol_res[m]['open_spread_pairs']['obs_mean_abs_diff']:.2f} vs {bifol_res[m]['open_spread_pairs']['null_mean_abs_diff']:.2f} (r={bifol_res[m]['open_spread_pairs']['r_sym']:+.3f}, p={bifol_res[m]['open_spread_pairs']['p_more_alike']:.4f})")
    print("R66 height robustness:", json.dumps(r66_check, indent=2))


if __name__ == "__main__":
    main()
