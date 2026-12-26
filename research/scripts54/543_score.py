#!/usr/bin/env python3
"""Round 54 scoring (prereg scripts54/PREREG54_WORD_SOURCE.md); round-53 protocol (534_score.py).

Per half: Voynich value, sd_V from 20 page halvings, simulator mean/sd over seeds 0-9, z, reproduce
if |z| <= 2, D = RMS |z| capped at 10 over M1-M23. Selection on FIT among the 9 round-54 settings;
headline its EVAL count vs round-53 LG_grille. Comparison rows LG_grille and grille_cell_EO from
results53. Full corpus for the seven G54 sources. Reproducibility check against results53, negative
controls, planted-target positive control, G3 separability, LES diagnostic.
Writes results54/scores.json and results54/tables.md.
"""
import sys, json, math, pathlib, collections
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common54 as K  # noqa: E402
import sim54 as M  # noqa: E402

C = K.C
B = K.BASE
S53 = C._load("score53", B / "scripts53" / "534_score.py")
MET, X, Y, ALL, IDX = S53.MET, S53.X, S53.Y, S53.ALL, S53.IDX
LABELS = S53.LABELS
NEW = [s[0] for s in M.SETTINGS]
NAMES = NEW + M.COMPARE
WORD = ["h2", "ttr", "hapax", "zipf", "dbl_ratio"]
CTL = ["latin_bede", "italian_dante", "timm"]
TRAIN, TEST = range(0, 7), range(7, 10)
vec, score, pack, J, jl = S53.vec, S53.score, S53.pack, S53.J, S53.jl


def main():
    full = {tuple(r["job"]): r for r in jl(K.RES / "fingerprints.jsonl")}
    sps = jl(K.RES / "splits.jsonl")
    f53 = {tuple(r["job"]): r for r in jl(B / "results53" / "fingerprints.jsonl")}
    s53 = json.load(open(B / "results53" / "scores.json"))
    get = lambda n, s, h: full[("sim", n, s, h, None)] if n in NEW else f53[("sim", n, s, h, None)]
    V, sdV, data = {}, {}, {}
    repro = {}
    for h in ("eval", "fit"):
        V[h] = vec(full[("voy", "voynich", 0, h, None)])
        D_ = np.array([vec(r["A"]) - vec(r["B"]) for r in sps if r["job"][0] == "voy" and r["job"][3] == h])
        sdV[h] = np.nanstd(D_, axis=0, ddof=1) / 2
        v53 = np.array([np.nan if s53["voynich"][h][k] is None else s53["voynich"][h][k] for k in ALL])
        sd53 = np.array([np.nan if s53["sd_voynich_split"][h][k] is None else s53["sd_voynich_split"][h][k] for k in ALL])
        repro[h] = {"max_abs_diff_value": float(np.nanmax(np.abs(V[h] - v53))),
                    "max_abs_diff_sd": float(np.nanmax(np.abs(sdV[h] - sd53)))}
        data[h] = {n: np.array([vec(get(n, s, h)) for s in range(10)]) for n in NAMES}
    rows = {h: {n: score(V[h], sdV[h], data[h][n]) for n in NAMES} for h in ("eval", "fit")}
    order = {h: sorted(NAMES, key=lambda n: (-rows[h][n]["n_rep"], rows[h][n]["D"])) for h in rows}
    best = [n for n in order["fit"] if n in NEW][0]
    hb, hg = rows["eval"][best]["n_rep"], rows["eval"]["LG_grille"]["n_rep"]
    out = {"metrics": ALL, "labels": LABELS, "voynich": {h: dict(zip(ALL, J(V[h]))) for h in V},
           "sd_voynich_split": {h: dict(zip(ALL, J(sdV[h]))) for h in sdV}, "repro_vs_r53": repro,
           "halves": {h: {n: pack(rows[h][n]) for n in NAMES} for h in rows}, "order": order, "best_on_fit": best,
           "headline": {"best": best, "best_eval_n_rep": hb, "LG_grille_eval_n_rep": hg,
                        "grille_cell_EO_eval_n_rep": rows["eval"]["grille_cell_EO"]["n_rep"],
                        "verdict": "improves" if hb > hg else ("equal" if hb == hg else "worse")}}
    out["best_on_eval_count"] = max(NEW, key=lambda n: (rows["eval"][n]["n_rep"], -rows["eval"][n]["D"]))
    out["word_level_eval"] = {n: [k for k in WORD if rows["eval"][n]["rep"][IDX[k]]] for n in NAMES}
    out["reproduced_by_count_new_eval"] = {k: sum(bool(rows["eval"][n]["rep"][IDX[k]]) for n in NEW) for k in ALL}
    out["never_reproduced_eval"] = [k for k in ALL if not any(rows["eval"][n]["rep"][IDX[k]] for n in NEW)]
    r = lambda n, k: bool(rows["eval"][n]["rep"][IDX[k]])
    out["rule_verdicts"] = {
        "LES_transfers": r("W_grilleF_noPO", "lf_G_share") and not r("W_grilleF_G53", "lf_G_share"),
        "PO_works": r("W_grilleF", "pfirst_once") and not r("W_grilleF_noPO", "pfirst_once")}
    out["ablations"] = {}
    for a_, b_ in (("W_grilleF_G53", "W_grilleF_noPO"), ("W_grilleF_noPO", "W_grilleF"), ("W_grilleF_G53", "W_grilleF"),
                   ("LG_grille", "W_grilleF_G53")):
        ra, rb = rows["eval"][a_]["rep"], rows["eval"][b_]["rep"]
        out["ablations"][f"{a_} -> {b_}"] = {"gained": [k for k in ALL if rb[IDX[k]] and not ra[IDX[k]]],
                                             "lost": [k for k in ALL if ra[IDX[k]] and not rb[IDX[k]]]}
    # LES diagnostic (EVAL): m/g share on own-map vs fallback cells
    vd = full[("voy", "voynich", 0, "eval", None)]["d"]
    diag = {"voynich": vd}
    for n in NEW:
        ds = [full[("sim", n, s, "eval", None)]["d"] for s in range(10)]
        diag[n] = {k: float(np.nanmean([d[k] for d in ds])) for k in ds[0]}
    out["les_diag_eval"] = diag
    # negative controls (EVAL) + equality with round 53
    ctl = {}
    for c in CTL:
        ctl[c] = pack(score(V["eval"], sdV["eval"], vec(full[("ctl", c, 0, "eval", None)])[None]))
    sh = np.array([vec(full[("ctl", f"shuffled_{s}", 0, "eval", None)]) for s in range(10)])
    ctl["shuffled_voynich"] = pack(score(V["eval"], sdV["eval"], sh))
    out["controls_eval"] = {c: {k: v for k, v in d.items() if k in ("n_rep", "D", "n_rep_X", "n_rep_Y", "n_rep_all34", "reproduced")}
                            for c, d in ctl.items()}
    out["controls_eval_r53_equal"] = {c: ctl[c]["n_rep"] == s53["controls_eval"][c]["n_rep"] for c in ctl}
    c53 = json.load(open(B / "results53" / "controls.json"))
    out["y_controls_r53"] = {"checks": c53["checks"], "full_voynich": c53["full"]["voynich"],
                             "full_shuffled_mean": c53["full"]["shuffled_mean"]}
    # full corpus (seven G54 sources + comparison rows)
    s47 = json.load(open(B / "results47" / "scores.json"))
    ex = json.load(open(B / "results53" / "full_y_extras.json"))
    yv = c53["full"]["voynich"]
    Vf = np.array([s47["voynich"][k] for k in MET + X] + [yv[k] for k in Y])
    ysd = np.nanstd(np.array([[a[k] - b[k] for k in Y] for a, b in ex["voy_splits"]], float), axis=0, ddof=1) / 2
    sdf = np.array([s47["sd_voynich_split"][k] for k in MET + X] + list(ysd))
    fdata = {n: np.array([vec(full[("sim", n, s, "full", None)]) for s in range(10)]) for n in M.G54}
    fdata["LG_grille"] = np.array([vec(f53[("sim", "LG_grille", s, "full", None)]) for s in range(10)])
    f47 = {tuple(r["job"][1:3]): r for r in jl(B / "results47" / "fingerprints.jsonl") if r["job"][0] == "hyb"}
    fdata["grille_cell_EO"] = np.array([vec({"fp": f47[("grille_cell_EO", s)]["fp"], "x": f47[("grille_cell_EO", s)]["x"],
                                             "y": ex["compare"]["grille_cell_EO"][str(s)]}) for s in range(10)])
    frows = {n: score(Vf, sdf, fdata[n]) for n in fdata}
    d15 = lambda n: (float(np.mean([full[("sim", n, s, "full", None)]["fp"]["d15b"] for s in range(10)])) if n in M.G54 else
                     float(np.mean([f53[("sim", n, s, "full", None)]["fp"]["d15b"] for s in range(10)])) if n == "LG_grille" else None)
    out["full_corpus"] = {n: {**pack(frows[n]), "d15b_mean": d15(n)} for n in fdata}
    out["full_corpus_order"] = sorted(fdata, key=lambda n: (-frows[n]["n_rep"], frows[n]["D"]))
    # planted-target positive control
    pc = {}
    for n in NEW:
        T = vec(full[("sim", n, 10, "eval", None)])
        Dt = np.array([vec(r["A"]) - vec(r["B"]) for r in sps if r["job"][0] == "sim" and r["job"][1] == n])
        sdT = np.nanstd(Dt, axis=0, ddof=1) / 2
        r2 = {m_: score(T, sdT, data["eval"][m_]) for m_ in NAMES}
        o2 = sorted(r2, key=lambda q: (-r2[q]["n_rep"], r2[q]["D"]))
        pc[n] = {"own_rank": o2.index(n) + 1, "top": o2[0], "own_n_rep": r2[n]["n_rep"], "n_splits": len(Dt),
                 "own_missed": [k for k in MET if not r2[n]["rep"][IDX[k]]]}
    ok = sum(p["own_rank"] == 1 and p["own_n_rep"] >= 19 for p in pc.values())
    out["positive_control"] = {"targets": pc, "n_own_first": sum(p["own_rank"] == 1 for p in pc.values()),
                               "n_own_ge19": sum(p["own_n_rep"] >= 19 for p in pc.values()), "n_both": ok, "pass": bool(ok >= 7)}
    # G3
    Xtr, ytr, Xte, yte = [], [], [], []
    for n in NAMES:
        for s in TRAIN:
            Xtr.append(data["eval"][n][s]); ytr.append(n)
        for s in TEST:
            Xte.append(data["eval"][n][s]); yte.append(n)
    pred = S53.R37S.nearest_centroid(np.array(Xtr), ytr, np.array(Xte))
    pr = list(zip(yte, pred))
    accn = float(np.mean([a == p for a, p in pr if a in NEW]))
    allX = np.array([data["eval"][n][s] for n in NAMES for s in range(10)])
    out["g3"] = {"setting_accuracy_new": accn, "setting_accuracy_all": float(np.mean([a == p for a, p in pr])),
                 "pass": bool(accn >= 0.8),
                 "errors": [[a, p, c] for (a, p), c in collections.Counter((a, p) for a, p in pr if a != p).most_common()],
                 "voynich_nearest_setting": S53.R37S.nearest_centroid(allX, [n for n in NAMES for s in range(10)], V["eval"][None])[0]}
    K.jdump(out, K.RES / "scores.json")
    tables(json.load(open(K.RES / "scores.json")))
    print("best on FIT", best, "| EVAL", hb, "vs LG_grille", hg, "| verdict", out["headline"]["verdict"],
          "| PC", out["positive_control"]["pass"], ok, "| G3", accn, out["g3"]["errors"][:4], "| repro", repro)


def f(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def tables(out):
    H = out["halves"]
    L_ = ["# Round 54 tables (generated by scripts54/543_score.py)", ""]
    for h in ("eval", "fit"):
        L_ += [f"## {h.upper()} half: settings ranked (M1-M23 reproduced, then D)", "",
               "| rank | setting | M1-M23 | excl. M14/15/19 | X1-X4 | Y1-Y7 | all 34 | D | word-level reproduced |",
               "|---|---|---|---|---|---|---|---|---|"]
        for i, n in enumerate(out["order"][h]):
            s = H[h][n]
            wl = ", ".join(k for k in WORD if k in s["reproduced"]) or "-"
            L_.append(f"| {i+1} | {n} | {s['n_rep']} | {s['n_rep_excl_weak']} | {s['n_rep_X']} | {s['n_rep_Y']} | {s['n_rep_all34']} | {s['D']:.2f} | {wl} |")
        L_.append("")
    cols = out["order"]["eval"]
    L_ += ["## EVAL per metric: mean (z); R = reproduced", "",
           "| metric | Voynich EVAL | sd_V | " + " | ".join(cols) + " |", "|---|---|---|" + "---|" * len(cols)]
    for k in out["metrics"]:
        cells = [f"{'R' if H['eval'][n]['z'][k] is not None and abs(H['eval'][n]['z'][k]) <= 2 else '-'} {f(H['eval'][n]['mean'][k])} ({f(H['eval'][n]['z'][k], 1)})" for n in cols]
        L_.append(f"| {out['labels'][k]} | {f(out['voynich']['eval'][k])} | {f(out['sd_voynich_split']['eval'][k])} | " + " | ".join(cells) + " |")
    L_ += ["", "## Full corpus (sources fitted on FIT; LG_grille from round 53, grille_cell_EO from round 47)", "",
           "| setting | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D | 15b D |", "|---|---|---|---|---|---|---|"]
    for n in out["full_corpus_order"]:
        s = out["full_corpus"][n]
        L_.append(f"| {n} | {s['n_rep']} | {s['n_rep_X']} | {s['n_rep_Y']} | {s['n_rep_all34']} | {s['D']:.2f} | {f(s['d15b_mean'], 2)} |")
    L_ += ["", "## Rule ablations (EVAL)", "", "| step | gained | lost |", "|---|---|---|"]
    for n, a in out["ablations"].items():
        L_.append(f"| {n} | {', '.join(a['gained']) or '-'} | {', '.join(a['lost']) or '-'} |")
    L_ += ["", f"Rule verdicts: {out['rule_verdicts']}", "", "## LES diagnostic (EVAL m/g line-end share)", "",
           "| corpus | own-map cells | fallback cells |", "|---|---|---|"]
    for n, d in out["les_diag_eval"].items():
        L_.append(f"| {n} | {f(d['x2_own'])} (n {f(d['n_own'], 0)}) | {f(d['x2_fallback'])} (n {f(d['n_fallback'], 0)}) |")
    L_ += ["", "## Negative controls (EVAL)", "", "| control | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D | equal to r53 |", "|---|---|---|---|---|---|---|"]
    for c, d in out["controls_eval"].items():
        L_.append(f"| {c} | {d['n_rep']} | {d['n_rep_X']} | {d['n_rep_Y']} | {d['n_rep_all34']} | {d['D']:.2f} | {out['controls_eval_r53_equal'][c]} |")
    pc, g = out["positive_control"], out["g3"]
    L_ += ["", "## Positive control (seed-10 targets, EVAL)", "", "| target | own rank | top | own M1-M23 | missed |", "|---|---|---|---|---|"]
    for n, p in pc["targets"].items():
        L_.append(f"| {n} | {p['own_rank']} | {p['top']} | {p['own_n_rep']} | {', '.join(p['own_missed'])} |")
    L_ += ["", f"own first {pc['n_own_first']}/9, own >= 19 {pc['n_own_ge19']}/9, both {pc['n_both']}/9, pass {pc['pass']}", "",
           "## G3-style separability (EVAL, held-out seeds 7-9)", "",
           f"setting accuracy new {g['setting_accuracy_new']:.3f}, all {g['setting_accuracy_all']:.3f}, pass {g['pass']}; Voynich nearest: {g['voynich_nearest_setting']}", "",
           "Errors: " + (", ".join(f"{a}->{p} ({c})" for a, p, c in g["errors"]) or "none"), "",
           f"Reproducibility vs round 53 (Voynich halves): {out['repro_vs_r53']}"]
    open(K.RES / "tables.md", "w").write("\n".join(L_) + "\n")


if __name__ == "__main__":
    main()
