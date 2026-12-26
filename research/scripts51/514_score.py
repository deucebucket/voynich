#!/usr/bin/env python3
"""Round 51 Part B4 scoring (prereg scripts51/PREREG51_LINE_START_TWINS.md), round-37/47 rules:
z per metric against Voynich (seed sd + split-half sd), reproduce if |z| <= 2, D = RMS |z| capped
at 10 over M1-M23; counts on M1-M23, excl. M14/M15/M19, the round-37 unreproduced eight, X1-X4 and
the focal four (M11, M12, M13, M22); positive control (seed-10 targets); G3-style nearest centroid
over the 9 new settings + the 16 round-47 hybrids. Voynich values and split sd: results47/scores.json.
Writes results51/scores.json and results51/tables.md."""
import sys, json, math, pathlib, collections
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sim51 as M51  # noqa: E402
import common47 as C47  # noqa: E402

C = C47.C
H = M51.H
R37S = C._load("score37", C.BASE / "scripts37" / "372_score.py")
RES = C.BASE / "results51"
MET = C.METRICS
X = C47.XMETRICS
ALL = MET + X
UNREP8 = ["lf_enriched", "li_enriched", "qo_o_share", "ch_sh_share", "t1_P1", "lfirst_js", "llast_js", "lf_unit_max"]
FOCAL = ["li_enriched", "qo_o_share", "ch_sh_share", "llast_js"]
WEAK = ["qo_o_page", "ch_sh_page", "t1_L1"]
TRAIN, TEST = range(0, 7), range(7, 10)
NEW = [s[0] for s in M51.SETTINGS]
R47 = [s[0] for s in H.SETTINGS]


def jl(path):
    return [json.loads(l) for l in open(path) if '"error"' not in l]


def vec(fp, x):
    return np.array([np.nan if fp.get(k) is None else float(fp[k]) for k in MET] +
                    [np.nan if x.get(k) is None else float(x[k]) for k in X])


def lsrule(n):
    if n in M51.LSRULE:
        return M51.LSRULE[n]
    return "O" if "O" in H.RULE[n] else "none"


def tmrule(n):
    return M51.TMRULE.get(n, "none")


def main():
    s47 = json.load(open(C.BASE / "results47" / "scores.json"))
    V = np.array([s47["voynich"][k] for k in ALL])
    sdV = np.array([s47["sd_voynich_split"][k] for k in ALL])
    full = {tuple(r["job"][1:3]): r for r in jl(RES / "fingerprints.jsonl")}
    splits = collections.defaultdict(list)
    for r in jl(RES / "splits.jsonl"):
        splits[r["job"][1]].append(r)
    f47 = {tuple(r["job"][1:3]): r for r in jl(C.BASE / "results47" / "fingerprints.jsonl") if r["job"][0] == "hyb"}
    data, d15 = {}, {}
    for n in NEW:
        data[n] = np.array([vec(full[(n, s)]["fp"], full[(n, s)]["x"]) for s in range(10)])
        d15[n] = [full[(n, s)]["fp"]["d15b"] for s in range(10)]
    for n in R47:
        data[n] = np.array([vec(f47[(n, s)]["fp"], f47[(n, s)]["x"]) for s in range(10)])
        d15[n] = [f47[(n, s)]["fp"]["d15b"] for s in range(10)]
    idx = {k: i for i, k in enumerate(ALL)}
    core = np.array([idx[k] for k in MET])

    def score(target, sd_t, Xs):
        z, m, s = R37S.zscores(target, sd_t, Xs)
        rep = np.abs(z) <= 2.0
        zc = np.where(np.isnan(z[core]), 10.0, np.minimum(np.abs(z[core]), 10.0))
        cnt = lambda ks: int(sum(bool(rep[idx[k]]) for k in ks))
        return {"z": z, "mean": m, "sd": s, "rep": rep, "n_rep": cnt(MET), "D": float(np.sqrt(np.mean(zc ** 2))),
                "n_rep_excl_weak": cnt([k for k in MET if k not in WEAK]), "n_rep_unrep8": cnt(UNREP8),
                "n_rep_X": cnt(X), "n_rep_focal": cnt(FOCAL), "focal": [k for k in FOCAL if rep[idx[k]]]}

    rows = {n: score(V, sdV, data[n]) for n in NEW + R47}
    order = sorted(rows, key=lambda n: (-rows[n]["n_rep"], rows[n]["D"]))
    J = lambda a: [None if x is None or (isinstance(x, (float, np.floating)) and math.isnan(x)) else float(x) for x in a]
    out = {"metrics": ALL, "labels": {**C.LABELS, **C47.XLABELS}, "voynich": dict(zip(ALL, V.tolist())),
           "sd_voynich_split": dict(zip(ALL, sdV.tolist())), "settings": {}}
    for n in NEW + R47:
        r = rows[n]
        out["settings"][n] = {"round": 51 if n in NEW else 47, "ls_rule": lsrule(n), "tm": tmrule(n),
                              **{k: r[k] for k in ("n_rep", "D", "n_rep_excl_weak", "n_rep_unrep8", "n_rep_X", "n_rep_focal", "focal")},
                              "reproduced": [k for k in ALL if r["rep"][idx[k]]],
                              "z": dict(zip(ALL, J(r["z"]))), "mean": dict(zip(ALL, J(r["mean"]))), "sd": dict(zip(ALL, J(r["sd"]))),
                              "d15b_mean": float(np.mean(d15[n]))}
    out["order"] = order
    out["best_new"] = [n for n in order if n in NEW][0]
    out["focal_all_four"] = [n for n in NEW + R47 if rows[n]["n_rep_focal"] == 4]
    out["reproduced_by_count_new"] = {k: sum(bool(rows[n]["rep"][idx[k]]) for n in NEW) for k in ALL}

    # positive control
    pc = {}
    for n in NEW:
        T = vec(full[(n, 10)]["fp"], full[(n, 10)]["x"])
        Dt = np.array([vec(r["A"], r["xA"]) - vec(r["B"], r["xB"]) for r in splits[n]])
        sdT = np.nanstd(Dt, axis=0, ddof=1) / 2
        r2 = {m_: score(T, sdT, data[m_]) for m_ in NEW + R47}
        o2 = sorted(r2, key=lambda q: (-r2[q]["n_rep"], r2[q]["D"]))
        pc[n] = {"own_rank": o2.index(n) + 1, "top": o2[0], "own_n_rep": r2[n]["n_rep"],
                 "own_missed": [k for k in MET if not r2[n]["rep"][idx[k]]], "n_splits": len(splits[n])}
    na = sum(p["own_rank"] == 1 for p in pc.values())
    nb = sum(p["own_n_rep"] >= 19 for p in pc.values())
    ok = sum(p["own_rank"] == 1 and p["own_n_rep"] >= 19 for p in pc.values())
    out["positive_control"] = {"targets": pc, "n_own_first": na, "n_own_ge19": nb, "n_both": ok, "pass": bool(ok >= 7)}

    # G3-style separability
    names = NEW + R47
    Xtr, ytr, Xte, yte = [], [], [], []
    for n in names:
        for s in TRAIN:
            Xtr.append(data[n][s]); ytr.append(n)
        for s in TEST:
            Xte.append(data[n][s]); yte.append(n)
    pred = R37S.nearest_centroid(np.array(Xtr), ytr, np.array(Xte))
    newmask = [a in NEW for a in yte]
    pr = [(a, p) for a, p in zip(yte, pred)]
    acc = lambda f, sel: float(np.mean([f(a) == f(p) for (a, p), m in zip(pr, sel) if m]))
    out["g3"] = {"setting_accuracy_all": float(np.mean([a == p for a, p in pr])),
                 "setting_accuracy_new": acc(lambda x: x, newmask),
                 "ls_rule_accuracy_new": acc(lsrule, newmask), "tm_accuracy_new": acc(tmrule, newmask),
                 "ls_rule_accuracy_all": acc(lsrule, [True] * len(pr)),
                 "pass": bool(acc(lsrule, newmask) >= 0.8),
                 "errors": [[a, p, c] for (a, p), c in collections.Counter((a, p) for a, p in pr if a != p).most_common()]}
    allX = np.array([data[n][s] for n in names for s in range(10)])
    out["g3"]["voynich_nearest_setting"] = R37S.nearest_centroid(allX, [n for n in names for s in range(10)], V[None])[0]
    json.dump(out, open(RES / "scores.json", "w"), indent=1)
    tables(out)
    b = out["best_new"]
    print("best new", b, rows[b]["n_rep"], rows[b]["D"], rows[b]["focal"], "| focal4:", out["focal_all_four"],
          "| PC", out["positive_control"]["pass"], na, nb, "| G3", out["g3"])


def f(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def tables(out):
    S = out["settings"]
    L_ = ["# Round 51 tables (generated by scripts51/514_score.py)", "",
          "## Settings ranked (M1-M23 reproduced, then D); round-47 hybrids as comparison rows", "",
          "| rank | setting | round | line start | TM | M1-M23 | excl. M14/15/19 | unrep-8 | focal 4 | focal reproduced | X1-X4 | D | 15b D |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, n in enumerate(out["order"]):
        s = S[n]
        L_.append(f"| {i+1} | {n} | {s['round']} | {s['ls_rule']} | {s['tm']} | {s['n_rep']} | {s['n_rep_excl_weak']} | {s['n_rep_unrep8']} | "
                  f"{s['n_rep_focal']} | {', '.join(x for x in s['focal']) or '-'} | {s['n_rep_X']} | {s['D']:.2f} | {s['d15b_mean']:.2f} |")
    L_ += ["", "## Per metric (round-51 settings): mean (z); R = reproduced", ""]
    cols = [n for n in out["order"] if S[n]["round"] == 51]
    L_.append("| metric | Voynich | sd_V | " + " | ".join(cols) + " |")
    L_.append("|---|---|---|" + "---|" * len(cols))
    for k in out["metrics"]:
        cells = [f"{'R' if S[n]['z'][k] is not None and abs(S[n]['z'][k]) <= 2 else '-'} {f(S[n]['mean'][k])} ({f(S[n]['z'][k], 1)})" for n in cols]
        L_.append(f"| {out['labels'][k]} | {f(out['voynich'][k])} | {f(out['sd_voynich_split'][k])} | " + " | ".join(cells) + " |")
    g = out["g3"]
    L_ += ["", "## G3-style separability (held-out seeds 7-9)", "",
           f"setting accuracy all {g['setting_accuracy_all']:.3f}, new {g['setting_accuracy_new']:.3f}; line-start-rule accuracy new "
           f"{g['ls_rule_accuracy_new']:.3f} (all {g['ls_rule_accuracy_all']:.3f}); TM accuracy new {g['tm_accuracy_new']:.3f}; pass {g['pass']}; "
           f"Voynich nearest: {g['voynich_nearest_setting']}", "",
           "Errors: " + ", ".join(f"{a}->{p} ({c})" for a, p, c in g["errors"]), "",
           "## Positive control (seed-10 targets)", "", "| target | own rank | top | own M1-M23 | missed |", "|---|---|---|---|---|"]
    for n, p in out["positive_control"]["targets"].items():
        L_.append(f"| {n} | {p['own_rank']} | {p['top']} | {p['own_n_rep']} | {', '.join(p['own_missed'])} |")
    pc = out["positive_control"]
    L_ += ["", f"own first {pc['n_own_first']}/9, own >= 19/23 {pc['n_own_ge19']}/9, both {pc['n_both']}/9, pass {pc['pass']}"]
    open(RES / "tables.md", "w").write("\n".join(L_) + "\n")


if __name__ == "__main__":
    main()
