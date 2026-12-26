#!/usr/bin/env python3
"""Round 87 controls C1-C4 (prereg scripts87/PREREG87_INK_EXTENT.md): tails planted into the real
ink masks, then measured with the same code.  -> results87/controls.json"""
import sys, pathlib, collections, time
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common87 as C  # noqa: E402
import importlib.util
_sp = importlib.util.spec_from_file_location("g872", pathlib.Path(__file__).resolve().parent / "872_gradient.py")
G872 = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(G872)
M = C.M

NSEED = 100
NPERM = 1000
TS = (0.5, 1.0, 1.5)


class Ctl:
    def __init__(self):
        self.S, self.all73 = G872.keep_S()
        S = self.S
        self.pg = np.array([x["pg"] for x in S])
        self.y_real = np.array([x["cls"] == "G" for x in S], float)
        self.share = float(self.y_real.mean())
        gv = C.gap_variants(S, self.all73)
        self.E, self.x0, self.w = gv["E"], gv["x0"], gv["w"]
        self.xh = np.array([x["rec"]["xh"] for x in S])
        wt0 = np.zeros(len(S))
        wb0 = np.zeros(len(S))
        self.planted = {}
        for T in TS:
            self.planted[T] = (np.zeros(len(S)), np.zeros(len(S)))
        for i, x in enumerate(S):
            r = x["rec"]
            a, b, _ = C.extent(r)
            wt0[i], wb0[i] = a, b
            for T in TS:
                m2 = C.plant_tail(r["mask"], T * r["xh"], r["sw"])
                a2, b2, _ = C.extent(r, m2)
                self.planted[T][0][i], self.planted[T][1][i] = a2, b2
        self.wt0, self.wb0 = wt0, wb0
        self.order = np.arange(len(S))

    def gaps(self, plant_mask=None, T=None):
        """raw, body, left gap arrays; plant_mask: bool array of lines carrying the planted tail of T."""
        wt, wb = self.wt0.copy(), self.wb0.copy()
        if plant_mask is not None and plant_mask.any():
            wt[plant_mask] = self.planted[T][0][plant_mask]
            wb[plant_mask] = self.planted[T][1][plant_mask]
        x1, xb = self.x0 + wt, self.x0 + wb
        return dict(raw=np.maximum(0, self.E - x1) / self.w, body=np.maximum(0, self.E - xb) / self.w,
                    left=np.maximum(0, self.E - self.x0) / self.w)

    def test(self, gap, y, seed):
        t = M.thirds(-gap, self.pg, self.order)
        k = t >= 0
        pn = M.PermNull(t[k], self.pg[k], NPERM, seed)
        r = pn.test(y[k])
        return r["p_one"], r["z"], M.fe_logit(y[k], t[k], self.pg[k])

    def permuted_labels(self, rng):
        y = self.y_real.copy()
        for p in np.unique(self.pg):
            idx = np.where(self.pg == p)[0]
            y[idx] = y[rng.permutation(idx)]
        return y

    def room_labels(self, t_body, odds, rng):
        beta = np.log(odds)
        lo, hi = -20.0, 20.0
        for _ in range(80):
            a = (lo + hi) / 2
            p = 1 / (1 + np.exp(-(a + beta * t_body)))
            lo, hi = (a, hi) if p.mean() < self.share else (lo, a)
        return (rng.random(len(t_body)) < p).astype(float)


def summ(rows):
    p = np.array([r[0] for r in rows])
    z = np.array([r[1] for r in rows])
    o = np.array([r[2] for r in rows], float)
    return dict(rate_p_lt_0p05=float((p < 0.05).mean()), z_mean=float(np.nanmean(z)), z_sd=float(np.nanstd(z, ddof=1)),
                OR_mean=float(np.nanmean(o)), n_seeds=len(rows))


def main():
    t0 = time.time()
    c = Ctl()
    out = {"n_S": len(c.S), "G_share": c.share, "n_seeds": NSEED, "n_perm": NPERM}
    # ---- C1 tail recovery
    c1 = {}
    for T in (0.5, 1.0):
        dt = ((c.planted[T][0] - c.planted[T][1]) - (c.wt0 - c.wb0)) / (T * c.xh)
        c1[f"T{T}"] = dict(median_recovered_tail_over_T=float(np.median(dt)), iqr=[float(np.percentile(dt, 25)), float(np.percentile(dt, 75))],
                           median_body_edge_shift_xh=float(np.median(np.abs(c.planted[T][1] - c.wb0) / c.xh)),
                           share_body_edge_moved_gt_0p1xh=float((np.abs(c.planted[T][1] - c.wb0) / c.xh > 0.1).mean()))
    c1["base_tail_xh_median"] = float(np.median((c.wt0 - c.wb0) / c.xh))
    out["C1_tail_recovery"] = c1
    print("C1", c1, flush=True)
    # ---- C2 positive: tail on pseudo-G lines
    c2 = {}
    for T in TS:
        rows = {"raw": [], "body": [], "left": []}
        for s in range(NSEED):
            rng = np.random.default_rng(8800 + s)
            y = c.permuted_labels(rng)
            g = c.gaps(y > 0, T)
            for k in rows:
                rows[k].append(c.test(g[k], y, 8900 + s))
        c2[f"T{T}"] = {k: summ(v) for k, v in rows.items()}
        print("C2", T, c2[f"T{T}"], round(time.time() - t0), flush=True)
    out["C2_positive_tail_on_pseudoG"] = c2
    # ---- C3 negatives
    c3 = {}
    rows = {"raw": [], "body": [], "left": []}
    rows_t = {"raw": [], "body": [], "left": []}
    for s in range(NSEED):
        rng = np.random.default_rng(9000 + s)
        y = c.permuted_labels(rng)
        g = c.gaps()
        pm = rng.random(len(y)) < 0.25
        g2 = c.gaps(pm, 1.0)
        for k in rows:
            rows[k].append(c.test(g[k], y, 9100 + s))
            rows_t[k].append(c.test(g2[k], y, 9200 + s))
    c3["random_labels_no_tail"] = {k: summ(v) for k, v in rows.items()}
    c3["random_labels_random25pct_tail_T1.0"] = {k: summ(v) for k, v in rows_t.items()}
    out["C3_negatives"] = c3
    print("C3", c3, round(time.time() - t0), flush=True)
    # ---- C4 room retained
    c4 = {}
    t_body = M.thirds(-c.gaps()["body"], c.pg, c.order).astype(float)
    t_body[t_body < 0] = 1.0
    for odds in (1.5, 3.4):
        rows = {"raw": [], "body": [], "left": []}
        for s in range(NSEED):
            rng = np.random.default_rng(9300 + s)
            y = c.room_labels(t_body, odds, rng)
            pm = rng.random(len(y)) < 0.25
            g = c.gaps(pm, 1.0)
            for k in rows:
                rows[k].append(c.test(g[k], y, 9400 + s))
        c4[f"OR{odds}"] = {k: summ(v) for k, v in rows.items()}
        print("C4", odds, c4[f"OR{odds}"], round(time.time() - t0), flush=True)
    out["C4_room_retained"] = c4
    C.jdump(out, C.RES / "controls.json")


if __name__ == "__main__":
    main()
