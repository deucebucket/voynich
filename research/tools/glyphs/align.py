"""Agreement of the automatic transcription with a reference transcription.

The automatic transcription is a sequence of class ids per line; the reference is a sequence of
transcription units per line.  Nobody says which class is which unit, and the two sides need not
cut the line into the same number of pieces, so the correspondence is learned:

  many-to-many alignment (hard EM over a joint multinomial of alignment operations, as in
  grapheme-to-phoneme aligners).  Operations: 1 class : 1 unit, 1 : 2 (the image merges two
  units), 2 : 1 (the image splits one unit), 1 : 0 (image piece with no unit), 0 : 1 (unit with
  no image piece).  The word boundary is an ordinary symbol on both sides.

Reported:
  * class -> unit table, purity per class, the classes of each unit;
  * held-out character error: the class -> unit map is learned on some pages and used to decode
    the other pages; edit distance to the reference / reference length;
  * the same after the reference lines are permuted among the lines (null): what the aligner
    can fabricate when class and unit are unrelated.
"""
import collections
import math
import random

SP = "_"
OPS = ((1, 1), (1, 0), (0, 1), (1, 2), (2, 1))      # 1:3 was tried: the joint model then overuses it


def flatten(words):
    out = []
    for i, w in enumerate(words):
        if i:
            out.append(SP)
        out += list(w)
    return out


def auto_lines(tr):
    """transcription_auto.json -> {(page, line): [[class id, ...] per word]}"""
    return {(str(pg["page"]), str(ln["line"])): ln["ids"] for pg in tr["pages"] for ln in pg["lines"]}


def _dp(a, b, score, band=0.30, prior=None):
    """Best monotone alignment of sequences a, b.  score(ca, ub) -> log score of one operation.
    Returns the list of operations [(tuple of a items, tuple of b items)]."""
    n, m = len(a), len(b)
    NEG = -1e18
    slack = max(6, int(band * max(n, m)))
    D = [[NEG] * (m + 1) for _ in range(n + 1)]
    B = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0.0
    for i in range(n + 1):
        jc = i * m / max(n, 1)
        for j in range(max(0, int(jc - slack)), min(m, int(jc + slack) + 1) + 1):
            if j > m:
                break
            best, bo = D[i][j], B[i][j]
            for da, db in OPS:
                pi, pj = i - da, j - db
                if pi < 0 or pj < 0:
                    continue
                prev = D[pi][pj]
                if prev <= NEG:
                    continue
                ca, ub = tuple(a[pi:i]), tuple(b[pj:j])
                if da + db > 2 and (SP in ca or SP in ub):
                    continue
                s = prev + score(ca, ub)
                if prior is not None:
                    s += prior(i, j, n, m, da, db)
                if s > best:
                    best, bo = s, (da, db)
            D[i][j], B[i][j] = best, bo
    if D[n][m] <= NEG:                      # band too narrow for very unequal lengths
        return _dp(a, b, score, band=1.0, prior=prior) if band < 1.0 else []
    ops = []
    i, j = n, m
    while i or j:
        da, db = B[i][j]
        ops.append((tuple(a[i - da:i]), tuple(b[j - db:j])))
        i, j = i - da, j - db
    return ops[::-1]


def _init_score(ca, ub):
    if len(ca) == 1 and len(ub) == 1:
        return 0.0 if (ca[0] == SP) == (ub[0] == SP) else -6.0
    if len(ca) + len(ub) == 1:
        return -1.5
    return -1e9                                # no chunks in the first pass


def _init_prior(i, j, n, m, da, db):
    return -8.0 * abs(i / max(n, 1) - j / max(m, 1))


class M2M:
    def __init__(self, alpha=0.1, vocab=5000):
        self.alpha, self.vocab = alpha, vocab
        self.logp, self.unseen = {}, -12.0

    def _fit_counts(self, counts):
        T = sum(counts.values())
        den = math.log(T + self.alpha * self.vocab)
        self.logp = {k: math.log(v + self.alpha) - den for k, v in counts.items()}
        self.unseen = math.log(self.alpha) - den

    def score(self, ca, ub):
        return self.logp.get((ca, ub), self.unseen)

    def align(self, a, b):
        return _dp(a, b, self.score)

    def train(self, pairs, iters=5):
        """pairs: [(auto words, ref words)], each a list of words (lists of symbols)."""
        counts = collections.Counter()
        for aw, rw in pairs:
            if len(aw) == len(rw):             # word counts agree: seed word by word
                for i, (x, y) in enumerate(zip(aw, rw)):
                    if i:
                        counts[((SP,), (SP,))] += 1
                    counts.update(_dp(list(x), list(y), _init_score, band=1.0, prior=_init_prior))
            else:
                counts.update(_dp(flatten(aw), flatten(rw), _init_score, prior=_init_prior))
        self._fit_counts(counts)
        flat = [(flatten(aw), flatten(rw)) for aw, rw in pairs]
        for _ in range(iters):
            counts = collections.Counter()
            for a, b in flat:
                counts.update(self.align(a, b))
            self._fit_counts(counts)
        self.counts = counts
        return self

    def class_labels(self):
        """({class: (best reference chunk, share, n)}, {class: Counter of reference chunks}) from
        the operations in which the class stands alone on the image side."""
        per = collections.defaultdict(collections.Counter)
        for (ca, ub), v in self.counts.items():
            if len(ca) == 1:
                per[ca[0]][ub] += v
        return {c: (cn.most_common(1)[0][0], cn.most_common(1)[0][1] / sum(cn.values()), sum(cn.values())) for c, cn in per.items()}, per

    def decoder(self):
        """Best reference chunk and its log score for every image chunk (1 or 2 classes) seen."""
        best = {}
        for (ca, ub), lp in self.logp.items():
            if ca and (ca not in best or lp > best[ca][1]):
                best[ca] = (ub, lp)
        return best

    def decode(self, words):
        """Most probable reference sequence for an image line: the line is cut into chunks of one
        or two classes (two only where the pair is known as one unit) and each chunk is replaced
        by its best reference chunk."""
        best = getattr(self, "_best", None) or self.decoder()
        self._best = best
        a = flatten(words)
        n = len(a)
        D = [0.0] + [-1e18] * n
        bk = [None] * (n + 1)
        for i in range(1, n + 1):
            for da in (1, 2):
                if i - da < 0:
                    continue
                ca = tuple(a[i - da:i])
                if da == 2 and (ca not in best or SP in ca):
                    continue
                ub, lp = best.get(ca, ((), self.unseen))
                if D[i - da] + lp > D[i]:
                    D[i], bk[i] = D[i - da] + lp, (da, ub)
        out, i = [], n
        while i:
            da, ub = bk[i]
            out[:0] = list(ub)
            i -= da
        return out


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def heldout_error(auto, ref, keys, page_of, folds=2, iters=5, seed=0, ref_train=None):
    """Micro-averaged error of decoding held-out pages.  ref_train: optional {key: ref words} used
    for TRAINING instead of ref (the permuted-reference null)."""
    pages = sorted({page_of(k) for k in keys})
    rng = random.Random(seed)
    rng.shuffle(pages)
    fold = {p: i % folds for i, p in enumerate(pages)}
    err = tot = err_ns = tot_ns = 0
    rt = ref_train or ref
    for f in range(folds):
        tr = [k for k in keys if fold[page_of(k)] != f]
        te = [k for k in keys if fold[page_of(k)] == f]
        if not tr or not te:
            continue
        m = M2M().train([(auto[k], rt[k]) for k in tr], iters=iters)
        for k in te:
            d, r = m.decode(auto[k]), flatten(ref[k])
            err += edit_distance(d, r)
            tot += len(r)
            d2, r2 = [x for x in d if x != SP], [x for x in r if x != SP]
            err_ns += edit_distance(d2, r2)
            tot_ns += len(r2)
    return dict(cer=err / max(tot, 1), cer_no_space=err_ns / max(tot_ns, 1), n_ref=tot)


def _null_job(args):
    auto, ref, keys, folds, iters, seed = args
    rng = random.Random(seed)
    perm = keys[:]
    rng.shuffle(perm)
    rt = {k: ref[p] for k, p in zip(keys, perm)}
    h = heldout_error(auto, ref, keys, lambda k: k[0], folds, iters, seed=0, ref_train=rt)
    m = M2M().train([(auto[k], rt[k]) for k in keys], iters=iters)
    return dict(seed=seed, **h, purity=_tables(m)["summary"]["purity_1to1"])


def _tables(m):
    labels, per = m.class_labels()
    for (ca, ub), v in m.counts.items():       # second piece of a split unit
        if len(ca) == 2:
            per[ca[0]][("(first piece of)",) + ub] += v
            per[ca[1]][("(second piece of)",) + ub] += v
    t11 = collections.defaultdict(collections.Counter)
    chunks = collections.Counter()
    n_ops = collections.Counter()
    for (ca, ub), v in m.counts.items():
        kind = f"{len(ca)}:{len(ub)}"
        if SP in ca or SP in ub:
            kind = "boundary_match" if (ca == (SP,) and ub == (SP,)) else "boundary_other"
        n_ops[kind] += v
        if kind == "1:1":
            t11[ca[0]][ub[0]] += v
        elif kind in ("1:2", "2:1", "1:3"):
            chunks[(" ".join(ca), " ".join(ub))] += v
    tot11 = sum(sum(c.values()) for c in t11.values())
    pur = sum(max(c.values()) for c in t11.values()) / max(tot11, 1)
    classes = {}
    for c, cn in per.items():
        if c == SP:
            continue
        n = sum(cn.values())
        top = cn.most_common(4)
        classes[c] = dict(n=n, label=" ".join(top[0][0]) if top[0][0] else "(none)", share=top[0][1] / n,
                          top=[(" ".join(u) if u else "(none)", v) for u, v in top])
    units = collections.defaultdict(collections.Counter)
    for c, cn in t11.items():
        for u, v in cn.items():
            units[u][c] += v
    for (ca, ub), v in m.counts.items():       # units inside chunks / unmatched units
        if SP in ca or SP in ub:
            continue
        if len(ca) == 0:
            units[ub[0]]["(none)"] += v
        elif len(ub) >= 2:
            for u in ub:
                units[u]["(merged) " + ca[0]] += v
        elif len(ca) == 2:
            units[ub[0]]["(split) " + " ".join(ca)] += v
    unit_tab = {u: dict(n=sum(cn.values()), classes=cn.most_common(8)) for u, cn in units.items()}
    summary = dict(purity_1to1=pur, n_1to1=tot11, ops=dict(n_ops),
                   share_ref_units_1to1=tot11 / max(sum(d["n"] for d in unit_tab.values()), 1))
    return dict(summary=summary, classes=classes, units=unit_tab,
                table={c: dict(cn) for c, cn in t11.items()},
                chunks=[(a, b, v) for (a, b), v in chunks.most_common(60)])


def evaluate(auto, ref, folds=2, iters=5, seed=0, null_seeds=0, pool=None):
    """auto, ref: {(page, line): [[symbols] per word]}.  Only keys present in both are used."""
    keys = sorted(k for k in auto if k in ref and auto[k] and ref[k])
    m = M2M().train([(auto[k], ref[k]) for k in keys], iters=iters)
    res = _tables(m)
    res["summary"].update(n_lines=len(keys), n_pages=len({k[0] for k in keys}),
                          n_auto=sum(len(flatten(auto[k])) for k in keys), n_ref=sum(len(flatten(ref[k])) for k in keys),
                          word_count_equal=sum(len(auto[k]) == len(ref[k]) for k in keys) / max(len(keys), 1))
    res["summary"]["heldout"] = heldout_error(auto, ref, keys, lambda k: k[0], folds, iters, seed)
    if null_seeds:
        jobs = [(auto, ref, keys, folds, iters, 1000 + s) for s in range(null_seeds)]
        out = pool.map(_null_job, jobs) if pool is not None else [_null_job(j) for j in jobs]
        res["null"] = _null_summary(res["summary"], out)
    return res


def _null_summary(summary, out):
    def st(real, vals):
        mu = sum(vals) / len(vals)
        sd = (sum((v - mu) ** 2 for v in vals) / max(len(vals) - 1, 1)) ** 0.5
        return dict(real=real, null_mean=mu, null_sd=sd, z=(real - mu) / sd if sd > 0 else None, ratio=real / mu if mu else None, n_seeds=len(vals))
    return dict(kind="reference lines permuted among the lines before training",
                cer=st(summary["heldout"]["cer"], [o["cer"] for o in out]),
                cer_no_space=st(summary["heldout"]["cer_no_space"], [o["cer_no_space"] for o in out]),
                purity_1to1=st(summary["purity_1to1"], [o["purity"] for o in out]))
