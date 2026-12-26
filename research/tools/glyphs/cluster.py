"""Glyph classes from feature vectors.

Default method ("ward"): PCA -> k-means micro-clusters (many, small) -> Ward tree over the
micro-cluster centres -> cut at k.  Runs in O(N) memory, so it works on 10^5 glyphs.  A class is a
set of micro-clusters, so a class may hold several written variants of one shape.

choose k:  `stability` refits the whole thing on random subsamples and reports, for every k in a
grid, the mean adjusted Rand index between pairs of refits (all points labelled by each refit).
`pick_k` takes the largest k whose stability is within `tol` of the best stability at k >= k_min.

Alternative ("hdbscan"): density clustering of a subsample; reported as a cross-check on k.
"""
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score


def _nearest(X, C, chunk=8192):
    """(index of nearest row of C, distance, index of second nearest, distance) per row of X."""
    i1 = np.zeros(len(X), np.int64)
    d1 = np.zeros(len(X), np.float32)
    c2 = (C ** 2).sum(1)
    for a in range(0, len(X), chunk):
        x = X[a:a + chunk]
        d = (x ** 2).sum(1)[:, None] - 2 * x @ C.T + c2[None]
        j = np.argmin(d, 1)
        i1[a:a + chunk] = j
        d1[a:a + chunk] = np.sqrt(np.maximum(d[np.arange(len(x)), j], 0))
    return i1, d1


class Model:
    """pca + micro-cluster centres + micro -> class map."""

    def __init__(self, pca, centres, counts, scale, Z):
        self.pca, self.centres, self.counts, self.scale = pca, centres, counts, scale
        self.Z = Z                      # Ward linkage of the centres
        self.micro_class = None
        self.k = None

    def embed(self, X):
        return self.pca.transform(X).astype(np.float32)

    def micro(self, X):
        return _nearest(self.embed(X), self.centres)

    def cut(self, k):
        lab = fcluster(self.Z, t=k, criterion="maxclust") - 1
        # class ids ordered by size (largest = 0) so that ids are stable for a given fit
        size = np.bincount(lab, weights=self.counts, minlength=lab.max() + 1)
        order = np.argsort(-size, kind="stable")
        remap = np.empty(len(order), int)
        remap[order] = np.arange(len(order))
        self.micro_class = remap[lab]
        self.k = int(len(order))
        return self

    def predict(self, X):
        """(class, confidence, micro-cluster, fit).  confidence = 1 - d(nearest centre) /
        d(nearest centre of another class); fit = d / typical member distance of that micro-cluster."""
        E = self.embed(X)
        m, d1 = _nearest(E, self.centres)
        cls = self.micro_class[m]
        d2 = np.full(len(E), np.inf, np.float32)
        c2 = (self.centres ** 2).sum(1)
        for a in range(0, len(E), 8192):
            x = E[a:a + 8192]
            d = np.sqrt(np.maximum((x ** 2).sum(1)[:, None] - 2 * x @ self.centres.T + c2[None], 0))
            d[self.micro_class[None, :] == cls[a:a + 8192, None]] = np.inf
            d2[a:a + 8192] = d.min(1)
        conf = np.clip(1.0 - d1 / np.maximum(d2, 1e-6), 0, 1)
        return cls, conf, m, d1 / self.scale[m]


def fit(X, n_micro=None, n_pca=40, seed=0, pca=None):
    N = len(X)
    if pca is None:
        pca = PCA(n_components=min(n_pca, X.shape[1], max(2, N - 1)), random_state=seed).fit(X)
    E = pca.transform(X).astype(np.float32)
    n_micro = int(n_micro or np.clip(N // 25, 20, 600))
    n_micro = max(2, min(n_micro, N // 2))
    if N > 20000:
        km = MiniBatchKMeans(n_micro, random_state=seed, n_init=3, batch_size=4096, max_iter=200).fit(E)
    else:
        km = KMeans(n_micro, random_state=seed, n_init=2).fit(E)
    C = km.cluster_centers_.astype(np.float32)
    m, d = _nearest(E, C)
    counts = np.bincount(m, minlength=n_micro).astype(float)
    keep = counts > 0
    C, counts = C[keep], counts[keep]
    m, d = _nearest(E, C)
    glob = float(np.median(d)) if len(d) else 1.0
    scale = np.array([np.median(d[m == i]) if (m == i).sum() >= 3 else glob for i in range(len(C))])
    scale = np.maximum(scale, 0.5 * glob).astype(np.float32)
    Z = linkage(C, method="ward")
    return Model(pca, C, counts, scale, Z)


def stability(X, ks, n_rep=8, frac=0.8, seed=0, n_micro=None, n_pca=40, max_eval=20000):
    """{k: mean pairwise ARI over n_rep subsample refits}, plus the sd."""
    rng = np.random.default_rng(seed)
    N = len(X)
    pca = PCA(n_components=min(n_pca, X.shape[1], max(2, N - 1)), random_state=seed).fit(X)
    ev = rng.choice(N, min(N, max_eval), replace=False)
    labs = {k: [] for k in ks}
    for r in range(n_rep):
        sub = rng.choice(N, int(frac * N), replace=False)
        nm = int(n_micro or np.clip(N // 25, 20, 600))
        M = fit(X[sub], n_micro=nm, seed=seed + 1 + r, pca=pca)
        m, _ = _nearest(pca.transform(X[ev]).astype(np.float32), M.centres)
        for k in ks:
            if k <= len(M.centres):
                labs[k].append((fcluster(M.Z, t=k, criterion="maxclust") - 1)[m])
    out = {}
    for k in ks:
        L = labs[k]
        if len(L) < 2:
            continue
        a = [adjusted_rand_score(L[i], L[j]) for i in range(len(L)) for j in range(i + 1, len(L))]
        out[int(k)] = dict(ari=float(np.mean(a)), sd=float(np.std(a)))
    return out


def pick_k(stab, k_min=10, tol=0.03):
    ks = sorted(k for k in stab if k >= k_min) or sorted(stab)
    best = max(stab[k]["ari"] for k in ks)
    return max(k for k in ks if stab[k]["ari"] >= best - tol)


def hdbscan_count(X, n_pca=20, max_n=15000, min_cluster_size=None, seed=0):
    """Cross-check: number of HDBSCAN clusters and the share of points it leaves as noise."""
    from sklearn.cluster import HDBSCAN
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), min(len(X), max_n), replace=False)
    E = PCA(n_components=min(n_pca, X.shape[1], len(idx) - 1), random_state=seed).fit_transform(X[idx])
    mcs = int(min_cluster_size or max(5, len(idx) // 400))
    lab = HDBSCAN(min_cluster_size=mcs, min_samples=max(3, mcs // 2)).fit_predict(E)
    return dict(n_clusters=int(lab.max() + 1), noise_share=float((lab < 0).mean()), min_cluster_size=mcs, n=int(len(idx)))


def prototypes(imgs, E, cls, micro, model):
    """Per class: mean image, medoid index (the member nearest the centre of the class's largest
    micro-cluster), member count."""
    out = {}
    for c in range(model.k):
        idx = np.nonzero(cls == c)[0]
        if idx.size == 0:
            continue
        mc = np.bincount(micro[idx], minlength=len(model.centres))
        big = int(np.argmax(mc))
        core = idx[micro[idx] == big]
        d = ((E[core] - model.centres[big]) ** 2).sum(1)
        med = int(core[np.argmin(d)])
        near = core[np.argsort(d)[:max(1, min(len(core), 200))]]
        out[c] = dict(mean=imgs[near].astype(np.float32).mean(0), medoid=med, n=int(idx.size),
                      n_variants=int((mc >= max(3, 0.1 * idx.size)).sum()))
    return out
