#!/usr/bin/env python3
"""Round 109 verdict: level statistics, Holm, transitivity, calls, gates, recovered mappings, H3K selection,
bootstrap CI and cross-tabs (prereg sections 5.3-5.8 and 6).  -> results109/verdict.json, results109/tables.md
"""
import lib109 as X
import json, math, collections, itertools
import numpy as np
import gen109 as Gn

FLOOR = 0.002
MIN_EFFECT = 0.02
MIN_TRANS = 0.60
LEVELS = ("currier", "hand", "section", "bifolium", "pagegroup")
NEG = ["plain_latin", "plain_italian", "single_latin", "single_italian", "timm",
       "topic2_latin", "topic2_italian", "topicdis_latin", "topicdis_italian"]
POS = ["pos_%s_%s_%s" % (k, u, l) for l in ("latin", "italian") for u in ("section", "bifolium")
       for k in ("full", "p2", "p4", "p8", "lav")]


def load(name):
    p = X.RES / ("pairs_%s.jsonl" % name)
    if not p.exists():
        return None
    rows = [json.loads(l) for l in open(p)]
    return rows


def norm_p(z):
    return 0.5 * math.erfc(z / math.sqrt(2)) if np.isfinite(z) else (0.0 if z > 0 else 1.0)


def level_stat(pairs, key="gain_cv", sub=None):
    obs, nulls = [], []
    for r in pairs:
        d = r if sub is None else r["restricted"][str(sub)]
        obs.append(d[key])
        nulls.append(d["null"])
    n = min(len(x) for x in nulls)
    N = np.array([x[:n] for x in nulls])
    T = float(np.mean(obs))
    Ts = N.mean(0)
    m, sd = float(Ts.mean()), float(Ts.std(ddof=1))
    z = (T - m) / max(sd, FLOOR)
    return {"T": T, "null_mean": m, "null_sd": sd, "z": z, "p": norm_p(z), "effect": T - m,
            "ratio": T / m if m > 0 else None, "p_emp": (1 + int(np.sum(Ts >= T))) / (1 + n), "n_pairs": len(obs),
            "n_seeds": n, "pair_gains": [float(o) for o in obs]}


def analyse(name):
    rows = load(name)
    if not rows:
        return None
    out = {}
    levs = [l for l in LEVELS if any(r["level"] == l for r in rows)]
    for lev in levs:
        pr = [r for r in rows if r["job"] == "pair" and r["level"] == lev]
        tr = [r for r in rows if r["job"] == "triple" and r["level"] == lev]
        if not pr:
            continue
        s = level_stat(pr)
        tv = [r["trans"] for r in tr if r["trans"] is not None]
        s["n_triples"] = len(tr)
        s["triples_with_moves"] = len(tv)
        s["trans_mean"] = float(np.mean(tv)) if tv else None
        if pr and "restricted" in pr[0]:
            s["restricted"] = {k: level_stat(pr, sub=k) for k in ("1", "2", "4")}
        rec = [r["recovery"] for r in pr if "recovery" in r]
        if rec:
            rr = [x["rec"] for x in rec if x["rec"] is not None]
            fr = [x["false_rate"] for x in rec if x["false_rate"] is not None]
            s["recovery_mean"] = float(np.mean(rr)) if rr else None
            s["false_rate_mean"] = float(np.mean(fr)) if fr else None
        mv = collections.Counter(m for r in pr for m in r["moved"])
        s["moved_counts"] = mv.most_common(25)
        s["mean_moved"] = float(np.mean([len(r["moved"]) for r in pr]))
        out[lev] = s
    ps = [out[l]["p"] for l in out]
    adj, rej = X.holm(ps)
    for l, a, r in zip(out, adj, rej):
        s = out[l]
        s["p_holm"] = a
        gain = r and s["effect"] >= MIN_EFFECT
        cons = (l != "currier" and s["n_triples"] > 0 and s["triples_with_moves"] >= 0.5 * s["n_triples"]
                and s["trans_mean"] is not None and s["trans_mean"] >= MIN_TRANS)
        s["call"] = "KEYED" if gain and cons else ("GAIN WITHOUT CONSISTENCY" if gain else "NO GAIN")
    return out


# ------------------------------------------------------------------ H3K
def load_mix(name):
    p = X.RES / ("mix_%s.jsonl" % name)
    if not p.exists():
        return None
    return [json.loads(l) for l in open(p)]


def deltas(h):
    return {k: h[str(k)] - h[str(k - 1)] for k in range(2, X.MAX_K + 1)}


def select(d, Q):
    K = 1
    while K < X.MAX_K and d[K + 1] > max(Q[K + 1], 0.001):
        K += 1
    return K


def ari(a, b):
    def comb2(n):
        return n * (n - 1) / 2
    ct = collections.Counter(zip(a, b))
    ra, rb = collections.Counter(a), collections.Counter(b)
    sij = sum(comb2(v) for v in ct.values())
    sa, sb = sum(comb2(v) for v in ra.values()), sum(comb2(v) for v in rb.values())
    n = comb2(len(a))
    exp = sa * sb / n if n else 0
    mx = 0.5 * (sa + sb)
    return (sij - exp) / (mx - exp) if mx != exp else 0.0


def cramers_v(a, b):
    ct = collections.Counter(zip(a, b))
    ra, rb = sorted(set(a)), sorted(set(b))
    if len(ra) < 2 or len(rb) < 2:
        return 0.0
    n = len(a)
    O = np.array([[ct[(x, y)] for y in rb] for x in ra], float)
    E = O.sum(1, keepdims=True) * O.sum(0, keepdims=True) / n
    chi2 = float(((O - E) ** 2 / E).sum())
    return math.sqrt(chi2 / (n * (min(len(ra), len(rb)) - 1)))


def page_meta():
    v = Gn.voynich()
    M = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for t in v:
        for k in ("cu", "hd", "se"):
            M[t["pg"]][k][t[k]] += 1
    out = {}
    for pg, d in M.items():
        m = {k: d[k].most_common(1)[0][0] for k in d}
        m["quire"] = Gn.quire(pg)
        m["bifolium"] = Gn.bif(pg)
        m["herbalA_h1_vs_B_h23"] = ("A1" if (m["cu"] == "A" and m["hd"] == "1") else
                                    "B23" if (m["cu"] == "B" and m["hd"] in ("2", "3")) else "other")
        m["herbal_A_vs_B"] = ("hA" if m["se"] == "herbal" and m["cu"] == "A" else
                              "hB" if m["se"] == "herbal" and m["cu"] == "B" else "nonherbal")
        out[pg] = m
    return out


def mix_analyse(name):
    rows = load_mix(name)
    if not rows:
        return None
    obs = [r for r in rows if r["kind"] == "obs"]
    nul = [r for r in rows if r["kind"] == "null"]
    boo = [r for r in rows if r["kind"] == "boot"]
    if not obs or not nul:
        return {"incomplete": True}
    o = obs[0]
    d = deltas(o["hll"])
    ND = {k: [deltas(r["hll"])[k] for r in nul] for k in range(2, X.MAX_K + 1)}
    Q = {k: float(np.percentile(ND[k], 95)) for k in ND}
    Kh = select(d, Q)
    bK = [select(deltas(r["hll"]), Q) for r in boo]
    res = {"hll": o["hll"], "delta": d, "Q95": Q, "null_mean": {k: float(np.mean(v)) for k, v in ND.items()},
           "null_sd": {k: float(np.std(v, ddof=1)) for k, v in ND.items()}, "K_hat": Kh,
           "boot_K": dict(collections.Counter(bK)), "n_boot": len(bK), "n_null": len(nul),
           "boot_ci90": [int(np.percentile(bK, 5)), int(np.percentile(bK, 95))] if bK else None,
           "boot_share_K3": (bK.count(3) / len(bK)) if bK else None}
    res["K3_supported"] = bool(Kh == 3 and d[2] > Q[2] and d[3] > Q[3] and d[4] <= max(Q[4], 0.001)
                               and res["boot_share_K3"] is not None and res["boot_share_K3"] >= 0.5)
    z = o["fit_full"][str(Kh)]["z"]
    res["groups"] = collections.Counter(z).most_common()
    if o.get("true"):
        res["ari_true"] = ari(o["true"], z)
    if name in ("voynich", "timm"):
        meta = page_meta()
        pg = o["pages"]
        res["crosstab"] = {}
        for k in ("cu", "hd", "se", "quire", "bifolium", "herbalA_h1_vs_B_h23", "herbal_A_vs_B"):
            lab = [str(meta[p][k]) for p in pg]
            ct = collections.Counter(zip(z, lab))
            res["crosstab"][k] = {"V": cramers_v(z, lab), "ARI": ari(z, lab),
                                  "table": {str(g): {l: ct[(g, l)] for l in sorted(set(lab))} for g in sorted(set(z))}}
        res["pages_by_group"] = {str(g): [p for p, zz in zip(pg, z) if zz == g] for g in sorted(set(z))}
        labels = o["labels"]
        res["group_maps"] = [[labels[i] + "->" + labels[j], "comp %d" % k]
                             for k, i, j in o["fit_full"][str(Kh)]["moved"]]
    return res


def main():
    V = {"pairs": {}, "mix": {}}
    for name in NEG + POS + ["shuffled_voynich", "voynich"]:
        a = analyse(name)
        if a:
            V["pairs"][name] = a
    P = V["pairs"]
    # gates
    gpos = {}
    for name in POS:
        if name not in P:
            continue
        _, kind, unit, lang = name.split("_")
        s = P[name][unit]
        ok_rec = True if kind in ("lav",) else (s.get("recovery_mean") or 0) >= 0.80
        ok_det = True if kind == "p2" else s["call"] == "KEYED"
        gpos[name] = {"recovery": s.get("recovery_mean"), "call": s["call"], "pass": bool(ok_rec and ok_det)}
    gneg = {n: {l: P[n][l]["call"] for l in P[n]} for n in NEG if n in P}
    G = {"G_POS": all(v["pass"] for v in gpos.values()) and len(gpos) == len(POS),
         "G_NEG": all(c != "KEYED" for v in gneg.values() for c in v.values()) and len(gneg) == len(NEG)}
    V["gates_core"] = {"pos": gpos, "neg": gneg, **G}
    V["core_certified"] = G["G_POS"] and G["G_NEG"]
    for name in ["K1_k4_latin", "K2_k4_latin", "K3_k4_latin", "K4_k4_latin", "K3_k8_latin", "K3_k4_italian",
                 "topic2_latin", "topicdis_latin", "timm", "voynich"]:
        m = mix_analyse(name)
        if m:
            V["mix"][name] = m
    M = V["mix"]
    true_K = {"K1_k4_latin": 1, "K2_k4_latin": 2, "K3_k4_latin": 3, "K4_k4_latin": 4, "K3_k8_latin": 3,
              "K3_k4_italian": 3, "topic2_latin": 1, "topicdis_latin": 1}
    gm = {n: {"K_hat": M[n].get("K_hat"), "true": k, "pass": M[n].get("K_hat") == k} for n, k in true_K.items() if n in M}
    V["gates_h3k"] = {"controls": gm,
                      "G_H3K_POS": all(gm[n]["pass"] for n in gm if not n.startswith("topic")) and len(gm) == 8,
                      "G_H3K_NEG": all(gm[n]["pass"] for n in gm if n.startswith("topic"))}
    V["h3k_certified"] = V["gates_h3k"]["G_H3K_POS"] and V["gates_h3k"]["G_H3K_NEG"]
    X.jdump(V, "verdict.json")
    tables(V)


def f(x, d=4):
    return "-" if x is None else ("%.*f" % (d, x))


def tables(V):
    L_ = ["# Round 109 tables (generated by 1093_verdict.py)", ""]
    L_.append("## Core: level statistics (CV gain T vs same-key split null, 30 seeds)")
    L_.append("")
    L_.append("| corpus | level | T | null mean (sd) | effect | z | p Holm | triples moved / n | transitivity | recovery | call |")
    L_.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for n, a in V["pairs"].items():
        for l, s in a.items():
            L_.append("| %s | %s | %s | %s (%s) | %s | %.1f | %s | %d / %d | %s | %s | %s |" % (
                n, l, f(s["T"]), f(s["null_mean"]), f(s["null_sd"]), f(s["effect"]), s["z"], f(s["p_holm"], 3),
                s["triples_with_moves"], s["n_triples"], f(s["trans_mean"], 2), f(s.get("recovery_mean"), 2), s["call"]))
    L_.append("")
    L_.append("## Restricted searches (1 / 2 / 4 transpositions): effect (z)")
    L_.append("")
    L_.append("| corpus | level | k=1 | k=2 | k=4 |")
    L_.append("|---|---|---|---|---|")
    for n, a in V["pairs"].items():
        for l, s in a.items():
            if "restricted" in s:
                r = s["restricted"]
                L_.append("| %s | %s | %s |" % (n, l, " | ".join("%s (%.1f)" % (f(r[k]["effect"]), r[k]["z"]) for k in ("1", "2", "4"))))
    L_.append("")
    L_.append("## H3K: held-out increments Delta_K (null Q95)")
    L_.append("")
    L_.append("| corpus | " + " | ".join("D%d (Q95)" % k for k in range(2, X.MAX_K + 1)) + " | K-hat | bootstrap K | 90% CI | ARI true |")
    L_.append("|---|" + "---|" * (X.MAX_K - 1) + "---|---|---|---|")
    for n, m in V["mix"].items():
        if m.get("incomplete"):
            continue
        L_.append("| %s | %s | %d | %s | %s | %s |" % (
            n, " | ".join("%s (%s)" % (f(m["delta"][k], 4), f(m["Q95"][k], 4)) for k in range(2, X.MAX_K + 1)),
            m["K_hat"], m["boot_K"], m["boot_ci90"], f(m.get("ari_true"), 2)))
    open(X.RES / "tables.md", "w").write("\n".join(L_) + "\n")


if __name__ == "__main__":
    main()
