"""The placement ("flow") model in numpy: gold fit by EM, per-token likelihood, and the
held-out class-language-model score used for every fitted choice (decay rate, word-order
template, unit).  Same formula as scripts11/kernel_rs/src/model.rs.

  p(z_i = k | history) = mu * Pos[bin_i, k] + (1 - mu) * sum_d lambda_d * A[s_{i-d}, k]
  lambda_d ~ rho^(d-1), d = 1..D;  D = last lag whose un-normalised weight is >= CUTOFF
"""
import math
import numpy as np
from .slots import K, FUNCTION

CUTOFF = 0.1   # VADUGWI's proximity cut-off
D_CAP = 22     # = cut-off for rho = 0.90
BOS = K
UNK = K + 1


def dmax_for(rho):
    if rho <= 0:
        return 1
    return int(min(D_CAP, math.floor(math.log(CUTOFF) / math.log(rho)) + 1))


def lam_for(rho, D=None):
    D = D or dmax_for(rho)
    lam = np.array([rho ** d if rho > 0 else float(d == 0) for d in range(D)])
    return lam / lam.sum()


def history(z, ustart, D):
    """S[d-1, i] = slot of the token d places back, BOS if before the unit start."""
    n = len(z)
    idx = np.arange(n)
    S = np.full((D, n), BOS, dtype=np.int64)
    for d in range(1, D + 1):
        ok = idx - d >= ustart
        S[d - 1, ok] = z[idx[ok] - d]
    return S


def token_prob(z, S, bins, theta, lam):
    A, Pos, mu = theta["A"], theta["Pos"], theta["mu"]
    acc = np.zeros(len(z))
    for d in range(S.shape[0]):
        acc += lam[d] * A[S[d], z]
    return mu * Pos[bins, z] + (1 - mu) * acc


def gold_slots_for_structure(slot):
    """MISC tokens (INTJ/X/SYM) count as FUNCTION when a structure is estimated."""
    z = slot.astype(np.int64).copy()
    z[z < 0] = FUNCTION
    return z


def fit_gold(z, ustart, bins, rho, nbins, iters=40, prior=0.5):
    """Maximum-a-posteriori EM for (A, Pos, mu) on a GOLD slot sequence."""
    D = dmax_for(rho)
    lam = lam_for(rho, D)
    S = history(z, ustart, D)
    rng = np.random.default_rng(0)
    A = rng.dirichlet(np.ones(K) * 5, size=K + 1)
    Pos = rng.dirichlet(np.ones(K) * 5, size=nbins)
    mu = 0.3
    for _ in range(iters):
        r0 = mu * Pos[bins, z]
        rd = np.stack([(1 - mu) * lam[d] * A[S[d], z] for d in range(D)])
        tot = r0 + rd.sum(0)
        r0, rd = r0 / tot, rd / tot
        ca = np.full(((K + 1) * K,), prior)
        for d in range(D):
            ca += np.bincount(S[d] * K + z, weights=rd[d], minlength=(K + 1) * K)
        A = ca.reshape(K + 1, K)
        A /= A.sum(1, keepdims=True)
        cp = np.full(nbins * K, prior) + np.bincount(bins * K + z, weights=r0, minlength=nbins * K)
        Pos = cp.reshape(nbins, K)
        Pos /= Pos.sum(1, keepdims=True)
        mu = float(np.clip(r0.mean(), 1e-4, 1 - 1e-4))
    return {"A": A, "Pos": Pos, "mu": mu, "rho": rho}


def gold_bits(z, ustart, bins, theta):
    """Bits per token of a gold slot sequence under a structure."""
    lam = lam_for(theta["rho"])
    p = token_prob(z, history(z, ustart, len(lam)), bins, theta, lam)
    return float(-np.log2(p).mean())


def heldout_bits(train_w, train_z, test_w, test_ustart, test_bins, theta, V, beta):
    """Class-language-model score of held-out text.  Types seen in training carry their
    trained slot; unseen types are UNK in the history (a slot-share-weighted mixture row)
    and are not scored.  Returns bits/token for the model and for a unigram reference on
    the same tokens; `gain` = unigram - model (how much the placement structure predicts).
    """
    cnt = np.zeros((K, V))
    np.add.at(cnt, (train_z, train_w), 1)
    type_slot = np.where(cnt.sum(0) > 0, cnt.argmax(0), -1)
    share = cnt.sum(1) / cnt.sum()
    A = np.vstack([theta["A"], share @ theta["A"][:K]])
    th = {"A": A, "Pos": theta["Pos"], "mu": theta["mu"]}
    z = type_slot[test_w]
    known = z >= 0
    zh = np.where(known, z, UNK)
    lam = lam_for(theta["rho"])
    S = history(zh, test_ustart, len(lam))
    zk = np.where(known, z, 0)
    p_struct = token_prob(zk, S, test_bins, th, lam)
    tot = cnt.sum(1)
    p_emit = (cnt[zk, test_w] + beta) / (tot[zk] + V * beta)
    uni = (cnt.sum(0)[test_w] + beta) / (cnt.sum() + V * beta)
    model = -np.log2(p_struct[known] * p_emit[known]).mean()
    ref = -np.log2(uni[known]).mean()
    return {"model_bits": float(model), "unigram_bits": float(ref), "gain_bits": float(ref - model),
            "scored_share": float(known.mean())}
