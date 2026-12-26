"""v2 per-image pipeline: ink probability (v1 fusion and/or U-Net) -> optional paint suppression -> mask ->
skeleton -> v2 graph stages -> strokes. Output dict is the same shape as v1 trace.trace_image, so v1's
grouping, export and metrics code work unchanged.

cfg keys (defaults = final v2; the ablation ladder switches them, see docs/stroketrace/V2_PLAN.md):
  prob:   "v1" (v1 learned fusion) | "unet" (U-Net ink head) | "mix" (mean of both)
  paint:  bool, multiply the probability by (1 - paint posterior) of the per-page colour model
  graph:  "v1" | "v21" (prune + bridging, v1 chaining) | "v2" (+ junction collapse and continuation linking)
  centre: bool, use the U-Net centreline head to build the skeleton (instead of thinning the ink mask)
  heavy:  bool, also thin ink-mask parts > heavy_px from any centreline ridge (thick dark glyphs; v2.3.1)
  hair:   bool, keep v1's full probability on thin v1 structures (hairlines; v2.3.1)
  v2.5 stroke-assembly flags (assembly.py; off unless set): ridge_fill, leg_prune, end_extend
"""
import numpy as np
import cv2

from .. import enhance, trace as T, skeleton as S
from . import graph2 as G

V2_DEFAULTS = dict(T.DEFAULTS, hair_w=2.5, heavy_px=3.0, heavy_max_px=90, hole_w2=0.12, keep_p=0.55, edge_gap_px=10, edge_angle=55.0, edge_min_p=0.25,
                   collapse_factor=1.0, collapse_px=8.0, link_turn=50.0, link_w=40.0, centre_t=0.5)
# v2.5 stroke-assembly parameters, kept OUT of V2_DEFAULTS so the book-run params_hash (cli2) of the shipped rung
# does not change; they are used only when a v2.5 flag is set
ASM_DEFAULTS = dict(fill_len_w=1.5, fill_reach=2.5, leg_w=1.0, leg_p=0.5, leg_min_px=3.0, end_ext_w=1.0)


def params(cfg=None, prm=None):
    """Effective parameters: V2_DEFAULTS + ASM_DEFAULTS, then the config's own prm, then caller overrides."""
    out = dict(V2_DEFAULTS)
    for d in (ASM_DEFAULTS, (cfg or {}).get("prm", {}), prm or {}):
        out.update(d)
    return out


def mask_from_prob(p, prm):
    return T.ink_mask(p, prm)


def build_strokes(p, m, prm, graph="v2", width_src=None, sk=None, trace=False, cfg=None):
    """Mask (and probability) -> strokes, junctions. Mirrors v1 trace_image after the mask step.

    trace=True appends a dict of per-stage edge lists (graph / pruned / bridged, chains) to the return tuple
    (used by loss.py). cfg: the trace config, for the v2.5 stroke-assembly flags (see assembly.py)."""
    cfg = cfg or {}
    dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    width = np.maximum(2.0 * dt - 1.0, 1.0) * m
    if width_src is not None:
        width = np.maximum(width, width_src)
    if sk is None:
        sk = S.thin(m)
    nodes, edges = S.graph(sk)
    tr = dict(graph=list(edges), graph_nodes=[n for n in nodes if n["kind"] == "junction"])
    if graph == "v1":
        edges = S.prune(nodes, edges, width, factor=prm["spur_factor"])
        tr["pruned"] = list(edges)
        edges, nb = S.bridge(nodes, edges, p, np.maximum(width, 1.0), max_gap_w=prm["bridge_gap_w"],
                             max_gap_px=prm["bridge_gap_px"], max_angle=prm["bridge_angle"], min_mean_p=prm["bridge_min_p"])
        tr["bridged"] = list(edges)
        chains, _ = S.strokes(nodes, edges, max_turn=prm["max_turn"])
    else:
        wd = np.maximum(width, 1.0)
        if cfg.get("leg_prune"):          # v2.5: junction-aware pruning (keep legs >= leg_w x body width with ink)
            from . import assembly as A
            edges = A.prune_legs(nodes, edges, wd, p, factor=prm["spur_factor"], leg_w=prm["leg_w"], leg_p=prm["leg_p"],
                                 min_px=prm["leg_min_px"])
        else:
            edges = G.prune(nodes, edges, wd, factor=prm["spur_factor"], prob=p, keep_p=prm["keep_p"])
        tr["pruned"] = list(edges)
        edges, nb, ne = G.bridge(nodes, edges, p, wd, max_gap_w=prm["bridge_gap_w"],
                                 max_gap_px=prm["bridge_gap_px"], max_angle=prm["bridge_angle"], min_mean_p=prm["bridge_min_p"],
                                 edge_gap_px=prm["edge_gap_px"], edge_angle=prm["edge_angle"], edge_min_p=prm["edge_min_p"])
        nb += ne
        if cfg.get("end_extend"):          # v2.5: continue free ends to the mask edge (undo thinning retraction)
            from . import assembly as A
            edges, _ = A.extend_ends(nodes, edges, m, wd, ext_w=prm["end_ext_w"])
        tr["bridged"] = list(edges)
        if graph == "v21":                 # ladder rung v2.1: leg/loop preservation only, v1 chaining and junctions
            chains, _ = S.strokes(nodes, edges, max_turn=prm["max_turn"])
        else:                              # v2.4: + junction-cluster collapse and continuation linking
            nodes, edges = G.collapse_junctions(nodes, edges, wd, factor=prm["collapse_factor"], max_px=prm["collapse_px"])
            chains, _ = G.link(nodes, edges, wd, max_turn=prm["link_turn"], w_weight=prm["link_w"])
    tr["pruned_nodes"] = tr["bridged_nodes"] = tr["graph_nodes"]
    tr["chains"] = chains
    if trace:
        return nodes, edges, chains, width, nb, sk, tr
    return nodes, edges, chains, width, nb, sk


def strokes_out(chains, nodes, edges, p, width, prm):
    """v1 stroke attribute code (trace.trace_image second half), shared."""
    deg = S._degree(nodes, edges)
    H, W = p.shape
    out = []
    for ch in chains:
        path = ch["path"]
        L = S.path_len(path)
        if L < prm["min_stroke_px"]:
            continue
        if L < prm["speck_len"] and T.ch_free(ch, edges, deg) and float(
                p[np.clip(path[:, 0].astype(int), 0, H - 1), np.clip(path[:, 1].astype(int), 0, W - 1)].mean()) < prm["speck_p"]:
            continue
        rs = S.resample(S.smooth(path, 5), 1.0)
        iy = np.clip(rs[:, 0].round().astype(int), 0, H - 1)
        ix = np.clip(rs[:, 1].round().astype(int), 0, W - 1)
        w = width[iy, ix]
        w = np.where(w > 0, w, np.maximum(1.0, np.median(w[w > 0]) if (w > 0).any() else 1.0))
        pr = p[iy, ix]
        e0, e1 = edges[ch["edges"][0]], edges[ch["edges"][-1]]
        a0 = e0["a"] if np.array_equal(e0["path"][0], path[0].astype(np.int32)) else e0["b"]
        a1 = e1["b"] if np.array_equal(e1["path"][-1], path[-1].astype(np.int32)) else e1["a"]
        free0, free1 = deg[a0] == 1, deg[a1] == 1
        closed = bool(np.hypot(*(path[0] - path[-1])) < 1.5 and L > 6)
        direc, tap = T.direction_estimate(w, free0, free1, prm["taper_ratio"])
        simp = S.simplify(rs, 0.7)
        sy = np.clip(simp[:, 0].round().astype(int), 0, H - 1)
        sx = np.clip(simp[:, 1].round().astype(int), 0, W - 1)
        sw = width[sy, sx]
        sw = np.where(sw > 0, sw, float(np.median(w)))
        out.append(dict(pts=simp[:, ::-1].astype(np.float32), w=sw.astype(np.float32), dense=rs[:, ::-1].astype(np.float32),
                        dense_w=w.astype(np.float32), length=round(L, 1), mean_w=round(float(np.median(w)), 2),
                        mean_p=round(float(pr.mean()), 3), min_p=round(float(np.percentile(pr, 10)), 3),
                        bridged=bool(ch["bridged"]), free_ends=[bool(free0), bool(free1)], closed=closed,
                        nodes=[int(a0), int(a1)], direction=direc, taper=tap))
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for st in out:
        a, b = st["nodes"]
        parent[find(a)] = find(b)
    for e in edges:
        parent[find(e["a"])] = find(e["b"])
    for st in out:
        st["comp"] = int(find(st["nodes"][0]))
    return out


def trace_image(rgb, cfg=None, prm=None, model=None, probs=None, keep_maps=False):
    """probs: optional dict of precomputed maps {"v1": p, "unet": p, "centre": c, "paint": q}."""
    cfg = dict(dict(prob="v1", paint=False, graph="v2", centre=False), **(cfg or {}))
    prm = params(cfg, prm)                                            # per-config parameters, then caller overrides
    probs = dict(probs or {})
    if cfg["prob"] in ("v1", "mix") and "v1" not in probs:
        probs["v1"] = enhance.ink_probability(rgb, prm["stroke_px"], model=model)
    if cfg["prob"] in ("unet", "mix") or cfg["centre"]:
        if "unet" not in probs:
            from . import unet
            probs.update(unet.predict(rgb))
    if cfg["paint"] and "paint" not in probs:
        from . import paint
        probs["paint"] = paint.paint_posterior(rgb)
    if cfg["prob"] == "v1":
        p = probs["v1"]
    elif cfg["prob"] == "unet":
        p = probs["unet"]
    else:
        p = 0.5 * (probs["v1"] + probs["unet"])
    p = p.astype(np.float32)
    if cfg.get("hair"):
        # hairline sensitivity from the multi-contrast fusion: on THIN v1 structures (half-width <= hair_w px) the v1
        # probability is used as is instead of being halved by a U-Net that missed them
        v1m = (probs["v1"] >= 0.5).astype(np.uint8)
        dtv = cv2.distanceTransform(v1m, cv2.DIST_L2, 3)
        thin0 = ((v1m > 0) & (cv2.dilate(dtv, np.ones((5, 5), np.uint8)) <= prm["hair_w"])).astype(np.uint8)
        thin_v1 = cv2.dilate(thin0, np.ones((3, 3), np.uint8)) > 0
        p = np.where(thin_v1, np.maximum(p, probs["v1"].astype(np.float32)), p)
    if cfg["paint"]:
        p = p * (1.0 - probs["paint"]).astype(np.float32)
    m = mask_from_prob(p, prm)
    sk = None
    if cfg["centre"]:
        c = probs["centre"]
        ridge = (c >= prm["centre_t"]) & m
        sk = S.thin(ridge)
        if cfg.get("ridge_fill"):
            # v2.5: add the mask-skeleton branches the centre ridge misses (assembly.ridge_fill)
            from . import assembly as A
            dtm = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
            sk = A.ridge_fill(sk, m, np.maximum(2.0 * dtm - 1.0, 1.0) * m, fill_len_w=prm["fill_len_w"], reach=prm["fill_reach"])
        if cfg.get("heavy"):
            # heavy dark ink the centreline head misses (thick or short dark strokes: dark minims, filled loops):
            # per connected mask component, if the ridge covers < 30 % of the component's own mask skeleton AND both
            # ink models agree it is ink (mean v1 >= 0.8, mean U-Net >= 0.6) AND it is glyph-sized, the component's own
            # mask skeleton is used (paint rims and stains fail the agreement test)
            n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
            msk = S.thin(m)
            for i in range(1, n):
                x, y, w, h, a = st[i]
                if a < 20 or max(w, h) > prm["heavy_max_px"]:
                    continue
                cm = lab[y:y + h, x:x + w] == i
                own = msk[y:y + h, x:x + w] & cm
                if own.sum() < 3:
                    continue
                rid = cv2.dilate(sk[y:y + h, x:x + w].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
                if (own & rid).sum() >= 0.3 * own.sum():
                    continue
                if probs["v1"][y:y + h, x:x + w][cm].mean() < 0.8 or probs["unet"][y:y + h, x:x + w][cm].mean() < 0.6:
                    continue
                sk[y:y + h, x:x + w] |= own
    nodes, edges, chains, width, nb, sk = build_strokes(p, m, prm, graph=cfg["graph"], sk=sk, cfg=cfg)
    out = strokes_out(chains, nodes, edges, p, width, prm)
    junc = G.junction_points(nodes, edges)
    res = dict(strokes=out, junctions=[(x, y) for (y, x) in junc], n_bridges=nb, shape=p.shape)
    if keep_maps:
        res.update(prob=p, mask=m, skel=sk, width=width, probs=probs)
    return res
