#!/usr/bin/env python3
"""Round 65 T2 (prereg): label vocabulary along connections; label shape and recurrence; ZL coding of fRos.
Output results65/t2_labels.json."""
import json, random, collections, itertools
import numpy as np
from lib65 import *  # noqa

SEED = 6502
G = [tuple(e) for e in json.load(open(RES / "graph.json"))["edges_primary"]]
G_sens = [tuple(e) for e in json.load(open(RES / "graph.json"))["edges_sensitivity_with_spurs"]]

labs = ros_labels()
words = {c: [] for c in NODES}
for c, n, ws in labs: words[c] += ws
ALPH = sorted(set(u for c in NODES for w in words[c] for u in units(w)))

def smatrix(W):
    U = {c: [tuple(units(w)) for w in W[c] if len(units(w)) >= 3] for c in NODES}
    S = np.zeros((10, 10))
    for a, b in itertools.combinations(NODES, 2):
        if not U[a] or not U[b]: continue
        k = sum(1 for x in U[a] for y in U[b] if near(x, y))
        S[a, b] = S[b, a] = k / (len(U[a]) * len(U[b]))
    return S
EI = None
def D_stat(S, edges, perm=None):
    p = perm if perm is not None else list(range(10))
    es = set(E(*e) for e in edges)
    ev = [S[p[a], p[b]] for a, b in PAIRS if (a, b) in es]
    nv = [S[p[a], p[b]] for a, b in PAIRS if (a, b) not in es]
    return np.mean(ev) - np.mean(nv)
def null_relabel(S, edges, n, rng):
    es = set(E(*e) for e in edges)
    isE = np.array([(a, b) in es for a, b in PAIRS])
    A = np.array([a for a, b in PAIRS]); B = np.array([b for a, b in PAIRS])
    out = np.empty(n)
    for i in range(n):
        p = np.arange(10); q = np.array(NODES); rng.shuffle(q); p[1:] = q
        v = S[p[A], p[B]]
        out[i] = v[isE].mean() - v[~isE].mean()
    return out
def null_shuffle(W, edges, n, rng):
    """words permuted across circles keeping counts; near matrix precomputed (same S definition)."""
    pool = [w for c in NODES for w in W[c]]; lab = np.array([c for c in NODES for w in W[c]])
    U = [tuple(units(w)) for w in pool]; el = np.array([len(u) >= 3 for u in U])
    N = np.array([[1.0 if (i != j and el[i] and el[j] and near(U[i], U[j])) else 0.0 for j in range(len(U))] for i in range(len(U))])
    es = set(E(*e) for e in edges)
    isE = np.array([(a, b) in es for a, b in PAIRS]); A = np.array([a for a, b in PAIRS]); B = np.array([b for a, b in PAIRS])
    out = np.empty(n)
    for i in range(n):
        g = lab.copy(); rng.shuffle(g)
        M = np.zeros((len(g), 10)); M[np.arange(len(g)), g] = el
        C = M.T @ N @ M; ne = M.sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            S = np.nan_to_num(C / np.outer(ne, ne))
        v = S[A, B]; out[i] = v[isE].mean() - v[~isE].mean()
    return out
def p_up(null, obs): return (1 + int(np.sum(null >= obs - 1e-12))) / (1 + len(null))

def plant(W, edges, k, rng):
    W2 = {c: list(W[c]) for c in NODES}
    for a, b in edges:
        src, dst = (a, b) if rng.random() < 0.5 else (b, a)
        for _ in range(k):
            el = [w for w in W2[src] if len(units(w)) >= 3]
            u = units(rng.choice(el)); i = rng.randrange(len(u))
            u[i] = rng.choice([x for x in ALPH if x != u[i]])
            dl = [j for j, w in enumerate(W2[dst]) if len(units(w)) >= 3]
            W2[dst][rng.choice(dl)] = "".join(u)
    return W2

def book_labels():
    """all L-type loci words in ZL outside fRos, with page; and all words of ZL outside fRos"""
    lab, allw = [], collections.Counter()
    labpages = collections.defaultdict(set)
    for pg, n, typ, txt in zl_lines():
        ws = clean_words(txt)
        if pg == "fRos": continue
        for w in ws: allw[w] += 1
        if typ.startswith("L"):
            for w in ws: lab.append((pg, w)); labpages[w].add(pg)
    return lab, allw, labpages

if __name__ == "__main__":
    rng = np.random.default_rng(SEED); prng = random.Random(SEED)
    S = smatrix(words); obs = D_stat(S, G)
    n1 = null_relabel(S, G, 10000, rng)
    n2 = null_shuffle(words, G, 10000, rng)
    seeds = []
    for s in range(30):
        nn = null_shuffle(words, G, 1000, np.random.default_rng(65000 + s)); seeds.append((nn.mean(), nn.std()))
    m = float(np.mean([a for a, b in seeds])); sd = float(np.mean([b for a, b in seeds]))
    sens_obs = D_stat(S, G_sens); sens_n1 = null_relabel(S, G_sens, 10000, rng)
    # pairs table
    pairs = {f"{a}-{b}": round(float(S[a, b]), 4) for a, b in PAIRS}
    # positive control
    pcres = {}
    for k in (1, 2, 3):
        hit = 0
        for r in range(200):
            W2 = plant(words, G, k, prng); S2 = smatrix(W2)
            hit += p_up(null_relabel(S2, G, 2000, rng), D_stat(S2, G)) < 0.05
        pcres[k] = hit / 200
    # secondary (a) shape, (b) recurrence, (c) ZL coding
    lab, allw, labpages = book_labels()
    rw = [w for c in NODES for w in words[c]]
    ow = [w for pg, w in lab]
    def shape(ws):
        n = len(ws)
        return dict(n=n, o_initial=sum(w.startswith("o") for w in ws) / n, qo_initial=sum(w.startswith("qo") for w in ws) / n,
                    y_final=sum(w.endswith("y") for w in ws) / n, mean_units=float(np.mean([len(units(w)) for w in ws])))
    def z2(p1, n1_, p2, n2_):
        p = (p1 * n1_ + p2 * n2_) / (n1_ + n2_); se = (p * (1 - p) * (1 / n1_ + 1 / n2_)) ** 0.5
        return (p1 - p2) / se if se else 0.0
    sr, so = shape(rw), shape(ow)
    shape_z = {k: round(z2(sr[k], sr["n"], so[k], so["n"]), 2) for k in ("o_initial", "qo_initial", "y_final")}
    # recurrence: rosette label words found anywhere else in the book / as labels on other pages
    rec_any = np.mean([allw[w] > 0 for w in rw]); rec_lab = np.mean([len(labpages[w]) > 0 for w in rw])
    # null: other-page label words, same unit-length mix, recurrence outside their own page
    bylen = collections.defaultdict(list)
    for pg, w in lab: bylen[min(len(units(w)), 9)].append((pg, w))
    pagecount = collections.defaultdict(collections.Counter)
    for pg, n, typ, txt in zl_lines():
        if pg == "fRos": continue
        for w in clean_words(txt): pagecount[w][pg] += 1
    res_any, res_lab = [], []
    for _ in range(1000):
        a = l = 0
        for w in rw:
            pg, x = bylen[min(len(units(w)), 9)][prng.randrange(len(bylen[min(len(units(w)), 9)]))]
            a += sum(v for p, v in pagecount[x].items() if p != pg) > 0
            l += len(labpages[x] - {pg}) > 0
        res_any.append(a / len(rw)); res_lab.append(l / len(rw))
    zlcount = collections.Counter(typ for pg, n, typ, txt in zl_lines() if pg == "fRos")
    zlwords = collections.Counter()
    for pg, n, typ, txt in zl_lines():
        if pg == "fRos": zlwords[typ] += len(clean_words(txt))
    out = dict(
        n_labels=len(labs), words_per_circle={c: len(words[c]) for c in NODES},
        eligible_per_circle={c: sum(len(units(w)) >= 3 for w in words[c]) for c in NODES},
        pair_scores=pairs, D_obs=float(obs),
        null1_relabel=dict(mean=float(n1.mean()), sd=float(n1.std()), p=p_up(n1, obs)),
        null2_shuffle=dict(mean=float(n2.mean()), sd=float(n2.std()), p=p_up(n2, obs)),
        own_shuffle_30_seeds=dict(mean=m, sd=sd, z=(obs - m) / sd if sd else None, ratio=obs / m if m else None),
        sensitivity_graph=dict(D_obs=float(sens_obs), p_relabel=p_up(sens_n1, sens_obs)),
        positive_control_detection={str(k): v for k, v in pcres.items()},
        decision=dict(shares_more=p_up(n1, obs) < 0.05 and pcres[2] >= 0.8, informative=pcres[2] >= 0.8),
        shape=dict(rosettes=sr, other_labels=so, z=shape_z),
        recurrence=dict(rosette_any_elsewhere=float(rec_any), rosette_as_label_elsewhere=float(rec_lab),
                        null_any=dict(mean=float(np.mean(res_any)), sd=float(np.std(res_any)), p_low=float(np.mean(np.array(res_any) <= rec_any))),
                        null_label=dict(mean=float(np.mean(res_lab)), sd=float(np.std(res_lab)), p_low=float(np.mean(np.array(res_lab) <= rec_lab)))),
        zl_coding=dict(loci_by_type=dict(zlcount), words_by_type=dict(zlwords),
                       circle_tagged_labels=len(labs),
                       note="ZL page fRos: Cc = circle text, L0 = labels (120 with a circle:locus tag), Pb = paragraph blocks; untagged L0 loci are around the clock and the Roman-numeral blocks"),
    )
    dump(out, "t2_labels.json")
    print(json.dumps({k: out[k] for k in ("D_obs", "null1_relabel", "null2_shuffle", "own_shuffle_30_seeds", "sensitivity_graph", "positive_control_detection", "decision", "shape", "recurrence", "zl_coding", "words_per_circle")}, indent=1))
