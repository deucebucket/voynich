#!/usr/bin/env python3
"""Round 166 (Proposal Y) evaluation: Voynich core glyphs vs Lavinde 1379 / Petrus 1363-64 signs, plus gallows arm (Y.1).
Refuses to run unless results166/controls_166.json (preregistered rule) or results166/controls_166A.json (Addendum A rule)
reports the main instrument as PASS. The preregistered verdict is always reported; the Addendum A verdict alongside.
Writes results166/eval_166.json and results166/best_matches.png.
Prereg: scripts166/PREREG166_PROPOSAL_Y_CIPHER_GLYPH_SHAPES.md; addendum: scripts166/ADDENDUM166A_RANK_RULE.md"""
import json, sys
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common166 as C                                                      # noqa: E402
import importlib.util                                                      # noqa: E402
_s = importlib.util.spec_from_file_location("c1661", Path(__file__).resolve().parent / "1661_controls.py")
c1661 = importlib.util.module_from_spec(_s); _s.loader.exec_module(c1661)

FAMS = ("F1", "F2", "F3")

def null_values(st, D, tkey, tidx, fam, stat, exclude=()):
    f = C.stat_H if stat == "H" else C.stat_NN
    return {a: f(D, st.null_subs(tkey, tidx, a)) for a in st.family(fam, exclude)}

def full_test(st, Dm, tkey, tidx, stat, exclude=()):
    """-> per mode: T, per family ztest + raw null values (F1-F4)"""
    f = C.stat_H if stat == "H" else C.stat_NN
    tsubs = C.subsets(tidx, C.B_TARGET, C._seed("target", tkey))
    out = {}
    for mode, D in Dm.items():
        T = f(D, tsubs); fam = {}
        for fm in FAMS + ("F4",):
            vals = null_values(st, D, tkey, tidx, fm, stat, exclude)
            z = C.ztest(T, list(vals.values())); z["values"] = vals; fam[fm] = z
        pooled = np.array([v for fm in FAMS for v in fam[fm]["values"].values()])
        out[mode] = dict(T=T, fam=fam, pooled_p_emp=float((1 + (pooled <= T).sum()) / (1 + len(pooled))), n_pooled=int(len(pooled)),
                         rank1_all=bool((pooled > T).all()))
    return out

def rule_prereg(res, holm_p, mode_list):
    """per prereg: SUPPORTED if some mode has p_holm<0.01 and d>=0.8 vs each of F1-F3; COINCIDENCE if e8 has p_holm>=0.05 vs some family"""
    sup = any(all(holm_p[(m, f)] < 0.01 and res[m]["fam"][f]["d"] >= 0.8 for f in FAMS) for m in mode_list)
    coin = any(holm_p[(mode_list[-1], f)] >= 0.05 for f in FAMS)
    return "VISUAL_BORROWING_SUPPORTED" if sup else ("GEOMETRIC_COINCIDENCE" if coin else "EXCESS_NOT_SUPPORTED")

def rule_A(res, mode_list):
    sup = any(res[m]["rank1_all"] and all(res[m]["fam"][f]["d"] >= 0.8 for f in FAMS) for m in mode_list)
    coin = res[mode_list[-1]]["pooled_p_emp"] >= 0.05
    return "VISUAL_BORROWING_SUPPORTED" if sup else ("GEOMETRIC_COINCIDENCE" if coin else "EXCESS_NOT_SUPPORTED")

def strip(res):
    return {m: dict(T=r["T"], pooled_p_emp=r["pooled_p_emp"], n_pooled=r["n_pooled"], rank1_all=r["rank1_all"],
                    fam={f: {k: v for k, v in z.items() if k != "values"} | dict(values=z["values"]) for f, z in r["fam"].items()})
            for m, r in res.items()}

def main():
    cp = json.load(open(C.OUT / "controls_166.json"))
    ca = json.load(open(C.OUT / "controls_166A.json")) if (C.OUT / "controls_166A.json").exists() else None
    pre_ok = cp["main_status"] == "PASS"; a_ok = bool(ca and ca["main_status"] == "PASS")
    if not (pre_ok or a_ok):
        print("REFUSING: main instrument failed its controls (prereg: %s; addendum A: %s)" % (cp["main_status"], ca and ca["main_status"])); sys.exit(2)
    reg, st, M, edges, Lidx, Pidx = c1661.setup()
    setup = json.load(open(C.WORK / "setup.json"))
    assert abs(setup["metric"]["m_hu"] - M.m_hu) < 1e-6 and [reg[i]["key"] for i in Lidx] == setup["L"], "setup drifted from controls"
    key = {s["key"]: i for i, s in enumerate(reg)}
    vi = [key["V:" + n] for n in C.V_CORE]
    # Voynich queries, T1 rows + argmin orientation for best-match listing
    R = C.run_queries([C.t1_variants(reg[i]["hi"]) for i in vi])
    up = np.array([r[0] for r in R]); e8 = np.array([r[1] for r in R]); C.log("voynich T1 rows")
    gi = [C.V_CORE.index(n) for n in C.V_GALLOWS]
    R2 = C.run_queries([C.t1_variants(reg[vi[j]]["hi"]) + C.t2_variants(reg[vi[j]]["hi"]) for j in gi])
    t2 = np.array([r[1] for r in R2]); C.log("voynich T2 rows")
    out = dict(round=166, prereg_controls_status=cp["main_status"], addendumA_controls_status=ca and ca["main_status"],
               nc_target_rate=cp["nc_target_rate"], nc_target_rate_A=ca and ca.get("nc_target_rate"))

    # ---------------- main arm
    main = {}; holm_in = []
    for tname, tidx in (("L", Lidx), ("P", Pidx)):
        main[tname] = dict(H=full_test(st, {"up": up, "e8": e8}, "target:" + tname, tidx, "H"),
                           NN=full_test(st, {"up": up, "e8": e8}, "target:" + tname, tidx, "NN"))
        for m in ("up", "e8"):
            for f in FAMS: holm_in.append(((tname, m, f), main[tname]["H"][m]["fam"][f]["p_norm"]))
    hp = dict(zip([k for k, _ in holm_in], C.holm([p for _, p in holm_in])))
    verdict = {}
    for tname in ("L", "P"):
        res = main[tname]["H"]
        v_pre = rule_prereg(res, {(m, f): hp[(tname, m, f)] for m in ("up", "e8") for f in FAMS}, ["up", "e8"])
        v_a = rule_A(res, ["up", "e8"])
        q = []
        for v, rate in ((v_a, (ca or {}).get("nc_target_rate", {}).get(tname)),):
            if v == "VISUAL_BORROWING_SUPPORTED":
                best = [m for m in ("up", "e8") if res[m]["rank1_all"]]
                if all(res[m]["fam"]["F4"]["p_norm"] >= 0.05 for m in best): q.append("NOT CIPHER-SPECIFIC (within shared Latin-script repertoire)")
                if rate is not None and rate > 0.05: q.append("TARGET_GENERICALLY_CLOSE (not certified)")
        # rotation inflation: Delta = H_up - H_e8, target vs each family
        dl = {}
        for f in FAMS:
            vu, ve = res["up"]["fam"][f]["values"], res["e8"]["fam"][f]["values"]
            dl[f] = C.ztest(res["up"]["T"] - res["e8"]["T"], [vu[a] - ve[a] for a in vu])
        verdict[tname] = dict(prereg_rule=("INSTRUMENT_BLIND" if cp["main_status"] == "INSTRUMENT_BLIND" else
                                           "INSTRUMENT_NONSPECIFIC" if cp["main_status"] != "PASS" else v_pre),
                              prereg_rule_if_instrument_ignored=v_pre, addendumA=(v_a if a_ok else "UNCERTIFIED"), addendumA_qualifiers=q,
                              p_holm={"%s|%s" % (m, f): hp[(tname, m, f)] for m in ("up", "e8") for f in FAMS}, rotation_inflation=dl)
        C.log("main", tname, verdict[tname]["prereg_rule"], verdict[tname]["addendumA"], q,
              {m: (round(res[m]["T"], 3), res[m]["pooled_p_emp"], {f: round(res[m]["fam"][f]["d"], 2) for f in FAMS + ("F4",)}) for m in ("up", "e8")})
    out["main"] = {t: dict(H=strip(v["H"]), NN=strip(v["NN"])) for t, v in main.items()}; out["main_verdict"] = verdict

    # ---------------- per-glyph table
    pg = []; ps = []
    for tname, tidx in (("L", Lidx), ("P", Pidx)):
        tsubs = C.subsets(tidx, C.B_TARGET, C._seed("target", "target:" + tname))
        alph = [a for f in FAMS for a in st.family(f)]
        for mode, D in (("up", up), ("e8", e8)):
            gT = C.per_glyph(D, tsubs)
            gN = np.array([C.per_glyph(D, st.null_subs("target:" + tname, tidx, a)) for a in alph])
            for qi, n in enumerate(C.V_CORE):
                z = C.ztest(gT[qi], gN[:, qi]); j = int(np.argmin(D[qi, tidx])); bi = int(tidx[j])
                pg.append(dict(glyph=n, target=tname, mode=mode, g=z["T"], null_mean=z["null_mean"], null_sd=z["null_sd"], z=z["z"],
                               p_norm=z["p_norm"], p_emp=z["p_emp"], n_null=z["n_null"], best_sign=reg[bi]["key"], best_D=float(D[qi, bi])))
                ps.append(z["p_norm"])
    for r, h in zip(pg, C.holm(ps)): r["p_holm"] = float(h); r["candidate_not_certified"] = bool(h < 0.05 and r["p_emp"] <= 0.05)
    out["per_glyph"] = pg
    C.log("per-glyph candidates", [(r["glyph"], r["target"], r["mode"]) for r in pg if r["candidate_not_certified"]])

    # ---------------- gallows arm (Y.1)
    G1, G2 = e8[gi], t2
    tg = dict(L=Lidx, P=Pidx, C=st.alph["F2:cistercian"])
    gal = {}; hin = []
    for tname, tidx in tg.items():
        gal[tname] = dict(NN=full_test(st, {"T1": G1, "T2": G2}, "gal:" + tname, tidx, "NN", exclude=("F2:cistercian",)),
                          H=full_test(st, {"T1": G1, "T2": G2}, "gal:" + tname, tidx, "H", exclude=("F2:cistercian",)))
        for m in ("T1", "T2"):
            for f in FAMS: hin.append(((tname, m, f), gal[tname]["NN"][m]["fam"][f]["p_norm"]))
    hp = dict(zip([k for k, _ in hin], C.holm([p for _, p in hin])))
    gv = {}
    for tname in tg:
        res = gal[tname]["NN"]; r = {}
        for m, ok_pre, ok_a in (("T1", cp["gallows_T1_status"] == "PASS", ca and ca["gallows_T1_status"] == "PASS"),
                                ("T2", cp["gallows_T2_status"] == "PASS", ca and ca["gallows_T2_status"] == "PASS")):
            vp = rule_prereg(res, {(m, f): hp[(tname, m, f)] for f in FAMS}, [m]); va = rule_A(res, [m])
            r[m] = dict(prereg_rule=vp if ok_pre else ("UNCERTIFIED" if m == "T1" else "NOT_INTERPRETABLE"), prereg_rule_if_instrument_ignored=vp,
                        addendumA=va if ok_a else ("UNCERTIFIED" if m == "T1" else "NOT_INTERPRETABLE"), addendumA_if_instrument_ignored=va,
                        p_holm={f: hp[(tname, m, f)] for f in FAMS})
        gv[tname] = r
        C.log("gallows", tname, {m: (r[m]["prereg_rule"], r[m]["addendumA"], round(res[m]["T"], 3), res[m]["pooled_p_emp"],
                                     {f: round(res[m]["fam"][f]["d"], 2) for f in FAMS}) for m in ("T1", "T2")})
    out["gallows"] = {t: dict(NN=strip(v["NN"]), H=strip(v["H"])) for t, v in gal.items()}; out["gallows_verdict"] = gv
    # per-gallows best matches (T1, T2)
    out["gallows_best"] = [dict(glyph=n, **{"%s_%s" % (t, m): dict(sign=reg[int(tg[t][int(np.argmin(D[j, tg[t]]))])]["key"], D=float(D[j, tg[t]].min()))
                                           for t in tg for m, D in (("T1", G1), ("T2", G2))}) for j, n in enumerate(C.V_GALLOWS)]
    json.dump(out, open(C.OUT / "eval_166.json", "w"), indent=1, default=float); C.log("wrote eval_166.json")
    sheet(reg, vi, up, e8, Lidx, Pidx)

def sheet(reg, vi, up, e8, Lidx, Pidx):
    """contact sheet: Voynich glyph | best L (e8, oriented) | best P (e8, oriented)"""
    db = C.G["db"]; M = C.G["M"]; T = 64; rows = []
    for qi, i in enumerate(vi):
        tiles = [cv2.resize((~reg[i]["hi"]).astype(np.uint8) * 255, (T, T), interpolation=cv2.INTER_AREA)]
        for tidx in (Lidx, Pidx):
            j = int(tidx[int(np.argmin(e8[qi, tidx]))]); best = (1e9, 0)
            for m in C.t1_variants(reg[i]["hi"]):
                sh = C.Shape(m); hu, ch, dd = db.raw(sh, C.descriptor(sh)); c = M.combine(hu, ch, dd)[2].reshape(-1, 8)[j]
                if c.min() < best[0]: best = (float(c.min()), int(c.argmin()))
            tiles.append(cv2.resize((~C.orient(reg[j]["hi"], best[1])).astype(np.uint8) * 255, (T, T), interpolation=cv2.INTER_AREA))
        row = np.full((T + 6, 3 * (T + 6)), 255, np.uint8)
        for k, t in enumerate(tiles): row[3:3 + T, k * (T + 6) + 3:k * (T + 6) + 3 + T] = t
        rows.append(row)
    half = (len(rows) + 1) // 2; L = np.vstack(rows[:half]); R = np.vstack(rows[half:] + [np.full_like(rows[0], 255)] * (half - len(rows[half:])))
    cv2.imwrite(str(C.OUT / "best_matches.png"), np.hstack([L, np.full((L.shape[0], 20), 255, np.uint8), R]))

if __name__ == "__main__":
    main()
