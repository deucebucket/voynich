#!/usr/bin/env python3
"""Round 10 shared library: loaders, glyph tokenizer, metrics, null machinery,
bootstrap CIs and positive-control helpers.  Every round-10 script imports this.

    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import lib10 as L
    voy = L.load_corpus("voynich_running")
    res = L.null_dist(L.next_word_cond_entropy, voy, "within_page", n_seeds=30)

TOKEN FORMAT (one dict per word token, identical keys for every corpus)
    w    word string (lowercase)
    u    list of units (EVA glyphs for Voynich, letters for the language controls)
    pg   page id          ln   line id (unique across the corpus)
    li   line-initial     lf   line-final      pi   paragraph-initial
    brk  True if the adjacency (previous token -> this token) must NOT be used:
         something was removed between them (a dropped non-[a-z] token, or, in
         voynich_running, a label/circle/radius token).  Always False for controls.
    cu   Currier language (A/B/None)   hd  hand   se  section      (None for controls)
  Voynich-only extras
    sa   space_after certainty ("certain" / "uncertain" / None = line end)
    lt   line type (paragraph / label / circle / radius)   loc  locus type (e.g. "+P0")
    par  paragraph id      ok  True if the raw word is pure [a-z] (voynich_raw keeps
         ok=False records, with u=None; the other views contain only ok=True)
  Language-control extras (natural segmentation, kept next to the pseudo one)
    npg  natural page (Bede/Caesar chapter, Dante canto, Decameron novella)
    nln  natural line (sentence, or verse for Dante)   nli/nlf  natural line-initial/final
    npi  natural paragraph-initial (HTML paragraph, or terzina for Dante)
  For the language controls pg/ln/li/lf/pi hold the PSEUDO segmentation: the page and
  line skeleton of the Voynich running text (pages taken in a seeded random order), so
  that words-per-line, lines-per-page and the token count are identical to
  voynich_running.  Use `load_corpus(name, seg="natural")` to swap the natural
  segmentation into pg/ln/li/lf/pi.

CORPORA in data10/corpora10.json
    voynich_raw      all 39,018 transcription records, including the 253 non-[a-z] ones
    voynich_all      the 38,765 pure-[a-z] tokens (round 1's corpus), every locus type
    voynich_running  paragraph text only (labels, circles, radii removed)
    latin_bede, latin_caesar, italian_dante, italian_prose

ADJACENCY RULE used by every word-pair metric here: tokens i and i+d form a pair only
if they are on the same page (or same line with within="line") and no `brk` flag lies
in (i, i+d].  Nothing in this library bridges a dropped token.

LATIN ORTHOGRAPHY: corpora keep the letters of their source edition.  The Bede edition
writes u for both u and v; the Caesar edition distinguishes u and v.  Nothing is merged
silently.  For any cross-text work (train on one, test on the other) call
`fold_latin_uv` on BOTH corpora (v->u, j->i) or load with `latin_fold=True`.
"""
import collections
import functools
import json
import math
import pathlib
import random
import re

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA10 = BASE / "data10"
RESULTS10 = BASE / "results10"
CORPORA_FILE = DATA10 / "corpora10.json"
# Versioned corpus files.  version=None is the original round-10 corpus (default, unchanged).
# "10b" (issue #103/#92 fix, scripts10/02_build_corpora10b.py): words with @-codes kept, rare
# glyphs as single units "@132", cph/cfh multi-glyph units.  Controls are byte-identical.
CORPORA_FILES = {None: CORPORA_FILE, "10": CORPORA_FILE, "10b": DATA10 / "corpora10b.json"}
FULL_TEXTS_FILE = DATA10 / "full_texts10.json"

LANGUAGE_CORPORA = ["latin_bede", "latin_caesar", "italian_dante", "italian_prose"]
VOYNICH_VIEWS = ["voynich_raw", "voynich_all", "voynich_running"]

# --------------------------------------------------------------------------
# Glyph tokenizer (round 1 definition, scripts/01_build_corpus.py)
# --------------------------------------------------------------------------
MULTI = ["cth", "ckh", "tch", "pch", "fch", "dch", "sch", "ch", "sh", "qo"]
# Version "10b": adds the p/f bench gallows cph, cfh (issue #92)
MULTI_B = ["cth", "ckh", "cph", "cfh", "tch", "pch", "fch", "dch", "sch", "ch", "sh", "qo"]
_RARE = re.compile(r"(@\d+;|')")


def tokenize(word, version=None):
    """Greedy longest match over the EVA multi-letter glyphs, in the order of MULTI.

    version="10b": MULTI_B, and ZL rare-glyph codes "@132;" become single units "@132"
    (the glyphs between split-gallows halves are tokenized as ordinary glyphs); the ZL
    apostrophe (a pen-stroke mark of unknown value) is its own unit "'".
    Default (None) is the unchanged round-10 tokenizer."""
    if version == "10b":
        out = []
        for part in _RARE.split(word):
            if not part:
                continue
            out.extend([part[:-1] if part[0] == "@" else part] if part[0] in "@'" else _greedy(part, MULTI_B))
        return out
    return _greedy(word, MULTI)


def _greedy(word, multi):
    glyphs, i = [], 0
    while i < len(word):
        m = next((m for m in multi if word.startswith(m, i)), None)
        if m:
            glyphs.append(m)
            i += len(m)
        else:
            glyphs.append(word[i])
            i += 1
    return glyphs


# --------------------------------------------------------------------------
# Loaders
# --------------------------------------------------------------------------
_CACHE = {}


def load_all(version=None):
    """The raw content of data10/corpora10.json (version=None) or corpora10b.json (version="10b"):
    {"meta": {...}, "corpora": {name: {"tokens": [...]}}}."""
    key = "all" if version in (None, "10") else "all_" + str(version)
    if key not in _CACHE:
        with open(CORPORA_FILES[version]) as f:
            _CACHE[key] = json.load(f)
    return _CACHE[key]


def load_corpus(name, seg="pseudo", latin_fold=False, version=None):
    """Return a fresh token list (dict copies, safe to mutate).

    seg="pseudo"  (default) language controls carry the Voynich-matched page/line skeleton.
    seg="natural" language controls carry sentence/verse lines and chapter/canto pages.
    latin_fold    apply v->u, j->i to w and u (see module docstring).
    Voynich views ignore both options.
    version=None  round-10 corpus; version="10b" corrected Voynich views (see CORPORA_FILES).
    Pass the same version to merge_uncertain_spaces for 10b tokens.
    """
    toks = [dict(t) for t in load_all(version)["corpora"][name]["tokens"]]
    if name in LANGUAGE_CORPORA and seg == "natural":
        for t in toks:
            t["pg"], t["ln"], t["li"], t["lf"], t["pi"] = t["npg"], t["nln"], t["nli"], t["nlf"], t["npi"]
    elif seg not in ("pseudo", "natural"):
        raise ValueError(seg)
    if latin_fold:
        toks = fold_latin_uv(toks)
    return toks


def load_meta(version=None):
    return load_all(version)["meta"]


def load_full_text(name):
    """Full cleaned control text (not truncated), natural segmentation only:
    list of lines, each {"pg": natural page, "pi": paragraph-initial, "w": [words]}.
    For solver training, where more text is better than a matched token count."""
    if "full" not in _CACHE:
        with open(FULL_TEXTS_FILE) as f:
            _CACHE["full"] = json.load(f)
    return _CACHE["full"][name]


def fold_latin_uv(tokens):
    """Copy of tokens with v->u and j->i in w and u.  Apply to both Latin texts or to neither."""
    out = []
    for t in tokens:
        t = dict(t)
        w = t["w"].replace("v", "u").replace("j", "i")
        t["w"], t["u"] = w, list(w)
        out.append(t)
    return out


def merge_uncertain_spaces(tokens, version=None):
    """Voynich only: join each token whose space_after is "uncertain" with the following
    token on the same line (the transcription's 'comma' spaces read as no space).
    The merged token keeps the first token's metadata; units are re-tokenized."""
    out, i, n = [], 0, len(tokens)
    while i < n:
        t = dict(tokens[i])
        j = i
        while (tokens[j].get("sa") == "uncertain" and j + 1 < n
               and tokens[j + 1]["ln"] == t["ln"] and not tokens[j + 1].get("brk")):
            j += 1
            t["w"] += tokens[j]["w"]
        if j > i:
            t["u"] = tokenize(t["w"], version)
            t["lf"] = tokens[j]["lf"]
            t["sa"] = tokens[j].get("sa")
        out.append(t)
        i = j + 1
    return out


# --------------------------------------------------------------------------
# Structure helpers
# --------------------------------------------------------------------------
def groups(tokens, key):
    """Maximal runs of consecutive tokens sharing tokens[i][key] -> list of index lists."""
    out, cur, curid = [], [], object()
    for i, t in enumerate(tokens):
        if t[key] != curid:
            if cur:
                out.append(cur)
            cur, curid = [], t[key]
        cur.append(i)
    if cur:
        out.append(cur)
    return out


def line_units(tokens):
    return groups(tokens, "ln")


def page_units(tokens):
    return groups(tokens, "pg")


def _run_ids(tokens, key):
    ids = np.zeros(len(tokens), dtype=np.int64)
    k, prev = -1, object()
    for i, t in enumerate(tokens):
        if t[key] != prev:
            k += 1
            prev = t[key]
        ids[i] = k
    return ids


def pair_mask(tokens, d=1, within="page"):
    """Boolean array m of length n-d: m[i] is True iff (i, i+d) is a usable word pair.
    within: "page" (default), "line", or "stream" (only brk flags break adjacency)."""
    n = len(tokens)
    if n <= d:
        return np.zeros(0, dtype=bool)
    brk = np.array([bool(t.get("brk")) for t in tokens], dtype=np.int64)
    cb = np.cumsum(brk)
    m = (cb[d:] - cb[:-d]) == 0
    if within in ("page", "line"):
        g = _run_ids(tokens, "pg" if within == "page" else "ln")
        m &= g[d:] == g[:-d]
    elif within != "stream":
        raise ValueError(within)
    return m


def word_ids(tokens):
    idx = {}
    return np.array([idx.setdefault(t["w"], len(idx)) for t in tokens], dtype=np.int64), idx


def unit_stream(tokens, boundary=False):
    """All units concatenated in token order.  boundary=False is the round 1 definition
    (no word separator).  boundary=True inserts a '_' symbol after every word."""
    s = []
    for t in tokens:
        s.extend(t["u"])
        if boundary:
            s.append("_")
    return s


# --------------------------------------------------------------------------
# Entropy primitives
# --------------------------------------------------------------------------
def _H_counts(c):
    c = np.asarray(c, dtype=np.float64)
    c = c[c > 0]
    n = c.sum()
    if n == 0:
        return 0.0
    return float(math.log2(n) - (c * np.log2(c)).sum() / n)


def _encode(seq):
    idx = {}
    return np.array([idx.setdefault(x, len(idx)) for x in seq], dtype=np.int64), len(idx)


def unigram_entropy(seq):
    """Plug-in H1 in bits (round 1 definition)."""
    a, _ = _encode(seq)
    return _H_counts(np.bincount(a)) if len(a) else 0.0


def bigram_conditional_entropy(seq):
    """Plug-in H(X2|X1) over adjacent symbols; numerically identical to
    scripts/vstats.py:bigram_conditional_entropy."""
    a, k = _encode(seq)
    if len(a) < 2:
        return 0.0
    pc = a[:-1] * k + a[1:]
    return _H_counts(np.unique(pc, return_counts=True)[1]) - _H_counts(np.bincount(a[:-1]))


def trigram_conditional_entropy(seq):
    """Plug-in H(X3|X1X2); identical to scripts/vstats.py:trigram_conditional_entropy
    (the conditioning pair counts run over all n-1 pairs, as in round 1)."""
    a, k = _encode(seq)
    if len(a) < 3:
        return 0.0
    pc = a[:-1] * k + a[1:]
    up, cp = np.unique(pc, return_counts=True)
    tc = pc[:-1] * k + a[2:]
    ut, ct = np.unique(tc, return_counts=True)
    denom = cp[np.searchsorted(up, ut // k)]
    n = ct.sum()
    return float(-(ct / n * np.log2(ct / denom)).sum())


def H1(tokens, boundary=False):
    return unigram_entropy(unit_stream(tokens, boundary))


def H2(tokens, boundary=False):
    return bigram_conditional_entropy(unit_stream(tokens, boundary))


def H3(tokens, boundary=False):
    return trigram_conditional_entropy(unit_stream(tokens, boundary))


# --------------------------------------------------------------------------
# Word-level metrics
# --------------------------------------------------------------------------
def word_length_distribution(tokens):
    """{length in units: count}."""
    return dict(sorted(collections.Counter(len(t["u"]) for t in tokens).items()))


def mean_word_length(tokens):
    return sum(len(t["u"]) for t in tokens) / max(1, len(tokens))


def type_token_ratio(tokens):
    """Types / tokens.  Depends on N: compare only corpora of equal token count
    (all round-10 controls are cut to the voynich_running count)."""
    return len({t["w"] for t in tokens}) / max(1, len(tokens))


def hapax_share(tokens):
    """Share of types that occur once."""
    c = collections.Counter(t["w"] for t in tokens)
    return sum(1 for v in c.values() if v == 1) / max(1, len(c))


def one_edit(a, b):
    """True iff unit sequences a and b differ by exactly one substitution, insertion or
    deletion (round 1 / common4 definition; identical words are False)."""
    if a == b:
        return False
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = j = edits = 0
    while i < la and j < lb:
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            j += 1
            edits += 1
            if edits > 1:
                return False
    return True


def one_edit_adjacent_rate(tokens, within="page"):
    """Share of usable adjacent word pairs whose unit sequences are one edit apart."""
    m = pair_mask(tokens, 1, within)
    idx = np.nonzero(m)[0]
    if len(idx) == 0:
        return 0.0
    return sum(1 for i in idx if one_edit(tokens[i]["u"], tokens[i + 1]["u"])) / len(idx)


def adjacent_identical_rate(tokens, within="page"):
    m = pair_mask(tokens, 1, within)
    w, _ = word_ids(tokens)
    return float((w[:-1][m] == w[1:][m]).mean()) if m.any() else 0.0


def _pair_codes(tokens, d, within, top_k=None):
    w, idx = word_ids(tokens)
    v = len(idx)
    if top_k is not None and top_k < v:
        counts = np.bincount(w, minlength=v)
        order = np.argsort(-counts, kind="stable")
        remap = np.full(v, top_k, dtype=np.int64)
        remap[order[:top_k]] = np.arange(top_k)
        w, v = remap[w], top_k + 1
    m = pair_mask(tokens, d, within)
    x, y = w[:-d][m], w[d:][m]
    return x, y, v


def repeated_bigram_share(tokens, within="page"):
    """Share of usable adjacent word-pair tokens whose (w1, w2) type occurs more than
    once (same definition as common4.stream_metrics 'repeated_bigram_rate')."""
    x, y, v = _pair_codes(tokens, 1, within)
    if len(x) == 0:
        return 0.0
    c = np.unique(x * v + y, return_counts=True)[1]
    return float(c[c > 1].sum() / c.sum())


def word_mi(tokens, d=1, within="page", top_k=None):
    """Plug-in mutual information (bits) between the words at positions i and i+d, over
    usable pairs.

    top_k=None  full vocabulary.  With ~8k word types and ~35k pairs the plug-in value
                is dominated by a positive finite-sample bias (several bits) and mostly
                counts repeated pair types, so the raw number is NOT interpretable.
    top_k=K     the K most frequent word types keep their identity, all others become
                one class OTHER.  With K=50 the table has 51*51 cells for ~30k pairs
                and the bias is ~0.06 bits; this is the version to use for decay fits.

    Either way, read the excess over a shuffle null (null_dist / mi_excess_profile): a
    word shuffle keeps the pair count and the frequency spectrum, hence the same bias.
    """
    x, y, v = _pair_codes(tokens, d, within, top_k)
    if len(x) == 0:
        return 0.0
    hx = _H_counts(np.unique(x, return_counts=True)[1])
    hy = _H_counts(np.unique(y, return_counts=True)[1])
    hxy = _H_counts(np.unique(x * v + y, return_counts=True)[1])
    return hx + hy - hxy


def word_mi_profile(tokens, dmax=20, within="page", top_k=None):
    """{d: plug-in MI} for d = 1..dmax (see word_mi for the bias warning).  Use
    `mi_excess_profile` for the shuffle-corrected curve needed by decay-model fits."""
    return {d: word_mi(tokens, d, within, top_k) for d in range(1, dmax + 1)}


def next_word_cond_entropy(tokens, within="page", direction="next"):
    """NON-SATURATING replacement for 'median neighbor diversity'.

    Definition: plug-in conditional entropy H(W[i+1] | W[i]) in bits over all usable
    adjacent word pairs (direction="prev" gives H(W[i] | W[i+1])).

    Why this replaces the old metric.  The old headline number was the median, over
    word types with count >= 5, of (distinct neighbors / neighbor observations).  It
    has a hard ceiling at 1.0 that the data sit on: a within-page shuffle of Voynich
    scores exactly 1.000, the real text 0.972, and merely joining the transcription's
    uncertain spaces moves the real text to 1.000.  A median of a bounded ratio that
    is at its bound for half the types cannot separate anything from its own null.
    It also discards every pair whose word has count < 5 and weights the word 'daiin'
    the same as a word seen five times.

    The conditional entropy is measured in bits, has no ceiling the data can reach
    (its upper bound is the word entropy, ~10 bits; text sits around 3 to 5), uses
    every pair, weights contexts by how often they occur, and moves continuously when
    words are merged or split.

    Bias handling.  The plug-in estimate is biased low when most contexts are rare (a
    context seen once contributes 0 bits), so the raw value depends on token count and
    on the frequency spectrum.  Analytic corrections (Miller-Madow, Chao-Shen) are
    unreliable here because most contexts have one to three observations.  The library
    therefore controls the bias by design instead:
      1. equal size: every control corpus is cut to exactly the voynich_running token
         count with the same page/line skeleton, so pair counts are equal;
         `equal_size_windows` gives equal-size subsamples for any other comparison;
      2. lift over own shuffle: a word shuffle keeps the corpus's frequency spectrum
         and pair count, so it has the same bias.  `null_dist` reports real, null mean,
         sd, z and ratio; the difference null_mean - real is the next-word information
         (it equals the shuffle-corrected MI at distance 1).
    Read the ratio or the difference against the corpus's own null, never the raw value
    across corpora of different size.
    """
    x, y, v = _pair_codes(tokens, 1, within)
    if len(x) == 0:
        return 0.0
    hxy = _H_counts(np.unique(x * v + y, return_counts=True)[1])
    cond = x if direction == "next" else y
    return hxy - _H_counts(np.unique(cond, return_counts=True)[1])


def legacy_neighbor_diversity_median(tokens, min_count=5, within="page"):
    """LEGACY, saturating; kept only to reproduce rounds 2-9.  Median over types with
    count >= min_count of (left_div + right_div)/2, div = distinct neighbors / neighbor
    observations (scripts2/11_behavioral.py, scripts4/common4.py).  Do not use as a
    headline number: see next_word_cond_entropy."""
    w, idx = word_ids(tokens)
    m = pair_mask(tokens, 1, within)
    x, y = w[:-1][m], w[1:][m]
    counts = np.bincount(w, minlength=len(idx))
    right_set, left_set = collections.defaultdict(set), collections.defaultdict(set)
    right_obs, left_obs = collections.Counter(), collections.Counter()
    for a, b in zip(x.tolist(), y.tolist()):
        right_obs[a] += 1
        right_set[a].add(b)
        left_obs[b] += 1
        left_set[b].add(a)
    divs = []
    for t in range(len(idx)):
        if counts[t] < min_count:
            continue
        ld = len(left_set[t]) / left_obs[t] if left_obs[t] else 0.0
        rd = len(right_set[t]) / right_obs[t] if right_obs[t] else 0.0
        divs.append((ld + rd) / 2)
    return float(np.median(divs)) if divs else 0.0


MI_TOP_K = 50


def metric_suite(tokens, dmax=20, within="page"):
    """Flat {name: float} of every scalar round-10 metric.  Usable directly as a
    stat_fn for null_dist / page_block_bootstrap_ci.  mi_dXX is the full-vocabulary
    plug-in MI at distance XX, mi50_dXX the top-50-classes version (see word_mi)."""
    out = {
        "H1": H1(tokens), "H2": H2(tokens), "H3": H3(tokens),
        "mean_word_len": mean_word_length(tokens),
        "type_token_ratio": type_token_ratio(tokens),
        "one_edit_adjacent_rate": one_edit_adjacent_rate(tokens, within),
        "repeated_bigram_share": repeated_bigram_share(tokens, within),
        "next_word_cond_entropy": next_word_cond_entropy(tokens, within),
        "legacy_neighbor_div_median": legacy_neighbor_diversity_median(tokens, 5, within),
    }
    for d, v in word_mi_profile(tokens, dmax, within).items():
        out[f"mi_d{d:02d}"] = v
    for d, v in word_mi_profile(tokens, dmax, within, top_k=MI_TOP_K).items():
        out[f"mi{MI_TOP_K}_d{d:02d}"] = v
    return out


def equal_size_windows(tokens, n, k=10, seed=0):
    """k contiguous windows of exactly n tokens with seeded random starts, for
    equal-size comparison of size-dependent statistics (TTR, conditional entropy)."""
    if len(tokens) < n:
        raise ValueError(f"corpus has {len(tokens)} tokens, need {n}")
    rng = random.Random(seed)
    return [tokens[s:s + n] for s in (rng.randrange(0, len(tokens) - n + 1) for _ in range(k))]


# --------------------------------------------------------------------------
# Null machinery
# --------------------------------------------------------------------------
NULL_KINDS = ("within_line", "within_page", "global", "glyph_within_word")


def shuffle_tokens(tokens, kind, seed):
    """Seeded shuffle.  Positions and all metadata stay in place; only (w, u) move.
      within_line        permute words among the tokens of each line
      within_page        permute words among the tokens of each page
      global             permute words over the whole corpus
      glyph_within_word  permute the units inside every word (word order untouched)
    """
    rng = random.Random(seed)
    out = [dict(t) for t in tokens]
    if kind == "glyph_within_word":
        for t in out:
            u = list(t["u"])
            rng.shuffle(u)
            t["u"], t["w"] = u, "".join(u)
        return out
    if kind == "within_line":
        blocks = groups(tokens, "ln")
    elif kind == "within_page":
        blocks = groups(tokens, "pg")
    elif kind == "global":
        blocks = [list(range(len(tokens)))]
    else:
        raise ValueError(kind)
    for idxs in blocks:
        perm = idxs[:]
        rng.shuffle(perm)
        for i, j in zip(idxs, perm):
            out[i]["w"], out[i]["u"] = tokens[j]["w"], tokens[j]["u"]
    return out


def _as_dict(v):
    return v if isinstance(v, dict) else {"value": v}


def _null_worker(args):
    stat_fn, tokens, kind, seed = args
    return _as_dict(stat_fn(shuffle_tokens(tokens, kind, seed)))


def _summ(real, vals):
    vals = np.asarray(vals, dtype=np.float64)
    mean = float(vals.mean())
    sd = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
    return {
        "real": float(real), "null_mean": mean, "null_sd": sd,
        "z": (float(real) - mean) / sd if sd > 1e-12 else None,
        "ratio": float(real) / mean if abs(mean) > 1e-12 else None,
        "diff": float(real) - mean,
        "null_min": float(vals.min()), "null_max": float(vals.max()),
    }


def null_dist(stat_fn, corpus, kind, n_seeds=30, seed0=1000, pool=None, keep_values=False):
    """Compare a statistic with its distribution under a shuffle null.

    stat_fn  tokens -> float, or tokens -> {name: float}
    corpus   token list
    kind     one of NULL_KINDS
    n_seeds  number of shuffles; seeds are seed0, seed0+1, ... (fixed, reproducible)
    pool     optional multiprocessing.Pool (stat_fn must then be a module-level function)

    Returns {real, null_mean, null_sd, z, ratio, diff, null_min, null_max, kind,
    n_seeds} where ratio = real / null_mean is the 'lift over own shuffle' and
    z = (real - null_mean) / null_sd (None if the null does not vary, e.g. a statistic
    the shuffle cannot change).  If stat_fn returns a dict, the result is
    {name: {...}} with the same fields per name.
    """
    real = stat_fn(corpus)
    jobs = [(stat_fn, corpus, kind, seed0 + s) for s in range(n_seeds)]
    rows = pool.map(_null_worker, jobs) if pool is not None else [_null_worker(j) for j in jobs]
    out = {}
    for k, rv in _as_dict(real).items():
        vals = [r[k] for r in rows]
        s = _summ(rv, vals)
        s.update({"kind": kind, "n_seeds": n_seeds})
        if keep_values:
            s["null_values"] = [float(v) for v in vals]
        out[k] = s
    return out if isinstance(real, dict) else out["value"]


def _mi_profile_fn(tokens, dmax=20, within="page", top_k=MI_TOP_K):
    return {f"d{d}": v for d, v in word_mi_profile(tokens, dmax, within, top_k).items()}


def mi_excess_profile(tokens, kind="within_page", dmax=20, n_seeds=30, seed0=1000, within="page",
                      top_k=MI_TOP_K, pool=None):
    """Shuffle-corrected word MI by distance: {d: {real, null_mean, null_sd, z, diff, ...}}.
    `diff` (bits above the null) is the curve to fit decay models such as c * 0.90**d.
    Note what each null removes: 'global' also removes page-level vocabulary clustering
    (and changes the marginals of the pairs that fit on a page), 'within_page' removes
    all order inside a page but keeps each page's word bag, 'within_line' keeps each
    line's word bag, so its excess is order within lines only."""
    fn = functools.partial(_mi_profile_fn, dmax=dmax, within=within, top_k=top_k)
    res = null_dist(fn, tokens, kind, n_seeds, seed0, pool)
    return {int(k[1:]): v for k, v in res.items()}


def _resample_pages(tokens, pages, order):
    out = []
    for k, p in enumerate(order):
        for i in pages[p]:
            t = dict(tokens[i])
            t["pg"] = f"{t['pg']}#{k}"
            t["ln"] = f"{t['ln']}#{k}"
            out.append(t)
    return out


def _boot_worker(args):
    stat_fn, tokens, pages, seed = args
    rng = random.Random(seed)
    order = [rng.randrange(len(pages)) for _ in pages]
    return _as_dict(stat_fn(_resample_pages(tokens, pages, order)))


def page_block_bootstrap_ci(stat_fn, corpus, n_boot=200, seed0=5000, alpha=0.05, pool=None):
    """Page-block bootstrap: resample whole pages with replacement (pages stay intact,
    so within-page dependence is preserved; page and line ids are re-labelled so that
    a page drawn twice is never treated as one page).  Percentile CI.

    Returns {point, boot_mean, boot_sd, lo, hi, alpha, n_boot}, or {name: {...}} if
    stat_fn returns a dict.  Caveat: statistics with strong positive finite-sample bias
    (plug-in MI, TTR) are shifted by resampling with replacement; use the bootstrap sd
    as a spread measure for those, and null_dist for testing.
    """
    pages = groups(corpus, "pg")
    point = stat_fn(corpus)
    jobs = [(stat_fn, corpus, pages, seed0 + b) for b in range(n_boot)]
    rows = pool.map(_boot_worker, jobs) if pool is not None else [_boot_worker(j) for j in jobs]
    out = {}
    for k, pv in _as_dict(point).items():
        vals = np.array([r[k] for r in rows], dtype=np.float64)
        out[k] = {
            "point": float(pv), "boot_mean": float(vals.mean()), "boot_sd": float(vals.std(ddof=1)),
            "lo": float(np.quantile(vals, alpha / 2)), "hi": float(np.quantile(vals, 1 - alpha / 2)),
            "alpha": alpha, "n_boot": n_boot,
        }
    return out if isinstance(point, dict) else out["value"]


# --------------------------------------------------------------------------
# Skeletons (page/line layout) and positive-control helpers
# --------------------------------------------------------------------------
META_KEYS = ("pg", "ln", "li", "lf", "pi", "brk", "cu", "hd", "se")


def skeleton_of(tokens):
    """Page/line layout of a token list: [{"pg": id, "lines": [(n_words, par_initial)]}]."""
    pages = []
    for pidx in groups(tokens, "pg"):
        lines = []
        for lidx in groups([tokens[i] for i in pidx], "ln"):
            lines.append((len(lidx), bool(tokens[pidx[lidx[0]]]["pi"])))
        pages.append({"pg": tokens[pidx[0]]["pg"], "lines": lines})
    return pages


def apply_skeleton(records, skeleton, prefix="ps"):
    """Lay word records (dicts with at least w and u) onto a skeleton, in order.
    Output length = min(len(records), skeleton capacity).  Sets pg/ln/li/lf/pi, brk=False.
    Existing keys in the records (npg, nln, src, ...) are kept."""
    out, k = [], 0
    for p, page in enumerate(skeleton):
        for l, (nw, par_init) in enumerate(page["lines"]):
            for j in range(nw):
                if k >= len(records):
                    if out:
                        out[-1]["lf"] = True
                    return out
                t = dict(records[k])
                k += 1
                t.update({"pg": f"{prefix}{p + 1:03d}", "ln": f"{prefix}{p + 1:03d}:{l + 1}",
                          "li": j == 0, "lf": j == nw - 1, "pi": par_init and j == 0, "brk": False})
                for key in ("cu", "hd", "se"):
                    t.setdefault(key, None)
                out.append(t)
    return out


def shuffled_skeleton(skeleton, seed):
    """Seeded permutation of a skeleton's pages (the 'resample' used for pseudo-pages:
    same multiset of line lengths and page sizes, new order)."""
    rng = random.Random(seed)
    s = list(skeleton)
    rng.shuffle(s)
    return s


def substitution_encrypt(tokens, seed=1, alphabet=None):
    """Monoalphabetic substitution over units.  Returns (tokens, key) with key a
    bijection on the unit alphabet (seeded shuffle of the sorted alphabet)."""
    if alphabet is None:
        alphabet = sorted({g for t in tokens for g in t["u"]})
    perm = alphabet[:]
    random.Random(seed).shuffle(perm)
    key = dict(zip(alphabet, perm))
    out = []
    for t in tokens:
        t = dict(t)
        t["u"] = [key[g] for g in t["u"]]
        t["w"] = "".join(t["u"])
        out.append(t)
    return out, key


def interleave(tokens_a, tokens_b, mode="alternating", seed=0, key="ab", run_len=5, p=0.5, skeleton=None):
    """Positive control for two-stream hypotheses: merge two word streams into one.

      alternating  a b a b ...
      running      runs of run_len words: a*run_len, b*run_len, ...
      keyed        the string `key` over {a, b} repeated, e.g. "aabab"
      random       each slot is 'a' with probability p (seeded)

    Words are consumed in order from each source until one runs out.  Each output token
    carries src ('a' or 'b').  The merged stream is laid on `skeleton` (default: the
    skeleton of tokens_a followed by that of tokens_b), so page and line structure are
    well defined and no adjacency is bridged silently.
    """
    rng = random.Random(seed)
    n = len(tokens_a) + len(tokens_b)
    if mode == "alternating":
        pat = lambda i: "ab"[i % 2]
    elif mode == "running":
        pat = lambda i: "ab"[(i // run_len) % 2]
    elif mode == "keyed":
        if not key or set(key) - {"a", "b"}:
            raise ValueError("key must be a non-empty string over 'a' and 'b'")
        pat = lambda i: key[i % len(key)]
    elif mode == "random":
        draws = [("a" if rng.random() < p else "b") for _ in range(n)]
        pat = lambda i: draws[i]
    else:
        raise ValueError(mode)
    ia = ib = 0
    recs = []
    for i in range(n):
        s = pat(i)
        if s == "a":
            if ia >= len(tokens_a):
                break
            t = dict(tokens_a[ia]); ia += 1
        else:
            if ib >= len(tokens_b):
                break
            t = dict(tokens_b[ib]); ib += 1
        t["src"] = s
        recs.append(t)
    if skeleton is None:
        skeleton = skeleton_of(tokens_a) + skeleton_of(tokens_b)
    return apply_skeleton(recs, skeleton, prefix="il")


def boustrophedon(tokens, reverse_units=True, which=1):
    """Boustrophedon encoding: within each page, every second line (line index % 2 ==
    which, counting from 0) is written right to left: its word order is reversed and,
    if reverse_units, the units inside each word too.  Metadata stays in place."""
    out = [dict(t) for t in tokens]
    for pidx in groups(tokens, "pg"):
        lines = groups([tokens[i] for i in pidx], "ln")
        for k, lidx in enumerate(lines):
            if k % 2 != which:
                continue
            idxs = [pidx[j] for j in lidx]
            for i, j in zip(idxs, reversed(idxs)):
                u = list(tokens[j]["u"])
                if reverse_units:
                    u.reverse()
                out[i]["u"], out[i]["w"] = u, "".join(u)
    return out


def ludling(tokens, fn):
    """Per-word transform hook.  fn(units: list) -> list of units.  Word order and
    metadata are untouched; w is rebuilt from the new units."""
    out = []
    for t in tokens:
        t = dict(t)
        t["u"] = list(fn(list(t["u"])))
        t["w"] = "".join(t["u"])
        out.append(t)
    return out


def pig_latin_units(units, vowels=frozenset("aeiouy"), suffix=("a", "y")):
    """Example ludling: move the initial consonant cluster to the end and add a suffix."""
    k = 0
    while k < len(units) and units[k] not in vowels:
        k += 1
    return units[k:] + units[:k] + list(suffix)


def reverse_units(units):
    """Example ludling: reverse the units of the word."""
    return units[::-1]
