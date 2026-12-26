#!/usr/bin/env python3
"""Round 91 part 7 (prereg scripts91/PREREG91b_DOUBLES.md): does the opener predict which word is doubled?

usage: python3 scripts91/913_doubles.py controls | voynich
Writes results91/doubles_<name>.json, results91/doubles_hands.json (voynich), results91/run913_log.txt.
"""
import sys, random, collections, json
import numpy as np
import common91 as C

PC = ["latin:PC-DBL", "italian:PC-DBL", "latin:PC-DBL50", "italian:PC-DBL50"]
MIN_SCORED = 20


def pc_dbl(lang, frac, seed):
    li = {"latin": "latin_bede", "italian": "italian_dante"}[lang]
    toks = [dict(t) for t in C.lay_lang(li)]
    pars = C.paragraphs(toks)
    rng = random.Random(seed)
    ind = C.indicators(toks, pars, rng)
    link = set(rng.sample(range(len(pars)), round(frac * len(pars))))
    for k, ix in enumerate(pars):
        body = ix[1:]
        units = [toks[i]["u"] for i in body]
        cand = [p for p in range(len(body) - 1) if len(units[p]) >= 3
                and toks[body[p]]["ln"] == toks[body[p + 1]]["ln"] and not toks[body[p + 1]]["brk"]]
        if not cand:
            continue
        p = rng.choice(cand)
        W = units[p]
        new = units[:p + 1] + [W] + units[p + 1:-1]
        for i, u in zip(body, new):
            C._set(toks[i], u)
        if k in link:
            C._set(toks[ix[0]], [rng.choice(ind)] + list(W))
    return toks


def build(name):
    if ":" in name and name.split(":")[1].startswith("PC-DBL"):
        lang, kind = name.split(":")
        return pc_dbl(lang, 1.0 if kind == "PC-DBL" else 0.5, 91700 + C.seed_of(lang, kind) % 100)
    return C.build(name)


def doubles(toks, body):
    D = set()
    for a, b in zip(body, body[1:]):
        if toks[a]["ln"] == toks[b]["ln"] and not toks[b]["brk"] and toks[a]["w"] == toks[b]["w"]:
            D.add(tuple(toks[a]["u"]))
    return D


def cosv(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    num = sum(ca[g] * cb[g] for g in ca)
    den = (sum(v * v for v in ca.values()) * sum(v * v for v in cb.values())) ** 0.5
    return num / den if den else 0.0


def analyse(name, toks):
    pars = C.paragraphs(toks)
    S, B, PG = C.strata()
    n = len(pars)
    op = [tuple(toks[ix[0]]["u"]) for ix in pars]
    Ds = [doubles(toks, ix[1:]) for ix in pars]
    scored = [k for k in range(n) if Ds[k]]
    res = {"name": name, "n_scored": len(scored), "n_doubles_types": sum(len(Ds[k]) for k in scored)}
    if len(scored) < MIN_SCORED:
        res["status"] = "n/a (fewer than %d scored paragraphs)" % MIN_SCORED
        return res
    A = np.zeros((n, len(scored)))
    Bm = np.zeros((n, len(scored)))
    for o in range(n):
        rem = op[o][1:]
        for j, k in enumerate(scored):
            A[o, j] = max(cosv(rem, w) for w in Ds[k]) if rem else 0.0
            Bm[o, j] = any(w == op[o] or (len(rem) >= 2 and (w == rem or w[1:] == rem)) for w in Ds[k])
    sc = np.array(scored)
    obs = {"T7a": float(A[sc, np.arange(len(sc))].mean()), "T7b": float(Bm[sc, np.arange(len(sc))].sum())}
    res["nulls"] = {}
    for lab, arr in (("N1", S), ("N3", PG)):
        g = collections.defaultdict(list)
        for k, s in enumerate(arr):
            g[s].append(k)
        groups = [np.array(v) for v in g.values() if len(v) >= 2]
        rng = np.random.default_rng(C.seed_of("dbl", name, lab))
        vals = {"T7a": [], "T7b": []}
        for _ in range(C.R_PERM):
            sig = C.permute_within(groups, n, rng)
            vals["T7a"].append(float(A[sig[sc], np.arange(len(sc))].mean()))
            vals["T7b"].append(float(Bm[sig[sc], np.arange(len(sc))].sum()))
        res["nulls"][lab] = {t: C.summarise(obs[t], vals[t], t) for t in obs}
    rej, adj = C.holm([res["nulls"]["N1"][t]["p"] for t in ("T7a", "T7b")])
    res["primary"] = {t: dict(res["nulls"]["N1"][t], holm_sig=bool(r), p_holm=a, N3_p=res["nulls"]["N3"][t]["p"])
                      for t, r, a in zip(("T7a", "T7b"), rej, adj)}
    top = collections.Counter("".join(w) for k in scored for w in Ds[k])
    res["top_doubled_types_by_paragraph"] = top.most_common(10)
    return res


def hands(toks):
    """Descriptive: doubles per hand, and vocabulary shared by every big hand vs page-permuted hands."""
    out = {}
    per = collections.defaultdict(collections.Counter)
    ntok = collections.Counter(t["hd"] for t in toks)
    for a, b in zip(toks, toks[1:]):
        if a["ln"] == b["ln"] and not b["brk"] and a["w"] == b["w"]:
            per[a["hd"]][a["w"]] += 1
    out["doubles_by_hand"] = {h: {"tokens": ntok[h], "doubles": sum(c.values()), "top": c.most_common(5)}
                              for h, c in sorted(per.items(), key=lambda x: str(x[0]))}
    freq = collections.Counter(t["w"] for t in toks)
    types = [w for w, c in freq.items() if c >= 10]

    def share(lab):
        big = [h for h, c in collections.Counter(lab).items() if c >= 1000]
        seen = collections.defaultdict(set)
        for t, h in zip(toks, lab):
            if h in big:
                seen[t["w"]].add(h)
        return sum(len(seen[w]) == len(big) for w in types) / len(types), big
    lab = [t["hd"] for t in toks]
    obs, big = share(lab)
    pages = sorted({t["pg"] for t in toks})
    phand = {}
    for t in toks:
        phand.setdefault(t["pg"], t["hd"])
    null = []
    for s in range(30):
        rng = random.Random(91790 + s)
        hs = [phand[p] for p in pages]
        rng.shuffle(hs)
        m = dict(zip(pages, hs))
        null.append(share([m[t["pg"]] for t in toks])[0])
    out["types_ge10"] = len(types)
    out["big_hands"] = big
    out["share_types_in_every_big_hand"] = C.summarise(obs, null, "share")
    return out


if __name__ == "__main__":
    names = (C.NEGATIVES + PC) if sys.argv[1:] == ["controls"] else ["voynich"]
    with open(C.RES / "run913_log.txt", "a") as log:
        for nm in names:
            toks = build(nm)
            r = analyse(nm, toks)
            C.jdump(r, C.RES / ("doubles_" + nm.replace(":", "__") + ".json"))
            if "primary" in r:
                line = "%s scored %d  T7a z %.2f p %.4f holm %s | T7b z %.2f p %.4f holm %s" % (
                    nm, r["n_scored"], r["primary"]["T7a"]["z"], r["primary"]["T7a"]["p"],
                    r["primary"]["T7a"]["holm_sig"], r["primary"]["T7b"]["z"], r["primary"]["T7b"]["p"],
                    r["primary"]["T7b"]["holm_sig"])
            else:
                line = "%s scored %d  %s" % (nm, r["n_scored"], r["status"])
            print(line, flush=True)
            log.write(line + "\n")
            if nm == "voynich":
                C.jdump(hands(toks), C.RES / "doubles_hands.json")
