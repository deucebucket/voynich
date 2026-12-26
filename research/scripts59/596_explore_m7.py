#!/usr/bin/env python3
"""Round 59, EXPLORATORY (not preregistered): is the roots - words-in-first-line link (Test A1)
a line-length effect?  Partial Spearman with words per line (M4) added as a covariate, the same
for every count; split by Currier A / B; and roots vs first-line glyph count.
Output: results59/explore_m7.json
"""
import json, sys, pathlib
import numpy as np
from scipy.stats import rankdata, spearmanr
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common59 as K  # noqa: E402

rng = np.random.default_rng(59600)
tab, _ = K.count_table("primary")
C = np.column_stack([tab[k] for k in K.PARTS])
M = np.array(json.loads((K.RES / "text_measures.json").read_text())["corpora"]["voynich"]["M"])
area, share, strata = K.covariates()
X, lev = K.design(area, share, strata)
j4, j7 = K.MEASURES.index("M4_words_per_line"), K.MEASURES.index("M7_words_first_line")
X4 = np.column_stack([X, rankdata(M[:, j4])])
voy = K.control_corpus("voynich")
g = K.by_page(voy)
first_line_glyphs = np.array([sum(len(t["u"]) for t in K.page_structure(g[p])[0][0]) for p in K.pages()], float)
# second-line words (a line that is not the first): does the effect belong to line 1 only?
second_line_words = np.array([len([l for par in K.page_structure(g[p]) for l in par][1]) if len([l for par in K.page_structure(g[p]) for l in par]) > 1 else np.nan for p in K.pages()], float)
second_line_words[~np.isfinite(second_line_words)] = np.nanmedian(second_line_words)


def prho(c, y, Xd, n_perm=10000):
    rc = K.residual_ranks(c[:, None], Xd)[:, 0]
    ry = K.residual_ranks(y[:, None], Xd)[:, 0]
    r = float(rc @ ry)
    null = np.array([rc[rng.permutation(len(rc))] @ ry for _ in range(n_perm)])
    return {"rho": r, "p": float((np.sum(np.abs(null) >= abs(r)) + 1) / (n_perm + 1))}


out = {"note": "exploratory, not preregistered"}
for i, k in enumerate(K.PARTS):
    out[k] = {"M7_given_cov": prho(C[:, i], M[:, j7], X), "M7_given_cov_and_M4": prho(C[:, i], M[:, j7], X4),
              "M4_given_cov": prho(C[:, i], M[:, j4], X),
              "first_line_glyphs_given_cov": prho(C[:, i], first_line_glyphs, X),
              "second_line_words_given_cov": prho(C[:, i], second_line_words, X)}
ri = K.PARTS.index("roots")
for cu in ("A", "B"):
    idx = np.array([s.endswith(cu) for s in strata])
    r = spearmanr(C[idx, ri], M[idx, j7])
    out[f"roots_M7_raw_spearman_currier_{cu}"] = {"n": int(idx.sum()), "rho": float(r.statistic), "p": float(r.pvalue)}
K.jdump(out, K.RES / "explore_m7.json")
print(json.dumps(out, indent=1))
