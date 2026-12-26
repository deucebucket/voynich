#!/usr/bin/env python3
"""Round 73 controls (prereg scripts73/PREREG73_ROOM_GRADIENT.md).

PC-Latin: Bede at Voynich page/line capacities with a margin-abbreviation rule S+ (p calibrated
          on seeds 7300-7304 to Voynich's G share), 30 seeds 7310-7339, R_img (boxed pages) and
          R_txt (all pages), 1,000 permutations per seed.
NC-marker: the same layout, plain wrap, the last word marked with probability q, independent
          of room, length unchanged.
Standard: Bede, Dante, encrypted Bede on the Voynich skeleton (5,000 perms); Timm (seeds
          7400-7429) and shuffled Voynich (seeds 7500-7529), 1,000 perms per seed; R_txt.

  python3 scripts73/732_controls.py   -> results73/controls.json
"""
import sys, pathlib, collections
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common73 as M  # noqa: E402

L, K, C47 = M.L, M.K, M.C47
SEEDS = list(range(7310, 7340))
CAL_SEEDS = list(range(7300, 7305))
N_PERM_SEED = 1000
N_PERM_SINGLE = 5000
_ST = {}


def target_share():
    _, rows = M.voynich()
    E = [r for r in rows if r["eligible"]]
    return float(np.mean([r["cls"] == "G" for r in E]))


def bede_words():
    if "bede" not in _ST:
        _ST["bede"] = [list(w) for ln in L.load_full_text("latin_bede") for w in ln["w"]]
    return _ST["bede"]


def kappa():
    voy, _ = M.voynich()
    bw = bede_words()
    return (np.mean([len(w) for w in bw]) + 1) / (np.mean([len(t["u"]) for t in voy]) + 1)


def latin_layout(seed, p_abbr, abbr):
    rng = np.random.default_rng(seed)
    bw = bede_words()
    off = int(rng.integers(len(bw)))
    stream = bw[off:] + bw[:off]
    kap = _ST["kappa"]
    pos = 0
    page_lines = []
    for page in M.page_structure():
        # one paragraph per page, exactly n_lines lines: wrap enough words, keep the first n_lines
        need = page["n_lines"]
        chunk = [(w, None) for w in stream[pos:pos + 40 * need]]
        lines, _ = M.wrap(chunk, page, 0, rng, abbr=abbr, p_abbr=p_abbr, kappa=kap, jitter=1.0)
        lines = lines[:need]
        pos += sum(len(ln["words"]) for ln in lines)
        if pos > len(stream) - 5000:
            pos = 0
        page_lines.append((page["pg"], [lines], page["boxed"]))
    return page_lines


def latin_measure(page_lines, seed, marker_q=None, n_perm=N_PERM_SEED):
    rng = np.random.default_rng(seed + 99)
    pl = [(pg, pars) for pg, pars, _ in page_lines]
    boxed = {pg for pg, _, b in page_lines if b}
    recs = M.measure_layout(pl, lambda last, ln: float(last[-1] == "~"))
    if marker_q is not None:
        for r in recs:
            r["y"] = float(rng.random() < marker_q)
    y = np.array([r["y"] for r in recs])
    pg = np.array([r["pg"] for r in recs])
    order = np.array([r["order"] for r in recs])
    res = {"share": float(y.mean()), "n_lines": len(recs)}
    pre = np.array([r["pre"] for r in recs])
    rt, _ = M.gradient(pre, y, pg, n_perm, seed + 1, 0, order)
    sel = np.array([p in boxed for p in pg])
    gap = np.array([r["gap"] for r in recs])
    ri, _ = M.gradient(-gap[sel], y[sel], pg[sel], n_perm, seed + 2, 0, order[sel])
    keys = ("z", "p_one", "OR_per_third", "P_by_third", "n_lines", "share")
    res["txt"] = {k: rt[k] for k in keys}
    res["img"] = {k: ri[k] for k in keys}
    return res


def calibrate_latin(target):
    lo, hi = 0.0, 1.0
    hist = []
    for _ in range(14):
        p = (lo + hi) / 2
        sh = np.mean([latin_measure(latin_layout(s, p, "latin"), s, n_perm=10)["share"] for s in CAL_SEEDS])
        hist.append((p, float(sh)))
        lo, hi = (p, hi) if sh < target else (lo, p)
    return (lo + hi) / 2, hist


def _init(p_abbr):
    _ST["kappa"] = kappa()
    _ST["p"] = p_abbr
    _ST["target"] = target_share()


def job(a):
    kind, seed = a
    if kind == "PC_Latin":
        return kind, seed, latin_measure(latin_layout(seed, _ST["p"], "latin"), seed)
    if kind == "NC_marker":
        return kind, seed, latin_measure(latin_layout(seed, 0.0, None), seed, marker_q=_ST["target"])
    if kind == "timm":
        return kind, seed, skeleton_test(K.with_par(K.C.C36.timm_tokens(K.voynich(), seed)), "mg", seed, N_PERM_SEED)
    if kind == "shuffled":
        return kind, seed, skeleton_test(K.with_par(L.shuffle_tokens(K.voynich(), "within_page", seed)), "mg", seed, N_PERM_SEED)
    raise ValueError(kind)


def skeleton_test(tokens, cls, seed, n_perm):
    rows = C47.line_table(tokens)
    E = [r for r in rows if r["eligible"]]
    last = [tokens[r["idx"][-1]]["u"][-1] for r in E]
    out = {}
    if cls == "mg":
        y = np.array([u in M.G_UNITS for u in last], float)
        out["class"] = "m/g"
    else:
        tgt = target_share()
        c = collections.Counter(last)
        best = min(c, key=lambda u: abs(c[u] / len(last) - tgt))
        y = np.array([u == best for u in last], float)
        out["class"] = best
    r, _ = M.gradient(np.array([x["pre"] for x in E]), y, [x["pg"] for x in E], n_perm, seed, 0,
                      np.array([x["k"] for x in E]))
    out.update({k: r[k] for k in ("z", "p_one", "OR_per_third", "P_by_third", "n_lines", "share", "null_mean", "null_sd")})
    return out


def summ(vals, key):
    z = np.array([v["txt"][key] if key in v["txt"] else np.nan for v in vals])
    return z


def main():
    target = target_share()
    _ST["kappa"] = kappa()
    out = {"target_G_share": target, "kappa": _ST["kappa"]}
    p, hist = calibrate_latin(target)
    out["PC_Latin_calibration"] = {"p_abbr": p, "history": hist}
    print("calibrated p", p, hist[-1], flush=True)
    jobs = [("PC_Latin", s) for s in SEEDS] + [("NC_marker", s) for s in SEEDS] + \
           [("timm", 7400 + i) for i in range(30)] + [("shuffled", 7500 + i) for i in range(30)]
    res = collections.defaultdict(dict)
    with Pool(3, initializer=_init, initargs=(p,)) as pool:
        for k, (kind, seed, r) in enumerate(pool.imap_unordered(job, jobs)):
            res[kind][str(seed)] = r
            if k % 15 == 0:
                print(k, len(jobs), kind, seed, flush=True)
    out["seeded"] = res
    out["single"] = {}
    for nm in ("latin_bede", "italian_dante", "encrypted_bede"):
        out["single"][nm] = skeleton_test(K.control(nm), "letter", 7600, N_PERM_SINGLE)
        print(nm, out["single"][nm]["class"], round(out["single"][nm]["z"], 2), flush=True)
    # summaries and pass flags
    sm = {}
    for kind in ("PC_Latin", "NC_marker"):
        v = list(res[kind].values())
        for meas in ("txt", "img"):
            z = np.array([x[meas]["z"] for x in v])
            pv = np.array([x[meas]["p_one"] for x in v])
            orr = np.array([x[meas]["OR_per_third"] for x in v])
            sh = np.array([x["share"] for x in v])
            d = {"z_mean": float(z.mean()), "z_sd": float(z.std(ddof=1)), "frac_p_lt_0.05": float(np.mean(pv < 0.05)),
                 "frac_absz_lt_2": float(np.mean(np.abs(z) < 2)), "OR_mean": float(np.nanmean(orr)),
                 "share_mean": float(sh.mean()), "P_by_third_mean": np.mean([x[meas]["P_by_third"] for x in v], 0).tolist()}
            if kind == "PC_Latin":
                d["pass"] = bool(d["frac_p_lt_0.05"] >= 0.9)
            else:
                d["pass"] = bool(d["frac_absz_lt_2"] >= 0.9 and abs(d["z_mean"]) <= 1)
            sm[f"{kind}_{meas}"] = d
    for kind in ("timm", "shuffled"):
        v = list(res[kind].values())
        z = np.array([x["z"] for x in v])
        sm[kind] = {"z_mean": float(z.mean()), "z_sd": float(z.std(ddof=1)), "frac_absz_lt_2": float(np.mean(np.abs(z) < 2)),
                    "OR_mean": float(np.nanmean([x["OR_per_third"] for x in v])), "pass": bool(np.mean(np.abs(z) < 2) >= 0.9)}
    for nm, v in out["single"].items():
        sm[nm] = {"z": v["z"], "class": v["class"], "OR": v["OR_per_third"], "pass": bool(abs(v["z"]) < 2)}
    out["summary"] = sm
    for k, v in sm.items():
        print(k, v, flush=True)
    M.jdump(out, M.RES / "controls.json")


if __name__ == "__main__":
    main()
