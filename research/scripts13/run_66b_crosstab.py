#!/usr/bin/env python3
"""#66 follow-up: relate the Voynich strata (Markov-mixture labels from run_66) to
Currier language, hand and section.  -> results13/strata66_crosstab.json"""
import json, collections
import numpy as np
from hybrid.common import L, RES, save, summ, N_SEEDS


def cramers_v(a, b):
    ua, ia = np.unique(a, return_inverse=True)
    ub, ib = np.unique(b, return_inverse=True)
    T = np.zeros((len(ua), len(ub)))
    np.add.at(T, (ia, ib), 1)
    E = T.sum(1, keepdims=True) * T.sum(0, keepdims=True) / T.sum()
    chi = ((T - E) ** 2 / E).sum()
    return float(np.sqrt(chi / (T.sum() * (min(T.shape) - 1)))), ua.tolist(), ub.tolist(), T.tolist()


def main():
    d = json.loads((RES / "strata66_voynich_types.json").read_text())
    r66 = json.loads((RES / "strata66.json").read_text())
    # run_66 loads every corpus with latin_fold=True, and lib10 applies the v->u fold to
    # the Voynich view too (one token, "vor"); load the same way so the type keys match
    voy = L.load_corpus("voynich_running", latin_fold=True)
    words = d["words"]
    k_ho = r66["datasets"]["voynich_running"]["mm"]["k_ho"]
    cnt = collections.Counter(t["w"] for t in voy)
    out = {"k_ho": k_ho}
    rng = np.random.default_rng(66)
    for k in sorted({2, k_ho} - {1}):
        lab = dict(zip(words, d["labels"][str(k)]))
        tl = np.array([lab[t["w"]] for t in voy])
        res = {"profiles": []}
        for c in range(k):
            ws = [w for w in words if lab[w] == c]
            res["profiles"].append({
                "stratum": c, "n_types": len(ws), "n_tokens": int(sum(cnt[w] for w in ws)),
                "mean_len_units": float(np.mean([len(L.tokenize(w)) for w in ws])),
                "hapax_share": float(np.mean([cnt[w] == 1 for w in ws])),
                "top_types": sorted(ws, key=lambda w: -cnt[w])[:12]})
        for key in ("cu", "hd", "se"):
            ok = np.array([t[key] is not None for t in voy])
            meta = np.array([str(t[key]) for t in voy])[ok]
            v, ua, ub, T = cramers_v(tl[ok], meta)
            # baseline: random partitions of the TYPES with the same stratum sizes
            base = []
            lv = np.array([lab[w] for w in words])
            for s in range(N_SEEDS):
                pl = dict(zip(words, rng.permutation(lv)))
                base.append(cramers_v(np.array([pl[t["w"]] for t in voy])[ok], meta)[0])
            res[key] = {"cramers_v": summ(v, base), "rows_strata": ua, "cols": ub, "table_tokens": T}
        # page-level: share of stratum-0 tokens per page, by Currier language
        if k == 2:
            pg = collections.defaultdict(list)
            for t, l in zip(voy, tl):
                pg[(t["pg"], t["cu"])].append(l)
            res["page_share_stratum1"] = {str(c): float(np.mean([np.mean(v) for (p, cu), v in pg.items() if cu == c]))
                                          for c in ("A", "B")}
        out[f"k{k}"] = res
    save("strata66_crosstab.json", out)
    print(json.dumps({k: {m: v[m]["cramers_v"] for m in ("cu", "hd", "se")} for k, v in out.items() if k != "k_ho"}, indent=1))


if __name__ == "__main__":
    main()
