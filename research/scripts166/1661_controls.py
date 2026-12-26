#!/usr/bin/env python3
"""Round 166 (Proposal Y) controls. No Voynich glyph is used as a query here.
Writes results166/controls_166.json (all gates) and results166/work/setup.json (metric constants, dedup lists).
Prereg: scripts166/PREREG166_PROPOSAL_Y_CIPHER_GLYPH_SHAPES.md
Usage: python3 scripts166/1661_controls.py [--quick]   (quick: 6 seeds per control, for smoke only)"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common166 as C                                                      # noqa: E402

QUICK = "--quick" in sys.argv
N_PC = 6 if QUICK else 30
N_NC = 6 if QUICK else 60
A_MAIN = 0.01 / 12; A_GAL = 0.01 / 18

def setup():
    reg = C.load_registry(); C.log("registry", len(reg))
    shp = C.build_db(reg); C.log("shapes", len(shp))
    db = C.DB(shp); C.log("DB built")
    C.G.update(db=db, shapes=shp, nsign=len(reg))
    f1 = np.array([i for i, s in enumerate(reg) if s["fam"] == "F1"])
    M = C.make_metric(db, f1, np.random.default_rng(166)); C.G["M"] = M
    desc = db.desc[0::8]
    edges = np.quantile(desc[f1, 4], [1 / 3, 2 / 3])
    st = C.Stats(reg, desc, edges)
    m48 = [shp[8 * i].mask for i in range(len(reg))]
    L = C.dedup(list(st.alph["lavinde1379"]), m48); P = C.dedup(list(st.alph["petrus1363"]), m48)
    C.log("dedup L %d -> %d, P %d -> %d" % (len(st.alph["lavinde1379"]), len(L), len(st.alph["petrus1363"]), len(P)))
    return reg, st, M, edges, np.array(L), np.array(P)

def main():
    reg, st, M, edges, Lidx, Pidx = setup()
    key = {s["key"]: i for i, s in enumerate(reg)}
    fams = ("F1", "F2", "F3")
    fam_sizes = {f: len(st.family(f)) for f in ("F1", "F2", "F3", "F4")}
    C.log("families", fam_sizes, {f: st.family(f) for f in ("F2", "F4")})
    json.dump(dict(metric=dict(m_hu=M.m_hu, m_ch=M.m_ch, m_str=M.m_str, s_k=M.s_k.tolist()), edges=edges.tolist(),
                   L=[reg[i]["key"] for i in Lidx], P=[reg[i]["key"] for i in Pidx], n_registry=len(reg), families=fam_sizes,
                   alphabets={f: st.family(f) for f in ("F1", "F2", "F3", "F4")}),
              open(C.WORK / "setup.json", "w"), indent=1)
    big = [a for f in ("F1", "F2") for a in st.family(f) if len(st.alph[a]) >= 27]
    anyq = big + [a for a in st.family("F3") if len(st.alph[a]) >= 27]
    plain = {}
    def plain_rows(idxs, t2=False):
        need = [i for i in idxs if (i, t2) not in plain]
        jobs = [C.t1_variants(reg[i]["hi"]) + (C.t2_variants(reg[i]["hi"]) if t2 else []) for i in need]
        for i, r in zip(need, C.run_queries(jobs)): plain[(i, t2)] = r
        up = np.array([plain[(i, t2)][0] for i in idxs]); e8 = np.array([plain[(i, t2)][1] for i in idxs])
        return up, e8
    res = {}

    # ---------------- PC-ROTATED-COPY (+ PC-8-COPY on the first 8 copies, + PC-PARTIAL)
    rows = []; rows8 = []; rowsP = {0.5: [], 0.25: []}
    for s in range(N_PC):
        rng = np.random.default_rng(16600 + s)
        X = big[int(rng.integers(len(big)))]; q = rng.choice(st.alph[X], 27, replace=False)
        copies = [C.jitter_copy(reg[i]["hi"], rng)[0] for i in q]
        R = C.run_queries([C.t1_variants(m) for m in copies]); up = np.array([r[0] for r in R]); e8 = np.array([r[1] for r in R])
        t = st.alph[X]
        r = C.set_test(st, {"e8": e8}, "pc:" + X, t, fams, exclude=(X,))
        rows.append(dict(seed=16600 + s, source=X, detect=C.detect(r["e8"], alpha=A_MAIN), e8=r["e8"]))
        r8 = C.set_test(st, {"e8": e8[:8]}, "pc:" + X, t, fams, exclude=(X,), stat="NN")
        rows8.append(dict(seed=16600 + s, source=X, detect=C.detect(r8["e8"], alpha=A_GAL), e8=r8["e8"]))
        for frac in (0.5, 0.25):
            nc = int(round(27 * frac)); Y = [a for a in big if a != X][int(rng.integers(len(big) - 1))]
            fq = rng.choice(st.alph[Y], 27 - nc, replace=False); fu, fe = plain_rows(list(fq))
            e8p = np.vstack([e8[:nc], fe])
            rp = C.set_test(st, {"e8": e8p}, "pc:" + X, t, fams, exclude=(X, Y))
            rowsP[frac].append(dict(seed=16600 + s, source=X, filler=Y, n_copy=nc, detect=C.detect(rp["e8"], alpha=A_MAIN), e8=rp["e8"]))
        C.log("PC seed", s, X, rows[-1]["detect"], rows8[-1]["detect"], [rowsP[f][-1]["detect"] for f in rowsP],
              {f: round(rows[-1]["e8"][f]["d"], 2) for f in fams})
    res["PC_ROTATED_COPY"] = dict(power=float(np.mean([r["detect"] for r in rows])), gate=0.90, rows=rows)
    res["PC_8_COPY"] = dict(power=float(np.mean([r["detect"] for r in rows8])), gate=0.80, rows=rows8)
    res["PC_PARTIAL"] = {str(f): dict(power=float(np.mean([r["detect"] for r in v])), rows=v) for f, v in rowsP.items()}

    # ---------------- PC-CROSSFONT (Latin lowercase, font A copies vs font B)
    fonts = [a for a in st.family("F4") if a.startswith("F4:") and any(reg[i].get("letter") == "a" for i in st.alph[a])
             and a not in ("F4:bastarda_ljs174",) and not any(x in a for x in ("Unifraktur", "Grenze", "Texturina", "Pirata", "Fruktur"))]
    lc = lambda a: np.array([i for i in st.alph[a] if (reg[i].get("letter") or "") in "abcdefghijklmnopqrstuvwxyz" and len(reg[i].get("letter") or "") == 1])
    rows = []
    for s in range(N_PC):
        rng = np.random.default_rng(16650 + s)
        A, B = rng.choice(fonts, 2, replace=False); qa = lc(A); tb = lc(B)
        copies = [C.jitter_copy(reg[i]["hi"], rng)[0] for i in qa]
        R = C.run_queries([C.t1_variants(m) for m in copies]); e8 = np.array([r[1] for r in R])
        r = C.set_test(st, {"e8": e8}, "xf:" + B, tb, fams)
        rows.append(dict(seed=16650 + s, font_query=A, font_target=B, detect=C.detect(r["e8"], alpha=A_MAIN), e8=r["e8"]))
        C.log("XF seed", s, A, B, rows[-1]["detect"], {f: round(r["e8"][f]["d"], 2) for f in fams})
    res["PC_CROSSFONT"] = dict(power=float(np.mean([r["detect"] for r in rows])), gate=0.80, fonts=fonts, rows=rows)

    # ---------------- NC-PAIRS (main; up + e8) and NC-PAIRS-T2 (gallows; NN, 8 signs, Tier 2)
    rows = []; rowsT2 = []
    tgt_pool = [a for f in ("F1", "F2") for a in st.family(f)]
    for s in range(N_NC):
        rng = np.random.default_rng(16700 + s)
        Y = anyq[int(rng.integers(len(anyq)))]; Z = [a for a in tgt_pool if a != Y][int(rng.integers(len(tgt_pool) - 1))]
        q = list(rng.choice(st.alph[Y], 27, replace=False)); up, e8 = plain_rows(q)
        r = C.set_test(st, {"up": up, "e8": e8}, "nc:" + Z, st.alph[Z], fams, exclude=(Y, Z))
        rows.append(dict(seed=16700 + s, query=Y, target=Z, detect=bool(C.detect(r["up"], alpha=A_MAIN) or C.detect(r["e8"], alpha=A_MAIN)), res=r))
        q8 = q[:8]; _, e8t2 = plain_rows(q8, t2=True)
        r2 = C.set_test(st, {"t2": e8t2}, "nc:" + Z, st.alph[Z], fams, exclude=(Y, Z), stat="NN")
        rowsT2.append(dict(seed=16700 + s, query=Y, target=Z, detect=C.detect(r2["t2"], alpha=A_GAL), res=r2))
        C.log("NC seed", s, Y, Z, rows[-1]["detect"], rowsT2[-1]["detect"])
    res["NC_PAIRS"] = dict(fpr=float(np.mean([r["detect"] for r in rows])), gate=0.05, rows=rows)
    res["NC_PAIRS_T2"] = dict(fpr=float(np.mean([r["detect"] for r in rowsT2])), gate=0.05, rows=rowsT2)

    # ---------------- PC-CURSIVE (Bastarda LJS 174 vs one textura font, Tier 2, NN)
    bast = st.alph["F4:bastarda_ljs174"]; norm_l = lambda l: {"d_round": "d", "r_normal": "r", "s_round": "s"}.get(l, l)
    letters = sorted({norm_l(reg[i]["letter"]) for i in bast})
    _ = plain_rows(list(bast), t2=True)
    tex_fonts = [a for a in st.family("F4") if any(x in a for x in ("Unifraktur", "Grenze", "Texturina")) and "Cook" not in a]
    rows = []
    for s in range(N_PC):
        rng = np.random.default_rng(16680 + s)
        q = [int(rng.choice([i for i in bast if norm_l(reg[i]["letter"]) == l])) for l in letters]
        TF = tex_fonts[int(rng.integers(len(tex_fonts)))]
        tgt = np.array([[i for i in st.alph[TF] if reg[i].get("letter") == l][0] for l in letters if any(reg[i].get("letter") == l for i in st.alph[TF])])
        _, e8t2 = plain_rows(q, t2=True)
        r = C.set_test(st, {"t2": e8t2}, "cur:" + TF, tgt, fams, stat="NN")
        rows.append(dict(seed=16680 + s, target_font=TF, n_target=int(len(tgt)), detect=C.detect(r["t2"], alpha=A_GAL), res=r))
        C.log("CUR seed", s, TF, len(tgt), rows[-1]["detect"], {f: round(r["t2"][f]["d"], 2) for f in fams})
    res["PC_CURSIVE"] = dict(power=float(np.mean([r["detect"] for r in rows])), gate=0.80, textura_fonts=tex_fonts, letters=letters, rows=rows)

    # ---------------- NC-TARGET (every F1/F2 alphabet as query vs L and vs P)
    nt = {}
    for tname, tidx in (("L", Lidx), ("P", Pidx)):
        rr = []
        for a in big:
            rng = np.random.default_rng(C._seed("nct", a)); q = list(rng.choice(st.alph[a], 27, replace=False)); up, e8 = plain_rows(q)
            r = C.set_test(st, {"up": up, "e8": e8}, "target:" + tname, tidx, fams, exclude=(a,))
            rr.append(dict(query=a, detect=bool(C.detect(r["up"], alpha=A_MAIN) or C.detect(r["e8"], alpha=A_MAIN)),
                           d_up={f: r["up"][f]["d"] for f in fams}, d_e8={f: r["e8"][f]["d"] for f in fams}, res=r))
        nt[tname] = dict(rate=float(np.mean([r["detect"] for r in rr])), n=len(rr), rows=rr)
        C.log("NC-TARGET", tname, nt[tname]["rate"])
    res["NC_TARGET"] = nt

    g = dict(PC_ROTATED_COPY=res["PC_ROTATED_COPY"]["power"] >= 0.90, PC_CROSSFONT=res["PC_CROSSFONT"]["power"] >= 0.80,
             NC_PAIRS=res["NC_PAIRS"]["fpr"] <= 0.05, PC_8_COPY=res["PC_8_COPY"]["power"] >= 0.80,
             PC_CURSIVE=res["PC_CURSIVE"]["power"] >= 0.80, NC_PAIRS_T2=res["NC_PAIRS_T2"]["fpr"] <= 0.05)
    main_ok = g["PC_ROTATED_COPY"] and g["PC_CROSSFONT"] and g["NC_PAIRS"]
    status = "PASS" if main_ok else ("INSTRUMENT_BLIND" if not (g["PC_ROTATED_COPY"] and g["PC_CROSSFONT"]) else "INSTRUMENT_NONSPECIFIC")
    out = dict(round=166, quick=QUICK, gates=g, main_status=status,
               gallows_T1_status="PASS" if (g["PC_8_COPY"] and g["NC_PAIRS"]) else "UNCERTIFIED",
               gallows_T2_status="PASS" if (g["PC_CURSIVE"] and g["NC_PAIRS_T2"]) else "NOT_INTERPRETABLE",
               summary={k: (v.get("power", v.get("fpr")) if isinstance(v, dict) and ("power" in v or "fpr" in v) else None) for k, v in res.items()},
               nc_target_rate={k: v["rate"] for k, v in nt.items()}, results=res)
    fn = C.OUT / ("controls_166_quick.json" if QUICK else "controls_166.json")
    json.dump(out, open(fn, "w"), indent=1, default=float); C.log("wrote", fn, g, status)

if __name__ == "__main__":
    main()
