#!/usr/bin/env python3
"""Round 106 T5 (Gemini #8): page / bifolium / section keyed homophonic and nomenclator ciphers
against R91's T3b / ISO and a bifolium-level rank-aligned JSD (BIF-RAJ, scopes S and B).

Keyed systems from lib104.encipher (Lavinde parameters), keys mapped into one shared sign pool.
-> results106/t5_keys.json
"""
import common106 as U
import random, collections
from multiprocessing import Pool
import numpy as np
import common91 as R91
import common42 as C42
import lib104 as G
import lib10 as L

log = U.Log("run1065_log.txt")
N_NULL = 200
MIN_BIF = 300
HOM = {"homo": {"vowel": 2, "nr": 2}}
NOM = {"homo": {"vowel": 2, "nr": 2}, "nulls": {"rate": 0.10, "mode": "uniform", "n": 6},
       "nomen": {"cov": 0.20, "len": 1, "var": 1}}
ZH = C42.zl_headers()


def bif(pg):
    h = ZH.get(pg)
    return "%s%s" % (h.get("Q"), h.get("B")) if h else pg


# ------------------------------------------------------------------ keyed corpora
def keyed(plain, lang, unit_fn, spec, seed):
    """Encipher each unit (bifolium / section / whole) with its own key, then map every key's signs
    one-to-one into a shared pool by a key-specific permutation."""
    groups = collections.OrderedDict()
    for i, t in enumerate(plain):
        groups.setdefault(unit_fn(t), []).append(i)
    enc = [None] * len(plain)
    raw = {}
    for k, (g, idx) in enumerate(groups.items()):
        raw[g] = (idx, G.encipher([plain[i] for i in idx], spec, seed * 1000 + k, lang))
    pmax = 1 + max(ord(c) - 0x4E00 for _, toks in raw.values() for t in toks for c in t["u"])
    rng = np.random.default_rng(seed)
    for g, (idx, toks) in raw.items():
        perm = rng.permutation(pmax)
        for i, t in zip(idx, toks):
            u = [chr(0x4E00 + int(perm[ord(c) - 0x4E00])) for c in t["u"]]
            enc[i] = dict(plain[i], u=u, w="".join(u))
    return enc, pmax


def keyed_partial(plain, lang, seed, n_change=3):
    """KB-PART: one homophonic base key; each bifolium re-assigns the signs of 3 letters cyclically."""
    base = G.encipher(plain, {"homo": HOM["homo"]}, seed, lang)
    signs = collections.defaultdict(set)
    for p, e in zip(plain, base):
        assert len(p["u"]) == len(e["u"])
        for a, b in zip(p["u"], e["u"]):
            signs[a].add(b)
    signs = {a: sorted(s) for a, s in signs.items()}
    freq = collections.Counter(g for t in plain for g in t["u"])
    top = [a for a, _ in freq.most_common(15)]
    rng = random.Random(seed)
    change = {}
    out = []
    for p, e in zip(plain, base):
        b = bif(p["pg"])
        if b not in change:
            ch = rng.sample(top, n_change)
            change[b] = {ch[j]: ch[(j + 1) % n_change] for j in range(n_change)}
        m = change[b]
        u = [rng.choice(signs[m[a]]) if a in m else s for a, s in zip(p["u"], e["u"])]
        out.append(dict(p, u=u, w="".join(u)))
    return out


def two_text_latin():
    sk = R91.skeleton()
    wb = R91.lang_words("latin_bede")
    wc = [list(w) for line in L.load_full_text("latin_caesar") for w in line["w"]]
    ib = ic = 0
    out = []
    for t in sk:
        t = dict(t)
        if t["cu"] == "B":
            u = wc[ic]; ic += 1
        else:
            u = wb[ib]; ib += 1
        t["u"], t["w"] = list(u), "".join(u)
        out.append(t)
    return out


def corpora():
    C = collections.OrderedDict()
    C["voynich"] = R91.build("voynich")
    for nm in ("latin", "italian", "subst_latin", "timm"):
        C["NEG_" + nm] = R91.build(nm)
    C["NEG_two_text_latin"] = two_text_latin()
    info = {}
    for lang, src in (("latin", "latin_bede"), ("italian", "italian_dante")):
        plain = R91.lay_lang(src)
        s0 = 1065 if lang == "latin" else 2065
        C[f"KB-HOM_{lang}"], info[f"KB-HOM_{lang}"] = keyed(plain, lang, lambda t: bif(t["pg"]), HOM, s0 + 1)
        C[f"KB-NOM_{lang}"], info[f"KB-NOM_{lang}"] = keyed(plain, lang, lambda t: bif(t["pg"]), NOM, s0 + 2)
        C[f"KB-PART_{lang}"] = keyed_partial(plain, lang, s0 + 3)
        C[f"KS-HOM_{lang}"], info[f"KS-HOM_{lang}"] = keyed(plain, lang, lambda t: t["se"], HOM, s0 + 4)
        C[f"K1-HOM_{lang}"], info[f"K1-HOM_{lang}"] = keyed(plain, lang, lambda t: "all", HOM, s0 + 5)
    return C, {"pool_sizes": info}


# ------------------------------------------------------------------ BIF-RAJ
def bif_raj(toks, seed):
    uc = collections.Counter(g for t in toks for g in t["u"])
    prof = {g: k for k, (g, _) in enumerate(uc.most_common(30))}
    NP = 31
    bt = collections.defaultdict(list)
    for i, t in enumerate(toks):
        bt[bif(t["pg"])].append(i)
    bifs = [b for b, ix in bt.items() if len(ix) >= MIN_BIF]
    bi = {b: k for k, b in enumerate(bifs)}
    tok_ids = [i for b in bifs for i in bt[b]]
    assign0 = np.array([bi[bif(toks[i]["pg"])] for i in tok_ids])
    flat_t, flat_u = [], []
    for j, i in enumerate(tok_ids):
        for g in toks[i]["u"]:
            flat_t.append(j)
            flat_u.append(prof.get(g, 30))
    flat_t, flat_u = np.array(flat_t), np.array(flat_u)
    stratum = {}
    for b in bifs:
        c = collections.Counter((toks[i]["se"], toks[i]["cu"]) for i in bt[b])
        stratum[b] = c.most_common(1)[0][0]
    sgroups = collections.defaultdict(list)
    for b in bifs:
        sgroups[stratum[b]].append(bi[b])
    sgroups = {s: v for s, v in sgroups.items() if len(v) >= 2}

    def counts(assign):
        return np.bincount(assign[flat_t] * NP + flat_u, minlength=len(bifs) * NP).reshape(len(bifs), NP).astype(float)

    def score(M, scope):
        g = []
        if scope == "S":
            tot = M.sum(0)
            for k in range(len(bifs)):
                P = tot - M[k]
                g.append(R91.jsd(M[k], P) - R91.jsd(np.sort(M[k])[::-1], np.sort(P)[::-1]))
        else:
            for v in sgroups.values():
                tot = M[v].sum(0)
                for k in v:
                    P = tot - M[k]
                    g.append(R91.jsd(M[k], P) - R91.jsd(np.sort(M[k])[::-1], np.sort(P)[::-1]))
        return float(np.mean(g)) if g else float("nan")
    M0 = counts(assign0)
    out = {"n_bifolia": len(bifs), "n_strata_B": len(sgroups)}
    rng = np.random.default_rng(seed)
    # token positions per stratum for the scope-B null
    pos_by_s = [np.where(np.isin(assign0, v))[0] for v in sgroups.values()]
    for scope in ("S", "B"):
        obs = score(M0, scope)
        null = []
        for _ in range(N_NULL):
            a = assign0.copy()
            if scope == "S":
                a = a[rng.permutation(len(a))]
            else:
                for p in pos_by_s:
                    a[p] = a[p][rng.permutation(len(p))]
            null.append(score(counts(a), scope))
        out[scope] = R91.summarise(obs, null, "T3b")
    return out


def t3b_iso(toks, seed):
    D = R91.Data(toks)
    o3b, oiso = R91.t3b_iso(D, D.counts, [[toks[i]["w"] for i in bb] for bb in D.body])
    v3b, viso = [], []
    for s in range(N_NULL):
        a, c = R91.token_null(D, seed * 10000 + s)
        v3b.append(a)
        viso.append(c)
    return {"T3b": R91.summarise(o3b, v3b, "T3b"), "ISO": R91.summarise(oiso, viso, "ISO")}


def job(arg):
    name, toks, seed = arg
    r = {"BIF": bif_raj(toks, seed), "R91": t3b_iso(toks, seed + 1)}
    log(name, "T3b", round(r["R91"]["T3b"]["ratio"], 3), round(r["R91"]["T3b"]["z"], 1),
        "ISO", round(r["R91"]["ISO"]["ratio"], 4), round(r["R91"]["ISO"]["z"], 1),
        "BIF-S", round(r["BIF"]["S"]["ratio"], 3), round(r["BIF"]["S"]["z"], 1),
        "BIF-B", round(r["BIF"]["B"]["ratio"], 3), round(r["BIF"]["B"]["z"], 1))
    return name, r


def main():
    C, info = corpora()
    log("built", list(C), info)
    jobs = [(n, t, 10650 + k * 7) for k, (n, t) in enumerate(C.items())]
    with Pool(2) as pool:
        res = dict(pool.map(job, jobs, chunksize=1))
    out = {"prereg": "scripts106/PREREG106_COUPLING_STRUCTURE.md T5", "info": info, "results": res}
    gem_neg = ["NEG_latin", "NEG_italian", "NEG_subst_latin", "NEG_timm"]

    def val(n, test):
        r = res[n]
        return r["BIF"][test[-1]] if test.startswith("BIF") else r["R91"][test]
    maxneg = {}
    for test in ("BIF-S", "BIF-B", "T3b"):
        negs = gem_neg + (["NEG_two_text_latin"] if test == "BIF-S" else [])
        maxneg[test] = max(val(n, test)["ratio"] for n in negs)
    maxneg["ISO"] = min(val(n, "ISO")["ratio"] for n in gem_neg)

    def detected(n, test):
        v = val(n, test)
        if test == "ISO":
            return v["z"] < -10 and v["ratio"] < maxneg["ISO"]
        return v["z"] > 10 and v["ratio"] > maxneg[test]
    det = {n: {t: detected(n, t) for t in ("T3b", "ISO", "BIF-S", "BIF-B")} for n in res}
    out["negative_range"] = maxneg
    out["detected"] = det
    langs = ("latin", "italian")
    gate = {"BIF-B_detects_KB": all(det[f"{s}_{l}"]["BIF-B"] for s in ("KB-HOM", "KB-NOM", "KB-PART") for l in langs),
            "BIF-S_detects_KS": all(det[f"KS-HOM_{l}"]["BIF-S"] for l in langs),
            "single_key_not_detected": all(not det[n][t] for n in ["K1-HOM_latin", "K1-HOM_italian", "NEG_subst_latin"]
                                           for t in ("BIF-S", "BIF-B"))}
    gate["pass"] = all(gate.values())
    out["gate"] = gate
    vb = det["voynich"]
    keyed_like = {t: vb[t] for t in ("BIF-B", "BIF-S", "T3b", "ISO")}
    out["voynich_keyed_like"] = keyed_like
    if gate["pass"] and not vb["BIF-B"]:
        out["verdict"] = "FALSIFIED (Gemini): Voynich within plain/Timm range on bifolium scope while keyed ciphers fire"
    elif gate["pass"]:
        out["verdict"] = "Voynich keyed-like on bifolium scope"
    else:
        out["verdict"] = "instrument not certified"
    log("negative range", maxneg, "gate", gate, "voynich", keyed_like, "->", out["verdict"])
    U.jdump(out, "t5_keys.json")


if __name__ == "__main__":
    main()
