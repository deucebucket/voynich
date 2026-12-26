"""Round 48 shared helpers: page texts, metadata, text similarity, partial Mantel with stratified permutations."""
import collections
import json
import math
import pathlib
import re
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RES = BASE / "results48"
VERSION = "10b"
MIN_TOK = 20
ZL_FILE = BASE / "ledger" / "sources" / "voynich_nu_transliterations" / "ZL3b-n.txt"
CRUYDE = BASE / "ledger" / "sources" / "naibbe_2025_github" / "greshko-naibbe-cipher-5145f52" / "figure_utils" / \
    "gaskell_bowern_2022" / "data" / "meaningful" / "texts" / "Historical - Flemish - Technical - Cruydeboeck.txt"


def zl_headers():
    out = collections.OrderedDict()
    for line in open(ZL_FILE, encoding="utf-8", errors="replace"):
        m = re.match(r"^<(f\d+[rv]\d*)>\s+<!(.*)>", line)
        if m:
            out[m.group(1)] = dict(re.findall(r"\$(\w)=(\S+?)(?=\s|$)", m.group(2)))
    return out


_C = {}


def voynich():
    if "v" not in _C:
        _C["v"] = L.load_corpus("voynich_all", version=VERSION)
    return _C["v"]


def page_data():
    """-> pages (bound order), meta {pg: dict(se, cu, hd, Q, B, F, order)}, para {pg: [token dicts]}, labels {pg: [...]}"""
    v = voynich()
    hdr = zl_headers()
    meta, para, labels = collections.OrderedDict(), collections.defaultdict(list), collections.defaultdict(list)
    for t in v:
        if not t.get("ok", True) or not t["u"]:
            continue
        if t["pg"] not in meta:
            h = hdr.get(t["pg"], {})
            meta[t["pg"]] = {"se": t["se"], "cu": t["cu"], "hd": t["hd"], "Q": h.get("Q"), "B": h.get("B"), "F": h.get("F"),
                             "order": len(meta)}
        if t["lt"] == "paragraph":
            para[t["pg"]].append(t)
        elif t["lt"] == "label":
            labels[t["pg"]].append(t)
    return list(meta), meta, para, labels


def folio_no(pg):
    return int(re.match(r"f(\d+)", pg).group(1))


# ------------------------------------------------------------------ text similarity
def tfidf_cos(docs):
    """docs: list of lists of items -> cosine matrix of (1+log tf) * log(N/df) vectors."""
    N = len(docs)
    df = collections.Counter()
    cnts = [collections.Counter(d) for d in docs]
    for c in cnts:
        df.update(c.keys())
    vocab = {w: i for i, w in enumerate(df)}
    idf = np.array([math.log(N / df[w]) for w in vocab])
    X = np.zeros((N, len(vocab)))
    for i, c in enumerate(cnts):
        for w, k in c.items():
            X[i, vocab[w]] = (1 + math.log(k)) * idf[vocab[w]]
    nr = np.linalg.norm(X, axis=1, keepdims=True)
    X = X / np.where(nr > 0, nr, 1)
    return X @ X.T


def jaccard(docs):
    S = [set(d) for d in docs]
    n = len(S)
    M = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            u = len(S[i] | S[j])
            M[i, j] = M[j, i] = len(S[i] & S[j]) / u if u else 0.0
    return M


def trigrams(units_list):
    out = []
    for u in units_list:
        s = ["^"] + list(u) + ["$"]
        out += ["\x1f".join(s[k:k + 3]) for k in range(len(s) - 2)]
    return out


def text_mats(word_docs, unit_docs=None):
    out = {"T_w": tfidf_cos(word_docs), "T_j": jaccard(word_docs)}
    if unit_docs is not None:
        out["T_g"] = tfidf_cos([trigrams(d) for d in unit_docs])
    return out


# ------------------------------------------------------------------ partial Mantel
def rankdata(x):
    o = np.argsort(x, kind="mergesort")
    r = np.empty(len(x)); r[o] = np.arange(len(x))
    # average ties
    xs = x[o]
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[i]:
            j += 1
        if j > i:
            r[o[i:j + 1]] = (i + j) / 2
        i = j + 1
    return r


def resid(y, X):
    A = np.column_stack([np.ones(len(y)), X]) if X is not None and X.size else np.ones((len(y), 1))
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    return y - A @ beta


def within_pairs(strata):
    """strata: list of stratum keys per page -> I, J arrays of within-stratum pairs (i<j)."""
    I, J = [], []
    n = len(strata)
    for i in range(n):
        for j in range(i + 1, n):
            if strata[i] == strata[j]:
                I.append(i); J.append(j)
    return np.array(I), np.array(J)


def partial_mantel(Pm, Tm, strata, cov_fn, n_perm=10000, seed=0):
    """Pm picture similarity matrix, Tm text similarity matrix (n x n), strata per page, cov_fn(I, J) -> covariate
    matrix over pairs.  Smouse method: rank, residualise both on the covariates, correlate; null permutes page labels
    of the picture residual matrix within strata."""
    n = len(strata)
    I, J = within_pairs(strata)
    X = cov_fn(I, J)
    rx = resid(rankdata(Pm[I, J]), X)
    ry = resid(rankdata(Tm[I, J]), X)
    ry = (ry - ry.mean()) / (ry.std() + 1e-12)
    R = np.zeros((n, n)); R[I, J] = rx; R[J, I] = rx

    def corr(a):
        a = (a - a.mean()) / (a.std() + 1e-12)
        return float((a * ry).mean())
    r0 = corr(rx)
    rng = np.random.default_rng(seed)
    groups = collections.defaultdict(list)
    for i, s in enumerate(strata):
        groups[s].append(i)
    groups = [np.array(g) for g in groups.values()]
    null = np.empty(n_perm)
    perm = np.arange(n)
    for k in range(n_perm):
        for g in groups:
            perm[g] = rng.permutation(g)
        null[k] = corr(R[perm[I], perm[J]])
    return {"r": r0, "n_pairs": int(len(I)), "null_mean": float(null.mean()), "null_sd": float(null.std()),
            "z": float((r0 - null.mean()) / (null.std() + 1e-12)),
            "p_one_sided": float(((null >= r0).sum() + 1) / (n_perm + 1))}


def holm(ps):
    order = np.argsort(ps)
    m = len(ps)
    out = np.empty(m)
    run = 0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * ps[i]))
        out[i] = run
    return out


def cruydeboeck_chapters():
    txt = open(CRUYDE, encoding="utf-8", errors="replace").read()
    parts = re.split(r"(Van [^.]{2,60}?\. Cap\. [IVXL]+\.)", txt)
    chapters = []
    for k in range(1, len(parts) - 1, 2):
        head = parts[k]
        body = parts[k + 1]
        name = re.match(r"Van ([^.]+)\.", head).group(1)
        toks = re.findall(r"[a-zà-ÿ]+", (head + " " + body).lower())
        chapters.append({"head": head, "name": name, "tokens": toks})
    return chapters
