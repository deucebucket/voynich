#!/usr/bin/env python3
"""Round 77 shared code (prereg scripts77/PREREG77_SECTION_SCALING.md).

Cells (section x Currier), equal-size contiguous token windows, the 9 metrics, the lexicon-restricted
form metrics, the bifolium-block label-permutation null, the pair classifier, and the control corpora.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys, json, math, random, pathlib, collections
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
for sub in ("scripts74", "scripts44", "scripts42", "scripts10", "scripts53"):
    sys.path.insert(0, str(BASE / sub))
import common74 as K74  # noqa: E402  (f1_summary, M = lm44)
import lib10 as L  # noqa: E402

RES = BASE / "results77"
RES.mkdir(exist_ok=True)

PREFIX = {"s", "d", "t", "o", "sh"}
STEMS = {"aiin", "ain", "air", "ar", "or", "ol", "shedy", "o"}
FREQ_M = ["hapax", "heaps", "zipf", "top50"]
FORM_M = ["h2", "wlen", "f1"]
LINE_M = ["prefix", "mg"]
ALL_M = FREQ_M + FORM_M + LINE_M
RESTR_M = ["h2", "wlen"]          # recomputed on the lexicon-restricted stream
RESTR_FRAC = 0.40                 # restricted stream length = 0.40 N tokens


# ------------------------------------------------------------------ metrics
def metrics(toks, lines=True, f1=True):
    n = len(toks)
    ws = [t["w"] for t in toks]
    c = collections.Counter(ws)
    out = {}
    out["hapax"] = sum(1 for v in c.values() if v == 1) / len(c)
    # Heaps exponent: V(n) at n = N/10 .. N
    seen, v, curve = set(), 0, []
    pts = {int(round(n * k / 10)) for k in range(1, 11)}
    for i, w in enumerate(ws, 1):
        if w not in seen:
            seen.add(w)
            v += 1
        if i in pts:
            curve.append((i, v))
    xs = np.log([a for a, _ in curve])
    ys = np.log([b for _, b in curve])
    out["heaps"] = float(np.polyfit(xs, ys, 1)[0])
    f = np.array(sorted(c.values(), reverse=True), dtype=float)
    r = min(100, len(f))
    out["zipf"] = float(np.polyfit(np.log(np.arange(1, r + 1)), np.log(f[:r]), 1)[0])
    out["top50"] = float(f[:50].sum() / n)
    out["h2"] = L.H2(toks)
    out["wlen"] = L.mean_word_length(toks)
    if f1:
        out["f1"] = K74.f1_summary([t["u"] for t in toks])["f1"]
    if lines:
        li = [t for t in toks if t.get("li") and not t.get("pi")]
        ok = [1 if (t["u"][0] in PREFIX and "".join(t["u"][1:]) in STEMS) else 0 for t in li if len(t["u"]) >= 1]
        out["prefix"] = float(np.mean(ok)) if ok else float("nan")
        lf = [t for t in toks if t.get("lf")]
        out["mg"] = float(np.mean([1 if t["u"][-1] in ("m", "g") else 0 for t in lf])) if lf else float("nan")
    return out


def restricted(toks, S, nr):
    """h2 and mean word length on the first nr tokens whose type is in S (None if too few)."""
    sub = [t for t in toks if t["w"] in S]
    if len(sub) < nr:
        return None
    sub = sub[:nr]
    return {"h2": L.H2(sub), "wlen": L.mean_word_length(sub)}


# ------------------------------------------------------------------ cells
class Cell:
    """Tokens in manuscript order with page-start offsets, for circular contiguous windows."""
    def __init__(self, toks):
        self.toks = toks
        self.n = len(toks)
        starts, prev = [], object()
        for i, t in enumerate(toks):
            if t["pg"] != prev:
                starts.append(i)
                prev = t["pg"]
        self.starts = starts
        self.counts = collections.Counter(t["w"] for t in toks)

    def window(self, N, rng):
        s = self.starts[rng.randrange(len(self.starts))]
        if s + N <= self.n:
            return self.toks[s:s + N]
        return self.toks[s:] + self.toks[:s + N - self.n]


def shared_lexicon(a, b, mincount=3):
    return {w for w, v in a.counts.items() if v >= mincount and b.counts.get(w, 0) >= mincount}


def draw_metrics(cell, N, d, rng, lines=True, f1=True):
    return [metrics(cell.window(N, rng), lines=lines, f1=f1) for _ in range(d)]


def draw_restricted(cell, S, N, d, rng):
    nr = int(RESTR_FRAC * N)
    out = []
    for _ in range(d):
        r = restricted(cell.window(N, rng), S, nr)
        if r is not None:
            out.append(r)
    return out


# ------------------------------------------------------------------ Voynich cells and units
MIN_CELL_FACTOR = 1.1
TIERS = [1000, 2000, 5000]


def voynich_units():
    """Bifolium units in manuscript order, each with a cell label (majority section x Currier, tokens
    with Currier None take the label of the section's modal Currier language).  Returns (units, cellname)
    where units = list of {"id", "toks", "cell"}."""
    import common42 as C42
    toks = L.load_corpus("voynich_running", version="10b")
    zh = C42.zl_headers()
    pg_order, pg_toks = [], collections.OrderedDict()
    for t in toks:
        pg_toks.setdefault(t["pg"], []).append(t)
    units = collections.OrderedDict()
    for p, tl in pg_toks.items():
        key = ("%s%s" % (zh[p].get("Q"), zh[p].get("B"))) if p in zh else p
        units.setdefault(key, []).extend(tl)
    # modal Currier per section for None tokens
    modal = {}
    for se in {t["se"] for t in toks}:
        cc = collections.Counter(t["cu"] for t in toks if t["se"] == se and t["cu"])
        modal[se] = cc.most_common(1)[0][0] if cc else "A"
    out = []
    for k, tl in units.items():
        cc = collections.Counter((t["se"], t["cu"] or modal[t["se"]]) for t in tl)
        cell = "%s_%s" % cc.most_common(1)[0][0]
        out.append({"id": k, "toks": tl, "cell": cell})
    return out


def cells_from_units(units, label_of):
    d = collections.OrderedDict()
    for u, lab in zip(units, label_of):
        d.setdefault(lab, []).extend(u["toks"])
    return d


def eligible_cells(cell_toks, N):
    return sorted([k for k, v in cell_toks.items() if len(v) >= MIN_CELL_FACTOR * N and k != "other"])


# ------------------------------------------------------------------ block permutation null
def block_perm_labels(labels, b, rng):
    """Group the bifolium sequence into consecutive blocks of b (random offset), permute the blocks'
    label vectors among block positions, keep each block's internal label pattern."""
    n = len(labels)
    off = rng.randrange(b) if b > 1 else 0
    cuts = [0] + list(range(off if off else b, n, b)) + [n]
    cuts = sorted(set(cuts))
    blocks = [labels[cuts[i]:cuts[i + 1]] for i in range(len(cuts) - 1)]
    sizes = collections.defaultdict(list)
    for i, bl in enumerate(blocks):
        sizes[len(bl)].append(i)
    new = [None] * len(blocks)
    for sz, idxs in sizes.items():          # permute only among equal-length blocks (end blocks stay)
        perm = idxs[:]
        rng.shuffle(perm)
        for i, j in zip(idxs, perm):
            new[i] = blocks[j]
    return [x for bl in new for x in bl]


# ------------------------------------------------------------------ classification
def holm(ps, alpha=0.05):
    items = sorted(enumerate(ps), key=lambda kv: kv[1])
    m = len(ps)
    rej = [False] * m
    for rank, (i, p) in enumerate(items):
        if p <= alpha / (m - rank):
            rej[i] = True
        else:
            break
    return rej


def norm_p(z):
    return math.erfc(abs(z) / math.sqrt(2))


def classify(sig, sig_restricted_ok):
    """sig: set of significant metric names (whole draws, Holm); sig_restricted_ok: set of RESTR_M
    metrics still significant on the lexicon-restricted stream.  Returns class string."""
    if not sig:
        return "none"
    form_line = {m for m in sig if m in FORM_M + LINE_M}
    survive = {m for m in form_line if m in LINE_M} | set(sig_restricted_ok)
    if len(form_line) >= 2 and survive:
        return "parameter-like"
    return "genre-like"
