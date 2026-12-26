"""Round 14r statistics on lib_r10 Frames.

once_pi     share of paragraph-first words whose word type occurs exactly once in the stratum.  This is round 14's
            `once` metric at position P_first (scripts14/positional/profile.py + positions.py): paragraphs whose
            first token is paragraph-initial and that have >= 5 words; type counts over the whole token list the
            statistic is given.  `test_equivalence` checks it against the original function on non-Voynich
            texts (never on the real Voynich text before the prereg is committed).
once_strip  the same share after the leading gallows letter of paragraph-first words is removed (p, pch, t, tch
            -> nothing, ch, nothing, ch; the fixed rule of the original N4 'strict' arm, written on word strings
            so it does not depend on the glyph carving) and the text is recounted.  EVA transcriptions only.
"""
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from lib_r10.frame import Frame  # noqa: E402

MIN_WORDS = 5  # scripts14/positional/positions.MIN_WORDS

_P_FIRST = {}
_STRIP = {}


def p_first_index(F):
    """Indices of P_first tokens: first token of a paragraph run that is paragraph-initial and has >= 5 words.
    Depends only on the (unpermuted) layout arrays, so it is cached on the identity of F.par."""
    key = id(F.par)
    hit = _P_FIRST.get(key)
    if hit is not None and hit[0] is F.par:
        return hit[1]
    par = F.par
    start = np.concatenate([[True], par[1:] != par[:-1]])
    first = np.flatnonzero(start)
    size = np.diff(np.concatenate([first, [F.n]]))
    ok = F.pi[first] & (size >= MIN_WORDS)
    idx = first[ok]
    _P_FIRST[key] = (par, idx)
    return idx


def once_pi(F):
    idx = p_first_index(F)
    if len(idx) == 0:
        return float("nan")
    cnt = F.counts()
    return float((cnt[F.wid[idx]] == 1).mean())


def strip_word(w):
    """Leading gallows letter removed; the bench `ch` of p-ch / t-ch is kept (original `dedecorate`)."""
    if w.startswith("pch") or w.startswith("tch"):
        return w[1:]
    if w.startswith("p") or w.startswith("t"):
        return w[1:] if len(w) > 1 else w
    return w


def _strip_map(F):
    key = id(F.vocab)
    hit = _STRIP.get(key)
    if hit is not None and hit[0] is F.vocab:
        return hit[1], hit[2]
    index = {w: i for i, w in enumerate(F.vocab)}
    ext = list(F.vocab)
    m = np.empty(len(F.vocab), dtype=np.int64)
    for i, w in enumerate(F.vocab):
        s = strip_word(w)
        j = index.get(s)
        if j is None:
            j = index[s] = len(ext)
            ext.append(s)
        m[i] = j
    _STRIP[key] = (F.vocab, m, len(ext))
    return m, len(ext)


def once_strip(F):
    idx = p_first_index(F)
    if len(idx) == 0:
        return float("nan")
    m, V = _strip_map(F)
    wid = F.wid.copy()
    wid[idx] = m[wid[idx]]
    cnt = np.bincount(wid, minlength=V)
    return float((cnt[wid[idx]] == 1).mean())


def stats(F):
    """One permutation serves both names."""
    return {"once_pi": once_pi(F), "once_strip": once_strip(F)}


def stats_pi_only(F):
    return {"once_pi": once_pi(F)}


def frame_of(tokens):
    return Frame.from_tokens(tokens)
