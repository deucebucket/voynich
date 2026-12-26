#!/usr/bin/env python3
"""Round 58 scoring (prereg scripts58/PREREG58_VERBOSE_SPACING.md); round-54 protocol, 30 seeds.

  python3 scripts58/583_score.py --select   # FIT ranking of settings 1-20 only (prints the selection)
  python3 scripts58/583_score.py            # everything; writes results58/scores.json, tables.md
"""
import sys, json, math, pathlib, collections
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common58 as K  # noqa: E402
import sim58 as M  # noqa: E402

C = K.C
B = K.BASE
S53 = C._load("score53", B / "scripts53" / "534_score.py")
MET, X, Y, ALL, IDX = S53.MET, S53.X, S53.Y, S53.ALL, S53.IDX
LABELS = S53.LABELS
WORD = ["h2", "ttr", "hapax", "wl_mean", "wl_sd", "zipf", "dbl_ratio"]
JOINT = ["h2", "ttr", "wl_mean"]
FULLW = JOINT + ["hapax", "zipf", "dbl_ratio"]
CTL = ["latin_bede", "italian_dante", "timm"]
NS = 30
TRAIN, TEST = range(0, 20), range(20, 30)
vec, score, pack, J, jl = S53.vec, S53.score, S53.pack, S53.J, S53.jl


def load():
    full = {tuple(r["job"]): r for r in jl(K.RES / "fingerprints.jsonl")}
    sps = jl(K.RES / "splits.jsonl")
    V, sdV = {}, {}
    for h in ("eval", "fit"):
        V[h] = vec(full[("voy", "voynich", 0, h, None)])
        D_ = np.array([vec(r["A"]) - vec(r["B"]) for r in sps if r["job"][0] == "voy" and r["job"][3] == h])
        sdV[h] = np.nanstd(D_, axis=0, ddof=1) / 2
    return full, sps, V, sdV


def select():
    full, sps, V, sdV = load()
    rows = {n: score(V["fit"], sdV["fit"], np.array([vec(full[("sim", n, s, "fit", None)]) for s in range(NS)]))
            for n in M.CANDIDATES}
    order = sorted(rows, key=lambda n: (-rows[n]["n_rep"], rows[n]["D"]))
    for n in order:
        print(n, rows[n]["n_rep"], round(rows[n]["D"], 3))
    print("SELECTED", order[0])
    return order[0]


def main():
    full, sps, V, sdV = load()
    s54 = json.load(open(B / "results54" / "scores.json"))
    f54 = {tuple(r["job"]): r for r in jl(B / "results54" / "fingerprints.jsonl")}
    sel = M.load_fit()["sel"]
    NEW = [n for n in M.NAMES]
    NAMES = NEW + M.COMPARE
    repro = {}
    data = {}
    for h in ("eval", "fit"):
        v54 = np.array([np.nan if s54["voynich"][h][k] is None else s54["voynich"][h][k] for k in ALL])
        sd54 = np.array([np.nan if s54["sd_voynich_split"][h][k] is None else s54["sd_voynich_split"][h][k] for k in ALL])
        repro[h] = {"max_abs_diff_value": float(np.nanmax(np.abs(V[h] - v54))),
                    "max_abs_diff_sd": float(np.nanmax(np.abs(sdV[h] - sd54)))}
        data[h] = {n: np.array([vec(full[("sim", n, s, h, None)]) for s in range(NS)]) for n in NEW}
        for n in M.COMPARE:
            data[h][n] = np.array([vec(f54[("sim", n, s, h, None)]) for s in range(10)])
    rows = {h: {n: score(V[h], sdV[h], data[h][n]) for n in NAMES} for h in ("eval", "fit")}
    order = {h: sorted(NAMES, key=lambda n: (-rows[h][n]["n_rep"], rows[h][n]["D"])) for h in rows}
    fit_cand = [n for n in order["fit"] if n in M.CANDIDATES]
    assert fit_cand[0] == sel, (fit_cand[0], sel)
    ev = rows["eval"]
    rep = lambda n, k: bool(ev[n]["rep"][IDX[k]])
    zz = lambda n, k: ev[n]["z"][IDX[k]]
    out = {"metrics": ALL, "labels": LABELS, "voynich": {h: dict(zip(ALL, J(V[h]))) for h in V},
           "sd_voynich_split": {h: dict(zip(ALL, J(sdV[h]))) for h in sdV}, "repro_vs_r54": repro,
           "halves": {h: {n: pack(rows[h][n]) for n in NAMES} for h in rows}, "order": order, "selected_on_fit": sel,
           "headline": {"selected": sel, "selected_eval_n_rep": ev[sel]["n_rep"], "V_orig_eval_n_rep": ev["V_orig"]["n_rep"],
                        "W_verbLat_r54_eval_n_rep": ev["W_verbLat"]["n_rep"],
                        "SEL_seq_eval_n_rep": ev["SEL_seq"]["n_rep"]}}
    out["best_on_eval_count"] = max(M.CANDIDATES, key=lambda n: (ev[n]["n_rep"], -ev[n]["D"]))
    out["word_level_eval"] = {n: [k for k in WORD if rep(n, k)] for n in NAMES}
    out["joint_match"] = [n for n in NEW if all(rep(n, k) for k in JOINT)]
    out["full_word_match"] = [n for n in NEW if all(rep(n, k) for k in FULLW)]
    cand = [n for n in NEW if not n.startswith("VOY")]
    out["closest_joint"] = sorted(cand, key=lambda n: max(abs(zz(n, k)) for k in JOINT))[:5]
    out["closest_joint_maxz"] = {n: max(abs(zz(n, k)) for k in JOINT) for n in out["closest_joint"]}
    out["reproduced_by_count_eval"] = {k: sum(rep(n, k) for n in cand) for k in ALL}
    out["never_reproduced_eval"] = [k for k in ALL if not any(rep(n, k) for n in cand)]
    f58 = json.load(open(K.RES / "fit.json"))
    out["space_eval"] = f58["space_eval"]
    out["space_transfer"] = {"to_eval_voynich": f58["space_eval"]["transfers_to_eval_voynich"],
                             "to_cipher_V_learn_M5": rep("V_learn", "wl_mean"),
                             "M5_rep": {n: rep(n, "wl_mean") for n in ("V_learn", "I_learn", "A_learn", "V_T8u_learn", "V_learn_seq", "VOY_learn")}}
    out["sanity"] = f58["sanity"]
    out["calibrated"] = f58["calibrated"]
    # negative controls (EVAL)
    ctl = {c: pack(score(V["eval"], sdV["eval"], vec(full[("ctl", c, 0, "eval", None)])[None])) for c in CTL}
    sh30 = np.array([vec(full[("ctl", f"shuffled_{s}", 0, "eval", None)]) for s in range(NS)])
    sh10 = sh30[:10]
    ctl["shuffled_voynich_30"] = pack(score(V["eval"], sdV["eval"], sh30))
    ctl["shuffled_voynich_10"] = pack(score(V["eval"], sdV["eval"], sh10))
    keep = ("n_rep", "D", "n_rep_X", "n_rep_Y", "n_rep_all34", "reproduced")
    out["controls_eval"] = {c: {k: v for k, v in d.items() if k in keep} for c, d in ctl.items()}
    out["controls_eval_r54_equal"] = {c: ctl[c]["n_rep"] == s54["controls_eval"][c]["n_rep"] for c in CTL}
    out["controls_eval_r54_equal"]["shuffled_voynich_10"] = ctl["shuffled_voynich_10"]["n_rep"] == s54["controls_eval"]["shuffled_voynich"]["n_rep"]
    # planted-target positive control
    pc = {}
    for n in NEW:
        T = vec(full[("sim", n, 30, "eval", None)])
        Dt = np.array([vec(r["A"]) - vec(r["B"]) for r in sps if r["job"][0] == "sim" and r["job"][1] == n])
        sdT = np.nanstd(Dt, axis=0, ddof=1) / 2
        r2 = {m_: score(T, sdT, data["eval"][m_]) for m_ in NAMES}
        o2 = sorted(r2, key=lambda q: (-r2[q]["n_rep"], r2[q]["D"]))
        pc[n] = {"own_rank": o2.index(n) + 1, "top": o2[0], "own_n_rep": r2[n]["n_rep"], "n_splits": len(Dt),
                 "own_missed": [k for k in MET if not r2[n]["rep"][IDX[k]]]}
    ok = sum(p["own_rank"] <= 3 and p["own_n_rep"] >= 19 for p in pc.values())
    out["positive_control"] = {"targets": pc, "n_own_top3": sum(p["own_rank"] <= 3 for p in pc.values()),
                               "n_own_first": sum(p["own_rank"] == 1 for p in pc.values()),
                               "n_own_ge19": sum(p["own_n_rep"] >= 19 for p in pc.values()), "n_both": ok,
                               "n_targets": len(pc), "pass": bool(ok >= 0.8 * len(pc))}
    # G3
    Xtr, ytr, Xte, yte = [], [], [], []
    for n in NEW:
        for s in TRAIN:
            Xtr.append(data["eval"][n][s]); ytr.append(n)
        for s in TEST:
            Xte.append(data["eval"][n][s]); yte.append(n)
    pred = S53.R37S.nearest_centroid(np.array(Xtr), ytr, np.array(Xte))
    pr = list(zip(yte, pred))
    acc = float(np.mean([a == p for a, p in pr]))
    allX = np.array([data["eval"][n][s] for n in NEW for s in range(NS)])
    out["g3"] = {"setting_accuracy": acc, "pass": bool(acc >= 0.8),
                 "errors": [[a, p, c] for (a, p), c in collections.Counter((a, p) for a, p in pr if a != p).most_common()],
                 "voynich_nearest_setting": S53.R37S.nearest_centroid(allX, [n for n in NEW for s in range(NS)], V["eval"][None])[0]}
    K.jdump(out, K.RES / "scores.json")
    tables(json.load(open(K.RES / "scores.json")))
    print("selected", sel, "| EVAL", ev[sel]["n_rep"], "V_orig", ev["V_orig"]["n_rep"], "| joint", out["joint_match"],
          "| full", out["full_word_match"], "| closest", out["closest_joint_maxz"], "| PC", out["positive_control"]["pass"], ok,
          "| G3", acc, "| repro", repro, "| ctl", {c: d["n_rep"] for c, d in out["controls_eval"].items()},
          out["controls_eval_r54_equal"])


def f(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def tables(out):
    H = out["halves"]
    L_ = ["# Round 58 tables (generated by scripts58/583_score.py)", "",
          f"Selected on FIT: {out['selected_on_fit']}. Seeds 0-29 for round-58 settings; W_verbLat and W_grilleF_noPO are round 54 (10 seeds).", ""]
    for h in ("eval", "fit"):
        L_ += [f"## {h.upper()} half: settings ranked (M1-M23 reproduced, then D)", "",
               "| rank | setting | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D | word-level reproduced |", "|---|---|---|---|---|---|---|---|"]
        for i, n in enumerate(out["order"][h]):
            s = H[h][n]
            wl = ", ".join(k for k in WORD if k in s["reproduced"]) or "-"
            L_.append(f"| {i+1} | {n} | {s['n_rep']} | {s['n_rep_X']} | {s['n_rep_Y']} | {s['n_rep_all34']} | {s['D']:.2f} | {wl} |")
        L_.append("")
    cols = out["order"]["eval"]
    L_ += ["## EVAL word-level metrics: mean (z)", "", "| setting | " + " | ".join(out["labels"][k] for k in WORD) + " |",
           "|---|" + "---|" * len(WORD), "| Voynich EVAL | " + " | ".join(f(out["voynich"]["eval"][k]) for k in WORD) + " |"]
    for n in cols:
        e = H["eval"][n]
        L_.append(f"| {n} | " + " | ".join(f"{'**' if abs(e['z'][k]) <= 2 else ''}{f(e['mean'][k])} ({f(e['z'][k], 1)}){'**' if abs(e['z'][k]) <= 2 else ''}" for k in WORD) + " |")
    L_ += ["", "## EVAL per metric: mean (z); R = reproduced", "",
           "| metric | Voynich EVAL | sd_V | " + " | ".join(cols) + " |", "|---|---|---|" + "---|" * len(cols)]
    for k in out["metrics"]:
        cells = [f"{'R' if H['eval'][n]['z'][k] is not None and abs(H['eval'][n]['z'][k]) <= 2 else '-'} {f(H['eval'][n]['mean'][k])} ({f(H['eval'][n]['z'][k], 1)})" for n in cols]
        L_.append(f"| {out['labels'][k]} | {f(out['voynich']['eval'][k])} | {f(out['sd_voynich_split']['eval'][k])} | " + " | ".join(cells) + " |")
    L_ += ["", "## Stream sanity (FIT half, seed 0) and calibrated parameters", "",
           "| setting | stream word len | stream type/token | FIT word len | FIT type/token | FIT h2 | distinct groups i/m/f | lambda | p_qo | p_ch | a | p_po |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, s in out["sanity"].items():
        p = out["calibrated"][n]
        dg = s["distinct_groups"]
        dgs = "/".join(str(dg[x]) for x in "imf") if dg else "-"
        L_.append(f"| {n} | {f(s['stream_mean_word_len'], 2)} | {f(s['stream_ttr'])} | {f(s['fit_mean_word_len'], 2)} | {f(s['fit_ttr'])} | {f(s['fit_h2'])} | {dgs} | {p['lam']} | {p['p_qo']} | {p['p_ch']} | {p['a']} | {p['p_po']} |")
    se = out["space_eval"]
    L_ += ["", "## Learned space model", "", "| model | half | gap AUC | word F1 | mean word length (sampled / true) |", "|---|---|---|---|---|"]
    for m in ("model", "baseline_len_only"):
        for h in ("fit", "eval"):
            e = se[m][h]
            L_.append(f"| {m} | {h} | {f(e['auc'])} | {f(e['word_f1'])} | {f(e['mean_word_len_pred'], 2)} / {f(e['mean_word_len_true'], 2)} |")
    L_ += ["", f"Space transfer: {out['space_transfer']}", "",
           f"Joint match (M2 + M3 + M5): {out['joint_match'] or 'none'}; full word-level (+ M4, M7, M8): {out['full_word_match'] or 'none'}; "
           f"closest (max |z| over M2, M3, M5): {out['closest_joint_maxz']}", "",
           "## Negative controls (EVAL)", "", "| control | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D |", "|---|---|---|---|---|---|"]
    for c, d in out["controls_eval"].items():
        L_.append(f"| {c} | {d['n_rep']} | {d['n_rep_X']} | {d['n_rep_Y']} | {d['n_rep_all34']} | {d['D']:.2f} |")
    L_ += ["", f"Equal to round 54: {out['controls_eval_r54_equal']}"]
    pc, g = out["positive_control"], out["g3"]
    L_ += ["", "## Positive control (seed-30 targets, EVAL)", "", "| target | own rank | top | own M1-M23 | missed |", "|---|---|---|---|---|"]
    for n, p in pc["targets"].items():
        L_.append(f"| {n} | {p['own_rank']} | {p['top']} | {p['own_n_rep']} | {', '.join(p['own_missed'])} |")
    L_ += ["", f"own top 3 {pc['n_own_top3']}/{pc['n_targets']}, own first {pc['n_own_first']}, own >= 19 {pc['n_own_ge19']}, both {pc['n_both']}, pass {pc['pass']}", "",
           "## G3-style separability (EVAL, train seeds 0-19, test 20-29)", "",
           f"setting accuracy {g['setting_accuracy']:.3f}, pass {g['pass']}; Voynich nearest: {g['voynich_nearest_setting']}", "",
           "Errors: " + (", ".join(f"{a}->{p} ({c})" for a, p, c in g["errors"]) or "none"), "",
           f"Reproducibility vs round 54 (Voynich halves): {out['repro_vs_r54']}"]
    open(K.RES / "tables.md", "w").write("\n".join(L_) + "\n")


if __name__ == "__main__":
    select() if "--select" in sys.argv else main()
