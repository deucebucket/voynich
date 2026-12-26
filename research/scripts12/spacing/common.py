"""Paths, lib10 import and seeded language samples laid on the Voynich skeleton."""
import json
import os
import pathlib
import random
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent.parent
SCRIPTS12 = BASE / "scripts12"
RESULTS12 = BASE / "results12"
RESULTS12.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

LANGS = L.LANGUAGE_CORPORA
VOY = "voynich_running"
N_WORKERS = 4          # controller cap: at most 4 worker processes in total
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
VOWELS = frozenset("aeiou")
_C = {}


def voynich():
    if "voy" not in _C:
        _C["voy"] = L.load_corpus(VOY)
    return [dict(t) for t in _C["voy"]]


def n_target():
    return len(voynich())


def skeleton(seed):
    if "skel" not in _C:
        _C["skel"] = L.skeleton_of(_C.get("voy") or voynich())
    return L.shuffled_skeleton(_C["skel"], 12000 + seed)


def flat_words(name):
    """Whole cleaned control text as a flat list of unit lists (natural order)."""
    if name not in _C:
        _C[name] = [list(w) for line in L.load_full_text(name) for w in line["w"]]
    return _C[name]


def sample_words(name, seed, max_words=None):
    """Seeded sample of a language: the full text rotated to a random start (circular),
    cut to max_words.  Thirty seeds give thirty different stretches of the same text."""
    flat = flat_words(name)
    start = random.Random(f"{name}:{seed}").randrange(len(flat))
    rot = flat[start:] + flat[:start]
    return rot if max_words is None else rot[:max_words]


def lay(words, seed):
    """First n_target words -> lib10 tokens on the (page-shuffled) Voynich skeleton."""
    recs = [{"w": "".join(u), "u": list(u)} for u in words[:n_target()]]
    return L.apply_skeleton(recs, skeleton(seed))


def save(name, obj):
    p = RESULTS12 / name
    with open(p, "w") as f:
        json.dump(obj, f, indent=1, default=float)
    return p


def load(name):
    with open(RESULTS12 / name) as f:
        return json.load(f)
