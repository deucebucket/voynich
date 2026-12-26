"""Type-level feature vectors and a Gaussian mixture over them (second, model-free
view of the strata question).  Features per type:
  glyph n-gram profile   relative frequency of each unit + of the 40 commonest unit bigrams
  affix pattern          one-hot of first unit, last unit, last two units (20 commonest each)
  length                 number of units
  positional behaviour   shrunk shares line-initial / line-final / paragraph-initial,
                         mean relative line position, log token count
"""
import collections
import numpy as np
from sklearn.decomposition import PCA
from sklearn.mixture import GaussianMixture


def _top(counter, n):
    return [k for k, _ in counter.most_common(n)]


def build(type_units, count, pos_sums, n_bi=40, n_aff=20, shrink=5.0):
    n = len(type_units)
    alphabet = sorted({u for us in type_units for u in us})
    aix = {u: i for i, u in enumerate(alphabet)}
    bi = collections.Counter(b for us in type_units for b in zip(us, us[1:]))
    first = collections.Counter(us[0] for us in type_units)
    last = collections.Counter(us[-1] for us in type_units)
    last2 = collections.Counter(us[-2:] for us in type_units if len(us) >= 2)
    bix = {b: i for i, b in enumerate(_top(bi, n_bi))}
    fix = {b: i for i, b in enumerate(_top(first, n_aff))}
    lix = {b: i for i, b in enumerate(_top(last, n_aff))}
    l2x = {b: i for i, b in enumerate(_top(last2, n_aff))}
    U = np.zeros((n, len(alphabet))); B = np.zeros((n, len(bix)))
    F = np.zeros((n, len(fix))); La = np.zeros((n, len(lix))); L2 = np.zeros((n, len(l2x)))
    ln = np.zeros((n, 1))
    for i, us in enumerate(type_units):
        ln[i] = len(us)
        for u in us:
            U[i, aix[u]] += 1.0 / len(us)
        for b in zip(us, us[1:]):
            if b in bix:
                B[i, bix[b]] += 1.0 / max(1, len(us) - 1)
        if us[0] in fix: F[i, fix[us[0]]] = 1
        if us[-1] in lix: La[i, lix[us[-1]]] = 1
        if len(us) >= 2 and us[-2:] in l2x: L2[i, l2x[us[-2:]]] = 1
    glob = pos_sums.sum(0) / count.sum()
    P = (pos_sums + shrink * glob) / (count[:, None] + shrink)       # shrunk toward corpus mean
    X = np.hstack([U, B, F, La, L2, ln, P, np.log(count)[:, None]])
    sd = X.std(0)
    keep = sd > 1e-9
    return (X[:, keep] - X[:, keep].mean(0)) / sd[keep]


def select_k(X, ks=range(1, 7), n_pc=12, folds=3, seed=0, n_init=2):
    """PCA to n_pc dims, full-covariance GMM; held-out LL per type and BIC per k."""
    Z = PCA(n_pc, random_state=seed).fit_transform(X)
    n = len(Z)
    fold = np.random.default_rng(seed).permutation(n) % folds
    ho, bic, labels = {}, {}, {}
    for k in ks:
        tot = 0.0
        for f in range(folds):
            g = GaussianMixture(k, covariance_type="full", n_init=n_init, reg_covar=1e-4,
                                random_state=seed + f).fit(Z[fold != f])
            tot += float(g.score_samples(Z[fold == f]).sum())
        ho[k] = tot / n
        g = GaussianMixture(k, covariance_type="full", n_init=n_init, reg_covar=1e-4, random_state=seed).fit(Z)
        bic[k] = float(g.bic(Z))
        labels[k] = g.predict(Z)
    k_ho = max(ho, key=ho.get)
    return {"ho": ho, "bic": bic, "k_ho": k_ho, "k_bic": min(bic, key=bic.get),
            "gain": {k: ho[k] - ho[1] for k in ho}, "best_gain": ho[k_ho] - ho[1], "labels": labels}
