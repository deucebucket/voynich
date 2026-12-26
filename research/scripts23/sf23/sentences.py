"""S axis: sentence ids, sentence bounds and position bins."""
import numpy as np

NBINS = 5  # first, second, middle, second-last, last


def _consecutive(*keys):
    ch = np.zeros(len(keys[0]), dtype=bool)
    ch[0] = True
    for k in keys:
        ch[1:] |= k[1:] != k[:-1]
    return np.cumsum(ch).astype(np.int32) - 1


def sent_ids(st, S, k=8):
    if S == "S1":
        return _consecutive(st["line"], st["seg"])
    if S == "S2":
        return _consecutive(st["par"], st["seg"])
    if S == "S4":
        return _consecutive(st["word"])
    if S == "S3":
        run = _consecutive(st["page"], st["seg"])
        first = np.flatnonzero(np.r_[True, run[1:] != run[:-1]])
        off = (np.arange(len(run)) - first[run]) // k
        return _consecutive(run, off.astype(np.int32))
    raise ValueError(S)


def bounds(sid):
    """(start index, end index, position bin) per unit for an already-masked sentence id array."""
    n = len(sid)
    ch = np.r_[True, sid[1:] != sid[:-1]]
    starts = np.flatnonzero(ch)
    idx = np.cumsum(ch) - 1
    ss = starts[idx]
    se = np.r_[starts[1:], n][idx]
    p, q = np.arange(n) - ss, se - 1 - np.arange(n)
    b = np.full(n, 2)
    b[p == 1] = 1
    b[q == 1] = 3
    b[q == 0] = 4
    b[p == 0] = 0
    return ss.astype(np.int32), se.astype(np.int32), b.astype(np.int32)
