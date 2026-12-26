"""Unsupervised word segmentation of de-spaced text.

Two segmenters, both blind to the written spaces:
  dp         Dirichlet-process unigram model, Gibbs sampling with annealing (Goldwater,
             Griffiths & Johnson 2009), in Rust (scripts12/segment_rs)
  branching  branching entropy (Harris 1955; Tanaka-Ishii 2005): a boundary where the
             summed forward and backward successor entropy has a local maximum
An utterance is a run of words on one written line with no `brk` inside; utterance ends
are given to both segmenters, interior boundaries are scored.
A boundary set is a set of cut positions b (1 <= b <= n-1: a cut after unit b-1)."""
import math
import os
import subprocess
from collections import Counter, defaultdict

from .common import RESULTS12, SCRIPTS12
from .tokens_ops import segments

BIN = SCRIPTS12 / "segment_rs" / "target" / "release" / "segment_rs"
IO = RESULTS12 / "seg_io"
DP_DEFAULT = dict(iters=300, alpha=20.0, p_stop=0.5)


def utterances(tokens):
    """-> (list of unit lists, list of gold boundary sets, list of token-index lists)."""
    units, gold, idxs = [], [], []
    for seg in segments(tokens):
        u, g = [], set()
        for i in seg:
            u.extend(tokens[i]["u"])
            g.add(len(u))
        g.discard(len(u))
        units.append(u)
        gold.append(g)
        idxs.append(seg)
    return units, gold, idxs


def run_dp(units, seed=0, tag="x", iters=300, alpha=20.0, p_stop=0.5):
    IO.mkdir(exist_ok=True)
    idx = {}
    fin, fout = IO / f"{tag}_{os.getpid()}.in", IO / f"{tag}_{os.getpid()}.out"
    with open(fin, "w") as f:
        for u in units:
            f.write(" ".join(str(idx.setdefault(x, len(idx))) for x in u) + "\n")
    subprocess.run([str(BIN), str(fin), str(fout), str(iters), str(seed + 1), str(alpha),
                    str(p_stop)], check=True)
    pred = []
    with open(fout) as f:
        for line in f:
            b, s = set(), 0
            for n in line.split():
                s += int(n)
                b.add(s)
            b.discard(s)
            pred.append(b)
    fin.unlink()
    fout.unlink()
    assert len(pred) == len(units)
    return pred


def _succ_entropy(units, order, reverse):
    """H(next unit | preceding `order` units) per context, from the corpus itself."""
    ctx = defaultdict(Counter)
    for u in units:
        s = u[::-1] if reverse else u
        for i in range(order, len(s)):
            ctx[tuple(s[i - order:i])][s[i]] += 1
    H = {}
    for c, cnt in ctx.items():
        n = sum(cnt.values())
        H[c] = -sum(v / n * math.log2(v / n) for v in cnt.values())
    return H


def run_branching(units, orders=(1, 2, 3)):
    """Score at cut b = mean over orders of [H(next | left context) + H(prev | right
    context)]; a boundary where the score is a strict local maximum along the utterance."""
    fw = {o: _succ_entropy(units, o, False) for o in orders}
    bw = {o: _succ_entropy(units, o, True) for o in orders}
    pred = []
    for u in units:
        n = len(u)
        sc = [0.0] * (n + 1)
        for b in range(1, n):
            tot = k = 0
            for o in orders:
                if b - o >= 0 and tuple(u[b - o:b]) in fw[o]:
                    tot += fw[o][tuple(u[b - o:b])]
                    k += 1
                if b + o <= n and tuple(u[b:b + o][::-1]) in bw[o]:
                    tot += bw[o][tuple(u[b:b + o][::-1])]
                    k += 1
            sc[b] = tot / k if k else 0.0
        pred.append({b for b in range(1, n)
                     if sc[b] > (sc[b - 1] if b > 1 else -1) and sc[b] > (sc[b + 1] if b < n - 1 else -1)})
    return pred


def score(pred, gold, shift=0):
    """Boundary precision, recall, F1 over interior cuts; shift moves the gold cuts."""
    tp = np_ = ng = 0
    for p, g in zip(pred, gold):
        if shift:
            g = {b + shift for b in g}
        tp += len(p & g)
        np_ += len(p)
        ng += len(g)
    pr = tp / np_ if np_ else 0.0
    rc = tp / ng if ng else 0.0
    return {"p": pr, "r": rc, "f": 2 * pr * rc / (pr + rc) if pr + rc else 0.0,
            "n_pred": np_, "n_gold": ng}


def token_f(pred, gold):
    """Share of written words recovered exactly (both edges and no cut inside)."""
    hit = ng = npd = 0
    for p, g in zip(pred, gold):
        def spans(b):
            e = sorted(b)
            return set(zip([0] + e, e + [10 ** 9]))
        sp, sg = spans(p), spans(g)
        hit += len(sp & sg)
        ng += len(sg)
        npd += len(sp)
    pr, rc = hit / npd, hit / ng
    return 2 * pr * rc / (pr + rc) if pr + rc else 0.0


def recall_by_flag(pred, tokens, idxs, flag_fn):
    """Recall of written spaces split by a per-space flag (flag_fn(token) on the token
    to the LEFT of the space) -> {flag: (hits, n)}."""
    out = defaultdict(lambda: [0, 0])
    for p, seg in zip(pred, idxs):
        pos = 0
        for i in seg[:-1]:
            pos += len(tokens[i]["u"])
            k = flag_fn(tokens[i])
            out[k][1] += 1
            out[k][0] += pos in p
    return {k: {"hits": v[0], "n": v[1], "recall": v[0] / v[1] if v[1] else None}
            for k, v in out.items()}
