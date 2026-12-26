#!/usr/bin/env python3
"""Round 53 scoring (prereg scripts53/PREREG53_LINE_GRAMMAR.md).

Per half (EVAL headline, FIT selection): Voynich value on the half's pages, sd_V from 20 page
halvings (sd(A - B) / 2), simulator mean/sd over seeds 0-9 on the half's pages, z, reproduce if
|z| <= 2, D = RMS |z| capped at 10 over M1-M23. Selection of the best line-grammar setting on FIT;
headline its EVAL count vs grille_cell_EO under the same protocol. Secondary: four bases on the full
corpus vs round-47 Voynich values (M1-M23, X1-X4; Y1-Y7 with sd from 20 full-corpus halvings).
Negative controls on EVAL, planted-target positive control, G3-style separability.
Writes results53/scores.json and results53/tables.md.
"""
import sys, json, math, pathlib, collections, multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common53 as K  # noqa: E402
import sim53 as M  # noqa: E402

C = K.C
R37 = C._load("run37", C.BASE / "scripts37" / "371_run.py")
R37S = C._load("score37", C.BASE / "scripts37" / "372_score.py")
MET, X, Y = C.METRICS, K.C47.XMETRICS, K.YMETRICS
ALL = MET + X + Y
IDX = {k: i for i, k in enumerate(ALL)}
LABELS = {**C.LABELS, **K.C47.XLABELS, **K.YLABELS}
WEAK = ["qo_o_page", "ch_sh_page", "t1_L1"]
NEW = [s[0] for s in M.SETTINGS]
NAMES = NEW + M.COMPARE
BASES4 = ["LG_grille", "LG_gscL", "LG_gsc3", "LG_abbr"]
CTL = ["latin_bede", "italian_dante", "timm"]
TRAIN, TEST = range(0, 7), range(7, 10)


def jl(path):
    return [json.loads(l) for l in open(path) if '"error"' not in l]


def vec(m):
    fp, x, y = m["fp"], m["x"], m["y"]
    g = lambda d, k: np.nan if d.get(k) is None else float(d[k])
    return np.array([g(fp, k) for k in MET] + [g(x, k) for k in X] + [g(y, k) for k in Y])


def score(target, sd_t, Xs):
    if Xs.shape[0] == 1:
        m, s = Xs[0], np.zeros(Xs.shape[1])
        den = np.sqrt(s ** 2 + sd_t ** 2)
        with np.errstate(invalid="ignore", divide="ignore"):
            z = (target - m) / den
    else:
        z, m, s = R37S.zscores(target, sd_t, Xs)
    rep = np.abs(z) <= 2.0
    core = np.array([IDX[k] for k in MET])
    zc = np.where(np.isnan(z[core]), 10.0, np.minimum(np.abs(z[core]), 10.0))
    cnt = lambda ks: int(sum(bool(rep[IDX[k]]) for k in ks))
    return {"z": z, "mean": m, "sd": s, "rep": rep, "n_rep": cnt(MET), "D": float(np.sqrt(np.mean(zc ** 2))),
            "n_rep_excl_weak": cnt([k for k in MET if k not in WEAK]), "n_rep_X": cnt(X), "n_rep_Y": cnt(Y),
            "n_rep_all34": cnt(ALL)}


def J(a):
    return [None if (x is None or (isinstance(x, (float, np.floating)) and math.isnan(x))) else float(x) for x in a]


def pack(r):
    return {**{k: r[k] for k in ("n_rep", "D", "n_rep_excl_weak", "n_rep_X", "n_rep_Y", "n_rep_all34")},
            "reproduced": [k for k in ALL if r["rep"][IDX[k]]], "failed_M": [k for k in MET if not r["rep"][IDX[k]]],
            "z": dict(zip(ALL, J(r["z"]))), "mean": dict(zip(ALL, J(r["mean"]))), "sd": dict(zip(ALL, J(r["sd"])))}


def _yfull(job):
    kind, name, seed, split = job
    if kind == "voy":
        a, b = R37.halves(K.K.voynich(), split)
        return job, K.ymetrics(a), K.ymetrics(b)
    return job, K.ymetrics(M.make(name, seed)), None


def full_y_extras():
    """Y1-Y7 split sd for full Voynich (20 halvings) and Y on the full corpus for the comparison rows."""
    path = K.RES / "full_y_extras.json"
    if path.exists():
        return json.load(open(path))
    jobs = [("voy", "voynich", 0, k) for k in range(20)] + [("cmp", n, s, None) for n in M.COMPARE for s in range(10)]
    with mp.get_context("fork").Pool(8) as pool:
        res = pool.map(_yfull, jobs)
    out = {"voy_splits": [[a, b] for j, a, b in res if j[0] == "voy"],
           "compare": {n: {str(j[2]): a for j, a, _ in res if j[0] == "cmp" and j[1] == n} for n in M.COMPARE}}
    K.jdump(out, path)
    return json.load(open(path))


def main():
    fps = jl(K.RES / "fingerprints.jsonl")
    sps = jl(K.RES / "splits.jsonl")
    full = {tuple(r["job"]): r for r in fps}
    V, sdV, data = {}, {}, {}
    for h in ("eval", "fit"):
        V[h] = vec(full[("voy", "voynich", 0, h, None)])
        D_ = np.array([vec(r["A"]) - vec(r["B"]) for r in sps if r["job"][0] == "voy" and r["job"][3] == h])
        sdV[h] = np.nanstd(D_, axis=0, ddof=1) / 2
        data[h] = {n: np.array([vec(full[("sim", n, s, h, None)]) for s in range(10)]) for n in NAMES}
    rows = {h: {n: score(V[h], sdV[h], data[h][n]) for n in NAMES} for h in ("eval", "fit")}
    order = {h: sorted(NAMES, key=lambda n: (-rows[h][n]["n_rep"], rows[h][n]["D"])) for h in rows}
    best = [n for n in order["fit"] if n in NEW][0]
    out = {"metrics": ALL, "labels": LABELS, "voynich": {h: dict(zip(ALL, J(V[h]))) for h in V},
           "sd_voynich_split": {h: dict(zip(ALL, J(sdV[h]))) for h in sdV},
           "halves": {h: {n: pack(rows[h][n]) for n in NAMES} for h in rows}, "order": order,
           "best_on_fit": best,
           "headline": {"best": best, "best_eval_n_rep": rows["eval"][best]["n_rep"],
                        "grille_cell_EO_eval_n_rep": rows["eval"]["grille_cell_EO"]["n_rep"],
                        "gsc_LSV_LE_TM4_eval_n_rep": rows["eval"]["gsc_LSV_LE_TM4"]["n_rep"]}}
    hb, hg = out["headline"]["best_eval_n_rep"], out["headline"]["grille_cell_EO_eval_n_rep"]
    out["headline"]["verdict"] = "improves" if hb > hg else ("equal" if hb == hg else "worse")
    out["reproduced_by_count_new_eval"] = {k: sum(bool(rows["eval"][n]["rep"][IDX[k]]) for n in NEW) for k in ALL}
    # ablations: what each rule buys (EVAL), relative to LG_gscL
    ref = rows["eval"]["LG_gscL"]["rep"]
    out["ablations"] = {}
    for n in NEW[4:]:
        r = rows["eval"][n]["rep"]
        out["ablations"][n] = {"lost": [k for k in ALL if ref[IDX[k]] and not r[IDX[k]]],
                               "gained": [k for k in ALL if r[IDX[k]] and not ref[IDX[k]]],
                               "n_rep": rows["eval"][n]["n_rep"], "n_rep_all34": rows["eval"][n]["n_rep_all34"]}
    # negative controls on EVAL
    ctl = {}
    for c in CTL:
        ctl[c] = pack(score(V["eval"], sdV["eval"], vec(full[("ctl", c, 0, "eval", None)])[None]))
    sh = np.array([vec(full[("ctl", f"shuffled_{s}", 0, "eval", None)]) for s in range(10)])
    ctl["shuffled_voynich"] = pack(score(V["eval"], sdV["eval"], sh))
    out["controls_eval"] = {c: {k: v for k, v in d.items() if k in ("n_rep", "D", "n_rep_X", "n_rep_Y", "n_rep_all34", "reproduced")}
                            for c, d in ctl.items()}
    # full corpus, four bases (+ comparison rows from round 47/51 records, Y computed here)
    s47 = json.load(open(C.BASE / "results47" / "scores.json"))
    ex = full_y_extras()
    yv = json.load(open(K.RES / "controls.json"))["full"]["voynich"]
    Vf = np.array([s47["voynich"][k] for k in MET + X] + [yv[k] for k in Y])
    ysd = np.nanstd(np.array([[a[k] - b[k] for k in Y] for a, b in ex["voy_splits"]], float), axis=0, ddof=1) / 2
    sdf = np.array([s47["sd_voynich_split"][k] for k in MET + X] + list(ysd))
    fdata = {n: np.array([vec(full[("sim", n, s, "full", None)]) for s in range(10)]) for n in BASES4}
    f47 = {tuple(r["job"][1:3]): r for r in jl(C.BASE / "results47" / "fingerprints.jsonl") if r["job"][0] == "hyb"}
    f51 = {tuple(r["job"][1:3]): r for r in jl(C.BASE / "results51" / "fingerprints.jsonl")}
    for n, src in (("grille_cell_EO", f47), ("gsc_LSV_LE_TM4", f51)):
        fdata[n] = np.array([vec({"fp": src[(n, s)]["fp"], "x": src[(n, s)]["x"], "y": ex["compare"][n][str(s)]}) for s in range(10)])
    frows = {n: score(Vf, sdf, fdata[n]) for n in fdata}
    out["full_corpus"] = {n: {**pack(frows[n]),
                              "d15b_mean": float(np.mean([full[("sim", n, s, "full", None)]["fp"]["d15b"] for s in range(10)]))
                              if n in BASES4 else None} for n in fdata}
    out["full_corpus_order"] = sorted(fdata, key=lambda n: (-frows[n]["n_rep"], frows[n]["D"]))
    # positive control (seed-10 targets, EVAL)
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
    # G3-style separability (EVAL, all 34 entries)
    Xtr, ytr, Xte, yte = [], [], [], []
    for n in NAMES:
        for s in TRAIN:
            Xtr.append(data["eval"][n][s]); ytr.append(n)
        for s in TEST:
            Xte.append(data["eval"][n][s]); yte.append(n)
    pred = R37S.nearest_centroid(np.array(Xtr), ytr, np.array(Xte))
    pr = list(zip(yte, pred))
    accn = float(np.mean([a == p for a, p in pr if a in NEW]))
    allX = np.array([data["eval"][n][s] for n in NAMES for s in range(10)])
    out["g3"] = {"setting_accuracy_new": accn, "setting_accuracy_all": float(np.mean([a == p for a, p in pr])),
                 "pass": bool(accn >= 0.8),
                 "errors": [[a, p, c] for (a, p), c in collections.Counter((a, p) for a, p in pr if a != p).most_common()],
                 "voynich_nearest_setting": R37S.nearest_centroid(allX, [n for n in NAMES for s in range(10)], V["eval"][None])[0]}
    K.jdump(out, K.RES / "scores.json")
    tables(json.load(open(K.RES / "scores.json")))
    print("best on FIT", best, "| EVAL", hb, "vs grille_cell_EO", hg, "| verdict", out["headline"]["verdict"],
          "| PC", out["positive_control"]["pass"], ok, "| G3", accn, out["g3"]["errors"][:4])


def f(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def tables(out):
    H = out["halves"]
    L_ = ["# Round 53 tables (generated by scripts53/534_score.py)", ""]
    for h in ("eval", "fit"):
        L_ += [f"## {h.upper()} half: settings ranked (M1-M23 reproduced, then D)", "",
               "| rank | setting | M1-M23 | excl. M14/15/19 | X1-X4 | Y1-Y7 | all 34 | D |", "|---|---|---|---|---|---|---|---|"]
        for i, n in enumerate(out["order"][h]):
            s = H[h][n]
            L_.append(f"| {i+1} | {n} | {s['n_rep']} | {s['n_rep_excl_weak']} | {s['n_rep_X']} | {s['n_rep_Y']} | {s['n_rep_all34']} | {s['D']:.2f} |")
        L_.append("")
    cols = out["order"]["eval"]
    L_ += ["## EVAL per metric: mean (z); R = reproduced", "",
           "| metric | Voynich EVAL | sd_V | " + " | ".join(cols) + " |", "|---|---|---|" + "---|" * len(cols)]
    for k in out["metrics"]:
        cells = [f"{'R' if H['eval'][n]['z'][k] is not None and abs(H['eval'][n]['z'][k]) <= 2 else '-'} {f(H['eval'][n]['mean'][k])} ({f(H['eval'][n]['z'][k], 1)})" for n in cols]
        L_.append(f"| {out['labels'][k]} | {f(out['voynich']['eval'][k])} | {f(out['sd_voynich_split']['eval'][k])} | " + " | ".join(cells) + " |")
    L_ += ["", "## Full corpus (bases fitted on FIT; comparison rows from rounds 47/51)", "",
           "| setting | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D | 15b D |", "|---|---|---|---|---|---|---|"]
    for n in out["full_corpus_order"]:
        s = out["full_corpus"][n]
        L_.append(f"| {n} | {s['n_rep']} | {s['n_rep_X']} | {s['n_rep_Y']} | {s['n_rep_all34']} | {s['D']:.2f} | {f(s['d15b_mean'], 2)} |")
    L_ += ["", "## Ablations (EVAL, relative to LG_gscL)", "", "| ablation | M1-M23 | all 34 | lost | gained |", "|---|---|---|---|---|"]
    for n, a in out["ablations"].items():
        L_.append(f"| {n} | {a['n_rep']} | {a['n_rep_all34']} | {', '.join(a['lost']) or '-'} | {', '.join(a['gained']) or '-'} |")
    L_ += ["", "## Negative controls (EVAL)", "", "| control | M1-M23 | X1-X4 | Y1-Y7 | all 34 | D |", "|---|---|---|---|---|---|"]
    for c, d in out["controls_eval"].items():
        L_.append(f"| {c} | {d['n_rep']} | {d['n_rep_X']} | {d['n_rep_Y']} | {d['n_rep_all34']} | {d['D']:.2f} |")
    pc, g = out["positive_control"], out["g3"]
    L_ += ["", "## Positive control (seed-10 targets, EVAL)", "", "| target | own rank | top | own M1-M23 | missed |", "|---|---|---|---|---|"]
    for n, p in pc["targets"].items():
        L_.append(f"| {n} | {p['own_rank']} | {p['top']} | {p['own_n_rep']} | {', '.join(p['own_missed'])} |")
    L_ += ["", f"own first {pc['n_own_first']}/9, own >= 19 {pc['n_own_ge19']}/9, both {pc['n_both']}/9, pass {pc['pass']}", "",
           "## G3-style separability (EVAL, held-out seeds 7-9)", "",
           f"setting accuracy new {g['setting_accuracy_new']:.3f}, all {g['setting_accuracy_all']:.3f}, pass {g['pass']}; Voynich nearest: {g['voynich_nearest_setting']}", "",
           "Errors: " + (", ".join(f"{a}->{p} ({c})" for a, p, c in g["errors"]) or "none")]
    open(K.RES / "tables.md", "w").write("\n".join(L_) + "\n")


if __name__ == "__main__":
    main()
