"""Frame: a compact numpy view of a token list, for statistics that need hundreds or thousands of nulls.

A token-dict statistic run through lib10.shuffle_tokens costs a full list-of-dicts copy per draw (about
50 ms for 35k tokens).  A Frame keeps word ids and unit counts in arrays and permutes index arrays
instead (well under 1 ms per draw), so 1,000-draw nulls over a whole transcription x carving x stratum
grid are affordable.

    F = Frame.from_tokens(tokens)
    F.wid        int word id per token (ids index F.vocab)
    F.nunits     units per token (carving-dependent)
    F.pg, F.ln   int run ids of pages / lines (consecutive tokens sharing the key)
    F.par        int run ids of paragraphs (Voynich `par`; controls: new paragraph at pi or page change)
    F.li F.lf F.pi F.brk   bool arrays
    F.meta[axis] object array for "cu", "hd", "se" (falling back to sk_cu / sk_hd / sk_se on controls)
    F.permuted(kind, seed) -> Frame with (wid, nunits, units) moved together inside blocks
    F.subset(mask)         -> Frame of the selected tokens (run ids recomputed)

Null kinds match lib10.NULL_KINDS where they make sense: within_line, within_page, within_paragraph,
global.  The permutation is numpy default_rng(seed) based, so the draws are seeded and reproducible
but are NOT the same draws as lib10.shuffle_tokens with the same seed (both are valid own-shuffle
nulls; test_frame checks that their means agree).
"""
import numpy as np

META_AXES = ("cu", "hd", "se")
BLOCK_KEYS = {"within_line": "ln", "within_page": "pg", "within_paragraph": "par", "global": None}


def _run_ids(values):
    out = np.zeros(len(values), dtype=np.int64)
    k, prev = -1, object()
    for i, v in enumerate(values):
        if v != prev:
            k += 1
            prev = v
        out[i] = k
    return out


def _par_values(tokens):
    if any(t.get("par") for t in tokens):
        return [(t["pg"], t.get("par")) for t in tokens]
    out, k, pg = [], 0, object()
    for t in tokens:
        if t.get("pi") or t["pg"] != pg:
            k += 1
            pg = t["pg"]
        out.append(k)
    return out


class Frame:
    __slots__ = ("wid", "nunits", "pg", "ln", "par", "li", "lf", "pi", "brk", "meta", "vocab", "units", "n")

    @classmethod
    def from_tokens(cls, tokens, keep_units=False):
        F = cls()
        vocab, ids = {}, np.empty(len(tokens), dtype=np.int64)
        for i, t in enumerate(tokens):
            ids[i] = vocab.setdefault(t["w"], len(vocab))
        F.wid = ids
        F.vocab = list(vocab)
        F.nunits = np.fromiter((len(t["u"]) if t.get("u") is not None else 0 for t in tokens),
                               dtype=np.int64, count=len(tokens))
        F.units = [tuple(t["u"]) for t in tokens] if keep_units else None
        F.pg = _run_ids([t["pg"] for t in tokens])
        F.ln = _run_ids([t["ln"] for t in tokens])
        F.par = _run_ids(_par_values(tokens))
        for k in ("li", "lf", "pi", "brk"):
            setattr(F, k, np.fromiter((bool(t.get(k)) for t in tokens), dtype=bool, count=len(tokens)))
        F.meta = {a: np.array([t.get(a) if t.get(a) is not None else t.get("sk_" + a) for t in tokens],
                              dtype=object) for a in META_AXES}
        F.n = len(tokens)
        return F

    def _copy(self, **over):
        G = Frame()
        for k in self.__slots__:
            setattr(G, k, over.get(k, getattr(self, k)))
        return G

    def block_ids(self, kind):
        if kind not in BLOCK_KEYS:
            raise ValueError(f"kind must be one of {tuple(BLOCK_KEYS)}")
        key = BLOCK_KEYS[kind]
        return np.zeros(self.n, dtype=np.int64) if key is None else getattr(self, key)

    def permutation(self, kind, seed):
        """Index array p: position i receives the word that was at p[i] (same block)."""
        rng = np.random.default_rng(seed)
        return np.lexsort((rng.random(self.n), self.block_ids(kind)))

    def permuted(self, kind, seed):
        p = self.permutation(kind, seed)
        units = [self.units[j] for j in p] if self.units is not None else None
        return self._copy(wid=self.wid[p], nunits=self.nunits[p], units=units)

    def subset(self, mask):
        mask = np.asarray(mask, dtype=bool)
        idx = np.flatnonzero(mask)
        G = self._copy(
            wid=self.wid[idx], nunits=self.nunits[idx],
            units=[self.units[i] for i in idx] if self.units is not None else None,
            pg=_renumber(self.pg[idx]), ln=_renumber(self.ln[idx]), par=_renumber(self.par[idx]),
            li=self.li[idx], lf=self.lf[idx], pi=self.pi[idx], brk=self.brk[idx],
            meta={a: v[idx] for a, v in self.meta.items()})
        G.n = len(idx)
        return G

    def counts(self):
        """Token count of every word id (length = len(vocab))."""
        return np.bincount(self.wid, minlength=len(self.vocab))


def _renumber(a):
    if len(a) == 0:
        return a
    return np.concatenate([[0], np.cumsum(a[1:] != a[:-1])]).astype(np.int64)
