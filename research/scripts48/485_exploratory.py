#!/usr/bin/env python3
"""Round 48 EXPLORATORY (not preregistered; does not change the verdict): why PC-herbal failed.
Reruns the Cruydeboeck positive control (a) without the page-distance covariate, (b) with a cleaner picture
(AUC 0.90), (c) both; and the Voynich primary with length covariates only.  Writes results48/exploratory.json."""
import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common48 as C  # noqa: E402
from statistics import NormalDist  # noqa: E402

N_PERM = 2000


def main():
    chs = [c for c in C.cruydeboeck_chapters() if len(c["tokens"]) >= 300]
    docs, ch = [], []
    for ci, c in enumerate(chs):
        t = c["tokens"]; n = len(t) // 150
        for j in range(n):
            docs.append(t[j * 150:(j + 1) * 150] if j < n - 1 else t[j * 150:]); ch.append(ci)
    ch = np.array(ch)
    Th = C.tfidf_cos(docs)
    nt = np.array([len(d) for d in docs], float); pos = np.arange(len(docs), dtype=float)
    same = (ch[:, None] == ch[None, :]).astype(float)
    iu = np.triu_indices(len(docs), 1)
    out = {"note": "EXPLORATORY, not preregistered", "text_same_vs_other_chapter_mean_cos": [float(Th[iu][same[iu] == 1].mean()), float(Th[iu][same[iu] == 0].mean())]}
    covs = {"length+distance (prereg)": lambda I, J: np.column_stack([np.abs(np.log(nt[I]) - np.log(nt[J])), np.log1p(np.abs(pos[I] - pos[J]))]),
            "length only": lambda I, J: np.abs(np.log(nt[I]) - np.log(nt[J]))[:, None]}
    for auc in (0.75, 0.90):
        sd = 1.0 / (math.sqrt(2) * NormalDist().inv_cdf(auc))
        for cname, cf in covs.items():
            res = []
            for s in range(20):
                rng = np.random.default_rng(900 + s)
                Nz = rng.normal(0, sd, same.shape); Nz = np.triu(Nz, 1); Nz = Nz + Nz.T
                res.append(C.partial_mantel(same + Nz, Th, [0] * len(docs), cf, n_perm=N_PERM, seed=900 + s))
            out[f"PC_herbal AUC {auc} / {cname}"] = {"detect_rate_p05": float(np.mean([r["p_one_sided"] < 0.05 for r in res])),
                                                    "r_mean": float(np.mean([r["r"] for r in res]))}
            print(auc, cname, out[f"PC_herbal AUC {auc} / {cname}"])
    # Voynich primary with length covariates only
    sys.path.insert(0, str(C.BASE / "scripts48"))
    import importlib
    m = importlib.import_module("482_text_mantel")
    keep, meta, para, pic, strata, ntok, Q, B, F, order = m.setup()
    T = C.tfidf_cos([[t["w"] for t in para[p]] for p in keep])
    lt = np.log(ntok)
    cf = lambda I, J: np.column_stack([np.abs(lt[I] - lt[J]), 0.5 * (lt[I] + lt[J])])
    out["voynich_length_covariates_only"] = C.partial_mantel(pic["D"], T, strata, cf, n_perm=10000, seed=4805)
    print(out["voynich_length_covariates_only"])
    json.dump(out, open(C.RES / "exploratory.json", "w"), indent=1)


if __name__ == "__main__":
    main()
