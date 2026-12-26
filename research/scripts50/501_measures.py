#!/usr/bin/env python3
"""Round 50: all five measures (M1-M5 plus secondaries) on every corpus, 200-seed nulls.
Writes results50/measures50.json and results50/corpora50.json."""
import sys, json, time, random, multiprocessing as mp
import numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import common50 as C  # noqa: E402

CORPORA = C.build_all()


def para_rhyme(v, toks, rng_seed=None):
    """Voynich only: last words of consecutive paragraphs on a page, final-2-unit match."""
    lastline = {}
    for li in range(v.nlines):
        lastline[(v.lpage[li], v.lpar[li])] = li
    by_page = {}
    for (pg, par), li in sorted(lastline.items(), key=lambda kv: kv[1]):
        by_page.setdefault(pg, []).append(li)

    def stat(order_pages):
        hit = tot = 0
        for lis in order_pages.values():
            for a, b in zip(lis, lis[1:]):
                ea, eb = v.end2[v.le[a] - 1], v.end2[v.le[b] - 1]
                if ea < 0 or eb < 0:
                    continue
                tot += 1
                hit += (ea == eb) and v.wid[v.le[a] - 1] != v.wid[v.le[b] - 1]
        return hit / max(tot, 1), tot
    real, tot = stat(by_page)
    vals = []
    for s in range(C.N_NULL):
        rng = random.Random(C.SEED0 + s)
        # null: last lines of paragraphs replaced by a random permutation of all page lines' last words
        perm_pages = {}
        for pg, lis in by_page.items():
            pool = list(np.flatnonzero(v.lpage == pg))
            rng.shuffle(pool)
            perm_pages[pg] = pool[:len(lis)]
        vals.append(stat(perm_pages)[0])
    out = C.summ(real, vals)
    out["pairs"] = tot
    return out


def run(name):
    t0 = time.time()
    toks = CORPORA[name]
    v = C.View(toks, name)
    A0 = C.tok_arrays(v)
    R = {"name": name, "tokens": v.n, "lines": v.nlines, "pages": len(v.page_groups),
         "vowels": v.vowels, "mean_syl_per_line": float(C.line_sums(v, v.syl).mean()),
         "mean_words_per_line": float((v.le - v.ls).mean())}
    rng = np.random.default_rng
    # ---- line-order nulls: M1, AABBA, autocorr, M5
    firsts = np.array([toks[s]["u"][0] if toks[s]["u"] else "" for s in v.ls])
    m1r, m1e1r = C.m1_rhyme(v), C.m1_rhyme(v, which="end1")
    aab_r, ac_r, m5r = C.m1_aabba(v), C.m2_autocorr(v), C.m5_alternation(v)
    fu_r = C.m5_first_unit(v, firsts)
    mc_r, mcn = C.m1_contrast(v), []
    m1n, m1e1n, aabn, acn, m5n, fun = [], [], [], [], [], []
    for s in range(C.N_NULL):
        lperm = v.line_perm(rng(C.SEED0 + s))
        m1n.append(C.m1_rhyme(v, lperm))
        m1e1n.append(C.m1_rhyme(v, lperm, which="end1"))
        aabn.append(C.m1_aabba(v, lperm))
        acn.append(C.m2_autocorr(v, lperm))
        m5n.append(C.m5_alternation(v, lperm))
        fun.append(C.m5_first_unit(v, firsts, lperm))
        mcn.append(C.m1_contrast(v, lperm))
    R["M1"] = {g: C.summ(m1r[g], [x[g] for x in m1n]) for g in m1r}
    ps = C.holm([R["M1"][g]["p"] for g in m1r])
    for g, p in zip(m1r, ps):
        R["M1"][g]["p_holm3"] = p
    # amendment A1: final-vs-penultimate contrast Q_g = excess(final) - excess(penult)
    R["M1_contrast"] = {}
    for g in C.GAPS:
        f, p_ = f"f{g}", f"p{g}"
        nf, np_ = np.array([x[f] for x in mcn]), np.array([x[p_] for x in mcn])
        q = (mc_r[f] - nf.mean()) - (mc_r[p_] - np_.mean())
        qn = (nf - nf.mean()) - (np_ - np_.mean())
        d = C.summ(q, qn)
        d.update({"final": mc_r[f], "final_null": float(nf.mean()), "penult": mc_r[p_],
                  "penult_null": float(np_.mean()),
                  "final_ratio": mc_r[f] / nf.mean() if nf.mean() > 0 else None})
        R["M1_contrast"][f"g{g}"] = d
    ph = C.holm([R["M1_contrast"][f"g{g}"]["p"] for g in C.GAPS])
    for g, p_ in zip(C.GAPS, ph):
        R["M1_contrast"][f"g{g}"]["p_holm3"] = p_
    R["M1_end1"] = {g: C.summ(m1e1r[g], [x[g] for x in m1e1n]) for g in m1e1r}
    R["M1_aabba"] = C.summ(aab_r, aabn)
    R["M2_autocorr"] = {k: C.summ(ac_r[k], [x[k] for x in acn]) for k in ac_r}
    R["M5"] = C.summ(m5r["A"], [x["A"] for x in m5n])
    R["M5"]["J1"], R["M5"]["J2"] = m5r["J1"], m5r["J2"]
    R["M5"]["J2_over_J1"] = m5r["J2"] / m5r["J1"] if m5r["J1"] > 0 else None
    R["M5_first_unit"] = C.summ(fu_r, fun)
    # ---- within-page word nulls: M2, M3a, M3b
    cvs_r, cvg_r = C.m2_cv(v, A0)
    m3a_r, gaps_r = C.m3a_anchored(v, A0)
    m3b_r = C.m3b_stream(v, A0)
    cvs_n, cvg_n, m3a_n, m3b_n = [], [], [], []
    for s in range(C.N_NULL):
        A = C.tok_arrays(v, v.word_perm(rng(C.SEED0 + s), "page"))
        a, b = C.m2_cv(v, A)
        cvs_n.append(a); cvg_n.append(b)
        m3a_n.append(C.m3a_anchored(v, A)[0])
        m3b_n.append(C.m3b_stream(v, A))
    cvs_n, cvg_n = np.array(cvs_n), np.array(cvg_n)
    ms, mg = cvs_n.mean(), cvg_n.mean()
    r_s, r_g = cvs_r / ms, cvg_r / mg
    D_n = cvg_n / mg - cvs_n / ms
    R["M2"] = {"CV_s": cvs_r, "CV_g": cvg_r, "CV_s_null": float(ms), "CV_g_null": float(mg),
               "r_s": float(r_s), "r_g": float(r_g),
               "D": C.summ(r_g - r_s, D_n),
               "r_s_test": C.summ(cvs_r, cvs_n, upper=False),
               "r_g_test": C.summ(cvg_r, cvg_n, upper=False)}
    R["M3a"] = C.summ(m3a_r, m3a_n)
    mode_g = max(gaps_r, key=gaps_r.get) if m3a_r else None
    R["M3a"]["gaps"] = dict(gaps_r)
    R["M3a"]["eligible_pairs"] = v._m3a_elig
    R["M3a"]["density"] = m3a_r / max(v._m3a_elig, 1)
    lam = float(np.mean(m3a_n))
    R["M3a"]["p_poisson"] = C.poisson_sf(m3a_r, lam)
    R["M3a"]["modal_gap"] = mode_g
    R["M3a"]["modal_gap_share"] = gaps_r[mode_g] / m3a_r if m3a_r else None
    R["M3b"] = C.summ(m3b_r, m3b_n)
    # ---- within-line word nulls: M4
    keys = {"E_final_run3": ("run3", "final"), "E_initial_run3": ("run3", "initial"),
            "E_final_run2": ("run2", "final")}
    m4r = {k: C.m4_place(v, A0, *a) for k, a in keys.items()}
    m4r["double_final"] = C.m4_double_final(v, A0)
    m4n = {k: [] for k in m4r}
    for s in range(C.N_NULL):
        A = C.tok_arrays(v, v.word_perm(rng(C.SEED0 + s), "line"))
        for k, a in keys.items():
            m4n[k].append(C.m4_place(v, A, *a))
        m4n["double_final"].append(C.m4_double_final(v, A))
    R["M4"] = {k: C.summ(m4r[k], m4n[k]) for k in m4r}
    R["M4"]["n_run3"] = int(v.run3.sum())
    R["M4"]["n_run2"] = int(v.run2.sum())
    # run-word rate vs glyph-within-word shuffle (descriptive)
    rate_n = []
    for s in range(30):
        rr = random.Random(C.SEED0 + s)
        c = 0
        for t in toks:
            u = list(t["u"]); rr.shuffle(u)
            c += C.max_run(u) >= 3
        rate_n.append(c / len(toks))
    R["M4"]["run3_rate_vs_glyphshuffle"] = C.summ(float(v.run3.mean()), rate_n)
    if name in ("voynich", "voy_shuf"):
        R["M1_paragraph_final"] = para_rhyme(v, toks)
    R["seconds"] = round(time.time() - t0, 1)
    print(f"{name}: {R['seconds']}s", flush=True)
    return name, R


if __name__ == "__main__":
    names = sys.argv[1:] or C.ALL
    with mp.get_context("fork").Pool(C.WORKERS) as pool:
        out = dict(pool.map(run, names))
    path = C.RES / ("measures50.json" if not sys.argv[1:] else "measures50_" + "_".join(sys.argv[1:])[:60] + ".json")
    json.dump(out, open(path, "w"), indent=1)
    print("wrote", path)
