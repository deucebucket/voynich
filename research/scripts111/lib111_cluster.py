"""Round 111 C2 decision machinery (PREREG111): M1 Gaussian mixture + BIC against a within-set Gaussian null,
M2 k-means + gap statistic on the raster PCA, bootstrap stability, transfer ARI for recurrence across hands.
"""
import warnings

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
from sklearn.mixture import GaussianMixture

import lib111 as L

KMAX = 6
NNULL = 30
warnings.filterwarnings("ignore")


def zscore(X):
    X = np.asarray(X, float)
    sd = X.std(0)
    keep = sd > 1e-9
    return (X[:, keep] - X[:, keep].mean(0)) / sd[keep]


def feat_matrix(rows):
    return np.array([[r["feat"][k] for k in L.FEATS] for r in rows], float)


def raster_pca(rows):
    R = np.array([np.asarray(r["raster"], float).ravel() for r in rows])
    p = PCA(n_components=min(10, R.shape[0] - 1, R.shape[1]), random_state=0).fit(R)
    k = int(np.searchsorted(np.cumsum(p.explained_variance_ratio_), 0.90) + 1)
    k = max(2, min(k, 10, len(p.explained_variance_ratio_)))
    return p.transform(R)[:, :k]


def _bics(X, seed):
    out, models = [], []
    for k in range(1, KMAX + 1):
        if k * (X.shape[1] + 1) >= len(X):
            break
        g = GaussianMixture(k, covariance_type="full", n_init=5, random_state=seed, reg_covar=1e-4).fit(X)
        out.append(g.bic(X))
        models.append(g)
    return np.array(out), models


def m1(X, seed=0, nnull=NNULL):
    """-> dict(k, dbic, null_mean, null_sd, z, p95, bics, labels, model)."""
    X = zscore(X)
    b, models = _bics(X, seed)
    dbic = float(b[0] - b.min())
    kb = int(np.argmin(b) + 1)
    rng = np.random.default_rng(seed + 7)
    mu, C = X.mean(0), np.cov(X.T)
    null = []
    for s in range(nnull):
        Y = rng.multivariate_normal(mu, C, size=len(X))
        bn, _ = _bics(zscore(Y), seed + 100 + s)
        null.append(float(bn[0] - bn.min()))
    null = np.array(null)
    sd = float(null.std(ddof=1)) or 1e-9
    z = (dbic - null.mean()) / sd
    p95 = float(np.percentile(null, 95))
    rej = bool(dbic > p95 and z >= 2)
    k = kb if rej else 1
    g = models[k - 1]
    return dict(k=k, k_bic=kb, dbic=dbic, null_mean=float(null.mean()), null_sd=sd, z=float(z), p95=p95,
                reject=rej, bics=[float(v) for v in b], labels=g.predict(X), post=g.predict_proba(X).max(1), model=g, X=X)


def _logW(X, k, seed):
    if k == 1:
        return float(np.log(((X - X.mean(0)) ** 2).sum()))
    km = KMeans(k, n_init=5, random_state=seed).fit(X)
    return float(np.log(km.inertia_))


def m2(Z, seed=0, B=NNULL):
    """Gap statistic (Tibshirani et al. 2001), PCA-box uniform reference. -> dict(k, gap, s, labels)."""
    Z = np.asarray(Z, float)
    Zc = Z - Z.mean(0)
    _, _, Vt = np.linalg.svd(Zc, full_matrices=False)
    Zp = Zc @ Vt.T
    lo, hi = Zp.min(0), Zp.max(0)
    rng = np.random.default_rng(seed + 11)
    ks = list(range(1, KMAX + 1))
    lw = np.array([_logW(Zc, k, seed) for k in ks])
    ref = np.zeros((B, len(ks)))
    for b in range(B):
        U = rng.uniform(lo, hi, size=Zp.shape) @ Vt
        ref[b] = [_logW(U, k, seed + b) for k in ks]
    gap = ref.mean(0) - lw
    s = ref.std(0) * np.sqrt(1 + 1.0 / B)
    k = ks[-1]
    for i in range(len(ks) - 1):
        if gap[i] >= gap[i + 1] - s[i + 1]:
            k = ks[i]
            break
    lab = np.zeros(len(Z), int) if k == 1 else KMeans(k, n_init=5, random_state=seed).fit_predict(Zc)
    return dict(k=int(k), gap=[float(v) for v in gap], s=[float(v) for v in s], labels=lab)


def decide(rows, seed=0, boot=0):
    X = feat_matrix(rows)
    Z = raster_pca(rows)
    a, b = m1(X, seed), m2(Z, seed)
    out = dict(n=len(rows), m1={k: v for k, v in a.items() if k not in ("labels", "post", "model", "X")},
               m2={k: v for k, v in b.items() if k != "labels"}, types=bool(a["k"] >= 2 and b["k"] >= 2),
               agree=bool((a["k"] >= 2) == (b["k"] >= 2)))
    out["_m1"], out["_m2"] = a, b
    if boot:
        rng = np.random.default_rng(seed + 99)
        k1s, k2s = [], []
        for s in range(boot):
            idx = rng.choice(len(rows), len(rows), replace=True)
            rr = [rows[i] for i in idx]
            k1s.append(m1(feat_matrix(rr), seed + s, nnull=10)["k"])
            k2s.append(m2(raster_pca(rr), seed + s, B=10)["k"])
        out["boot"] = dict(n=boot, k1=dict(zip(*np.unique(k1s, return_counts=True))), k2=dict(zip(*np.unique(k2s, return_counts=True))),
                           same_k1=float(np.mean(np.array(k1s) == a["k"])), same_k2=float(np.mean(np.array(k2s) == b["k"])))
        out["boot"]["k1"] = {int(k): int(v) for k, v in out["boot"]["k1"].items()}
        out["boot"]["k2"] = {int(k): int(v) for k, v in out["boot"]["k2"].items()}
    return out


def transfer_ari(XA, kA, XB, labB, seed=0, nnull=NNULL):
    """Fit A's model (kA, on A's own z-scores; B z-scored on its own), label B, ARI with B's own labels.
    Null: A replaced by a Gaussian sample with A's mean/cov (same k)."""
    A, Bz = zscore(XA), zscore(XB)
    g = GaussianMixture(kA, covariance_type="full", n_init=5, random_state=seed, reg_covar=1e-4).fit(A)
    obs = adjusted_rand_score(labB, g.predict(Bz))
    rng = np.random.default_rng(seed + 5)
    null = []
    for s in range(nnull):
        Y = zscore(rng.multivariate_normal(A.mean(0), np.cov(A.T), size=len(A)))
        gn = GaussianMixture(kA, covariance_type="full", n_init=3, random_state=seed + s, reg_covar=1e-4).fit(Y)
        null.append(adjusted_rand_score(labB, gn.predict(Bz)))
    null = np.array(null)
    z = (obs - null.mean()) / (null.std(ddof=1) or 1e-9)
    return dict(ari=float(obs), null_mean=float(null.mean()), null_sd=float(null.std(ddof=1)), z=float(z),
                recur=bool(obs >= 0.3 and z >= 2))


# ---------------------------------------------------------------- E1 (exploratory, post-hoc, labelled as such)
def separation(X, seed=0):
    """Project z-scored features on the 2-means centroid axis; bimodality coefficient (BC; > 0.555 hints at two
    modes) and Ashman's D of a 2-component 1-D Gaussian mixture on the projection (D > 2: clean separation)."""
    from scipy.stats import kurtosis, skew
    Z = zscore(X)
    km = KMeans(2, n_init=10, random_state=seed).fit(Z)
    ax = km.cluster_centers_[1] - km.cluster_centers_[0]
    p = Z @ (ax / np.linalg.norm(ax))
    n = len(p)
    g, k = skew(p), kurtosis(p)
    bc = (g * g + 1) / (k + 3 * (n - 1) ** 2 / ((n - 2) * (n - 3)))
    gm = GaussianMixture(2, n_init=5, random_state=seed).fit(p.reshape(-1, 1))
    m, v = gm.means_.ravel(), gm.covariances_.ravel()
    D = float(np.sqrt(2) * abs(m[0] - m[1]) / np.sqrt(v[0] + v[1]))
    return dict(bc=float(bc), ashman_d=D, minor_share=float(min(km.labels_.mean(), 1 - km.labels_.mean())))
