"""Round 15b glue.  Imports the scripts15/world package (not reimplemented) and changes only
what the pre-registration (results15b/criteria.json) changes:

  * Voynich = lib10.load_corpus('voynich_running', version='10b') cut to its first 34,873 tokens
  * the control split 'evenA'/'evenB' for Voynich follows the block rule of criteria.json
    (languages already use that rule in world.layout.tokens_for)
  * one extra corpus, kaqchikel_annals, read from results15b/corpora/ (10,000-token tier only)
  * F8 gets weight 0 (W8)
  * results go to results15b/, never results15/
"""
import json
import os
import pathlib
import sys

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts15"))
from world import layout as WL  # noqa: E402
from world import rank as K  # noqa: E402
from world import features as F  # noqa: E402
from world.build import load_manifest  # noqa: E402
from world.criteria import FAMILIES, FEATURES, SIZES  # noqa: E402
from world.paths import L, VOY  # noqa: E402

R15B = BASE / "results15b"
R15B.mkdir(exist_ok=True)
K.RESULTS = R15B                      # rank.load_stage reads battery_<stage>.jsonl from here
N_WORKERS = 4
F8 = "F8 hapax by line position (vs within-page shuffle)"
W8 = K.family_weights(F8)
NEW = "kaqchikel_annals"
FULL_N = SIZES["full"]
HALF_N = SIZES["half"]
BLOCK = 1000
NBLOCKS = 20


def voynich10b():
    return WL.L.load_corpus(VOY, version="10b")[:FULL_N]


_V = {}


def _voynich():
    if "v" not in _V:
        _V["v"] = voynich10b()
    return _V["v"]


def voynich_blocks(kind):
    """Block-interleaved A/B samples of Voynich (criteria.json control_split)."""
    v = _voynich()
    n = len(v)
    step = n // NBLOCKS
    pages = L.groups(v, "pg")                     # index lists, manuscript order
    starts = [p[0] for p in pages]
    taken = [[], []]
    last_end = 0
    for i in range(NBLOCKS):
        k = next((j for j, s in enumerate(starts) if s >= max(i * step, last_end)), None)
        if k is None:
            raise ValueError("no page start for block %d" % i)
        idx = []
        while k < len(pages) and len(idx) < BLOCK:
            idx += pages[k]
            k += 1
        last_end = idx[-1] + 1
        taken[i % 2] += idx
    sel = taken[0] if kind == "evenA" else taken[1]
    return [v[i] for i in sel[:HALF_N]]


def voynich_tokens(kind):
    if kind == "full":
        return _voynich()
    if kind in ("evenA", "evenB"):
        return voynich_blocks(kind)
    return _orig_voynich_tokens(kind)           # mid1..3: seeded page sets (world.layout), on the 10b text


_orig_voynich_tokens = WL.voynich_tokens
WL.voynich = _voynich
WL.voynich_tokens = voynich_tokens

_orig_words = WL._words.__wrapped__


def _words(name):
    if name == NEW:
        return json.load(open(R15B / "corpora" / f"{NEW}.json", encoding="utf-8"))
    return _orig_words(name)


import functools  # noqa: E402

WL._words = functools.lru_cache(maxsize=4)(_words)
_orig_order = WL._order.__wrapped__
WL._order = functools.lru_cache(maxsize=None)(lambda: _orig_order() + [NEW])
tokens_for = WL.tokens_for
