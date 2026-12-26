#!/usr/bin/env python3
"""Round 109 corpora: Voynich 10b, data10 controls on the Voynich skeleton, planted per-unit keys
(full / partial k / Lavinde-style), single-key, Timm, topic-shifted plain text, and H3K K-key texts.

Every keyed generator returns (tokens, truth) with truth[unit] = {sign: plaintext letter}.
"""
import lib109 as X  # noqa: F401  (paths, threads)
import random, collections
import numpy as np
import lib10 as L
import sim37
import common91 as R91
import common42 as C42
import lib104 as G

ZH = C42.zl_headers()


def bif(pg):
    h = ZH.get(pg)
    return "%s%s" % (h.get("Q"), h.get("B")) if h else pg


def quire(pg):
    h = ZH.get(pg)
    return h.get("Q") if h else "?"


UNIT_FN = {"section": lambda t: t["se"], "bifolium": lambda t: bif(t["pg"]), "all": lambda t: "all"}


def voynich():
    return L.load_corpus("voynich_running", version="10b")


def plain(lang):
    return R91.lay_lang({"latin": "latin_bede", "italian": "italian_dante"}[lang])


def _signs(n):
    return ["S%02d" % i for i in range(n)]


def _set(t, u):
    t = dict(t)
    t["u"] = list(u)
    t["w"] = "".join(u)
    return t


def planted(pl, unit, mode, k, seed):
    """mode 'single' (one key), 'full' (independent key per unit), 'partial' (base key, k of the top-15
    letters cyclically re-assigned per unit)."""
    rng = random.Random(seed)
    letters = sorted({g for t in pl for g in t["u"]})
    freq = collections.Counter(g for t in pl for g in t["u"])
    top = [a for a, _ in freq.most_common(15)]
    signs = _signs(len(letters))
    sh = signs[:]
    rng.shuffle(sh)
    base = dict(zip(letters, sh))
    fn = UNIT_FN[unit]
    keys = {}
    out = []
    for t in pl:
        u_ = fn(t) if mode != "single" else "all"
        if u_ not in keys:
            if mode == "full":
                s2 = signs[:]
                rng.shuffle(s2)
                keys[u_] = dict(zip(letters, s2))
            elif mode == "partial":
                ch = rng.sample(top, k)
                m = dict(base)
                for j in range(k):
                    m[ch[j]] = base[ch[(j + 1) % k]]
                keys[u_] = m
            else:
                keys[u_] = dict(base)
        out.append(_set(t, [keys[u_][g] for g in t["u"]]))
    truth = {u_: {s: l for l, s in m.items()} for u_, m in keys.items()}
    return out, truth


LAV = {"homo": {"vowel": 2, "nr": 2}, "nulls": {"rate": 0.10, "mode": "uniform", "n": 6},
       "nomen": {"cov": 0.20, "len": 1, "var": 1}}


def lavinde(pl, unit, lang, seed):
    """Lavinde-style key per unit (R104 encipher: 2 homophones for vowels / n / r, 6 nulls at 10%,
    nomenclator to 20% of tokens), every key's signs dealt into one shared pool by a unit permutation (R106)."""
    fn = UNIT_FN[unit]
    groups = collections.OrderedDict()
    for i, t in enumerate(pl):
        groups.setdefault(fn(t), []).append(i)
    raw = {}
    for kk, (g, idx) in enumerate(groups.items()):
        raw[g] = (idx, G.encipher([pl[i] for i in idx], LAV, seed * 1000 + kk, lang))
    pmax = 1 + max(ord(c) - 0x4E00 for _, toks in raw.values() for t in toks for c in t["u"])
    rng = np.random.default_rng(seed)
    out = [None] * len(pl)
    truth = {}
    for g, (idx, toks) in raw.items():
        perm = rng.permutation(pmax)
        votes = collections.defaultdict(collections.Counter)
        for i, t in zip(idx, toks):
            u = ["P%02d" % int(perm[ord(c) - 0x4E00]) for c in t["u"]]
            out[i] = _set(pl[i], u)
            if len(u) == len(pl[i]["u"]) and len(u) > 1:
                for s, l in zip(u, pl[i]["u"]):
                    votes[s][l] += 1
        truth[g] = {s: c.most_common(1)[0][0] for s, c in votes.items()
                    if c.most_common(1)[0][1] >= 0.8 * sum(c.values())}
    return out, truth


def single_key(lang):
    return planted(plain(lang), "all", "single", 0, 109001 if lang == "latin" else 109002)


def timm():
    return sim37.f3_timm(109003)


def _words(name):
    return [list(w) for line in L.load_full_text(name) for w in line["w"]]


TOPIC_SRC = {"latin": ("latin_bede", "latin_caesar"), "italian": ("italian_dante", "italian_prose")}


def topic_two_source(lang, seed):
    """Topic shift: sections alternate between two texts of the same language (herbal, biological, cosmological,
    text_only <- text 1; stars, pharmaceutical, astronomical <- text 2), then ONE substitution key."""
    a, b = TOPIC_SRC[lang]
    wa, wb = _words(a), _words(b)
    sk = sim37.skeleton()
    second = {"stars", "pharmaceutical", "astronomical"}
    ia = ib = 0
    out = []
    for t in sk:
        if t["se"] in second:
            u = wb[ib % len(wb)]; ib += 1
        else:
            u = wa[ia % len(wa)]; ia += 1
        out.append(_set(t, u))
    return planted(out, "all", "single", 0, seed)


def topic_disjoint(lang, seed, ban=0.5):
    """Topic shift by vocabulary: each section bans a random half of the word types (frequency-weighted draw of
    banned types up to `ban` of tokens) and reads the source text skipping banned words; one substitution key."""
    rng = random.Random(seed)
    src = _words(TOPIC_SRC[lang][0])
    wc = collections.Counter("".join(w) for w in src)
    types = list(wc)
    sk = sim37.skeleton()
    secs = sorted({t["se"] for t in sk})
    banned = {}
    tot = sum(wc.values())
    for s in secs:
        rng.shuffle(types)
        b, acc = set(), 0
        for w in types:
            if acc / tot >= ban:
                break
            b.add(w)
            acc += wc[w]
        banned[s] = b
    pos = {s: rng.randrange(len(src)) for s in secs}
    out = []
    for t in sk:
        s = t["se"]
        while "".join(src[pos[s] % len(src)]) in banned[s]:
            pos[s] += 1
        out.append(_set(t, src[pos[s] % len(src)]))
        pos[s] += 1
    return planted(out, "all", "single", 0, seed + 1)


# ------------------------------------------------------------------ H3K corpora
def page_order(toks):
    seen = collections.OrderedDict()
    for t in toks:
        seen.setdefault(t["pg"], 0)
        seen[t["pg"]] += 1
    return seen


def kkey(lang, K, k, seed):
    """Exactly K partial keys (base key + k cyclic re-assignments per key variant; key 1 = base) laid on
    contiguous quire blocks of near-equal token mass."""
    pl = plain(lang)
    po = page_order(pl)
    qs = collections.OrderedDict()
    for pg, n in po.items():
        qs.setdefault(quire(pg), 0)
        qs[quire(pg)] += n
    tot = sum(qs.values())
    grp, acc, gq = {}, 0, 0
    for q, n in qs.items():
        grp[q] = min(K - 1, int(K * (acc + n / 2) / tot))
        acc += n
    rng = random.Random(seed)
    letters = sorted({g for t in pl for g in t["u"]})
    freq = collections.Counter(g for t in pl for g in t["u"])
    top = [a for a, _ in freq.most_common(15)]
    signs = _signs(len(letters))
    sh = signs[:]
    rng.shuffle(sh)
    base = dict(zip(letters, sh))
    keys = [dict(base)]
    for _ in range(K - 1):
        ch = rng.sample(top, k)
        m = dict(base)
        for j in range(k):
            m[ch[j]] = base[ch[(j + 1) % k]]
        keys.append(m)
    out, lab = [], {}
    for t in pl:
        g = grp[quire(t["pg"])]
        lab[t["pg"]] = g
        out.append(_set(t, [keys[g][x] for x in t["u"]]))
    return out, lab
