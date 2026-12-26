"""Test 5: does the paragraph-first word predict the paragraph body?

`paragraph_table` reduces a corpus to one row per paragraph (first word, strata, body
token lists).  `key_test` computes the 10 pre-specified statistics on a body window and
compares them with permutations of the first words among paragraphs.
"""
from collections import Counter, defaultdict

import numpy as np

from .common import L, par_ids
from .criteria5 import MIN_BODY, N_PERM5, SEED5

TOP_WORDS = 100
MIN_GROUP = 5


def paragraph_table(tokens):
    """List of paragraphs: {first (units tuple), stratum, page, body (token list),
    line1 (bool per body token: on the first line)}; only paragraphs that start with a
    `pi` token and have >= MIN_BODY body words."""
    pid = par_ids(tokens)
    pars = defaultdict(list)
    for i, p in enumerate(pid):
        if p is not None:
            pars[(tokens[i]["pg"], p)].append(i)
    out = []
    for (pg, _), idxs in pars.items():
        t0 = tokens[idxs[0]]
        if not t0["pi"] or len(idxs) - 1 < MIN_BODY:
            continue
        body = [tokens[i] for i in idxs[1:]]
        out.append({"first": tuple(t0["u"]), "page": pg,
                    "stratum": (t0.get("se"), t0.get("cu"), t0.get("hd")),
                    "body": body, "line1": [t["ln"] == t0["ln"] for t in body]})
    return out


def _labels(values, min_group=MIN_GROUP):
    c = Counter(values)
    names = {v: (v if c[v] >= min_group else "OTHER") for v in c}
    ids = {}
    return np.array([ids.setdefault(names[v], len(ids)) for v in values])


def _len_bin(u):
    return min(max(len(u), 3), 8)


def _mi(labels, counts):
    """Plug-in MI (bits) between paragraph label and symbol; counts is paragraphs x symbols."""
    k = labels.max() + 1
    tab = np.zeros((k, counts.shape[1]))
    np.add.at(tab, labels, counts)
    n = tab.sum()
    if n == 0:
        return float("nan")
    p = tab / n
    pr, pc = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
    nz = p > 0
    return float((p[nz] * np.log2(p[nz] / (pr @ pc)[nz])).sum())


def _cos(counts):
    norm = np.linalg.norm(counts, axis=1, keepdims=True)
    x = counts / np.where(norm > 0, norm, 1)
    return x @ x.T


def _body_counts(table, select):
    """select(paragraph) -> list of body tokens to use.  Returns glyph and word count
    matrices and the bool array of paragraphs with >= 3 selected tokens."""
    bodies = [select(p) for p in table]
    units = sorted({u for b in bodies for t in b for u in t["u"]})
    ucode = {u: i for i, u in enumerate(units)}
    wc = Counter(t["w"] for b in bodies for t in b)
    top = {w: i for i, (w, _) in enumerate(sorted(wc.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP_WORDS])}
    G = np.zeros((len(table), len(units)))
    W = np.zeros((len(table), TOP_WORDS + 1))
    for k, b in enumerate(bodies):
        for t in b:
            W[k, top.get(t["w"], TOP_WORDS)] += 1
            for u in t["u"]:
                G[k, ucode[u]] += 1
    return G, W, np.array([len(b) >= 3 for b in bodies])


def _perm(rng, blocks, n):
    p = np.arange(n)
    for idx in blocks:
        p[idx] = rng.permutation(idx)
    return p


def _blocks(keys):
    d = defaultdict(list)
    for i, k in enumerate(keys):
        d[k].append(i)
    return [np.array(v) for v in d.values() if len(v) > 1]


def key_test(table, select=lambda p: p["body"], n_perm=N_PERM5, seed=SEED5,
             nulls=("stratified", "same_page", "unstratified")):
    """Returns {null: {statistic: {real, null_mean, null_sd, z}}} plus counts."""
    G, W, ok = _body_counts(table, select)
    keep = np.flatnonzero(ok)
    table = [table[i] for i in keep]
    G, W = G[keep], W[keep]
    n = len(table)
    firsts = [p["first"] for p in table]
    feat = {"first_unit": _labels([u[0] for u in firsts]),
            "length_bin": _labels([_len_bin(u) for u in firsts], 1),
            "last_unit": _labels([u[-1] for u in firsts])}
    wid = _labels(firsts, 1)
    same = wid[:, None] == wid[None, :]
    types = sorted(set(firsts))
    tid = {u: i for i, u in enumerate(types)}
    te = np.zeros((len(types), len(types)), dtype=bool)
    for a in range(len(types)):
        for b in range(a + 1, len(types)):
            if abs(len(types[a]) - len(types[b])) <= 1 and L.one_edit(list(types[a]), list(types[b])):
                te[a, b] = te[b, a] = True
    ti = np.array([tid[u] for u in firsts])
    edit = te[ti][:, ti]
    sims = {"glyph": _cos(G), "word": _cos(W)}
    cnts = {"glyph": G, "word": W}
    pairs = {"same_word": np.nonzero(np.triu(same, 1)), "one_edit": np.nonzero(np.triu(edit, 1))}

    def stats(p):
        # p[a] = index of the paragraph whose first word paragraph a receives
        inv = np.argsort(p)
        out = {}
        for body in ("glyph", "word"):
            for f, lab in feat.items():
                out[f"{f}|{body}"] = _mi(lab[p], cnts[body])
            for f, (pi_, pj_) in pairs.items():
                out[f"{f}|{body}"] = (float(sims[body][inv[pi_], inv[pj_]].mean())
                                      if len(pi_) else float("nan"))
        return out

    real = stats(np.arange(n))
    keysets = {"stratified": [p["stratum"] for p in table], "same_page": [p["page"] for p in table],
               "unstratified": [0] * n}
    res = {"n_paragraphs": n, "n_same_word_pairs": int(np.triu(same, 1).sum()),
           "n_one_edit_pairs": int(np.triu(edit, 1).sum()),
           "n_movable_same_page": int(sum(len(b) for b in _blocks(keysets["same_page"])))}
    for null in nulls:
        rng = np.random.default_rng(seed)
        blocks = _blocks(keysets[null])
        rows = [stats(_perm(rng, blocks, n)) for _ in range(n_perm)]
        res[null] = {}
        for k, rv in real.items():
            vals = np.array([r[k] for r in rows])
            sd = float(np.nanstd(vals, ddof=1))
            res[null][k] = {"real": rv, "null_mean": float(np.nanmean(vals)), "null_sd": sd,
                            "z": (rv - float(np.nanmean(vals))) / sd if sd > 1e-12 else None}
    return res


def window_select(lo, hi):
    return lambda p: p["body"][lo - 1:hi]


def line1_select(first_line):
    return lambda p: [t for t, f in zip(p["body"], p["line1"]) if f == first_line]


def reuse_share(table):
    """K3: share of body tokens whose word type also occurs in another paragraph's body."""
    where = defaultdict(set)
    for k, p in enumerate(table):
        for t in p["body"]:
            where[t["w"]].add(k)
    n = sum(len(p["body"]) for p in table)
    return sum(len(where[t["w"]]) > 1 for p in table for t in p["body"]) / n
