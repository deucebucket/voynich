#!/usr/bin/env python3
"""Round 58 shared code (prereg scripts58/PREREG58_VERBOSE_SPACING.md).

Cipher streams (round-37 F1 extended: letter-class merging, group-length tables), the five spacing
rules (orig, group, k, syl, learn), the rule-based syllabifier and the learned space model
(logistic regression on FIT Voynich gaps). Everything else is round 54 (common54 / sim54).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, math, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts54"))
import common54 as K54  # noqa: E402

K53 = K54.K53
K = K54.K
C = K54.C
L = K54.L
RES = BASE / "results58"
RES.mkdir(exist_ok=True)
LENP = {"F1": (0.5, 0.35, 0.15), "s": (0.7, 0.3, 0.0), "u": (1.0, 0.0, 0.0)}
LEN_CAP = 8


# ------------------------------------------------------------------ syllabifier
V_LAT = set("aeiouy")
V_IT = set("aeiouyàèéìíòóùú")
DIPH_LAT = {"ae", "au", "oe"}
DIPH_IT = {"ae", "au", "oe", "ai", "ei", "oi", "eu", "ia", "ie", "io", "iu", "ua", "ue", "ui", "uo"}
STOPF = set("pbtdcgf")
DIGR = {"ch", "ph", "th", "gh", "gn"}
DIGR_IT = DIGR | {"gl", "sc"}


def _onset_pair(a, b, italian):
    if b == "u" and a in "qg":  # u is consonantal only after q, g (set in syllabify)
        return True
    if a in STOPF and b in "lr":
        return True
    if a + b in (DIGR_IT if italian else DIGR):
        return True
    if italian and a == "s":
        return True
    return False


def syllabify(w, italian=False):
    """Syllable lengths (in letters) of word w; sum = len(w)."""
    vow = V_IT if italian else V_LAT
    diph = DIPH_IT if italian else DIPH_LAT
    n = len(w)
    isv = [c in vow for c in w]
    for i in range(1, n):  # consonantal u after q, and after g before a vowel
        if w[i] == "u" and (w[i - 1] == "q" or (w[i - 1] == "g" and i + 1 < n and isv[i + 1])):
            isv[i] = False
    # nuclei: maximal vowel runs split into diphthongs/monophthongs
    nuclei = []  # (start, end) inclusive-exclusive
    i = 0
    while i < n:
        if isv[i]:
            if i + 1 < n and isv[i + 1] and w[i:i + 2] in diph:
                nuclei.append((i, i + 2))
                i += 2
            else:
                nuclei.append((i, i + 1))
                i += 1
        else:
            i += 1
    if len(nuclei) <= 1:
        return [n]
    cuts = []
    for (s1, e1), (s2, e2) in zip(nuclei, nuclei[1:]):
        cons = w[e1:s2]
        k = len(cons)
        if k == 0:
            cut = e1
        elif k == 1:
            cut = e1
        elif k == 2:
            cut = e1 if _onset_pair(cons[0], cons[1], italian) else e1 + 1
        else:
            cut = s2 - 2 if _onset_pair(cons[-2], cons[-1], italian) else s2 - 1
        cuts.append(cut)
    out, prev = [], 0
    for c in cuts + [n]:
        out.append(c - prev)
        prev = c
    return [x for x in out if x > 0]


# ------------------------------------------------------------------ learned space model
def _feats(left2, left1, right, nsince, index, add=False):
    keys = (("L", left1), ("R", right), ("LL", left2, left1), ("LR", left1, right), ("N", min(nsince, LEN_CAP)))
    out = []
    for k in keys:
        j = index.get(k)
        if j is None and add:
            j = index[k] = len(index)
        out.append(-1 if j is None else j)
    return out


def gap_rows(tokens):
    """(left2, left1, right, nsince, label) for every within-line gap of the running unit stream."""
    lines = collections.OrderedDict()
    for t in tokens:
        if K54.rare(t["u"]):
            continue
        lines.setdefault(t["ln"], []).append(list(t["u"]))
    rows = []
    for ws in lines.values():
        units, bnd = [], []
        for w in ws:
            for j, u in enumerate(w):
                units.append(u)
                bnd.append(j == len(w) - 1)
        ns = 0
        for i in range(len(units) - 1):
            ns += 1
            rows.append((units[i - 1] if i > 0 else "^", units[i], units[i + 1], ns, int(bnd[i])))
            if bnd[i]:
                ns = 0
    return rows, list(lines.values())


def fit_space_model(tokens, l2=0.01, steps=400, lr=0.1, min_count=5, len_only=False):
    rows, _ = gap_rows(tokens)
    cnt = collections.Counter()
    for a, b, c, ns, _ in rows:
        keys = [("N", min(ns, LEN_CAP))] if len_only else \
            [("L", b), ("R", c), ("LL", a, b), ("LR", b, c), ("N", min(ns, LEN_CAP))]
        cnt.update(keys)
    index = {k: i for i, k in enumerate(sorted((k for k, n in cnt.items() if n >= min_count), key=repr))}
    X = np.array([_feats(a, b, c, ns, index) for a, b, c, ns, _ in rows])
    if len_only:
        X[:, :4] = -1
    y = np.array([r[4] for r in rows], float)
    F = len(index)
    w = np.zeros(F + 1)  # last = bias
    m, v = np.zeros_like(w), np.zeros_like(w)
    Xb = np.where(X < 0, F + 1, X)  # dummy slot F+1 (always 0)
    N = len(y)
    for it in range(1, steps + 1):
        wf = np.append(w, 0.0)
        z = wf[Xb].sum(1) + w[F]
        p = 1 / (1 + np.exp(-z))
        g = p - y
        grad = np.bincount(Xb.ravel(), weights=np.repeat(g, X.shape[1]), minlength=F + 2)[:F + 1]
        grad[F] = g.sum()
        grad[:F] += 2 * l2 * w[:F]
        grad /= N
        m = 0.9 * m + 0.1 * grad
        v = 0.999 * v + 0.001 * grad ** 2
        w -= lr * (m / (1 - 0.9 ** it)) / (np.sqrt(v / (1 - 0.999 ** it)) + 1e-8)
    return {"keys": [list(k) for k in sorted(index, key=index.get)], "w": w.tolist(), "len_only": len_only,
            "n_gaps": N, "space_rate": float(y.mean())}


class SpaceModel:
    def __init__(self, sm):
        self.index = {tuple(k): i for i, k in enumerate(sm["keys"])}
        self.w = sm["w"]
        self.F = len(self.index)
        self.len_only = sm.get("len_only", False)
        self._cache = {}

    def prob(self, a, b, c, ns):
        key = (a, b, c, min(ns, LEN_CAP))
        p = self._cache.get(key)
        if p is None:
            fs = _feats(a, b, c, ns, self.index)
            if self.len_only:
                fs = [-1, -1, -1, -1, fs[4]]
            z = self.w[self.F] + sum(self.w[j] for j in fs if j >= 0)
            p = self._cache[key] = 1 / (1 + math.exp(-z))
        return p

    def segment(self, units, rng):
        """Sample spaces along a unit stream; returns list of words (unit lists)."""
        out, cur, ns = [], [], 0
        for i, u in enumerate(units):
            cur.append(u)
            ns += 1
            if i + 1 < len(units):
                a = units[i - 1] if i > 0 else "^"
                if rng.random() < self.prob(a, u, units[i + 1], ns):
                    out.append(cur)
                    cur, ns = [], 0
        if cur:
            out.append(cur)
        return out


def auc(p, y):
    p, y = np.asarray(p), np.asarray(y)
    order = np.argsort(p, kind="mergesort")
    ranks = np.empty(len(p))
    # average ranks for ties
    ps = p[order]
    i = 0
    r = np.arange(1, len(p) + 1, dtype=float)
    while i < len(ps):
        j = i
        while j + 1 < len(ps) and ps[j + 1] == ps[i]:
            j += 1
        r[i:j + 1] = (i + j + 2) / 2
        i = j + 1
    ranks[order] = r
    n1 = y.sum()
    n0 = len(y) - n1
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def eval_space_model(sm, tokens, seed=5800):
    """Teacher-forced gap AUC, and sampled re-spacing of each line: mean word length, word-token F1."""
    model = SpaceModel(sm)
    rows, lines = gap_rows(tokens)
    p = [model.prob(a, b, c, ns) for a, b, c, ns, _ in rows]
    y = [r[4] for r in rows]
    rng = random.Random(seed)
    tp = npred = ntrue = 0
    lens = []
    for ws in lines:
        units = [u for w in ws for u in w]
        pred = model.segment(units, rng)
        lens += [len(w) for w in pred]

        def spans(seq):
            s, i = set(), 0
            for w in seq:
                s.add((i, i + len(w)))
                i += len(w)
            return s
        a, b = spans(pred), spans(ws)
        tp += len(a & b)
        npred += len(a)
        ntrue += len(b)
    prec, rec = tp / max(npred, 1), tp / max(ntrue, 1)
    return {"auc": auc(p, y), "mean_word_len_pred": float(np.mean(lens)),
            "mean_word_len_true": float(np.mean([len(w) for ws in lines for w in ws])),
            "word_f1": 2 * prec * rec / max(prec + rec, 1e-12), "precision": prec, "recall": rec,
            "n_gaps": len(y), "space_rate": float(np.mean(y))}


def jdump(obj, path):
    K.jdump(obj, path)
