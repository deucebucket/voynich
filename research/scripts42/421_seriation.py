#!/usr/bin/env python3
"""Round 42 Part 2a/2a'/2b/2e: seriation of scribes and quires with planted-drift controls,
shared-variant adoption, Currier A->B candidate order (prereg PREREG42_SCRIBES.md).
Writes results42/seriation.json, seriation_controls.json, quire_seriation.json, adoption.json."""
import sys, pathlib, collections, random, itertools, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import multiprocessing as mp
import numpy as np
import scipy.stats as ss
import common42 as C  # noqa: E402
from sf23.nulls import timm_tokens  # noqa: E402

L = C.L
N_BOOT = 1000
N_REP = 50
N_BOOT_REP = 200
DELTA = 0.05
QUIRE_FIX = {"fRos": "N"}


def mrows(pages, meta):
    return [meta[p] for p in pages]


# ------------------------------------------------------------------ synthetic drift
def shuffle_all(tokens, vrows, rng):
    out = [dict(t) for t in tokens]
    words = [(t["w"], t["u"]) for t in out]
    rng.shuffle(words)
    for t, (w, u) in zip(out, words):
        t["w"], t["u"] = w, list(u)
    vout = [dict(x) for x in vrows]
    by = collections.defaultdict(list)
    for j, x in enumerate(vout):
        by[x["letter"]].append(j)
    for js in by.values():
        cs = [vout[j]["code"] for j in js]
        rng.shuffle(cs)
        for j, c in zip(js, cs):
            vout[j]["code"] = c
    return out, vout


def convert(u, a, b, fr, rng):
    return [b if (g == a and rng.random() < fr) else g for g in u]


def plant(tokens, vrows, pos_of_page, frac_per_pos, rng, section_plant=True):
    """pos_of_page: page -> drift position (float); conversion fraction = pos * frac_per_pos"""
    out = []
    for t in tokens:
        t = dict(t)
        u = list(t["u"])
        if section_plant:
            if t["se"] == "biological":
                u = convert(u, "o", "qo", 0.10, rng)
            elif t["se"] == "herbal":
                u = convert(u, "y", "o", 0.10, rng)
        fr = pos_of_page.get(t["pg"], 0) * frac_per_pos
        if fr > 0:
            for a, b in (("ch", "sh"), ("cth", "ckh"), ("k", "t")):
                u = convert(u, a, b, fr, rng)
        t["u"] = u; t["w"] = "".join(u)
        out.append(t)
    vout = []
    for x in vrows:
        x = dict(x)
        fr = pos_of_page.get(x["page"], 0) * frac_per_pos
        if fr > 0:
            if x["letter"] == "f" and x["code"] == "f" and rng.random() < fr:
                x["code"] = "u"
            if x["letter"] == "p" and x["code"] == "g" and rng.random() < fr:
                x["code"] = "j"
        vout.append(x)
    return out, vout


def _rep_scribes(args):
    rep, delta, featset = args
    rng = random.Random(9000 + rep)
    v, vr = C.voynich(), C.v101_rows()
    sh, svr = shuffle_all(v, vr, rng)
    perm = C.HANDS[:]
    rng.shuffle(perm)                      # perm[r] = hand at drift position r
    pos_of_hand = {h: r for r, h in enumerate(perm)}
    pos_of_page = {t["pg"]: pos_of_hand[t["hd"]] for t in sh}
    pt, pv = plant(sh, svr, pos_of_page, delta, rng)
    pages, meta, R = C.page_matrix(pt, pv)
    mr = mrows(pages, meta)
    feats, _ = C.included_feats(R, mr, featset)
    s = C.seriate(R, mr, feats, n_boot=N_BOOT_REP, seed=9000 + rep)
    tau = C.kendall_abs(s["order"], perm)
    return {"rep": rep, "delta": delta, "planted": perm, "order": s["order"], "tau": tau,
            "stable": s["stable"], "order_support": s["order_support"], "feats": feats,
            "min_adj": min(s["order_adjacency_support"])}


def _rep_quires(args):
    rep, = args
    rng = random.Random(9500 + rep)
    v, vr = C.voynich(), C.v101_rows()
    sh, svr = shuffle_all(v, vr, rng)
    qp = quire_of_pages({t["pg"] for t in sh})
    qs = sorted(set(qp.values()))
    perm = qs[:]
    rng.shuffle(perm)
    k = len(perm)
    pos = {q: r for r, q in enumerate(perm)}
    pos_of_page = {p: pos[qp[p]] for p in qp}
    pt, pv = plant(sh, svr, pos_of_page, 0.20 / (k - 1), rng)
    res = quire_seriation(pt, pv, n_boot=0)
    return {"rep": rep, "planted": perm, "order": res["order"], "tau": C.kendall_abs(res["order"], perm)}


# ------------------------------------------------------------------ quires
def quire_of_pages(pset):
    zh = C.zl_headers()
    out = {}
    for p in pset:
        if p in zh:
            out[p] = zh[p]["Q"]
        elif p in QUIRE_FIX:
            out[p] = QUIRE_FIX[p]
    return out


def quire_vectors(R, pages, qp, feats, w=None):
    qs = sorted(set(qp.values()))
    if w is None:
        w = np.ones(len(pages))
    Q = np.zeros((len(qs), R.shape[1]))
    qi = {q: i for i, q in enumerate(qs)}
    for i, p in enumerate(pages):
        if p in qp:
            Q[qi[qp[p]]] += w[i] * R[i]
    V = np.stack([C.feat_value(Q, f) for f in feats], 1)
    return qs, V


def standardise(V, mu=None, sd=None):
    if mu is None:
        mu = np.nanmean(V, 0); sd = np.nanstd(V, 0)
    sd = np.where(sd > 0, sd, 1)
    Z = (V - mu) / sd
    return np.nan_to_num(Z), mu, sd


def quire_seriation(tokens, vrows, n_boot=500, seed=C.SEED, feats=None):
    pages, meta, R = C.page_matrix(tokens, vrows)
    qp = quire_of_pages(set(pages))
    feats = feats or C.S_LETTER
    qs, V = quire_vectors(R, pages, qp, feats)
    Z, mu, sd = standardise(V)
    D = C.dist_matrix(Z)
    order = C.spectral_order(D)
    oq = [qs[i] for i in order]
    out = {"quires": qs, "order": oq, "feats": feats, "path_len": C.path_len(D, order)}
    if n_boot:
        rng = np.random.default_rng(seed)
        strata = collections.defaultdict(list)
        for i, p in enumerate(pages):
            if p in qp:
                strata[qp[p]].append(i)
        adj = collections.Counter()
        taus = []
        for b in range(n_boot):
            w = C.boot_weights(list(strata.values()), len(pages), rng)
            _, Vb = quire_vectors(R, pages, qp, feats, w)
            Zb, _, _ = standardise(Vb, mu, sd)
            ob = [qs[i] for i in C.spectral_order(C.dist_matrix(Zb))]
            taus.append(C.kendall_abs(ob, oq))
            for i in range(len(ob) - 1):
                adj[tuple(sorted((ob[i], ob[i + 1])))] += 1
        out["order_adjacency_support"] = [adj[tuple(sorted((oq[i], oq[i + 1])))] / n_boot for i in range(len(oq) - 1)]
        out["boot_tau_with_point_order"] = {"median": float(np.median(taus)), "mean": float(np.mean(taus)),
                                            "q10": float(np.quantile(taus, 0.1))}
        out["top_adjacencies"] = [{"pair": "-".join(k), "share": c / n_boot} for k, c in adj.most_common(15)]
    bound = sorted(qs)
    out["tau_with_bound_order"] = C.kendall_abs(oq, bound)
    hands = collections.defaultdict(collections.Counter)
    secs = collections.defaultdict(collections.Counter)
    for i, p in enumerate(pages):
        if p in qp:
            hands[qp[p]][meta[p][0]] += R[i, C.RI["words"]]
            secs[qp[p]][meta[p][1]] += R[i, C.RI["words"]]
    out["quire_main_hand"] = {q: hands[q].most_common(1)[0][0] for q in qs}
    out["quire_main_section"] = {q: secs[q].most_common(1)[0][0] for q in qs}
    out["quire_hands"] = {q: dict(hands[q]) for q in qs}
    seq = [out["quire_main_hand"][q] for q in oq]
    out["hand_sequence_along_order"] = seq
    out["hand_changes_along_order"] = sum(seq[i] != seq[i + 1] for i in range(len(seq) - 1))
    rng = random.Random(seed)
    null = []
    for _ in range(10000):
        s2 = seq[:]
        rng.shuffle(s2)
        null.append(sum(s2[i] != s2[i + 1] for i in range(len(s2) - 1)))
    out["hand_changes_null_mean"] = float(np.mean(null))
    out["hand_changes_p_fewer"] = float((1 + sum(n <= out["hand_changes_along_order"] for n in null)) / 10001)
    return out


# ------------------------------------------------------------------ 2b adoption
def adoption(R, pages, meta, feats_all, base_feats, n_perm=10000, seed=C.SEED):
    mr = mrows(pages, meta)
    rng = np.random.default_rng(seed)
    out = {}
    secs = np.array([m[1] for m in mr])
    hands = np.array([m[0] for m in mr])
    for f in feats_all:
        loo = [x for x in base_feats if x != f]
        E, _, _ = C.hand_effects(R, mr, loo)
        order = list(C.canon(C.best_order(E)[0]))
        order_h = [C.HANDS[i] for i in order]
        pos = {h: i for i, h in enumerate(order_h)}
        _, raw, sec = C.hand_effects(R, mr, [f])
        den = C.feat_den(R, f)
        y = C.feat_value(R, f)
        adj = np.array([y[i] - (sec[f].get(mr[i][1], 0.0) if f in sec else 0.0) for i in range(len(mr))])
        ok = (den >= 5) & ~np.isnan(adj)
        if ok.sum() < 10:
            out[f] = {"note": "too few pages with den >= 5"}
            continue

        def rho(hh):
            ps = np.array([pos[h] for h in hh[ok]])
            a = adj[ok]
            return ss.spearmanr(ps, a).correlation
        try:
            r_obs = rho(hands)
        except Exception:
            out[f] = {"note": "spearman failed"}
            continue
        null = []
        for _ in range(n_perm):
            hh = hands.copy()
            for s in set(secs.tolist()):
                ix = np.flatnonzero(secs == s)
                hh[ix] = rng.permutation(hh[ix])
            null.append(rho(hh))
        null = np.array(null)
        null = null[~np.isnan(null)]
        p = float((1 + np.sum(np.abs(null) >= abs(r_obs))) / (len(null) + 1))
        users = {h: float(C.feat_num(R[hands == h].sum(0), f)) if C.feat_num(R[hands == h].sum(0), f) is not None else None
                 for h in C.HANDS}
        out[f] = {"loo_order": order_h, "spearman": float(r_obs), "p": p, "n_pages": int(ok.sum()),
                  "hand_effect_raw": {C.HANDS[i]: C._f(raw[i, 0]) for i in range(5)},
                  "numerator_count_by_hand": users}
    return out


# ------------------------------------------------------------------ 2e Currier A -> B
def currier_ab(R, pages, meta, ser, feats, n_enum=True):
    res = {}
    res["hand1_end_share"] = ser["end_share"]["1"]
    res["adj_1_3_share"] = ser["adjacency_support"]["1-3"]
    E, _, _ = C.hand_effects(R, mrows(pages, meta), feats)
    D = C.dist_matrix(E)
    allo = list(C.orders(5))
    lens = {o: C.path_len(D, o) for o in allo}
    best = min(lens.values())
    i1, i3 = C.HANDS.index("1"), C.HANDS.index("3")
    cand = [o for o in allo if (o[0] == i1 and o[1] == i3) or (o[-1] == i1 and o[-2] == i3)]
    cbest = min(cand, key=lambda o: lens[o])
    res["candidate_best_order"] = [C.HANDS[i] for i in C.canon(cbest)]
    res["candidate_excess_path"] = lens[cbest] - best
    res["candidate_excess_rel"] = (lens[cbest] - best) / best
    tot = sum(ser["boot_orders"].values())
    res["boot_share_candidate_optimal"] = sum(c for o, c in ser["boot_orders"].items()
                                              if (o.split("-")[0] == "1" and o.split("-")[1] == "3") or
                                              (o.split("-")[-1] == "1" and o.split("-")[-2] == "3")) / tot
    # (iii) hand 3 stars A pages vs B pages: distance to hand 1 (letterform features, M1 page sd scale)
    mr = mrows(pages, meta)
    _, _, _ = C.hand_effects(R, mr, feats)
    h1 = [i for i, m in enumerate(mr) if m[0] == "1"]
    s3 = [i for i, m in enumerate(mr) if m[0] == "3" and m[1] == "stars"]
    sA = [i for i in s3 if mr[i][2] == "A"]
    # scale: sd across all pages of page values (den >= 5)
    scale = []
    fe = []
    for f in feats:
        y = C.feat_value(R, f); den = C.feat_den(R, f)
        ok = (den >= 5) & ~np.isnan(y)
        sd = float(np.std(y[ok])) if ok.sum() > 2 else 0
        if sd > 0:
            scale.append(sd); fe.append(f)
    v1 = np.array([C.feat_value(R[h1].sum(0), f) for f in fe])

    def dist(ix):
        vv = np.array([C.feat_value(R[ix].sum(0), f) for f in fe])
        d = np.nan_to_num((vv - v1) / np.array(scale))
        return float(np.sqrt((d ** 2).sum()))

    def stat(a_ix):
        b_ix = [i for i in s3 if i not in a_ix]
        return dist(b_ix) - dist(a_ix)       # > 0: A pages closer to hand 1
    obs = stat(sA)
    null = [stat(list(c)) for c in itertools.combinations(s3, len(sA))]
    res["h3_stars"] = {"feats": fe, "n_A": len(sA), "n_B": len(s3) - len(sA), "stat": obs,
                       "d_A_to_h1": dist(sA), "d_B_to_h1": dist([i for i in s3 if i not in sA]),
                       "p_one_sided": float(np.mean(np.array(null) >= obs - 1e-12)), "n_splits": len(null)}
    end = res["hand1_end_share"]
    if end >= 0.7 and res["h3_stars"]["p_one_sided"] < 0.05:
        res["verdict"] = "consistent"
    elif end < 0.3:
        res["verdict"] = "inconsistent"
    else:
        res["verdict"] = "undetermined"
    return res


def main():
    v, vr = C.voynich(), C.v101_rows()
    pages, meta, R = C.page_matrix(v, vr)
    mr = mrows(pages, meta)
    out = {"feature_inclusion": {}, "runs": {}}
    for name, fs in (("S_letter", C.S_LETTER), ("S_full", C.S_FULL)):
        keep, drop = C.included_feats(R, mr, fs)
        out["feature_inclusion"][name] = {"kept": keep, "dropped": drop}
        out["runs"][name + "_M1"] = C.seriate(R, mr, keep, n_boot=N_BOOT)
        print(name, "M1", out["runs"][name + "_M1"]["order"], out["runs"][name + "_M1"]["order_support"],
              out["runs"][name + "_M1"]["order_adjacency_support"], out["runs"][name + "_M1"]["stable"])
    keep = out["feature_inclusion"]["S_letter"]["kept"]
    out["runs"]["S_letter_M2"] = C.seriate(R, mr, keep, n_boot=N_BOOT, currier=True)
    print("S_letter M2", out["runs"]["S_letter_M2"]["order"], out["runs"]["S_letter_M2"]["order_support"])
    # deviation: four hands without hand 4 (keeps more v101 features)
    h4 = ["1", "2", "3", "5"]
    ix = [i for i, m in enumerate(mr) if m[0] in h4]
    R4, mr4 = R[ix], [mr[i] for i in ix]
    keep4, drop4 = C.included_feats(R4, mr4, C.S_LETTER, hands=h4)
    out["feature_inclusion"]["S_letter_4hands"] = {"kept": keep4, "dropped": drop4}
    out["runs"]["S_letter_4hands_M1"] = C.seriate(R4, mr4, keep4, n_boot=N_BOOT, hands=h4)
    print("4 hands", out["runs"]["S_letter_4hands_M1"]["order"], out["runs"]["S_letter_4hands_M1"]["order_support"])
    # generic set
    units = C.gen_units(v)
    Rg, reg = C.gen_matrix(v, pages, units)
    out["runs"]["S_gen_M1"] = C.seriate(Rg, mr, list(reg), n_boot=N_BOOT, reg=reg)
    print("S_gen", out["runs"]["S_gen_M1"]["order"], out["runs"]["S_gen_M1"]["order_support"])
    # 2e
    out["currier_AB"] = currier_ab(R, pages, meta, out["runs"]["S_letter_M1"], keep)
    print("currier", {k: out["currier_AB"][k] for k in ("hand1_end_share", "adj_1_3_share", "candidate_best_order",
                                                         "candidate_excess_rel", "boot_share_candidate_optimal", "verdict")},
          out["currier_AB"]["h3_stars"]["p_one_sided"])
    C.dump("seriation.json", out)

    # 2b
    ad = adoption(R, pages, meta, C.S_LETTER, keep)
    C.dump("adoption.json", ad)
    for f, x in ad.items():
        print("adopt", f, x.get("loo_order"), x.get("spearman"), x.get("p"))

    # ---------------- controls
    ctrl = {}
    with mp.Pool(10) as pool:
        for setname, fs in (("S_letter", C.S_LETTER), ("S_full", C.S_FULL)):
            for delta, lab in ((DELTA, "positive"), (0.0, "negative")):
                reps = pool.map(_rep_scribes, [(r, delta, fs) for r in range(N_REP)])
                taus = [r["tau"] for r in reps]
                st = [r["stable"] for r in reps]
                ctrl[f"{lab}_{setname}"] = {"delta": delta, "median_abs_tau": float(np.median(taus)),
                                            "share_tau_ge_0.8": float(np.mean([t >= 0.8 for t in taus])),
                                            "share_stable": float(np.mean(st)), "reps": reps}
                print(lab, setname, ctrl[f"{lab}_{setname}"]["median_abs_tau"], ctrl[f"{lab}_{setname}"]["share_stable"])
        qreps = pool.map(_rep_quires, [(r,) for r in range(20)])
    ctrl["positive_quires"] = {"median_abs_tau": float(np.median([r["tau"] for r in qreps])), "reps": qreps}
    print("quire positive", ctrl["positive_quires"]["median_abs_tau"])
    for setname in ("S_letter", "S_full"):
        ctrl[f"gate_{setname}"] = {
            "positive_pass": ctrl[f"positive_{setname}"]["median_abs_tau"] >= 0.8 and ctrl[f"positive_{setname}"]["share_stable"] >= 0.8,
            "negative_pass": ctrl[f"negative_{setname}"]["share_stable"] <= 0.2}
    ctrl["gate_quires"] = {"positive_pass": ctrl["positive_quires"]["median_abs_tau"] >= 0.8}
    # language controls, S_gen
    lang = {}
    for name in ("latin_bede", "italian_prose"):
        toks = C.control_with_meta(name)
        sets = [(name, toks)]
        if name == "latin_bede":
            enc, _ = L.substitution_encrypt(toks, seed=1)
            sets.append(("encrypted_bede", enc))
        for nm, tk in sets:
            pg, mt, _ = C.page_matrix(tk)
            u = C.gen_units(tk)
            Rg2, reg2 = C.gen_matrix(tk, pg, u)
            s = C.seriate(Rg2, mrows(pg, mt), list(reg2), n_boot=N_BOOT, reg=reg2)
            lang[nm] = {k: s[k] for k in ("order", "order_support", "order_adjacency_support", "stable", "pc1_share")}
            print("lang", nm, lang[nm])
    tm = timm_tokens(v, C.SEED)
    pg, mt, _ = C.page_matrix(tm)
    u = C.gen_units(tm)
    Rg2, reg2 = C.gen_matrix(tm, pg, u)
    s = C.seriate(Rg2, mrows(pg, mt), list(reg2), n_boot=N_BOOT, reg=reg2)
    lang["timm"] = {k: s[k] for k in ("order", "order_support", "order_adjacency_support", "stable", "pc1_share")}
    print("lang timm", lang["timm"])
    ctrl["language_S_gen"] = lang
    C.dump("seriation_controls.json", ctrl)

    # 2a' quires
    q = quire_seriation(v, vr, n_boot=500)
    C.dump("quire_seriation.json", q)
    print("quires", q["order"], q.get("boot_tau_with_point_order"), q["tau_with_bound_order"],
          q["hand_sequence_along_order"], q["hand_changes_p_fewer"])


if __name__ == "__main__":
    main()
