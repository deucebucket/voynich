#!/usr/bin/env python3
"""Round 114 Part 2 (prereg scripts114/PREREG114_RESEARCHER_ALPHABETS.md): challenging the widely accepted beliefs
and the published claims. Tests B1 (Currier A/B across scribes), B2 (five scribes vs ink, re-scored), B3 (carving),
B4 (word spaces, transcriber agreement), B5 (sections), H1 (Bax 2014), H3 (Hauer & Kondrak 2016).
Every test runs its positive and negative control first. Seeds 114000 + i.
Usage: python3 1144_challenges.py [test ...]   (default: all). Out: results114/challenges_<test>.json
"""
import collections
import json
import random
import sys
import time
from multiprocessing import Pool

import numpy as np

import lib114 as K

L = K.L
sys.path.insert(0, str(K.BASE / "ledger" / "retests" / "common"))
import retest_common as RC  # noqa: E402

S0 = 114000
NPERM = 50


def log(m):
    print(time.strftime("%H:%M:%S ") + m, flush=True)


# =============================================================== page features / nearest centroid
def pages_of(toks, min_tokens=60):
    by = collections.OrderedDict()
    for t in toks:
        by.setdefault(t["pg"], []).append(t)
    return {p: ts for p, ts in by.items() if len(ts) >= min_tokens}


def majority(ts, key):
    c = collections.Counter(t.get(key) for t in ts)
    return c.most_common(1)[0][0]


def featurize(pages, kind="word", top=200):
    """pages: {pg: tokens} -> (ids, X rows L2-normalised relative frequencies over the top features)"""
    def feats(ts):
        if kind == "word":
            return [t["w"] for t in ts]
        out = []
        for t in ts:
            u = t["u"]
            out.extend(a + "|" + b for a, b in zip(u, u[1:]))
        return out
    cnt = {p: collections.Counter(feats(ts)) for p, ts in pages.items()}
    tot = collections.Counter()
    for c in cnt.values():
        tot.update(c)
    vocab = [w for w, _ in tot.most_common(top)]
    ids = list(pages)
    X = np.array([[cnt[p][w] for w in vocab] for p in ids], float)
    X /= np.maximum(X.sum(1, keepdims=True), 1)
    X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
    return ids, X


def centroid_predict(Xtr, ytr, Xte):
    labs = sorted(set(ytr))
    C = np.array([Xtr[np.array(ytr) == l].mean(0) for l in labs])
    C /= np.maximum(np.linalg.norm(C, axis=1, keepdims=True), 1e-12)
    return [labs[i] for i in (Xte @ C.T).argmax(1)]


def lopo_bal_acc(X, y):
    y = list(y)
    pred = []
    for i in range(len(y)):
        m = np.ones(len(y), bool); m[i] = False
        ytr = [y[j] for j in range(len(y)) if m[j]]
        if len(set(ytr)) < len(set(y)):
            pred.append(None); continue
        pred.append(centroid_predict(X[m], ytr, X[i:i + 1])[0])
    accs = []
    for l in sorted(set(y)):
        idx = [i for i in range(len(y)) if y[i] == l]
        accs.append(np.mean([pred[i] == l for i in idx]))
    return float(np.mean(accs))


def perm_null(fn, y, n=NPERM, seed=S0):
    vals = []
    for s in range(n):
        r = random.Random(seed + s)
        yy = list(y); r.shuffle(yy)
        vals.append(fn(yy))
    return vals


# =============================================================== B1 Currier A/B across scribes
def b1_transfer(X, ids, train_lab, test_ids_idx, target):
    """train on (indices, labels), predict test indices; share predicted == target"""
    tr_idx = [i for i, _ in train_lab]
    ytr = [l for _, l in train_lab]
    pred = centroid_predict(X[tr_idx], ytr, X[test_ids_idx])
    return float(np.mean([p == target for p in pred])), pred


def b1_case(X, ids, train_lab, test_idx, target):
    real, pred = b1_transfer(X, ids, train_lab, test_idx, target)
    ys = [l for _, l in train_lab]
    def fn(yy):
        return b1_transfer(X, ids, [(i, l) for (i, _), l in zip(train_lab, yy)], test_idx, target)[0]
    return K.zsum(real, perm_null(fn, ys)), pred


def test_b1():
    out = {}
    # ---- controls: pseudo pages of the language texts on the Voynich skeleton
    bede, caes, dante, ital = (pages_of(L.load_corpus(n)) for n in ("latin_bede", "latin_caesar", "italian_dante", "italian_prose"))
    rng = random.Random(S0)
    def pick(d, k, tag):
        ks = list(d)[:]
        rng.shuffle(ks)
        return {f"{tag}:{p}": d[p] for p in ks[:k]}
    for kind in ("word", "bigram"):
        tr = {**pick(bede, 60, "bede"), **pick(dante, 60, "dante")}
        te = {**pick(caes, 40, "caes"), **pick(ital, 40, "ital")}
        allp = {**tr, **te}
        ids, X = featurize(allp, kind)
        ix = {p: i for i, p in enumerate(ids)}
        train_lab = [(ix[p], "L" if p.startswith("bede") else "I") for p in tr]
        tc = [ix[p] for p in te if p.startswith("caes")]
        ti = [ix[p] for p in te if p.startswith("ital")]
        pos_c, _ = b1_case(X, ids, train_lab, tc, "L")
        pos_i, _ = b1_case(X, ids, train_lab, ti, "I")
        # negative: Bede pages with random labels, classify Caesar
        bl = [(ix[p], "L") for p in tr if p.startswith("bede")]
        r2 = random.Random(S0 + 999)
        neg_lab = [(i, r2.choice("AB")) for i, _ in bl]
        neg, _ = b1_case(X, ids, neg_lab, tc, "B")
        out[f"controls_{kind}"] = {"positive_caesar_as_latin": pos_c, "positive_italprose_as_italian": pos_i,
                                   "negative_random_labels_caesar": neg,
                                   "positive_pass": pos_c["real"] >= 0.9 and pos_i["real"] >= 0.9,
                                   "negative_pass": neg["z"] is None or abs(neg["z"]) < 2}
    # ---- Voynich
    voy = pages_of(L.load_corpus("voynich_running", version="10b"))
    meta = {p: (majority(ts, "cu"), majority(ts, "hd"), majority(ts, "se")) for p, ts in voy.items()}
    out["pages"] = {"n": len(voy), "by_cu_hand": dict(collections.Counter(f"{c}/{h}" for c, h, _ in meta.values()))}
    for kind in ("word", "bigram"):
        ids, X = featurize(voy, kind)
        ix = {p: i for i, p in enumerate(ids)}
        res = {}
        train = [(ix[p], "A") for p in ids if meta[p][:2] == ("A", "1")] + \
                [(ix[p], "B") for p in ids if meta[p][:2] == ("B", "2")]
        t35 = [ix[p] for p in ids if meta[p][0] == "B" and meta[p][1] in ("3", "5")]
        s, pred = b1_case(X, ids, train, t35, "B")
        res["B1a_transfer_h3h5_B"] = {**s, "n_test": len(t35), "n_train": len(train),
                                      "pass": s["real"] >= 0.8 and (s["z"] or 0) >= 3}
        res["B1a_by_hand"] = {h: float(np.mean([pp == "B" for pp, i in zip(pred, t35) if meta[ids[i]][1] == h]))
                              for h in ("3", "5")}
        a3 = [ix[p] for p in ids if meta[p][:2] == ("A", "3")]
        if a3:
            _, pa = b1_transfer(X, ids, train, a3, "A")
            res["B1a_hand3_A_pages"] = {ids[i]: pp for i, pp in zip(a3, pa)}
        herb = [p for p in ids if meta[p][2] == "herbal" and meta[p][0] in ("A", "B")]
        Xh = X[[ix[p] for p in herb]]
        yh = [meta[p][0] for p in herb]
        real = lopo_bal_acc(Xh, yh)
        res["B1b_within_herbal"] = {**K.zsum(real, perm_null(lambda yy: lopo_bal_acc(Xh, yy), yh)),
                                    "n": dict(collections.Counter(yh))}
        res["B1b_within_herbal"]["pass"] = (res["B1b_within_herbal"]["z"] or 0) >= 3
        bp = [p for p in ids if meta[p][0] == "B" and meta[p][1] in ("2", "3", "5")]
        Xb = X[[ix[p] for p in bp]]
        yb = [meta[p][1] for p in bp]
        real = lopo_bal_acc(Xb, yb)
        res["B1c_hands_within_B"] = {**K.zsum(real, perm_null(lambda yy: lopo_bal_acc(Xb, yy), yb)),
                                     "n": dict(collections.Counter(yb)), "chance": 1 / 3}
        # B1c within one section (herbal B) to separate scribe from section: hands 2 vs 3 vs 5 on herbal B pages
        hb = [p for p in bp if meta[p][2] == "herbal"]
        Xhb = X[[ix[p] for p in hb]]
        yhb = [meta[p][1] for p in hb]
        if len(set(yhb)) > 1:
            real = lopo_bal_acc(Xhb, yhb)
            res["B1c_hands_within_B_herbal"] = {**K.zsum(real, perm_null(lambda yy: lopo_bal_acc(Xhb, yy), yhb)),
                                                "n": dict(collections.Counter(yhb))}
        out[f"voynich_{kind}"] = res
    return out


# =============================================================== B2 five scribes vs ink (re-score round 95)
def test_b2():
    d = json.loads((K.BASE / "results95/font_v3/hand_test.json").read_text())
    rank = d["overall"]["all"]["ranking"]
    scored = [(g, a, z) for g, a, z in rank if z is not None]
    n = len(rank)            # prereg: Bonferroni over all 19 glyph types in the ranking (z >= 2.9)
    from statistics import NormalDist
    zc = NormalDist().inv_cdf(1 - 0.05 / n) if n else None
    passing = [g for g, a, z in scored if z >= zc]
    ctrl = d["controls"]
    planted = [v["planted"] for v in ctrl.values() if v["planted"] is not None]
    same = [v["same_hand"] for v in ctrl.values() if v["same_hand"] is not None]
    o = d["overall"]
    res = {"source": "results95/font_v3/hand_test.json (round 95; result known before the prereg)",
           "method": d["method"], "n_glyph_types_scored": n, "bonferroni_z": round(zc, 3),
           "passing_glyphs": passing, "planted_median": float(np.median(planted)),
           "same_hand_median": float(np.median(same)),
           "all": o["all"], "herbal": o["herbal"]}
    res["controls_pass"] = res["planted_median"] >= 0.8 and res["same_hand_median"] <= 0.6
    res["margin_all"] = o["all"]["mean_balanced_acc"] - o["all"]["mean_null"]
    res["verdict"] = ("blind" if not res["controls_pass"] else
                      "full" if len(passing) >= 2 and res["margin_all"] >= 0.10 else
                      "partial" if len(passing) >= 2 else "fail")
    return res


# =============================================================== alphagram (H3) - used by B3
def pair_matrix(words_units, idx):
    k = len(idx)
    b = np.zeros((k, k))
    exp = 0.0
    for u in words_units:
        a = [idx[x] for x in u]
        for i in range(len(a)):
            for j in range(i + 1, len(a)):
                if a[i] != a[j]:
                    b[a[i], a[j]] += 1
                    exp += 0.5
    return b, exp


def order_cost(b, order):
    o = np.array(order)
    M = b[np.ix_(o, o)]
    return float(np.tril(M, -1).sum())        # later-ranked letter occurs first


def greedy_order(b, init, rng, max_idle=10):
    order = list(init)
    best = order_cost(b, order)
    idle = 0
    while idle < max_idle:
        improved = False
        letters = list(order)
        rng.shuffle(letters)
        for x in letters:
            o = [y for y in order if y != x]
            A = b[x, o]          # x before y in a word: bad if y ranks before x
            B = b[o, x]          # y before x in a word: bad if y ranks after x
            ca = np.concatenate([[0], np.cumsum(A)])
            cb = np.concatenate([[0], np.cumsum(B)])
            cost = ca + (cb[-1] - cb)
            p = int(cost.argmin())
            new = o[:p] + [x] + o[p:]
            c = order_cost(b, new)
            if c < best - 1e-9:
                best, order, improved = c, new, True
        idle = 0 if improved else idle + 1
    return best, order


def alphagram_stats(words_units, seed, n_tokens=10000, restarts=30):
    rng = random.Random(seed)
    ws = [u for u in words_units if len(u) > 1]
    if len(ws) > n_tokens:
        ws = rng.sample(ws, n_tokens)
    first = []
    for u in ws:
        for x in u:
            if x not in first:
                first.append(x)
    idx = {x: i for i, x in enumerate(first)}
    b, exp = pair_matrix(ws, idx)
    init = list(range(len(first)))
    best = order_cost(b, init)
    best_order = init
    for r in range(restarts):
        start = init if r == 0 else rng.sample(init, len(init))
        c, o = greedy_order(b, start, rng)
        if c < best:
            best, best_order = c, o
    lb = float(np.minimum(b, b.T).sum() / 2)
    n = len(ws)
    return {"min": best / n, "expected": exp / n, "lower_bound": lb / n,
            "ratio": (exp / best) if best > 0 else float("inf"), "order": "".join(
                (first[i] if len(first[i]) == 1 else f"[{first[i]}]") for i in best_order)}


def _ag_job(args):
    name, wu, seed, n_tok, restarts = args
    return name, alphagram_stats(wu, seed, n_tok, restarts)


# =============================================================== carvings for B3 / H3
def file_words(alpha):
    """paragraph-text words of an alphabet's own file, as code lists"""
    kind = K.FILES[alpha][1]
    out = []
    for r in K.read_ivtff(alpha):
        if len(r["type"]) < 2 or r["type"][1] != "P":
            continue
        for w in K.words(K.clean(r["raw"])):
            if "?" in w or (kind == "eva" and ("*" in w or "!" in w)):
                continue
            u = K.codes(w, kind)
            if u:
                out.append(u)
    return out


def bede_carvings():
    toks = L.load_corpus("latin_bede")
    letters = [list(t["w"]) for t in toks]
    minim = {"m": "iii", "n": "ii", "u": "ii", "w": "iiii"}
    minims = [list("".join(minim.get(c, c) for c in t["w"])) for t in toks]
    lig = [K.carve_letters(t["w"], ["qu", "us", "um", "er"]) for t in toks]
    perm = sorted(set(c for w in letters for c in w))
    rr = random.Random(S0 + 7)
    sh = perm[:]; rr.shuffle(sh)
    rel = dict(zip(perm, sh))
    relab = [[rel[c] for c in w] for w in letters]
    return {"bede_letters": letters, "bede_minims": minims, "bede_ligatures": lig, "bede_relabelled": relab}


def voynich_carvings():
    voy = L.load_corpus("voynich_running", version="10b")
    zl_letters = []
    stolfi = []
    for t in voy:
        zl_letters.append(K.codes(t["w"], "eva"))
        stolfi.append(K.stolfi_carve(t["w"]))
    c = {"voy_10b_glyphs": [t["u"] for t in voy], "voy_eva_letters_10b": zl_letters, "voy_stolfi_elements": stolfi}
    for a in ("eva", "takahashi", "rf1b", "currier", "fsg", "v101"):
        c[f"voy_file_{a}"] = file_words(a)
    return c


def h2_of(wu):
    return L.H2([{"u": u} for u in wu])


def test_b3():
    out = {"controls": {}, "voynich": {}, "languages": {}}
    bc = bede_carvings()
    for k, wu in bc.items():
        out["controls"][k] = {"h2": h2_of(wu), "units_per_word": float(np.mean([len(u) for u in wu])),
                              "inventory": len({x for u in wu for x in u})}
    c = out["controls"]
    out["positive_pass"] = max(abs(c["bede_minims"]["h2"] - c["bede_letters"]["h2"]),
                               abs(c["bede_ligatures"]["h2"] - c["bede_letters"]["h2"])) >= 0.15
    out["negative_pass"] = abs(c["bede_relabelled"]["h2"] - c["bede_letters"]["h2"]) <= 0.001
    for n in ("italian_dante", "latin_caesar", "italian_prose"):
        wu = [list(t["w"]) for t in L.load_corpus(n)]
        out["languages"][n] = {"h2": h2_of(wu), "units_per_word": float(np.mean([len(u) for u in wu]))}
    vc = voynich_carvings()
    for k, wu in vc.items():
        out["voynich"][k] = {"h2": h2_of(wu), "units_per_word": float(np.mean([len(u) for u in wu])),
                             "inventory": len({x for u in wu for x in u}), "words": len(wu)}
    lang_min = min([v["h2"] for v in out["controls"].values()] + [v["h2"] for v in out["languages"].values()])
    out["lowest_language_control_h2"] = lang_min
    out["voynich_h2_range"] = [min(v["h2"] for v in out["voynich"].values()), max(v["h2"] for v in out["voynich"].values())]
    out["pass"] = all(v["h2"] < lang_min for v in out["voynich"].values())
    return out


def test_h3():
    jobs = []
    vc = voynich_carvings()
    bc = bede_carvings()
    dante = [list(t["w"]) for t in L.load_corpus("italian_dante")]
    sets = {"voy_file_currier": vc["voy_file_currier"], "voy_eva_letters_10b": vc["voy_eva_letters_10b"],
            "voy_10b_glyphs": vc["voy_10b_glyphs"], "voy_file_v101": vc["voy_file_v101"],
            "voy_file_fsg": vc["voy_file_fsg"], "voy_stolfi_elements": vc["voy_stolfi_elements"],
            "bede_letters": bc["bede_letters"], "dante_letters": dante,
            "bede_alphagrams": [sorted(u) for u in bc["bede_letters"]],
            "timm_schinner_generator": [t["u"] for t in RC.load_timm_schinner()],
            "naibbe_ciphertext": [t["u"] for t in RC.load_naibbe()]}
    rr = random.Random(S0 + 3)
    shuf = []
    for u in vc["voy_file_currier"]:
        v = u[:]; rr.shuffle(v); shuf.append(v)
    sets["voy_currier_shuffled_in_word"] = shuf
    NS = 30
    for name, wu in sets.items():
        for s in range(NS):
            jobs.append((name, wu, S0 + s, 10000, 30 if name.startswith("voy_file_currier") else 10))
    res = collections.defaultdict(list)
    with Pool(2) as pool:
        for i, (name, r) in enumerate(pool.imap_unordered(_ag_job, jobs, chunksize=2)):
            res[name].append(r)
            if i % 40 == 0:
                log(f"H3 alphagram {i}/{len(jobs)}")
    out = {}
    for name, rs in res.items():
        rat = np.array([r["ratio"] for r in rs])
        out[name] = {"n_samples": len(rs), "ratio_mean": float(rat.mean()), "ratio_sd": float(rat.std(ddof=1)),
                     "min_mean": float(np.mean([r["min"] for r in rs])),
                     "expected_mean": float(np.mean([r["expected"] for r in rs])),
                     "lower_bound_mean": float(np.mean([r["lower_bound"] for r in rs])),
                     "example_order": rs[0]["order"]}
    v = out["voy_file_currier"]
    out["_verdicts"] = {
        "positive_pass": out["bede_alphagrams"]["ratio_mean"] >= 20 or out["bede_alphagrams"]["min_mean"] <= 0.05,
        "negative_pass": out["bede_letters"]["ratio_mean"] < 2 and out["dante_letters"]["ratio_mean"] < 2
        and out["voy_currier_shuffled_in_word"]["ratio_mean"] < 1.5,
        "replicates_gt4": v["ratio_mean"] > 4,
        "generator_gt4": {g: out[g]["ratio_mean"] > 4 for g in ("timm_schinner_generator", "naibbe_ciphertext")},
        "carvings_gt4": {k: out[k]["ratio_mean"] > 4 for k in out if k.startswith("voy_") and "shuffled" not in k},
    }
    return out


# =============================================================== B4 word spaces: transcriber agreement
def boundaries(text):
    """'ab.c,de' -> (letters, {pos: '.' or ','}) with pos = number of letters before the boundary"""
    letters, b = [], {}
    for ch in text:
        if ch in ".,":
            if letters and len(letters) not in b:
                b[len(letters)] = ch
        else:
            letters.append(ch)
    n = len(letters)
    return "".join(letters), {p: c for p, c in b.items() if 0 < p < n}


def agree(bz, bo, kind):
    ps = [p for p, c in bz.items() if c == kind]
    return (sum(1 for p in ps if p in bo), len(ps))


def test_b4():
    out = {}
    zl = K.lines("eva")
    for other in ("takahashi", "rf1b"):
        ol = K.lines(other)
        pairs = []
        for loc, (lt, t) in zl.items():
            if loc not in ol or "?" in t:
                continue
            lz, bz = boundaries(t)
            lo, bo = boundaries(ol[loc][1])
            if lz == lo and len(lz) > 3:
                pairs.append((len(lz), bz, bo))
        res = {"lines": len(pairs)}
        for kind in (".", ","):
            a = sum(agree(bz, bo, kind)[0] for _, bz, bo in pairs)
            n = sum(agree(bz, bo, kind)[1] for _, bz, bo in pairs)
            real = a / n if n else None
            vals = []
            for s in range(NPERM):
                r = random.Random(S0 + s)
                aa = nn = 0
                for L_, bz, bo in pairs:
                    k = sum(1 for c in bz.values() if c == kind)
                    if not k:
                        continue
                    pos = r.sample(range(1, L_), min(k, L_ - 1))
                    aa += sum(1 for p in pos if p in bo); nn += len(pos)
                vals.append(aa / nn)
            res[kind] = {**K.zsum(real, vals), "n_boundaries": n}
        res["pass"] = (res["."]["z"] or 0) >= 10
        out[f"zl_vs_{other}"] = res
    # controls on Bede (natural lines)
    bede = L.load_corpus("latin_bede", seg="natural")
    lines = collections.OrderedDict()
    for t in bede:
        lines.setdefault(t["ln"], []).append(t["w"])
    r = random.Random(S0 + 500)
    def text_of(ws):
        return ".".join(ws)
    pos_pairs, neg_pairs = [], []
    for ws in list(lines.values())[:3000]:
        lz, bz = boundaries(text_of(ws))
        if len(lz) < 4:
            continue
        # positive: second transcriber = same spaces, 2% deleted and 2% inserted
        bo = {p: c for p, c in bz.items() if r.random() > 0.02}
        for p in range(1, len(lz)):
            if r.random() < 0.02 * len(bz) / max(len(lz), 1):
                bo[p] = "."
        pos_pairs.append((len(lz), bz, bo))
        k = len(bz)
        neg_pairs.append((len(lz), bz, {p: "." for p in r.sample(range(1, len(lz)), min(k, len(lz) - 1))}))
    for tag, pairs in (("positive_bede_2pct", pos_pairs), ("negative_bede_random_respace", neg_pairs)):
        a = sum(agree(bz, bo, ".")[0] for _, bz, bo in pairs)
        n = sum(agree(bz, bo, ".")[1] for _, bz, bo in pairs)
        vals = []
        for s in range(NPERM):
            rr = random.Random(S0 + s)
            aa = nn = 0
            for L_, bz, bo in pairs:
                pos = rr.sample(range(1, L_), min(len(bz), L_ - 1))
                aa += sum(1 for p in pos if p in bo); nn += len(pos)
            vals.append(aa / nn)
        out[tag] = K.zsum(a / n, vals)
    out["positive_pass"] = out["positive_bede_2pct"]["real"] >= 0.95
    out["negative_pass"] = abs(out["negative_bede_random_respace"]["z"] or 0) < 3
    out["cited"] = {"round74_C2_F1": "0.853-0.864 in five transliterations (scripts74/REPORT74_BOUNDARY_CORES_CARVING.md)",
                    "round81_ink_gaps": "spaces are in the ink: anchored junctions AUC 0.981 (scripts81)"}
    return out


# =============================================================== B5 sections
def test_b5():
    out = {}
    bede, caes, dante = (pages_of(L.load_corpus(n)) for n in ("latin_bede", "latin_caesar", "italian_dante"))
    rng = random.Random(S0 + 11)
    pp = {}
    for tag, d in (("bede", bede), ("caes", caes), ("dante", dante)):
        ks = list(d); rng.shuffle(ks)
        for p in ks[:40]:
            pp[f"{tag}:{p}"] = d[p]
    ids, X = featurize(pp, "word")
    y = [p.split(":")[0] for p in ids]
    real = lopo_bal_acc(X, y)
    out["positive_three_texts"] = K.zsum(real, perm_null(lambda yy: lopo_bal_acc(X, yy), y))
    # negative: Bede pages labelled by the Voynich section of the skeleton page they occupy
    voy = L.load_corpus("voynich_running", version="10b")
    sec_of_pg = {}
    for t in voy:
        sec_of_pg.setdefault(t["pg"], t["se"])
    skel_pages = sorted({t["pg"] for t in voy})
    bede_all = L.load_corpus("latin_bede")
    bpg = pages_of(bede_all)
    # the pseudo pages of a control follow the Voynich pages in a seeded order; map by rank of first token
    order_b = list(bpg)
    vpages = pages_of(voy)
    vorder = list(vpages)
    lab = {}
    # match by size: pseudo page i has the same token count as some Voynich page; label by a Voynich page of equal size
    size_to_sec = collections.defaultdict(list)
    for p in vorder:
        size_to_sec[len(vpages[p])].append(sec_of_pg[p])
    for p in order_b:
        cands = size_to_sec.get(len(bpg[p]))
        if cands:
            lab[p] = cands.pop(0)
    keep = [p for p in order_b if p in lab and lab[p] in ("herbal", "biological", "stars", "pharmaceutical")]
    ids, X = featurize({p: bpg[p] for p in keep}, "word")
    y = [lab[p] for p in ids]
    real = lopo_bal_acc(X, y)
    out["negative_bede_skeleton_sections"] = {**K.zsum(real, perm_null(lambda yy: lopo_bal_acc(X, yy), y)),
                                              "n": dict(collections.Counter(y))}
    out["positive_pass"] = out["positive_three_texts"]["real"] >= 0.9
    out["negative_pass"] = abs(out["negative_bede_skeleton_sections"]["z"] or 0) < 3
    vp = pages_of(voy)
    meta = {p: (majority(ts, "cu"), majority(ts, "se")) for p, ts in vp.items()}
    for cu in ("A", "B"):
        ps = [p for p in vp if meta[p][0] == cu]
        cnt = collections.Counter(meta[p][1] for p in ps)
        ok = {s for s, n in cnt.items() if n >= 5 and s not in ("text_only",)}
        ps = [p for p in ps if meta[p][1] in ok]
        if len(ok) < 2:
            continue
        ids, X = featurize({p: vp[p] for p in ps}, "word")
        y = [meta[p][1] for p in ids]
        real = lopo_bal_acc(X, y)
        out[f"voynich_{cu}"] = {**K.zsum(real, perm_null(lambda yy: lopo_bal_acc(X, yy), y)),
                                "n": dict(collections.Counter(y)), "chance": 1 / len(ok)}
    out["pass"] = (out.get("voynich_B", {}).get("z") or 0) >= 3
    # exploratory (not preregistered; see report Deviations): section within one scribe (hand 2: herbal vs
    # biological), so that section is not carried by a change of scribe
    h2p = [p for p, ts in vp.items() if majority(ts, "hd") == "2" and meta[p][1] in ("herbal", "biological")]
    ids, X = featurize({p: vp[p] for p in h2p}, "word")
    y = [meta[p][1] for p in ids]
    real = lopo_bal_acc(X, y)
    out["exploratory_within_hand2"] = {**K.zsum(real, perm_null(lambda yy: lopo_bal_acc(X, yy), y)),
                                       "n": dict(collections.Counter(y)), "chance": 0.5}
    return out


# =============================================================== H1 Bax 2014
BAX_UNITS = ["cth", "ckh", "cph", "cfh", "ch", "sh", "iin", "in", "ee"]
BAX_VALUE = {"k": "K", "y": "N", "d": "T", "r": "R", "m": "R", "n": "R", "sh": "X", "s": "S",
             "in": "R", "iin": "R"}          # vowel part of in (/ir/) and iin (/ur/) dropped; o a e ee are vowels
BAX_VOWELS = {"o", "a", "e", "ee"}
BAX_WORDS = {  # Bax's readings (his proposals), EVA as in ZL3b / corpus 10b
    "kydainy": ("f2r", "KNT/ə/IRN, Centaurea"), "koaiin": ("f3v", "KA/ə/UR, 'kaur' hellebore"),
    "kooiin": ("f29v", "KA/ə/UR (Nigella sativa)"), "shor": ("f29v", "CHAR, second word of f29v"),
    "keedey": ("f31r", "KOOTON, cotton"), "ksor": ("f27r", "KSAR, 'kesar' crocus"),
    "poror": ("f15v", "contains OROR, 'arar' juniper"), "orom": ("f16r", "OROM, 'arar' in final form"),
    "doaro": ("f68r3", "T A ə R N, Taurus (label by the Pleiades; ZL reads the last sign o)"),
    "shaiin": ("f2r", "CH/ə/UR, Chiron (second word of the second paragraph)"),
    "keeredal": ("f41v", "coriander page, first word (KOO... reading)"),
}
TARGETS = ["KNTRN", "KR", "RR", "TRN", "KTN", "KSR", "XR", "XRR"]


def skeleton(units, val, vowels):
    out = []
    for u in units:
        if u in vowels:
            continue
        v = val.get(u)
        if v is None:
            return None          # a sign with no value: the word cannot be read under the mapping
        out.append(v)
    s = "".join(out)
    return s


def bax_score(words, val, vowels):
    sk = {skeleton(u, val, vowels) for u in words}
    return sum(1 for t in TARGETS if t in sk)


def test_h1():
    out = {}
    voy = L.load_corpus("voynich_running", version="10b")
    allv = L.load_corpus("voynich_all", version="10b")
    carve = lambda w: K.carve_letters(w, BAX_UNITS)
    signs = set(BAX_VALUE) | BAX_VOWELS
    # H1a coverage
    cov_tok = np.mean([all(u in signs for u in carve(t["w"])) for t in voy])
    types = {t["w"] for t in voy}
    cov_typ = np.mean([all(u in signs for u in carve(w)) for w in types])
    cw = collections.Counter(t["w"] for t in allv)
    out["H1a_coverage"] = {"token_share_fully_readable": float(cov_tok), "type_share_fully_readable": float(cov_typ),
                           "name_words_share_of_tokens": sum(cw[w] for w in BAX_WORDS) / len(allv)}
    # H1b specificity
    pages_of_w = collections.defaultdict(collections.Counter)
    for t in allv:
        pages_of_w[t["w"]][t["pg"]] += 1
    spec = {}
    for w, (pg, gloss) in BAX_WORDS.items():
        d = pages_of_w.get(w, {})
        tot = sum(d.values())
        spec[w] = {"bax_page": pg, "bax_reading": gloss, "occurrences": tot, "pages": len(d),
                   "share_on_bax_page": (d.get(pg, 0) / tot) if tot else None}
    # baseline: first words of herbal pages
    first = {}
    for t in voy:
        if t["se"] == "herbal" and t["pg"] not in first:
            first[t["pg"]] = t["w"]
    fw_pages = [len(pages_of_w[w]) for w in first.values()]
    out["H1b_specificity"] = {"words": spec, "herbal_first_words": len(first),
                              "baseline_pages_per_first_word_median": float(np.median(fw_pages)),
                              "baseline_share_on_one_page": float(np.mean([n == 1 for n in fw_pages]))}
    # H1c chance rate
    cand_by_page = collections.defaultdict(list)
    for t in voy:
        if t["se"] == "herbal" and len(cand_by_page[t["pg"]]) < 3:
            cand_by_page[t["pg"]].append(carve(t["w"]))
    for pg in ("f68r3",):
        cand_by_page[pg] = [carve(t["w"]) for t in allv if t["pg"] == pg]   # Bax's Taurus label page
    cands = [u for ws in cand_by_page.values() for u in ws]
    bax = bax_score(cands, BAX_VALUE, BAX_VOWELS)
    freq = collections.Counter(u for t in voy for u in carve(t["w"]))
    pool = [u for u, n in freq.most_common() if n >= 100 and u not in BAX_VOWELS]
    vals = list(BAX_VALUE.values())
    def rand_map(r):
        us = r.sample(pool, len(vals))
        return dict(zip(us, vals))
    null = []
    for s in range(1000):
        r = random.Random(S0 + s)
        null.append(bax_score(cands, rand_map(r), BAX_VOWELS))
    null = np.array(null)
    out["H1c_chance"] = {"candidates": len(cands), "bax_score": bax, "targets": TARGETS,
                         "null_mean": float(null.mean()), "null_p95": float(np.percentile(null, 95)),
                         "share_random_ge_bax": float((null >= bax).mean()),
                         "pass_beyond_chance": bool(bax > np.percentile(null, 95)), "sign_pool": pool}
    # positive control: plant 7 targets encoded under a random mapping into 7 herbal first words
    r = random.Random(S0 + 77)
    M = rand_map(r)
    inv = collections.defaultdict(list)
    for u, v in M.items():
        inv[v].append(u)
    planted = [u[:] for u in cands]
    for k, tgt in enumerate(TARGETS[:7]):
        word = []
        for ch in tgt:
            word += [inv[ch][0], "o"]
        planted[k * 3] = word
    pos_score = bax_score(planted, M, BAX_VOWELS)
    pos_null = np.array([bax_score(planted, rand_map(random.Random(S0 + 5000 + s)), BAX_VOWELS) for s in range(1000)])
    out["H1c_positive_control"] = {"planted_mapping_score": pos_score, "null_p99": float(np.percentile(pos_null, 99)),
                                   "pass": bool(pos_score >= 7 and pos_score > np.percentile(pos_null, 99))}
    # H1d (exploratory, added after seeing H1c; see report Deviations): the same chance test with the pages Bax
    # read removed, so the mapping is scored only on words it was not fitted to.
    bax_pages = {pg for pg, _ in BAX_WORDS.values()}
    held = [u for pg, ws in cand_by_page.items() if pg not in bax_pages for u in ws]
    hb = bax_score(held, BAX_VALUE, BAX_VOWELS)
    hn = np.array([bax_score(held, rand_map(random.Random(S0 + s)), BAX_VOWELS) for s in range(1000)])
    hits = sorted({"".join(K.carve_letters("".join(u), [])) for u in held
                   if skeleton(u, BAX_VALUE, BAX_VOWELS) in TARGETS})
    out["H1d_held_out_exploratory"] = {"candidates": len(held), "bax_score": hb, "null_mean": float(hn.mean()),
                                       "null_p95": float(np.percentile(hn, 95)),
                                       "share_random_ge_bax": float((hn >= hb).mean()), "matching_words": hits}
    # negative control: shuffle candidate words across pages -> score unchanged (the score pools pages)
    sh = cands[:]; random.Random(S0 + 78).shuffle(sh)
    out["H1c_negative_control"] = {"score_after_page_shuffle": bax_score(sh, BAX_VALUE, BAX_VOWELS), "pass": bax_score(sh, BAX_VALUE, BAX_VOWELS) == bax}
    return out


TESTS = {"b1": test_b1, "b2": test_b2, "b3": test_b3, "b4": test_b4, "b5": test_b5, "h1": test_h1, "h3": test_h3}


def main():
    names = sys.argv[1:] or list(TESTS)
    for n in names:
        log(f"start {n}")
        res = TESTS[n]()
        K.dump(K.OUT / f"challenges_{n}.json", res)
        log(f"done {n}")


if __name__ == "__main__":
    main()
