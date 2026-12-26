"""Round 28 shared paths and helpers."""
import json
import pathlib
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
R28 = BASE / "results28"
R17 = BASE / "results17"
SEED = 20261121
LETTERS = ("k", "t", "p", "f")
_dark = {}


def records():
    return json.loads((R28 / "gallows_meta.json").read_text())["records"]


def dark(page):
    if page not in _dark:
        if len(_dark) > 4:
            _dark.clear()
        _dark[page] = np.load(R17 / "cache" / "dark" / f"{page}.npz")["d"]
    return _dark[page]


def full_crop(r):
    """full-resolution darkness crop of one record (uint8, 255 = ink) and the gallows box inside it"""
    X0, Y0, X1, Y1 = r["crop_box"]
    return dark(r["page"])[Y0:Y1, X0:X1]


def dump(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=float))


# ---------------------------------------------------------------- the pre-registered tests (Q2, Q3)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
N_WORKERS = 4
N_PERM = 1000


def merge_rare(y, share=0.05):
    import collections
    c = collections.Counter(y)
    n = len(y)
    keep = {k for k, v in c.items() if v >= share * n}
    return [v if v in keep else "other" for v in y]


def onehot(rows, feats, min_count):
    """rows: list of dicts; feats: list of (name, kind) with kind 'cat' or 'num'.  Rare categories -> 'other'."""
    import collections
    from scipy import sparse
    cols, data, ii, jj = {}, [], [], []
    keepcat = {}
    for f, kind in feats:
        if kind == "cat":
            c = collections.Counter(str(r[f]) for r in rows)
            keepcat[f] = {k for k, v in c.items() if v >= min_count.get(f, 1)}
    for i, r in enumerate(rows):
        for f, kind in feats:
            if kind == "num":
                key, val = f, float(r[f])
            else:
                v = str(r[f])
                key, val = f"{f}={v if v in keepcat[f] else 'other'}", 1.0
            j = cols.setdefault(key, len(cols))
            ii.append(i); jj.append(j); data.append(val)
    return sparse.csr_matrix((data, (ii, jj)), shape=(len(rows), len(cols)))


def folds_by_page(pages, k=5, seed=SEED):
    """fold id per row: rows of each page dealt round-robin into k folds after a seeded shuffle (every page in every fold)"""
    import random
    rng = random.Random(seed)
    idx = {}
    for i, p in enumerate(pages):
        idx.setdefault(p, []).append(i)
    fold = [0] * len(pages)
    off = 0
    for p in sorted(idx):
        ii = idx[p][:]
        rng.shuffle(ii)
        for t, i in enumerate(ii):
            fold[i] = (t + off) % k
        off += len(ii)
    return fold


def cv_logloss(X, y, fold, k=5):
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    classes = sorted(set(y))
    yi = np.array([classes.index(v) for v in y])
    fold = np.asarray(fold)
    ll = np.zeros(len(y))
    for f in range(k):
        tr, te = fold != f, fold == f
        if te.sum() == 0:
            continue
        present = sorted(set(yi[tr]))
        if len(present) < 2:
            ll[te] = -np.log(1e-6)
            continue
        m = LogisticRegression(C=1.0, max_iter=300)
        m.fit(X[tr], yi[tr])
        P = m.predict_proba(X[te])
        cmap = {c: q for q, c in enumerate(m.classes_)}
        pr = np.array([P[r, cmap[c]] if c in cmap else 1e-6 for r, c in enumerate(yi[te])])
        ll[te] = -np.log(np.clip(pr, 1e-6, 1))
    return float(ll.mean())


def _gain_job(args):
    Xb, Xf, y, fold = args
    return cv_logloss(Xb, y, fold) - cv_logloss(Xf, y, fold)


def _perm_within(y, strata, rng):
    import numpy as np
    y = np.array(y, dtype=object)
    out = y.copy()
    st = np.asarray(strata)
    for s in np.unique(st):
        ii = np.where(st == s)[0]
        out[ii] = y[rng.permutation(ii)]
    return list(out)


def gain_test(rows, outcome, base, ctx, min_count, strata_key="page", n_perm=N_PERM, seed=SEED, pool=None, global_null=False):
    """held-out log-loss gain of base+ctx over base (or of base over intercept if ctx is None);
    null: outcome permuted within strata (or globally), folds fixed."""
    import numpy as np
    from scipy import sparse
    y = [r[outcome] for r in rows]
    fold = folds_by_page([r["page"] for r in rows])
    if ctx is None:
        Xb = sparse.csr_matrix(np.ones((len(rows), 1)))
        Xf = onehot(rows, base, min_count)
    else:
        Xb = onehot(rows, base, min_count)
        Xf = onehot(rows, base + ctx, min_count)
    real = _gain_job((Xb, Xf, y, fold))
    rng = np.random.default_rng(seed)
    strata = [0] * len(rows) if global_null else [r[strata_key] for r in rows]
    jobs = [(Xb, Xf, _perm_within(y, strata, rng), fold) for _ in range(n_perm)]
    null = list(pool.map(_gain_job, jobs, chunksize=8)) if pool else [_gain_job(j) for j in jobs]
    null = np.array(null)
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    return dict(n=len(rows), classes=dict(__import__("collections").Counter(y)), gain=real, null_mean=mu, null_sd=sd,
                z=(real - mu) / sd if sd > 0 else None, p=float((1 + (null >= real).sum()) / (n_perm + 1)), n_perm=n_perm)
