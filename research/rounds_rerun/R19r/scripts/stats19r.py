"""Round 19r statistics.

doubles / doubles_ex_top2   round 19 test 1 (scripts19/10_doubling.py dstats): number of adjacent identical words on
            one line with no brk flag between them (the mask T.M of scripts19/common19.Text).  doubles_ex_top2 removes
            the two word types with the most doubles in the same data (the same procedure is applied in every null
            draw), so it asks whether the excess is carried by a couple of words (round 19: chol and qokeedy).
            Nulls: within-page word shuffle (round 19's null), run on lib_r10 Frames.
step statistics   round 19 test 3 (scripts19/30_operator.py), once_only property, paragraph-initial anchors, window
            d = 1..20 inside the paragraph.  The ORIGINAL functions (type_props, page_group, para_windows,
            para_designs, cv_models, verdict_para) are imported unchanged.  Per draw the models null / step_line /
            step_k / decay are fitted by 5-fold cross-validation by page and scored on held-out log-likelihood; the
            statistics are totals: ll_step_minus_decay = LL(step_line) - LL(decay) (positive: the first line is a
            flat step, as K02 says) and dll_best = best non-null model - null (existence of any anchor effect).
"""
import importlib.util
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))


# ------------------------------------------------------------------ doubling
def doubles_mask(F):
    return (F.ln[:-1] == F.ln[1:]) & ~F.brk[1:]


_M = {}


def _mask(F):
    key = id(F.ln)
    hit = _M.get(key)
    if hit is not None and hit[0] is F.ln and hit[1] is F.brk:
        return hit[2]
    m = doubles_mask(F)
    _M[key] = (F.ln, F.brk, m)
    return m


def doubles_stats(F):
    eq = _mask(F) & (F.wid[:-1] == F.wid[1:])
    n = int(eq.sum())
    if n == 0:
        return {"doubles": 0.0, "doubles_ex_top2": 0.0}
    c = np.bincount(F.wid[:-1][eq])
    top2 = np.sort(c)[-2:].sum()
    return {"doubles": float(n), "doubles_ex_top2": float(n - top2)}


def doubles_only(F):
    return {"doubles": doubles_stats(F)["doubles"]}


# ------------------------------------------------------------------ first-line step (original machinery)
def load_original():
    p = str(REPO / "scripts19")
    if p not in sys.path:
        sys.path.insert(0, p)
    s = str(REPO / "scripts10")
    if s not in sys.path:
        sys.path.insert(0, s)
    spec = importlib.util.spec_from_file_location("op30_orig", str(REPO / "scripts19" / "30_operator.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class StepProblem:
    """Fixed design for one token list and one anchor rule; draw(seed) returns the statistics of one
    within-page shuffle (type properties, windows, folds and anchors are fixed, as in round 19's _para_seed)."""

    def __init__(self, tokens, anchors="all_pi", op=None):
        self.op = op or load_original()
        op = self.op
        T = op.Text(tokens, "t")
        self.T = T
        self.P = op.type_props(T, False)   # once_only is a per-type property; the others are not used
        self.once_by_type = self.P["once_only"][2]
        if anchors == "all_pi":
            A = np.nonzero(T.pi)[0]
        elif anchors == "gallows_pi":
            A = np.array([i for i in np.nonzero(T.pi)[0] if T.types[T.wid[i]][0] in op.GALL], dtype=np.int64)
        else:
            raise ValueError(anchors)
        self.A = np.asarray(A)
        self.win = op.para_windows(T, self.A)
        self.ncl = len(self.A)
        self.used = np.zeros(self.ncl, bool)
        self.used[np.unique(self.win[3])] = True
        self.fold_cl = np.random.default_rng(5).integers(0, op.NF, T.npages)[T.pg[self.A]]
        self.designs = op.para_designs(self.win[1], self.win[2])

    def stats(self, wid=None):
        op = self.op
        wid = self.T.wid if wid is None else wid
        y = self.once_by_type[wid][self.win[0]].astype(np.int64)
        valid = np.ones(len(y), bool)
        per, _, _ = op.cv_models("cat", 2, y, valid, self.win[3], self.ncl, self.fold_cl[self.win[3]], self.designs)
        tot = {m: float(v.sum()) for m, v in per.items()}
        best = max(tot[m] for m in tot if m != "null")
        v = op.verdict_para(per, self.used)
        return {"ll_step_minus_decay": tot["step_line"] - tot["decay"], "dll_best": best - tot["null"],
                "paired_z_decay_minus_step_line": v["z_decay_minus_step_line"], "verdict": v["verdict"]}

    def draw(self, seed):
        wid = self.op.shuffled_wid(self.T, seed)
        r = self.stats(wid)
        return {k: r[k] for k in ("ll_step_minus_decay", "dll_best", "paired_z_decay_minus_step_line")}
