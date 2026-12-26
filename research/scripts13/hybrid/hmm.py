"""#66 test 1b, code-switching: a sticky HMM over word positions.

State = regime ('language').  Each state emits a word through its own first-order glyph
Markov chain (the same emission model as markovmix), so unseen words are scored by
their spelling.  A chain runs through one page; it restarts (prior = start distribution)
at a page start and wherever a brk flag forbids using the adjacency.  The memoryless
comparison model is the same code with a restart at every word.
All pages are processed in one batch (padded), so one EM step is ~2*Tmax numpy calls.
"""
import numpy as np
from .common import L
from . import markovmix as M


class Layout:
    """Token -> (page row, column) layout plus type ids; independent of the word order
    only through `tid`, so shuffles just need a new Layout."""
    def __init__(self, tokens, enc=None, types=None):
        self.N = len(tokens)
        if types is None:
            types = sorted({tuple(t["u"]) for t in tokens})
        self.types = types
        ix = {t: i for i, t in enumerate(types)}
        self.tid = np.array([ix[tuple(t["u"])] for t in tokens])
        self.enc = enc or M.Encoder(types)
        self.X = self.enc.encode(types)
        pages = L.groups(tokens, "pg")
        self.page_of = np.zeros(self.N, int)
        self.P, self.T = len(pages), max(len(p) for p in pages)
        self.idx = np.full((self.P, self.T), -1)
        for r, p in enumerate(pages):
            self.idx[r, :len(p)] = p
            self.page_of[p] = r
        self.reset = np.array([t["brk"] for t in tokens], bool)
        for p in pages:
            self.reset[p[0]] = True


def _fb(lay, B, A, pi, rows=None, memoryless=False):
    """Scaled forward-backward on the pages `rows`.  B: (N, k) emission probabilities
    (row-scaled; the scale is added back by the caller).  Returns ll, gamma (N, k), xi (k, k)."""
    rows = np.arange(lay.P) if rows is None else rows
    idx = lay.idx[rows]
    Tm = int((idx >= 0).sum(1).max())
    idx = idx[:, :Tm]
    pad = idx < 0
    safe = np.where(pad, 0, idx)
    b = np.where(pad[:, :, None], 1.0, B[safe])
    rs = pad | lay.reset[safe] | memoryless
    P, k = len(rows), len(pi)
    alpha = np.zeros((P, Tm, k)); c = np.ones((P, Tm))
    prev = np.tile(pi, (P, 1))
    for t in range(Tm):
        prior = np.where(rs[:, t, None], pi, prev @ A)
        a = prior * b[:, t]
        c[:, t] = a.sum(1)
        prev = alpha[:, t] = a / c[:, t, None]
    beta = np.ones((P, Tm, k))
    xi = np.zeros((k, k))
    for t in range(Tm - 1, 0, -1):
        w = b[:, t] * beta[:, t] / c[:, t, None]
        live = ~rs[:, t]
        beta[:, t - 1] = np.where(live[:, None], w @ A.T, 1.0)
        xi += (alpha[live, t - 1].T @ w[live]) * A
    gamma = np.zeros((lay.N, k))
    g = alpha * beta
    gamma[idx[~pad]] = g[~pad]
    ll = float(np.log(c[~pad]).sum())
    return ll, gamma, xi, idx[~pad]


def _emis(lay, logT):
    lb = (lay.X @ logT.T)[lay.tid]
    sc = lb.max(1)
    return np.exp(lb - sc[:, None]), sc


def fit(lay, k, rows=None, memoryless=False, init=None, iters=40, seed=0, alpha=0.1, tol=1e-6):
    """EM.  init: a previous fit (its emissions/start distribution are the starting point).
    Returns dict(logT, A, pi, ll, gamma)."""
    rng = np.random.default_rng(seed)
    rows = np.arange(lay.P) if rows is None else rows
    use = np.isin(lay.page_of, rows)
    if init is not None:
        logT, pi = init["logT"], init["pi"]
        A = 0.5 * np.eye(k) + 0.5 * np.tile(pi, (k, 1))
    else:
        R = np.full((len(lay.types), k), 0.1 / k)
        R[np.arange(len(R)), rng.integers(0, k, len(R))] += 0.9
        logT = M._mstep(lay.X, R, lay.enc.S, alpha)
        pi = np.full(k, 1.0 / k); A = np.tile(pi, (k, 1))
    prev = -np.inf
    for it in range(iters):
        if memoryless:
            A = np.tile(pi, (k, 1))
        B, sc = _emis(lay, logT)
        ll, gamma, xi, tok = _fb(lay, B, A, pi, rows, memoryless)
        ll += float(sc[tok].sum())
        if k == 1 or (it > 5 and ll - prev < tol * abs(ll)):
            break
        prev = ll
        R = np.zeros((len(lay.types), k))
        np.add.at(R, lay.tid[use], gamma[use])
        logT = M._mstep(lay.X, R, lay.enc.S, alpha)
        if memoryless:
            pi = (gamma[use].sum(0) + 1) / (use.sum() + k)
        else:
            st = use & lay.reset
            pi = (gamma[st].sum(0) + 1) / (st.sum() + k)
            A = (xi + 0.5) / (xi + 0.5).sum(1, keepdims=True)
    return {"logT": logT, "A": A, "pi": pi, "ll": ll, "gamma": gamma, "k": k}


def score(lay, m, rows, memoryless=False):
    B, sc = _emis(lay, m["logT"])
    A = np.tile(m["pi"], (len(m["pi"]), 1)) if memoryless else m["A"]
    ll, gamma, _, tok = _fb(lay, B, A, m["pi"], rows, memoryless)
    return ll + float(sc[tok].sum()), gamma


def d_run(tokens, ks=(2,), folds=3, seed=0, full=False):
    """Held-out gain per token of the sticky HMM over the memoryless mixture (page folds).
    Returns {"ho_mix": {k}, "ho_hmm": {k}, "d_run": {k}, and with full=True the full-data
    HMM fit for every k under "fit"}."""
    lay = Layout(tokens)
    fold = np.random.default_rng(seed).permutation(lay.P) % folds
    out = {"ho_mix": {}, "ho_hmm": {}, "d_run": {}, "fit": {}, "lay": lay}
    for k in ks:
        tm = th = 0.0
        for f in range(folds):
            tr, te = np.where(fold != f)[0], np.where(fold == f)[0]
            mix = fit(lay, k, tr, memoryless=True, seed=seed + f)
            hm = fit(lay, k, tr, init=mix, seed=seed + f) if k > 1 else mix
            tm += score(lay, mix, te, True)[0]
            th += score(lay, hm, te, k == 1)[0]
        out["ho_mix"][k], out["ho_hmm"][k] = tm / lay.N, th / lay.N
        out["d_run"][k] = (th - tm) / lay.N
        if full:
            mix = fit(lay, k, memoryless=True, seed=seed + 50)
            out["fit"][k] = fit(lay, k, init=mix, seed=seed + 50) if k > 1 else mix
    return out


def runs_of(labels, lay):
    """Run lengths of constant label inside chains (a reset ends a run)."""
    cut = lay.reset.copy()
    cut[1:] |= labels[1:] != labels[:-1]
    starts = np.flatnonzero(cut)
    return np.diff(np.r_[starts, len(labels)])


def switches(labels, lay):
    """Token positions i where the label changes between i-1 and i inside a chain."""
    s = np.zeros(len(labels), bool)
    s[1:] = (labels[1:] != labels[:-1]) & ~lay.reset[1:]
    return np.flatnonzero(s)


def boundary_f1(pred, true, tol=1):
    """Greedy one-to-one matching of predicted to true switch points within +-tol."""
    pred, true = list(pred), list(true)
    used, hit, j = set(), 0, 0
    for p in pred:
        while j < len(true) and true[j] < p - tol:
            j += 1
        q = j
        while q < len(true) and true[q] <= p + tol:
            if q not in used:
                used.add(q); hit += 1
                break
            q += 1
    pr = hit / len(pred) if pred else 0.0
    rc = hit / len(true) if true else 0.0
    return {"precision": pr, "recall": rc, "f1": 2 * pr * rc / (pr + rc) if pr + rc else 0.0,
            "n_pred": len(pred), "n_true": len(true)}


def null_stat(tokens):
    """stat_fn for lib10.null_dist: d_run at k=2 plus stickiness of the full-data fit."""
    r = d_run(tokens, (2,), full=True)
    m = r["fit"][2]
    lab = m["gamma"].argmax(1)
    return {"d_run_k2": r["d_run"][2], "self_minus_stationary": float(np.mean(np.diag(m["A"]) - m["pi"])),
            "mean_run": float(runs_of(lab, r["lay"]).mean())}
