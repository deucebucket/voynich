#!/usr/bin/env python3
"""Round 87: room gradient for line-final m/g re-measured on ink, gap to the glyph body
(prereg scripts87/PREREG87_INK_EXTENT.md).  -> results87/gradient.json"""
import sys, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common87 as C  # noqa: E402
M = C.M

N_PERM, N_BOOT = 5000, 1000


def keep_S():
    lines, all73 = C.line_table()
    S = [x for x in lines if x["rec"] is not None
         and C.WMIN <= (x["rec"]["box"][2] - x["rec"]["box"][0]) / x["rec"]["xh"] <= C.WMAX]
    return S, all73


def grad(gap, y, pages, order, seed, nperm=N_PERM, nboot=N_BOOT):
    res, (tk, yk, pk) = M.gradient(-np.asarray(gap), y, pages, nperm, seed, nboot, order)
    return res, (tk, yk, pk)


def slim(r):
    return {k: r[k] for k in ("n_lines", "n_pages", "share", "P_by_third", "z", "p_one", "OR_per_third", "OR_ci95", "monotone") if k in r}


def retention(tk_a, tk_b, yk, pk, seed, nboot=N_BOOT):
    """rho = ln OR_b / ln OR_a with a page bootstrap (same resample for both)."""
    def fn(idx, newp):
        a = M.fe_logit(yk[idx], tk_a[idx], newp)
        b = M.fe_logit(yk[idx], tk_b[idx], newp)
        return [a, b, np.log(b) / np.log(a) if a > 1.02 else np.nan, np.log(b) - np.log(a)]
    bo = M.page_boot(pk, fn, nboot, seed)
    out = {}
    oa, ob = M.fe_logit(yk, tk_a, pk), M.fe_logit(yk, tk_b, pk)
    out["OR_a"], out["OR_b"] = oa, ob
    out["rho"] = float(np.log(ob) / np.log(oa)) if oa > 1.02 else float("nan")
    r = bo[:, 2][~np.isnan(bo[:, 2])]
    out["rho_ci95"] = [float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))] if len(r) else None
    d = bo[:, 3][~np.isnan(bo[:, 3])]
    out["dlogOR_ci95"] = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    out["share_boot_rho_ge_0.75"] = float((r >= 0.75).mean()) if len(r) else None
    out["share_boot_rho_le_0.25"] = float((r <= 0.25).mean()) if len(r) else None
    return out


def main():
    S, all73 = keep_S()
    pg = [x["pg"] for x in S]
    cls = np.array([x["cls"] for x in S])
    unit = np.array([x["rec"]["unit"] for x in S])
    hand = np.array([x["rec"]["meta"]["hd"] for x in S])
    y = (cls == "G").astype(float)
    order = np.arange(len(S))
    gv = C.gap_variants(S, all73)
    out = {"prereg": "scripts87/PREREG87_INK_EXTENT.md", "n_S": len(S), "n_pages_S": len(set(pg)),
           "class_counts": dict(collections.Counter(cls.tolist())), "G_units": dict(collections.Counter(unit[cls == "G"].tolist()))}
    out["tail_w_summary"] = {"G_median": float(np.median(gv["tail_w"][cls == "G"])), "other_median": float(np.median(gv["tail_w"][cls != "G"])),
                             "G_mean": float(gv["tail_w"][cls == "G"].mean()), "other_mean": float(gv["tail_w"][cls != "G"].mean())}
    res, T = {}, {}
    for i, k in enumerate(("raw", "body", "left")):
        res[k], T[k] = grad(gv[k], y, pg, order, 8720 + i)
        print(k, slim(res[k]), flush=True)
    out["primary_S"] = {k: slim(v) for k, v in res.items()}
    # round-73 measure itself on S (manifest x1), reference
    gap73 = np.array([x["gap"] for x in S])
    r73, T73 = grad(gap73, y, pg, order, 8723)
    out["round73_gap_on_S"] = slim(r73)
    print("r73 on S", slim(r73), flush=True)
    tk_raw, yk, pk = T["raw"]
    out["retention_body"] = retention(T["raw"][0], T["body"][0], yk, pk, 8731)
    out["retention_left"] = retention(T["raw"][0], T["left"][0], yk, pk, 8732)
    print("retention", out["retention_body"], out["retention_left"], flush=True)
    # ----- sensitivity
    sens = {}
    for th in C.THETAS:
        if th == C.THETA:
            continue
        g2 = C.gap_variants(S, all73, theta=th)
        r, T2 = grad(g2["body"], y, pg, order, 8740 + int(th * 100), 2000, 0)
        sens[f"body_theta{th}"] = slim(r)
        sens[f"retention_theta{th}"] = retention(T["raw"][0], T2[0], yk, pk, 8750 + int(th * 100), 300)
    for k in ("raw_ES", "body_ES"):
        r, _ = grad(gv[k], y, pg, order, 8760 + len(k), 2000, 0)
        sens[k] = slim(r)
    out["sensitivity"] = sens
    # ----- m only, g only (the other of m/g dropped)
    sub = {}
    for u in ("m", "g"):
        sel = (cls != "G") | (unit == u)
        for k in ("raw", "body", "left"):
            r, _ = grad(gv[k][sel], (unit[sel] == u).astype(float), np.array(pg)[sel], order[sel], 8770 + ord(u) + len(k), 3000, 300)
            sub[f"{u}_only|{k}"] = slim(r)
    out["m_g_separately"] = sub
    # ----- per hand
    ph = {}
    for h in sorted(set(hand)):
        sel = hand == h
        if sel.sum() < 100 or y[sel].sum() < 15:
            ph[h] = dict(n_lines=int(sel.sum()), n_G=int(y[sel].sum()), note="below 100 lines or 15 G: not tested")
            continue
        d = dict(n_lines=int(sel.sum()), n_G=int(y[sel].sum()))
        for k in ("raw", "body", "left"):
            r, _ = grad(gv[k][sel], y[sel], np.array(pg)[sel], order[sel], 8780 + int(h) * 10 + len(k), 3000, 300)
            d[k] = slim(r)
        ph[h] = d
    out["per_hand"] = ph
    # ----- other final classes (C5, real data)
    oc = {}
    for u in ("y", "n", "l", "r"):
        yy = (unit == u).astype(float)
        if yy.sum() < 40:
            continue
        d = {}
        for k in ("raw", "body", "left"):
            r, _ = grad(gv[k], yy, pg, order, 8790 + ord(u) + len(k), 3000, 300)
            d[k] = slim(r)
        oc[u] = d
    out["other_classes"] = oc
    # ----- R_class on all round-73 lines
    voy, rows = M.voynich()
    byln = {r["ln"]: r for r in rows}
    last_unit = {x["ln"]: voy[byln[x["ln"]]["idx"][-1]]["u"][-1] for x in all73}
    recs = [r for r in C.load_records() if r["line_final"] and r["piece_is_last"]
            and C.WMIN <= (r["box"][2] - r["box"][0]) / r["xh"] <= C.WMAX]
    wmap = {x["ln"]: x["w"] for x in all73}
    tw = collections.defaultdict(list)
    for r in recs:
        if r["ln"] in wmap:
            tw[r["unit"]].append(C.extent(r)[2] / wmap[r["ln"]])
    allv = np.concatenate([np.array(v) for v in tw.values()])
    med = {u: float(np.median(v)) for u, v in tw.items() if len(v) >= 10}
    fallback = float(np.median(allv))
    out["class_tail_w_median"] = {u: dict(n=len(tw[u]), median=med.get(u)) for u in sorted(tw, key=lambda u: -len(tw[u]))}
    pg73 = [x["pg"] for x in all73]
    y73 = np.array([x["cls"] == "G" for x in all73], float)
    gap_adj = np.array([x["gap"] + med.get(last_unit[x["ln"]], fallback) for x in all73])
    gap_raw = np.array([x["gap"] for x in all73])
    o73 = np.arange(len(all73))
    rc, Tc = grad(gap_adj, y73, pg73, o73, 8795)
    rr, Tr = grad(gap_raw, y73, pg73, o73, 8796)
    out["R_class_all73"] = dict(adjusted=slim(rc), round73_gap=slim(rr), retention=retention(Tr[0], Tc[0], Tr[1], Tr[2], 8797))
    print("R_class", slim(rc), slim(rr), flush=True)
    out["holm_primary"] = M.holm({"body": res["body"]["p_one"], "left": res["left"]["p_one"], "class": rc["p_one"]})
    C.jdump(out, C.RES / "gradient.json")
    print(out["holm_primary"])


if __name__ == "__main__":
    main()
