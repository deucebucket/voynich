"""Corpus + transform + size -> lib10 tokens on a Voynich page/line skeleton.

Sizes (criteria.SIZES): 'full' 34,873 tokens, 'mid' 20,000, 'halfA'/'halfB' the first and
the last 10,000 words of the corpus (positive control).  Language corpora are laid on the
voynich_running skeleton with its pages in a seeded order (as round 10 does); a shorter
size simply stops when the words run out.

Voynich keeps its own pages: 'full' is voynich_running; 'mid1..3' are three seeded random
sets of whole pages of about 20,000 tokens; 'halfA'/'halfB' are two disjoint seeded random
sets of whole pages of about 10,000 tokens each ('evenA'/'evenB' are the same two sets
for Voynich; for languages they are the interleaved post-hoc split, see tokens_for)."""
import functools
import random

from . import transforms as T
from .build import load_manifest, load_words
from .criteria import SIZES
from .paths import VOY, L


@functools.lru_cache(maxsize=None)
def voynich():
    return L.load_corpus(VOY)


@functools.lru_cache(maxsize=None)
def _skel():
    return L.skeleton_of(voynich())


@functools.lru_cache(maxsize=4)
def _words(name):
    return load_words(name)


@functools.lru_cache(maxsize=None)
def _order():
    return sorted(load_manifest())


def _pages_until(tokens, order, start, n):
    pages = L.groups(tokens, "pg")
    idx, k = [], start
    while k < len(order) and len(idx) < n:
        idx += pages[order[k]]
        k += 1
    return sorted(idx), k


def voynich_tokens(kind):
    v = voynich()
    if kind == "full":
        return v
    npg = len(L.groups(v, "pg"))
    if kind.startswith("mid"):
        order = list(range(npg))
        random.Random(f"voymid:{kind}").shuffle(order)
        idx, _ = _pages_until(v, order, 0, SIZES["mid"])
    else:
        order = list(range(npg))
        random.Random("voyhalf").shuffle(order)
        idx, k = _pages_until(v, order, 0, SIZES["half"])
        if kind in ("halfB", "evenB"):
            idx, _ = _pages_until(v, order, k, SIZES["half"])
    return [v[i] for i in idx]


def tokens_for(corpus, transform="none", kind="full"):
    if corpus == "voynich":
        return voynich_tokens(kind)
    words = _words(corpus)
    if kind == "halfA":
        words, n = words[:SIZES["half"]], SIZES["half"]
    elif kind == "halfB":
        words, n = words[-SIZES["half"]:], SIZES["half"]
    elif kind in ("evenA", "evenB"):
        # post-hoc diagnostic split: 20 blocks of 1,000 words spread evenly over the corpus,
        # alternately assigned to A and B (both samples then cover the same texts)
        n, step = SIZES["half"], len(words) // 20
        words = [w for i in range(kind == "evenB", 20, 2) for w in words[i * step:i * step + 1000]]
    else:
        n = SIZES["mid" if kind.startswith("mid") else "full"]
    if transform != "none":
        words = T.apply(transform, words[:max(n, 60000)])
    if len(words) < n:
        raise ValueError(f"{corpus}/{transform}/{kind}: {len(words)} words < {n}")
    recs = [{"w": "".join(u), "u": list(u)} for u in words[:n]]
    skel = L.shuffled_skeleton(_skel(), 15000 + _order().index(corpus))
    return L.apply_skeleton(recs, skel)
