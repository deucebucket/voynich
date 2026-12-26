#!/usr/bin/env python3
"""Round 51 Part A (prereg scripts51/PREREG51_LINE_START_TWINS.md): line-initial words.
A1 enriched line-initial word types (round-19 rule) overall and by stratum; first-unit ratios.
A2 prefix vs vocabulary (VNEW, PSTRIP, PLINE) with a within-line permutation null.
A3 carry-over across the line break (C1 MI, C2 join, C3 copy) with a within-page null.
Every statistic on Voynich and on every control. Output: results51/partA.json
"""
import sys, math, time, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common51 as K  # noqa: E402

C, L = K.C, K.L
C19, E19 = C.C19, C.E19
N_PERM_A2, N_PERM_A3, N_PERM_WL = 1000, 2000, 200
UNITS_TAB = ["p", "pch", "dch", "tch", "t", "k", "f", "s", "d", "y", "o", "qo", "ch", "sh", "a", "l", "r", "cth", "ckh"]
STRATA = [("cu", "A"), ("cu", "B"), ("hd", "1"), ("hd", "2"), ("hd", "3"), ("hd", "4"), ("hd", "5"),
          ("se", "herbal"), ("se", "stars"), ("se", "biological"), ("se", "pharmaceutical"), ("se", "other")]
MAIN_SE = {"herbal", "stars", "biological", "pharmaceutical"}


def zrow(obs, null):
    null = np.asarray(null, float)
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    z = (obs - mu) / sd if sd > 0 else float("nan")
    p = float((np.sum(np.abs(null - mu) >= abs(obs - mu) - 1e-12) + 1) / (len(null) + 1))
    return {"obs": float(obs), "null_mean": mu, "null_sd": sd, "z": z, "ratio": obs / mu if mu else float("nan"), "p": p}


# ------------------------------------------------------------------ A1
def enrich(tokens, mask_kind):
    T = C19.Text(tokens)
    if mask_kind == "all":
        starts, lens, _ = E19.line_struct(T)
        m = np.zeros(T.n, bool)
        m[starts] = True
    else:
        m = np.zeros(T.n, bool)
        for idx in K.eligible_lines(tokens):
            m[idx[0]] = True
    r = E19.slot_enrich(T, m, nseeds=2)
    return {"n_enriched": r["n_enriched"], "slot_tokens": r["slot_tokens"], "n_tested": r["n_tested_n_ge_20"],
            "false_flags": r["false_flags_per_shuffled_corpus"],
            "enriched": [{k: e[k] for k in ("word", "n", "O", "E_pagelocal", "O_over_E", "z")} for e in r["enriched"]],
            "depleted": [{k: e[k] for k in ("word", "n", "O", "E_pagelocal", "O_over_E", "z")} for e in r["depleted"][:10]]}


def first_unit_ratios(tokens, lines):
    f, m = collections.Counter(), collections.Counter()
    for idx in lines:
        f[tokens[idx[0]]["u"][0]] += 1
        for i in idx[1:-1]:
            m[tokens[i]["u"][0]] += 1
    nf, nm = sum(f.values()), sum(m.values())
    out = {}
    for u in UNITS_TAB:
        sf, sm = f[u] / max(nf, 1), m[u] / max(nm, 1)
        out[u] = {"first": f[u], "first_share": sf, "mid_share": sm, "ratio": sf / sm if sm > 0 else None}
    return out, nf


def stratum_tokens(tokens, key, val):
    if key == "se" and val == "other":
        return [t for t in tokens if t.get("se") not in MAIN_SE]
    return [t for t in tokens if t.get(key) == val]


# ------------------------------------------------------------------ A2
class A2Data:
    def __init__(self, tokens):
        lines = K.eligible_lines(tokens)
        types = {}

        def tid(u):
            u = tuple(u)
            if u not in types:
                types[u] = len(types)
            return types[u]

        self.lines = lines
        ids, rem, plin, lng = [], [], [], []
        for idx in lines:
            us = [tuple(tokens[i]["u"]) for i in idx]
            ids.append([tid(u) for u in us])
            cnt = collections.Counter(us)
            r_, p_, l_ = [], [], []
            for j, u in enumerate(us):
                l_.append(len(u))
                if len(u) >= 2:
                    r = u[1:]
                    r_.append(tid(r))
                    # remainder occurs at another position of the same line
                    p_.append(cnt[r] - (1 if r == u else 0) > 0)
                else:
                    r_.append(-1)
                    p_.append(False)
            rem.append(r_)
            plin.append(p_)
            lng.append(l_)
        self.V = len(types)
        self.types = {v: k for k, v in types.items()}
        self.n = np.array([len(x) for x in ids])
        self.off = np.concatenate([[0], np.cumsum(self.n)[:-1]])
        self.ids = np.array([x for l in ids for x in l])
        self.rem = np.array([x for l in rem for x in l])
        self.plin = np.array([x for l in plin for x in l], bool)
        self.lng = np.array([x for l in lng for x in l])
        self.tot = np.bincount(self.ids, minlength=self.V)

    def stats(self, fi, la):
        """fi, la: global token positions of the first and last word for each line."""
        mid = self.tot - np.bincount(self.ids[fi], minlength=self.V) - np.bincount(self.ids[la], minlength=self.V)
        first = self.ids[fi]
        vnew = float(np.mean(mid[first] == 0))
        r = self.rem[fi]
        ok = r >= 0
        pstrip = float(np.mean(mid[r[ok]] >= 2)) if ok.any() else float("nan")
        pline = float(np.mean(self.plin[fi][ok])) if ok.any() else float("nan")
        return vnew, pstrip, pline, mid

    def observed(self):
        return self.stats(self.off, self.off + self.n - 1)

    def perm(self, rng):
        r1 = np.floor(rng.random(len(self.n)) * self.n).astype(int)
        r2 = np.floor(rng.random(len(self.n)) * (self.n - 1)).astype(int)
        r2 = r2 + (r2 >= r1)
        return self.stats(self.off + r1, self.off + r2)


def a2(tokens, seed=5110, n_perm=N_PERM_A2, detail=False):
    D = A2Data(tokens)
    vnew, pstrip, pline, mid = D.observed()
    rng = np.random.default_rng(seed)
    nv, ns, nl = [], [], []
    for _ in range(n_perm):
        a, b, c, _ = D.perm(rng)
        nv.append(a); ns.append(b); nl.append(c)
    out = {"n_lines": len(D.lines), "VNEW": zrow(vnew, nv), "PSTRIP": zrow(pstrip, ns), "PLINE": zrow(pline, nl)}
    # length-matched reference: PSTRIP among line-middle tokens by length
    fi, la = D.off, D.off + D.n - 1
    is_mid = np.ones(len(D.ids), bool)
    is_mid[fi] = False
    is_mid[la] = False
    okm = is_mid & (D.rem >= 0)
    hit = np.zeros(len(D.ids), bool)
    hit[D.rem >= 0] = mid[D.rem[D.rem >= 0]] >= 2
    # a middle token's own occurrence may be its remainder only if r == itself (impossible), fine
    byl = {}
    for l_ in np.unique(D.lng[okm]):
        s = okm & (D.lng == l_)
        byl[int(l_)] = float(hit[s].mean())
    okf = D.rem[fi] >= 0
    exp = np.mean([byl.get(int(l_), np.nan) for l_ in D.lng[fi][okf]])
    out["PSTRIP_length_matched_expected"] = float(exp)
    out["PSTRIP_middle_all"] = float(hit[okm].mean()) if okm.any() else float("nan")
    out["len_ratio_first_mid"] = float(D.lng[fi].mean() / D.lng[is_mid].mean())
    if detail:
        # per first unit
        fu = collections.defaultdict(lambda: [0, 0, collections.Counter()])
        mu_ = collections.defaultdict(lambda: [0, 0])
        for j, g in enumerate(fi):
            u = D.types[D.ids[g]]
            if len(u) < 2:
                continue
            x = fu[u[0]]
            x[0] += 1
            x[1] += int(hit[g])
            x[2]["".join(D.types[D.rem[g]])] += 1
        for g in np.nonzero(okm)[0]:
            u = D.types[D.ids[g]]
            y = mu_[u[0]]
            y[0] += 1
            y[1] += int(hit[g])
        out["per_first_unit"] = {u: {"n_first": fu[u][0], "pstrip_first": fu[u][1] / fu[u][0] if fu[u][0] else None,
                                     "n_mid": mu_[u][0], "pstrip_mid": mu_[u][1] / mu_[u][0] if mu_[u][0] else None,
                                     "top_remainders": fu[u][2].most_common(6)}
                                 for u in UNITS_TAB if fu[u][0] >= 10}
        out["_midcount"] = {"".join(D.types[i]): int(c) for i, c in enumerate(mid) if c > 0}
        out["_firstcount"] = collections.Counter("".join(D.types[D.ids[g]]) for g in fi)
    return out


# ------------------------------------------------------------------ A3
def mi(x, y):
    xs, xi = np.unique(x, return_inverse=True)
    ys, yi = np.unique(y, return_inverse=True)
    M = np.zeros((len(xs), len(ys)))
    np.add.at(M, (xi, yi), 1)
    P = M / M.sum()
    px, py = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
    nz = P > 0
    return float((P[nz] * np.log2(P[nz] / (px @ py)[nz])).sum())


def a3(tokens, seed=5120, n_perm=N_PERM_A3):
    br = K.breaks(tokens)
    if len(br) < 30:
        return {"n_breaks": len(br)}
    vocab = collections.Counter(tuple(t["u"]) for t in tokens)
    att = {u for u, c in vocab.items() if c >= 2}
    pg = [tokens[a]["pg"] for a, _ in br]
    groups = collections.defaultdict(list)
    for k, p in enumerate(pg):
        groups[p].append(k)
    groups = [np.array(v) for v in groups.values()]
    A = [tuple(tokens[a]["u"]) for a, _ in br]
    B = [tuple(tokens[b]["u"]) for _, b in br]
    lastu = np.array([hash(a[-1]) for a in A])
    firstu = np.array([hash(b[0]) for b in B])
    # per page matrices for join and copy
    J, Cm = [], []
    for g in groups:
        J.append(np.array([[A[i] + B[j] in att for j in g] for i in g]))
        Cm.append(np.array([[A[i] == B[j] or L.one_edit(list(A[i]), list(B[j])) for j in g] for i in g]))
    nb = len(br)

    def stat_perm(perms):
        fu = np.empty(nb, firstu.dtype)
        j_ = c_ = 0
        for g, pm, Jm, Cc in zip(groups, perms, J, Cm):
            fu[g] = firstu[g[pm]]
            ar = np.arange(len(g))
            j_ += Jm[ar, pm].sum()
            c_ += Cc[ar, pm].sum()
        return mi(lastu, fu), j_ / nb, c_ / nb

    ident = [np.arange(len(g)) for g in groups]
    o1, o2, o3 = stat_perm(ident)
    rng = np.random.default_rng(seed)
    n1, n2, n3 = [], [], []
    for _ in range(n_perm):
        a, b, c = stat_perm([rng.permutation(len(g)) for g in groups])
        n1.append(a); n2.append(b); n3.append(c)
    out = {"n_breaks": nb, "C1_MI": zrow(o1, n1), "C2_join": zrow(o2, n2), "C3_copy": zrow(o3, n3)}
    ps = sorted([(out[k]["p"] if out[k]["z"] > 0 else 1.0, k) for k in ("C1_MI", "C2_join", "C3_copy")])
    m = len(ps)
    holm, run = {}, 0.0
    for r, (p, k) in enumerate(ps):
        run = max(run, min(1.0, p * (m - r)))
        holm[k] = run
    out["holm"] = holm
    out["carry_over"] = any(holm[k] <= 0.05 for k in holm)
    # within-line reference C1
    lines = [idx for idx in L.groups(tokens, "ln") if len(idx) >= 2]
    pairs_a = [tokens[i]["u"][-1] for idx in lines for i in idx[:-1]]
    pairs_b = [tokens[i]["u"][0] for idx in lines for i in idx[1:]]
    o_wl = mi(np.array([hash(x) for x in pairs_a]), np.array([hash(x) for x in pairs_b]))
    nwl = []
    rng2 = np.random.default_rng(seed + 1)
    for _ in range(N_PERM_WL):
        xa, xb = [], []
        for idx in lines:
            pm = rng2.permutation(len(idx))
            us = [tokens[idx[q]]["u"] for q in pm]
            xa += [hash(u[-1]) for u in us[:-1]]
            xb += [hash(u[0]) for u in us[1:]]
        nwl.append(mi(np.array(xa), np.array(xb)))
    out["within_line_C1_reference"] = zrow(o_wl, nwl)
    out["example_joins"] = collections.Counter("".join(A[k]) + "|" + "".join(B[k]) for k in range(nb)
                                               if A[k] + B[k] in att).most_common(12)
    return out


def main():
    t0 = time.time()
    res = {"corpora": {}}
    for name in K.CORPORA:
        tok = K.control(name)
        r = {"n_tokens": len(tok)}
        if name in K.REAL_TEXTS:
            r["hyphenated_line_ends"] = K.hyphen_count(name)
        r["A1_all"] = enrich(tok, "all")
        r["A1_eligible"] = enrich(tok, "eligible")
        r["first_unit"], r["n_first"] = first_unit_ratios(tok, K.eligible_lines(tok))
        r["A2"] = a2(tok, detail=(name in ("voynich", "SIGN", "LEX")))
        r["A3"] = a3(tok)
        if name == "voynich":
            strata = {}
            for key, val in STRATA:
                st = stratum_tokens(tok, key, val)
                lines = K.eligible_lines(st)
                if len(lines) < 60:
                    strata[f"{key}={val}"] = {"n_lines": len(lines)}
                    continue
                fu, nf = first_unit_ratios(st, lines)
                e = enrich(st, "eligible")
                a = a2(st, n_perm=300)
                strata[f"{key}={val}"] = {"n_lines": len(lines), "n_tokens": len(st), "A1_eligible": e,
                                          "first_unit": fu, "A2": {k: a[k] for k in ("VNEW", "PSTRIP", "PLINE")}}
            r["strata"] = strata
            # enriched types: decomposition
            mc, fc = r["A2"].pop("_midcount"), r["A2"].pop("_firstcount")
            dec = []
            T = C19.Text(tok)
            for e in r["A1_eligible"]["enriched"]:
                u = T.types[T.widx[e["word"]]]
                rem = "".join(u[1:]) if len(u) >= 2 else ""
                dec.append({"word": e["word"], "units": list(u), "first_unit": u[0], "remainder": rem,
                            "remainder_mid_count": mc.get(rem, 0), "word_mid_count": mc.get(e["word"], 0),
                            "word_first_count": fc.get(e["word"], 0), "O_over_E": e["O_over_E"], "z": e["z"]})
            r["A1_decomposition"] = dec
        else:
            r["A2"].pop("_midcount", None)
            r["A2"].pop("_firstcount", None)
        res["corpora"][name] = r
        a2_ = r["A2"]
        a3_ = r["A3"]
        print(f"{name:15s} M11-all {r['A1_all']['n_enriched']:3d} elig {r['A1_eligible']['n_enriched']:3d} | "
              f"VNEW z {a2_['VNEW']['z']:+.1f} PSTRIP {a2_['PSTRIP']['obs']:.3f}/{a2_['PSTRIP']['null_mean']:.3f} z {a2_['PSTRIP']['z']:+.1f} "
              f"PLINE z {a2_['PLINE']['z']:+.1f} | breaks {a3_.get('n_breaks')} "
              + (f"C1 z {a3_['C1_MI']['z']:+.1f} C2 {a3_['C2_join']['obs']:.3f} z {a3_['C2_join']['z']:+.1f} C3 z {a3_['C3_copy']['z']:+.1f}"
                 if "C1_MI" in a3_ else "") + f"  [{time.time()-t0:.0f}s]", flush=True)
    K.jdump(res, K.RES / "partA.json")


if __name__ == "__main__":
    main()
