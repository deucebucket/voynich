"""Binary ink -> centreline graph -> strokes.

thin():      Zhang-Suen thinning, vectorized with a 256-entry lookup table per sub-iteration.
graph():     skeleton pixels -> nodes (end points, junction clusters) and edges (pixel paths).
prune():     remove short spurs (end edges shorter than a multiple of the local stroke width).
bridge():    join end points across small gaps when directions agree and the gap is faintly inked.
strokes():   chain edges through junctions by good continuation into strokes (polylines + widths).
"""
import math
from collections import defaultdict

import numpy as np
import cv2

# neighbour order P2..P9 (clockwise from north), Zhang-Suen convention
_OFF = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def _luts():
    l1 = np.zeros(256, bool)
    l2 = np.zeros(256, bool)
    for c in range(256):
        p = [(c >> i) & 1 for i in range(8)]       # p[0]=P2 ... p[7]=P9
        B = sum(p)
        A = sum((p[i] == 0 and p[(i + 1) % 8] == 1) for i in range(8))
        P2, P3, P4, P5, P6, P7, P8, P9 = p
        if 2 <= B <= 6 and A == 1:
            if P2 * P4 * P6 == 0 and P4 * P6 * P8 == 0:
                l1[c] = True
            if P2 * P4 * P8 == 0 and P2 * P6 * P8 == 0:
                l2[c] = True
    return l1, l2


_L1, _L2 = _luts()


def _crossing_lut():
    """Crossing number: 0->1 transitions around the 8-neighbourhood (P2..P9..P2)."""
    lut = np.zeros(256, np.uint8)
    for c in range(256):
        p = [(c >> i) & 1 for i in range(8)]
        lut[c] = sum((p[i] == 0 and p[(i + 1) % 8] == 1) for i in range(8))
    return lut


_CROSS = _crossing_lut()


def _code(img):
    p = np.pad(img, 1)
    h, w = img.shape
    c = np.zeros((h, w), np.uint8)
    for i, (dy, dx) in enumerate(_OFF):
        c |= (p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w].astype(np.uint8) << i)
    return c


def thin(mask, max_iter=100):
    """Zhang-Suen thinning of a bool mask; works on the bounding box of the ink only."""
    ys, xs = np.nonzero(mask)
    out = np.zeros(mask.shape, bool)
    if len(ys) == 0:
        return out
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    img = mask[y0:y1, x0:x1].copy()
    for _ in range(max_iter):
        changed = False
        for lut in (_L1, _L2):
            c = _code(img)
            rm = img & lut[c]
            if rm.any():
                img &= ~rm
                changed = True
        if not changed:
            break
    # make it strictly 8-connected one pixel wide: drop pixels whose removal keeps connectivity (staircase corners)
    c = _code(img)
    p = [(c >> i) & 1 for i in range(8)]
    N, E, S, W = p[0], p[2], p[4], p[6]
    corner = img & (((N & E) | (E & S) | (S & W) | (W & N)) == 1)
    # only remove a corner pixel if it has exactly 2 neighbours that are 4-adjacent to each other
    nsum = sum(p)
    corner &= (nsum == 2)
    img &= ~corner
    out[y0:y1, x0:x1] = img
    return out


def neighbours_count(sk):
    c = _code(sk)
    n = np.zeros(sk.shape, np.uint8)
    for i in range(8):
        n += (c >> i) & 1
    return n


def graph(sk):
    """-> nodes: list of dict(y, x, kind, pix), edges: list of dict(a, b, path (N,2) int yx).

    End points: 1 neighbour (or one run of neighbours). Junction pixels: crossing number >= 3 (three or
    more separate branches leave the pixel), clustered 8-connected into one node.
    Isolated closed loops become one edge from a pseudo node to itself."""
    nb = neighbours_count(sk) * sk
    cn = _CROSS[_code(sk)]
    junc = (cn >= 3) & sk                 # a real branching, not a staircase corner
    endp = ((nb == 1) | ((cn == 1) & (nb <= 2))) & sk
    nodes = []
    node_of = {}
    # branch pixels within 2 px of each other form one node (thinning often leaves two a step apart)
    n, lab = cv2.connectedComponents(cv2.dilate(junc.astype(np.uint8), np.ones((3, 3), np.uint8)), connectivity=8)
    lab = lab * junc
    if n > 1:
        ys, xs = np.nonzero(lab)
        groups = defaultdict(list)
        for y, x in zip(ys.tolist(), xs.tolist()):
            groups[lab[y, x]].append((y, x))
        for g, pix in groups.items():
            arr = np.array(pix)
            idx = len(nodes)
            nodes.append(dict(y=float(arr[:, 0].mean()), x=float(arr[:, 1].mean()), kind="junction", pix=pix))
            for p in pix:
                node_of[p] = idx
    for y, x in zip(*np.nonzero(endp)):
        idx = len(nodes)
        nodes.append(dict(y=float(y), x=float(x), kind="end", pix=[(int(y), int(x))]))
        node_of[(int(y), int(x))] = idx
    H, W = sk.shape
    visited = set()          # undirected pixel steps already used (p, q)
    edges = []

    def nbrs(y, x):
        for dy, dx in _OFF:
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and sk[yy, xx]:
                yield yy, xx

    for ni, nd in enumerate(nodes):
        for (py, px) in nd["pix"]:
            for q in nbrs(py, px):
                if q in node_of and node_of[q] == ni:
                    continue
                if ((py, px), q) in visited:
                    continue
                path = [(py, px), q]
                visited.add(((py, px), q)); visited.add((q, (py, px)))
                prev, cur = (py, px), q
                end = node_of.get(cur)
                while end is None:
                    nxt = None
                    cands = []
                    for r in nbrs(*cur):
                        if r == prev or (cur, r) in visited:
                            continue
                        if r in node_of:
                            nxt = r
                            break
                        cands.append(r)
                    if nxt is None and cands:
                        # continue away from the previous pixel (do not cut a corner into a parallel branch)
                        nxt = max(cands, key=lambda r: (r[0] - prev[0]) ** 2 + (r[1] - prev[1]) ** 2)
                    if nxt is None:
                        break
                    visited.add((cur, nxt)); visited.add((nxt, cur))
                    path.append(nxt)
                    prev, cur = cur, nxt
                    end = node_of.get(cur)
                if end is None:
                    end = len(nodes)
                    nodes.append(dict(y=float(cur[0]), x=float(cur[1]), kind="end", pix=[cur]))
                    node_of[cur] = end
                if end == ni and len(path) < 6:
                    continue                  # tiny loop inside one junction cluster
                edges.append(dict(a=ni, b=end, path=np.array(path, np.int32)))
    # closed loops without nodes
    rest = sk.copy()
    for e in edges:
        rest[e["path"][:, 0], e["path"][:, 1]] = False
    for nd in nodes:
        for p in nd["pix"]:
            rest[p] = False
    n, lab = cv2.connectedComponents(rest.astype(np.uint8), connectivity=8)
    first = {}
    cnt = defaultdict(int)
    if n > 1:
        ys_all, xs_all = np.nonzero(lab)
        for y, x in zip(ys_all.tolist(), xs_all.tolist()):
            k = lab[y, x]
            cnt[k] += 1
            first.setdefault(k, (y, x))
    for k in range(1, n):
        if cnt[k] < 4:
            continue
        start = first[k]
        path = [start]
        prev, cur = None, start
        seen = {start}
        while True:
            nxt = None
            for r in nbrs(*cur):
                if r != prev and r not in seen and lab[r] == k:
                    nxt = r
                    break
            if nxt is None:
                break
            path.append(nxt); seen.add(nxt); prev, cur = cur, nxt
        idx = len(nodes)
        nodes.append(dict(y=float(start[0]), x=float(start[1]), kind="loop", pix=[start]))
        path.append(start)
        edges.append(dict(a=idx, b=idx, path=np.array(path, np.int32)))
    return nodes, edges


def _degree(nodes, edges):
    d = [0] * len(nodes)
    for e in edges:
        d[e["a"]] += 1
        d[e["b"]] += 1
    return d


def path_len(p):
    if len(p) < 2:
        return 0.0
    d = np.diff(p.astype(np.float32), axis=0)
    return float(np.sqrt((d ** 2).sum(1)).sum())


def prune(nodes, edges, width, factor=1.6, min_px=5.0, rounds=2):
    """Drop spur edges (one end free, other end at a junction) shorter than factor x local width."""
    for _ in range(rounds):
        deg = _degree(nodes, edges)
        keep = []
        removed = False
        for e in edges:
            a, b = e["a"], e["b"]
            free_a, free_b = deg[a] == 1, deg[b] == 1
            if (free_a ^ free_b) and a != b:
                p = e["path"]
                j = p[-1] if free_a else p[0]
                w = float(width[j[0], j[1]])
                if path_len(p) < max(min_px, factor * w):
                    removed = True
                    continue
            keep.append(e)
        edges = keep
        if not removed:
            break
    return edges


def _end_dir(path, at_start, k=8):
    """Unit direction pointing OUT of the path at one end (from interior toward the end)."""
    p = path.astype(np.float32)
    if len(p) < 2:
        return np.array([0.0, 0.0])
    if at_start:
        q = p[: min(k, len(p))]
        v = q[0] - q[-1]
    else:
        q = p[-min(k, len(p)):]
        v = q[-1] - q[0]
    n = np.hypot(*v)
    return v / n if n > 0 else v


def bridge(nodes, edges, prob, width, max_gap_w=2.6, max_gap_px=16, max_angle=40.0, min_mean_p=0.12):
    """Add bridge edges between free end points across faint gaps.

    Conditions: distance <= min(max_gap_px, max_gap_w x stroke width); both end tangents point at the
    other end within max_angle; mean ink probability along the straight gap >= min_mean_p."""
    deg = _degree(nodes, edges)
    ends = []                                   # (node, direction out, y, x, width)
    for e in edges:
        for at_start, ni in ((True, e["a"]), (False, e["b"])):
            if deg[ni] == 1 and e["a"] != e["b"]:
                d = _end_dir(e["path"], at_start)
                y, x = (e["path"][0] if at_start else e["path"][-1])
                ends.append((ni, d, float(y), float(x), float(width[y, x])))
    if not ends:
        return edges, 0
    P = np.array([[e[2], e[3]] for e in ends])
    used = set()
    cand = []
    for i, (ni, di, yi, xi, wi) in enumerate(ends):
        lim = min(max_gap_px, max_gap_w * max(wi, 3.0))
        dd = np.hypot(P[:, 0] - yi, P[:, 1] - xi)
        for j in np.nonzero((dd > 0) & (dd <= lim))[0]:
            nj, dj, yj, xj, wj = ends[j]
            if nj == ni:
                continue
            v = np.array([yj - yi, xj - xi]) / dd[j]
            ai = math.degrees(math.acos(np.clip(np.dot(di, v), -1, 1)))
            aj = math.degrees(math.acos(np.clip(np.dot(dj, -v), -1, 1)))
            if ai > max_angle or aj > max_angle:
                continue
            n = int(dd[j]) + 2
            ys = np.linspace(yi, yj, n).round().astype(int)
            xs = np.linspace(xi, xj, n).round().astype(int)
            mp = float(prob[ys, xs].mean())
            if mp < min_mean_p:
                continue
            cand.append((ai + aj + 3 * dd[j] / max(wi, 3), i, j, ys, xs))
    cand.sort(key=lambda c: c[0])
    nb = 0
    for _, i, j, ys, xs in cand:
        ni, nj = ends[i][0], ends[j][0]
        if ni in used or nj in used:
            continue
        used.add(ni); used.add(nj)
        path = np.stack([ys, xs], 1).astype(np.int32)
        edges.append(dict(a=ni, b=nj, path=path, bridged=True))
        nb += 1
    return edges, nb


def strokes(nodes, edges, max_turn=45.0):
    """Chain edges through nodes by good continuation. -> list of dict(path (N,2) yx float, edges [...]).

    At each junction the pair of incident edge ends with the smallest turn (<= max_turn) is joined,
    greedily, best pair first; unpaired ends terminate their stroke there."""
    inc = defaultdict(list)                       # node -> [(edge idx, at_start)]
    for k, e in enumerate(edges):
        inc[e["a"]].append((k, True))
        inc[e["b"]].append((k, False))
    link = {}                                     # (edge, at_start) -> (edge, at_start)
    for ni, lst in inc.items():
        if len(lst) < 2 or nodes[ni]["kind"] == "loop":
            continue
        dirs = [(_end_dir(edges[k]["path"], s), (k, s)) for k, s in lst]
        pairs = []
        for i in range(len(dirs)):
            for j in range(i + 1, len(dirs)):
                if dirs[i][1][0] == dirs[j][1][0] and len(lst) > 2:
                    continue
                # both directions point INTO the node; continuing straight means they are opposite
                c = float(np.dot(dirs[i][0], -dirs[j][0]))
                turn = math.degrees(math.acos(np.clip(c, -1, 1)))
                pairs.append((turn, i, j))
        pairs.sort()
        used = set()
        for turn, i, j in pairs:
            if turn > max_turn or i in used or j in used:
                continue
            used.add(i); used.add(j)
            link[dirs[i][1]] = dirs[j][1]
            link[dirs[j][1]] = dirs[i][1]
    done = set()
    out = []

    def oriented(k, forward):
        p = edges[k]["path"]
        return p if forward else p[::-1]

    for k in range(len(edges)):
        if k in done:
            continue
        # walk back to a chain start
        cur, at_start = k, True
        seen = {k}
        while (cur, at_start) in link:
            k2, s2 = link[(cur, at_start)]
            if k2 in seen:
                break
            seen.add(k2)
            cur, at_start = k2, not s2
        # now walk forward from (cur, at_start) end
        chain = []
        e, s = cur, at_start
        while True:
            if e in done:
                break
            done.add(e)
            chain.append((e, s))           # traverse edge e starting at its 'start' if s else at its end
            out_end = (e, not s)
            if out_end not in link:
                break
            e2, s2 = link[out_end]
            e, s = e2, s2
        pts = []
        for e, s in chain:
            p = oriented(e, s)
            pts.append(p if not pts else p[1:])
        path = np.concatenate(pts, 0).astype(np.float32)
        out.append(dict(path=path, edges=[c[0] for c in chain],
                        bridged=any(edges[c[0]].get("bridged") for c in chain)))
    return out, link


def junction_points(nodes, edges):
    """Nodes where >= 3 edge ends meet (true junctions after pruning)."""
    deg = _degree(nodes, edges)
    return [(nodes[i]["y"], nodes[i]["x"]) for i in range(len(nodes)) if deg[i] >= 3]


def smooth(path, win=5):
    if len(path) < win + 2:
        return path
    k = np.ones(win) / win
    ys = np.convolve(np.pad(path[:, 0], win // 2, mode="edge"), k, "valid")
    xs = np.convolve(np.pad(path[:, 1], win // 2, mode="edge"), k, "valid")
    out = np.stack([ys, xs], 1)
    out[0], out[-1] = path[0], path[-1]
    return out


def simplify(path, eps=0.8):
    if len(path) < 3:
        return path
    c = cv2.approxPolyDP(path[:, ::-1].astype(np.float32).reshape(-1, 1, 2), eps, False)
    return c.reshape(-1, 2)[:, ::-1]


def resample(path, step=1.0):
    d = np.sqrt((np.diff(path, axis=0) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] == 0:
        return path[:1]
    t = np.arange(0, s[-1] + 1e-6, step)
    return np.stack([np.interp(t, s, path[:, 0]), np.interp(t, s, path[:, 1])], 1)
