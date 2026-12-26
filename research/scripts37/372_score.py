#!/usr/bin/env python3
"""Round 37 scoring (prereg scripts37/PREREG37_SIMULATORS.md): z per metric, reproduce/fail,
setting distance D, family ranking, controls, the planted-target positive control, and the
G3 confusion matrix.  Reads results37/fingerprints.jsonl and results37/splits.jsonl.
Writes results37/scores.json, results37/confusion.json, results37/tables.md."""
import sys, json, math, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common37 as C  # noqa: E402
import sim37 as S  # noqa: E402

M = C.METRICS
ZCAP = 10.0
ZREP = 2.0
TRAIN, TEST = range(0, 7), range(7, 10)
FAMS = ["F1", "F2", "F3", "F4", "F5"]


def load():
    fp, sp = {}, collections.defaultdict(list)
    for l in open(C.RES / "fingerprints.jsonl"):
        r = json.loads(l)
        if "fp" in r:
            fp[tuple(r["job"][:3])] = r["fp"]
    for l in open(C.RES / "splits.jsonl"):
        r = json.loads(l)
        if "A" in r:
            sp[tuple(r["job"][:3])].append((r["A"], r["B"]))
    return fp, sp


def vec(f):
    return np.array([np.nan if f.get(k) is None else float(f[k]) for k in M])


def split_sd(pairs):
    D = np.array([vec(a) - vec(b) for a, b in pairs])
    return np.nanstd(D, axis=0, ddof=1) / 2


def zscores(target, sd_t, X):
    """X: seeds x metrics for one setting."""
    m = np.nanmean(X, axis=0)
    s = np.nanstd(X, axis=0, ddof=1)
    den = np.sqrt(s ** 2 + sd_t ** 2)
    with np.errstate(invalid="ignore", divide="ignore"):
        z = (target - m) / den
    z = np.where((den < 1e-12) & np.isclose(target, m), 0.0, z)
    return z, m, s


def score_setting(z):
    rep = np.abs(z) <= ZREP              # NaN -> False (fail)
    zc = np.where(np.isnan(z), ZCAP, np.minimum(np.abs(z), ZCAP))
    return rep, float(np.sqrt(np.mean(zc ** 2)))


def rank_settings(target, sd_t, data):
    rows = {}
    for name, X in data.items():
        z, m, s = zscores(target, sd_t, X)
        rep, D = score_setting(z)
        rows[name] = {"z": z, "mean": m, "sd": s, "rep": rep, "n_rep": int(rep.sum()), "D": D}
    order = sorted(rows, key=lambda n: (-rows[n]["n_rep"], rows[n]["D"]))
    return rows, order


def family_best(rows, order):
    best = {}
    for n in order:
        f = S.FAMILY.get(n, n)
        if f not in best:
            best[f] = n
    return best


def nearest_centroid(train_X, train_y, test_X):
    mu = np.nanmean(train_X, axis=0)
    sd = np.nanstd(train_X, axis=0, ddof=1)
    sd = np.where(sd > 1e-12, sd, 1.0)
    fill = lambda A: np.where(np.isnan(A), mu, A)
    Ztr, Zte = (fill(train_X) - mu) / sd, (fill(test_X) - mu) / sd
    labs = sorted(set(train_y))
    cents = np.array([Ztr[np.array(train_y) == l].mean(0) for l in labs])
    d = ((Zte[:, None, :] - cents[None]) ** 2).sum(-1)
    return [labs[i] for i in d.argmin(1)]


def fmt(x, d=3):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:.{d}f}"


def main():
    fp, sp = load()
    V = vec(fp[("voynich", "voynich", 0)])
    sdV = split_sd(sp[("voynich", "voynich", 0)])
    names = [n for _, n, _ in S.SETTINGS]
    data = {n: np.array([vec(fp[("sim", n, s)]) for s in range(10)]) for n in names}
    d15 = {n: [fp[("sim", n, s)]["d15b"] for s in range(10)] for n in names}
    shuf = np.array([vec(fp[("shuffle", "voynich_shuffled", s)]) for s in range(10)])
    out = {"metrics": M, "labels": C.LABELS, "voynich": dict(zip(M, V.tolist())), "sd_voynich_split": dict(zip(M, sdV.tolist())),
           "tau15b": C.TAU15}

    # ---------------- main scoring
    rows, order = rank_settings(V, sdV, data)
    best = family_best(rows, order)
    sres = {}
    for n in names:
        r = rows[n]
        sres[n] = {"family": S.FAMILY[n], "n_rep": r["n_rep"], "D": r["D"],
                   "reproduced": [M[i] for i in range(len(M)) if r["rep"][i]],
                   "z": dict(zip(M, [None if np.isnan(x) else float(x) for x in r["z"]])),
                   "mean": dict(zip(M, [None if np.isnan(x) else float(x) for x in r["mean"]])),
                   "sd": dict(zip(M, [None if np.isnan(x) else float(x) for x in r["sd"]])),
                   "d15b_mean": float(np.mean(d15[n])), "d15b_sd": float(np.std(d15[n], ddof=1)),
                   "d15b_reproduces": bool(np.mean(d15[n]) <= C.TAU15)}
    out["settings"] = sres
    out["setting_order"] = order
    fam = {}
    for f in FAMS:
        ss = [n for n in names if S.FAMILY[n] == f]
        union = [M[i] for i in range(len(M)) if any(rows[n]["rep"][i] for n in ss)]
        fam[f] = {"name": S.FAMILY_NAMES[f], "best_setting": best[f], "best_n_rep": rows[best[f]]["n_rep"],
                  "best_D": rows[best[f]]["D"], "union_reproduced": union, "n_union": len(union),
                  "d15b_any_reproduces": any(sres[n]["d15b_reproduces"] for n in ss),
                  "best_d15b": min(sres[n]["d15b_mean"] for n in ss)}
    out["families"] = fam
    out["family_order"] = sorted(FAMS, key=lambda f: (-fam[f]["best_n_rep"], fam[f]["best_D"]))
    out["unreproduced"] = [k for i, k in enumerate(M) if not any(rows[n]["rep"][i] for n in names)]
    out["reproduced_by_count"] = {k: sum(bool(rows[n]["rep"][i]) for n in names) for i, k in enumerate(M)}

    # ---------------- shuffle control
    zs, ms, ss_ = zscores(V, sdV, shuf)
    reps, Ds = score_setting(zs)
    invariant = ["h1", "h2", "ttr", "hapax", "wl_mean", "wl_sd", "zipf", "qo_o_share", "ch_sh_share"]
    order_pos = ["dbl_ratio", "near_ratio", "t1_P1", "t1_L1", "pfirst_once", "lfirst_js", "llast_js", "lf_unit_max"]
    rep_s = dict(zip(M, reps.tolist()))
    out["shuffle_control"] = {"n_rep": int(reps.sum()), "D": Ds, "reproduced": [k for k in M if rep_s[k]],
                              "z": dict(zip(M, [None if np.isnan(x) else float(x) for x in zs])),
                              "mean": dict(zip(M, [None if np.isnan(x) else float(x) for x in ms])),
                              "invariant_all_reproduced": all(rep_s[k] for k in invariant),
                              "order_position_reproduced (flagged)": [k for k in order_pos if rep_s[k]],
                              "d15b_mean": float(np.mean([fp[("shuffle", "voynich_shuffled", s)]["d15b"] for s in range(10)]))}

    # ---------------- language controls
    ctl = {}
    for n in ("latin_bede", "italian_dante", "italian_prose", "encrypted_bede"):
        f = fp[("control", n, 0)]
        ctl[n] = {k: f.get(k) for k in M + ["d15b"]}
    eb, b = ctl["encrypted_bede"], ctl["latin_bede"]
    word_level = ["ttr", "hapax", "wl_mean", "wl_sd", "zipf", "dbl_ratio", "pfirst_once"]
    checks = {"bede_h2_about_3.47": abs(b["h2"] - 3.475) < 0.02,
              "language_doubling_avoidance": all(ctl[n]["dbl_ratio"] < 1 for n in ("latin_bede", "italian_dante", "italian_prose")),
              "language_near_ratio_below_1": all(ctl[n]["near_ratio"] < 1 for n in ("latin_bede", "italian_dante", "italian_prose")),
              "encrypted_equals_bede_word_level": all(abs(eb[k] - b[k]) < 1e-9 for k in word_level)}
    out["controls"] = {"values": ctl, "checks": checks, "all_pass": all(checks.values())}

    # ---------------- planted-target positive control
    pc = {}
    for n in names:
        T = vec(fp[("sim", n, 10)])
        sdT = split_sd(sp[("sim", n, 10)])
        r2, o2 = rank_settings(T, sdT, data)
        b2 = family_best(r2, o2)
        famorder = sorted(b2, key=lambda f: (-r2[b2[f]]["n_rep"], r2[b2[f]]["D"]))
        pc[n] = {"own_family_first": famorder[0] == S.FAMILY[n], "family_order": famorder,
                 "own_n_rep": r2[n]["n_rep"], "own_share": r2[n]["n_rep"] / len(M),
                 "own_setting_rank": o2.index(n) + 1, "top_setting": o2[0],
                 "own_missed": [M[i] for i in range(len(M)) if not r2[n]["rep"][i]]}
    na = sum(p["own_family_first"] for p in pc.values())
    nb = sum(p["own_share"] >= 0.8 for p in pc.values())
    out["positive_control"] = {"targets": pc, "n_own_family_first": na, "n_own_share_ge_0.8": nb, "n_targets": len(pc),
                               "pass": bool(na >= 18 and nb >= 18)}

    # ---------------- G3 confusion
    Xtr, ytr, Xte, yte, yte_set = [], [], [], [], []
    for n in names:
        for s in TRAIN:
            Xtr.append(data[n][s]); ytr.append(n)
        for s in TEST:
            Xte.append(data[n][s]); yte.append(S.FAMILY[n]); yte_set.append(n)
    pred_set = nearest_centroid(np.array(Xtr), ytr, np.array(Xte))
    pred_fam = [S.FAMILY[p] for p in pred_set]
    cm = np.zeros((5, 5), int)
    for a, p in zip(yte, pred_fam):
        cm[FAMS.index(a), FAMS.index(p)] += 1
    acc = float(np.mean([a == p for a, p in zip(yte, pred_fam)]))
    sacc = float(np.mean([a == p for a, p in zip(yte_set, pred_set)]))
    # leave one setting out
    loso = {}
    for n in names:
        tr = [(data[m][s], m) for m in names if m != n for s in range(10)]
        p = nearest_centroid(np.array([x for x, _ in tr]), [m for _, m in tr], data[n])
        loso[n] = float(np.mean([S.FAMILY[q] == S.FAMILY[n] for q in p]))
    loso_acc = float(np.mean(list(loso.values())))
    allX = [data[n][s] for n in names for s in range(10)]
    ally = [n for n in names for s in range(10)]
    vpred = nearest_centroid(np.array(allX), ally, V[None])[0]
    # setting-level confusion (for the report: where errors fall)
    errors = collections.Counter((a, p) for a, p in zip(yte_set, pred_set) if a != p)
    conf = {"families": FAMS, "matrix": cm.tolist(), "family_accuracy": acc, "setting_accuracy": sacc,
            "n_test": len(yte), "G3_pass": bool(acc >= 0.80), "loso_family_accuracy": loso_acc, "loso_by_setting": loso,
            "voynich_nearest_setting": vpred, "voynich_nearest_family": S.FAMILY[vpred],
            "setting_errors": {f"{a}->{p}": c for (a, p), c in errors.most_common()}}
    json.dump(conf, open(C.RES / "confusion.json", "w"), indent=1)
    out["G3"] = {k: conf[k] for k in ("family_accuracy", "setting_accuracy", "G3_pass", "loso_family_accuracy", "voynich_nearest_family", "voynich_nearest_setting")}
    json.dump(out, open(C.RES / "scores.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    # ---------------- tables
    md = []
    md.append("## Family ranking (best single setting)\n")
    md.append("| rank | family | best setting | metrics reproduced (of 23) | D | union over settings | 15b D best (tau 1.090) |")
    md.append("|---|---|---|---|---|---|---|")
    for i, f in enumerate(out["family_order"], 1):
        x = fam[f]
        md.append(f"| {i} | {f} {x['name']} | {x['best_setting']} | {x['best_n_rep']} | {x['best_D']:.2f} | {x['n_union']} | {x['best_d15b']:.2f} |")
    md.append("\n## Per setting\n")
    md.append("| setting | family | reproduced | D | 15b D |")
    md.append("|---|---|---|---|---|")
    for n in order:
        x = sres[n]
        md.append(f"| {n} | {x['family']} | {x['n_rep']} | {x['D']:.2f} | {x['d15b_mean']:.2f} |")
    md.append("\n## Per metric: Voynich value, family reproduce (R) / fail (-) using the best setting for that metric\n")
    md.append("| metric | Voynich | sd_V | " + " | ".join(FAMS) + " | shuffle ctl | settings reproducing |")
    md.append("|---|---|---|" + "---|" * len(FAMS) + "---|---|")
    for i, k in enumerate(M):
        cells = []
        for f in FAMS:
            ss = [n for n in names if S.FAMILY[n] == f]
            bestn = min(ss, key=lambda n: abs(rows[n]["z"][i]) if not np.isnan(rows[n]["z"][i]) else 1e9)
            zb = rows[bestn]["z"][i]
            mark = "R" if rows[bestn]["rep"][i] else "-"
            cells.append(f"{mark} ({fmt(rows[bestn]['mean'][i])}, z {fmt(zb, 1)})")
        md.append(f"| {C.LABELS[k]} | {fmt(V[i])} | {fmt(sdV[i])} | " + " | ".join(cells)
                  + f" | {'R' if rep_s[k] else '-'} ({fmt(ms[M.index(k)])}) | {out['reproduced_by_count'][k]} |")
    md.append("| M24 15b distance | 0 | - | " + " | ".join(("R" if fam[f]["d15b_any_reproduces"] else "-") + f" ({fam[f]['best_d15b']:.2f})" for f in FAMS)
              + f" | {'R' if out['shuffle_control']['d15b_mean'] <= C.TAU15 else '-'} ({out['shuffle_control']['d15b_mean']:.2f}) | {sum(sres[n]['d15b_reproduces'] for n in names)} |")
    md.append("| label-vs-text word shape | not measurable | | " + " | ".join("n/a" for _ in FAMS) + " | n/a | 0 |")
    md.append("\n## G3 confusion (held-out seeds 7-9, nearest setting centroid; rows true, columns predicted)\n")
    md.append("| true \\ pred | " + " | ".join(FAMS) + " |")
    md.append("|---|" + "---|" * 5)
    for i, f in enumerate(FAMS):
        md.append(f"| {f} | " + " | ".join(str(x) for x in cm[i]) + " |")
    md.append(f"\nFamily accuracy {acc:.3f} (G3 pass: {acc >= 0.8}); setting accuracy {sacc:.3f}; leave-one-setting-out family accuracy {loso_acc:.3f}; "
              f"Voynich nearest centroid: {vpred} ({S.FAMILY[vpred]}).\n")
    md.append("## Controls\n")
    md.append("| metric | " + " | ".join(ctl) + " |")
    md.append("|---|" + "---|" * len(ctl))
    for k in M + ["d15b"]:
        md.append(f"| {C.LABELS.get(k, k)} | " + " | ".join(fmt(ctl[n].get(k)) for n in ctl) + " |")
    md.append(f"\nControl checks: {checks}\n")
    md.append(f"Positive control: own family first {na}/22, own setting reproduces >= 80% in {nb}/22, pass {out['positive_control']['pass']}\n")
    (C.RES / "tables.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
