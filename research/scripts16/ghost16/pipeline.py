"""Glue: cached page loading and one-call pair evaluation, shared by the stage scripts."""
import functools
import numpy as np
from . import config as C, pages, prep, register as R, ghost as G

_PAGES = None


def page_table():
    global _PAGES
    if _PAGES is None:
        _PAGES = {label: path for order, label, path in pages.inventory() if 3 <= order <= 206}
    return _PAGES


@functools.lru_cache(maxsize=24)
def host(label):
    P = prep.prep_page(label, page_table()[label])
    return P, R.host_signal(P)


@functools.lru_cache(maxsize=24)
def partner(label):
    Pf = R.flip(prep.prep_page(label, page_table()[label]))
    return Pf, R.partner_signal(Pf)


def eval_pair(Pa, sig_a, partner_label, want_w=False):
    """Register the mirrored partner onto host Pa and return page-level statistics."""
    Pbf, sig_b = partner(partner_label)
    M, info = R.register(Pa, Pbf, sig_a=sig_a, sig_b=sig_b)
    W = G.warped_partner(Pa, Pbf, M)
    st = G.pair_stats(Pa, W)
    st.update(psr=info["psr"], shift=info["shift"], M=info["M"])
    return (st, W) if want_w else st


def decoys_for(label, n=C.N_DECOYS):
    """Seeded wrong-leaf partners: simple pages at least 3 folios away from the host."""
    sp = pages.simple_pages()
    fol = sp[label][1] if label in sp else -99
    pool = [l for l, (_, f, _, _) in sp.items() if abs(f - fol) >= 3]
    rng = np.random.default_rng([C.SEED, sum(map(ord, label))])
    return [pool[i] for i in rng.choice(len(pool), n, replace=False)]


def z_against(value, null):
    null = np.asarray(null, float)
    return float((value - null.mean()) / (null.std(ddof=1) + 1e-9))
