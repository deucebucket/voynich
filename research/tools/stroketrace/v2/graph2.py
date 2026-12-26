# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""v2 stroke-graph stages (on top of v1 skeleton.graph): spur pruning by body width, end-to-edge bridging,
junction-cluster collapse and continuation linking by direction + width.

Why (dev diagnosis, f54r regression cases):
- v1 `skeleton.prune` measured a spur's width at its junction end, where a thick crossing inflates the
  distance transform; short real legs next to crossings (Owner's report [project hypothesis, see Research Questions in the ledger]) were pruned. Here the
  width is the median along the spur body, away from the junction.
- v1 bridged free end to free end only. A loop whose side stops a few px short of the other side (a
  T-gap, Owner's report [project hypothesis, see Research Questions in the ledger]) stayed open and its side was then pruned. Here a free end may also
  bridge onto the interior of another edge.
- A thick crossing often skeletonises into two degree-3 nodes joined by a very short edge; it is one
  junction (v1 junction precision 0.33). Such inner edges are collapsed into one node before chaining.
All arrays are (y, x) like v1's skeleton module.
"""
import math
from collections import defaultdict

import numpy as np

from .. import skeleton as S


def degree(nodes, edges):
    return S._degree(nodes, edges)


def _body_width(path, width, skip):
    """Median width along a path, ignoring `skip` px at the junction end (path[0] side is the junction)."""
    p = path[int(min(len(path) - 1, max(0, skip))):]
    if len(p) == 0:
        p = path
    w = width[p[:, 0], p[:, 1]]
    w = w[w > 0]
    return float(np.median(w)) if len(w) else 1.0


def prune(nodes, edges, width, factor=1.6, min_px=4.0, rounds=2, prob=None, keep_p=None):
    """Drop spur edges (one end free, other at a junction) shorter than factor x their BODY width.

    The body width is the median width of the spur after skipping the part inside the junction's own
    width (the crossing blob). With `prob` and `keep_p`, spurs whose mean ink probability is >= keep_p
    and whose length >= 1.0 x body width are kept (a short but real leg)."""
    for _ in range(rounds):
        deg = degree(nodes, edges)
        keep, removed = [], False
        for e in edges:
            a, b = e["a"], e["b"]
            free_a, free_b = deg[a] == 1, deg[b] == 1
            if (free_a ^ free_b) and a != b:
                p = e["path"] if free_b else e["path"][::-1]           # p[0] at the junction
                wj = float(width[p[0][0], p[0][1]])
                wb = _body_width(p, width, skip=0.5 * wj)
                L = S.path_len(p) - 0.5 * wj                          # length outside the junction blob
                if L < max(min_px, factor * wb):
                    strong = False
                    if prob is not None and keep_p is not None and L >= max(min_px, 1.0 * wb):
                        q = p[int(min(len(p) - 1, 0.5 * wj)):]
                        strong = float(prob[q[:, 0], q[:, 1]].mean()) >= keep_p
                    if not strong:
                        removed = True
                        continue
            keep.append(e)
        edges = keep
        if not removed:
            break
    return edges


def _end_dir(path, at_start, skip=0, k=10):
    """Unit direction pointing OUT of the path at one end, fitted over k px after skipping `skip` px
    from the end (skeleton paths bend toward a junction inside a thick blob)."""
    p = path.astype(np.float32)
    if not at_start:
        p = p[::-1]
    n = len(p)
    if n < 2:
        return np.array([0.0, 0.0])
    s0 = int(min(max(0, skip), max(0, n - 3)))
    s1 = int(min(n - 1, s0 + k))
    v = p[s0] - p[s1]
    if s0 > 0:                                   # direction of the far part, anchored at the end
        v = p[0] - p[s1] if np.hypot(*(p[0] - p[s1])) > 0 else v
    nv = np.hypot(*v)
    return v / nv if nv > 0 else v


def bridge(nodes, edges, prob, width, max_gap_w=2.6, max_gap_px=16, max_angle=40.0, min_mean_p=0.12,
           edge_gap_px=10, edge_angle=55.0, edge_min_p=0.25):
    """v1 end-to-end bridging, then end-to-edge bridging (a free end onto the interior of another edge).

    End-to-edge: the gap must be <= min(edge_gap_px, 2 x width), the free end's tangent must point at the
    target within edge_angle, the mean ink probability along the gap >= edge_min_p, and the target point
    must not be within 3 px of the free end's own edge (no self-snapping across a stroke width)."""
    edges, nb = S.bridge(nodes, edges, prob, width, max_gap_w=max_gap_w, max_gap_px=max_gap_px,
                         max_angle=max_angle, min_mean_p=min_mean_p)
    deg = degree(nodes, edges)
    # index edge interior pixels
    pix, owner = [], []
    for k, e in enumerate(edges):
        p = e["path"]
        if len(p) > 6:
            pix.append(p[3:-3]); owner.append(np.full(len(p) - 6, k))
    if not pix:
        return edges, nb, 0
    P = np.concatenate(pix).astype(np.float32); O = np.concatenate(owner)
    new_nodes = []
    splits = defaultdict(list)                  # edge -> [(index in path, new node id)]
    added = 0
    used_ends = set()
    for k, e in enumerate(list(edges)):
        for at_start, ni in ((True, e["a"]), (False, e["b"])):
            if deg[ni] != 1 or e["a"] == e["b"] or ni in used_ends:
                continue
            y, x = e["path"][0] if at_start else e["path"][-1]
            w = max(float(width[y, x]), 2.0)
            lim = min(edge_gap_px, 2.0 * w + 2)
            d = np.hypot(P[:, 0] - y, P[:, 1] - x)
            cand = np.nonzero((d > 1.5) & (d <= lim) & (O != k))[0]
            if len(cand) == 0:
                continue
            dvec = _end_dir(e["path"], at_start)
            best = None
            for i in cand[np.argsort(d[cand])][:40]:
                v = (P[i] - [y, x]) / d[i]
                ang = math.degrees(math.acos(np.clip(float(np.dot(dvec, v)), -1, 1)))
                if ang > edge_angle:
                    continue
                n = int(d[i]) + 2
                ys = np.linspace(y, P[i][0], n).round().astype(int)
                xs = np.linspace(x, P[i][1], n).round().astype(int)
                mp = float(prob[ys, xs].mean())
                if mp < edge_min_p:
                    continue
                score = ang / edge_angle + d[i] / lim - mp
                if best is None or score < best[0]:
                    best = (score, i, ys, xs)
            if best is None:
                continue
            _, i, ys, xs = best
            tk = int(O[i]); te = edges[tk]
            ty, tx = int(P[i][0]), int(P[i][1])
            idx = int(np.argmin(np.hypot(te["path"][:, 0] - ty, te["path"][:, 1] - tx)))
            nid = len(nodes) + len(new_nodes)
            new_nodes.append(dict(y=ty, x=tx, kind="junction", pix=[(ty, tx)]))
            splits[tk].append((idx, nid))
            edges.append(dict(a=ni, b=nid, path=np.stack([ys, xs], 1).astype(np.int32), bridged=True))
            used_ends.add(ni)
            added += 1
    nodes.extend(new_nodes)
    if splits:
        out = []
        for k, e in enumerate(edges):
            if k not in splits:
                out.append(e); continue
            cuts = sorted(splits[k])
            prev_i, prev_n = 0, e["a"]
            for idx, nid in cuts:
                idx = max(1, min(len(e["path"]) - 2, idx))
                if idx <= prev_i:
                    continue
                out.append(dict(a=prev_n, b=nid, path=e["path"][prev_i:idx + 1], bridged=e.get("bridged", False)))
                prev_i, prev_n = idx, nid
            out.append(dict(a=prev_n, b=e["b"], path=e["path"][prev_i:], bridged=e.get("bridged", False)))
        edges = out
    return edges, nb, added


def collapse_junctions(nodes, edges, width, factor=1.0, max_px=8.0):
    """Merge pairs of junction nodes joined by an edge shorter than min(max_px, factor x local width)
    into one node (at the edge midpoint). Returns (nodes, edges) with the short edges removed."""
    deg = degree(nodes, edges)
    parent = list(range(len(nodes)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    drop = set()
    for k, e in enumerate(edges):
        a, b = e["a"], e["b"]
        if a == b or deg[a] < 3 or deg[b] < 3:
            continue
        p = e["path"]
        mid = p[len(p) // 2]
        lim = min(max_px, factor * max(float(width[mid[0], mid[1]]), 2.0))
        if S.path_len(p) <= lim:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra
                drop.add(k)
    if not drop:
        return nodes, edges
    groups = defaultdict(list)
    for i in range(len(nodes)):
        groups[find(i)].append(i)
    for r, members in groups.items():
        if len(members) > 1:
            ys = [nodes[m]["y"] for m in members]; xs = [nodes[m]["x"] for m in members]
            nodes[r] = dict(nodes[r], y=int(round(np.mean(ys))), x=int(round(np.mean(xs))), kind="junction")
    out = []
    for k, e in enumerate(edges):
        if k in drop:
            continue
        e = dict(e, a=find(e["a"]), b=find(e["b"]))
        # re-anchor the path ends on the merged node so chaining sees continuous geometry
        out.append(e)
    return nodes, out


def link(nodes, edges, width, max_turn=50.0, w_weight=40.0, k_dir=10):
    """Chain edges into strokes by good continuation through junctions.

    Cost of joining two edge ends at a node = turn angle (deg, directions fitted beyond the junction
    blob) + w_weight x |w1 - w2| / max(w1, w2) (width continuity). At each node the pairs are taken
    greedily, cheapest first, if turn <= max_turn. At a degree-4 node (an X crossing) the opposite pairs
    win naturally. Returns (strokes as in v1 skeleton.strokes, link map)."""
    inc = defaultdict(list)
    for k, e in enumerate(edges):
        inc[e["a"]].append((k, True))
        inc[e["b"]].append((k, False))
    lk = {}
    for ni, lst in inc.items():
        if len(lst) < 2 or nodes[ni].get("kind") == "loop":
            continue
        ny, nx = int(round(nodes[ni]["y"])), int(round(nodes[ni]["x"]))
        wn = float(width[min(max(ny, 0), width.shape[0] - 1), min(max(nx, 0), width.shape[1] - 1)])
        info = []
        for k, s in lst:
            p = edges[k]["path"] if s else edges[k]["path"][::-1]
            d = _end_dir(p, True, skip=int(0.6 * wn), k=k_dir)
            wb = _body_width(p, width, skip=0.6 * wn)
            info.append((d, wb, (k, s)))
        pairs = []
        for i in range(len(info)):
            for j in range(i + 1, len(info)):
                if info[i][2][0] == info[j][2][0] and len(lst) > 2:
                    continue
                c = float(np.dot(info[i][0], -info[j][0]))
                turn = math.degrees(math.acos(np.clip(c, -1, 1)))
                if turn > max_turn:
                    continue
                w1, w2 = info[i][1], info[j][1]
                cost = turn + w_weight * abs(w1 - w2) / max(w1, w2, 1e-6)
                pairs.append((cost, i, j))
        pairs.sort()
        used = set()
        for cost, i, j in pairs:
            if i in used or j in used:
                continue
            used.add(i); used.add(j)
            lk[info[i][2]] = info[j][2]
            lk[info[j][2]] = info[i][2]
    return _walk(edges, lk), lk


def _walk(edges, lk):
    done, out = set(), []
    for k in range(len(edges)):
        if k in done:
            continue
        cur, at_start, seen = k, True, {k}
        while (cur, at_start) in lk:
            k2, s2 = lk[(cur, at_start)]
            if k2 in seen:
                break
            seen.add(k2)
            cur, at_start = k2, not s2
        chain, e, s = [], cur, at_start
        while e not in done:
            done.add(e)
            chain.append((e, s))
            o = (e, not s)
            if o not in lk:
                break
            e, s = lk[o]
        pts = []
        for e, s in chain:
            p = edges[e]["path"] if s else edges[e]["path"][::-1]
            if pts and np.abs(pts[-1][-1].astype(int) - p[0].astype(int)).max() > 1:
                pts.append(np.linspace(pts[-1][-1], p[0], 4)[1:-1].round().astype(np.int32))   # merged-node gap
            pts.append(p if not pts else p[1:])
        path = np.concatenate(pts, 0).astype(np.float32)
        out.append(dict(path=path, edges=[c[0] for c in chain], bridged=any(edges[c[0]].get("bridged") for c in chain)))
    return out


def junction_points(nodes, edges):
    deg = degree(nodes, edges)
    return [(nodes[i]["y"], nodes[i]["x"]) for i in range(len(nodes)) if deg[i] >= 3]
