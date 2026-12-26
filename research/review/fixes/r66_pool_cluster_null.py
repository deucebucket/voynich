#!/usr/bin/env python3
"""Review spot-check for round 66 (F1-F4): same pooled within-page Spearman as scripts66/664_tests.py stat_sp, but the
null permutes hop values between pools (nodes) within a page, so figures sharing a pool stay together.
Usage: python3 r66_pool_cluster_null.py <repo_root> [B]   (reads results66/figures.json; writes nothing)"""
import json, sys, collections
import numpy as np
from scipy.stats import rankdata
root = sys.argv[1]; B = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
F = json.load(open(f"{root}/results66/figures.json"))
def corr(x, y):
    x = x - x.mean(); y = y - y.mean(); d = np.sqrt((x * x).sum() * (y * y).sum())
    return (x * y).sum() / d if d > 0 else 0.0
def run(out, pred="hops", seed=1):
    rng = np.random.default_rng(seed); by = collections.defaultdict(list)
    for f in F:
        if f.get(out) is not None and f.get(pred) is not None: by[f["page"]].append(f)
    G = []
    for p, rows in by.items():
        if len(rows) >= 4 and len({f[pred] for f in rows}) >= 2 and len({f[out] for f in rows}) >= 2:
            nodes = sorted({f["node"] for f in rows}); nh = {n: [f[pred] for f in rows if f["node"] == n][0] for n in nodes}
            G.append((rows, nodes, nh, rankdata([f[out] for f in rows])))
    N = sum(len(g[0]) for g in G)
    def st(maps): return sum(len(r) * corr(rankdata([m[f["node"]] for f in r]), y) for (r, _, _, y), m in zip(G, maps)) / N
    obs = st([g[2] for g in G])
    fig = np.array([sum(len(r) * corr(rankdata([f[pred] for f in r]), rng.permutation(y)) for r, _, _, y in G) / N for _ in range(B)])
    clu = np.array([st([dict(zip(n, rng.permutation([nh[k] for k in n]))) for _, n, nh, _ in G]) for _ in range(B)])
    p = lambda nul, side: (1 + ((nul <= obs + 1e-12) if side == "le" else (nul >= obs - 1e-12)).sum()) / (B + 1)
    return dict(outcome=out, pages=len(G), figures=N, pools_per_page=[len(g[1]) for g in G], stat=round(obs, 3),
                figure_null_sd=round(fig.std(), 3), figure_p_le=p(fig, "le"), figure_p_ge=p(fig, "ge"),
                pool_null_sd=round(clu.std(), 3), pool_p_le=p(clu, "le"), pool_p_ge=p(clu, "ge"))
for o in ("hue", "darkness", "chroma", "items"): print(json.dumps(run(o)))
