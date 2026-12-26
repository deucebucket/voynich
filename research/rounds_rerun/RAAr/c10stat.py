"""C10 / C10+ statistics of Proposal AA (lib107.battery lines for nwce_pp, wo_res1, wo_res2), two paths.

`c10_reference(run)` calls the lib107 / lib10 functions exactly as lib107.battery does (scripts107/lib107.py,
the nwce_pp and wo_res{1,2} lines): position classes from lib107.pos_class, constrained shuffles from
lib107.shuffle_groups (seeds 107400+s keyed (page, position class); 107450+s keyed (page, position class,
first glyph, last glyph)), lib10.next_word_cond_entropy(within="page"), lib10.word_mi(d, within="line",
top_k=50).  It reproduces Proposal AA's per-hand full-text values to the last bit
(results_aa/eval_aa_hands.json: Hand 1 wo_res1 0.019048481790925026, wo_res2 0.011069967705223255).

`C10Fast(run)` is the same computation with the per-text work (keys, sorted group order, pair masks) done
once and each shuffle applied to an integer word array.  The random stream is the same (one
random.Random(seed) shuffling index lists group by group in sorted(str(key)) order, as shuffle_groups
does) and word ids follow first occurrence in the shuffled text (lib10.word_ids), so the top-50 class
boundary breaks ties identically.  `check(run)` asserts the two paths agree to 1e-12; every script calls
it on its first text of each kind before using the fast path.
"""
import pathlib
import random
import sys

import numpy as np

BASE = pathlib.Path(__file__).resolve().parents[2]
for sub in ("scripts107", "scripts10"):
    p = str(BASE / sub)
    if p not in sys.path:
        sys.path.insert(0, p)
import lib10 as L  # noqa: E402
import lib107 as L7  # noqa: E402

N_INNER = 30
SEED_NWCE = 107400
SEED_WO = 107450
NAMES = ("nwce_pp", "wo_res1", "wo_res2")


def c10_reference(run):
    run = [L7.set_w(dict(t, u=list(t["u"]))) for t in run]
    out = {}
    cls = L7.pos_class(run)
    real = L.next_word_cond_entropy(run, within="page")
    nul = [L.next_word_cond_entropy(L7.shuffle_groups(run, lambda i, t: (t["pg"], cls[i]), SEED_NWCE + s),
                                    within="page") for s in range(N_INNER)]
    out["nwce_pp"] = float(real / np.mean(nul))
    key = lambda i, t: (t["pg"], cls[i], t["u"][0], t["u"][-1])  # noqa: E731
    sh = [L7.shuffle_groups(run, key, SEED_WO + s) for s in range(N_INNER)]
    for d in (1, 2):
        r0 = L.word_mi(run, d, within="line", top_k=50)
        out[f"wo_res{d}"] = float(r0 - np.mean([L.word_mi(x, d, within="line", top_k=50) for x in sh]))
    return out


def _H(c):
    c = np.asarray(c, dtype=np.float64)
    c = c[c > 0]
    n = c.sum()
    if n == 0:
        return 0.0
    p = c / n
    return float(-(p * np.log2(p)).sum())


def _first_occurrence_ids(g):
    """Ids by first occurrence (lib10.word_ids) for a global-id array g."""
    _, first = np.unique(g, return_index=True)
    order = np.argsort(first, kind="stable")
    uniq = g[np.sort(first)]
    remap = {}
    lut = np.empty(g.max() + 1, dtype=np.int64)
    lut[uniq] = np.arange(len(uniq))
    del order, remap
    return lut[g], len(uniq)


class C10Fast:
    def __init__(self, run):
        run = [L7.set_w(dict(t, u=list(t["u"]))) for t in run]
        self.run = run
        self.n = len(run)
        idx = {}
        self.g = np.array([idx.setdefault(t["w"], len(idx)) for t in run], dtype=np.int64)
        cls = L7.pos_class(run)
        self.groups_nw = self._groups(run, lambda i, t: (t["pg"], cls[i]))
        self.groups_wo = self._groups(run, lambda i, t: (t["pg"], cls[i], t["u"][0], t["u"][-1]))
        self.m_page1 = L.pair_mask(run, 1, "page")
        self.m_line = {d: L.pair_mask(run, d, "line") for d in (1, 2)}

    @staticmethod
    def _groups(run, keyfn):
        g = {}
        for i, t in enumerate(run):
            g.setdefault(keyfn(i, t), []).append(i)
        return [g[k] for k in sorted(g, key=str)]

    def _perm(self, groups, seed):
        rng = random.Random(seed)
        src = np.arange(self.n)
        for idx in groups:
            perm = idx[:]
            rng.shuffle(perm)
            src[idx] = perm
        return src

    def _nwce(self, g):
        w, v = _first_occurrence_ids(g)
        m = self.m_page1
        x, y = w[:-1][m], w[1:][m]
        if len(x) == 0:
            return 0.0
        return _H(np.unique(x * v + y, return_counts=True)[1]) - _H(np.unique(x, return_counts=True)[1])

    def _mi(self, g, d):
        w, v = _first_occurrence_ids(g)
        if 50 < v:
            counts = np.bincount(w, minlength=v)
            order = np.argsort(-counts, kind="stable")
            remap = np.full(v, 50, dtype=np.int64)
            remap[order[:50]] = np.arange(50)
            w, v = remap[w], 51
        m = self.m_line[d]
        x, y = w[:-d][m], w[d:][m]
        if len(x) == 0:
            return 0.0
        return (_H(np.unique(x, return_counts=True)[1]) + _H(np.unique(y, return_counts=True)[1])
                - _H(np.unique(x * v + y, return_counts=True)[1]))

    def stats(self, g=None):
        """C10 statistics of the text whose word at position i is global id g[i] (default: the text)."""
        g = self.g if g is None else g
        out = {}
        real = self._nwce(g)
        nul = [self._nwce(g[self._perm(self.groups_nw, SEED_NWCE + s)]) for s in range(N_INNER)]
        out["nwce_pp"] = float(real / np.mean(nul))
        sh = [g[self._perm(self.groups_wo, SEED_WO + s)] for s in range(N_INNER)]
        for d in (1, 2):
            out[f"wo_res{d}"] = float(self._mi(g, d) - np.mean([self._mi(x, d) for x in sh]))
        return out


def c10(run):
    return C10Fast(run).stats()


def check(run, tol=1e-12):
    a, b = c10_reference(run), c10(run)
    for k in NAMES:
        if not abs(a[k] - b[k]) <= tol:
            raise AssertionError(f"fast path differs on {k}: {a[k]!r} vs {b[k]!r}")
    return a
