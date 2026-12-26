"""Single-model type generators: 'what would this vocabulary look like if every type
came from ONE letter model?'  Order 1 = the k=1 component of markovmix (calibration
null: any mixture gain is overfitting).  Order 2 = one trigram letter model (harder
null: mixture gain that is only higher-order structure of one homogeneous model).
Samples are distinct and length-matched to the real type list."""
import collections
import numpy as np


def _fit(type_units, order, alpha=0.01):
    alphabet = sorted({u for us in type_units for u in us})
    ix = {u: i + 1 for i, u in enumerate(alphabet)}      # 0 = START / pad ; END = A+1
    A = len(alphabet)
    shape = (A + 1,) * order + (A + 2,)
    C = np.zeros(shape)
    for us in type_units:
        seq = [0] * order + [ix[u] for u in us] + [A + 1]
        for i in range(order, len(seq)):
            C[tuple(seq[i - order:i]) + (seq[i],)] += 1
    C[..., 0] = 0
    seen = C.sum(-1, keepdims=True) > 0
    P = np.where(seen, C + alpha * (C > 0), 0.0)          # no mass on unseen transitions
    P = P / np.where(seen, P.sum(-1, keepdims=True), 1.0)
    return alphabet, P


def sample_types(type_units, order, seed, max_len=None, batch=60000, max_batches=60, need=None):
    """Distinct pseudo-types from one model fitted on type_units, with the length
    histogram `need` ({length: n}; default: that of type_units)."""
    alphabet, P = _fit(type_units, order)
    A = len(alphabet)
    need = need or collections.Counter(len(u) for u in type_units)
    max_len = max_len or max(need)
    rng = np.random.default_rng(seed)
    got = {l: set() for l in need}
    cum = P.cumsum(-1).reshape(-1, A + 2)
    for _ in range(max_batches):
        ctx = np.zeros((batch, order), int)
        out = np.zeros((batch, max_len + 1), int)
        alive = np.ones(batch, bool)
        for pos in range(max_len + 1):
            flat = np.zeros(batch, int)
            for o in range(order):
                flat = flat * (A + 1) + ctx[:, o]
            r = rng.random(batch)
            nxt = (r[:, None] > cum[flat]).sum(1).clip(max=A + 1)
            nxt[~alive] = A + 1
            out[:, pos] = nxt
            alive &= nxt != A + 1
            ctx = np.concatenate([ctx[:, 1:], np.where(nxt[:, None] == A + 1, 0, nxt[:, None])], 1)
        lens = (out != A + 1).cumprod(1).sum(1)
        ok = (lens <= max_len) & (lens > 0) & ~alive
        for row, l in zip(out[ok], lens[ok]):
            s = got.get(int(l))
            if s is not None and len(s) < need[int(l)]:
                s.add(tuple(row[:l]))
        if all(len(got[l]) >= need[l] for l in need):
            break
    res, short = {}, 0
    for l in need:
        res[l] = [tuple(alphabet[i - 1] for i in t) for t in got[l]]
        short += need[l] - len(res[l])
    return res, short


def matched_null(type_units, order, seed):
    """List aligned with type_units: entry i is a pseudo-type of the same length
    (random pairing within a length).  If a length bucket cannot be filled the real
    type is kept and counted in the second return value."""
    pools, short = sample_types(type_units, order, seed)
    rng = np.random.default_rng(seed + 5)
    for l in pools:
        rng.shuffle(pools[l])
    out = []
    for us in type_units:
        p = pools[len(us)]
        out.append(p.pop() if p else tuple(us))
    return out, short
