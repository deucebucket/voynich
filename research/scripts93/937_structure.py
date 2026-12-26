#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 93 steps 4-5 and PREREG93b.
Step 4: composite configurations (fixed sign vs free decoration), compared with split-bench openers.
Step 5: counting/tally on the parts vector: (a) slot MI vs independent slots, (b) complexity order within
page / autocorrelation / runs along the book, (c) one-slot steps within page / across pages; controls:
Cistercian book and random decorative book (200 sims each).
93b: Cistercian readings M1-M3: year band, monotone order (book, section), within-page +-1 step;
reachable digits per quadrant; Owner's compound as a named case.
-> results93/composite.json, results93/counting.json, results93/cistercian.json"""
import collections, math
import numpy as np
from scipy.stats import spearmanr, rankdata
import common93 as C
import lib93 as T
import lib93num as N

TWO = {"b_within_page"}
NP, NS, SP = (99, 4, 19) if C.FAST else (1999, 200, 199)
SP_MI = 19 if C.FAST else 49     # slot-MI permutations inside the 200 control simulations (normal-approx p)


# ------------------------------------------------------------------ step 4
def step4(rows):
    att = [r for r in rows if r["lab"].get("AT") not in (None, "none")]
    attrs = ["F", "AT", "AP", "R"]
    conf = [tuple(str(r["lab"].get(a)) for a in attrs) for r in att]
    c = collections.Counter(conf)

    def stats(cs):
        cc = collections.Counter(cs)
        n = len(cs)
        top = cc.most_common(1)[0][1] / n if n else float("nan")
        H = -sum(v / n * math.log2(v / n) for v in cc.values()) if n else float("nan")
        return top, H

    res = dict(n_attached=len(att), attrs=attrs)
    if len(att) >= 3:
        top, H = stats(conf)
        rng = np.random.default_rng(C.seed_of("step4"))
        cols = list(zip(*conf))
        nt, nh = [], []
        for _ in range(NP):
            sim = list(zip(*[rng.permutation(col) for col in cols]))
            a, b = stats(sim)
            nt.append(a); nh.append(-b)
        st = T.summarize(top, nt)
        sh = T.summarize(-H, nh)
        best, bn = c.most_common(1)[0]
        pages = len(set(r["page"] for r, cf in zip(att, conf) if cf == best))
        fixed = st["p"] < 0.05 and bn >= 5 and pages >= 3
        res.update(top_share=st, neg_entropy=sh, commonest=dict(config=best, n=bn, pages=pages),
                   configs=[dict(config=k, n=v) for k, v in c.most_common()],
                   verdict="fixed composite" if fixed else "free decoration")
        # same config with same stripped word (descriptive) vs within-bifolium permutation of configs
        words = [r["stripped"] for r in att]
        obs, npairs = T.same_word_agreement(np.array([hash(x) % 10 ** 9 for x in conf], float), words,
                                            ["x"] * len(att), False)
        res["same_word_same_config"] = dict(obs=obs, n_pairs=npairs)
    else:
        res["verdict"] = "too few attached elements to test"
    res["examples"] = [dict(par=r["par"], page=r["page"], config=cf, zl=r["zl"], rf=r["rf"], gc=r["gc"])
                       for r, cf in zip(att, conf)]
    # split benches (round 35 construction) on the same footing
    spl = [r for r in rows if r["lab"].get("F") == "split"]
    sconf = [tuple(str(r["lab"].get(a)) for a in attrs) for r in spl]
    sc = collections.Counter(sconf)
    res["split_bench"] = dict(n=len(spl), configs=[dict(config=k, n=v) for k, v in sc.most_common()],
                              top_share=(sc.most_common(1)[0][1] / len(spl) if spl else None),
                              pages=sorted(set(r["page"] for r in spl)),
                              zl_split_codes=[dict(par=r["par"], zl=r["zl"][:40]) for r in spl])
    comp = [r for r in rows if r["lab"].get("F") == "composite"]
    res["composite_class"] = dict(
        n=len(comp), positions=collections.Counter("first_on_page" if r["par_on_page"] == 0 else "later" for r in comp),
        rows=[dict(par=r["par"], page=r["page"], section=r["section"], hand=r["hand"], first_word=r["first_word"],
                   zl=r["zl"], rf=r["rf"], gc=r["gc"], labels=r["lab"]) for r in comp])
    return res


# ------------------------------------------------------------------ step 5
def step5_stats(X, comp, rows, rng, n_perm, forms, n_perm_mi=None):
    out = {}
    # (a) slot MI vs independent slots (permuted within form)
    obs = N.total_mi(X)
    nul = []
    fa = np.asarray(forms)
    for _ in range(n_perm_mi or n_perm):
        Y = X.copy()
        for j in range(X.shape[1]):
            for f in np.unique(fa):
                m = np.where(fa == f)[0]
                Y[m, j] = X[rng.permutation(m), j]
        nul.append(N.total_mi(Y))
    out["a_slot_mi"] = T.summarize(obs, nul)
    # (b1) complexity vs order within page
    groups = [r["page"] for r in rows]
    x = np.array([r["par_on_page"] for r in rows], float)
    cnt = collections.Counter(groups)
    keep = np.array([cnt[g] >= 2 for g in groups])
    o = T.corr_within(comp[keep], x[keep], np.array(groups)[keep])
    P = T.perm_within(n_perm, np.array(groups)[keep], rng)
    out["b_within_page"] = T.summarize(o, [T.corr_within(comp[keep][pp], x[keep], np.array(groups)[keep]) for pp in P],
                                       two_sided=True)
    # (b2) autocorrelation, (b3) runs along book order; null: pages within quire + within-page order
    perms = [N.book_order_perm(rows, rng) for _ in range(n_perm)]
    out["b_autocorr"] = T.summarize(N.acf_q(comp), [N.acf_q(comp[p]) for p in perms])
    out["b_runs"] = T.summarize(N.runs_stat(comp), [N.runs_stat(comp[p]) for p in perms])
    # (c1) one-slot steps within page, (c2) across pages
    pw = N.consecutive_pairs(rows, True)
    s, md = N.one_slot_share(X, pw)
    Pw = T.perm_within(n_perm, np.array(groups), rng)
    out["c_within_page"] = dict(**T.summarize(s, [N.one_slot_share(X[pp], pw)[0] for pp in Pw]), mean_distance=md)
    pa = N.consecutive_pairs(rows, False)
    s2, md2 = N.one_slot_share(X, pa)
    out["c_across_pages"] = dict(**T.summarize(s2, [N.one_slot_share(X[p], pa)[0] for p in perms]), mean_distance=md2)
    return out


def cistercian_slots(n, rng, noise=0.15, misnum=0.05, start=1):
    nums, k = [], start
    for _ in range(n):
        u = rng.random()
        if u < misnum / 2:
            k += 1          # skipped
        elif u < misnum:
            k -= 1          # repeated
        nums.append(k)
        k += 1
    X = np.array([[(v // 1000) % 10, (v // 100) % 10, (v // 10) % 10, v % 10] for v in nums])
    flip = rng.random(X.shape) < noise
    X[flip] = rng.integers(0, 10, flip.sum())
    return X, np.array(nums)


def random_slots(Xv, rng):
    return np.column_stack([rng.choice(Xv[:, j], size=len(Xv)) for j in range(Xv.shape[1])])


def step5(rows):
    X = N.slot_matrix(rows)
    comp = np.array([N.complexity(r["lab"]) for r in rows], float)
    forms = [r["form"] for r in rows]
    rng = np.random.default_rng(C.seed_of("step5"))
    real = step5_stats(X, comp, rows, rng, NP, forms)
    fam = ["a_slot_mi", "b_within_page", "b_autocorr", "b_runs", "c_within_page", "c_across_pages"]
    rej, adj = C.holm([real[k]["p"] for k in fam])
    for k, a, r_ in zip(fam, adj, rej):
        real[k]["p_holm"] = a; real[k]["holm_sig"] = bool(r_)
    # controls
    ctl = {"cistercian": collections.Counter(), "cistercian_first_prereg": collections.Counter(),
           "random": collections.Counter()}
    for s in range(NS):
        r1 = np.random.default_rng(C.seed_of("cist", s))
        Xraw, _ = cistercian_slots(len(rows), r1, noise=0.0)
        # PREREG93f deviation 1: digits made reachable under M1, noise inside the reachable set
        Xc = N.to_reachable(Xraw, "M1", r1, 0.15)
        cc = (Xc != 0).sum(1).astype(float)
        st = step5_stats(Xc, cc, rows, r1, SP, ["x"] * len(rows), SP_MI)
        for k in fam:
            ctl["cistercian"][k] += T.pz(st[k], k in TWO) < 0.05
        Xo, _ = cistercian_slots(len(rows), r1)
        st = step5_stats(Xo, (Xo != 0).sum(1).astype(float), rows, r1, SP, ["x"] * len(rows), SP_MI)
        for k in fam:
            ctl["cistercian_first_prereg"][k] += T.pz(st[k], k in TWO) < 0.05
        r2 = np.random.default_rng(C.seed_of("rand", s))
        Xr = random_slots(X, r2)
        cr = np.array([sum(1 for j in range(Xr.shape[1]) if Xr[i, j] != 0) for i in range(len(Xr))], float)
        st = step5_stats(Xr, cr, rows, r2, SP, ["x"] * len(rows), SP_MI)
        for k in fam:
            ctl["random"][k] += T.pz(st[k], k in TWO) < 0.05
        if s % 20 == 0:
            print("step5 sims", s, flush=True)
    rates = {g: {k: v / NS for k, v in c_.items()} for g, c_ in ctl.items()}
    for k in fam:
        for g in rates:
            rates[g].setdefault(k, 0.0)
    method_ok = (rates["cistercian"]["c_within_page"] >= 0.8 and rates["cistercian"]["c_across_pages"] >= 0.8
                 and rates["cistercian"]["a_slot_mi"] <= 0.2
                 and all(rates["random"][k] <= 0.05 for k in fam if k.startswith(("b_", "c_"))))
    seq = any(real[k]["holm_sig"] for k in fam if k != "a_slot_mi")
    near_indep = real["a_slot_mi"]["p"] >= 0.05
    verdict = ("not interpretable (controls not separated)" if not method_ok else
               "counting-like" if (near_indep and seq) else "no counting structure detected")
    return dict(n=len(rows), slots=N.SLOTS, complexity_mean=float(comp.mean()),
                complexity_counts=collections.Counter(map(int, comp)), tests=real, control_rates=rates,
                method_ok=method_ok, verdict=verdict)


# ------------------------------------------------------------------ 93b
def cist_tests(vals, rows, rng, n_perm, mp="M1"):
    vals = np.asarray(vals, float)
    out = {}
    out["a_band"] = float(((vals >= 1300) & (vals <= 1500)).mean())
    order = np.arange(len(rows), dtype=float)
    secrank = np.zeros(len(rows))
    seen = collections.Counter()
    for i, r in enumerate(rows):
        secrank[i] = seen[r["section"]]; seen[r["section"]] += 1
    perms = [N.book_order_perm(rows, rng) for _ in range(n_perm)]
    rb = spearmanr(vals, order)[0]
    out["b_book"] = T.summarize(float(np.nan_to_num(rb)), [float(np.nan_to_num(spearmanr(vals[p], order)[0])) for p in perms],
                                two_sided=True)
    rs = T.corr_within(vals, secrank, [r["section"] for r in rows])
    out["b_section"] = T.summarize(rs, [T.corr_within(vals[p], secrank, [r["section"] for r in rows]) for p in perms],
                                   two_sided=True)
    pw = N.consecutive_pairs(rows, True)
    Pw = T.perm_within(n_perm, [r["page"] for r in rows], rng)
    # PREREG93f: adjacency in the sorted list of reachable values (the codebook's own 'next number')
    rv = {v: i for i, v in enumerate(N.reachable_values(mp))}
    rk = np.array([rv.get(int(v), -10) for v in vals], float)
    st = lambda r_: float(np.mean([abs(r_[a] - r_[b]) == 1 for a, b in pw])) if pw else float("nan")
    out["c_step1"] = T.summarize(st(rk), [st(rk[pp]) for pp in Pw])
    st0 = lambda v: float(np.mean([abs(v[a] - v[b]) == 1 for a, b in pw])) if pw else float("nan")
    out["c_step1_first_prereg"] = T.summarize(st0(vals), [st0(vals[pp]) for pp in Pw])
    return out


def cist93b(rows):
    res = dict(reachable={m: N.reachable(m) for m in N.M})
    D = {m: np.array([N.digits(r["lab"], m) for r in rows]) for m in N.M}
    for m in N.M:
        vals = D[m] @ np.array([1000, 100, 10, 1])
        rng = np.random.default_rng(C.seed_of("93b", m))
        t = cist_tests(vals, rows, rng, NP, m)
        # (a) vs shuffled-part openers: each quadrant permuted independently
        nb = []
        for _ in range(NP):
            Y = np.column_stack([rng.permutation(D[m][:, j]) for j in range(4)])
            v = Y @ np.array([1000, 100, 10, 1])
            nb.append(float(((v >= 1300) & (v <= 1500)).mean()))
        t["a_band"] = T.summarize(t["a_band"], nb)
        # vs random decorative book
        rb = []
        for s in range(NS):
            r2 = np.random.default_rng(C.seed_of("93b_rand", m, s))
            Y = np.column_stack([r2.choice(D[m][:, j], size=len(rows)) for j in range(4)])
            v = Y @ np.array([1000, 100, 10, 1])
            rb.append(float(((v >= 1300) & (v <= 1500)).mean()))
        t["a_band"]["random_book_share_ge_obs"] = float(np.mean(np.array(rb) >= t["a_band"]["obs"]))
        vc = collections.Counter(map(int, vals))
        t["readings_top"] = vc.most_common(15)
        t["n_distinct"] = len(vc)
        res[m] = t
    for m in N.M:
        res[m]["a_band"]["untestable_by_construction"] = True       # PREREG93f deviation 1
    fam = ["b_book", "b_section", "c_step1"]
    rej, adj = C.holm([res["M1"][k]["p"] for k in fam])
    for k, a, r_ in zip(fam, adj, rej):
        res["M1"][k]["p_holm"] = a; res["M1"][k]["holm_sig"] = bool(r_)
    # positive controls. PREREG93f: readings drawn from the reachable set, increasing through the book, noise
    # inside the reachable set; the first-preregistered version (years 1300-1500 in free digit space) also run
    det = collections.Counter(); det0 = collections.Counter(); rdet = collections.Counter()
    reach = np.array(N.reachable_values("M1"))
    for s in range(NS):
        r1 = np.random.default_rng(C.seed_of("93b_pc", s))
        v = np.sort(r1.choice(reach, size=len(rows)))
        Xd = np.array([[(x // 1000) % 10, (x // 100) % 10, (x // 10) % 10, x % 10] for x in v])
        Xd = N.to_reachable(Xd, "M1", r1, 0.15)
        t = cist_tests(Xd @ np.array([1000, 100, 10, 1]), rows, r1, SP, "M1")
        for k in fam:
            det[k] += T.pz(t[k], k != "c_step1") < 0.05 / len(fam)
        years = np.sort(r1.integers(1300, 1501, len(rows)))
        Xo = np.array([[(x // 1000) % 10, (x // 100) % 10, (x // 10) % 10, x % 10] for x in years])
        flip = r1.random(Xo.shape) < 0.15
        Xo[flip] = r1.integers(0, 10, flip.sum())
        t0 = cist_tests(Xo @ np.array([1000, 100, 10, 1]), rows, r1, SP, "M1")
        det0["b_book"] += T.pz(t0["b_book"], True) < 0.05 / 4
        det0["a_band_nonzero"] += t0["a_band"] > 0
        r2 = np.random.default_rng(C.seed_of("93b_rpc", s))
        Y = np.column_stack([r2.choice(D["M1"][:, j], size=len(rows)) for j in range(4)])
        t2 = cist_tests(Y @ np.array([1000, 100, 10, 1]), rows, r2, SP, "M1")
        for k in fam:
            rdet[k] += T.pz(t2[k], k != "c_step1") < 0.05
    res["positive_control"] = dict(detected={k: v / NS for k, v in det.items()},
                                   random_flagged={k: v / NS for k, v in rdet.items()},
                                   first_prereg_control={k: v / NS for k, v in det0.items()},
                                   note="reachable readings increasing through the book, noise 0.15 inside the "
                                        "reachable set (PREREG93f); first_prereg_control = years 1300-1500 in free "
                                        "digit space, which the codebook cannot write")
    res["family"] = fam
    powered = all(res["positive_control"]["detected"].get(k, 0) >= 0.8 for k in ("b_book",))
    sig = any(res["M1"][k]["holm_sig"] for k in fam)
    res["verdict"] = ("numeral-like (under the three fixed mappings and this codebook)" if sig else
                      "no numeral structure detected under the three fixed mappings and this codebook")
    res["powered_b_book"] = powered
    comp = [r for r in rows if r["lab"].get("F") == "composite"]
    res["composite_readings"] = [dict(par=r["par"], **{m: N.reading(r["lab"], m) for m in N.M}) for r in comp]
    res["reachable_values_count"] = {m: len(N.reachable_values(m)) for m in N.M}
    res["owner_1399_writable"] = {m: 1399 in set(N.reachable_values(m)) for m in N.M}
    return res


def main():
    cat = C.load("catalogue.json")["rows"]
    rows = sorted(T.analysis_rows(cat), key=lambda r: r["order"])
    allrows = sorted(T.analysis_rows(cat, require_gallows=False), key=lambda r: r["order"])
    C.dump(C.RES / "composite.json", step4(rows))
    print("step4 done", flush=True)
    C.dump(C.RES / "cistercian.json", cist93b(rows))
    print("93b done", flush=True)
    C.dump(C.RES / "counting.json", step5(rows))
    print("step5 done", flush=True)


if __name__ == "__main__":
    main()
