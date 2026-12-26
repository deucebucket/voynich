"""Round 93: parts vectors, Cistercian readings (PREREG93b mappings), book-order nulls."""
import collections
import numpy as np
import common93 as C
import lib93 as T

# ------------------------------------------------------------------ PREREG93b mappings (fixed before labels)
M = {
    "M1": {"none": 0, "top_bar": 1, "bar": 1, "low_bar": 2, "diagonal": 3, "hook": 4, "pointed_loop": 5,
           "bar_curl_end": 7, "round_loop": 9, "bowl": 9, "half_t_bar": 1, "curl": 7, "other": 0},
    "M2": {"none": 0, "top_bar": 1, "bar": 1, "low_bar": 2, "diagonal": 3, "hook": 4, "pointed_loop": 5,
           "bar_curl_end": 7, "round_loop": 5, "bowl": 9, "half_t_bar": 1, "curl": 7, "other": 0},
    "M3": {"none": 0, "top_bar": 1, "bar": 1, "low_bar": 2, "diagonal": 3, "hook": 4, "pointed_loop": 5,
           "bar_curl_end": 7, "round_loop": 9, "bowl": 8, "half_t_bar": 1, "curl": 6, "other": 0},
}
QUAD_VOCAB = {"QTR": ["none", "top_bar", "round_loop", "pointed_loop", "bar_curl_end", "diagonal"],
              "QTL": ["none", "bar", "round_loop", "pointed_loop", "hook", "curl", "diagonal"],
              "QBR": ["none", "low_bar", "bowl", "other"],
              "QBL": ["none", "low_bar", "half_t_bar", "other"]}


def digits(lab, mp):
    g = lambda k: M[mp].get(str(lab.get(k) or "none"), 0)
    return (g("QBL"), g("QBR"), g("QTL"), g("QTR"))      # thousands, hundreds, tens, units


def reading(lab, mp):
    a, b, c, d = digits(lab, mp)
    return 1000 * a + 100 * b + 10 * c + d


def reachable(mp):
    out = {}
    for q, voc in QUAD_VOCAB.items():
        out[q] = sorted(set(M[mp].get(v, 0) for v in voc))
    return out


# ------------------------------------------------------------------ parts vector (step 5 + 93e A)
SLOTS = ["LG", "LP", "LE", "BR", "R", "CURL", "AT", "BW", "PL", "RLB"]


def rl_bin(lab):
    if not T.tb(lab.get("R")):
        return 0
    v = float(lab.get("RL") or 0)
    return 1 if v < 3 else (2 if v <= 6 else 3)


def parts(lab):
    return dict(LG=str(lab.get("LG")), LP=str(lab.get("LP")), LE=str(lab.get("LE") or "none"),
                BR=str(min(int(lab.get("BR") or 0), 2)), R=str(T.tb(lab.get("R"))),
                CURL=str(T.tb(lab.get("R")) and lab.get("RE") == "curl"), AT=str(lab.get("AT") or "none"),
                BW=str(T.tb(lab.get("BW"))), PL=str(T.tb(lab.get("PL"))), RLB=str(rl_bin(lab)))


def complexity(lab):
    return int((int(lab.get("LP") or 0) > 1) + (lab.get("LE") not in (None, "none")) + (int(lab.get("BR") or 0) > 0)
               + T.tb(lab.get("R")) + (T.tb(lab.get("R")) and lab.get("RE") == "curl")
               + (lab.get("AT") not in (None, "none")) + T.tb(lab.get("BW")) + T.tb(lab.get("PL")))


def slot_matrix(rows):
    """integer-coded matrix n x S"""
    cols = []
    for s in SLOTS:
        vals = [parts(r["lab"])[s] for r in rows]
        u = sorted(set(vals))
        cols.append([u.index(v) for v in vals])
    return np.array(cols).T


def mi(a, b):
    a, b = np.asarray(a), np.asarray(b)
    n = len(a)
    ua, ia = np.unique(a, return_inverse=True)
    ub, ib = np.unique(b, return_inverse=True)
    Tt = np.zeros((len(ua), len(ub)))
    np.add.at(Tt, (ia, ib), 1)
    P = Tt / n
    pa, pb = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
    nz = P > 0
    return float((P[nz] * np.log2(P[nz] / (pa @ pb)[nz])).sum())


def total_mi(X):
    S = X.shape[1]
    return sum(mi(X[:, i], X[:, j]) for i in range(S) for j in range(i + 1, S))


# ------------------------------------------------------------------ book order and nulls
def book_order_perm(rows, rng):
    """pages permuted within quire (openers of a page kept together), within-page order permuted.
    rows must be sorted by book order; returns an index order."""
    pages = collections.OrderedDict()
    for i, r in enumerate(rows):
        pages.setdefault(r["page"], []).append(i)
    byq = collections.OrderedDict()
    for pg, ii in pages.items():
        byq.setdefault(rows[ii[0]]["quire"], []).append(pg)
    out = []
    for q, pgs in byq.items():
        for pg in rng.permutation(pgs):
            out.extend(rng.permutation(pages[pg]).tolist())
    return np.array(out)


def acf_q(x, lags=12):
    x = np.asarray(x, float)
    x = x - x.mean()
    den = (x * x).sum()
    if den == 0:
        return 0.0
    return float(sum(((x[:-k] * x[k:]).sum() / den) ** 2 for k in range(1, lags + 1)))


def runs_stat(x):
    x = np.asarray(x, float)
    med = np.median(x)
    s = x > med
    s = s[x != med] if (x != med).sum() > 1 else s
    runs = 1 + int((s[1:] != s[:-1]).sum())
    return -runs          # fewer runs = more sequential


def consecutive_pairs(rows, within_page=True):
    out = []
    for i in range(1, len(rows)):
        same = rows[i]["page"] == rows[i - 1]["page"]
        if within_page and same:
            out.append((i - 1, i))
        if not within_page and not same:
            out.append((i - 1, i))
    return out


def one_slot_share(X, pairs):
    if not pairs:
        return float("nan"), float("nan")
    d = np.array([(X[a] != X[b]).sum() for a, b in pairs])
    return float((d == 1).mean()), float(d.mean())


# ------------------------------------------------------------------ PREREG93f deviation 1: reachable digits
PLACE_Q = ["QBL", "QBR", "QTL", "QTR"]          # thousands, hundreds, tens, units


def reachable_places(mp):
    r = reachable(mp)
    return [sorted(set(r[q])) for q in PLACE_Q]


def reachable_values(mp):
    import itertools
    P = reachable_places(mp)
    return sorted({1000 * a + 100 * b + 10 * c + d for a, b, c, d in itertools.product(*P)})


def nearest_digit(d, allowed):
    if d == 0:
        return 0
    nz = [a for a in allowed if a != 0] or [0]
    return min(nz, key=lambda a: (abs(a - d), a))


def to_reachable(Xd, mp, rng=None, noise=0.0):
    """map each place's digit to the nearest reachable digit (0 stays 0); optional label noise inside the
    reachable set of that place"""
    P = reachable_places(mp)
    Y = np.array([[nearest_digit(int(v), P[j]) for j, v in enumerate(row)] for row in np.asarray(Xd)])
    if rng is not None and noise > 0:
        for j in range(4):
            flip = rng.random(len(Y)) < noise
            Y[flip, j] = rng.choice(P[j], size=int(flip.sum()))
    return Y
