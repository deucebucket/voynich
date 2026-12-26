#!/usr/bin/env python3
"""Round 63 shared code (prereg scripts63/PREREG63_CATALOGUE.md): lines, the eleven genre
signatures, the logistic classifier, and the line-final column statistics.

A token is a pair (word, last_unit).  A line is a list of tokens.  A block is a list of
100 consecutive lines.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections, json, math, pathlib, random, sys
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402

RES = BASE / "results63"
RES.mkdir(exist_ok=True)
VERSION = "10b"
BLOCK = 100
MAX_LINES = 1500
N_EXCESS = 20
FEATURES = ["F1_END_TOP", "F2_START_TOP", "F3_END_EXCL", "F4_START_EXCL", "F5_END_UNIT_TOP",
            "F6_END_REPEAT_ADJ", "F7_PENULT_TOP", "F8_HEAD_UNIQUE", "F9_ADJ_OVERLAP", "F10_LEN_CV", "F11_SHORT"]
CLASSES = ["list", "recipe", "herbal", "prose"]


# ------------------------------------------------------------------ Voynich
def voynich_tokens():
    return L.load_corpus("voynich_running", version=VERSION)


def wpl_distribution():
    c = collections.Counter(t["ln"] for t in voynich_tokens())
    return list(c.values())


def lines_from_tokens(toks):
    """lib10 tokens -> list of (line_id, page, cell, [ (w, last_unit) ])."""
    out, cur, last = [], None, None
    for t in toks:
        if t["ln"] != last:
            cur = (t["ln"], t["pg"], cell_of(t), [])
            out.append(cur)
            last = t["ln"]
        cur[3].append((t["w"], t["u"][-1]))
    return out


def cell_of(t):
    se, cu = t.get("se"), t.get("cu")
    if se == "herbal":
        return "herbal_A" if cu == "A" else ("herbal_B" if cu == "B" else "herbal_other")
    if se in ("cosmological", "astronomical"):
        return "cosmo_astro"
    return se


def shuffle_within_page(toks, seed):
    rng = random.Random(seed)
    by_pg = collections.defaultdict(list)
    for i, t in enumerate(toks):
        by_pg[t["pg"]].append(i)
    out = [dict(t) for t in toks]
    for pg, idx in by_pg.items():
        perm = idx[:]
        rng.shuffle(perm)
        for i, j in zip(idx, perm):
            out[i]["w"], out[i]["u"] = toks[j]["w"], toks[j]["u"]
    return out


# ------------------------------------------------------------------ controls -> lines
def wrap_units(units, wpl, seed, max_lines=MAX_LINES):
    """units: list of token lists (tokens are (w, last)).  New unit = new line; per-line
    capacity drawn from wpl (Voynich words-per-line)."""
    rng = random.Random(seed)
    lines = []
    for u in units:
        i = 0
        while i < len(u):
            cap = rng.choice(wpl)
            lines.append(u[i:i + cap])
            i += cap
            if len(lines) >= max_lines:
                return lines
    return lines


def blocks_of(lines, size=BLOCK):
    return [lines[i:i + size] for i in range(0, len(lines) - size + 1, size)]


# ------------------------------------------------------------------ features
def _topcov(seq, k):
    if not seq:
        return 0.0
    c = collections.Counter(seq)
    return sum(n for _, n in c.most_common(k)) / len(seq)


def positional(lines):
    """F1-F8 raw values for a block."""
    L2 = [l for l in lines if len(l) >= 2]
    L3 = [l for l in lines if len(l) >= 3]
    finals = [l[-1][0] for l in L2]
    initials = [l[0][0] for l in L2]
    cnt = collections.Counter(w for l in lines for w, _ in l)
    fc = collections.Counter(finals)
    ic = collections.Counter(initials)
    f1 = _topcov(finals, 5)
    f2 = _topcov(initials, 5)
    exe = {w for w, n in fc.items() if cnt[w] >= 3 and n / cnt[w] >= 0.6}
    exs = {w for w, n in ic.items() if cnt[w] >= 3 and n / cnt[w] >= 0.6}
    f3 = sum(w in exe for w in finals) / len(finals) if finals else 0.0
    f4 = sum(w in exs for w in initials) / len(initials) if initials else 0.0
    f5 = _topcov([l[-1][1] for l in L2], 2)
    pairs = [(a, b) for a, b in zip(lines, lines[1:]) if len(a) >= 2 and len(b) >= 2]
    f6 = sum(a[-1][0] == b[-1][0] for a, b in pairs) / len(pairs) if pairs else 0.0
    f7 = _topcov([l[-2][0] for l in L3], 5)
    f8 = sum(cnt[l[1][0]] == 1 for l in L3) / len(L3) if L3 else 0.0
    return np.array([f1, f2, f3, f4, f5, f6, f7, f8])


def structural(lines):
    sets = [set(w for w, _ in l) for l in lines]
    def jac(a, b):
        u = len(a | b)
        return len(a & b) / u if u else 0.0
    adj = np.mean([jac(a, b) for a, b in zip(sets, sets[1:])])
    n = len(sets)
    allp = np.mean([jac(sets[i], sets[j]) for i in range(n) for j in range(i + 1, n)])
    f9 = math.log((adj + 1e-3) / (allp + 1e-3))
    lens = np.array([len(l) for l in lines], float)
    f10 = lens.std() / lens.mean()
    f11 = float(np.mean(lens <= 2))
    return np.array([f9, f10, f11])


def features(lines, seed):
    rng = random.Random(seed)
    obs = positional(lines)
    flat = [t for l in lines for t in l]
    lens = [len(l) for l in lines]
    sh = np.zeros_like(obs)
    for _ in range(N_EXCESS):
        rng.shuffle(flat)
        out, i = [], 0
        for n in lens:
            out.append(flat[i:i + n])
            i += n
        sh += positional(out)
    sh /= N_EXCESS
    return np.concatenate([obs - sh, structural(lines)])


# ------------------------------------------------------------------ classifier
class Logit:
    """L2 multinomial logistic regression (binary = 2 classes) on standardised features,
    penalty lam on weights (intercept free), class-balanced sample weights."""

    def __init__(self, lam=1.0, iters=3000, lr=0.5):
        self.lam, self.iters, self.lr = lam, iters, lr

    def fit(self, X, y, k):
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-9
        Z = (X - self.mu) / self.sd
        n, d = Z.shape
        cnt = np.bincount(y, minlength=k).astype(float)
        sw = (n / (k * cnt))[y]
        sw = sw / sw.sum()
        Y = np.eye(k)[y]
        W = np.zeros((d, k))
        b = np.zeros(k)
        for _ in range(self.iters):
            P = self._softmax(Z @ W + b)
            G = (P - Y) * sw[:, None]
            gW = Z.T @ G + self.lam * W / n
            gb = G.sum(0)
            W -= self.lr * gW
            b -= self.lr * gb
        self.W, self.b = W, b
        return self

    @staticmethod
    def _softmax(A):
        A = A - A.max(1, keepdims=True)
        E = np.exp(A)
        return E / E.sum(1, keepdims=True)

    def predict_proba(self, X):
        return self._softmax(((X - self.mu) / self.sd) @ self.W + self.b)


# ------------------------------------------------------------------ column statistics
def column_stats(lines, member=None):
    """Prereg section 5.  member(word, last_unit) -> bool defines the class; None means the
    'column types' (>= 5 occurrences, >= 60% line-final)."""
    L2 = [l for l in lines if len(l) >= 2]
    cnt = collections.Counter(w for l in L2 for w, _ in l)
    fc = collections.Counter(l[-1][0] for l in L2)
    if member is None:
        col = {w for w, n in fc.items() if cnt[w] >= 5 and n / cnt[w] >= 0.6}
        is_col = lambda t: t[0] in col  # noqa: E731
    else:
        is_col = lambda t: member(*t)  # noqa: E731
    col_lines = [l for l in L2 if is_col(l[-1])]
    oth_lines = [l for l in L2 if not is_col(l[-1])]
    c1 = len(col_lines) / len(L2) if L2 else 0.0
    ends = collections.Counter(l[-1][0] for l in col_lines)
    if ends:
        need, acc = 0, 0
        for _, n in ends.most_common():
            need += 1
            acc += n
            if acc >= 0.8 * len(col_lines):
                break
        c2 = need / len(col_lines)
        c4 = len(col_lines) / len(ends)
    else:
        c2, c4 = float("nan"), float("nan")
    # C3 exclusivity
    if member is None:
        tot = sum(cnt[w] for w in col)
        c3 = sum(fc[w] for w in col) / tot if tot else float("nan")
    else:
        alltok = [t for l in L2 for t in l if member(*t)]
        fin = [l[-1] for l in L2 if member(*l[-1])]
        c3 = len(fin) / len(alltok) if alltok else float("nan")
    pc = [l[-2][0] for l in col_lines if len(l) >= 3]
    po = [l[-2][0] for l in oth_lines if len(l) >= 3]
    c5 = _topcov(pc, 10) - _topcov(po, 10) if pc and po else float("nan")
    return {"C1_coverage": c1, "C2_closure": c2, "C3_exclusivity": c3, "C4_repetition": c4,
            "C5_penult_closure": c5, "n_lines": len(L2), "n_col_lines": len(col_lines),
            "n_col_types": len(ends), "top_ends": ends.most_common(8)}
