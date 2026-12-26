#!/usr/bin/env python3
"""Round 93 number tests.
93c: opener numbers N1-N5 x properties K1-K12: exact match and Spearman (120 comparisons, Holm);
     nulls within page / within section; random decorative book; encoded-book positive controls.
93d: referent-free signatures S1 S2 S5 (x M1-M3), S4a, S4b (11, Holm); account-list controls
     (data63 tariff_1550 + tcp_tables amounts, exact / rounded, with unit sign); random decorative book.
93e: version B (opener word as token): B-S5a, B-S5b, B-S4, B-S3, B-K (24) = 28, Holm; text controls.
-> results93/number_match.json, results93/number_signatures.json, results93/number_word.json"""
import re, sys, glob, json, collections
import numpy as np
from scipy.stats import spearmanr, rankdata
import common93 as C
import lib93 as T
import lib93num as N

NP, NS, SP = (99, 4, 19) if C.FAST else (1999, 200, 199)
SPS = 19 if C.FAST else 49      # inner draws for the 1,400 93d control simulations (normal-approx p)
PL = np.array([1000, 100, 10, 1])


# ------------------------------------------------------------------ properties K1-K12
def page_props():
    c59 = json.load(open(C.BASE / "results59/counts.json"))
    K9, K10 = {}, {}
    for i, pg in enumerate(c59["pages"]):
        K9[pg] = sum(c59["primary"][k][i] for k in c59["primary"])
        K10[pg] = c59["primary"]["leaves"][i]
    e = json.load(open(C.BASE / "data56/objects/catalogue_eye.json"))["entries"]
    K11 = collections.Counter(x["page"] for x in e)
    K12 = {}
    for f in glob.glob(str(C.BASE / "data66/network_f*.json")):
        d = json.load(open(f))
        K12[d["page"]] = len(d["figures"])
    return K9, K10, dict(K11), K12


FL_UNITS = collections.Counter()
for _t in C.L.load_corpus("voynich_running", version="10b"):
    FL_UNITS[_t["ln"]] += len(_t["u"])


def add_props(rows, allrows):
    K9, K10, K11, K12 = page_props()
    sec_count = collections.Counter()
    order_all = {r["par"]: i for i, r in enumerate(sorted(allrows, key=lambda r: r["order"]))}
    secrun = {}
    for r in sorted(allrows, key=lambda r: r["order"]):
        sec_count[r["section"]] += 1
        secrun[r["par"]] = sec_count[r["section"]]
    for r in rows:
        m = re.match(r"f(\d+)", r["page"])
        img = r["loc"].get("image") or r["images"][0]
        r["K"] = dict(K1=r["n_words"], K2=r["n_lines"], K3=FL_UNITS[r["first_line"]],
                      K4=r["par_on_page"] + 1, K5=r["order"] + 1, K6=secrun[r["par"]],
                      K7=int(m.group(1)) if m else None, K8=int(img.split("-")[0]),
                      K9=K9.get(r["page"]), K10=K10.get(r["page"]), K11=K11.get(r["page"]), K12=K12.get(r["page"]))
    return rows


PAR_LEVEL = {"K1", "K2", "K3", "K4", "K5", "K6"}
KS = [f"K{i}" for i in range(1, 13)]


def numbers(r):
    lab = r["lab"]
    return dict(N1=N.reading(lab, "M1"), N2=N.reading(lab, "M2"), N3=N.reading(lab, "M3"),
                N4=int(lab.get("LP") or 0), N5=N.complexity(lab))


def match_stats(nv, kv):
    nv, kv = np.asarray(nv, float), np.asarray(kv, float)
    ex = float((nv == kv).mean())
    rho = spearmanr(nv, kv)[0] if len(set(nv)) > 1 and len(set(kv)) > 1 else 0.0
    return ex, float(np.nan_to_num(rho))


def pair_test(sub, nkey, kkey, rng, n_perm, nvals=None):
    nv = np.array([r["N"][nkey] for r in sub], float) if nvals is None else nvals
    kv = np.array([r["K"][kkey] for r in sub], float)
    ex, rho = match_stats(nv, kv)
    strata = [("page" if kkey in PAR_LEVEL else "section")]
    if kkey in PAR_LEVEL:
        strata.append("section")
    res = {}
    for st in strata:
        g = [r[st] for r in sub]
        P = T.perm_within(n_perm, g, rng)
        nul = [match_stats(nv[pp], kv) for pp in P]
        res[st] = (T.summarize(ex, [a for a, _ in nul]), T.summarize(rho, [b for _, b in nul], two_sided=True))
    # larger p over strata
    pick = lambda i: max((res[s][i] for s in res), key=lambda d: d["p"])
    return pick(0), pick(1)


def t93c(rows):
    out, keys = {}, []
    for nk in ["N1", "N2", "N3", "N4", "N5"]:
        for kk in KS:
            sub = [r for r in rows if r["K"][kk] is not None]
            if len(sub) < 10:
                out[f"{nk}x{kk}"] = dict(n=len(sub), skipped=True)
                continue
            rng = np.random.default_rng(C.seed_of("93c", nk, kk))
            em, sp = pair_test(sub, nk, kk, rng, NP)
            out[f"{nk}x{kk}"] = dict(n=len(sub), exact=em, spearman=sp)
            keys += [(f"{nk}x{kk}", "exact"), (f"{nk}x{kk}", "spearman")]
    rej, adj = C.holm([out[a][b]["p"] for a, b in keys])
    for (a, b), p, r_ in zip(keys, adj, rej):
        out[a][b]["p_holm"] = p; out[a][b]["holm_sig"] = bool(r_)
    n_comp = len(keys)
    # random decorative book: share of pairs flagged at p<0.05 (exact/spearman), 200 sims with 199 perms
    Dq = {q: [r["lab"].get(q) or "none" for r in rows] for q in N.QUAD_VOCAB}
    flagged = []
    sims = []
    for s in range(NS):
        r2 = np.random.default_rng(C.seed_of("93c_rand", s))
        fake = [dict(r) for r in rows]
        draws = {q: r2.choice(v, size=len(rows)) for q, v in Dq.items()}
        lp = r2.choice([r["lab"].get("LP") or 0 for r in rows], size=len(rows))
        for i, r in enumerate(fake):
            lab = dict(r["lab"]); lab.update({q: draws[q][i] for q in Dq}); lab["LP"] = lp[i]
            r["lab"] = lab; r["N"] = numbers(r)
        nk, kk = ["N1", "N4"][s % 2], ["K1", "K4", "K7"][s % 3]
        sub = [r for r in fake if r["K"][kk] is not None]
        em, sp = pair_test(sub, nk, kk, r2, SP)
        sims.append((T.pz(em) < 0.05, T.pz(sp, True) < 0.05))
    rand_rate = [float(np.mean([a for a, _ in sims])), float(np.mean([b for _, b in sims]))]
    # positive controls: K1 via M1 digits (abstract digit space), K4 via loops
    pc = collections.Counter()
    for s in range(NS):
        r1 = np.random.default_rng(C.seed_of("93c_pc", s))
        sub = [r for r in rows]
        k1 = np.array([min(r["K"]["K1"], 9999) for r in sub])
        Xd = np.array([[(v // 1000) % 10, (v // 100) % 10, (v // 10) % 10, v % 10] for v in k1])
        Xd = N.to_reachable(Xd, "M1", r1, 0.15)          # PREREG93f deviation 1
        em, sp = pair_test(sub, "N1", "K1", r1, SP, nvals=(Xd @ PL).astype(float))
        pc["K1_via_M1"] += (T.pz(em) < 0.05 / n_comp or T.pz(sp, True) < 0.05 / n_comp)
        k4 = np.array([r["K"]["K4"] for r in sub], float)
        k4n = np.where(r1.random(len(k4)) < 0.15, r1.integers(0, 4, len(k4)), k4)
        em, sp = pair_test(sub, "N4", "K4", r1, SP, nvals=k4n)
        pc["K4_via_loops"] += (T.pz(em) < 0.05 / n_comp or T.pz(sp, True) < 0.05 / n_comp)
    return dict(n_comparisons=n_comp, tests=out, random_book_flag_rate=dict(exact=rand_rate[0], spearman=rand_rate[1]),
                positive_control={k: v / NS for k, v in pc.items()},
                n_holm_sig=sum(1 for a, b in keys if out[a][b]["holm_sig"]),
                verdict=("number link candidate (not certified)" if any(out[a][b]["holm_sig"] for a, b in keys)
                         else "no opener number matches a counted property"))


# ------------------------------------------------------------------ 93d signatures
def s1_round(v):
    v = np.asarray(v)
    hi = v >= 10
    if hi.sum() == 0:
        return float("nan")
    vv = v[hi]
    lowest_nz = np.array([min(i for i, d in enumerate(str(x)[::-1]) if d != "0") for x in vv])
    top = np.array([len(str(x)) - 1 for x in vv])
    return float((lowest_nz == top).mean())


BENF = np.log10(1 + 1 / np.arange(1, 10))


def s2_benford(v):
    v = np.asarray(v)
    v = v[v >= 10]
    if len(v) < 5:
        return float("nan")
    ld = np.array([int(str(x)[0]) for x in v])
    sh = np.array([(ld == d).mean() for d in range(1, 10)])
    return float(-np.abs(sh - BENF).mean())        # higher = closer to Benford


def s5_rep(v):
    c = collections.Counter(np.asarray(v).tolist())
    n = sum(c.values())
    return sum(x for _, x in c.most_common(5)) / n


def gini(v):
    c = np.sort(np.array(list(collections.Counter(np.asarray(v).tolist()).values()), float))
    n = len(c)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(c) / (n * c.sum())) if n > 1 else 0.0


def shuffled_part_null(D, fn, rng, n):
    out = []
    for _ in range(n):
        Y = np.column_stack([rng.permutation(D[:, j]) for j in range(D.shape[1])])
        out.append(fn(Y @ PL))
    return out


def following_unit(r):
    u, i = r["units"], r["opener_i"]
    if i is None:
        return "?"
    return u[i + 1] if i + 1 < len(u) else "#"


def body_follow_pool():
    toks = C.L.load_corpus("voynich_running", version="10b")
    first = set()
    seen = set()
    for t in toks:
        if t["par"] not in seen:
            seen.add(t["par"]); first.add(t["ln"])
    pool = collections.defaultdict(list)
    for t in toks:
        if t["ln"] in first:
            continue
        u = C.split_units(t["u"])
        if u and u[0] in C.GALLOWS:
            pool[u[0]].append(u[1] if len(u) > 1 else "#")
    return pool


def top3(xs):
    c = collections.Counter(xs)
    return sum(v for _, v in c.most_common(3)) / max(1, len(xs))


def s4a(rows, pool, rng, n_perm, fol=None):
    fol = fol or [following_unit(r) for r in rows]
    letters = [r["opener"] for r in rows]
    obs = top3(fol)
    nul = []
    for _ in range(n_perm):
        sim = [pool[l][rng.integers(len(pool[l]))] if pool.get(l) else "#" for l in letters]
        nul.append(top3(sim))
    return T.summarize(obs, nul)


def s4b(vals, fol, sections, rng, n_perm):
    cls = np.asarray(vals)
    c = collections.Counter(cls.tolist())
    cls = np.array([x if c[x] >= 5 else -1 for x in cls.tolist()])
    f = np.array(fol)
    obs = N.mi(cls, f)
    P = T.perm_within(n_perm, sections, rng)
    return T.summarize(obs, [N.mi(cls, f[pp]) for pp in P])


ROMAN = dict(i=1, v=5, x=10, l=50, c=100, m=1000, j=1)
UNIT = {"li": 240, "l": 240, "s": 12, "d": 1, "ob": 0.5}


def roman(tok):
    tok = tok.replace("j", "i")
    if not tok or any(ch not in ROMAN for ch in tok):
        return None
    v, prev = 0, 0
    for ch in reversed(tok):
        x = ROMAN[ch]
        v = v - x if x < prev else v + x
        prev = max(prev, x)
    return v


def amounts():
    d = json.load(open(C.BASE / "data63/units63.json"))["docs"]
    out = []
    for doc in d:
        if doc["id"] not in ("tariff_1550", "tcp_tables"):
            continue
        for u in doc["units"]:
            t = u["t"]
            pence, i, ok = 0, len(t) - 1, False
            while i >= 1 and t[i] in UNIT and roman(t[i - 1]) is not None:
                pence += roman(t[i - 1]) * UNIT[t[i]]; ok = True; i -= 2
            if ok and pence >= 1:
                out.append(int(round(pence)))
    return out


def encode(vals, rng, noise=0.15, rounded=False, reachable=True):
    vals = np.minimum(np.asarray(vals), 9999)
    if rounded:
        vals = np.array([int(str(v)[0]) * 10 ** (len(str(v)) - 1) for v in vals])
    Xd = np.array([[(v // 1000) % 10, (v // 100) % 10, (v // 10) % 10, v % 10] for v in vals])
    if reachable:                                         # PREREG93f deviation 1
        return N.to_reachable(Xd, "M1", rng, noise)
    flip = rng.random(Xd.shape) < noise
    Xd[flip] = rng.integers(0, 10, flip.sum())
    return Xd


def latin_initials():
    """Bede paragraph-initial letters laid on the 10b skeleton (PREREG93f comparator ii)"""
    sys.path.insert(0, str(C.BASE / "scripts37"))
    import sim37
    ft = C.L.load_full_text("latin_bede")
    toks = sim37.lay([list(w) for line in ft for w in line["w"]][:len(sim37.skeleton())])
    first = {}
    for t in toks:
        first.setdefault(t["par"], t["u"][0] if t["u"] else "#")
    return first


def alphabet_tuples(symbols, rng):
    P = N.reachable_places("M1")
    return {sym: [int(rng.choice(P[j])) for j in range(4)] for sym in sorted(set(symbols))}


def signature_family(D, vals, rows, pool, rng, n_perm, fol=None):
    out = {}
    out["S1"] = T.summarize(s1_round(vals), shuffled_part_null(D, s1_round, rng, n_perm))
    out["S2"] = T.summarize(s2_benford(vals), shuffled_part_null(D, s2_benford, rng, n_perm))
    out["S5"] = T.summarize(s5_rep(vals), shuffled_part_null(D, s5_rep, rng, n_perm))
    out["S5"]["gini"] = gini(vals)
    fol = fol or [following_unit(r) for r in rows]
    out["S4a"] = s4a(rows, pool, rng, n_perm, fol)
    out["S4b"] = s4b(vals, fol, [r["section"] for r in rows], rng, n_perm)
    return out


def t93d(rows):
    pool = body_follow_pool()
    res, keys = {}, []
    for m in ["M1", "M2", "M3"]:
        D = np.array([N.digits(r["lab"], m) for r in rows])
        vals = D @ PL
        rng = np.random.default_rng(C.seed_of("93d", m))
        fam = signature_family(D, vals, rows, pool, rng, NP)
        res[m] = fam
        keys += [(m, "S1"), (m, "S2"), (m, "S5")]
    keys += [("M1", "S4a"), ("M1", "S4b")]
    rej, adj = C.holm([res[a][b]["p"] for a, b in keys])
    for (a, b), p, r_ in zip(keys, adj, rej):
        res[a][b]["p_holm"] = p; res[a][b]["holm_sig"] = bool(r_)
    for m in ["M2", "M3"]:
        res[m].pop("S4a", None); res[m].pop("S4b", None)
    # controls
    am = amounts()
    kinds = ("exact", "rounded", "exact_first_prereg", "rounded_first_prereg", "random", "alphabet_forms",
             "alphabet_latin")
    det = {k: collections.Counter() for k in kinds}
    lat = latin_initials()
    for s in range(NS):
        r1 = np.random.default_rng(C.seed_of("93d_pc", s))
        seq = np.array([am[i % len(am)] for i in range(len(rows))])
        for kind in kinds:
            if kind.startswith("alphabet"):
                syms = [r["lab"]["F"] for r in rows] if kind == "alphabet_forms" else [lat[r["par"]] for r in rows]
                tup = alphabet_tuples(syms, r1)
                Dk = N.to_reachable(np.array([tup[x] for x in syms]), "M1", r1, 0.15)
                fol = [following_unit(r) for r in rows]
            elif kind == "random":
                D1 = np.array([N.digits(r["lab"], "M1") for r in rows])
                Dk = np.column_stack([r1.choice(D1[:, j], size=len(rows)) for j in range(4)])
                fol = [following_unit(r) for r in rows]
                fol = list(r1.permutation(np.array(fol, dtype=object)))
            else:
                Dk = encode(seq, r1, rounded=kind.startswith("rounded"), reachable=not kind.endswith("first_prereg"))
                # unit sign by magnitude, as in the accounts (d under 12 pence, s under 240, li above), 90%
                mag = Dk @ PL
                fol = [("d" if v < 12 else "s" if v < 240 else "li") if r1.random() < 0.9 else str(r1.integers(0, 20))
                       for v in mag]
            fam = signature_family(Dk, Dk @ PL, rows, pool, r1, SPS, fol=fol)
            for k, v in fam.items():
                det[kind][k] += T.pz(v) < 0.05
        if s % 20 == 0:
            print("93d sims", s, flush=True)
    res["controls"] = {k: {kk: vv / NS for kk, vv in v.items()} for k, v in det.items()}
    nonspec = {sig: max(res["controls"]["alphabet_forms"].get(sig, 0), res["controls"]["alphabet_latin"].get(sig, 0)) >= 0.2
               for sig in ("S1", "S2", "S5", "S4a", "S4b")}
    res["non_specific"] = nonspec
    try:
        slot_p = C.load("counting.json")["tests"]["a_slot_mi"]["p"]
    except Exception:
        slot_p = None
    res["slot_independence_p"] = slot_p
    res["n_amounts"] = len(am)
    res["n_comparisons"] = len(keys)
    qualifying = [f"{a}.{b}" for a, b in keys if res[a][b]["holm_sig"] and not nonspec.get(b, False)]
    indep = slot_p is not None and slot_p >= 0.05
    res["qualifying"] = qualifying
    res["verdict"] = ("amount-like signature (not certified; under the three fixed mappings and this codebook)"
                      if (qualifying and indep) else
                      "no referent-free number signature under the three fixed mappings and this codebook")
    return res


# ------------------------------------------------------------------ 93e version B
def adjacent_mi(words):
    vals = []
    for k in range(3):
        pairs = [(w[k], w[k + 1]) for w in words if len(w) > k + 1]
        if len(pairs) > 5:
            vals.append(N.mi([a for a, _ in pairs], [b for _, b in pairs]))
    return float(np.mean(vals)) if vals else float("nan")


def word_stats(words):
    c = collections.Counter(words)
    n = len(words)
    return dict(hapax=sum(1 for w in words if c[w] == 1) / n, top5=sum(v for _, v in c.most_common(5)) / n)


def t93e(prows):
    toks = C.L.load_corpus("voynich_running", version="10b")
    page_words = collections.defaultdict(list)
    body_by_g = collections.defaultdict(list)
    first_tok = set(r["par"] for r in prows)
    seen = set()
    for t in toks:
        u = tuple(C.split_units(t["u"]))
        page_words[t["pg"]].append(u)
        if t["par"] in seen and u and u[0] in C.GALLOWS:
            body_by_g[(u[0], len(u))].append(u)
        seen.add(t["par"])
    W = [tuple(r["units"]) for r in prows]
    obs = word_stats(W)
    rng = np.random.default_rng(C.seed_of("93e"))
    nh, nt = [], []
    for _ in range(NP):
        sim = [page_words[r["page"]][rng.integers(len(page_words[r["page"]]))] for r in prows]
        s = word_stats(sim); nh.append(s["hapax"]); nt.append(s["top5"])
    res = dict(B_S5a=T.summarize(obs["hapax"], nh, two_sided=True), B_S5b=T.summarize(obs["top5"], nt, two_sided=True))
    # amount-list reference
    am = amounts()
    ref = []
    for _ in range(200):
        smp = list(rng.choice(am, size=min(len(prows), len(am)), replace=len(am) < len(prows)))
        ref.append(word_stats(smp))
    res["amount_list_reference"] = dict(hapax=float(np.mean([x["hapax"] for x in ref])),
                                        top5=float(np.mean([x["top5"] for x in ref])))
    gw = [r for r in prows if r["opener_i"] == 0]
    last = [r["units"][-1] for r in gw]
    nul = []
    for _ in range(NP):
        sim = []
        for r in gw:
            pool = body_by_g.get((r["units"][0], len(r["units"]))) or body_by_g.get((r["units"][0], 3)) or [("#",)]
            sim.append(pool[rng.integers(len(pool))][-1])
        nul.append(top3(sim))
    res["B_S4"] = T.summarize(top3(last), nul)
    o = adjacent_mi([r["units"] for r in gw])
    nul = []
    for _ in range(NP):
        sim = []
        for r in gw:
            pool = body_by_g.get((r["units"][0], len(r["units"]))) or [tuple(r["units"])]
            sim.append(pool[rng.integers(len(pool))])
        nul.append(adjacent_mi(sim))
    res["B_S3"] = T.summarize(-o, [-x for x in nul])
    res["B_S3"]["note"] = "statistic = minus mean adjacent-position MI (higher = more digit-like)"
    keys = ["B_S5a", "B_S5b", "B_S4", "B_S3"]
    for tokname, tok in (("w", lambda r: r["first_word"]), ("s", lambda r: r["stripped"])):
        for kk in KS:
            sub = [r for r in prows if r["K"][kk] is not None]
            y = np.array([r["K"][kk] for r in sub], float)
            words = [tok(r) for r in sub]
            ob, npair = T.same_word_agreement(y, words, ["x"] * len(sub), True)
            P = T.perm_within(NP, [r["section"] for r in sub], rng)
            ws = np.array(words, dtype=object)
            nul = [T.same_word_agreement(y, list(ws[pp]), ["x"] * len(sub), True)[0] for pp in P]
            key = f"B_K{tokname}_{kk}"
            res[key] = dict(n_pairs=npair, **T.summarize(ob, nul))
            keys.append(key)
    rej, adj = C.holm([res[k]["p"] for k in keys])
    for k, p, r_ in zip(keys, adj, rej):
        res[k]["p_holm"] = p; res[k]["holm_sig"] = bool(r_)
    res["n_comparisons"] = len(keys)
    # text controls for B-S5/B-S4/B-S3 (paragraph first words of laid corpora)
    sys.path.insert(0, str(C.BASE / "scripts37"))
    import sim37
    L = C.L
    ctrl = {}
    for name in ["latin", "italian", "subst_latin", "timm", "shuffled_voynich"]:
        if name == "shuffled_voynich":
            ct = L.shuffle_tokens(L.load_corpus("voynich_running", version="10b"), "within_page", 93002)
        elif name == "timm":
            ct = sim37.f3_timm(93001)
        else:
            src = {"latin": "latin_bede", "italian": "italian_dante", "subst_latin": "latin_bede"}[name]
            ft = L.load_full_text(src)
            ct = sim37.lay([list(w) for line in ft for w in line["w"]][:len(sim37.skeleton())])
            if name == "subst_latin":
                ct = L.substitution_encrypt(ct, seed=1)[0]
        pw = collections.defaultdict(list)
        firsts = collections.OrderedDict()
        for t in ct:
            u = tuple(C.split_units(t["u"]))
            pw[t["pg"]].append(u)
            firsts.setdefault(t["par"], (t["pg"], u))
        W2 = [w for _, w in firsts.values()]
        o2 = word_stats(W2)
        nh, nt = [], []
        for _ in range(SP):
            sim = [pw[pg][rng.integers(len(pw[pg]))] for pg, _ in firsts.values()]
            s = word_stats(sim); nh.append(s["hapax"]); nt.append(s["top5"])
        ctrl[name] = dict(B_S5a=T.summarize(o2["hapax"], nh, True), B_S5b=T.summarize(o2["top5"], nt, True))
    res["text_controls"] = ctrl
    res["verdict"] = verdict_93e(res)
    return res


def verdict_93e(res):
    """amount-like = MORE repetition than page words (lower hapax B_S5a, higher top-5 B_S5b) or a more
    concentrated ending (B_S4), Holm-significant in that direction, with the shuffled-Voynich control quiet.
    B_S3 and B_K are reported but have no text comparator here, so they cannot carry the label alone."""
    sv = res["text_controls"]["shuffled_voynich"]
    ctrl_ok = sv["B_S5a"]["p"] >= 0.05 and sv["B_S5b"]["p"] >= 0.05
    amount = ((res["B_S5a"]["holm_sig"] and res["B_S5a"]["z"] < 0) or
              (res["B_S5b"]["holm_sig"] and res["B_S5b"]["z"] > 0) or
              (res["B_S4"]["holm_sig"] and res["B_S4"]["z"] > 0))
    res["amount_direction_hits"] = bool(amount)
    res["shuffled_control_quiet"] = bool(ctrl_ok)
    if amount and ctrl_ok:
        return "amount-like (not certified)"
    if res["B_S5a"]["holm_sig"] and res["B_S5a"]["z"] > 0:
        return ("no amount-like signature in opener words: openers repeat LESS than words of their own page "
                "(the opposite of an amount list)")
    return "no amount-like signature in opener words"


def finalize():
    """re-apply the 93e and 93d verdicts (93d needs counting.json from 937)"""
    w = C.load("number_word.json")
    w["verdict"] = verdict_93e(w)
    C.dump(C.RES / "number_word.json", w)
    print("93e verdict:", w["verdict"])
    # 93d: re-apply the verdict once counting.json (step-5 slot independence) exists
    res = C.load("number_signatures.json")
    slot_p = C.load("counting.json")["tests"]["a_slot_mi"]["p"]
    res["slot_independence_p"] = slot_p
    indep = slot_p >= 0.05
    res["verdict"] = ("amount-like signature (not certified; under the three fixed mappings and this codebook)"
                      if (res["qualifying"] and indep) else
                      "no referent-free number signature under the three fixed mappings and this codebook")
    C.dump(C.RES / "number_signatures.json", res)
    print("93d verdict:", res["verdict"], "slot p", slot_p)


def main():
    if "--finalize" in sys.argv:
        return finalize()
    cat = C.load("catalogue.json")["rows"]
    rows = sorted(T.analysis_rows(cat), key=lambda r: r["order"])
    allrows = sorted(cat, key=lambda r: r["order"])
    add_props(rows, allrows)
    for r in rows:
        r["N"] = numbers(r)
    C.dump(C.RES / "number_match.json", t93c(rows))
    print("93c done", flush=True)
    C.dump(C.RES / "number_signatures.json", t93d(rows))
    print("93d done", flush=True)
    for r in allrows:
        r.setdefault("loc", {})
    add_props(allrows, allrows)
    C.dump(C.RES / "number_word.json", t93e(allrows))
    print("93e done", flush=True)


if __name__ == "__main__":
    main()
