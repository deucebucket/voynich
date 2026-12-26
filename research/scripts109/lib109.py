#!/usr/bin/env python3
"""Round 109 shared library: per-unit key relabelling search (prereg scripts109/PREREG109_PER_UNIT_KEYS.md).

Representation: a unit (set of tokens) -> glyph-transition count matrix over a label set
  [g_0 .. g_{K-1}, OTHER, #]  where # is the word boundary (# -> first glyph, last glyph -> #).
A relabelling pi (int array, length K+2, OTHER and # fixed) renames unit B's labels into A's space:
  C_B'[pi[i], pi[j]] = C_B[i, j].

Role score S(A, B') = sum_g w_g D_g, with for every real glyph g
  D_g = JSD(right-neighbour profile) + JSD(left-neighbour profile) + LAM * min(|ln f_A(g) - ln f_B'(g)|, 2)
  w_g = (f_A(g) + f_B'(g)) / 2
Profiles are rows / columns of the transition matrix (add-ALPHA smoothed), so a glyph is compared by its
ROLE (what precedes it, what follows it, where it sits in the word), not by the words it occurs in.
Gain G = S(identity) - S(best pi found).  Lower S is better.

Search: starts = identity, frequency-rank alignment, and Hungarian refinement of each; then best-improvement
transposition hill-climb.  Restricted search (k swaps) is a cap on the number of transpositions.

Mixture (H3K): classification-EM over K permutations of one base transition model (pages as units).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"   # 2 worker processes x 1 thread = 2 CPU threads
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, json, time, random, pathlib, collections
import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
RES = BASE / "results109"
RES.mkdir(exist_ok=True)
for sub in ("scripts10", "scripts42", "scripts37", "scripts91", "scripts104", "scripts106"):
    p = str(BASE / sub)
    if p not in sys.path:
        sys.path.append(p)

ALPHA = 0.5       # profile smoothing
LAM = 0.25        # frequency term weight
K_MAX = 36        # real labels per comparison
MIN_LABEL = 10    # a label enters the set if it has >= MIN_LABEL tokens in A or in B
MAX_ITERS = 60    # transposition steps
HUNG_ROUNDS = 4


# ------------------------------------------------------------------ logging / io
class Log:
    def __init__(self, name):
        self.f = open(RES / name, "a")

    def __call__(self, *a):
        s = time.strftime("%Y-%m-%d %H:%M:%S") + " " + " ".join(str(x) for x in a)
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else round(float(o), 6)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    return o


def jdump(obj, name):
    tmp = RES / (name + ".tmp")
    with open(tmp, "w") as f:
        json.dump(clean(obj), f, indent=1, ensure_ascii=False)
    os.replace(tmp, RES / name)


# ------------------------------------------------------------------ counts
def label_set(groups_of_units, kmax=K_MAX, minc=MIN_LABEL):
    """groups_of_units: list of lists of unit-lists (one list of words per group).  Labels with >= minc in
    any group, ranked by max relative frequency over groups, capped at kmax."""
    cs = [collections.Counter(g for w in grp for g in w) for grp in groups_of_units]
    tots = [max(1, sum(c.values())) for c in cs]
    cand = set()
    for c in cs:
        cand |= {g for g, n in c.items() if n >= minc}
    score = {g: max(c[g] / t for c, t in zip(cs, tots)) for g in cand}
    return sorted(cand, key=lambda g: (-score[g], g))[:kmax]


def tmatrix(words, labels):
    """Transition counts (K+2)x(K+2): index K = OTHER, K+1 = #."""
    K = len(labels)
    ix = {g: i for i, g in enumerate(labels)}
    M = np.zeros((K + 2, K + 2))
    B = K + 1
    for w in words:
        prev = B
        for g in w:
            j = ix.get(g, K)
            M[prev, j] += 1
            prev = j
        M[prev, B] += 1
    return M


def permute(M, pi):
    """Rename labels: out[pi[i], pi[j]] = M[i, j]."""
    inv = np.empty_like(pi)
    inv[pi] = np.arange(len(pi))
    return M[np.ix_(inv, inv)]


# ------------------------------------------------------------------ role score
def _jsd_rows(P, Q):
    """Row-wise JSD (nats) between row-stochastic P and Q (same shape, ... x n)."""
    Mx = 0.5 * (P + Q)
    return 0.5 * (np.sum(P * np.log(P / Mx), -1) + np.sum(Q * np.log(Q / Mx), -1))


def _profiles(M, K):
    """Right / left profiles for real labels (K x (K+2)) and relative frequency (K,)."""
    R = M[..., :K, :] + ALPHA
    R = R / R.sum(-1, keepdims=True)
    Cm = np.swapaxes(M, -1, -2)[..., :K, :] + ALPHA
    Cm = Cm / Cm.sum(-1, keepdims=True)
    rs = M[..., :K, :].sum(-1)
    tot = M[..., :, :].sum((-1, -2))[..., None] if M.ndim == 3 else M.sum()
    f = (rs + 1.0) / (tot + K)
    return R, Cm, f


def role_score(MA, MB, K):
    """S(A, B) for one or a stack of B matrices (MB: (n, K+2, K+2) or (K+2, K+2))."""
    RA, CA, fA = _profiles(MA, K)
    RB, CB, fB = _profiles(MB, K)
    D = _jsd_rows(RA, RB) + _jsd_rows(CA, CB) + LAM * np.minimum(np.abs(np.log(fA) - np.log(fB)), 2.0)
    w = 0.5 * (fA / fA.sum(-1, keepdims=True) + fB / fB.sum(-1, keepdims=True))
    return np.sum(w * D, -1)


def _swap_stack(M, pairs):
    """Stack of matrices with labels i<->j swapped for each (i, j) in pairs."""
    n = len(M)
    out = np.repeat(M[None], len(pairs), 0)
    a = np.arange(len(pairs))
    I, J = pairs[:, 0], pairs[:, 1]
    ri, rj = out[a, I, :].copy(), out[a, J, :].copy()
    out[a, I, :], out[a, J, :] = rj, ri
    ci, cj = out[a, :, I].copy(), out[a, :, J].copy()
    out[a, :, I], out[a, :, J] = cj, ci
    return out


_PAIRS = {}


def _pairs(K):
    if K not in _PAIRS:
        _PAIRS[K] = np.array([(i, j) for i in range(K) for j in range(i + 1, K)], dtype=int)
    return _PAIRS[K]


def hill_climb(MA, MB, K, pi, max_swaps=None):
    """Best-improvement transpositions on pi (B -> A labels).  max_swaps caps the number of transpositions
    *away from identity* is not tracked here; the cap is on steps taken."""
    pairs = _pairs(K)
    cur = permute(MB, pi)
    s = float(role_score(MA, cur, K))
    steps = 0
    lim = MAX_ITERS if max_swaps is None else max_swaps
    while steps < lim:
        stack = _swap_stack(cur, pairs)
        sc = role_score(MA, stack, K)
        b = int(np.argmin(sc))
        if sc[b] >= s - 1e-12:
            break
        i, j = pairs[b]
        # renamed label i <-> j: update pi (labels of B that currently map to i now map to j and v.v.)
        a_i, a_j = np.where(pi == i)[0][0], np.where(pi == j)[0][0]
        pi = pi.copy()
        pi[a_i], pi[a_j] = j, i
        cur = stack[b]
        s = float(sc[b])
        steps += 1
    return pi, s


def _cost_matrix(MA, MBp, K):
    """cost[a, b] = role distance of A-glyph a vs renamed-B glyph b (neighbour labels under current names)."""
    RA, CA, fA = _profiles(MA, K)
    RB, CB, fB = _profiles(MBp, K)
    D = (_jsd_rows(RA[:, None, :], RB[None, :, :]) + _jsd_rows(CA[:, None, :], CB[None, :, :])
         + LAM * np.minimum(np.abs(np.log(fA)[:, None] - np.log(fB)[None, :]), 2.0))
    return D


def hungarian_refine(MA, MB, K, pi):
    for _ in range(HUNG_ROUNDS):
        cur = permute(MB, pi)
        D = _cost_matrix(MA, cur, K)
        r, c = linear_sum_assignment(D)       # A-glyph r[k] <- renamed-B label c[k]
        new = pi.copy()
        # renamed label c[k] becomes r[k]
        relabel = np.arange(K + 2)
        relabel[c] = r
        new = relabel[pi]
        if np.array_equal(new, pi):
            break
        pi = new
    return pi


def identity(K):
    return np.arange(K + 2)


def rank_start(MA, MB, K):
    fa = MA[:K].sum(1)
    fb = MB[:K].sum(1)
    oa = np.argsort(-fa, kind="stable")
    ob = np.argsort(-fb, kind="stable")
    pi = identity(K)
    pi[ob] = oa
    return pi


def search(MA, MB, K, max_swaps=None):
    """Best relabelling of B onto A.  Returns dict(gain, s_id, s_best, pi)."""
    I = identity(K)
    s_id = float(role_score(MA, MB, K))
    best = (s_id, I)
    if max_swaps is not None:
        pi, s = hill_climb(MA, MB, K, I, max_swaps)
        best = min(best, (s, pi), key=lambda x: x[0])
    else:
        starts = [I, rank_start(MA, MB, K)]
        starts += [hungarian_refine(MA, MB, K, st) for st in starts]
        for st in starts:
            pi, s = hill_climb(MA, MB, K, st)
            if s < best[0]:
                best = (s, pi)
    return {"gain": s_id - best[0], "s_id": s_id, "s_best": best[0], "pi": best[1]}


def moved(pi, K):
    return [i for i in range(K) if pi[i] != i]


# ------------------------------------------------------------------ pair + null
def words_of(toks, idx):
    return [toks[i]["u"] for i in idx]


def pages_of(toks, idx):
    P = collections.OrderedDict()
    for i in idx:
        P.setdefault(toks[i]["pg"], []).append(i)
    return list(P.values())


def matched_split(page_lists, sizes, rng):
    """Randomly deal pages into len(sizes) groups whose token totals approach sizes (greedy on deficit)."""
    order = list(range(len(page_lists)))
    rng.shuffle(order)
    groups = [[] for _ in sizes]
    tot = [0] * len(sizes)
    for k in order:
        d = [(sizes[g] - tot[g]) / sizes[g] for g in range(len(sizes))]
        g = int(np.argmax(d))
        groups[g].extend(page_lists[k])
        tot[g] += len(page_lists[k])
    return groups


def pair_test(toks, ia, ib, n_null, seed, max_swaps=None):
    """Observed gain for unit A vs B and pooled-page same-key split null."""
    wa, wb = words_of(toks, ia), words_of(toks, ib)
    labels = label_set([wa, wb])
    K = len(labels)
    MA, MB = tmatrix(wa, labels), tmatrix(wb, labels)
    obs = search(MA, MB, K, max_swaps)
    pl = pages_of(toks, list(ia) + list(ib))
    rng = random.Random(seed)
    null = []
    for s in range(n_null):
        if len(pl) >= 4:
            ga, gb = matched_split(pl, [len(ia), len(ib)], rng)
        else:   # too few pages: split by line
            lines = collections.OrderedDict()
            for i in list(ia) + list(ib):
                lines.setdefault(toks[i]["ln"], []).append(i)
            ga, gb = matched_split(list(lines.values()), [len(ia), len(ib)], rng)
        if not ga or not gb:
            continue
        r = search(tmatrix(words_of(toks, ga), labels), tmatrix(words_of(toks, gb), labels), K, max_swaps)
        null.append(r["gain"])
    return {"labels": labels, "K": K, "gain": obs["gain"], "s_id": obs["s_id"], "pi": obs["pi"].tolist(),
            "moved": [labels[i] + "->" + labels[obs["pi"][i]] for i in moved(obs["pi"], K)],
            "null": null}


def summ(obs, null):
    null = np.asarray(null, float)
    m, sd = float(null.mean()), float(null.std(ddof=1)) if len(null) > 1 else float("nan")
    z = (obs - m) / sd if sd > 0 else float("nan")
    return {"obs": obs, "mean": m, "sd": sd, "z": z, "ratio": obs / m if m > 0 else float("nan"),
            "p_emp": (1 + int(np.sum(null >= obs))) / (1 + len(null)), "n": len(null)}


def holm(ps, alpha=0.05):
    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for r, k in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[k]))
        adj[k] = run
    return adj.tolist(), [a < alpha for a in adj]


# ------------------------------------------------------------------ transitivity
def compose(p_ab, p_bc):
    """C -> B -> A."""
    return np.asarray(p_ab)[np.asarray(p_bc)]


def transitivity(p_ab, p_bc, p_ac, K, weights):
    """Weighted agreement of pi_AC with pi_AB o pi_BC over C-labels moved by either."""
    comp = compose(p_ab, p_bc)
    p_ac = np.asarray(p_ac)
    idx = [i for i in range(K) if comp[i] != i or p_ac[i] != i]
    if not idx:
        return float("nan"), 0
    w = np.asarray([weights[i] for i in idx], float) + 1e-9
    agree = np.asarray([comp[i] == p_ac[i] for i in idx], float)
    return float(np.sum(w * agree) / np.sum(w)), len(idx)


def triple_maps(toks, ia, ib, ic, labels):
    K = len(labels)
    M = [tmatrix(words_of(toks, x), labels) for x in (ia, ib, ic)]
    ab = search(M[0], M[1], K)["pi"]
    bc = search(M[1], M[2], K)["pi"]
    ac = search(M[0], M[2], K)["pi"]
    wts = M[2][:K].sum(1)
    return transitivity(ab, bc, ac, K, wts)


# ------------------------------------------------------------------ cross-validated gain (primary statistic)
def line_folds(toks, idx):
    """Two folds of a unit by alternating its lines (written order)."""
    lines = collections.OrderedDict()
    for i in idx:
        lines.setdefault(toks[i]["ln"], []).append(i)
    f = ([], [])
    for k, ix in enumerate(lines.values()):
        f[k % 2].extend(ix)
    return f


def cv_gain(toks, ia, ib, labels, max_swaps=None):
    """Fit pi on fold 1 of A and B, score the gain of that pi on fold 2 (and vice versa); mean of the two.
    Also returns the full-data map (fit on all of A and B) for reporting / transitivity."""
    K = len(labels)
    fa, fb = line_folds(toks, ia), line_folds(toks, ib)
    M = {(u, k): tmatrix(words_of(toks, f[k]), labels) for u, f in (("a", fa), ("b", fb)) for k in (0, 1)}
    g = []
    for k in (0, 1):
        r = search(M[("a", k)], M[("b", k)], K, max_swaps)
        MA2, MB2 = M[("a", 1 - k)], M[("b", 1 - k)]
        g.append(float(role_score(MA2, MB2, K)) - float(role_score(MA2, permute(MB2, r["pi"]), K)))
    return float(np.mean(g))


def half_split(toks, idx, rng):
    pl = pages_of(toks, idx)
    if len(pl) < 4:
        lines = collections.OrderedDict()
        for i in idx:
            lines.setdefault(toks[i]["ln"], []).append(i)
        pl = list(lines.values())
    n = len(idx)
    return matched_split(pl, [n / 2, n / 2], rng)


def pair_cv_test(toks, ia, ib, n_null, seed, max_swaps=None, labels=None):
    """Primary pair test: CV gain of A vs B against same-unit split baselines (A' vs A'', B' vs B'')."""
    wa, wb = words_of(toks, ia), words_of(toks, ib)
    labels = labels or label_set([wa, wb])
    K = len(labels)
    full = search(tmatrix(wa, labels), tmatrix(wb, labels), K, max_swaps)
    obs = cv_gain(toks, ia, ib, labels, max_swaps)
    rng = random.Random(seed)
    null = []
    for s in range(n_null):          # seed s splits A (even s) or B (odd s) into two same-key halves
        u = ia if s % 2 == 0 else ib
        h1, h2 = half_split(toks, u, rng)
        if len(h1) >= 20 and len(h2) >= 20:
            null.append(cv_gain(toks, h1, h2, labels, max_swaps))
    return {"labels": labels, "K": K, "gain_cv": obs, "gain_full": full["gain"], "pi": full["pi"].tolist(),
            "moved": [labels[i] + "->" + labels[full["pi"][i]] for i in moved(full["pi"], K)], "null": null}


# ------------------------------------------------------------------ H3K: mixture of K key-variants
MIX_ITERS = 12
MIX_INITS = 6
MAX_K = 6


def logP(A):
    """Smoothed conditional log transition probabilities from base-space counts A."""
    P = A + ALPHA
    return np.log(P / P.sum(1, keepdims=True))


def ll_climb(A, LP, K, pi, max_steps=MAX_ITERS):
    """Maximise sum(permute(A, pi) * LP) by best-improvement transpositions (labels < K only)."""
    pairs = _pairs(K)
    cur = permute(A, pi)
    s = float(np.sum(cur * LP))
    for _ in range(max_steps):
        stack = _swap_stack(cur, pairs)
        sc = np.einsum("nij,ij->n", stack, LP)
        b = int(np.argmax(sc))
        if sc[b] <= s + 1e-9:
            break
        i, j = pairs[b]
        a_i, a_j = np.where(pi == i)[0][0], np.where(pi == j)[0][0]
        pi = pi.copy()
        pi[a_i], pi[a_j] = j, i
        cur = stack[b]
        s = float(sc[b])
    return pi, s


def _kmedoids(D, K, rng, iters=20):
    n = len(D)
    med = list(rng.choice(n, K, replace=False))
    for _ in range(iters):
        z = np.argmin(D[:, med], 1)
        new = []
        for k in range(K):
            m = np.where(z == k)[0]
            if len(m) == 0:
                new.append(med[k])
                continue
            new.append(int(m[np.argmin(D[np.ix_(m, m)].sum(1))]))
        if new == med:
            break
        med = new
    return np.argmin(D[:, med], 1)


def unit_maps(Ms, K):
    """Each unit's best relabelling onto the pooled model (identity start)."""
    LP = logP(np.sum(Ms, 0))
    return [ll_climb(M, LP, K, identity(K))[0] for M in Ms]


def map_distance(maps, K):
    n = len(maps)
    A = np.array([m[:K] for m in maps])
    return (A[:, None, :] != A[None, :, :]).mean(-1)


def cem(Ms, K, ncomp, z0, iters=MIX_ITERS):
    """Classification EM.  Component 0 keeps the identity; others carry a permutation.  Returns z, pis, base."""
    n = len(Ms)
    z = np.array(z0)
    pis = [identity(K) for _ in range(ncomp)]
    for it in range(iters):
        # base model in component-0 space
        A = np.zeros_like(Ms[0])
        for u in range(n):
            A += permute(Ms[u], pis[z[u]])
        LP = logP(A)
        for k in range(1, ncomp):
            mem = np.where(z == k)[0]
            if len(mem) == 0:
                continue
            Ak = np.sum([Ms[u] for u in mem], 0)
            rest = A - permute(Ak, pis[k])            # target = all other components (leave-component-out)
            LPk = logP(rest) if rest.sum() > 0 else LP
            best_k = None
            for st in (pis[k], identity(K)):
                pk, sk = ll_climb(Ak, LPk, K, st)
                if best_k is None or sk > best_k[1]:
                    best_k = (pk, sk)
            pis[k] = best_k[0]
        A = np.zeros_like(Ms[0])
        for u in range(n):
            A += permute(Ms[u], pis[z[u]])
        LP = logP(A)
        LL = np.array([[float(np.sum(permute(Ms[u], pis[k]) * LP)) for k in range(ncomp)] for u in range(n)])
        nz = np.argmax(LL, 1)
        # keep component 0 as the largest-mass anchor: relabel if empty
        if np.array_equal(nz, z):
            break
        z = nz
    A = np.zeros_like(Ms[0])
    for u in range(n):
        A += permute(Ms[u], pis[z[u]])
    return z, pis, logP(A)


N_REF = 12


def ref_gain_features(Ms, K, n_ref=N_REF):
    """Each unit's identity role score S(ref, unit) against the n_ref largest units (standardised per
    reference).  Units sharing a key have similar profiles (low against same-key references)."""
    size = np.array([M.sum() for M in Ms])
    refs = list(np.argsort(-size)[:n_ref])
    F = np.zeros((len(Ms), len(refs)))
    for j, r in enumerate(refs):
        for u in range(len(Ms)):
            F[u, j] = 0.0 if u == r else float(role_score(Ms[r], Ms[u], K))
    F = (F - F.mean(0)) / (F.std(0) + 1e-9)
    return F


def mix_heldout(M_tr, M_te, K, maps, kmax=MAX_K, seed=0):
    """Fit K = 1..kmax on training folds; held-out log-lik per token on test folds.
    Inits for K components: k-medoids on unit maps to the pooled model, and k-medoids on unit maps to the
    base model of the best (K-1)-component fit (MIX_INITS random starts each); best training likelihood wins."""
    rng = np.random.default_rng(seed)
    ntok = float(sum(M.sum() for M in M_te))
    out = {}
    D_pool = map_distance(maps, K)
    F = ref_gain_features(M_tr, K)
    D_ref = np.sqrt(((F[:, None, :] - F[None, :, :]) ** 2).sum(-1))
    prevLP = None
    for nc in range(1, kmax + 1):
        best = None
        if nc == 1:
            inits = [np.zeros(len(M_tr), int)]
        else:
            Ds = [D_pool, D_ref]
            if prevLP is not None:
                m2 = [ll_climb(M, prevLP, K, identity(K))[0] for M in M_tr]
                Ds.append(map_distance(m2, K))
            inits = [_kmedoids(D, nc, rng) for D in Ds for _ in range(MIX_INITS)]
            # split inits: each component of the best (nc-1) fit split in two by 2-medoids on D_ref
            for c in range(nc - 1):
                mem = np.where(prevZ == c)[0]
                if len(mem) < 4:
                    continue
                sub = _kmedoids(D_ref[np.ix_(mem, mem)], 2, rng)
                z0 = prevZ.copy()
                z0[mem[sub == 1]] = nc - 1
                inits.append(z0)
        for z0 in inits:
            z, pis, LP = cem(M_tr, K, nc, z0)
            tr = sum(float(np.sum(permute(M_tr[u], pis[z[u]]) * LP)) for u in range(len(M_tr)))
            if best is None or tr > best[0]:
                best = (tr, z, pis, LP)
        _, z, pis, LP = best
        prevLP = LP
        prevZ = np.array(z)
        te = sum(float(np.sum(permute(M_te[u], pis[z[u]]) * LP)) for u in range(len(M_te)))
        out[nc] = {"heldout_ll_per_tok": te / ntok, "train_ll": best[0], "z": z.tolist(),
                   "moved": [[int(k), int(i), int(p[i])] for k, p in enumerate(pis) for i in range(K) if p[i] != i]}
    return out


def unit_fold_mats(toks, units, labels):
    """units: list of index lists.  Two line folds per unit -> (M fold0 list, M fold1 list)."""
    F0, F1 = [], []
    for idx in units:
        f = line_folds(toks, idx)
        F0.append(tmatrix(words_of(toks, f[0]), labels))
        F1.append(tmatrix(words_of(toks, f[1]), labels))
    return F0, F1


def mix_curve(toks, units, labels, seed=0, kmax=MAX_K):
    """2-fold held-out curve: fit on fold a, test on fold b, both ways; returns per-K mean held-out ll/token
    and the assignments from the full-data fit (fold0+fold1 counts) for the cross-tabs."""
    K = len(labels)
    F0, F1 = unit_fold_mats(toks, units, labels)
    curves = []
    for tr, te in ((F0, F1), (F1, F0)):
        maps = unit_maps(tr, K)
        curves.append(mix_heldout(tr, te, K, maps, kmax, seed))
    hll = {nc: float(np.mean([c[nc]["heldout_ll_per_tok"] for c in curves])) for nc in range(1, kmax + 1)}
    return hll, curves
