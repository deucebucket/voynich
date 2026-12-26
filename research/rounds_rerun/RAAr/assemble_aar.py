#!/usr/bin/env python3
"""Assemble rerun AAr: read results_aar/work/*.jsonl and the plans, apply the prereg's gates and decision rules,
write results_aar/eval_aar.json (lib_r10 schema) and print the report tables (results_aar/tables_aar.md)."""
import collections
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
sys.path.insert(0, str(BASE))
from lib_r10 import nulls as N, results as W, controls as K  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

WORK = BASE / "results_aar" / "work"
OUT = BASE / "results_aar" / "eval_aar.json"
TAB = BASE / "results_aar" / "tables_aar.md"
TIDS = ("zl", "it", "rf")
HANDS = ("1", "2", "3")
METRICS = ("nwce_pp", "wo_res1", "wo_res2")
DIRS = {"nwce_pp": "less", "wo_res1": "greater", "wo_res2": "greater"}
LANG5 = ("latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted")
CONTROLS = LANG5 + ("timm_generated", "voynich_shuffled")
PLANT_F = (0.02, 0.05, 0.10, 0.20, 0.40, 1.0)
PLANT_Q = (0.0, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16)
AA_SHIFT = 0.0054          # AA's Hand 3 claim: z -3.677 x sd 0.00146
R121_GLOBAL = 1.0754


def load(name):
    rows = {}
    p = WORK / f"{name}.jsonl"
    if p.exists():
        for line in open(p):
            if line.strip():
                r = json.loads(line)
                rows[tuple(r["job"])] = r["res"]
    return rows


def rms(x):
    x = np.asarray(x, float)
    return float(np.sqrt(np.mean(x ** 2)))


def yard(pairs, m):
    a = [p["a"][m] for p in pairs]
    b = [p["b"][m] for p in pairs]
    return float(np.mean(b)), rms(np.array(a) - np.array(b))


def cell(tid, stratum, stat, rec, n_items, kind):
    c = {"transcription": tid, "carving": "glyph", "spaces": "split", "view": "running", "stratum": stratum,
         "statistic": stat, "n_items": n_items}
    c.update(rec)
    c["null_kind"] = kind
    return c


def q_stat(ms, m):
    v = np.array([x[m] for x in ms], float)
    return float(np.sum((v - v.mean()) ** 2))


def wilson(k, n):
    from lib_r10 import power as P
    return P.wilson(k, n)


def main():
    M, C, PW = load("main"), load("ctrl"), load("power")
    plans = {t: json.loads((WORK / f"plan_{t}.json").read_text()) for t in TIDS}
    G = GateSet("AAr")
    cells, extra, tables = [], {"arm1": {}, "g_hand": {}, "int_robust": {}, "r121": {}, "controls": {}}, []
    holm_idx = []

    for tid in TIDS:
        P = plans[tid]
        full = {h: M[("full", tid, h)] for h in HANDS}
        ntok = {h: P["hands"][h]["total_tokens"] for h in HANDS}
        # ---------- arm 1 and G-HAND
        sp = {h: [M[("split", tid, h, i)] for i in range(200)] for h in HANDS}
        gp = {h: [M[("global", tid, h, i)] for i in range(200)] for h in HANDS}
        a1, gh = {}, {}
        for h in HANDS:
            halves = [x["a"] for x in sp[h]] + [x["b"] for x in sp[h]]
            a1[h], gh[h] = {}, {}
            for m in METRICS:
                t_h, sd_h = yard(sp[h], m)
                hm = float(np.mean([x[m] for x in halves]))
                tg, sdg = yard(gp[h], m)
                a1[h][m] = {"target": t_h, "sd": sd_h, "full": full[h]["c10"][m],
                            "z_full_own_aa_gate": (full[h]["c10"][m] - t_h) / sd_h, "half_mean": hm,
                            "half_sd": float(np.std([x[m] for x in halves], ddof=1)),
                            "half_values": [x[m] for x in halves]}
                gh[h][m] = {"T_g": tg, "sd_g": sdg, "half_mean": hm, "z": (hm - tg) / sdg,
                            "global_a": [x["a"][m] for x in gp[h]], "global_b": [x["b"][m] for x in gp[h]]}
            gh[h]["C10+_holds"] = bool(abs(gh[h]["wo_res1"]["z"]) <= 2 and abs(gh[h]["wo_res2"]["z"]) <= 2)
            gh[h]["C10_holds"] = bool(abs(gh[h]["nwce_pp"]["z"]) <= 2)
            gh[h]["split_tol"] = P["hands"][h]["tol"]
            gh[h]["split_doublings"] = P["hands"][h]["doublings"]
            gh[h]["global_tol"] = P["global"][h]["tol_final"]
        cross = {}
        for h in HANDS:
            for g in HANDS:
                cross[f"H{h}_on_H{g}"] = {m: (a1[h][m]["half_mean"] - a1[g][m]["target"]) / a1[g][m]["sd"] for m in METRICS}
        extra["arm1"][tid] = {"hands": a1, "cross_hand_z": cross}
        extra["g_hand"][tid] = gh
        # ---------- G-PRESENT cells
        n_pres = 1000 if tid == "zl" else 200
        for h in HANDS:
            draws = []
            for k0 in range(0, n_pres, 50):
                draws += M[("present", tid, h, k0, min(n_pres, k0 + 50))]["draws"]
            for m in METRICS:
                rec = N.summarize(full[h]["c10"][m], [d[m] for d in draws], DIRS[m],
                                  "constrained_shuffle", 50000 if m != "nwce_pp" else 60000, min_draws=200)
                c = cell(tid, f"hand={h}", f"present_{m}", rec, ntok[h], "constrained_shuffle")
                if tid == "zl":
                    c["controls"] = {}
                    holm_idx.append(len(cells))
                cells.append(c)
        # ---------- G-INT
        for d in ("int_all", "int_b"):
            n_perm = 1000 if tid == "zl" else 200
            real = M[(d, tid, -1)]["m"]
            perms = [M[(d, tid, i)]["m"] for i in range(n_perm)]
            ng = len(real)
            for m in METRICS:
                rec = N.summarize(q_stat(real, m), [q_stat(x, m) for x in perms], "greater", "label_permutation",
                                  0, min_draws=200)
                rec["group_values"] = [x[m] for x in real]
                devs = {}
                for gi in range(ng):
                    others = [j for j in range(ng) if j != gi]
                    obs = real[gi][m] - np.mean([real[j][m] for j in others])
                    dr = [x[gi][m] - np.mean([x[j][m] for j in others]) for x in perms]
                    devs[f"group{gi}"] = {"observed": float(obs), "p_two_sided": N.empirical_p(obs, dr, "two-sided")}
                rec["deviations"] = devs
                if tid == "zl":
                    c = cell(tid, "hands1-3" if d == "int_all" else "currierB_hands2-3", f"{d}_Q_{m}", rec,
                             sum(ntok.values()), "label_permutation")
                    c["controls"] = {}
                    holm_idx.append(len(cells))
                    cells.append(c)
                else:
                    extra["int_robust"].setdefault(tid, {})[f"{d}_{m}"] = rec
        # ---------- R121 cells
        r121 = {}
        for h in HANDS:
            r = full[h]["r121"]
            rec = N.summarize(r["_obs_turn"], r["_null_turn"], "greater", "within_stratum_page_permutation", 150,
                              min_draws=200)
            rec["turn_whole"] = r["turn_whole"]
            rec["n_turns"] = r["n_turns"]
            rec["turn_p_original_function"] = r["turn_p"]
            rec["facing"] = {k: r[k] for k in ("n_facings", "facing_whole", "facing_z", "facing_p")}
            r121[h] = r
            c = cell(tid, f"hand={h}", "r121_turn_pair_rate", rec, ntok[h], "within_stratum_page_permutation")
            if tid == "zl":
                c["controls"] = {}
                holm_idx.append(len(cells))
            cells.append(c)
        # heterogeneity
        e = np.array([r121[h]["turn_whole"] - 1 for h in HANDS])
        se = np.array([np.std(r121[h]["_null_turn"]) / np.mean(r121[h]["_null_turn"]) for h in HANDS])
        w = 1 / se ** 2
        ebar = float(np.sum(w * e) / np.sum(w))
        Qh = float(np.sum(w * (e - ebar) ** 2))
        p_het = math.exp(-Qh / 2)          # chi-square sf, df = 2
        extra["r121"][tid] = {"excess": e.tolist(), "se": se.tolist(), "pooled_excess": ebar, "Q": Qh, "df": 2,
                              "p_parametric": p_het,
                              "aa_joint_gate": {h: None for h in HANDS}}
        if tid == "zl":
            het_p = p_het

    # ---------- Holm over the 19 ZL p-values
    fam_p = [cells[i]["p_emp"] for i in holm_idx] + [het_p]
    adj = N.holm(fam_p)
    for i, a in zip(holm_idx, adj[:-1]):
        cells[i]["p_holm"], cells[i]["holm_family_size"] = a, len(fam_p)
    extra["r121"]["zl"]["p_holm"] = adj[-1]
    extra["holm"] = {"family_size": len(fam_p), "alpha": 0.05, "members": [
        f"{cells[i]['transcription']}/{cells[i]['stratum']}/{cells[i]['statistic']}" for i in holm_idx] + ["zl/H-R121"]}
    for tid in TIDS:
        for h in HANDS:
            c = next(c for c in cells if c["transcription"] == tid and c["stratum"] == f"hand={h}"
                     and c["statistic"] == "r121_turn_pair_rate")
            ph = c.get("p_holm") if tid == "zl" else None
            extra["r121"][tid]["aa_joint_gate"][h] = {"turn_whole": c["turn_whole"], "p_emp": c["p_emp"],
                                                      "p_holm": ph, "met": bool(c["turn_whole"] >= 1.05 and ph is not None and ph < 0.01)}

    # ---------- controls (ZL)
    ctl = extra["controls"]
    V = {h: next(c for c in cells if c["transcription"] == "zl" and c["stratum"] == f"hand={h}"
                 and c["statistic"] == "present_wo_res1") for h in HANDS}
    for name in CONTROLS:
        for h in HANDS:
            draws = []
            for k0 in range(0, 200, 50):
                draws += C[("c_present_null", name, h, k0, k0 + 50)]["draws"]
            vals = [C[("c_present", name, h, s)]["c10"] for s in range(30)]
            nm = {m: (float(np.mean([d[m] for d in draws])), float(np.std([d[m] for d in draws], ddof=1))) for m in METRICS}
            z = {m: [(v[m] - nm[m][0]) / nm[m][1] for v in vals] for m in METRICS}
            rec_store = {}
            for m in METRICS:
                rec = N.summarize(vals[0][m], [d[m] for d in draws], DIRS[m], "constrained_shuffle", 50000, min_draws=200)
                rec_store[m] = rec
                cz = next(c for c in cells if c["transcription"] == "zl" and c["stratum"] == f"hand={h}"
                          and c["statistic"] == f"present_{m}")
                cz["controls"][name] = rec
            row = {"z_per_seed": z, "null": nm}
            if name in LANG5:
                k = sum(1 for x in z["wo_res1"] if x >= 3)
                row["pc_count"] = k
                G.record(f"PC-PRESENT {name} hand {h}", k >= 27, value=k, threshold="z(wo_res1) >= 3 in >= 27/30",
                         run=f"zl/hand={h}")
            elif name == "voynich_shuffled":
                k = sum(1 for s in range(30) if any(abs(z[m][s]) >= 3 for m in METRICS))
                row["nc_count"] = k
                G.record(f"NC-PRESENT shuffled hand {h}", k <= 3, value=k, threshold="any |z| >= 3 in <= 3/30",
                         run=f"zl/hand={h}")
            else:
                row["reference_only"] = True
            ctl.setdefault("present", {}).setdefault(name, {})[h] = row
            # NC-HAND
            pairs = [C[("c_hand_global", name, h, i)] for i in range(200)]
            yd = {m: yard(pairs, m) for m in METRICS}
            fails, zs = 0, []
            for s in range(30):
                halves = C[("c_hand_seed", name, h, s)]["halves"]
                zz = {m: (float(np.mean([x[m] for x in halves])) - yd[m][0]) / yd[m][1] for m in METRICS}
                zs.append(zz)
                fails += int(abs(zz["wo_res1"]) > 2 or abs(zz["wo_res2"]) > 2 or abs(zz["nwce_pp"]) > 2)
            G.record(f"NC-HAND {name} hand {h}", fails <= 3, value=fails, threshold="G-HAND fails in <= 3/30",
                     run=f"zl/pseudo-hand={h}")
            ctl.setdefault("hand", {}).setdefault(name, {})[h] = {"fails": fails, "z_per_seed": zs,
                                                                   "yardstick": {m: list(yd[m]) for m in METRICS}}
            # R121 NC / INV
            rr = [C[("c_r121", name, h, s)] for s in range(30)]
            if name == "voynich_shuffled":
                vt = next(c for c in cells if c["transcription"] == "zl" and c["stratum"] == f"hand={h}"
                          and c["statistic"] == "r121_turn_pair_rate")["turn_whole"]
                k = sum(1 for r in rr if abs(r["turn_whole"] - vt) <= 1e-12)
                G.record(f"INV-R121 shuffled hand {h}", k == 30, value=k, threshold="30/30 identical",
                         run=f"zl/hand={h}")
            else:
                k = sum(1 for r in rr if r["turn_p"] < 0.05)
                G.record(f"NC-R121 {name} hand {h}", k <= 5, value=k, threshold="turn_p < 0.05 in <= 5/30",
                         run=f"zl/hand={h}")
            ctl.setdefault("r121", {}).setdefault(name, {})[h] = {"count": k, "turn_whole": [r["turn_whole"] for r in rr],
                                                                   "turn_p": [r["turn_p"] for r in rr]}
        # NC-INT
        for skel, d in (("H123", "int_all"), ("B23", "int_b")):
            perms = [C[("c_int", name, skel, 0, i)]["m"] for i in range(200)]
            reals = [C[("c_int", name, skel, s, -1)]["m"] for s in range(30)]
            for m in METRICS:
                nullq = [q_stat(x, m) for x in perms]
                ps = [N.empirical_p(q_stat(r, m), nullq, "greater") for r in reals]
                k = sum(1 for p in ps if p < 0.05)
                G.record(f"NC-INT {d} {name} {m}", k <= 5, value=k, threshold="p < 0.05 in <= 5/30", run=f"zl/{skel}")
                ctl.setdefault("int", {}).setdefault(name, {})[f"{d}_{m}"] = {"count": k, "p": ps}
                cz = next(c for c in cells if c["transcription"] == "zl" and c["statistic"] == f"{d}_Q_{m}")
                cz["controls"][name] = N.summarize(q_stat(reals[0], m), nullq, "greater", "label_permutation", 0,
                                                   min_draws=200)
    # control records on INT cells are label permutations with 200 draws (prereg): mark kind accordingly
    for c in cells:
        for name, rec in (c.get("controls") or {}).items():
            if rec.get("null_kind") == "label_permutation":
                rec["null_kind"] = "control_page_permutation_200"
    # R121 cell controls: seed-0 control turn means are not stored with draws (200-perm runs); leave empty

    # ---------- power (ZL)
    pw = {"c10": {}, "r121": {}}
    zl_int = {m: next(c for c in cells if c["transcription"] == "zl" and c["statistic"] == f"int_all_Q_{m}") for m in METRICS}
    q95 = {m: float(np.quantile(zl_int[m]["null_values"], 0.95)) for m in METRICS}
    zl_full = {h: M[("full", "zl", h)]["c10"] for h in HANDS}
    ghz = extra["g_hand"]["zl"]
    for h in HANDS:
        rows = {}
        for f in PLANT_F:
            det_int = {m: 0 for m in METRICS}
            det_hand_c10p = det_hand_c10 = 0
            shifts = []
            for s in range(30):
                r = PW[("p_c10", h, f, s)]
                shifts.append(r["full"]["wo_res1"] - zl_full[h]["wo_res1"])
                for m in METRICS:
                    vals = [r["full"][m] if g == h else zl_full[g][m] for g in HANDS]
                    v = np.array(vals)
                    det_int[m] += int(float(np.sum((v - v.mean()) ** 2)) > q95[m])
                zz = {m: (float(np.mean([x[m] for x in r["halves"]])) - ghz[h][m]["T_g"]) / ghz[h][m]["sd_g"] for m in METRICS}
                det_hand_c10p += int(abs(zz["wo_res1"]) > 2 or abs(zz["wo_res2"]) > 2)
                det_hand_c10 += int(abs(zz["nwce_pp"]) > 2)
            rows[str(f)] = {"mean_shift_wo_res1": float(np.mean(shifts)), "int_detect": {m: det_int[m] / 30 for m in METRICS},
                            "hand_detect_c10plus": det_hand_c10p / 30, "hand_detect_c10": det_hand_c10 / 30, "n_seeds": 30}
        pw["c10"][h] = rows
        G.record(f"P-HAND C10+ hand {h}", rows["1.0"]["hand_detect_c10plus"] >= 0.9,
                 value=rows["1.0"]["hand_detect_c10plus"], threshold=">= 0.90 at f = 1.0", run=f"zl/hand={h}")
        G.record(f"P-HAND C10 hand {h}", rows["1.0"]["hand_detect_c10"] >= 0.9,
                 value=rows["1.0"]["hand_detect_c10"], threshold=">= 0.90 at f = 1.0", run=f"zl/hand={h}")
        fs = [f for f in PLANT_F if abs(rows[str(f)]["mean_shift_wo_res1"]) >= AA_SHIFT]
        f_aa = fs[0] if fs else None
        val = rows[str(f_aa)]["int_detect"]["wo_res1"] if f_aa is not None else None
        G.record(f"P-INT hand {h}", bool(val is not None and val >= 0.9), value={"f": f_aa, "detect": val},
                 threshold=">= 0.90 at smallest f with mean |shift| >= 0.0054", run=f"zl/hand={h}")
        rr = {}
        for q in PLANT_Q:
            res = [PW[("p_r121", h, q, s)] for s in range(30)]
            rr[str(q)] = {"detect": sum(1 for r in res if r["turn_p"] < 0.05) / 30,
                          "median_turn_whole": float(np.median([r["turn_whole"] for r in res])),
                          "turn_whole": [r["turn_whole"] for r in res], "n_seeds": 30}
        pw["r121"][h] = rr
        G.record(f"P-R121 FP q=0 hand {h}", rr["0.0"]["detect"] * 30 <= 5, value=rr["0.0"]["detect"],
                 threshold="<= 5/30 at q = 0", run=f"zl/hand={h}")
        qs = [q for q in PLANT_Q if q > 0 and rr[str(q)]["median_turn_whole"] >= R121_GLOBAL]
        q_g = qs[0] if qs else None
        val = rr[str(q_g)]["detect"] if q_g is not None else None
        G.record(f"P-R121 hand {h}", bool(val is not None and val >= 0.9), value={"q": q_g, "detect": val},
                 threshold=">= 0.90 at smallest q with median turn_whole >= 1.0754", run=f"zl/hand={h}")

    verdict = G.verdict()
    gates_by = {g: v["passed"] for g, v in verdict["gates"].items()}
    extra["verdicts"] = decide(cells, extra, gates_by)
    doc = W.document("AAr", "rounds_rerun/RAAr/PREREG_AAR_C10_PER_HAND.md", cells,
                     config={"transcriptions": TIDS, "hands": HANDS, "metrics": METRICS, "n_splits": 200,
                             "n_global_pairs": 200, "n_present": {"zl": 1000, "it": 200, "rf": 200},
                             "n_perm": {"zl": 1000, "it": 200, "rf": 200}, "r121_n_perm": 1000},
                     power=pw, gates=verdict, extra=extra,
                     notes=["IT / RF interaction permutations (200, robustness) are in int_robust, not cells.",
                            "Control records on interaction cells hold 200 control permutations (prereg)."])
    OUT.unlink(missing_ok=True) if "--overwrite" in sys.argv else None
    W.write(OUT, doc)
    print("wrote", OUT)


def decide(cells, extra, gates):
    def g(prefix):
        ks = [k for k in gates if k.startswith(prefix)]
        return all(gates[k] for k in ks) and bool(ks)
    out = {}
    zl = extra["g_hand"]["zl"]
    hold = {h: zl[h]["C10+_holds"] for h in HANDS}
    hold10 = {h: zl[h]["C10_holds"] for h in HANDS}
    rob = {t: {h: extra["g_hand"][t][h]["C10+_holds"] for h in HANDS} for t in ("it", "rf")}
    rob10 = {t: {h: extra["g_hand"][t][h]["C10_holds"] for h in HANDS} for t in ("it", "rf")}
    int_sig = {}
    for m in METRICS:
        for d in ("int_all", "int_b"):
            c = next(c for c in cells if c["transcription"] == "zl" and c["statistic"] == f"{d}_Q_{m}")
            rep = all(extra["int_robust"][t][f"{d}_{m}"]["p_emp"] < 0.05 for t in ("it", "rf"))
            int_sig[f"{d}_{m}"] = {"p_emp": c["p_emp"], "p_holm": c["p_holm"], "holm_sig": c["p_holm"] < 0.05,
                                   "replicated_it_rf": rep}
    ctrl_hand = g("NC-HAND")
    for label, hd, rb, mets, ph in (("C10+", hold, rob, ("wo_res1", "wo_res2"), "P-HAND C10+"),
                                    ("C10", hold10, rob10, ("nwce_pp",), "P-HAND C10 ")):
        p_hand = g(ph)
        ks = [k for k in gates if k.startswith("NC-INT") and any(k.endswith(m) for m in mets)]
        ctrl_int = bool(ks) and all(gates[k] for k in ks)
        p_int = g("P-INT")
        sig = [k for k, v in int_sig.items() if any(k.endswith(m) for m in mets) and v["holm_sig"]]
        sig_rep = [k for k in sig if int_sig[k]["replicated_it_rf"]]
        fails = [h for h in HANDS if not hd[h]]
        if not p_hand or not ctrl_hand:
            v = "BLIND"
        elif fails and all(not rb[t][h] for t in ("it", "rf") for h in fails):
            v = "REPLICATES"
        elif fails:
            v = "NARROWER (ZL hand failure not replicated in IT and RF)"
        elif sig_rep and ctrl_int:
            v = "NARROWER (holds in every hand; hands differ in level)"
        elif not ctrl_int:
            v = "DOES_NOT_REPLICATE (holds in every hand; interaction arm BLIND on its controls)"
        elif not p_int:
            v = "NARROWER (holds in every hand; no detected difference, but underpowered at AA's effect size)"
        else:
            v = "DOES_NOT_REPLICATE"
        out[label] = {"verdict": v, "holds_zl": hd, "holds_it": rb["it"], "holds_rf": rb["rf"], "int": {k: int_sig[k] for k in int_sig if any(k.endswith(m) for m in mets)},
                      "gates": {"P-HAND": p_hand, "NC-HAND": ctrl_hand, "NC-INT": ctrl_int, "P-INT": p_int}}
    # R121
    rz = {h: next(c for c in cells if c["transcription"] == "zl" and c["stratum"] == f"hand={h}"
                  and c["statistic"] == "r121_turn_pair_rate") for h in HANDS}
    sig = {h: rz[h]["p_holm"] < 0.05 for h in HANDS}
    powered = {h: gates.get(f"P-R121 hand {h}", False) for h in HANDS}
    het = extra["r121"]["zl"]["p_holm"] < 0.05
    ctrl = g("NC-R121") and g("INV-R121") and g("P-R121 FP")
    if not ctrl:
        v = "BLIND"
    elif sig["3"] and het and any((not sig[h]) and powered[h] for h in ("1", "2")):
        v = "REPLICATES"
    elif (not het) or all(not powered[h] for h in HANDS if not sig[h]):
        v = "DOES_NOT_REPLICATE"
    else:
        v = "NARROWER"
    out["R121"] = {"verdict": v, "holm_sig": sig, "powered": powered, "heterogeneity_holm_sig": het}
    return out


if __name__ == "__main__":
    main()
