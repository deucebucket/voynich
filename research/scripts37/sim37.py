#!/usr/bin/env python3
"""Round 37 simulator families F1-F5 (prereg scripts37/PREREG37_SIMULATORS.md).

make(setting_name, seed) -> token list on the voynich_running 10b skeleton (all metadata
kept; only w and u replaced; u = EVA units).
"""
import re, random, pathlib, collections
import numpy as np
import common37 as C

L = C.L
GB = (C.BASE / "ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/"
      "gaskell_bowern_2022/data/meaningful/texts")
PLINY = GB / "Historical - Latin - Technical - Pliny's Natural History.txt"
PLINY_AB = GB / "Historical - Latin (Abbreviated) - Technical - Pliny's Natural History.txt"

_CACHE = {}


def skeleton():
    if "voy" not in _CACHE:
        _CACHE["voy"] = C.voynich()
    return _CACHE["voy"]


def lay(words_units):
    """Lay a list of unit lists onto the skeleton."""
    voy = skeleton()
    assert len(words_units) >= len(voy)
    out = []
    for t, u in zip(voy, words_units):
        t = dict(t)
        t["u"] = list(u)
        t["w"] = "".join(u)
        out.append(t)
    return out


# ------------------------------------------------------------------ Voynich material
def pools():
    """positional chunk pools and slot pools from voynich_running 10b (frequency Counters)."""
    if "pools" in _CACHE:
        return _CACHE["pools"]
    ini, med, fin = collections.Counter(), collections.Counter(), collections.Counter()
    pre, core, suf = collections.Counter(), collections.Counter(), collections.Counter()
    unit = collections.Counter()
    for t in skeleton():
        u = tuple(t["u"])
        if any(x.startswith("@") or x == "'" for x in u):
            continue  # rare-glyph words stay out of the generator material
        unit.update(u)
        n = len(u)
        for k in (1, 2, 3):
            if n >= k:
                ini[u[:k]] += 1
                fin[u[-k:]] += 1
        if n >= 3:
            inner = u[1:-1]
            for k in (1, 2, 3):
                for i in range(len(inner) - k + 1):
                    med[inner[i:i + k]] += 1
            pre[u[:1]] += 1
            core[inner] += 1
            suf[u[-1:]] += 1
        elif n == 2:
            pre[u[:1]] += 1
            core[()] += 1
            suf[u[-1:]] += 1
        else:
            pre[()] += 1
            core[()] += 1
            suf[u] += 1
    _CACHE["pools"] = {"ini": ini, "med": med, "fin": fin, "pre": pre, "core": core, "suf": suf, "unit": unit,
                       "all": ini + med + fin}
    return _CACHE["pools"]


_BYLEN = {}


def _by_len(counter, k):
    key = (id(counter), k)
    if key not in _BYLEN:
        _BYLEN[key] = _by_len0(counter, k)
    return _BYLEN[key]


def _by_len0(counter, k):
    items = [(c, n) for c, n in counter.items() if len(c) == k]
    items.sort(key=lambda x: (-x[1], x[0]))
    return [c for c, _ in items], np.array([n for _, n in items], float)


def draw_chunks(rng, pool, n, lenp, used=None):
    """n distinct chunks from a positional pool, chunk length drawn from lenp (probs for 1,2,3)."""
    used = set() if used is None else used
    out = []
    tries = 0
    while len(out) < n:
        k = rng.choices([1, 2, 3], weights=lenp)[0]
        cs, w = _by_len(pool, k)
        c = rng.choices(cs, weights=w)[0]
        tries += 1
        if c in used and tries < 20000:
            continue
        used.add(c)
        out.append(c)
    return out


_SORTED = {}


def sample(rng, counter):
    key = id(counter)
    if key not in _SORTED:
        items = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
        cum = np.cumsum([n for _, n in items], dtype=float)
        _SORTED[key] = ([c for c, _ in items], cum.tolist())
    cs, cum = _SORTED[key]
    return rng.choices(cs, cum_weights=cum)[0]


def fresh_word(rng):
    P = pools()
    return list(sample(rng, P["pre"]) + sample(rng, P["core"]) + sample(rng, P["suf"]))


# ------------------------------------------------------------------ source texts
def source_words(name, rng, n):
    if name == "pliny" or name == "pliny_ab":
        key = name
        if key not in _CACHE:
            path = PLINY if name == "pliny" else PLINY_AB
            txt = open(path, encoding="utf-8").read().lower()
            _CACHE[key] = [w for w in re.split(r"[^a-z]+", txt) if w]
        words = _CACHE[key]
    else:
        key = "full_" + name
        if key not in _CACHE:
            _CACHE[key] = [w for ln in L.load_full_text(name) for w in ln["w"]]
        words = _CACHE[key]
    off = rng.randrange(len(words))
    return [words[(off + i) % len(words)] for i in range(n)]


def t9_keys(rng, letters_freq, k):
    """seeded partition of letters into k groups of near-equal total frequency."""
    letters = list(letters_freq)
    rng.shuffle(letters)
    letters.sort(key=lambda x: -letters_freq[x])
    tot = [0.0] * k
    key = {}
    order = list(range(k))
    for ch in letters:
        rng.shuffle(order)
        g = min(order, key=lambda i: tot[i])
        key[ch] = g
        tot[g] += letters_freq[ch]
    return key


# ------------------------------------------------------------------ F1
def f1(seed, lang, mode, positional=True, lenp=(0.5, 0.35, 0.15)):
    rng = random.Random(seed)
    n = len(skeleton())
    words = source_words(lang, rng, n)
    lf = collections.Counter(ch for w in words for ch in w)
    if mode == "letters":
        symbols = lambda w: list(w)
        alphabet = sorted(lf)
    else:
        km = t9_keys(rng, lf, 8)
        if mode == "t9":
            symbols = lambda w: [km[ch] for ch in w]
            alphabet = list(range(8))
        else:  # squeeze: key pairs
            def symbols(w):
                ks = [km[ch] for ch in w]
                return [tuple(ks[i:i + 2]) for i in range(0, len(ks), 2)]
            alphabet = [(a,) for a in range(8)] + [(a, b) for a in range(8) for b in range(8)]
    P = pools()
    book = {}
    if positional:
        for pos, pool in (("i", P["ini"]), ("m", P["med"]), ("f", P["fin"])):
            ch = draw_chunks(rng, pool, len(alphabet), lenp)
            for a, c in zip(alphabet, ch):
                book[(pos, a)] = c
    else:
        ch = draw_chunks(rng, P["all"], len(alphabet), lenp)
        for a, c in zip(alphabet, ch):
            for pos in "imf":
                book[(pos, a)] = c
    out = []
    for w in words:
        s = symbols(w)
        u = []
        for i, a in enumerate(s):
            pos = "f" if i == len(s) - 1 else ("i" if i == 0 else "m")
            u += list(book[(pos, a)])
        out.append(u)
    return lay(out)


# ------------------------------------------------------------------ F2
PREFIXES = ["prae", "per", "pro", "con", "com", "qu"]
ENDINGS = ["orum", "arum", "ibus", "bus", "que", "tur", "us", "um", "is", "ur", "er", "re", "am", "em", "es", "ae"]
ENDINGS.sort(key=lambda e: -len(e))


def rank_match(rng, letter_freq):
    vu = [u for u, _ in sorted(pools()["unit"].items(), key=lambda x: (-x[1], x[0])) if not u.startswith("@")]
    lets = [c for c, _ in sorted(letter_freq.items(), key=lambda x: (-x[1], x[0]))]
    tgt = vu[:len(lets)]
    for i in range(len(tgt) - 1):
        if rng.random() < 0.3:
            tgt[i], tgt[i + 1] = tgt[i + 1], tgt[i]
    return dict(zip(lets, tgt))


def f2(seed, mode):
    rng = random.Random(seed)
    n = len(skeleton())
    words = source_words("pliny_ab" if mode == "gb" else "pliny", rng, n)
    lf = collections.Counter(ch for w in words for ch in w)
    m = rank_match(rng, lf)
    P = pools()
    signs = PREFIXES + ENDINGS + ["CONTR", "SUSP"]
    pre_ch = draw_chunks(rng, P["ini"], len(PREFIXES), (0.6, 0.4, 0))
    fin_ch = draw_chunks(rng, P["fin"], len(ENDINGS) + 2, (0.6, 0.4, 0))
    sign = dict(zip(PREFIXES, pre_ch))
    sign.update(dict(zip(ENDINGS + ["CONTR", "SUSP"], fin_ch)))
    top40 = set()
    if mode == "heavy":
        c = collections.Counter(w for w in words if len(w) >= 4)
        top40 = {w for w, _ in c.most_common(40)}
    out = []
    for w in words:
        if mode == "gb":
            out.append([m[ch] for ch in w])
            continue
        if w in top40:
            out.append([m[w[0]], m[w[-1]]] + list(sign["CONTR"]))
            continue
        head, tail, body = [], [], w
        for p in PREFIXES:
            if body.startswith(p) and len(body) > len(p) + 1:
                head = list(sign[p])
                body = body[len(p):]
                break
        for e in ENDINGS:
            if body.endswith(e) and len(body) > len(e):
                tail = list(sign[e])
                body = body[:-len(e)]
                break
        if mode == "heavy" and len(body) >= 6 and rng.random() < 0.5:
            body = body[:3]
            tail = list(sign["SUSP"])
        u = head + [m[ch] for ch in body] + tail
        out.append(u or [m[w[0]]])
    return lay(out)


# ------------------------------------------------------------------ F3
TWIN = []
for _nm, (_X, _Y, _where) in C.S36.SWAPS.items():
    TWIN.append((_X, _Y, _where))
    TWIN.append((_Y, _X, _where))


def edit(rng, u):
    P = pools()
    for _ in range(50):
        op = rng.choice(["twin", "prefix", "suffix"])
        if op == "twin":
            X, Y, where = rng.choice(TWIN)
            vs = C.S36.variants(list(u), X, Y, where)
            if vs:
                return list(rng.choice(vs))
        elif op == "prefix":
            k = rng.choice(["replace", "add", "drop"])
            p = list(sample(rng, P["pre"]))
            if k == "replace" and len(u) >= 2 and p:
                return p + u[1:]
            if k == "add" and p and len(u) <= 8:
                return p + u
            if k == "drop" and len(u) >= 3:
                return u[1:]
        else:
            s = list(sample(rng, P["suf"]))
            if len(u) >= 2:
                return u[:-1] + s
    return u


def f3(seed, k, p_fresh, opener=False):
    rng = random.Random(seed)
    voy = skeleton()
    lines = L.groups(voy, "ln")
    out = [None] * len(voy)
    page_lines = []
    cur_pg = None
    for idxs in lines:
        pg = voy[idxs[0]]["pg"]
        if pg != cur_pg:
            cur_pg, page_lines = pg, []
        written = []
        for i in idxs:
            src_pool = [w for ln in page_lines[-k:] for w in ln]
            if not page_lines or rng.random() < p_fresh:
                w = fresh_word(rng)
            else:
                pool = src_pool or written
                if not pool:
                    w = fresh_word(rng)
                else:
                    w = list(rng.choice(pool))
                    for _ in range(1 if rng.random() < 0.7 else 2):
                        w = edit(rng, w)
            if opener and voy[i]["pi"]:
                g = rng.choices(["p", "t", "k", "f"], weights=[0.4, 0.3, 0.2, 0.1])[0]
                w = [g] + (w[1:] if rng.random() < 0.5 and len(w) >= 3 else w)
            w = w or fresh_word(rng)
            out[i] = w
            written.append(w)
        page_lines.append(written)
    return lay(out)


def f3_timm(seed):
    return C.C36.timm_tokens(skeleton(), seed)


# ------------------------------------------------------------------ F4
def _table(rng, R):
    P = pools()
    rows = [(sample(rng, P["pre"]), sample(rng, P["core"]), sample(rng, P["suf"])) for _ in range(R)]
    d1, d2 = rng.randrange(1, R), rng.randrange(1, R)
    return rows, d1, d2


def f4(seed, R, mode):
    rng = random.Random(seed)
    voy = skeleton()
    tables = {}
    ptr = {}
    out = []
    for t in voy:
        key = (t.get("se"), t.get("cu")) if mode == "cell" else "all"
        if key not in tables:
            tables[key] = _table(rng, R)
            ptr[key] = rng.randrange(R)
        rows, d1, d2 = tables[key]
        r = rng.randrange(R) if mode == "rand" else ptr[key]
        ptr[key] = (ptr[key] + 1) % R
        u = list(rows[r][0]) + list(rows[(r + d1) % R][1]) + list(rows[(r + d2) % R][2])
        out.append(u or list(rows[(r + d2) % R][2]) or ["y"])
    return lay(out)


# ------------------------------------------------------------------ F5
def f5(seed, moon, week):
    return C.C34.sim_log(skeleton(), seed=seed, moon=moon, week=week)


# ------------------------------------------------------------------ registry
SETTINGS = [
    ("F1", "verbose_bede", lambda s: f1(s, "latin_bede", "letters")),
    ("F1", "verbose_ital", lambda s: f1(s, "italian_prose", "letters")),
    ("F1", "t9_bede", lambda s: f1(s, "latin_bede", "t9", lenp=(0.6, 0.4, 0))),
    ("F1", "t9_ital", lambda s: f1(s, "italian_prose", "t9", lenp=(0.6, 0.4, 0))),
    ("F1", "squeeze_bede", lambda s: f1(s, "latin_bede", "squeeze", lenp=(0.7, 0.3, 0))),
    ("F1", "squeeze_ital", lambda s: f1(s, "italian_prose", "squeeze", lenp=(0.7, 0.3, 0))),
    ("F1", "flat_bede", lambda s: f1(s, "latin_bede", "letters", positional=False, lenp=(0.6, 0.4, 0))),
    ("F2", "abbr_light", lambda s: f2(s, "light")),
    ("F2", "abbr_heavy", lambda s: f2(s, "heavy")),
    ("F2", "abbr_gb", lambda s: f2(s, "gb")),
    ("F3", "timm_r23", f3_timm),
    ("F3", "sc_k1", lambda s: f3(s, 1, 0.10)),
    ("F3", "sc_k3", lambda s: f3(s, 3, 0.10)),
    ("F3", "sc_k3_fresh30", lambda s: f3(s, 3, 0.30)),
    ("F3", "sc_k3_opener", lambda s: f3(s, 3, 0.10, opener=True)),
    ("F4", "grille_R40_step", lambda s: f4(s, 40, "step")),
    ("F4", "grille_R40_rand", lambda s: f4(s, 40, "rand")),
    ("F4", "grille_R40_cell", lambda s: f4(s, 40, "cell")),
    ("F4", "grille_R15_step", lambda s: f4(s, 15, "step")),
    ("F5", "log", lambda s: f5(s, "all", False)),
    ("F5", "log_nomoon", lambda s: f5(s, "none", False)),
    ("F5", "log_week", lambda s: f5(s, "all", True)),
]
INDEX = {name: i for i, (_, name, _) in enumerate(SETTINGS)}
FAMILY = {name: fam for fam, name, _ in SETTINGS}
FAMILY_NAMES = {"F1": "verbose/squeezed encoding", "F2": "Latin abbreviation shorthand",
                "F3": "self-citation (Timm-style)", "F4": "table/grille (Rugg-style)", "F5": "round-34 log (known negative)"}


def gen_seed(name, seed):
    return 37000 + 100 * INDEX[name] + seed


def make(name, seed):
    fn = SETTINGS[INDEX[name]][2]
    return fn(gen_seed(name, seed))
