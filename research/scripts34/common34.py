#!/usr/bin/env python3
"""Round 34 shared code: corpora, sign-class definitions, the positive-control log
simulator, and the P1-P4 statistics (prereg scripts34/PREREG34_TIME_AND_VALUE.md).

Corpora (all with the voynich_running token format, lib10 corpus "10b"):
  voynich   voynich_running (paragraph text), Currier A / B splits from `cu`
  sim       positive-control log: voynich_running metadata (pages, lines, sections,
            Currier) with every word replaced by a simulated log entry (see sim_log)
  timm      Timm-style self-citation fake on voynich_running (scripts23/sf23/nulls.py)
  bede      latin_bede (pseudo segmentation = Voynich skeleton)
  italian   italian_prose (pseudo segmentation)
For the language controls (no Currier) the "A" and "B" cells are the first 32.8% of
pages and the rest (the Voynich A:B token share), so every P2/P3 "both A and B" rule
has a matched pair of cells.

Sign roles.  Voynich, sim and Timm use the EVA glyph roles directly:
  value signs V  = gallows k t p f, their bench/pedestal forms tch pch fch, the bench
                   ch sh, the bench gallows cth ckh cph cfh, and dch sch
  time marker    = word whose first unit is qo (primary); o-initial (secondary)
Language controls ("letter in the same slot"): rank matching.  Each Voynich value sign
is replaced by the control letter at the same unit-frequency rank; the time-marker
initial by the control letter at the same word-initial-frequency rank.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, math, json, random, pathlib, collections
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
sys.path.insert(0, str(BASE / "scripts23"))
import lib10 as L  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402

RES = BASE / "results34"
RES.mkdir(exist_ok=True)
VERSION = "10b"
SEED = 34
N_PERM = 1000
A_SHARE = 11336 / (11336 + 23184)

V_UNITS = ["k", "t", "p", "f", "tch", "pch", "fch", "ch", "sh",
           "cth", "ckh", "cph", "cfh", "dch", "sch"]
SKY = {"stars", "astronomical", "cosmological", "zodiac"}


# ------------------------------------------------------------------ helpers
def ranked_units(tokens):
    c = collections.Counter(g for t in tokens for g in t["u"]
                            if not g.startswith("@") and g != "'")
    return [g for g, _ in c.most_common()]


def ranked_initials(tokens):
    c = collections.Counter(t["u"][0] for t in tokens if t["u"])
    return [g for g, _ in c.most_common()]


_VOY = None


def voynich():
    global _VOY
    if _VOY is None:
        _VOY = L.load_corpus("voynich_running", version=VERSION)
    return _VOY


def roles_for(name, tokens):
    """{'V': set, 'tm': unit, 'tm2': unit, 'map': {voy: control}}"""
    if name in ("voynich", "sim", "timm") or name.startswith("sim"):
        return {"V": set(V_UNITS), "tm": "qo", "tm2": "o", "map": None}
    vr, cr = ranked_units(voynich()), ranked_units(tokens)
    vi, ci = ranked_initials(voynich()), ranked_initials(tokens)
    m = {}
    for g in V_UNITS:
        r = vr.index(g)
        if r < len(cr):
            m[g] = cr[r]
    return {"V": set(m.values()), "tm": ci[vi.index("qo")], "tm2": ci[vi.index("o")],
            "map": m, "tm_rank": vi.index("qo"), "tm2_rank": vi.index("o")}


def split_cells(tokens, is_lang):
    """{'A': [...], 'B': [...], 'all': [...]} -- Currier for Voynich-skeleton corpora,
    first A_SHARE of pages vs rest for language controls."""
    if not is_lang:
        return {"A": [t for t in tokens if t["cu"] == "A"],
                "B": [t for t in tokens if t["cu"] == "B"], "all": tokens}
    pages = list(dict.fromkeys(t["pg"] for t in tokens))
    cut = set(pages[:int(round(A_SHARE * len(pages)))])
    return {"A": [t for t in tokens if t["pg"] in cut],
            "B": [t for t in tokens if t["pg"] not in cut], "all": tokens}


def ids(tokens, key):
    out = np.empty(len(tokens), dtype=np.int64)
    k, prev = -1, object()
    for i, t in enumerate(tokens):
        v = t[key]
        if v != prev:
            k += 1
            prev = v
        out[i] = k
    return out


def within_perm(group, rng):
    """permutation of indices that shuffles only inside each contiguous group id"""
    return np.lexsort((rng.random(len(group)), group))


# ------------------------------------------------------------------ positive-control log
DAY_PIECES = ["d", "l", "r", "s", "n", "m", "a"]          # 7-day cycle piece after qo
QUAD_GALLOWS = ["k", "t", "p", "f"]                         # units, tens, hundreds, thousands
BENCH_FORM = {"k": "ckh", "t": "cth", "p": "cph", "f": "cfh"}
# Cistercian digit marks (data27 cistercian: 1 bar, 2 low bar, 3 diag down, 4 diag up,
# 5 = 4+1, 6 vertical, 7 = 6+1, 8 = 6+2, 9 = 6+2+1) as glyph strings: bar o, low bar a,
# diagonal-down i, diagonal-up l, vertical r.
PRIM = {"bar": "o", "low": "a", "dd": "i", "du": "l", "v": "r"}
DIGIT = {1: ["bar"], 2: ["low"], 3: ["dd"], 4: ["du"], 5: ["du", "bar"], 6: ["v"],
         7: ["v", "bar"], 8: ["v", "low"], 9: ["v", "low", "bar"]}
ITEM_GLYPHS = ["o", "a", "i", "n", "r", "l", "d", "s", "y", "m", "e"]
ITEM_W = [10, 9, 7, 6, 6, 6, 5, 4, 8, 2, 3]
SYNODIC = 29.53


def moon_len(day):
    """planted moon-phase piece: e-run length 1 (new) .. 3 (full)"""
    return 1 + int(round(2 * (1 - math.cos(2 * math.pi * day / SYNODIC)) / 2))


def _item_vocab(rng, n=400):
    vocab = set()
    while len(vocab) < n:
        k = rng.choice([2, 3, 3, 4, 4, 5, 6])
        w = tuple(rng.choices(ITEM_GLYPHS, ITEM_W, k=k))
        vocab.add(w)
    vocab = sorted(vocab)
    rng.shuffle(vocab)
    zipf = [1.0 / (r + 1) for r in range(len(vocab))]
    return vocab, zipf


def value_word(top_quad, rng):
    """Cistercian-style composite: for each nonzero quadrant (high to low) the quadrant's
    gallows + the digit's marks; terminator y."""
    u = []
    for q in range(top_quad, -1, -1):
        d = rng.randint(1, 9) if q == top_quad else (rng.randint(1, 9) if rng.random() < 0.6 else 0)
        if d == 0:
            continue
        g = QUAD_GALLOWS[q]
        if rng.random() < 0.15:                      # fast-hand bench form
            g = BENCH_FORM[g]
        u.append(g)
        u += [PRIM[p] for p in DIGIT[d] if rng.random() > 0.03]   # fast-hand stroke drop
    u.append("y")
    return u


WEEK = ["qo", "o", "ch", "sh", "d", "y", "s"]               # P6 planted weekday initials


def sim_log(base_tokens, seed=SEED, moon="all", week=False):
    """Positive-control log on the metadata of base_tokens (voynich_running).
    One entry per line: time marker [qo + 7-day piece + moon piece + y], 1-3 value tokens
    sharing the entry's magnitude (leading quadrant), item/unit words to fill the line.
    moon: 'all' planted moon piece on every entry; 'sky' only on SKY-section pages
    (other pages: no moon piece); 'none' moon-piece lengths drawn at random from the
    same marginal (no cycle).
    week="gaps" (P6b positive control): as week=True but the calendar skips days: no
    entries on Sundays (WEEK index 0, so qo never opens), ~10% random feast days skipped,
    and 15% of lines are a second entry on the same day (irregular spacing).
    week=True (P6 positive control): the time marker's first glyph is WEEK[day % 7]
    (seven mutually exclusive weekday initials cycling in order), and item words that
    would start with a candidate initial (o d y s e) get an 'a' prefix."""
    rng = random.Random(seed)
    vocab, zipf = _item_vocab(rng)
    out = [dict(t) for t in base_tokens]
    lines = L.groups(out, "ln")
    day = 0
    for idxs in lines:
        if week == "gaps":
            if rng.random() >= 0.15:
                day += 1
                while day % 7 == 0 or rng.random() < 0.10:
                    day += 1
        else:
            day += 1
        n = len(idxs)
        words = []
        # time marker
        if rng.random() < 0.95:
            if week:
                tm = [WEEK[day % 7]]
            else:
                tm = ["qo"] if rng.random() > 0.10 else ["o"]
            tm.append(DAY_PIECES[day % 7])
            se = out[idxs[0]]["se"]
            if moon == "all" or (moon == "sky" and se in SKY):
                tm += ["e"] * moon_len(day)
            elif moon == "none":
                tm += ["e"] * moon_len(rng.randint(0, 10 ** 6))
            tm.append("y")
            words.append(tm)
        # values
        mag = rng.choices([0, 1, 2, 3], [0.35, 0.35, 0.2, 0.1])[0]
        for _ in range(rng.choice([1, 1, 2, 3])):
            if len(words) < n:
                words.append(value_word(mag, rng))
        while len(words) < n:
            w = list(rng.choices(vocab, zipf)[0])
            w = [g for g in w if rng.random() > 0.03] or w
            if week and w[0] in ("o", "d", "y", "s", "e"):
                w = ["a"] + w
            words.append(w)
        # values and items in mixed order after the time marker
        head, tail = words[:1], words[1:]
        rng.shuffle(tail)
        words = (head + tail)[:n]
        for i, u in zip(idxs, words):
            out[i]["u"], out[i]["w"] = u, "".join(u)
    return out


def load_all_corpora():
    voy = voynich()
    C = {
        "voynich": voy,
        "sim": sim_log(voy, moon="all"),
        "timm": timm_tokens(voy, SEED),
        "bede": L.load_corpus("latin_bede", version=VERSION),
        "italian": L.load_corpus("italian_prose", version=VERSION),
    }
    return C


IS_LANG = {"voynich": False, "sim": False, "timm": False, "bede": True, "italian": True}


# ------------------------------------------------------------------ information
def _H(codes):
    _, c = np.unique(codes, return_counts=True)
    p = c / c.sum()
    return float(-(p * np.log2(p)).sum())


def mi(a, b):
    """plug-in MI of two integer code arrays"""
    nb = int(b.max()) + 1
    return _H(a) + _H(b) - _H(a.astype(np.int64) * nb + b)


def encode(seq):
    d = {}
    return np.array([d.setdefault(x, len(d)) for x in seq], dtype=np.int64)


# ------------------------------------------------------------------ P1
def p1_items(tokens, V):
    """words with exactly one value sign: (class code array, remainder code array)"""
    C, R = [], []
    for t in tokens:
        pos = [i for i, g in enumerate(t["u"]) if g in V]
        if len(pos) != 1:
            continue
        i = pos[0]
        C.append(t["u"][i])
        R.append(tuple(t["u"][:i]) + ("_",) + tuple(t["u"][i + 1:]))
    return encode(C), encode(R)


def p1_stat(c, r, rng, n_sub=2000, reps=5, n_perm=N_PERM):
    """NMI = I(C;R)/H(C) on fixed-size subsamples; shuffle = permute C over the words.
    Returns mean real NMI, mean shuffle NMI, corrected NMI (real - shuffle mean),
    one-sided p (shuffle >= real) pooled over reps."""
    n = len(c)
    m = min(n_sub, n)
    reals, nulls, ge = [], [], 0
    for _ in range(reps):
        idx = rng.choice(n, m, replace=False)
        cc, rr = encode(c[idx]), encode(r[idx])
        hc = _H(cc)
        if hc <= 0:
            continue
        real = mi(cc, rr) / hc
        perms = np.empty(n_perm)
        for k in range(n_perm):
            perms[k] = mi(cc[rng.permutation(m)], rr) / hc
        reals.append(real)
        nulls.append(perms.mean())
        ge += int((perms >= real).sum())
    return {"n_words": int(n), "n_sub": int(m), "nmi": float(np.mean(reals)),
            "nmi_shuffle": float(np.mean(nulls)), "nmi_corr": float(np.mean(reals) - np.mean(nulls)),
            "p_struct": (ge + 1) / (reps * n_perm + 1)}


# ------------------------------------------------------------------ P2
def p2_arrays(tokens, V):
    classes = sorted(V)
    ci = {g: k for k, g in enumerate(classes)}
    W = np.zeros((len(tokens), len(classes)), dtype=np.int64)
    for i, t in enumerate(tokens):
        for g in t["u"]:
            if g in ci:
                W[i, ci[g]] += 1
    return W, ids(tokens, "pg"), ids(tokens, "ln")


def p2_D(W, pg, ln):
    starts = np.flatnonzero(np.r_[True, ln[1:] != ln[:-1]])
    Lm = np.add.reduceat(W, starts, axis=0)
    nl = Lm.sum(1)
    const_ss = float((W ** 2).sum())
    const_n2 = float((W.sum(1) ** 2).sum())
    same_pairs = ((Lm ** 2).sum() - const_ss) / 2
    tot_pairs = ((nl ** 2).sum() - const_n2) / 2
    lpg = pg[starts]
    adj = lpg[1:] == lpg[:-1]
    a_same = float((Lm[1:] * Lm[:-1]).sum(1)[adj].sum())
    a_tot = float((nl[1:] * nl[:-1])[adj].sum())
    p_line = same_pairs / tot_pairs if tot_pairs else float("nan")
    p_adj = a_same / a_tot if a_tot else float("nan")
    return p_line - p_adj, p_line, p_adj


def p2_test(tokens, V, rng, n_perm=N_PERM):
    W, pg, ln = p2_arrays(tokens, V)
    D, pl, pa = p2_D(W, pg, ln)
    null = np.array([p2_D(W[within_perm(pg, rng)], pg, ln)[0] for _ in range(n_perm)])
    return {"D": D, "p_same_line": pl, "p_same_adjacent_line": pa,
            "null_mean": float(null.mean()), "null_sd": float(null.std(ddof=1)),
            "z": float((D - null.mean()) / null.std(ddof=1)) if null.std() > 0 else None,
            "p": float(((null >= D).sum() + 1) / (n_perm + 1)), "n_signs": int(W.sum())}


# ------------------------------------------------------------------ P3
def p3_vmr(x, ln):
    starts = np.flatnonzero(np.r_[True, ln[1:] != ln[:-1]])
    c = np.add.reduceat(x, starts).astype(float)
    m = c.mean()
    return float(c.var(ddof=1) / m) if m > 0 else float("nan")


def p3_test(tokens, unit, rng, n_perm=N_PERM):
    x = np.array([1 if t["u"] and t["u"][0] == unit else 0 for t in tokens], dtype=np.int64)
    pg, ln = ids(tokens, "pg"), ids(tokens, "ln")
    real = p3_vmr(x, ln)
    null = np.array([p3_vmr(x[within_perm(pg, rng)], ln) for _ in range(n_perm)])
    return {"unit": unit, "n_marker_words": int(x.sum()), "n_lines": int(ln.max() + 1),
            "vmr": real, "null_mean": float(null.mean()), "null_sd": float(null.std(ddof=1)),
            "z": float((real - null.mean()) / null.std(ddof=1)),
            "p": float(((null <= real).sum() + 1) / (n_perm + 1))}


# ------------------------------------------------------------------ P4
def p4_test(tokens, unit, rng, n_perm=N_PERM):
    """MI between the follower glyphs of consecutive marker words in the same section;
    null = permute marker-word order within section."""
    fol, sec = [], []
    for t in tokens:
        if t["u"] and t["u"][0] == unit:
            fol.append(t["u"][1] if len(t["u"]) > 1 else "END")
            sec.append(t["se"] or "_")
    f = encode(fol)
    s = encode(sec)
    order = np.argsort(s, kind="stable")
    f, s = f[order], s[order]
    ok = s[1:] == s[:-1]

    def stat(ff):
        return mi(ff[:-1][ok], ff[1:][ok])
    real = stat(f)
    null = np.array([stat(f[within_perm(s, rng)]) for _ in range(n_perm)])
    return {"unit": unit, "n_marker_words": int(len(f)), "n_followers": int(f.max() + 1) if len(f) else 0,
            "mi": real, "null_mean": float(null.mean()), "null_sd": float(null.std(ddof=1)),
            "z": float((real - null.mean()) / null.std(ddof=1)),
            "p": float(((null >= real).sum() + 1) / (n_perm + 1)),
            "top_followers": collections.Counter(fol).most_common(8)}


def dump(obj, name):
    (RES / name).write_text(json.dumps(obj, indent=1, default=str))
