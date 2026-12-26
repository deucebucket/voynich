#!/usr/bin/env python3
"""Round 36 part B (amendment A2): names.  B1 label types found in running text (exact /
one edit) vs label-shaped random strings; B2 name-like families (shared stem, >= 3
endings) vs length-matched running-text types; B3 zodiac month-page label links;
B4 marginal sequences (descriptive).  Writes results36/b_names.json."""
import sys, pathlib, random, collections, itertools
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

N = 1000
SECS = ["zodiac", "biological", "pharmaceutical", "cosmological", "astronomical", "herbal"]


class OneEdit:
    def __init__(self, vocab):
        self.E = set(vocab)
        self.D = set()
        self.Dp = set()
        for w in self.E:
            for i in range(len(w)):
                d = w[:i] + w[i + 1:]
                self.Dp.add(d)
                self.D.add((d, i))

    def near(self, s):
        if s in self.E or s in self.Dp:
            return True
        for i in range(len(s)):
            d = s[:i] + s[i + 1:]
            if d in self.E or (d, i) in self.D:
                return True
        return False


def bigram_model(words_units):
    m = collections.defaultdict(collections.Counter)
    for u in words_units:
        seq = ["^"] + list(u) + ["$"]
        for a, b in zip(seq, seq[1:]):
            m[a][b] += 1
    return {a: (list(c), np.array(list(c.values()), float) / sum(c.values())) for a, c in m.items()}


def sample_len(model, L, rng, tries=200):
    for _ in range(tries):
        s, cur = [], "^"
        while True:
            opts, p = model[cur]
            nxt = opts[rng.choice(len(opts), p=p)]
            if nxt == "$" or len(s) > L:
                break
            s.append(nxt)
            cur = nxt
        if len(s) == L:
            return "".join(s)
    return "".join(s[:L]) if s else "x"


def b1(label_toks, running_vocab, model_units, seed):
    oe = OneEdit(running_vocab)
    types = sorted({(t["w"], len(t["u"])) for t in label_toks})
    oE = np.mean([w in oe.E for w, _ in types])
    oN = np.mean([oe.near(w) for w, _ in types])
    model = bigram_model(model_units)
    rng = np.random.default_rng(seed)
    # pool of label-shaped strings bucketed by unit length (unconditional samples from
    # the bigram model; a draw takes, for each label type, a string of the same length)
    need = collections.Counter(L for _, L in types)
    buckets = collections.defaultdict(list)
    tries = 0
    while any(len(buckets[L]) < 300 for L in need) and tries < 400000:
        tries += 1
        s_, cur = [], "^"
        while True:
            opts, p = model[cur]
            nxt = opts[rng.choice(len(opts), p=p)]
            if nxt == "$" or len(s_) > 15:
                break
            s_.append(nxt)
            cur = nxt
        if len(s_) in need and len(buckets[len(s_)]) < 300:
            buckets[len(s_)].append("".join(s_))
    for L in need:
        if not buckets[L]:
            buckets[L] = [sample_len(model, L, rng)]
    nE, nN = [], []
    for _ in range(N):
        ss = [buckets[L][rng.integers(len(buckets[L]))] for _, L in types]
        nE.append(np.mean([s in oe.E for s in ss]))
        nN.append(np.mean([oe.near(s) for s in ss]))
    return {"n_types": len(types), "exact": C.null_summary(oE, nE, lower=False),
            "one_edit": C.null_summary(oN, nN, lower=False)}


def families(units_list, drop=1):
    st = collections.defaultdict(set)
    for u in units_list:
        if len(u) > drop:
            st[tuple(u[:-drop])].add(tuple(u[-drop:]))
    fam = {k: v for k, v in st.items() if len(v) >= 3}
    return sum(len(v) for v in fam.values()), fam


def b2(label_units, pool_units, seed):
    label_units = [tuple(u) for u in dict.fromkeys(tuple(u) for u in label_units)]
    bylen = collections.defaultdict(list)
    for u in dict.fromkeys(tuple(u) for u in pool_units):
        bylen[len(u)].append(u)
    rng = random.Random(seed)
    out = {}
    for drop in (1, 2):
        o, fam = families(label_units, drop)
        nl = []
        for _ in range(N):
            samp = [rng.choice(bylen[len(u)]) if bylen[len(u)] else u for u in label_units]
            nl.append(families(samp, drop)[0])
        r = C.null_summary(o, nl, lower=False)
        r["families"] = {"".join(k): sorted("".join(e) for e in v)
                         for k, v in sorted(fam.items(), key=lambda kv: -len(kv[1]))[:15]}
        out[f"drop{drop}"] = r
    out["n_types"] = len(label_units)
    out["pass"] = out["drop1"]["p"] < C.ALPHA
    return out


def main():
    corp = C.corpora()
    va = C.voynich_all()
    run = corp["voynich"]
    rvocab = {t["w"] for t in run}
    labels = [t for t in va if t["lt"] == "label"]
    lab_units = [t["u"] for t in labels]
    out = {"B1": {}, "B2": {}}
    for se in SECS + ["all"]:
        lt = labels if se == "all" else [t for t in labels if t["se"] == se]
        out["B1"][se] = b1(lt, rvocab, lab_units, C.SEED + 11)
        out["B2"][se] = b2([t["u"] for t in lt], [t["u"] for t in run], C.SEED + 12)
        print(se, len(lt), round(out["B1"][se]["one_edit"]["obs"], 3),
              round(out["B1"][se]["one_edit"]["null_mean"], 3), out["B1"][se]["one_edit"]["p"],
              out["B2"][se]["drop1"]["obs"], round(out["B2"][se]["drop1"]["null_mean"], 1),
              out["B2"][se]["drop1"]["p"], flush=True)
    # controls
    names, page_names = C._CACHE["sim_meta"]
    sim = corp["sim"]
    svocab = {t["w"] for t in sim}
    rng = random.Random(C.SEED + 13)
    pos = []
    for t in labels:
        if t["pg"] in page_names:
            w = rng.choice(page_names[t["pg"]])
            pos.append({"w": w, "u": C.L.tokenize(w, version=C.VERSION)})
    used = set(svocab)
    neg_words = C._make_words(random.Random(C.SEED + 14), len(pos), used)
    neg = [{"w": w, "u": C.L.tokenize(w, version=C.VERSION)} for w in neg_words]
    out["controls"] = {"B1_sim_names": b1(pos, svocab, [t["u"] for t in pos], C.SEED + 11),
                       "B1_sim_random": b1(neg, svocab, [t["u"] for t in neg], C.SEED + 11)}
    # B2 positive: planted families mixed into the sim names
    prng = random.Random(C.SEED + 15)
    stems = C._make_words(prng, 20, set(svocab))
    ends = ["dy", "y", "in", "iin", "l", "r", "s", "m", "ol", "ar"]
    planted = [C.L.tokenize(s + e, version=C.VERSION) for s in stems
               for e in prng.sample(ends, prng.randint(3, 5))]
    out["controls"]["B2_planted"] = b2([C.L.tokenize(n, version=C.VERSION) for n in names] + planted,
                                       [t["u"] for t in sim], C.SEED + 12)
    out["controls"]["B2_sim_names_only"] = b2([C.L.tokenize(n, version=C.VERSION) for n in names],
                                              [t["u"] for t in sim], C.SEED + 12)
    lit = C.litany()
    bede = corp["bede"]
    out["controls"]["B2_litany_vs_bede"] = b2([t["u"] for t in lit], [t["u"] for t in bede], C.SEED + 12)
    for k, v in out["controls"].items():
        key = "one_edit" if k.startswith("B1") else "drop1"
        print(k, round(v[key]["obs"], 3), round(v[key]["null_mean"], 3), v[key]["p"])
    # B3 zodiac month pages
    zl = [t for t in labels if t["se"] == "zodiac"]
    pages = [t["pg"] for t in zl]
    words = [t["w"] for t in zl]

    n = len(words)
    M = np.zeros((n, n), bool)
    for i in range(n):
        for j in range(i + 1, n):
            if words[i] == words[j] or C.L.one_edit(words[i], words[j]):
                M[i, j] = True
    P0, _ = C.enc(pages)

    def links(P):
        same = int((M & (P[:, None] == P[None, :])).sum())
        return same, int(M.sum()) - same
    o_s, o_c = links(P0)
    r3 = np.random.default_rng(C.SEED + 16)
    ns, nc = [], []
    for _ in range(N):
        s_, c_ = links(r3.permutation(P0))
        ns.append(s_)
        nc.append(c_)
    out["B3_zodiac"] = {"pages": sorted(set(pages)), "n_labels": len(zl),
                        "within_page_links": C.null_summary(o_s, ns, lower=False),
                        "cross_page_links": C.null_summary(o_c, nc, lower=True)}
    print("B3", o_s, np.mean(ns), o_c, np.mean(nc))
    # B4 marginal sequences
    raw = C.L.load_corpus("voynich_raw", version=C.VERSION)
    rc = collections.Counter(t["w"] for t in run)
    b4 = {}
    for pg in ("f57v", "f66r", "f49v", "f76r", "f75v", "f116v"):
        ts = [t for t in raw if t["pg"] == pg and t["lt"] != "paragraph"]
        b4[pg] = [{"w": t["w"], "lt": t["lt"], "running_freq": rc.get(t["w"], 0)} for t in ts]
    out["B4_marginal"] = b4
    out["_meta"] = {"n": N, "note": "Latin-script month names and the f116v Latin-script line are "
                    "not in the EVA transcription (data24 in_eva_transcription False); not matched."}
    C.dump(out, "b_names.json")


if __name__ == "__main__":
    main()
