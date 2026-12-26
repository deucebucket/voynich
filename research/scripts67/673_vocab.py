#!/usr/bin/env python3
"""Round 67 Test 2: concealment vocabulary (prereg scripts67/PREREG67_CONCEALMENT.md).

  python3 673_vocab.py  -> results67/vocab.json
"""
import collections
import json
import random
import re
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import lib67 as G  # noqa: E402

sys.path.insert(0, str(G.BASE / "scripts10"))
import lib10 as L  # noqa: E402

MEAS = ["V1", "V2", "V3", "V4"]
N_PERM = 10000


# ------------------------------------------------------------------ measures
class Lex:
    """Global frequencies, unit shares and one-edit index from a full token stream (unit tuples)."""

    def __init__(self, words):
        self.freq = collections.Counter(words)
        uc = collections.Counter(g for w in words for g in w)
        tot = sum(uc.values())
        self.odd = {g for g, n in uc.items() if n / tot < 0.002}
        frequent = [w for w, n in self.freq.items() if n >= 20]
        self.fw = set(frequent)
        self.fsub, self.fdel = set(), set()
        for w in frequent:
            for i in range(len(w)):
                self.fsub.add(w[:i] + ("\x00",) + w[i + 1:])
                self.fdel.add(w[:i] + w[i + 1:])
        self._var = {}

    def variant(self, w):
        if w not in self._var:
            ok = False
            if self.freq[w] <= 3:
                for i in range(len(w)):
                    if w[:i] + ("\x00",) + w[i + 1:] in self.fsub or w[:i] + w[i + 1:] in self.fw:
                        ok = True
                        break
                ok = ok or (w in self.fdel)
            self._var[w] = ok
        return self._var[w]


def page_table(pages, lex):
    """pages: list of lists of unit tuples -> arrays num[meas], den[meas] per page."""
    num = {m: [] for m in MEAS}
    den = {m: [] for m in MEAS}
    for p in pages:
        n = len(p)
        num["V1"].append(sum(lex.freq[w] == 1 for w in p))
        num["V2"].append(sum(lex.freq[w] <= 3 for w in p))
        num["V4"].append(sum(lex.variant(w) for w in p))
        nu = sum(len(w) for w in p)
        num["V3"].append(sum(g in lex.odd for w in p for g in w))
        for m in ("V1", "V2", "V4"):
            den[m].append(n)
        den["V3"].append(nu)
    return {m: np.array(num[m], float) for m in MEAS}, {m: np.array(den[m], float) for m in MEAS}


def diff(num, den, S):
    S = np.asarray(S, bool)
    return num[S].sum() / den[S].sum() - num[~S].sum() / den[~S].sum()


def perm_test(num, den, S, n=N_PERM, seed=6705):
    S = np.asarray(S, bool)
    k, P = S.sum(), len(S)
    rng = np.random.default_rng(seed)
    idx = np.argsort(rng.random((n, P)), axis=1)[:, :k]
    M = np.zeros((n, P), bool)
    np.put_along_axis(M, idx, True, axis=1)
    sS = (M * num).sum(1) / (M * den).sum(1)
    sN = ((~M) * num).sum(1) / ((~M) * den).sum(1)
    null = sS - sN
    obs = diff(num, den, S)
    mu, sd = float(null.mean()), float(null.std())
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd, "z": (obs - mu) / sd if sd > 0 else None,
            "ratio": float(obs / mu) if mu else None, "p": float((1 + (null >= obs).sum()) / (n + 1)),
            "S_rate": float(num[S].sum() / den[S].sum()), "N_rate": float(num[~S].sum() / den[~S].sum())}


def test_all(pages, S, lex, n=N_PERM, seed=6705, seeds30=False):
    num, den = page_table(pages, lex)
    out = {}
    for m in MEAS:
        r = perm_test(num[m], den[m], S, n, seed)
        if seeds30:
            zs, ps = [], []
            for s in range(30):
                q = perm_test(num[m], den[m], S, 1000, 67500 + s)
                zs.append(q["z"])
                ps.append(q["p"])
            r["seeds30"] = {"z_mean": float(np.mean(zs)), "z_sd": float(np.std(zs)), "p_min": min(ps), "p_max": max(ps)}
        out[m] = r
    return out


# ------------------------------------------------------------------ Voynich
def voynich_pages(toks):
    pg = collections.OrderedDict()
    for t in toks:
        pg.setdefault(t["pg"], []).append(t)
    sel, S = [], []
    for p, ts in pg.items():
        hd = collections.Counter(t["hd"] for t in ts).most_common(1)[0][0]
        cu = collections.Counter(t["cu"] for t in ts).most_common(1)[0][0]
        se = collections.Counter(t["se"] for t in ts).most_common(1)[0][0]
        if hd == "2" and cu == "B":
            sel.append(p)
            S.append(se == "biological")
    return pg, sel, np.array(S)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0] * len(ps), 0
    for r, i in enumerate(order):
        run = max(run, min(1, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def make_variants(w, alphabet, vocab, rng, k=4):
    out = set()
    tries = 0
    while len(out) < k and tries < 500:
        tries += 1
        i = rng.randrange(len(w))
        g = rng.choice(alphabet)
        if g == w[i]:
            continue
        v = w[:i] + (g,) + w[i + 1:]
        if v in vocab or v in out:
            continue
        out.add(v)
    return sorted(out)


def plant(all_words, page_ranges, S, seed, alphabet, n_types=30, rank=(20, 200), wordlist=None):
    """Replace occurrences of chosen types inside S pages with one of 4 fixed variants.
    all_words: full corpus list of unit tuples; page_ranges: list of index lists (selected pages)."""
    rng = random.Random(seed)
    freq = collections.Counter(all_words)
    vocab = set(freq)
    if wordlist is None:
        ranked = [w for w, _ in freq.most_common()]
        types = rng.sample(ranked[rank[0] - 1:rank[1]], n_types)
    else:
        types = [w for w in wordlist if w in vocab]
    var = {w: make_variants(w, alphabet, vocab, rng) for w in types}
    words = list(all_words)
    for idxs, s in zip(page_ranges, S):
        if not s:
            continue
        for i in idxs:
            if words[i] in var and var[words[i]]:
                words[i] = rng.choice(var[words[i]])
    return words, types


# ------------------------------------------------------------------ natural texts
def natural_blocks(words, sizes, offset):
    n = len(words)
    pages, ranges, pos = [], [], offset
    for s in sizes:
        idx = [(pos + j) % n for j in range(s)]
        ranges.append(idx)
        pages.append([words[i] for i in idx])
        pos += s
    return pages, ranges


def salmon():
    lines = open(G.DATA / "raw" / "salmon_aristotle_pg12699.txt", encoding="utf-8", errors="replace").read().split("\n")
    secs = [("masterpiece_I", 89, 1958, True), ("masterpiece_II", 1959, 4018, True),
            ("family_physician", 4019, 4216, False), ("midwife", 4217, 8076, True),
            ("problems", 8077, 10467, False), ("physiognomy", 10468, 11403, False)]
    all_words, chunks, S, names = [], [], [], []
    for name, a, b, sens in secs:
        toks = re.findall(r"[a-z]+", "\n".join(lines[a - 1:b]).lower())
        start = len(all_words)
        all_words += [tuple(t) for t in toks]
        for c in range(0, len(toks), 235):
            n = min(235, len(toks) - c)
            if n < 120:
                continue
            chunks.append(list(range(start + c, start + c + n)))
            S.append(sens)
            names.append(name)
    return all_words, chunks, np.array(S), names


SALMON_LIST = ["womb", "matrix", "privities", "privy", "yard", "testicles", "stones", "seed", "seminal",
               "conception", "conceive", "conceived", "menses", "terms", "flowers", "courses", "coition",
               "copulation", "venery", "virgin", "virginity", "pudenda", "clitoris", "hymen", "lust", "lying",
               "child", "children", "birth", "delivery"]


def summ(res):
    return {m: {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()} for m, r in res.items()}


def main():
    out = {}
    # ---------------- Voynich
    vt = L.load_corpus("voynich_running", version="10b")
    allw = [tuple(t["u"]) for t in vt]
    lex = Lex(allw)
    pg, sel, S = voynich_pages(vt)
    index = {}
    for i, t in enumerate(vt):
        index.setdefault(t["pg"], []).append(i)
    ranges = [index[p] for p in sel]
    pages = [[allw[i] for i in r] for r in ranges]
    sizes = [len(r) for r in ranges]
    out["voynich_units"] = {"pages_S": int(S.sum()), "pages_N": int((~S).sum()), "tokens_S": int(sum(s for s, b in zip(sizes, S) if b)),
                            "tokens_N": int(sum(s for s, b in zip(sizes, S) if not b)), "S_pages": [p for p, b in zip(sel, S) if b],
                            "N_pages": [p for p, b in zip(sel, S) if not b], "odd_units": sorted(map(str, lex.odd))}
    res = test_all(pages, S, lex, seeds30=True)
    out["voynich"] = summ(res)
    print("voynich", {m: (round(res[m]["z"], 2), res[m]["p"]) for m in MEAS}, flush=True)

    # ---------------- natural calibration (Bede, Dante; 30 offsets)
    cal = {}
    for name in ("latin_bede", "italian_dante"):
        toks = L.load_corpus(name, version="10b")
        w = [tuple(t["u"]) for t in toks]
        lx = Lex(w)
        cal[name] = []
        for k in range(30):
            pp, _ = natural_blocks(w, sizes, k * 1000)
            r = test_all(pp, S, lx, n=2000, seed=6705 + k)
            cal[name].append({m: r[m]["z"] for m in MEAS})
        print(name, "done", flush=True)
    zs = {m: [c[m] for n in cal for c in cal[n] if c[m] is not None] for m in MEAS}
    out["calibration"] = {"per_text": cal, "ceiling_p95": {m: float(np.percentile(zs[m], 95)) for m in MEAS},
                          "median": {m: float(np.median(zs[m])) for m in MEAS}}

    # ---------------- Salmon genre control
    sw, chunks, sS, names = salmon()
    slx = Lex(sw)
    spages = [[sw[i] for i in c] for c in chunks]
    sres = test_all(spages, sS, slx)
    out["salmon"] = {"chunks_S": int(sS.sum()), "chunks_N": int((~sS).sum()), "tokens": len(sw),
                     "chunks_by_section": dict(collections.Counter(names)), "result": summ(sres)}
    print("salmon", {m: round(sres[m]["z"], 2) for m in MEAS}, flush=True)
    sl = [tuple(x) for x in SALMON_LIST]
    pw, _ = plant(sw, chunks, sS, 6706, list("abcdefghijklmnopqrstuvwxyz"), wordlist=sl)
    plx = Lex(pw)
    pres = test_all([[pw[i] for i in c] for c in chunks], sS, plx)
    out["salmon_planted"] = {"result": summ(pres), "z_rise": {m: pres[m]["z"] - sres[m]["z"] for m in MEAS},
                             "occurrences_replaced": int(sum(1 for c, s in zip(chunks, sS) if s for i in c if sw[i] in set(sl)))}

    # ---------------- other controls
    ctrl = {}
    bt = L.load_corpus("latin_bede", version="10b")
    bw = [tuple(t["u"]) for t in bt]
    bpages, branges = natural_blocks(bw, sizes, 0)
    ctrl["latin_bede_offset0"] = summ(test_all(bpages, S, Lex(bw)))
    et, _ = L.substitution_encrypt(bt, seed=1)
    ew = [tuple(t["u"]) for t in et]
    ctrl["encrypted_bede_offset0"] = summ(test_all(natural_blocks(ew, sizes, 0)[0], S, Lex(ew)))
    sys.path.insert(0, str(G.BASE / "scripts37"))
    import sim37
    for s in (67001, 67002, 67003):
        tt = [dict(t) for t in sim37.f3_timm(s)]
        tw = [tuple(t["u"]) for t in tt]
        _, tsel, tS = voynich_pages(tt)
        tix = {}
        for i, t in enumerate(tt):
            tix.setdefault(t["pg"], []).append(i)
        ctrl[f"timm_{s}"] = summ(test_all([[tw[i] for i in tix[p]] for p in tsel], tS, Lex(tw)))
    sh = L.shuffle_tokens(vt, "within_page", 67100)
    shw = [tuple(t["u"]) for t in sh]
    ctrl["voynich_shuffled_within_page"] = summ(test_all([[shw[i] for i in r] for r in ranges], S, Lex(shw)))
    flat = [i for r in ranges for i in r]
    perm = flat[:]
    random.Random(67101).shuffle(perm)
    gw = list(allw)
    for i, j in zip(flat, perm):
        gw[i] = allw[j]
    ctrl["voynich_shuffled_across_hand2B"] = summ(test_all([[gw[i] for i in r] for r in ranges], S, Lex(gw)))
    out["controls"] = ctrl
    print("controls done", flush=True)

    # ---------------- positive controls (30 seeds)
    ucount = collections.Counter(g for w in allw for g in w)
    top20 = [g for g, _ in ucount.most_common(20)]
    vp = []
    for s in range(6770, 6800):
        pw, _ = plant(allw, ranges, S, s, top20)
        r = test_all([[pw[i] for i in rr] for rr in ranges], S, Lex(pw), n=2000, seed=s)
        vp.append({m: {"z": r[m]["z"], "p": r[m]["p"]} for m in MEAS})
    out["voynich_planted"] = {"runs": vp, "detected_p01": {m: sum(x[m]["p"] < 0.01 for x in vp) for m in MEAS}}
    lc = collections.Counter(g for w in bw for g in w)
    ltop = [g for g, _ in lc.most_common(20)]
    bp = []
    for s in range(6770, 6800):
        pw, _ = plant(bw, branges, S, s, ltop)
        r = test_all([[pw[i] for i in rr] for rr in branges], S, Lex(pw), n=2000, seed=s)
        bp.append({m: {"z": r[m]["z"], "p": r[m]["p"]} for m in MEAS})
    out["bede_planted"] = {"runs": bp, "detected_p01": {m: sum(x[m]["p"] < 0.01 for x in bp) for m in MEAS}}

    json.dump(out, open(G.RES / "vocab.json", "w"), indent=1)
    print("voynich_planted", out["voynich_planted"]["detected_p01"], "bede_planted", out["bede_planted"]["detected_p01"])


if __name__ == "__main__":
    main()
