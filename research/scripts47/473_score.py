#!/usr/bin/env python3
"""Round 47 Part B scoring (prereg scripts47/PREREG47_LINE_HYBRIDS.md), round-37 rules:
z per metric against Voynich (seed sd + split-half sd), reproduce if |z| <= 2, D = RMS |z| capped
at 10 over M1-M23; counts on M1-M23, excluding M14/M15/M19, on the eight round-37 unreproduced
metrics and on X1-X4; positive control (planted seed-10 targets); G3-style nearest-centroid
separability. Reads results37/ (Voynich, base settings, shuffle, Voynich splits) and results47/.
Writes results47/scores.json and results47/tables.md."""
import sys, json, math, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common47 as C47  # noqa: E402
import sim47 as H  # noqa: E402

C = C47.C
R37S = C._load("score37", C.BASE / "scripts37" / "372_score.py")
M = C.METRICS
X = C47.XMETRICS
ALL = M + X
UNREP8 = ["lf_enriched", "li_enriched", "qo_o_share", "ch_sh_share", "t1_P1", "lfirst_js", "llast_js", "lf_unit_max"]
WEAK = ["qo_o_page", "ch_sh_page", "t1_L1"]
LINE6 = ["lf_enriched", "li_enriched", "t1_P1", "lfirst_js", "llast_js", "lf_unit_max"]
TRAIN, TEST = range(0, 7), range(7, 10)
ZREP, ZCAP = 2.0, 10.0
HYB = [s[0] for s in H.SETTINGS]
BASES = list(H.BASE37.values())


def jl(path):
    return [json.loads(l) for l in open(path) if '"error"' not in l]


def vec(fp, x):
    return np.array([np.nan if fp.get(k) is None else float(fp[k]) for k in M] +
                    [np.nan if x.get(k) is None else float(x[k]) for k in X])


def main():
    fp37 = {tuple(r["job"][:3]): r["fp"] for r in jl(C.RES / "fingerprints.jsonl") if "fp" in r}
    sp37 = collections.defaultdict(list)
    for r in jl(C.RES / "splits.jsonl"):
        if "A" in r:
            sp37[tuple(r["job"][:3])].append((r["A"], r["B"]))
    full, splits = {}, collections.defaultdict(list)
    for r in jl(C47.RES / "fingerprints.jsonl"):
        full[tuple(r["job"][:3])] = r
    for r in jl(C47.RES / "splits.jsonl"):
        splits[tuple(r["job"][:3])].append(r)

    out = {"metrics": ALL, "labels": {**C.LABELS, **C47.XLABELS}}
    # sanity: Voynich core fingerprint recomputed here equals round 37
    vchk = full[("voynich_check", "voynich", 0)]["fp"]
    v37 = fp37[("voynich", "voynich", 0)]
    out["voynich_check_max_abs_diff_vs_r37"] = float(np.nanmax([abs(float(vchk[k]) - float(v37[k])) for k in M]))

    V = vec(v37, full[("voynich", "voynich", 0)]["x"])
    D37 = np.array([R37S.vec(a) - R37S.vec(b) for a, b in sp37[("voynich", "voynich", 0)]])
    sd_core = np.nanstd(D37, axis=0, ddof=1) / 2
    vx = splits[("voynich", "voynich", 0)]
    DX = np.array([[r["xA"][k] - r["xB"][k] for k in X] for r in vx])
    sd_x = np.nanstd(DX, axis=0, ddof=1) / 2
    sdV = np.concatenate([sd_core, sd_x])
    out["voynich"] = dict(zip(ALL, V.tolist()))
    out["sd_voynich_split"] = dict(zip(ALL, sdV.tolist()))

    data, d15, info = {}, {}, {}
    for n in HYB:
        data[n] = np.array([vec(full[("hyb", n, s)]["fp"], full[("hyb", n, s)]["x"]) for s in range(10)])
        d15[n] = [full[("hyb", n, s)]["fp"]["d15b"] for s in range(10)]
        info[n] = [full[("hyb", n, s)]["info"] for s in range(10)]
    for n in BASES:
        data[n] = np.array([vec(fp37[("sim", n, s)], full[("base", n, s)]["x"]) for s in range(10)])
        d15[n] = [fp37[("sim", n, s)]["d15b"] for s in range(10)]
    shuf = np.array([vec(fp37[("shuffle", "voynich_shuffled", s)], full[("shuffle", "voynich_shuffled", s)]["x"]) for s in range(10)])

    idx = {k: i for i, k in enumerate(ALL)}
    core = np.array([idx[k] for k in M])

    def score(target, sd_t, Xs):
        z, m, s = R37S.zscores(target, sd_t, Xs)
        rep = np.abs(z) <= ZREP
        zc = np.where(np.isnan(z[core]), ZCAP, np.minimum(np.abs(z[core]), ZCAP))
        cnt = lambda ks: int(sum(bool(rep[idx[k]]) for k in ks))
        return {"z": z, "mean": m, "sd": s, "rep": rep, "n_rep": cnt(M), "D": float(np.sqrt(np.mean(zc ** 2))),
                "n_rep_excl_weak": cnt([k for k in M if k not in WEAK]), "n_rep_unrep8": cnt(UNREP8),
                "n_rep_line6": cnt(LINE6), "n_rep_X": cnt(X), "n_rep_all27": cnt(ALL)}

    rows = {n: score(V, sdV, data[n]) for n in HYB + BASES}
    order = sorted(rows, key=lambda n: (-rows[n]["n_rep"], rows[n]["D"]))
    J = lambda a: [None if (isinstance(x, float) and math.isnan(x)) or (hasattr(x, "dtype") and np.isnan(x)) else float(x) for x in a]
    sres = {}
    for n in HYB + BASES:
        r = rows[n]
        sres[n] = {"family": H.FAMILY[n], "rule": H.RULE[n], "n_rep": r["n_rep"], "D": r["D"],
                   "n_rep_excl_weak": r["n_rep_excl_weak"], "n_rep_unrep8": r["n_rep_unrep8"], "n_rep_line6": r["n_rep_line6"],
                   "n_rep_X": r["n_rep_X"], "n_rep_all27": r["n_rep_all27"],
                   "reproduced": [k for k in ALL if r["rep"][idx[k]]],
                   "z": dict(zip(ALL, J(r["z"]))), "mean": dict(zip(ALL, J(r["mean"]))), "sd": dict(zip(ALL, J(r["sd"]))),
                   "d15b_mean": float(np.mean(d15[n])), "d15b_sd": float(np.std(d15[n], ddof=1)),
                   "d15b_reproduces": bool(np.mean(d15[n]) <= C.TAU15)}
        if n in info:
            for key in ("e_rate", "m_rate"):
                v = [i[key] for i in info[n] if key in i]
                if v:
                    sres[n][key] = float(np.mean(v))
    out["settings"] = sres
    out["order"] = order
    out["best_hybrid"] = [n for n in order if n in HYB][0]
    out["newly_reproduced_unrep8"] = {k: [n for n in HYB if rows[n]["rep"][idx[k]]] for k in UNREP8}
    out["reproduced_by_count"] = {k: sum(bool(rows[n]["rep"][idx[k]]) for n in HYB) for k in ALL}
    # union over hybrids
    out["union_hybrids"] = [k for k in ALL if any(rows[n]["rep"][idx[k]] for n in HYB)]

    # shuffle control
    rs = score(V, sdV, shuf)
    out["shuffle_control"] = {"reproduced": [k for k in ALL if rs["rep"][idx[k]]], "z": dict(zip(ALL, J(rs["z"]))),
                              "mean": dict(zip(ALL, J(rs["mean"])))}

    # positive control: seed-10 targets with their own split sd
    pc = {}
    for n in HYB:
        T = vec(full[("hyb", n, 10)]["fp"], full[("hyb", n, 10)]["x"])
        sp = splits[("hyb", n, 10)]
        Dt = np.array([vec(r["A"], r["xA"]) - vec(r["B"], r["xB"]) for r in sp])
        sdT = np.nanstd(Dt, axis=0, ddof=1) / 2
        r2 = {m_: score(T, sdT, data[m_]) for m_ in HYB + BASES}
        o2 = sorted(r2, key=lambda q: (-r2[q]["n_rep"], r2[q]["D"]))
        pc[n] = {"own_rank": o2.index(n) + 1, "top": o2[0], "own_n_rep": r2[n]["n_rep"],
                 "own_missed": [k for k in M if not r2[n]["rep"][idx[k]]], "own_n_rep_X": r2[n]["n_rep_X"]}
    na = sum(p["own_rank"] == 1 for p in pc.values())
    nb = sum(p["own_n_rep"] >= 19 for p in pc.values())
    out["positive_control"] = {"targets": pc, "n_own_first": na, "n_own_ge19": nb, "n_targets": len(pc),
                               "pass": bool(na >= 13 and nb >= 13)}

    # G3-style separability
    names = HYB + BASES
    Xtr, ytr, Xte, yte = [], [], [], []
    for n in names:
        for s in TRAIN:
            Xtr.append(data[n][s]); ytr.append(n)
        for s in TEST:
            Xte.append(data[n][s]); yte.append(n)
    pred = R37S.nearest_centroid(np.array(Xtr), ytr, np.array(Xte))
    fam_acc = float(np.mean([H.FAMILY[a] == H.FAMILY[p] for a, p in zip(yte, pred)]))
    rule_acc = float(np.mean([H.RULE[a] == H.RULE[p] for a, p in zip(yte, pred)]))
    set_acc = float(np.mean([a == p for a, p in zip(yte, pred)]))
    fams = ["F1", "F2", "F3", "F4", "GSC"]
    cm = np.zeros((5, 5), int)
    for a, p in zip(yte, pred):
        cm[fams.index(H.FAMILY[a]), fams.index(H.FAMILY[p])] += 1
    errs = collections.Counter((a, p) for a, p in zip(yte, pred) if a != p)
    allX = np.array([data[n][s] for n in names for s in range(10)])
    ally = [n for n in names for s in range(10)]
    vnear = R37S.nearest_centroid(allX, ally, V[None])[0]
    out["g3"] = {"family_accuracy": fam_acc, "rule_accuracy": rule_acc, "setting_accuracy": set_acc,
                 "pass": bool(fam_acc >= 0.8), "families": fams, "confusion": cm.tolist(),
                 "setting_errors": [[a, p, c] for (a, p), c in errs.most_common()],
                 "voynich_nearest_setting": vnear}
    json.dump(out, open(C47.RES / "scores.json", "w"), indent=1)
    tables(out, rows, idx, shuf_rs=rs)
    print("best", out["best_hybrid"], sres[out["best_hybrid"]]["n_rep"], "PC", out["positive_control"]["pass"],
          na, nb, "G3", fam_acc, rule_acc, set_acc, "check", out["voynich_check_max_abs_diff_vs_r37"])


def f(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def tables(out, rows, idx, shuf_rs):
    S = out["settings"]
    L_ = ["# Round 47 tables (generated by scripts47/473_score.py)", "",
          "## Settings ranked (M1-M23 reproduced, then D)", "",
          "| rank | setting | family | rule | M1-M23 (of 23) | excl. M14/M15/M19 (of 20) | unreproduced-8 | line-6 | X1-X4 (of 4) | D | 15b D | E/M rate |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, n in enumerate(out["order"]):
        s = S[n]
        rate = s.get("e_rate", s.get("m_rate"))
        L_.append(f"| {i+1} | {n}{' (r37 base)' if n in BASES else ''} | {s['family']} | {s['rule']} | {s['n_rep']} | {s['n_rep_excl_weak']} | "
                  f"{s['n_rep_unrep8']} | {s['n_rep_line6']} | {s['n_rep_X']} | {s['D']:.2f} | {s['d15b_mean']:.2f} | {f(rate, 2)} |")
    L_ += ["", "## Per metric: Voynich, best hybrid, every hybrid's mean and z", ""]
    cols = out["order"]
    L_.append("| metric | Voynich | sd_V | " + " | ".join(cols) + " | shuffle |")
    L_.append("|---|---|---|" + "---|" * len(cols) + "---|")
    for k in out["metrics"]:
        cells = []
        for n in cols:
            z = S[n]["z"][k]
            m = S[n]["mean"][k]
            cells.append(f"{'R' if z is not None and abs(z) <= 2 else '-'} {f(m)} ({f(z, 1)})")
        zs = out["shuffle_control"]["z"][k]
        cells.append(f"{'R' if zs is not None and abs(zs) <= 2 else '-'} {f(out['shuffle_control']['mean'][k])}")
        L_.append(f"| {out['labels'][k]} | {f(out['voynich'][k])} | {f(out['sd_voynich_split'][k])} | " + " | ".join(cells) + " |")
    g = out["g3"]
    L_ += ["", "## G3-style confusion (base family; held-out seeds 7-9)", "",
           "| true \\ pred | " + " | ".join(g["families"]) + " |", "|---|" + "---|" * len(g["families"])]
    for fa, row in zip(g["families"], g["confusion"]):
        L_.append(f"| {fa} | " + " | ".join(str(x) for x in row) + " |")
    L_ += ["", f"family accuracy {g['family_accuracy']:.3f}, line-rule accuracy {g['rule_accuracy']:.3f}, "
           f"setting accuracy {g['setting_accuracy']:.3f}; Voynich nearest centroid: {g['voynich_nearest_setting']}",
           "", "Setting errors: " + ", ".join(f"{a}->{p} ({c})" for a, p, c in g["setting_errors"]), "",
           "## Positive control (seed-10 targets)", "", "| target | own rank | top | own M1-M23 | missed |", "|---|---|---|---|---|"]
    for n, p in out["positive_control"]["targets"].items():
        L_.append(f"| {n} | {p['own_rank']} | {p['top']} | {p['own_n_rep']} | {', '.join(p['own_missed'])} |")
    pc = out["positive_control"]
    L_ += ["", f"own first {pc['n_own_first']}/{pc['n_targets']}, own >= 19/23 {pc['n_own_ge19']}/{pc['n_targets']}, pass {pc['pass']}"]
    open(C47.RES / "tables.md", "w").write("\n".join(L_) + "\n")


if __name__ == "__main__":
    main()
