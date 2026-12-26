"""Blinding and unit/context bookkeeping.  After `load`, a corpus is a dict of numpy
arrays; the model only ever receives `w` (opaque type ids) and the boundary arrays.

  w     opaque type id (ids are handed out in order of first appearance, so any
        one-to-one re-spelling of the word forms -- e.g. a glyph substitution cipher --
        gives the identical array; see `cipher_invariant`)
  slot  gold coarse slot (-1 = MISC, never scored)   upos / dep  secondary gold labels
  sent, par, doc   consecutive ids of the token's sentence / paragraph / document
"""
import gzip, json, random
import numpy as np
from .paths import CORPORA

NBINS = 5  # first, second, middle, penultimate, last
CONTEXTS = ["sent", "par", "doc", "corpus"]


def read_sents(name, split=None):
    with gzip.open(CORPORA / f"{name}.json.gz", "rt", encoding="utf-8") as f:
        sents = json.load(f)["sents"]
    return [s for s in sents if split is None or s["split"] == split]


def to_ids(seqs, vocab=None):
    vocab = {} if vocab is None else vocab
    out = [[vocab.setdefault(x, len(vocab)) for x in s] for s in seqs]
    return out, vocab


def from_sents(sents, vocab=None, label_vocabs=None):
    """Build the array form.  `vocab` may be shared between a train and a test part."""
    vocab = {} if vocab is None else vocab
    lv = label_vocabs if label_vocabs is not None else {"upos": {}, "dep": {}}
    w, slot, upos, dep, sent, par, doc = [], [], [], [], [], [], []
    last_par = last_doc = None
    pi = di = -1
    for si, s in enumerate(sents):
        if s["doc"] != last_doc:
            di += 1
        if (s["doc"], s["par"]) != last_par:
            pi += 1
        last_doc, last_par = s["doc"], (s["doc"], s["par"])
        for j, form in enumerate(s["w"]):
            w.append(vocab.setdefault(form, len(vocab)))
            slot.append(s["slot"][j])
            upos.append(lv["upos"].setdefault(s["upos"][j], len(lv["upos"])) if "upos" in s else 0)
            dep.append(lv["dep"].setdefault(s["dep"][j], len(lv["dep"])) if "dep" in s else 0)
            sent.append(si)
            par.append(pi)
            doc.append(di)
    a = lambda x: np.asarray(x, dtype=np.int32)
    return {"w": a(w), "slot": a(slot), "upos": a(upos), "dep": a(dep), "sent": a(sent), "par": a(par),
            "doc": a(doc), "V": len(vocab), "vocab": vocab, "label_vocabs": lv}


def load(name, split="eval", vocab=None):
    return from_sents(read_sents(name, split), vocab)


def cipher_invariant(sents, seed=1):
    """True if a random letter-substitution cipher on the spellings leaves `w` unchanged."""
    letters = sorted({ch for s in sents for f in s["w"] for ch in f})
    perm = letters[:]
    random.Random(seed).shuffle(perm)
    key = dict(zip(letters, perm))
    enc = [dict(s, w=["".join(key[ch] for ch in f) for f in s["w"]]) for s in sents]
    return bool(np.array_equal(from_sents(sents)["w"], from_sents(enc)["w"]))


def unit_arrays(unit_id):
    """ustart (index of the first token of each token's unit) and position bin."""
    n = len(unit_id)
    change = np.r_[True, unit_id[1:] != unit_id[:-1]]
    starts = np.flatnonzero(change)
    ustart = starts[np.cumsum(change) - 1]
    ends = np.r_[starts[1:], n][np.cumsum(change) - 1]
    p = np.arange(n) - ustart
    q = ends - 1 - np.arange(n)
    b = np.full(n, 2)
    b[p == 1] = 1
    b[q == 1] = 3
    b[q == 0] = 4
    b[p == 0] = 0
    return ustart.astype(np.int32), b.astype(np.int32)


def pseudo_lines(c, width):
    """Unit ids for 'lines' obtained by wrapping every paragraph at `width` words (a
    scribe filling lines, ignoring sentences)."""
    par = c["par"]
    start = np.r_[True, par[1:] != par[:-1]]
    first = np.flatnonzero(start)[np.cumsum(start) - 1]
    off = (np.arange(len(par)) - first) // width
    key = par.astype(np.int64) * 100000 + off
    return np.cumsum(np.r_[True, key[1:] != key[:-1]]).astype(np.int32) - 1


def units(c, unit="sent", width=None):
    uid = {"sent": c["sent"], "par": c["par"], "doc": c["doc"]}.get(unit)
    if unit == "pseudo":
        uid = pseudo_lines(c, width)
    return unit_arrays(uid)


def groups(c, context, window=None):
    """Group id per token: tokens of the same type inside the same context window."""
    if window is None:
        window = np.zeros(len(c["w"]), dtype=np.int64) if context == "corpus" else c[context].astype(np.int64)
    key = window.astype(np.int64) * (c["V"] + 1) + c["w"]
    _, g = np.unique(key, return_inverse=True)
    return g.astype(np.int32), int(g.max()) + 1


def shuffle_within(c, seed, level="par"):
    """Word-shuffle control: permute the tokens (with their gold labels) inside every
    paragraph.  Boundaries and the per-paragraph bag of words stay; order is destroyed."""
    rng = np.random.default_rng(seed)
    key = c[level]
    perm = np.lexsort((rng.random(len(key)), key))
    out = dict(c)
    for f in ("w", "slot", "upos", "dep"):
        out[f] = c[f][perm]
    return out


def repetition_masks(c):
    """Token masks: type repeated inside its paragraph / not repeated there but repeated in
    the corpus / corpus singleton (hapax)."""
    w, par = c["w"], c["par"]
    _, inv, cnt = np.unique(par.astype(np.int64) * (c["V"] + 1) + w, return_inverse=True, return_counts=True)
    in_par = cnt[inv]
    corp = np.bincount(w, minlength=c["V"])[w]
    return {"rep_in_par": in_par >= 2, "once_in_par": (in_par == 1) & (corp >= 2), "hapax": corp == 1}
