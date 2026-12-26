#!/usr/bin/env python3
"""Round 104 library (prereg scripts104/PREREG104_LAVINDE_CIPHER.md): Lavinde-type cipher generators
and the 17-metric panel.  Metric functions are imported from lib10 (H1/H2/H3, word length,
type/token, hapax, one-edit / identical / repeated-bigram), scripts79 (edge lock-in) and scripts70
(mi_int, round-70 G definition).  New helpers (disclosed in the report): Zipf slope, first/last unit
entropy, closure ratio wrapper, the cipher generators.

    spec = {"nulls": {"rate": .1, "mode": "edge", "n": 6} | None,
            "homo": {"vowel": 3, "nr": 2, "flat": 40} | None,    # any subset of keys
            "abbr": 0..3,
            "nomen": {"cov": .2, "len": 2, "var": 1} | None}
    toks = encipher(plain_tokens, spec, seed, lang)
"""
import importlib.util
import json
import math
import pathlib
import random
import sys
import collections

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RES = BASE / "results104"
VERSION = "10b"


def _load(name, rel):
    sp = importlib.util.spec_from_file_location(name, str(BASE / rel))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


_P79 = None
_P70 = None


def p79():
    global _P79
    if _P79 is None:
        sys.path.insert(0, str(BASE / "scripts74"))
        sys.path.insert(0, str(BASE / "scripts23"))
        _P79 = _load("p79", "scripts79/791_profile.py")
    return _P79


def p70():
    global _P70
    if _P70 is None:
        _P70 = _load("p70", "scripts70/701_edge_stripped.py")
    return _P70


# ----------------------------------------------------------------------------- corpora
SOURCES = {"bede": ("latin_bede", "latin"), "dante": ("italian_dante", "italian"), "caesar": ("latin_caesar", "latin")}


def source(name):
    cname, lang = SOURCES[name]
    return L.load_corpus(cname, version=VERSION), lang


def voynich():
    return L.load_corpus("voynich_running", version=VERSION)


# ----------------------------------------------------------------------------- generators
ABBR_LATIN = {
    1: [("con", "init"), ("et", "whole"), ("us", "final")],
    2: [("um", "final"), ("bus", "final"), ("que", "final"), ("per", "init"), ("pro", "init"), ("rum", "final")],
    3: [("tur", "final"), ("ibus", "final"), ("orum", "final"), ("arum", "final"), ("quod", "whole"),
        ("qui", "whole"), ("est", "whole"), ("non", "whole")],
}
ABBR_ITALIAN = {
    1: [("con", "init"), ("e", "whole"), ("us", "final")],
    2: [("um", "final"), ("per", "init"), ("pro", "init"), ("che", "whole"), ("ione", "final"), ("mente", "final")],
    3: [("non", "whole"), ("ando", "final"), ("endo", "final"), ("zione", "final"), ("are", "final"),
        ("ere", "final"), ("ato", "final")],
}
VOWELS = "aeiou"
HOMO_NAMES = {
    "lavinde": {"nr": 2}, "vowel2": {"vowel": 2}, "vowel3": {"vowel": 3}, "vowel4": {"vowel": 4},
    "flat40": {"flat": 40}, "flat60": {"flat": 60},
}


class _Signs:
    def __init__(self):
        self.n = 0

    def new(self):
        c = chr(0x4E00 + self.n)
        self.n += 1
        return c


def _abbr_patterns(level, lang):
    tab = ABBR_LATIN if lang == "latin" else ABBR_ITALIAN
    pats = []
    for k in range(1, level + 1):
        pats += tab[k]
    return sorted(pats, key=lambda p: -len(p[0]))


def _abbr_split(u, pats):
    """Greedy longest-match segmentation of a letter list into ('abbr', pat) / ('let', letter)."""
    n = len(u)
    word = "".join(u)
    out, i = [], 0
    while i < n:
        hit = None
        for pat, pos in pats:
            m = len(pat)
            if i + m > n or word[i:i + m] != pat:
                continue
            if pos == "whole" and not (i == 0 and m == n):
                continue
            if pos == "init" and i != 0:
                continue
            if pos == "final" and i + m != n:
                continue
            hit = pat
            break
        if hit:
            out.append(("abbr", hit))
            i += len(hit)
        else:
            out.append(("let", u[i]))
            i += 1
    return out


def _flat_counts(freq, total, letters):
    s = sum(freq[l] for l in letters)
    raw = {l: freq[l] / s * total for l in letters}
    k = {l: max(1, int(raw[l])) for l in letters}
    rem = total - sum(k.values())
    order = sorted(letters, key=lambda l: -(raw[l] - int(raw[l])))
    i = 0
    while rem > 0:
        k[order[i % len(order)]] += 1
        rem -= 1
        i += 1
    return k


def encipher(plain, spec, seed, lang):
    """Return a new token list (same metadata, new u / w)."""
    rng = random.Random(seed)
    sg = _Signs()
    letters = sorted({g for t in plain for g in t["u"]})
    freq = collections.Counter(g for t in plain for g in t["u"])
    perm = letters[:]
    rng.shuffle(perm)
    base = {l: None for l in letters}
    for l in perm:
        base[l] = sg.new()
    var = {l: [base[l]] for l in letters}
    homo = spec.get("homo")
    if isinstance(homo, str):
        homo = HOMO_NAMES[homo]
    if homo:
        extra = collections.Counter()
        if "vowel" in homo:
            for l in VOWELS:
                if l in var:
                    extra[l] = max(extra[l], homo["vowel"] - 1)
        if "nr" in homo:
            for l in "nr":
                if l in var:
                    extra[l] = max(extra[l], homo["nr"] - 1)
        if "flat" in homo:
            ks = _flat_counts(freq, homo["flat"], letters)
            for l in letters:
                extra[l] = max(extra[l], ks[l] - 1)
        for l, e in extra.items():
            for _ in range(e):
                var[l].append(sg.new())
    pats = _abbr_patterns(spec.get("abbr", 0), lang) if spec.get("abbr") else []
    abbr_sign = {p: sg.new() for p, _ in pats}
    nom = spec.get("nomen")
    code = {}
    if nom:
        wc = collections.Counter(t["w"] for t in plain)
        tot = sum(wc.values())
        acc = 0
        words = []
        for w, c in wc.most_common():
            if acc / tot >= nom["cov"]:
                break
            words.append(w)
            acc += c
        k = nom.get("var", 1)
        if nom["len"] == 2:
            bs = [base[l] for l in letters]
            pairs = [(a, b) for a in bs for b in bs]
            rng.shuffle(pairs)
            it = iter(pairs)

            def nxt():
                try:
                    return list(next(it))
                except StopIteration:      # pair inventory exhausted (many words x variants): 3-sign group
                    return [rng.choice(bs), rng.choice(bs), rng.choice(bs)]
            for w in words:
                code[w] = [nxt() for _ in range(k)]
        else:
            for w in words:
                code[w] = [[sg.new()] for _ in range(k)]
    # pass 1: letters, abbreviations, homophones
    enc = []
    for t in plain:
        w = t["w"]
        if w in code:
            enc.append((True, list(rng.choice(code[w]))))
            continue
        if pats:
            seg = _abbr_split(t["u"], pats)
            u = [abbr_sign[x] if kind == "abbr" else rng.choice(var[x]) for kind, x in seg]
        else:
            u = [rng.choice(var[l]) for l in t["u"]]
        enc.append((False, u))
    nul = spec.get("nulls")
    if nul and nul["rate"] > 0:
        pool = [sg.new() for _ in range(nul.get("n", 6))]
        nonc = [len(u) for c, u in enc if not c]
        nbar = sum(nonc) / len(nonc)
        r = nul["rate"]
        Q = r * nbar / (1 - r)           # expected nulls per word
        if nul["mode"] == "uniform":
            q = Q / (nbar + 1)
            for i, (c, u) in enumerate(enc):
                if c:
                    continue
                out = []
                for j in range(len(u) + 1):
                    if rng.random() < q:
                        out.append(rng.choice(pool))
                    if j < len(u):
                        out.append(u[j])
                enc[i] = (c, out)
        else:  # edge
            mu = Q / 2
            p = 1.0 / (1.0 + mu)

            def geo():
                k = 0
                while rng.random() > p:
                    k += 1
                return k
            for i, (c, u) in enumerate(enc):
                if c:
                    continue
                enc[i] = (c, [rng.choice(pool) for _ in range(geo())] + u + [rng.choice(pool) for _ in range(geo())])
    out = []
    for t, (_, u) in zip(plain, enc):
        t2 = dict(t)
        t2["u"] = u
        t2["w"] = "".join(u)
        out.append(t2)
    return out


# ----------------------------------------------------------------------------- settings
def _desc(spec):
    return json.dumps(spec, sort_keys=True)


def build_settings():
    S = []

    def add(name, fam, spec, **kw):
        S.append({"name": name, "family": fam, "spec": spec, **kw})
    add("A", "A", {})
    for r in (0.05, 0.10, 0.15, 0.20, 0.30):
        for mode in ("uniform", "edge"):
            add(f"B_{mode}_{int(r * 100):02d}", "B", {"nulls": {"rate": r, "mode": mode, "n": 6}}, rate=r, mode=mode)
    for h in HOMO_NAMES:
        add(f"C_{h}", "C", {"homo": h}, homo=h)
    for a in (1, 2, 3):
        add(f"D_L{a}", "D", {"abbr": a}, level=a)
    for c in (0.10, 0.20, 0.30, 0.40):
        for ln in (1, 2):
            add(f"E_c{int(c * 100):02d}_len{ln}", "E", {"nomen": {"cov": c, "len": ln, "var": 1}}, cov=c, len=ln, var=1)
    for c in (0.20, 0.40):
        add(f"E_c{int(c * 100):02d}_len2_var3", "E", {"nomen": {"cov": c, "len": 2, "var": 3}}, cov=c, len=2, var=3)
    # F: 24 combinations (seeded sampler, every component independently on / off, at least two on)
    rng = random.Random(104104)
    homos = list(HOMO_NAMES)
    n = 0
    while n < 24:
        on = [rng.random() < 0.5 for _ in range(4)]
        if sum(on) < 2:
            continue
        spec = {}
        if on[0]:
            spec["nulls"] = {"rate": rng.choice([0.05, 0.10, 0.15, 0.20, 0.30]), "mode": rng.choice(["uniform", "edge"]), "n": 6}
        if on[1]:
            spec["homo"] = rng.choice(homos)
        if on[2]:
            spec["abbr"] = rng.choice([1, 2, 3])
        if on[3]:
            spec["nomen"] = {"cov": rng.choice([0.1, 0.2, 0.3, 0.4]), "len": rng.choice([1, 2]), "var": 1}
        add(f"F_{n:02d}", "F", spec)
        n += 1
    return S


# ----------------------------------------------------------------------------- metrics
PANEL = ["H1", "H2", "H3", "mean_word_len", "word_len_sd", "share_len_le2", "share_len_ge8", "ttr", "hapax",
         "zipf_slope", "first_unit_H", "last_unit_H", "edge_lockin", "one_edit_adj", "adj_identical",
         "repeated_bigram", "closure_ratio"]
# metric groups for the verdict
J = ["H2", "H3", "mean_word_len", "word_len_sd", "ttr", "hapax"]


def _entropy(counter):
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values())


def zipf_slope(tokens, top=200):
    c = sorted(collections.Counter(t["w"] for t in tokens).values(), reverse=True)[:top]
    x = np.log(np.arange(1, len(c) + 1))
    y = np.log(np.array(c, dtype=float))
    return float(np.polyfit(x, y, 1)[0])


def closure_ratio(tokens, seed=1040, draws=5):
    """Round-70 G (MI of last unit -> next first unit) over line breaks divided by a size-matched
    within-line sample.  ~1 for running prose, near 0 for closed lines."""
    m = L.pair_mask(tokens, 1, "page")
    idx = np.nonzero(m)[0]
    ids = {}
    last = np.array([ids.setdefault(tokens[i]["u"][-1], len(ids)) for i in range(len(tokens))])
    first = np.array([ids.setdefault(tokens[i]["u"][0], len(ids)) for i in range(len(tokens))])
    ln = np.array([hash(t["ln"]) for t in tokens])
    brk = idx[ln[idx] != ln[idx + 1]]
    inn = idx[ln[idx] == ln[idx + 1]]
    if len(brk) < 30 or len(inn) < len(brk):
        return float("nan")
    k = len(ids)
    gb = p70().mi_int(last[brk], first[brk + 1], k, k)
    rng = np.random.default_rng(seed)
    gi = np.mean([p70().mi_int(last[s], first[s + 1], k, k)
                  for s in (rng.choice(inn, len(brk), replace=False) for _ in range(draws))])
    return float(gb / gi) if gi > 0 else float("nan")


def panel(tokens):
    wl = L.word_length_distribution(tokens)
    n = sum(wl.values())
    mean = sum(k * v for k, v in wl.items()) / n
    sd = math.sqrt(sum(v * (k - mean) ** 2 for k, v in wl.items()) / n)
    ini = collections.Counter(t["u"][0] for t in tokens)
    fin = collections.Counter(t["u"][-1] for t in tokens)
    e = p79().edge([tuple(t["u"]) for t in tokens])
    return {
        "H1": L.H1(tokens), "H2": L.H2(tokens), "H3": L.H3(tokens),
        "mean_word_len": mean, "word_len_sd": sd,
        "share_len_le2": sum(v for k, v in wl.items() if k <= 2) / n,
        "share_len_ge8": sum(v for k, v in wl.items() if k >= 8) / n,
        "ttr": L.type_token_ratio(tokens), "hapax": L.hapax_share(tokens),
        "zipf_slope": zipf_slope(tokens),
        "first_unit_H": _entropy(ini), "last_unit_H": _entropy(fin),
        "edge_lockin": float(e["edge"]),
        "one_edit_adj": L.one_edit_adjacent_rate(tokens),
        "adj_identical": L.adjacent_identical_rate(tokens),
        "repeated_bigram": L.repeated_bigram_share(tokens),
        "closure_ratio": closure_ratio(tokens),
    }


def page_order(tokens):
    seen, order = {}, []
    for t in tokens:
        if t["pg"] not in seen:
            seen[t["pg"]] = len(order)
            order.append(t["pg"])
    return order, seen


def subset_by_page_rank(tokens, ranks):
    """Tokens whose page has rank (order of first appearance) in the set."""
    _, seen = page_order(tokens)
    return [t for t in tokens if seen[t["pg"]] in ranks]


def half_ranks(tokens, split_seed):
    """Random page halves of equal token count: pages in a seeded random order are added to A until
    A holds half of the tokens; B is the rest.  Returns two sets of page ranks."""
    order, seen = page_order(tokens)
    size = collections.Counter(seen[t["pg"]] for t in tokens)
    r = list(range(len(order)))
    random.Random(split_seed).shuffle(r)
    half = len(tokens) / 2
    a, acc = set(), 0
    for k in r:
        if acc >= half:
            break
        a.add(k)
        acc += size[k]
    return a, set(r) - a


def jdump(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


# ----------------------------------------------------------------------------- distance / grid readers
CLIP = 10.0


def load_grid(text):
    out = {}
    for f in sorted((RES / f"grid_{text}").glob("*.json")):
        d = json.load(open(f))
        runs = d["runs"]
        mean = {m: float(np.nanmean([r[m] for r in runs])) for m in PANEL}
        sd = {m: float(np.nanstd([r[m] for r in runs], ddof=1)) for m in PANEL}
        out[d["setting"]["name"]] = {"setting": d["setting"], "mean": mean, "sd": sd, "runs": runs}
    return out


def zvec(vec, target, scale):
    return {m: (vec[m] - target[m]) / scale[m] if scale[m] > 0 else float("nan") for m in PANEL}


def distance(z, metrics=None):
    """D = RMS of min(|z|, CLIP) over the panel (nan metrics skipped); also median |z| unclipped."""
    ms = metrics or PANEL
    a = np.array([abs(z[m]) for m in ms if not math.isnan(z[m])])
    return float(np.sqrt(np.mean(np.minimum(a, CLIP) ** 2))), float(np.median(a))


def within(z, k=3.0, metrics=None):
    ms = metrics or PANEL
    return [m for m in ms if not math.isnan(z[m]) and abs(z[m]) <= k]
