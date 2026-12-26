"""Mixture of first-order glyph Markov chains over word types.

Each stratum c has its own letter model T_c[prev -> next] with START and END states, so
a stratum is 'a vocabulary layer spelled under its own letter model' (the English
Germanic/Latinate picture).  A type is a sparse vector of transition counts; the
complete-data log-likelihood is linear in it, so EM is two sparse matrix products.
"""
import numpy as np
import scipy.sparse as sp
from scipy.special import logsumexp


class Encoder:
    def __init__(self, type_units):
        self.alpha = sorted({u for us in type_units for u in us})
        self.ix = {u: i + 1 for i, u in enumerate(self.alpha)}   # 0 = START
        self.S = len(self.alpha) + 1                               # rows: START+units; cols: units+END

    def encode(self, type_units):
        S, ix = self.S, self.ix
        rows, cols = [], []
        for r, us in enumerate(type_units):
            prev = 0
            for u in us:
                j = ix.get(u)
                if j is None:          # unseen unit (held-out alphabets): skip the transition
                    continue
                rows.append(r); cols.append(prev * S + (j - 1)); prev = j
            rows.append(r); cols.append(prev * S + (S - 1))
        X = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(type_units), S * S))
        X.sum_duplicates()
        return X


def _mstep(X, R, S, alpha):
    C = (X.T @ R).T.reshape(R.shape[1], S, S) + alpha
    return np.log(C / C.sum(axis=2, keepdims=True)).reshape(R.shape[1], S * S)


def _loglik(X, logT, logpi):
    J = X @ logT.T + logpi
    return J, logsumexp(J, axis=1)


def _init_R(X, k, rng):
    n = X.shape[0]
    if k == 1:
        return np.ones((n, 1))
    lab = rng.integers(0, k, n)          # (k-means init was tried: slower and worse optima)
    R = np.full((n, k), 0.1 / k)
    R[np.arange(n), lab] += 0.9
    return R


def fit(X, S, k, alpha=0.1, max_iter=150, min_iter=30, tol=1e-7, seed=0, restarts=2):
    """EM with MAP (add-alpha) smoothing.  Returns dict(logT, logpi, ll, R)."""
    best = None
    for r in range(restarts if k > 1 else 1):
        rng = np.random.default_rng(seed * 7919 + r)
        R = _init_R(X, k, rng)
        prev = -np.inf
        for it in range(max_iter):
            logT = _mstep(X, R, S, alpha)
            logpi = np.log((R.sum(0) + 1.0) / (R.sum() + k))
            J, lse = _loglik(X, logT, logpi)
            ll = float(lse.sum())
            R = np.exp(J - lse[:, None])
            if k == 1 or (it >= min_iter and ll - prev < tol * abs(ll)):
                break
            prev = ll
        if best is None or ll > best["ll"]:
            best = {"logT": logT, "logpi": logpi, "ll": ll, "R": R}
    return best


def n_params(S, k):
    return k * S * (S - 1) + (k - 1)


def select_k(type_units, ks=range(1, 7), folds=3, seed=0, alpha=0.1, restarts=2, keep_fit=()):
    """Held-out log-likelihood (nats per type, K-fold over types) and BIC for each k.

    Returns {"ho": {k: mean heldout LL/type}, "bic": {k: BIC}, "k_ho", "k_bic",
             "gain": {k: ho[k]-ho[1]}, "fits": {k: full-data fit for k in keep_fit}}.
    """
    enc = Encoder(type_units)
    X = enc.encode(type_units)
    n = X.shape[0]
    rng = np.random.default_rng(seed)
    fold = rng.permutation(n) % folds
    ho, bic, fits = {}, {}, {}
    for k in ks:
        tot = 0.0
        for f in range(folds):
            tr, te = np.where(fold != f)[0], np.where(fold == f)[0]
            m = fit(X[tr], enc.S, k, alpha, seed=seed + f, restarts=restarts)
            tot += float(_loglik(X[te], m["logT"], m["logpi"])[1].sum())
        ho[k] = tot / n
        m = fit(X, enc.S, k, alpha, seed=seed + 99, restarts=restarts)
        bic[k] = -2 * m["ll"] + n_params(enc.S, k) * np.log(n)
        if k in keep_fit:
            fits[k] = m
    k_ho = max(ho, key=ho.get)
    return {"ho": ho, "bic": bic, "k_ho": k_ho, "k_bic": min(bic, key=bic.get),
            "gain": {k: ho[k] - ho[1] for k in ho}, "best_gain": ho[k_ho] - ho[1],
            "n_types": n, "S": enc.S, "fits": fits, "enc": enc}


def hard_labels(fitres):
    return fitres["R"].argmax(1)


def supervised_ceiling(type_units, truth, folds=5, alpha=0.1, seed=0):
    """Cross-validated labels from one Markov chain per TRUE stratum: the most a
    spelling-only order-1 model can recover when it is told the answer on the training
    folds.  truth: list of labels, None = unlabeled (ignored).  Returns predicted labels
    (index into sorted label set) for every type and the label list."""
    enc = Encoder(type_units)
    X = enc.encode(type_units)
    labs = sorted({t for t in truth if t is not None})
    y = np.array([labs.index(t) if t is not None else -1 for t in truth])
    n = len(y)
    fold = np.random.default_rng(seed).permutation(n) % folds
    pred = np.zeros(n, int)
    for f in range(folds):
        tr = (fold != f) & (y >= 0)
        R = np.zeros((n, len(labs)))
        R[tr, y[tr]] = 1
        logT = _mstep(X, R, enc.S, alpha)
        pred[fold == f] = (X[fold == f] @ logT.T + np.log(R.sum(0) / R.sum())).argmax(1)
    return pred, y
