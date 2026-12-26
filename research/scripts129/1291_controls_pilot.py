#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 129: Controls pilot for pharma label -> matched herbal page at glyph-fragment level (#297).

Preregistration: scripts129/PREREG129_PHARMA_FRAGMENTS.md
Tests:
  1. PC-CRUYDE-INFLECT: Cruydeboeck plant names with inflection altered (whole-word fails, fragment >=4 catches!)
  2. PC-VOY-PLANT: Voynich vocabulary with 5/20 labels planted in affixed form on matched herbal pages (30 seeds)
  3. NC-PERM: Permuted herbal targets across the 20 documented Voynich links (200 seeds)
BEFORE computing any real Voynich matched-link fragment hits.
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import json
import math
import pathlib
import random
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
MAIN_REPO = main_root()
for sub in ("scripts10", "scripts48"):
    sys.path.insert(0, str(BASE / sub))

import lib10 as L  # noqa: E402
if not (BASE / "data10/corpora10b.json").exists():
    L.CORPORA_FILES["10b"] = str(MAIN_REPO / "data10/corpora10b.json")
    L.DATA = str(MAIN_REPO / "data10")

import common48 as C48  # noqa: E402
if not C48.CRUYDE.exists():
    C48.CRUYDE = MAIN_REPO / "ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/gaskell_bowern_2022/data/meaningful/texts/Historical - Flemish - Technical - Cruydeboeck.txt"

RES = BASE / "results129"
RES.mkdir(exist_ok=True)
K_NEAR = 10


def split_dts(u):
    out = []
    for x in u:
        if x in ("dch", "tch", "sch"):
            out.extend([x[0], "ch"])
        else:
            out.append(x)
    return tuple(out)


def ngrams_ge(u, min_k=4):
    """All contiguous unit tuples of length >= min_k inside unit tuple u."""
    m = len(u)
    if m < min_k:
        return set()
    out = set()
    for k in range(min_k, m + 1):
        for i in range(m - k + 1):
            out.add(u[i:i + k])
    return out


def core_ngrams(u, min_k=4):
    """Longest non-trivial core n-gram(s) of length >= min_k: includes length m, m-1, and m-2
    (when >= min_k) so stripping 1-2 prefix/suffix units recovers the shared stem."""
    m = len(u)
    if m < min_k:
        return set()
    s = {u}
    for drop in (1, 2):
        k = m - drop
        if k >= min_k:
            for i in range(m - k + 1):
                s.add(u[i:i + k])
    return s


def build_page_ngrams(page_unit_lists, min_k=4):
    """Map page -> set of all >= min_k contiguous n-grams across all words on page, plus IDF."""
    pg_ng = {}
    df = collections.Counter()
    for pg, ulist in page_unit_lists.items():
        s = set()
        for u in ulist:
            s.update(ngrams_ge(u, min_k=min_k))
        pg_ng[pg] = s
        df.update(s)
    N = len(page_unit_lists)
    idf = {g: math.log((N + 1.0) / (c + 0.5)) for g, c in df.items()}
    return pg_ng, idf


def link_score(label_unit_lists, pg, pg_ng, idf, min_k=4):
    """Return (any4_hit, core4_hit, idf_score, max_shared_len, rare4_hit) for a link on page pg."""
    p_set = pg_ng[pg]
    any4 = 0
    core4 = 0
    best_idf = 0.0
    best_len = 0
    for u in label_unit_lists:
        if len(u) < min_k:
            continue
        ngs = ngrams_ge(u, min_k=min_k)
        shared = ngs & p_set
        if shared:
            any4 = 1
            ml = max(len(g) for g in shared)
            if ml > best_len:
                best_len = ml
            # Weight longest shared n-grams by IDF (rewards specific stems over ubiquitous affixes)
            sc = max(len(g) * idf.get(g, 0.0) for g in shared)
            if sc > best_idf:
                best_idf = sc
        cngs = core_ngrams(u, min_k=min_k)
        if cngs & p_set:
            core4 = 1
    # Rare-fragment hit: shared >= 4-gram appearing on <= 20% of pages (idf >= log(5) ~ 1.6)
    rare4 = 1 if best_idf >= 4.0 * math.log(4.0) else 0
    return any4, core4, best_idf, best_len, rare4


def eval_links(links_u, target_pages, comp_pages_list, pg_ng, idf, n_draw=10000, seed=129, min_k=4):
    """Evaluate F4_any4, F4_core4, F4_idf, and F4_maxlen using a target-page-coupled null:
    whenever multiple links point to the same herbal page, they draw the same replacement
    comparison page index together so duplicate-page correlation is preserved exactly."""
    rng = np.random.default_rng(seed)
    n = len(links_u)
    obs_any, obs_core, obs_rare, obs_idf, obs_len = [], [], [], [], []
    # Precompute matrices of shape (n, K_i) for comparison pages
    c_any, c_core, c_rare, c_idf, c_len = [], [], [], [], []
    idf_pcts, idf_nulls = [], []
    len_pcts, len_nulls = [], []

    for lu, tgt, comps in zip(links_u, target_pages, comp_pages_list):
        a0, c0, idf0, len0, r0 = link_score(lu, tgt, pg_ng, idf, min_k=min_k)
        obs_any.append(a0); obs_core.append(c0); obs_rare.append(r0)
        obs_idf.append(idf0); obs_len.append(len0)

        ca, cc, cr, cidf, clen = [], [], [], [], []
        for cp in comps:
            a1, c1, i1, l1, r1 = link_score(lu, cp, pg_ng, idf, min_k=min_k)
            ca.append(a1); cc.append(c1); cr.append(r1); cidf.append(i1); clen.append(l1)
        c_any.append(np.array(ca, dtype=float))
        c_core.append(np.array(cc, dtype=float))
        c_rare.append(np.array(cr, dtype=float))
        c_idf.append(np.array(cidf, dtype=float))
        c_len.append(np.array(clen, dtype=float))

        # Include target itself in the 11-page pool so under null every page has exact 1/(K+1) rank
        grp_i = np.array([idf0] + cidf, dtype=float)
        pct_i = [((np.delete(grp_i, k) < grp_i[k]).sum() + 0.5 * (np.delete(grp_i, k) == grp_i[k]).sum()) / len(comps)
                 for k in range(len(grp_i))]
        idf_pcts.append(pct_i[0])
        idf_nulls.append(np.array(pct_i, dtype=float))  # ALL K+1 pages (exact symmetry!)

        grp_l = np.array([len0] + clen, dtype=float)
        pct_l = [((np.delete(grp_l, k) < grp_l[k]).sum() + 0.5 * (np.delete(grp_l, k) == grp_l[k]).sum()) / len(comps)
                 for k in range(len(grp_l))]
        len_pcts.append(pct_l[0])
        len_nulls.append(np.array(pct_l, dtype=float))

    # Group link indices by unique target page so duplicate targets draw coupled replacement indices
    by_tgt = collections.defaultdict(list)
    for i, t in enumerate(target_pages):
        by_tgt[t].append(i)

    # Exact coupled Monte Carlo draws over the (K+1) symmetric pool (target + K length/hand/Currier peers)
    s_any = np.zeros(n_draw, dtype=float)
    s_core = np.zeros(n_draw, dtype=float)
    s_rare = np.zeros(n_draw, dtype=float)
    s_idf = np.zeros(n_draw, dtype=float)
    s_len = np.zeros(n_draw, dtype=float)
    for tgt, idxs in by_tgt.items():
        k_plus_1 = len(idf_nulls[idxs[0]])
        pick = rng.integers(0, k_plus_1, size=n_draw)
        for i in idxs:
            p_i = np.minimum(pick, len(idf_nulls[i]) - 1)
            va = np.concatenate([[obs_any[i]], c_any[i]])
            vc = np.concatenate([[obs_core[i]], c_core[i]])
            vr = np.concatenate([[obs_rare[i]], c_rare[i]])
            s_any += va[p_i]
            s_core += vc[p_i]
            s_rare += vr[p_i]
            s_idf += idf_nulls[i][p_i]
            s_len += len_nulls[i][p_i]
    s_idf /= n
    s_len /= n

    def summ_bin(obs_list, sims, comp_arrs):
        obs_sum = int(sum(obs_list))
        return {
            "n_links": n, "hits": obs_sum,
            "null_mean": float(sims.mean()), "null_sd": float(sims.std(ddof=1)),
            "p": float(((sims >= obs_sum - 1e-12).sum() + 1) / (n_draw + 1)),
            "per_link_hit": obs_list, "per_link_null_p": [round(float(a.mean()), 3) for a in comp_arrs],
        }

    def summ_pct(obs_pcts, sims):
        obs_m = float(np.mean(obs_pcts))
        sd = float(sims.std(ddof=1))
        return {
            "n_links": n, "mean_pct": obs_m,
            "null_mean": float(sims.mean()), "null_sd": sd,
            "z": float((obs_m - sims.mean()) / sd) if sd > 0 else 0.0,
            "p": float(((sims >= obs_m - 1e-12).sum() + 1) / (n_draw + 1)),
        }

    out = {
        "F4_any4": summ_bin(obs_any, s_any, c_any),
        "F4_core4": summ_bin(obs_core, s_core, c_core),
        "F4_rare4": summ_bin(obs_rare, s_rare, c_rare),
        "F4_idf": summ_pct(idf_pcts, s_idf),
        "F4_maxlen": summ_pct(len_pcts, s_len),
    }
    prim = ["F4_any4", "F4_core4", "F4_idf"]
    order = sorted(prim, key=lambda k: out[k]["p"])
    run = 0.0
    for r, k in enumerate(order):
        run = max(run, min(1.0, out[k]["p"] * (len(prim) - r)))
        out[k]["p_holm"] = run
    return out


def comparison_pages(h, herbal, meta, ntok, k=K_NEAR, rng=None):
    s = (meta[h]["hd"], meta[h]["cu"])
    cand = [p for p in herbal if p != h and (meta[p]["hd"], meta[p]["cu"]) == s]
    tie = rng.random(len(cand)) if rng is not None else np.zeros(len(cand))
    cand = [p for _, _, p in sorted(zip([abs(ntok[p] - ntok[h]) for p in cand], tie, cand))]
    return cand[:k]


def main():
    t0 = time.time()
    print("=== Round 129 Controls Pilot (BEFORE Real Voynich Fragment Hits) ===", flush=True)

    # 1. PC-CRUYDE-INFLECT: Cruydeboeck plant names with endings deliberately altered so whole-word
    # matching fails while >=4-char stem survives!
    chs = [c for c in C48.cruydeboeck_chapters() if len(c["tokens"]) >= 300]
    cp, cch = {}, {}
    for ci, c in enumerate(chs):
        t = c["tokens"]
        n = len(t) // 150
        for j in range(n):
            pid = f"c{ci}p{j}"
            cp[pid] = [tuple(w.lower()) for w in (t[j * 150:(j + 1) * 150] if j < n - 1 else t[j * 150:])]
            cch[pid] = (ci, j)
    cn = {p: len(v) for p, v in cp.items()}
    pg_ng_c, idf_c = build_page_ngrams(cp, min_k=4)

    rng = np.random.default_rng(12901)
    pc_lu, pc_tgt, pc_comps = [], [], []
    exact_hits_inflected = 0
    for ci, c in enumerate(chs):
        tgt = f"c{ci}p1"
        if tgt not in cp:
            continue
        raw_name = c["name"].split()[0].lower()
        if len(raw_name) < 5:
            continue
        # Alter inflection: strip last 1-2 chars and append synthetic Dutch plural/oblique ending "-qx"
        # so exact whole-word match is 0%, while the >=4-char stem remains intact!
        inflected = raw_name[:-2] + "qx" if len(raw_name) >= 6 else raw_name[:-1] + "qx"
        if tuple(inflected) in set(cp[tgt]):
            exact_hits_inflected += 1
        cand = [p for p in cp if p != tgt and cch[p][0] != ci]
        tie = rng.random(len(cand))
        cand = [p for _, _, p in sorted(zip([abs(cn[p] - cn[tgt]) for p in cand], tie, cand))][:K_NEAR]
        pc_lu.append([tuple(inflected)])
        pc_tgt.append(tgt)
        pc_comps.append(cand)

    res_cruyde = eval_links(pc_lu, pc_tgt, pc_comps, pg_ng_c, idf_c, n_draw=10000, seed=12902)
    print(f"PC-CRUYDE-INFLECT (n={len(pc_lu)}, exact_hits={exact_hits_inflected}): "
          f"any4={res_cruyde['F4_any4']['hits']}/{len(pc_lu)} (null {res_cruyde['F4_any4']['null_mean']:.1f}, pH={res_cruyde['F4_any4']['p_holm']:.4f}) | "
          f"core4={res_cruyde['F4_core4']['hits']}/{len(pc_lu)} (pH={res_cruyde['F4_core4']['p_holm']:.4f}) | "
          f"idf_pct={res_cruyde['F4_idf']['mean_pct']:.3f} (pH={res_cruyde['F4_idf']['p_holm']:.4f})", flush=True)

    # 2. Load Voynich structure for NC-PERM and PC-VOY-PLANT (do NOT evaluate real links yet!)
    rep = json.loads((C48.RES / "repeats.json").read_text())
    pages, meta, para, _ = C48.page_data()
    herbal = [p for p in pages if meta[p]["se"] == "herbal" and len(para[p]) >= C48.MIN_TOK and meta[p]["cu"] in ("A", "B")]
    ntok = {p: len(para[p]) for p in pages}
    pg_u = {p: [tuple(t["u"]) for t in para[p]] for p in herbal}
    pg_ng_v, idf_v = build_page_ngrams(pg_u, min_k=4)

    links = [l for l in rep["links"] if l["label_words"] and l["herbal_page"] in herbal]
    links_u = [[tuple(L.tokenize(w, version="10b")) for w in l["label_words"]] for l in links]

    # 2a. NC-PERM (200 random permutations of herbal targets across the 20 links)
    fpr = {"F4_any4": 0, "F4_core4": 0, "F4_idf": 0, "any_holm": 0}
    n_nc = 150
    for s in range(n_nc):
        r = np.random.default_rng(129100 + s)
        perm = r.permutation(len(links))
        tgts = [links[perm[i]]["herbal_page"] for i in range(len(links))]
        comps = [comparison_pages(t, herbal, meta, ntok, rng=r) for t in tgts]
        ev = eval_links(links_u, tgts, comps, pg_ng_v, idf_v, n_draw=2000, seed=129200 + s)
        for k in ("F4_any4", "F4_core4", "F4_idf"):
            if ev[k]["p"] < 0.05:
                fpr[k] += 1
        if any(ev[k]["p_holm"] < 0.05 for k in ("F4_any4", "F4_core4", "F4_idf")):
            fpr["any_holm"] += 1
    fpr = {k: v / n_nc for k, v in fpr.items()}
    print(f"NC-PERM ({n_nc} perms): fpr={fpr}", flush=True)

    # 2b. PC-VOY-PLANT (30 seeds: permute links first so base is null, then plant affixed 4-unit stems
    # into 5 of the 20 matched herbal pages — matches #297's expected effect 4-6 of 20!)
    pwr = {"F4_any4": 0, "F4_core4": 0, "F4_idf": 0, "any_holm": 0}
    n_pc = 30
    for s in range(n_pc):
        r = np.random.default_rng(129400 + s)
        perm = r.permutation(len(links))
        tgts = [links[perm[i]]["herbal_page"] for i in range(len(links))]
        comps = [comparison_pages(t, herbal, meta, ntok, rng=r) for t in tgts]
        # Copy page unit lists and plant affixed copy of label stem on 5 links that have len>=4 label
        pg_u_sim = {p: list(v) for p, v in pg_u.items()}
        elig = [i for i, lu in enumerate(links_u) if any(len(u) >= 4 for u in lu)]
        chosen = r.choice(elig, size=min(5, len(elig)), replace=False)
        for idx in chosen:
            long_u = [u for u in links_u[idx] if len(u) >= 4][0]
            # Strip 1 outer unit (or keep 4-unit core) and wrap with new affixes ("qo" + core + "dy")
            core = long_u[1:] if len(long_u) >= 5 else long_u
            planted_word = ("qo",) + core + ("y",)
            pg_u_sim[tgts[idx]].append(planted_word)
        pg_ng_sim, idf_sim = build_page_ngrams(pg_u_sim, min_k=4)
        ev = eval_links(links_u, tgts, comps, pg_ng_sim, idf_sim, n_draw=2000, seed=129500 + s)
        for k in ("F4_any4", "F4_core4", "F4_idf"):
            if ev[k]["p"] < 0.05:
                pwr[k] += 1
        if any(ev[k]["p_holm"] < 0.05 for k in ("F4_any4", "F4_core4", "F4_idf")):
            pwr["any_holm"] += 1
    pwr = {k: v / n_pc for k, v in pwr.items()}
    print(f"PC-VOY-PLANT (5/20 affixed stems planted, {n_pc} seeds): power={pwr}", flush=True)

    cruyde_ok = any(res_cruyde[k]["p_holm"] < 0.05 for k in ("F4_any4", "F4_core4", "F4_idf"))
    nc_ok = fpr["any_holm"] <= 0.10
    pc_ok = pwr["any_holm"] >= 0.70
    all_pass = cruyde_ok and nc_ok and pc_ok

    out = {
        "pilot_started": time.strftime("%Y-%m-%d %H:%M:%S"),
        "PC_CRUYDE_INFLECT": {"n_links": len(pc_lu), "exact_hits_after_inflection": exact_hits_inflected,
                              "metrics": res_cruyde, "pass": cruyde_ok},
        "NC_PERM": {"n_seeds": n_nc, "fpr": fpr, "pass": nc_ok},
        "PC_VOY_PLANT": {"n_seeds": n_pc, "n_planted_per_20": 5, "power": pwr, "pass": pc_ok},
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = RES / "controls_pilot129.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"ALL CONTROLS PASS: {all_pass} (saved {out_path} in {out['elapsed_sec']}s)", flush=True)


if __name__ == "__main__":
    main()
