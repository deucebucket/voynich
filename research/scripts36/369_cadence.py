#!/usr/bin/env python3
"""Round 36 part C (amendment A2): section / Currier / hand contrast in cadence, and
list-like vs prose-like placement on Latin genre axes.  Writes results36/c_cadence.json.

Features per consecutive 2,000-token block (book order within the unit):
 ttr, rare (book freq <= 2), top10, wlen (units), wl_ac (lag-1 autocorrelation of word
 length, same-page adjacent pairs), rep5 (same word within next 5 tokens, same page),
 edit1 (next word one edit away, same page), wpl_cv (words per line CV), h_next
 (lib10 next_word_cond_entropy, page-bounded).
"""
import sys, pathlib, random, collections, json
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

L = C.L
BLOCK = 2000
N = 1000
FEATS = ["ttr", "rare", "top10", "wlen", "wl_ac", "rep5", "edit1", "wpl_cv", "h_next"]


def feats(block, bookfreq):
    w = [t["w"] for t in block]
    n = len(w)
    c = collections.Counter(w)
    lens = np.array([len(t["u"]) for t in block], float)
    pg = [t["pg"] for t in block]
    same = np.array([pg[i] == pg[i + 1] for i in range(n - 1)])
    a, b = lens[:-1][same], lens[1:][same]
    ac = float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 and a.std() > 0 and b.std() > 0 else 0.0
    rep = 0
    for i in range(n):
        for j in range(i + 1, min(n, i + 6)):
            if pg[j] != pg[i]:
                break
            if w[j] == w[i]:
                rep += 1
                break
    e1 = sum(1 for i in range(n - 1) if same[i] and w[i] != w[i + 1] and L.one_edit(w[i], w[i + 1]))
    wpl = np.array(list(collections.Counter(t["ln"] for t in block).values()), float)
    return [len(c) / n, sum(1 for x in w if bookfreq[x] <= 2) / n,
            sum(v for _, v in c.most_common(10)) / n, float(lens.mean()), ac, rep / n,
            e1 / max(1, int(same.sum())), float(wpl.std() / wpl.mean()),
            float(L.next_word_cond_entropy(block, within="page"))]


def blocks_of(tokens):
    nb = len(tokens) // BLOCK
    return [tokens[i * BLOCK:(i + 1) * BLOCK] for i in range(nb)]


def unit_blocks(tokens, page_unit, bookfreq):
    """page_unit: {page: unit}.  Returns {unit: [feature vectors]} (book order)."""
    by = collections.defaultdict(list)
    for t in tokens:
        u = page_unit.get(t["pg"])
        if u is not None:
            by[u].append(t)
    return {u: [feats(b, bookfreq) for b in blocks_of(ts)] for u, ts in by.items()}


def c1(tokens, page_unit, strata, seed, n=N):
    """unit vs rest distance on standardised block features; null = pages permuted across
    units within strata (page -> stratum)."""
    bookfreq = collections.Counter(t["w"] for t in tokens)

    def dist(pu):
        ub = unit_blocks(tokens, pu, bookfreq)
        allb = np.array([f for v in ub.values() for f in v])
        mu, sd = allb.mean(0), allb.std(0)
        sd[sd == 0] = 1
        out = {}
        for u, v in ub.items():
            if len(v) < 2:
                continue
            Z = (np.array(v) - mu) / sd
            R = (np.array([f for k, vv in ub.items() if k != u for f in vv]) - mu) / sd
            out[u] = float(((Z.mean(0) - R.mean(0)) ** 2).sum())
        return out, ub

    obs, ub = dist(page_unit)
    rng = random.Random(seed)
    pages = list(page_unit)
    nulls = collections.defaultdict(list)
    for _ in range(n):
        pu = {}
        for s in set(strata.values()):
            ps = [p for p in pages if strata[p] == s]
            us = [page_unit[p] for p in ps]
            rng.shuffle(us)
            pu.update(zip(ps, us))
        d, _ = dist(pu)
        for u in obs:
            nulls[u].append(d.get(u, np.nan))
    res = {}
    for u in obs:
        nl = np.array(nulls[u])
        nl = nl[~np.isnan(nl)]
        res[u] = C.null_summary(obs[u], nl, lower=False)
        res[u]["n_blocks"] = len(ub[u])
    us = list(res)
    adj = C.holm([res[u]["p"] for u in us])
    for u, a in zip(us, adj):
        res[u]["p_holm"] = a
        res[u]["differs"] = a < C.ALPHA
    means = {u: dict(zip(FEATS, np.array(v).mean(0).round(4).tolist())) for u, v in ub.items() if v}
    return {"units": res, "feature_means": means}


def genre_axes():
    corp = C.corpora()
    d = json.load(open(C.BASE / "data20" / "genres20.json"))
    texts = {"litany": d["litany_all"]["tokens_natural"], "hymns": d["hymns_core"]["tokens_natural"],
             "psalms": d["psalms"]["tokens_natural"],
             "bede": L.load_corpus("latin_bede", seg="natural", version=C.VERSION),
             "caesar": L.load_corpus("latin_caesar", seg="natural", version=C.VERSION),
             "it_prose": L.load_corpus("italian_prose", seg="natural", version=C.VERSION),
             "dante": L.load_corpus("italian_dante", seg="natural", version=C.VERSION)}
    lat = ["litany", "hymns", "psalms", "bede", "caesar"]
    fb = {}
    for k, ts in texts.items():
        bf = collections.Counter(t["w"] for t in ts)
        bl = blocks_of(ts)
        if k in ("bede", "caesar", "it_prose", "psalms"):
            bl = bl[:12]
        fb[k] = np.array([feats(b, bf) for b in bl])
    allL = np.vstack([fb[k] for k in lat])
    mu, sd = allL.mean(0), allL.std(0)
    sd[sd == 0] = 1
    z = {k: ((fb[k] - mu) / sd).mean(0) for k in lat}
    prose = (z["bede"] + z["caesar"]) / 2
    list_ax = z["litany"] - prose
    verse_ax = (z["hymns"] + z["psalms"]) / 2 - prose
    allI = np.vstack([fb["it_prose"], fb["dante"]])
    mi, si = allI.mean(0), allI.std(0)
    si[si == 0] = 1
    it_verse = ((fb["dante"] - mi) / si).mean(0) - ((fb["it_prose"] - mi) / si).mean(0)
    return {"list": list_ax, "verse": verse_ax, "it_verse": it_verse,
            "n_blocks": {k: len(v) for k, v in fb.items()}, "texts": texts}


def project(vecs_by_unit, axes):
    allb = np.vstack([np.array(v) for v in vecs_by_unit.values() if len(v)])
    mu, sd = allb.mean(0), allb.std(0)
    sd[sd == 0] = 1
    out = {}
    for u, v in vecs_by_unit.items():
        if not len(v):
            continue
        z = ((np.array(v) - mu) / sd).mean(0)
        out[u] = {k: float(z @ ax / np.linalg.norm(ax)) for k, ax in axes.items()}
        out[u]["n_blocks"] = len(v)
    return out


def run_unit_kind(kind):
    corp = C.corpora()
    voy = corp["voynich"]
    if kind == "section":
        page_unit = {t["pg"]: t["se"] for t in voy}
        strata = {t["pg"]: (t["cu"] or "none") for t in voy}
    elif kind == "currier":
        page_unit = {t["pg"]: t["cu"] for t in voy if t["cu"]}
        strata = {p: "all" for p in page_unit}
    elif kind == "hand":
        page_unit = {t["pg"]: t["hd"] for t in voy if t["hd"]}
        strata = {t["pg"]: (t["cu"] or "none") for t in voy if t["hd"]}
    return kind, c1(voy, page_unit, strata, C.SEED + 20)


def controls():
    corp = C.corpora()
    bede = L.load_corpus("latin_bede", seg="natural", version=C.VERSION)
    d = json.load(open(C.BASE / "data20" / "genres20.json"))
    # held-out litany: the part of litany_all not used for the axis (litany_early is a
    # subset of litany_all, so it is not added)
    lit = d["litany_all"]["tokens_natural"][BLOCK:]
    # positive: Bede pages in 5 units + one litany unit (held-out litany tokens: not used
    # in the axis block)
    pages = list(dict.fromkeys(t["pg"] for t in bede))
    k = len(pages) // 5
    pu = {p: f"bede{min(i // k, 4)}" for i, p in enumerate(pages)}
    lt = []
    for t in lit:
        t = dict(t)
        t["pg"] = "LIT_" + t["pg"]
        lt.append(t)
    mixed = bede + lt
    for p in dict.fromkeys(t["pg"] for t in lt):
        pu[p] = "litany"
    strata = {p: "all" for p in pu}
    pos = c1(mixed, pu, strata, C.SEED + 21)
    # negative: Bede only, 6 arbitrary contiguous units
    k6 = len(pages) // 6
    pu6 = {p: f"u{min(i // k6, 5)}" for i, p in enumerate(pages)}
    neg = c1(bede, pu6, {p: "all" for p in pu6}, C.SEED + 22)
    return pos, neg, mixed, pu


def main():
    out = {}
    with Pool(4) as pool:
        res = pool.map(run_unit_kind, ["section", "currier", "hand"])
    for kind, r in res:
        out[f"C1_{kind}"] = r
        print(kind, {u: (round(v["obs"], 2), round(v["null_mean"], 2), v["p_holm"]) for u, v in r["units"].items()}, flush=True)
    pos, neg, mixed, pu = controls()
    out["control_pos_litany_in_bede"] = pos
    out["control_neg_bede_units"] = neg
    print("pos", {u: (round(v["obs"], 2), v["p_holm"]) for u, v in pos["units"].items()})
    print("neg", {u: (round(v["obs"], 2), v["p_holm"]) for u, v in neg["units"].items()})
    ax = genre_axes()
    axes = {"list": ax["list"], "verse": ax["verse"], "it_verse": ax["it_verse"]}
    out["axes"] = {k: dict(zip(FEATS, v.round(3).tolist())) for k, v in axes.items()}
    out["axes_blocks"] = ax["n_blocks"]
    # positive control projection: mixed Latin book units
    bf = collections.Counter(t["w"] for t in mixed)
    by = collections.defaultdict(list)
    for t in mixed:
        by[pu[t["pg"]]].append(t)
    vb = {u: [feats(b, bf) for b in blocks_of(ts)] or [feats(ts, bf)] for u, ts in by.items()}
    out["C2_control_projection"] = project(vb, axes)
    voy = C.corpora()["voynich"]
    bfv = collections.Counter(t["w"] for t in voy)
    for kind, key in (("section", "se"), ("currier", "cu"), ("hand", "hd")):
        by = collections.defaultdict(list)
        for t in voy:
            if t[key]:
                by[t[key]].append(t)
        vb = {}
        for u, ts in by.items():
            bl = blocks_of(ts)
            vb[u] = [feats(b, bfv) for b in bl]
        out[f"C2_{kind}"] = project(vb, axes)
        print(kind, {u: {k: round(x, 2) for k, x in v.items()} for u, v in out[f"C2_{kind}"].items()})
    print("ctrl", out["C2_control_projection"])
    out["_meta"] = {"block": BLOCK, "n_perm": N, "features": FEATS,
                    "note": "units with < 2 blocks are not tested in C1; units with 0 blocks "
                            "(< 2,000 tokens) are not projected"}
    C.dump(out, "c_cadence.json")


if __name__ == "__main__":
    main()
