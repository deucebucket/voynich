#!/usr/bin/env python3
"""Round 102 addendum A2 (exploratory, dated 2026-11-22): grouping units by behaviour in the text.
See PREREG102_ADDENDUM_A2.md.   python3 scripts102/1029_behaviour.py  -> results102/behaviour.json
"""
import collections
import json
import math
import random
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib102 as K  # noqa: E402

OUT = K.RES / "behaviour.json"
SEED = K.SEED


def profiles(recs, units=None, use_meta=True):
    c = K.unit_counts(recs)
    if units is None:
        units = sorted(u for u, v in c.items() if v >= K.RARE_MIN and u != K.RARE)
    us = set(units)
    blocks = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    rates = collections.defaultdict(lambda: np.zeros(5))
    for r in recs:
        u = r["u"]
        n = len(u)
        for i, s in enumerate(u):
            if s not in us:
                continue
            b = blocks[s]
            b["L"][u[i - 1] if i else "#"] += 1
            b["R"][u[i + 1] if i < n - 1 else "#"] += 1
            b["P"][K._pos(i, n)] += 1
            b["W"][K._wlen(n)] += 1
            if use_meta:
                b["H"][r.get("hd")] += 1
                b["S"][r.get("se")] += 1
            rates[s] += [1, r["li"], r["lf"], r["pf"], r["pi"]]
    return units, blocks, rates


def jsd(c1, c2):
    return K._js(c1, c2) if c1 and c2 else 1.0


def bern_js(p, q):
    return K._js({1: p, 0: 1 - p}, {1: q, 0: 1 - q}) if 0 <= p <= 1 else 0.0


def dist_matrix(units, blocks, rates, use_meta=True):
    keys = ["L", "R", "P", "W"] + (["H", "S"] if use_meta else [])
    n = len(units)
    D = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            a, b = units[i], units[j]
            ds = [jsd(blocks[a][k], blocks[b][k]) for k in keys]
            ra, rb = rates[a][1:] / rates[a][0], rates[b][1:] / rates[b][0]
            ds.append(float(np.mean([bern_js(x, y) for x, y in zip(ra, rb)])))
            D[i, j] = D[j, i] = float(np.mean(ds))
    return D


def cluster(D, k):
    from scipy.cluster.hierarchy import linkage, fcluster
    from scipy.spatial.distance import squareform
    from sklearn.cluster import KMeans
    l1 = fcluster(linkage(squareform(D, checks=False), "average"), k, "maxclust")
    # classical MDS
    n = len(D)
    J = np.eye(n) - 1 / n
    B = -0.5 * J @ (D ** 2) @ J
    w, V = np.linalg.eigh(B)
    o = np.argsort(w)[::-1][:10]
    Y = V[:, o] * np.sqrt(np.maximum(w[o], 0))
    l2 = KMeans(k, n_init=10, random_state=SEED).fit_predict(Y)
    return l1, l2


def choose_k(D):
    from sklearn.metrics import silhouette_score
    best, bk = -2, 4
    sc = {}
    for k in range(4, min(13, len(D))):
        l1, _ = cluster(D, k)
        if len(set(l1)) < 2:
            continue
        s = silhouette_score(D, l1, metric="precomputed")
        sc[k] = float(s)
        if s > best:
            best, bk = s, k
    return bk, sc


def type_level(recs, use_meta=True):
    units, blocks, rates = profiles(recs, use_meta=use_meta)
    D = dist_matrix(units, blocks, rates, use_meta)
    k, sc = choose_k(D)
    l1, l2 = cluster(D, k)
    return units, D, k, sc, l1, l2


def nn_of(units, D, u):
    i = units.index(u)
    d = D[i].copy()
    d[i] = np.inf
    return units[int(np.argmin(d))], float(d.min())


# ------------------------------------------------------------------ gate A2
def plant_split(recs, x, seed):
    rng = random.Random(seed)
    return [dict(r, u=[(x + "'" if rng.random() < 0.5 else x) if s == x else s for s in r["u"]]) for r in recs]


def token_split(recs, a, b, seed=SEED):
    """Merge a and b into one symbol M; split M's occurrences into 2 groups by (1) EM mixture of multinomials
    over (left, right, position) and (2) k-means on one-hot vectors.  ARI vs truth for each."""
    from sklearn.cluster import KMeans
    from sklearn.metrics import adjusted_rand_score
    M = "§M"
    feats, truth = [], []
    for r in recs:
        u = r["u"]
        n = len(u)
        um = [M if s in (a, b) else s for s in u]
        for i, s in enumerate(u):
            if s in (a, b):
                feats.append((um[i - 1] if i else "#", um[i + 1] if i < n - 1 else "#", K._pos(i, n)))
                truth.append(int(s == a))
    truth = np.array(truth)
    vocab = [sorted({f[j] for f in feats}) for j in range(3)]
    idx = [{v: i for i, v in enumerate(vs)} for vs in vocab]
    F = np.array([[idx[j][f[j]] for j in range(3)] for f in feats])
    rng = np.random.default_rng(seed)
    best_ll, best_lab = -np.inf, None
    for rs in range(5):
        pis = np.array([0.5, 0.5])
        th = [rng.dirichlet(np.ones(len(v)), size=2) for v in vocab]
        for _ in range(100):
            lp = np.log(pis)[None, :] + sum(np.log(th[j][:, F[:, j]].T + 1e-12) for j in range(3))
            m = lp.max(1, keepdims=True)
            post = np.exp(lp - m)
            ll = float((m[:, 0] + np.log(post.sum(1))).sum())
            post /= post.sum(1, keepdims=True)
            pis = post.mean(0) + 1e-9
            th = [np.stack([np.bincount(F[:, j], weights=post[:, c], minlength=len(vocab[j])) + 0.1 for c in (0, 1)])
                  for j in range(3)]
            th = [t / t.sum(1, keepdims=True) for t in th]
        if ll > best_ll:
            best_ll, best_lab = ll, post.argmax(1)
    oh = np.zeros((len(F), sum(len(v) for v in vocab)))
    off = np.cumsum([0] + [len(v) for v in vocab])
    for j in range(3):
        oh[np.arange(len(F)), off[j] + F[:, j]] = 1
    km = KMeans(2, n_init=10, random_state=seed).fit_predict(oh)
    return dict(n=int(len(F)), ari_em=float(adjusted_rand_score(truth, best_lab)),
                ari_km=float(adjusted_rand_score(truth, km)))


def gate(recs, splits, merges, use_meta):
    out = dict(split=[], merge=[])
    for s_i, x in enumerate(splits):
        rr = plant_split(recs, x, 500 + s_i)
        units, D, k, sc, l1, l2 = type_level(rr, use_meta)
        nn, d = nn_of(units, D, x + "'")
        i, j = units.index(x), units.index(x + "'")
        ok = nn == x and l1[i] == l1[j] and l2[i] == l2[j]
        out["split"].append(dict(letter=x, nearest=nn, js=d, same_group_both=bool(l1[i] == l1[j] and l2[i] == l2[j]),
                                 ok=bool(ok)))
    for a, b in merges:
        t = token_split(recs, a, b)
        t.update(pair=[a, b], ok=bool(t["ari_em"] >= 0.5 and t["ari_km"] >= 0.5))
        out["merge"].append(t)
    out["pass"] = bool(sum(x["ok"] for x in out["split"]) >= 4 and sum(x["ok"] for x in out["merge"]) >= 4)
    out["max_allograph_js"] = float(max(x["js"] for x in out["split"]))
    return out


# ------------------------------------------------------------------ Sukhotin and HMM (reported)
def sukhotin(recs, units):
    idx = {u: i for i, u in enumerate(units)}
    n = len(units)
    A = np.zeros((n, n))
    for r in recs:
        u = [s for s in r["u"] if s in idx]
        for a, b in zip(u, u[1:]):
            if a != b:
                A[idx[a], idx[b]] += 1
                A[idx[b], idx[a]] += 1
    sums = A.sum(1)
    vowel = np.zeros(n, bool)
    while True:
        cand = np.where(~vowel)[0]
        if not len(cand):
            break
        i = cand[np.argmax(sums[cand])]
        if sums[i] <= 0:
            break
        vowel[i] = True
        sums = sums - 2 * A[:, i]
    return {u: ("V" if vowel[idx[u]] else "C") for u in units}


def hmm_classes(recs, units, S, seed=SEED, iters=50, restarts=5, max_words=4000):
    idx = {u: i for i, u in enumerate(units)}
    V = len(units) + 1                        # + boundary symbol
    rng = np.random.default_rng(seed)
    words = [r["u"] for r in recs[:max_words]]
    seq = []
    for w in words:
        seq += [idx.get(s, None) for s in w if s in idx] + [V - 1]
    seq = np.array(seq)
    T = len(seq)
    best, best_ll = None, -np.inf
    for rs in range(restarts):
        A = rng.dirichlet(np.ones(S), S)
        B = rng.dirichlet(np.ones(V), S)
        pi = np.ones(S) / S
        for _ in range(iters):
            al = np.zeros((T, S))
            c = np.zeros(T)
            al[0] = pi * B[:, seq[0]]
            c[0] = al[0].sum()
            al[0] /= c[0]
            for t in range(1, T):
                al[t] = (al[t - 1] @ A) * B[:, seq[t]]
                c[t] = al[t].sum()
                al[t] /= c[t]
            be = np.ones((T, S))
            for t in range(T - 2, -1, -1):
                be[t] = (A @ (B[:, seq[t + 1]] * be[t + 1])) / c[t + 1]
            g = al * be
            g /= g.sum(1, keepdims=True)
            xi = A * (al[:-1].T @ ((B[:, seq[1:]].T * be[1:]) / c[1:, None]))
            A = xi / xi.sum(1, keepdims=True)
            B = np.stack([np.bincount(seq, weights=g[:, s], minlength=V) for s in range(S)]) + 1e-6
            B /= B.sum(1, keepdims=True)
            pi = g[0]
        ll = float(np.log(c).sum())
        if ll > best_ll:
            best_ll = ll
            occ = g.mean(0)
            best = {u: int(np.argmax(B[:, idx[u]] * occ)) for u in units}
    return best, best_ll


def main():
    res = {}
    voy = K.voynich("C1")
    K.rare_map(voy)
    lat = K.control("latin_bede")
    K.rare_map(lat)
    res["gate"] = dict(
        voynich=gate(voy, ["a", "o", "e", "y", "d"], [("o", "y"), ("r", "s"), ("a", "e"), ("d", "l"), ("k", "t")], True),
        latin=gate(lat, ["a", "o", "e", "i", "u"], [("o", "e"), ("r", "s"), ("a", "i"), ("d", "l"), ("c", "t")], False))
    res["gate_A2_pass"] = bool(res["gate"]["voynich"]["pass"] and res["gate"]["latin"]["pass"])
    print("gate A2", res["gate_A2_pass"], json.dumps(res["gate"])[:1500], flush=True)
    K.dump(OUT, res)
    units, D, k, sc, l1, l2 = type_level(voy, True)
    from sklearn.metrics import adjusted_rand_score
    groups = {}
    for name, lab in (("average_linkage", l1), ("mds_kmeans", l2)):
        g = collections.defaultdict(list)
        for u, c in zip(units, lab):
            g[int(c)].append(u)
        groups[name] = sorted(g.values(), key=lambda v: (-len(v), v))
    nn = {u: nn_of(units, D, u) for u in units}
    named = {}
    for a, bs in (("p", ("t", "k")), ("f", ("k", "t")), ("cph", ("cth", "ckh")), ("cfh", ("ckh", "cth")),
                  ("o", ("a", "y")), ("a", ("o", "y")), ("y", ("o", "a")), ("r", ("s",)), ("e", ("c",))):
        if a in units:
            named[a] = {b: float(D[units.index(a), units.index(b)]) for b in bs if b in units}
            named[a]["nearest"] = nn[a]
    # e / ee / c on C6
    v6 = K.voynich("C6")
    K.rare_map(v6)
    u6, D6, k6, _, _, _ = type_level(v6, True)
    e6 = {f"{a}|{b}": float(D6[u6.index(a), u6.index(b)]) for a, b in (("e", "ee"), ("e", "c"), ("ee", "c"), ("e", "eee"))
          if a in u6 and b in u6}
    e6["nearest_ee"] = nn_of(u6, D6, "ee") if "ee" in u6 else None
    # behaviour merges for part B
    thr = res["gate"]["voynich"]["max_allograph_js"]
    pairs = []
    for u in units:
        v, d = nn[u]
        if nn[v][0] == u and u < v and d <= thr and l1[units.index(u)] == l1[units.index(v)] and \
                l2[units.index(u)] == l2[units.index(v)]:
            pairs.append((d, u, v))
    pairs.sort()
    used, m16 = set(), []
    for d, u, v in pairs:
        if u in used or v in used or u == K.RARE or v == K.RARE:
            continue
        m16.append([u, v])
        used |= {u, v}
        if len(m16) == 4:
            break
    # vs shape clusters (majority EVA letter of each shape cluster)
    shape_cmp = None
    pa = K.RES / "partA_summary.json"
    if pa.exists():
        s = json.loads(pa.read_text())
        maj = {}
        for c, v in s["comp_km"].items():
            top = max(v["eva"], key=v["eva"].get)
            maj.setdefault(top, c)
        common = [u for u in units if u in maj]
        if len(common) > 3:
            shape_cmp = dict(units=common, ari_avg=float(adjusted_rand_score([maj[u] for u in common],
                                                                              [l1[units.index(u)] for u in common])))
    # Sukhotin and HMM
    suk = sukhotin(voy, units)
    suk_lat = sukhotin(lat, sorted(u for u, v in K.unit_counts(lat).items() if v >= K.RARE_MIN and u != K.RARE))
    hmm = {}
    for S in range(2, 7):
        cl, ll = hmm_classes(voy, units, S)
        g = collections.defaultdict(list)
        for u, c in cl.items():
            g[c].append(u)
        hmm[S] = dict(ll=ll, classes=sorted(g.values(), key=lambda v: (-len(v), v)))
        print("hmm", S, hmm[S]["classes"], flush=True)
    res.update(k=k, silhouettes=sc, units=units, groups=groups, ari_methods=float(adjusted_rand_score(l1, l2)),
               nearest={u: [v, d] for u, (v, d) in nn.items()}, named=named, e_runs_C6=e6,
               m16=m16 if res["gate_A2_pass"] else [], m16_if_gate_ignored=m16, allograph_js_threshold=thr,
               shape_vs_behaviour=shape_cmp, sukhotin_voynich=suk, sukhotin_latin=suk_lat, hmm=hmm,
               D=D.round(5).tolist())
    K.dump(OUT, res)
    print("groups", groups, "m16", m16, flush=True)


if __name__ == "__main__":
    main()
