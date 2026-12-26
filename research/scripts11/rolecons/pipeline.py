"""Shared experiment steps (used by tuning, the ladder, the order fit and Voynich).

Regimes
  U      structure learned, global lexicon, type consistency inside context windows
         ("joint" Bayesian model; secondary because its sampler mixes poorly)
  P      structure clamped, NO lexicon: nothing links a word across context windows, the
         only evidence is the placement of each word inside its own window.  This is the
         user's paragraph puzzle.  The clamped structure is
           blind  learned without gold on separate documents (stage A below), or
           own    fitted on gold slots of separate documents of the same language, or
           a word-order template from other languages.
"""
import numpy as np
from . import blind, kernel, structure
from .slots import K

U_SWEEPS, U_BURN, U_T0 = 400, 300, 3.0
P_SWEEPS, P_BURN = 300, 150
REP_BUCKETS = [1, 2, 3, 5]  # group size 1, 2, 3-4, 5+


def learn_flow(c, us, b, rho, beta, seed, sweeps=U_SWEEPS, burn=U_BURN, theta=None):
    """Stage A: type-consistent fit on a whole text.  theta=None learns the structure
    without gold; a given theta is clamped (used for the order-template fit)."""
    g, ng = blind.groups(c, "corpus")
    return kernel.fit(c["w"], c["V"], us, b, g, ng, rho=rho, seed=seed, beta=beta, theta=theta,
                      sweeps=sweeps, burn=burn, anneal_t0=U_T0, init="group")


def puzzle(c, us, b, context, theta, seed, window=None, gprior_table=None, sweeps=P_SWEEPS, burn=P_BURN):
    """Regime P at one context size."""
    g, ng = blind.groups(c, context, window)
    gp = None
    if gprior_table is not None:
        gp = gprior_table[np.searchsorted(REP_BUCKETS, np.bincount(g, minlength=ng), side="right") - 1]
    return kernel.fit(c["w"], c["V"], us, b, g, ng, rho=theta["rho"], seed=seed, theta=theta, emit=False,
                      sweeps=sweeps, burn=burn, init="group", gprior=gp)


def joint(c, us, b, context, rho, beta, seed, window=None, sweeps=1500, burn=1100):
    """Regime U at one context size."""
    g, ng = blind.groups(c, context, window)
    return kernel.fit(c["w"], c["V"], us, b, g, ng, rho=rho, seed=seed, beta=beta,
                      sweeps=sweeps, burn=burn, anneal_t0=U_T0, init="type")


def repetition_table(c, z, context, window=None, smooth=1.0):
    """log[ P(slot | how often the type occurs in its window) / P(slot) ] estimated on a
    labelled text (gold slots, or stage-A slots).  Rows follow REP_BUCKETS."""
    g, ng = blind.groups(c, context, window)
    size = np.bincount(g, minlength=ng)
    first = np.zeros(ng, dtype=np.int64)
    first[g[::-1]] = np.arange(len(g))[::-1]
    gz = z[first]
    bucket = np.searchsorted(REP_BUCKETS, size, side="right") - 1
    tab = np.full((len(REP_BUCKETS), K), smooth)
    np.add.at(tab, (bucket, gz), 1)
    marg = tab.sum(0) / tab.sum()
    return np.log(tab / tab.sum(1, keepdims=True) / marg)


def split_docs(c, frac, seed):
    """Boolean mask of tokens in the held-out documents (whole documents)."""
    docs = np.unique(c["doc"])
    rng = np.random.default_rng(seed)
    held = rng.permutation(docs)[: max(1, int(round(frac * len(docs))))]
    return np.isin(c["doc"], held)


def sub(c, mask):
    out = dict(c)
    for f in ("w", "slot", "upos", "dep", "sent", "par", "doc"):
        out[f] = c[f][mask]
    return out


def heldout_gain(c, unit_ids, rho, beta, seed, theta=None, frac=0.2, split_seed=0):
    """Fit on (1-frac) of the documents, score the rest: bits/token gained over a unigram
    model by the fitted placement classes.  No gold labels are used."""
    held = split_docs(c, frac, split_seed)
    tr, te = sub(c, ~held), sub(c, held)
    us_tr, b_tr = blind.unit_arrays(unit_ids[~held])
    us_te, b_te = blind.unit_arrays(unit_ids[held])
    f = learn_flow(tr, us_tr, b_tr, rho, beta, seed, theta=theta)
    r = structure.heldout_bits(tr["w"], f["z"].astype(np.int64), te["w"], us_te, b_te, f["theta"], c["V"], beta)
    r["fit"] = f
    r["train"] = tr
    return r
