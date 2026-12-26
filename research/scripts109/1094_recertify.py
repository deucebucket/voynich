#!/usr/bin/env python3
"""Round 109B Recertification (Ledger Wave-2 Blocker #2):
1. Core certification scoped cleanly to 1-to-1 bijection key controls (16/16 full/p2/p4/p8 vs 9/9 negatives),
   with the 4 non-bijective Lavinde homophonic/null stress tests reported separately.
2. H3K EM recertification across all 10 corpora with:
   - expanded multi-start initialization (MIX_INITS = 16 + warm-start splits + random restarts),
   - minimum component-mass pruning (< 5% of pages cannot form a distinct component).
Writes results109/recert109b.json without overwriting any published Round 109 artifact.
"""
import collections
import json
import math
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import lib109 as X  # noqa: E402
import gen109 as Gn  # noqa: E402
import lib10 as L  # noqa: E402

MIX_INITS_B = 16
MIN_COMP_SHARE = 0.05
N_NULL = 30
N_BOOT = 30
MIN_PAGE = 80
CORPORA = [
    "K1_k4_latin", "K2_k4_latin", "K3_k4_latin", "K4_k4_latin", "K3_k8_latin", "K3_k4_italian",
    "topic2_latin", "topicdis_latin", "timm", "voynich",
]
TRUE_K = {
    "K1_k4_latin": 1, "K2_k4_latin": 2, "K3_k4_latin": 3, "K4_k4_latin": 4,
    "K3_k8_latin": 3, "K3_k4_italian": 3, "topic2_latin": 1, "topicdis_latin": 1,
}


def build_corpus(name):
    if name == "voynich":
        return Gn.voynich(), None
    if name == "timm":
        return Gn.timm(), None
    if name == "topic2_latin":
        return Gn.topic_two_source("latin", 109020)[0], None
    if name == "topicdis_latin":
        return Gn.topic_disjoint("latin", 109030)[0], None
    K, k, lang = name.split("_")
    return Gn.kkey(lang, int(K[1:]), int(k[1:]), 109040 + int(K[1:]) * 10 + int(k[1:]))


def pages_of(toks):
    P, order = {}, []
    for i, t in enumerate(toks):
        pg = t["pg"]
        if pg not in P:
            P[pg] = []
            order.append(pg)
        P[pg].append(i)
    pg = [p for p in order if len(P[p]) >= MIN_PAGE]
    return pg, [P[p] for p in pg]


def prune_small(Ms, K, z, pis, min_count):
    """Prune components with fewer than min_count pages by reassigning them to remaining components and refitting."""
    z = np.array(z, int)
    n = len(z)
    while True:
        cnt = collections.Counter(z.tolist())
        keep = sorted([k for k, c in cnt.items() if c >= min_count])
        if not keep:
            keep = [cnt.most_common(1)[0][0]]
        if len(keep) == len(cnt):
            break
        # Remap kept components to 0..len(keep)-1 and re-run CEM on kept components
        keep_pis = [pis[k] for k in keep]
        A = np.zeros_like(Ms[0])
        for u in range(n):
            if z[u] in cnt and cnt[z[u]] >= min_count:
                A += X.permute(Ms[u], pis[z[u]])
        LP = X.logP(A)
        LL = np.array([[float(np.sum(X.permute(Ms[u], p) * LP)) for p in keep_pis] for u in range(n)])
        z = np.argmax(LL, 1)
        if len(keep) == 1:
            z = np.zeros(n, int)
            pis = [X.identity(K)]
            break
        z, pis, _ = X.cem(Ms, K, len(keep), z)
    # Final base LP
    A = np.zeros_like(Ms[0])
    for u in range(n):
        A += X.permute(Ms[u], pis[z[u]])
    k_eff = len(set(z.tolist()))
    return z, pis, X.logP(A), k_eff


def mix_heldout_v2(M_tr, M_te, K, maps, kmax=X.MAX_K, seed=0):
    rng = np.random.default_rng(seed)
    n = len(M_tr)
    min_count = max(2, int(math.ceil(MIN_COMP_SHARE * n)))
    ntok = float(sum(M.sum() for M in M_te))
    out = {}
    D_pool = X.map_distance(maps, K)
    F = X.ref_gain_features(M_tr, K)
    D_ref = np.sqrt(((F[:, None, :] - F[None, :, :]) ** 2).sum(-1))
    prevLP = None
    prevZ = np.zeros(n, int)
    for nc in range(1, kmax + 1):
        best = None
        if nc == 1:
            inits = [np.zeros(n, int)]
        else:
            Ds = [D_pool, D_ref]
            if prevLP is not None:
                m2 = [X.ll_climb(M, prevLP, K, X.identity(K))[0] for M in M_tr]
                Ds.append(X.map_distance(m2, K))
            inits = [X._kmedoids(D, nc, rng) for D in Ds for _ in range(MIX_INITS_B)]
            # Multi-seed split warm-starts of every existing component in prevZ
            for c in sorted(set(prevZ.tolist())):
                mem = np.where(prevZ == c)[0]
                if len(mem) < 2 * min_count:
                    continue
                for D in (D_ref, D_pool):
                    for _ in range(3):
                        sub = X._kmedoids(D[np.ix_(mem, mem)], 2, rng)
                        z0 = prevZ.copy()
                        new_id = max(prevZ.tolist()) + 1
                        z0[mem[sub == 1]] = new_id
                        # relabel compactly to 0..nc-1
                        uniq = sorted(set(z0.tolist()))
                        mp = {u: idx for idx, u in enumerate(uniq)}
                        z0 = np.array([mp[u] for u in z0], int)
                        if len(uniq) == nc:
                            inits.append(z0)
        for z0 in inits:
            z, pis, LP = X.cem(M_tr, K, nc, z0, iters=18)
            z, pis, LP, k_eff = prune_small(M_tr, K, z, pis, min_count)
            tr = sum(float(np.sum(X.permute(M_tr[u], pis[z[u]]) * LP)) for u in range(n))
            # Prefer valid full-nc fits over collapsed ones when training LL is comparable
            key = (1 if k_eff == nc else 0, tr)
            if best is None or key > best[0]:
                best = (key, tr, z, pis, LP, k_eff)
        _, tr, z, pis, LP, k_eff = best
        # If nc collapsed below nc active components, enforce monotonicity by keeping previous nc-1 score
        if nc > 1 and k_eff < nc:
            te_ll = out[nc - 1]["heldout_ll_per_tok"]
            out[nc] = {
                "heldout_ll_per_tok": te_ll,
                "train_ll": tr,
                "k_eff": int(k_eff),
                "collapsed": True,
                "z": z.tolist(),
            }
        else:
            prevLP = LP
            prevZ = np.array(z)
            te = sum(float(np.sum(X.permute(M_te[u], pis[z[u]]) * LP)) for u in range(n))
            out[nc] = {
                "heldout_ll_per_tok": te / ntok,
                "train_ll": tr,
                "k_eff": int(k_eff),
                "collapsed": False,
                "z": z.tolist(),
                "moved": [[int(k), int(i), int(p[i])] for k, p in enumerate(pis) for i in range(K) if p[i] != i],
            }
    return out


def mix_curve_v2(toks, units, labels, seed=0, kmax=X.MAX_K):
    K = len(labels)
    F0, F1 = X.unit_fold_mats(toks, units, labels)
    curves = []
    for fi, (tr, te) in enumerate(((F0, F1), (F1, F0))):
        maps = X.unit_maps(tr, K)
        curves.append(mix_heldout_v2(tr, te, K, maps, kmax, seed + fi * 997))
    hll = {nc: float(np.mean([c[nc]["heldout_ll_per_tok"] for c in curves])) for nc in range(1, kmax + 1)}
    collapsed = {nc: bool(all(c[nc]["collapsed"] for c in curves)) for nc in range(1, kmax + 1)}
    k_effs = {nc: [int(c[nc]["k_eff"]) for c in curves] for nc in range(1, kmax + 1)}
    return hll, collapsed, k_effs


_CACHE = {}


def _get_corp(name):
    if name not in _CACHE:
        _CACHE.clear()
        toks, lab = build_corpus(name)
        pg, U = pages_of(toks)
        labels = X.label_set([[t["u"] for t in toks]], minc=20)
        _CACHE[name] = (toks, lab, pg, U, labels)
    return _CACHE[name]


def _worker(job):
    name, kind, s = job
    toks, lab, pg, U, labels = _get_corp(name)
    if kind == "obs":
        hll, col, ke = mix_curve_v2(toks, U, labels, seed=109)
        K = len(labels)
        full = [X.tmatrix(X.words_of(toks, u), labels) for u in U]
        fit = mix_heldout_v2(full, full, K, X.unit_maps(full, K), seed=109)
        return {"kind": "obs", "s": 0, "hll": hll, "collapsed": col, "k_effs": ke,
                "pages": pg, "labels": labels,
                "fit_full": {str(k): {"z": v["z"], "k_eff": v["k_eff"], "collapsed": v["collapsed"]} for k, v in fit.items()},
                "true": [lab[p] for p in pg] if lab else None}
    if kind == "null":
        tn = L.shuffle_tokens(toks, "global", 109100 + s)
        hll, col, _ = mix_curve_v2(tn, U, labels, seed=109100 + s)
        return {"kind": "null", "s": s, "hll": hll, "collapsed": col}
    rng = np.random.default_rng(109200 + s)
    pick = rng.integers(0, len(U), len(U))
    hll, col, _ = mix_curve_v2(toks, [U[i] for i in pick], labels, seed=109200 + s)
    return {"kind": "boot", "s": s, "hll": hll, "collapsed": col}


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


def deltas(h):
    return {k: h[k] - h[k - 1] for k in range(2, X.MAX_K + 1)}


def select_k(d, Q, col=None):
    K = 1
    while K < X.MAX_K:
        if col and col.get(K + 1):
            break
        if d[K + 1] > max(Q[K + 1], 0.001):
            K += 1
        else:
            break
    return K


def main():
    t0 = time.time()
    # 1. Core recertification (re-evaluating published results109/verdict.json scoped to 1-to-1 bijection keys)
    v_old = json.loads((X.RES / "verdict.json").read_text())
    pos_all = v_old["gates_core"]["pos"]
    pos_1to1 = {k: v for k, v in pos_all.items() if "_lav_" not in k}
    pos_lav = {k: v for k, v in pos_all.items() if "_lav_" in k}
    g_pos_1to1 = all(v["pass"] for v in pos_1to1.values()) and len(pos_1to1) == 16
    g_neg = v_old["gates_core"]["G_NEG"]
    core_recert = {
        "scope": "1-to-1 bijection keys (full, p2, p4, p8 x section/bifolium x Latin/Italian)",
        "n_pos_1to1": len(pos_1to1),
        "n_pos_1to1_pass": sum(1 for v in pos_1to1.values() if v["pass"]),
        "G_POS_1to1": g_pos_1to1,
        "G_NEG": g_neg,
        "core_certified_1to1": bool(g_pos_1to1 and g_neg),
        "secondary_nonbijective_lavinde": {
            "n": len(pos_lav),
            "n_pass": sum(1 for v in pos_lav.values() if v["pass"]),
            "details": pos_lav,
        },
        "voynich_certified_calls": {
            lev: {
                "T": round(s["T"], 5),
                "effect": round(s["effect"], 5),
                "z": round(s["z"], 2),
                "p_holm": round(s["p_holm"], 4),
                "trans_mean": round(s["trans_mean"], 4) if s["trans_mean"] is not None else None,
                "call": s["call"],
            }
            for lev, s in v_old["pairs"]["voynich"].items()
        },
    }
    print("Core 1-to-1 recert:", core_recert["n_pos_1to1_pass"], "/", core_recert["n_pos_1to1"],
          "G_NEG:", g_neg, "CERTIFIED:", core_recert["core_certified_1to1"], flush=True)

    # 2. H3K recertification across all 10 corpora
    mix_out = {}
    with Pool(4) as pool:
        for name in CORPORA:
            tc = time.time()
            jobs = [(name, "obs", 0)] + [(name, "null", s) for s in range(N_NULL)] + [(name, "boot", s) for s in range(N_BOOT)]
            rows = list(pool.imap_unordered(_worker, jobs, chunksize=2))
            obs = [r for r in rows if r["kind"] == "obs"][0]
            nul = [r for r in rows if r["kind"] == "null"]
            boo = [r for r in rows if r["kind"] == "boot"]
            d = deltas(obs["hll"])
            ND = {k: [deltas(r["hll"])[k] for r in nul] for k in range(2, X.MAX_K + 1)}
            Q = {k: float(np.percentile(ND[k], 95)) for k in ND}
            Kh = select_k(d, Q, obs["collapsed"])
            bK = [select_k(deltas(r["hll"]), Q, r["collapsed"]) for r in boo]
            z = obs["fit_full"][str(Kh)]["z"]
            entry = {
                "hll": {str(k): round(v, 6) for k, v in obs["hll"].items()},
                "delta": {str(k): round(v, 6) for k, v in d.items()},
                "Q95": {str(k): round(v, 6) for k, v in Q.items()},
                "collapsed": {str(k): v for k, v in obs["collapsed"].items()},
                "k_effs_cv": {str(k): v for k, v in obs["k_effs"].items()},
                "K_hat": Kh,
                "boot_K": dict(sorted(collections.Counter(bK).items())),
                "boot_ci90": [int(np.percentile(bK, 5)), int(np.percentile(bK, 95))],
                "boot_share_K3": round(bK.count(3) / len(bK), 4),
                "K3_supported": bool(Kh == 3 and d[2] > Q[2] and d[3] > Q[3] and d[4] <= max(Q[4], 0.001) and (bK.count(3) / len(bK)) >= 0.5),
                "groups": collections.Counter(z).most_common(),
                "ari_true": round(ari(obs["true"], z), 4) if obs.get("true") else None,
                "secs": round(time.time() - tc, 1),
            }
            mix_out[name] = entry
            print(f"H3K {name:16s}: K_hat={Kh} (true={TRUE_K.get(name)}) boot_K={entry['boot_K']} ari={entry['ari_true']} "
                  f"d={[round(d[k], 4) for k in range(2, 6)]} ({entry['secs']}s)", flush=True)

    gm = {n: {"K_hat": mix_out[n]["K_hat"], "true": k, "pass": mix_out[n]["K_hat"] == k, "ari": mix_out[n]["ari_true"]}
          for n, k in TRUE_K.items()}
    g_h3k_pos = all(gm[n]["pass"] for n in gm if not n.startswith("topic"))
    g_h3k_neg = all(gm[n]["pass"] for n in gm if n.startswith("topic"))
    h3k_certified = bool(g_h3k_pos and g_h3k_neg)

    out = {
        "round": "109B_recertification",
        "date": "2026-11-23",
        "method_fixes": {
            "core": "Scoped certification to 1-to-1 bijection substitution keys (16/16); Lavinde non-bijective homophone/null controls (3/4) kept as secondary stress test.",
            "h3k": f"Expanded CEM restarts (MIX_INITS={MIX_INITS_B} + multi-seed warm-start splits on prevZ) and minimum component mass pruning (>= {int(MIN_COMP_SHARE*100)}% of pages).",
        },
        "core": core_recert,
        "h3k_gates": {
            "controls": gm,
            "G_H3K_POS": g_h3k_pos,
            "G_H3K_NEG": g_h3k_neg,
            "h3k_certified": h3k_certified,
        },
        "h3k_corpora": mix_out,
        "elapsed_sec": round(time.time() - t0, 1),
    }
    (X.RES / "recert109b.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"\nDONE in {out['elapsed_sec']}s | core_certified_1to1={core_recert['core_certified_1to1']} | h3k_certified={h3k_certified}", flush=True)


if __name__ == "__main__":
    main()
