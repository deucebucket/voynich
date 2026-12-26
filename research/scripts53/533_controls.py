#!/usr/bin/env python3
"""Round 53 controls for the new line metrics Y1-Y7 (prereg scripts53/PREREG53_LINE_GRAMMAR.md).

Full corpus and EVAL half: Voynich, Bede, Dante, encrypted Bede, Timm (seed 36), within-page
shuffled Voynich (10 seeds, mean/sd). Positive controls (full corpus): round-51 HYP hyphenating
scribe (Y1 > 3), SIGN line-start sign (Y4 above the shuffled value), ALT alternating scribe (Y6 < 0.8).
Writes results53/controls.json and results53/controls_log.txt.
"""
import sys, pathlib, multiprocessing as mp
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common53 as K  # noqa: E402

L = K.L
NAMES = ["voynich", "latin_bede", "italian_dante", "encrypted_bede", "timm"] + [f"shuffled_{s}" for s in range(10)]
POS = ["HYP", "SIGN", "ALT", "PSTEM"]


def corpus(name):
    if name.startswith("shuffled_"):
        return K.K.with_par(L.shuffle_tokens(K.K.voynich(), "within_page", 5300 + int(name.split("_")[1])))
    if name == "ALT":
        return K.ALT51.alt_scribe()
    if name == "PSTEM":
        return pstem_scribe()
    return K.K.control(name)


def pstem_scribe(q=0.2, seed=5304):
    """Deviation D1: planted prefix+stem line start. Within-page shuffled Voynich (seed 5101); the first
    word of each eligible line is, with probability q, replaced by a prefix from P + a stem from STEMS."""
    import random
    toks = K.K.shuffled()
    rng = random.Random(seed)
    for idx in K.K.eligible_lines(toks):
        if rng.random() < q:
            t = toks[idx[0]]
            t["u"] = [rng.choice(K.PREFIX)] + list(K.STEM_UNITS[rng.choice(K.STEMS)])
            t["w"] = "".join(t["u"])
    return toks


def work(job):
    name, half = job
    tok = corpus(name)
    if half != "full" and name in K.SKELETON_CONTROLS:
        tok = K.on_skeleton(tok)
    return name, half, K.ymetrics(K.subset(tok, half))


def main():
    jobs = [(n, h) for n in NAMES for h in ("full", "eval")] + [(n, "full") for n in POS]
    with mp.get_context("fork").Pool(6) as pool:
        res = pool.map(work, jobs)
    out = {"full": {}, "eval": {}}
    for n, h, y in res:
        out[h][n] = y
    for h in ("full", "eval"):
        sh = [out[h][f"shuffled_{s}"] for s in range(10)]
        out[h]["shuffled_mean"] = {k: float(np.nanmean([x[k] for x in sh])) for k in sh[0]}
        out[h]["shuffled_sd"] = {k: float(np.nanstd([x[k] for x in sh], ddof=1)) for k in sh[0]}
    f, sm = out["full"], out["full"]["shuffled_mean"]
    checks = {
        "shuffled_Y1_abs_lt_2": abs(sm["y_brk_z"]) < 2,
        "shuffled_Y6_Y7_within_0.1": abs(sm["y_alt1"] - 1) < 0.1 and abs(sm["y_alt2"] - 1) < 0.1,
        "shuffled_Y4_Y5_within_0.3": abs(sm["y_ps_ratio"] - 1) < 0.3 and abs(sm["y_bare_ratio"] - 1) < 0.3,
        "bede_Y1_gt_2": f["latin_bede"]["y_brk_z"] > 2,
        "dante_Y1_gt_2": f["italian_dante"]["y_brk_z"] > 2,
        "HYP_Y1_gt_3": f["HYP"]["y_brk_z"] > 3,
        "SIGN_Y4_above_shuffled": f["SIGN"]["y_ps_ratio"] > sm["y_ps_ratio"],
        "ALT_Y6_lt_0.8": f["ALT"]["y_alt1"] < 0.8,
        "D1_PSTEM_Y3_Y4_above_shuffled_by_3sd": (f["PSTEM"]["y_ps_share"] > sm["y_ps_share"] + 3 * out["full"]["shuffled_sd"]["y_ps_share"]
                                                and f["PSTEM"]["y_ps_ratio"] > sm["y_ps_ratio"] + 3 * out["full"]["shuffled_sd"]["y_ps_ratio"]),
    }
    out["checks"] = checks
    K.jdump(out, K.RES / "controls.json")
    lines = []
    for h in ("full", "eval"):
        for n in ["voynich", "latin_bede", "italian_dante", "encrypted_bede", "timm", "shuffled_mean", "shuffled_sd"] + (POS if h == "full" else []):
            y = out[h][n]
            lines.append(f"{h:5s} {n:15s} " + " ".join(f"{k[2:]} {y[k]:+.3f}" for k in K.YMETRICS))
    lines.append(str(checks))
    open(K.RES / "controls_log.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
