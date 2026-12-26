#!/usr/bin/env python3
"""Round 65 T0 + T1 (prereg scripts65/PREREG65_ROSETTES.md): connection graph record, properties, scheme fits.
Outputs results65/graph.json, results65/t1_schemes.json, results65/controls.json (T1 part)."""
import itertools, json, random, collections
import numpy as np
from lib65 import *  # noqa

SEED = 6501
NA = 10000

# ------------------------------------------------ graphs
def graph_from(conns):
    return sorted(set(E(c["a"], c["b"]) for c in conns))
G = graph_from(CONNECTORS)
G_sens = sorted(set(G) | set(E(s["a"], s["toward"]) for s in SPURS))
G_strict = graph_from([c for c in CONNECTORS if not c.get("uncertain")])

IDX = {p: i for i, p in enumerate(PAIRS)}
def mask(edges): return sum(1 << IDX[E(*e)] for e in edges)
def pc(x): return int(x).bit_count()

# symmetries of the square acting on cells
def syms():
    fs = []
    for k in range(4):
        for refl in (False, True):
            def f(c, k=k, refl=refl):
                x, y = c[0] - 1, c[1] - 1
                if refl: x = -x
                for _ in range(k): x, y = -y, x
                return (x + 1, y + 1)
            fs.append(f)
    return fs
SYMS = syms()
def variants(edges):
    out = set()
    for f in SYMS:
        out.add(mask([E(NODE[f(CELL[a])], NODE[f(CELL[b])]) for a, b in edges]))
    return sorted(out)

ring8 = [(1, 4), (4, 7), (7, 8), (8, 9), (9, 6), (6, 3), (3, 2), (2, 1)]
TEMPL = {
    "HUB": variants([(5, k) for k in NODES if k != 5]),
    "T-O": variants([(2, 5), (5, 8), (5, 6)]),
    "CROSS": variants([(5, 2), (5, 4), (5, 6), (5, 8)]) + variants([(5, 1), (5, 3), (5, 7), (5, 9)]),
    "SPHERES": variants([(5, 4), (4, 7), (7, 8), (8, 9), (9, 6), (6, 3), (3, 2), (2, 1)]),
    "GRID": variants(ORTH),
}
# secondary: any Hamiltonian path along orthogonal neighbours
def ham_paths():
    adj = collections.defaultdict(list)
    for a, b in ORTH: adj[a].append(b); adj[b].append(a)
    out = set()
    def rec(path):
        if len(path) == 9:
            out.add(mask([(path[i], path[i + 1]) for i in range(8)])); return
        for n in adj[path[-1]]:
            if n not in path: rec(path + [n])
    for s in NODES: rec([s])
    return sorted(out)
TEMPL_SEC = {"SPHERES_anypath": ham_paths(), "RING": variants(ring8)}
FAMILY = ["HUB", "T-O", "CROSS", "SPHERES", "GRID"]

def jacc(g, t): return pc(g & t) / pc(g | t)
def fit(g, tv):
    best = max(tv, key=lambda t: jacc(g, t)); return jacc(g, best), best

PERMS_CACHE = {}
def permuted_masks(edges, n, rng):
    out = np.empty(n, dtype=np.int64)
    for i in range(n):
        p = list(NODES); rng.shuffle(p); mp = dict(zip(NODES, p))
        out[i] = mask([E(mp[a], mp[b]) for a, b in edges])
    return out
def random_neigh_masks(k, n, rng):
    return np.array([mask(rng.sample(NEIGH, k)) for _ in range(n)], dtype=np.int64)
def fits_of(masks, tv):
    # vectorised Jaccard max over variants
    best = np.zeros(len(masks))
    for t in tv:
        best = np.maximum(best, npc(masks & t) / npc(masks | t))
    return best
def npc(a):
    return sum(((a >> i) & 1) for i in range(36)).astype(float)

def pval(null, obs): return (1 + int(np.sum(null >= obs - 1e-12))) / (1 + len(null))
def holm(ps):
    order = sorted(ps, key=lambda k: ps[k]); m = len(order); out = {}; run = 0
    for i, k in enumerate(order):
        run = max(run, min(1, (m - i) * ps[k])); out[k] = run
    return out

# ------------------------------------------------ properties
def props(edges):
    adj = {n: set() for n in NODES}
    for a, b in edges: adj[a].add(b); adj[b].add(a)
    deg = {n: len(adj[n]) for n in NODES}
    # components
    seen, comps = set(), 0
    for n in NODES:
        if n in seen: continue
        comps += 1; st = [n]
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); st += list(adj[x])
    # distances
    def bfs(s):
        d = {s: 0}; q = [s]
        for x in q:
            for y in adj[x]:
                if y not in d: d[y] = d[x] + 1; q.append(y)
        return d
    D = {s: bfs(s) for s in NODES}
    diam = max(max(d.values()) for d in D.values()) if comps == 1 else None
    # betweenness (Brandes, unweighted, undirected, normalised by (n-1)(n-2)/2)
    bc = dict.fromkeys(NODES, 0.0)
    for s in NODES:
        S, P, sig, dist = [], {w: [] for w in NODES}, dict.fromkeys(NODES, 0), dict.fromkeys(NODES, -1)
        sig[s] = 1; dist[s] = 0; Q = [s]
        for v in Q:
            S.append(v)
            for w in adj[v]:
                if dist[w] < 0: dist[w] = dist[v] + 1; Q.append(w)
                if dist[w] == dist[v] + 1: sig[w] += sig[v]; P[w].append(v)
        delta = dict.fromkeys(NODES, 0.0)
        for w in reversed(S):
            for v in P[w]: delta[v] += sig[v] / sig[w] * (1 + delta[w])
            if w != s: bc[w] += delta[w]
    bc = {k: v / 2 / 28 for k, v in bc.items()}
    # crossings of straight segments between cells
    def segx(p, q):
        (a, b), (c, d) = p, q
        if len({a, b, c, d}) < 4: return False
        A, B, C, Dd = CELL[a], CELL[b], CELL[c], CELL[d]
        def o(p1, p2, p3): return (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0])
        return o(A, B, C) * o(A, B, Dd) < 0 and o(C, Dd, A) * o(C, Dd, B) < 0
    cross = sum(1 for p, q in itertools.combinations(edges, 2) if segx(p, q))
    kinds = collections.Counter("orth" if E(*e) in ORTH else ("diag" if E(*e) in NEIGH else "long") for e in edges)
    return dict(n_edges=len(edges), edges=[list(e) for e in edges], degree=deg,
                degree_sequence=sorted(deg.values(), reverse=True),
                centre_degree=deg[5], corner_mean_degree=np.mean([deg[k] for k in (1, 3, 7, 9)]),
                midpoint_mean_degree=np.mean([deg[k] for k in (2, 4, 6, 8)]),
                components=comps, cyclomatic=len(edges) - 9 + comps, straight_line_crossings=cross,
                diameter=diam, betweenness=bc, centre_betweenness=bc[5], edge_kinds=dict(kinds),
                is_ring_plus=all(E(*e) in set(map(lambda x: E(*x), ring8)) for e in ring8))

def scheme_table(g_edges, rng, nA=NA, nB=NA):
    gm = mask(g_edges); k = len(g_edges)
    nullA = permuted_masks(g_edges, nA, rng); nullB = random_neigh_masks(k, nB, rng)
    out = {}
    for name, tv in list(TEMPL.items()) + list(TEMPL_SEC.items()):
        f, best = fit(gm, tv)
        fa = fits_of(nullA, tv); fb = fits_of(nullB, tv)
        tedges = [PAIRS[i] for i in range(36) if best >> i & 1]
        out[name] = dict(jaccard=round(f, 4), pA=pval(fa, f), pB=pval(fb, f),
                         nullA_mean=round(float(fa.mean()), 4), nullB_mean=round(float(fb.mean()), 4),
                         best_variant=[list(e) for e in tedges],
                         template_edges_present=[list(e) for e in tedges if E(*e) in set(g_edges)],
                         template_edges_missing=[list(e) for e in tedges if E(*e) not in set(g_edges)],
                         graph_edges_outside=[list(e) for e in g_edges if E(*e) not in set(tedges)])
    return out

def controls(g_edges, rng, reps=200, nnull=2000):
    k = len(g_edges); res = {"positive": {}, "negative": {}}
    for name in FAMILY:
        tv = TEMPL[name]; hits = 0
        for _ in range(reps):
            t = rng.choice(tv); te = [PAIRS[i] for i in range(36) if t >> i & 1]
            rem = rng.choice(te); cand = [p for p in NEIGH if p not in te]
            g = [e for e in te if e != rem] + [rng.choice(cand)]
            f, _ = fit(mask(g), tv); nul = fits_of(permuted_masks(g, nnull, rng), tv)
            hits += pval(nul, f) < 0.05
        res["positive"][name] = hits / reps
    for name in FAMILY:
        tv = TEMPL[name]; fp = 0
        for _ in range(reps):
            g = rng.sample(NEIGH, k); f, _ = fit(mask(g), tv)
            fp += pval(fits_of(permuted_masks(g, nnull, rng), tv), f) < 0.05
        res["negative"][name] = fp / reps
    return res

if __name__ == "__main__":
    rng = random.Random(SEED)
    direction = {"funnels_and_tips": [dict(id=c["id"], edge=[c["a"], c["b"]], narrow_end_at=c["dir"]) for c in CONNECTORS if c["dir"]],
                 "spurs_free_end_toward": {s["id"]: s["toward"] for s in SPURS}}
    rc = sum(1 for c in CONNECTORS if c["ends"][0] in ("merges", "tip") and c["ends"][1] in ("merges", "tip"))
    graph = dict(connectors=CONNECTORS, spurs=SPURS, corners=CORNERS, counts=COUNTS, castle=CASTLE,
                 edges_primary=[list(e) for e in G], edges_sensitivity_with_spurs=[list(e) for e in G_sens],
                 edges_strict_without_uncertain=[list(e) for e in G_strict],
                 route_consistency=dict(connectors=len(CONNECTORS), both_ends_attached=rc, spurs=len(SPURS),
                                        branching_to_three=0, multiplicity=dict(collections.Counter("%d-%d" % E(c["a"], c["b"]) for c in CONNECTORS))),
                 direction=direction)
    dump(graph, "graph.json")
    out = {"primary": {"properties": props(G), "schemes": scheme_table(G, rng)},
           "sensitivity_spurs_as_edges": {"properties": props(G_sens), "schemes": scheme_table(G_sens, rng)},
           "strict_without_uncertain": {"properties": props(G_strict), "schemes": scheme_table(G_strict, rng)}}
    ps = {k: out["primary"]["schemes"][k]["pA"] for k in FAMILY}
    out["primary"]["holm_pA"] = holm(ps)
    best = max(FAMILY, key=lambda k: out["primary"]["schemes"][k]["jaccard"])
    out["primary"]["highest_jaccard"] = best
    ctl = controls(G, random.Random(6504))
    out["controls"] = ctl
    dec = {}
    for k in FAMILY:
        s = out["primary"]["schemes"][k]
        fits = out["primary"]["holm_pA"][k] < 0.05 and ctl["positive"][k] >= 0.8
        dec[k] = dict(fits_better_than_random_layouts=fits,
                      specifically_supported=fits and s["pB"] < 0.05 and k == best,
                      positive_control_informative=ctl["positive"][k] >= 0.8)
    out["primary"]["decision"] = dec
    dump(out, "t1_schemes.json")
    print(json.dumps({k: (v["jaccard"], v["pA"], v["pB"]) for k, v in out["primary"]["schemes"].items()}, indent=0))
    print("sens", json.dumps({k: (v["jaccard"], v["pA"], v["pB"]) for k, v in out["sensitivity_spurs_as_edges"]["schemes"].items()}))
    print(out["primary"]["properties"]); print(out["primary"]["holm_pA"], best); print(ctl); print(dec)
