"""Length models: does content add to style?  Grouped (by page) cross-validation, CPU, 1 thread."""
import numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from . import config as C


def onehot(values, prefix):
    cats = sorted(set(map(str, values)))
    return np.array([[float(str(v) == c) for c in cats] for v in values]), [f"{prefix}={c}" for c in cats]


def oof_abs_error(X, y, groups, kind, n_rep=20, seed=C.SEED):
    """Mean out-of-fold absolute error per sample over n_rep grouped 5-fold splits."""
    rng = np.random.default_rng(seed)
    ug = np.array(sorted(set(groups)))
    g = np.array(groups)
    err = np.zeros((n_rep, len(y)))
    for r in range(n_rep):
        fold_of = dict(zip(rng.permutation(ug), np.arange(len(ug)) % 5))
        f = np.array([fold_of[x] for x in g])
        for k in range(5):
            tr, te = f != k, f == k
            if not te.any():
                continue
            if X.shape[1] == 0:
                pred = np.full(te.sum(), np.median(y[tr]))
            elif kind == "ridge":
                m = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 12)))
                pred = m.fit(X[tr], y[tr]).predict(X[te])
            else:
                m = RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=int(seed % 10000) + r, n_jobs=1)
                pred = m.fit(X[tr], y[tr]).predict(X[te])
            err[r, te] = np.abs(pred - y[te])
    return err.mean(0)


def compare(e_a, e_b, groups, n_boot=2000, seed=C.SEED):
    """MAE of model a and b and a page-cluster bootstrap interval for (b - a) / a."""
    rng = np.random.default_rng(seed)
    g = np.array(groups)
    ug = np.array(sorted(set(groups)))
    idx = {u: np.nonzero(g == u)[0] for u in ug}
    rel = []
    for _ in range(n_boot):
        pick = np.concatenate([idx[u] for u in rng.choice(ug, len(ug))])
        rel.append((e_b[pick].mean() - e_a[pick].mean()) / e_a[pick].mean())
    return dict(mae_a=float(e_a.mean()), mae_b=float(e_b.mean()), rel_change=float((e_b.mean() - e_a.mean()) / e_a.mean()),
                ci95=[float(np.percentile(rel, 2.5)), float(np.percentile(rel, 97.5))])
