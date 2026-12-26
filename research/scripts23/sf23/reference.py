"""Reference structures: what each named role does in gold-labelled text.  They seed and
anchor the fit (METHOD23.md, "Roles get their names from a reference structure")."""
import numpy as np
from . import streams, sentences, v86roles, roles
from .sentences import NBINS

REF_WORDS = 60000
SYM = [(d, 0.9 ** abs(d)) for d in range(-21, 22) if d]
FWD = [(-d, 0.5 ** (d - 1)) for d in (1, 2, 3)]


def counts(r, ss, se, bins, K, mode):
    """Position counts [NBINS, K] and normalised proximity counts A[context role, target role]."""
    n, idx = len(r), np.arange(len(r))
    pos = np.zeros((NBINS, K))
    np.add.at(pos, (bins, r), 1)
    A, norm, valid = np.zeros((K, K)), np.zeros(n), {}
    offs = SYM if mode == 1 else FWD
    for d, wt in offs:
        ok = (idx + d >= ss) & (idx + d < se)
        norm[ok] += wt
        valid[d] = ok
    for d, wt in offs:
        ok = valid[d]
        np.add.at(A, (r[idx[ok] + d], r[ok]), wt / norm[ok])
    return pos, A


def _lang_counts(lang, R, S, k, mode):
    toks = streams.treebank_tokens(lang, "struct", REF_WORDS)
    st = streams.build(toks, "U1")
    if R == "R1":
        r, K = st["gold"].astype(np.int64), 7
    else:
        K, r, cur, last = len(roles.R2), [], [], None
        for t in toks + [None]:
            if t is None or t["ln"] != last:
                if cur:
                    r.extend(v86roles.classify(cur))
                cur = []
            if t is not None:
                cur.append(t["w"])
                last = t["ln"]
        r = np.asarray(r, dtype=np.int64)
    ss, se, bins = sentences.bounds(sentences.sent_ids(st, "S1" if S == "S4" else S, k))
    return counts(r, ss, se, bins, K, mode)


def build(R, S, k, mode, leave_out=None):
    """Full reference incl. the RARE class: A [K+1, K+1], Pos [NBINS, K+1] (rows sum to 1)."""
    langs = ["en"] if R == "R2" else [l for l in ("la", "it", "en") if l != leave_out]
    pos = A = None
    for l in langs:
        p, a = _lang_counts(l, R, S, k, mode)
        pos, A = (p, a) if pos is None else (pos + p, A + a)
    K = pos.shape[1]
    pi = pos.sum(0) / pos.sum()
    A = (A + 0.5) / (A + 0.5).sum(1, keepdims=True)
    pos = (pos + 0.5) / (pos + 0.5).sum(1, keepdims=True)
    Af = np.full((K + 1, K + 1), 0.1)
    Af[:K, :K] = 0.9 * A
    Af[K, :K] = 0.9 * pi
    Pf = np.full((NBINS, K + 1), 0.1)
    Pf[:, :K] = 0.9 * pos
    return {"A": Af, "Pos": Pf, "pi": pi, "K": K}
