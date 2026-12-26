#!/usr/bin/env python3
"""Round 48 Parts 2-3: page text similarity and the partial Mantel test against picture similarity,
with positive controls (PC-sim on the Voynich skeleton, PC-herbal on the Cruydeboeck) and negative
controls (NC-shuffle within hand x Currier, NC-lang: Bede, Dante, Timm-style on the page skeleton).
Writes results48/mantel.json."""
import collections
import json
import math
import sys
import pathlib
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common48 as C  # noqa: E402

N_PERM = 10000
SEED = 4802


def setup():
    pages_all, meta, para, _ = C.page_data()
    z = np.load(C.RES / "picture_dist.npz")
    pic_pages = list(z["pages"])
    keep = [p for p in pic_pages if len(para[p]) >= C.MIN_TOK and meta[p]["cu"] in ("A", "B") and meta[p]["hd"]]
    ix = [pic_pages.index(p) for p in keep]
    pic = {k: -z[k][np.ix_(ix, ix)] for k in ("D", "colour", "shape", "texture")}   # similarity = -distance
    strata = [(meta[p]["hd"], meta[p]["cu"]) for p in keep]
    ntok = np.array([len(para[p]) for p in keep], float)
    Q = [meta[p]["Q"] for p in keep]
    B = [(meta[p]["Q"], meta[p]["B"]) for p in keep]
    F = [C.folio_no(p) for p in keep]
    order = np.array([meta[p]["order"] for p in keep], float)
    return keep, meta, para, pic, strata, ntok, Q, B, F, order


def make_cov(ntok, Q, B, F, order):
    lt = np.log(ntok)

    def cov(I, J):
        return np.column_stack([
            np.array([Q[i] == Q[j] for i, j in zip(I, J)], float),
            np.array([B[i] == B[j] for i, j in zip(I, J)], float),
            np.array([F[i] == F[j] for i, j in zip(I, J)], float),
            np.abs(lt[I] - lt[J]), 0.5 * (lt[I] + lt[J]),
            np.log1p(np.abs(order[I] - order[J]))])
    return cov


def chunks_from(tokens, ntok, seed):
    """contiguous chunks of a control token list with the given page sizes (start at a seeded offset, wrap)."""
    rng = np.random.default_rng(seed)
    n = len(tokens)
    pos = int(rng.integers(n))
    out = []
    for k in ntok.astype(int):
        out.append([tokens[(pos + i) % n] for i in range(k)])
        pos = (pos + k) % n
    return out


def run_pc_sim(args):
    rho, rep, docs_base, clusters, plant_words, Pm, strata, cov_seed, cv = args
    rng = np.random.default_rng(10000 + rep + int(rho * 1000))
    docs = []
    for d, c in zip(docs_base, clusters):
        d = list(d)
        k = int(round(rho * len(d)))
        for pos in rng.choice(len(d), size=k, replace=False):
            d[pos] = plant_words[c][int(rng.integers(len(plant_words[c])))]
        docs.append(d)
    Tm = C.tfidf_cos(docs)
    return rho, rep, C.partial_mantel(Pm, Tm, strata, make_cov(*cv), n_perm=1000, seed=cov_seed)


def run_nc_shuffle(args):
    seed, word_docs, Pm, strata, (QG, BG, FG, OG) = args
    rng = np.random.default_rng(seed)
    groups = collections.defaultdict(list)
    for i, s in enumerate(strata):
        groups[s].append(i)
    perm = np.arange(len(strata))
    for g in groups.values():
        perm[g] = rng.permutation(g)
    docs = [word_docs[k] for k in perm]
    Tm = C.tfidf_cos(docs)
    # covariates follow the moved texts' lengths
    nt = np.array([len(d) for d in docs], float)
    cov = make_cov(nt, QG, BG, FG, OG)
    return seed, C.partial_mantel(Pm, Tm, strata, cov, n_perm=1000, seed=seed)


COV = None
QG = BG = FG = OG = None


def main():
    global COV, QG, BG, FG, OG
    keep, meta, para, pic, strata, ntok, Q, B, F, order = setup()
    QG, BG, FG, OG = Q, B, F, order
    COV = make_cov(ntok, Q, B, F, order)
    word_docs = [[t["w"] for t in para[p]] for p in keep]
    unit_docs = [[tuple(t["u"]) for t in para[p]] for p in keep]
    T = C.text_mats(word_docs, unit_docs)
    out = {"built_by": "scripts48/482_text_mantel.py", "n_pages": len(keep), "pages": keep,
           "strata": {f"{h}/{c}": int(sum(1 for s in strata if s == (h, c))) for h, c in sorted(set(strata))}}
    # ---------------- Voynich primary + secondaries
    prim = C.partial_mantel(pic["D"], T["T_w"], strata, COV, n_perm=N_PERM, seed=SEED)
    out["voynich_primary"] = prim
    sec = {}
    for tk in ("T_g", "T_j"):
        sec[f"D x {tk}"] = C.partial_mantel(pic["D"], T[tk], strata, COV, n_perm=N_PERM, seed=SEED + 1)
    for pk in ("colour", "shape", "texture"):
        sec[f"{pk} x T_w"] = C.partial_mantel(pic[pk], T["T_w"], strata, COV, n_perm=N_PERM, seed=SEED + 2)
    ph = C.holm(np.array([v["p_one_sided"] for v in sec.values()]))
    for (k, v), h in zip(sec.items(), ph):
        v["p_holm"] = float(h)
    out["voynich_secondary"] = sec
    # descriptive: raw within-stratum Spearman (no covariates) and per stratum
    nocov = lambda I, J: np.zeros((len(I), 0))
    out["voynich_no_covariates"] = C.partial_mantel(pic["D"], T["T_w"], strata, nocov, n_perm=2000, seed=SEED + 3)
    out["voynich_per_stratum"] = {}
    for s in sorted(set(strata)):
        idx = [i for i, x in enumerate(strata) if x == s]
        if len(idx) < 8:
            continue
        sub = lambda M: M[np.ix_(idx, idx)]
        cov_s = make_cov(ntok[idx], [Q[i] for i in idx], [B[i] for i in idx], [F[i] for i in idx], order[idx])
        out["voynich_per_stratum"][f"{s[0]}/{s[1]}"] = C.partial_mantel(sub(pic["D"]), sub(T["T_w"]), [s] * len(idx), cov_s, n_perm=2000, seed=SEED + 4)
    print("primary", prim)
    # ---------------- NC-shuffle (100 seeds x 1000 perms) + own-shuffle null
    with Pool(12) as pool:
        nc = pool.map(run_nc_shuffle, [(s, word_docs, pic["D"], strata, (Q, B, F, order)) for s in range(100)])
    rs = np.array([v["r"] for _, v in nc]); ps = np.array([v["p_one_sided"] for _, v in nc])
    out["NC_shuffle"] = {"n_seeds": 100, "reject_rate_p05": float((ps < 0.05).mean()), "r_mean": float(rs.mean()), "r_sd": float(rs.std())}
    r30 = rs[:30]
    out["own_shuffle_null_30"] = {"mean": float(r30.mean()), "sd": float(r30.std()),
                                  "z": float((prim["r"] - r30.mean()) / (r30.std() + 1e-12)),
                                  "ratio": float(prim["r"] / r30.mean()) if abs(r30.mean()) > 1e-9 else None}
    print("NC_shuffle", out["NC_shuffle"], out["own_shuffle_null_30"])
    # ---------------- NC-lang on the page skeleton
    L = C.L
    out["NC_lang"] = {}
    for name in ("latin_bede", "italian_dante"):
        toks = [t["w"] for t in L.load_corpus(name)]
        docs = chunks_from(toks, ntok, SEED + 7)
        out["NC_lang"][name] = C.partial_mantel(pic["D"], C.tfidf_cos(docs), strata, COV, n_perm=N_PERM, seed=SEED + 8)
    sys.path.insert(0, str(C.BASE / "scripts37"))
    import sim37
    tim = sim37.f3_timm(1)
    tp = collections.defaultdict(list)
    for t in tim:
        tp[t["pg"]].append(t["w"])
    docs = [tp[p] if len(tp[p]) >= 5 else ["x"] for p in keep]
    out["NC_lang"]["timm_style"] = C.partial_mantel(pic["D"], C.tfidf_cos(docs), strata, COV, n_perm=N_PERM, seed=SEED + 9)
    out["NC_lang"]["timm_style"]["note"] = "sim37.f3_timm(seed=1) tokens of the same Voynich page (running-text skeleton)"
    out["NC_lang"]["substitution_bede"] = "identical to latin_bede by construction (cosine/Jaccard invariant under letter substitution); not rerun"
    print("NC_lang", {k: (v["r"], v["p_one_sided"]) for k, v in out["NC_lang"].items() if isinstance(v, dict)})
    # ---------------- PC-sim
    from scipy.cluster.hierarchy import linkage, fcluster
    from scipy.spatial.distance import squareform
    Dm = -pic["D"].copy(); np.fill_diagonal(Dm, 0)
    clusters = fcluster(linkage(squareform(Dm, checks=False), "average"), t=30, criterion="maxclust") - 1
    bede = [t["w"] for t in L.load_corpus("latin_bede")]
    docs_base = chunks_from(bede, ntok, SEED + 11)
    used = set(w for d in docs_base for w in d)
    freq = collections.Counter(bede)
    ranked = [w for w, _ in freq.most_common()]
    pool_words = [w for w in ranked[3000:] if w not in used]
    k = int(clusters.max()) + 1
    plant_words = [pool_words[6 * c:6 * c + 6] for c in range(k)]
    jobs = [(rho, rep, docs_base, clusters, plant_words, pic["D"], strata, 500 + rep, (ntok, Q, B, F, order)) for rho in (0.02, 0.05, 0.10) for rep in range(20)]
    with Pool(12) as pool:
        pcs = pool.map(run_pc_sim, jobs)
    out["PC_sim"] = {"n_clusters": k, "cluster_sizes": sorted(collections.Counter(clusters.tolist()).values(), reverse=True)}
    for rho in (0.02, 0.05, 0.10):
        v = [x for r_, _, x in pcs if r_ == rho]
        out["PC_sim"][str(rho)] = {"detect_rate_p05": float(np.mean([x["p_one_sided"] < 0.05 for x in v])),
                                   "r_mean": float(np.mean([x["r"] for x in v]))}
    out["PC_sim"]["pass"] = out["PC_sim"]["0.05"]["detect_rate_p05"] >= 0.8
    print("PC_sim", out["PC_sim"])
    # ---------------- PC-herbal (Cruydeboeck)
    chs = [c for c in C.cruydeboeck_chapters() if len(c["tokens"]) >= 300]
    pg_docs, pg_ch = [], []
    for ci, c in enumerate(chs):
        t = c["tokens"]
        n = len(t) // 150
        for j in range(n):
            pg_docs.append(t[j * 150:(j + 1) * 150] if j < n - 1 else t[j * 150:])
            pg_ch.append(ci)
    pg_ch = np.array(pg_ch)
    Th = C.tfidf_cos(pg_docs)
    nt = np.array([len(d) for d in pg_docs], float)
    pos = np.arange(len(pg_docs), dtype=float)
    covh = lambda I, J: np.column_stack([np.abs(np.log(nt[I]) - np.log(nt[J])), np.log1p(np.abs(pos[I] - pos[J]))])
    same = (pg_ch[:, None] == pg_ch[None, :]).astype(float)
    sd = 1.0 / (math.sqrt(2) * 0.6744897501960817)        # AUC 0.75 for same-chapter pairs
    hres = []
    for s in range(20):
        rng = np.random.default_rng(900 + s)
        Nz = rng.normal(0, sd, same.shape); Nz = np.triu(Nz, 1); Nz = Nz + Nz.T
        hres.append(C.partial_mantel(same + Nz, Th, [0] * len(pg_docs), covh, n_perm=N_PERM, seed=900 + s))
    out["PC_herbal"] = {"n_pages": len(pg_docs), "n_chapters": len(chs), "chapters": [c["name"] for c in chs],
                        "noise_sd": sd, "detect_rate_p05": float(np.mean([x["p_one_sided"] < 0.05 for x in hres])),
                        "r_mean": float(np.mean([x["r"] for x in hres])), "pass": None}
    out["PC_herbal"]["pass"] = out["PC_herbal"]["detect_rate_p05"] >= 0.8
    # PC-herbal negative: same pages, picture noise only
    rng = np.random.default_rng(999)
    Nz = rng.normal(0, sd, same.shape); Nz = np.triu(Nz, 1); Nz = Nz + Nz.T
    out["PC_herbal"]["noise_only"] = C.partial_mantel(Nz, Th, [0] * len(pg_docs), covh, n_perm=N_PERM, seed=999)
    print("PC_herbal", {k: v for k, v in out["PC_herbal"].items() if k != "chapters"})
    # ---------------- verdict for this part
    ok = out["PC_sim"]["pass"] and out["PC_herbal"]["pass"] and out["NC_shuffle"]["reject_rate_p05"] <= 0.10
    out["controls_pass"] = bool(ok)
    out["mantel_verdict"] = ("uninformative (controls)" if not ok else
                             ("link found" if prim["p_one_sided"] < 0.05 and prim["r"] > 0 else "no link found"))
    json.dump(out, open(C.RES / "mantel.json", "w"), indent=1)
    print("verdict", out["mantel_verdict"])


if __name__ == "__main__":
    main()
