#!/usr/bin/env python3
"""Stage 2 (run before any real pair): synthetic show-through positive control.

For each trial a donor page from a DIFFERENT leaf is mirrored, moved by a hidden random shift and
rotation, blurred, attenuated to contrast alpha and multiplied into a host page's grey image: over the WHOLE page for
the page-level test (real show-through covers the whole leaf), and over the TOP HALF only for the
line-level test (ghosted lines vs clean lines of the same page).  Version 1 of this control planted
the top half only for both, with a wider registration search, and FAILED the stated criterion
(results16/positive_control_v1_failed.json); see REPORT16 for what changed.  The untouched pipeline (prep -> register -> statistics -> per-line density) is then
run on (ghosted host, donor).  Null: the unmodified host against 12 other wrong-leaf decoys.
Outputs results16/positive_control.json.
"""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, cv2
from ghost16 import config as C, pages, prep, register as R, ghost as G, lines as Ln, pipeline as PL

ALPHAS = [0.0, 0.01, 0.02, 0.04, 0.08, 0.16, 0.32]
LINE_ALPHAS = [0.0, 0.04, 0.08, 0.16, 0.32]
N_HOSTS, DONORS_PER_HOST = 16, 2


def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    if len(pos) == 0 or len(neg) == 0:
        return None
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum())
                 / (len(pos) * len(neg)))


def trial(args):
    hlab, dlab, seed = args
    rng = np.random.default_rng(seed)
    sp = pages.simple_pages()
    g = prep.load_gray(sp[hlab][3])
    P0 = prep.prep_page(hlab, sp[hlab][3])
    Pd, sig_d = PL.partner(dlab)
    shape = P0["mask"].shape
    # hidden true placement: mask init, then a shift of up to 40 px and a rotation of up to 0.15 deg
    M0 = R.mask_init(P0, Pd)
    th = np.deg2rad(rng.uniform(-0.15, 0.15))
    cx, cy = shape[1] / 2, shape[0] / 2
    Rm = np.array([[np.cos(th), -np.sin(th), cx - np.cos(th) * cx + np.sin(th) * cy],
                   [np.sin(th), np.cos(th), cy - np.sin(th) * cx - np.cos(th) * cy], [0, 0, 1]])
    Mtrue = R.translation(rng.uniform(-40, 40), rng.uniform(-25, 25)) @ Rm @ M0
    dtot = Pd["d_fine"] + np.clip(Pd["d_coarse"], 0, 1)
    ghost = cv2.GaussianBlur(R.warp(dtot, Mtrue, shape), (0, 0), 1.5)
    half = ghost.copy()
    half[shape[0] // 2:] = 0                       # line-level variant: ghost only in the top half
    det = Ln.detect_lines(P0)
    lm = Ln.line_map(P0, det)[0] if det and det["n"] >= 6 else None
    # decoy null on the unmodified host
    sig0 = R.host_signal(P0)
    dec = [PL.eval_pair(P0, sig0, d) for d in PL.decoys_for(hlab) if d != dlab]
    null = {k: [d[k] for d in dec] for k in ("r_fine", "r_coarse")}
    rows = []
    for al in ALPHAS:
        Pa = prep.prep_from_gray(g * (1 - al * ghost)) if al > 0 else P0
        M, info = R.register(Pa, Pd, sig_b=sig_d)
        W = G.warped_partner(Pa, Pd, M)
        st = G.pair_stats(Pa, W)
        err = float(np.hypot(*(M @ [cx, cy / 2, 1] - Mtrue @ [cx, cy / 2, 1])[:2]))
        row = {"alpha": al, "reg_err_px": err, "r_fine": st["r_fine"], "r_coarse": st["r_coarse"],
               "alpha_fine_hat": st["alpha_fine"], "alpha_coarse_hat": st["alpha_coarse"],
               "z_fine": PL.z_against(st["r_fine"], null["r_fine"]),
               "z_coarse": PL.z_against(st["r_coarse"], null["r_coarse"]), "line_auc": None}
        if lm is not None and al in LINE_ALPHAS:
            Ph = prep.prep_from_gray(g * (1 - al * half)) if al > 0 else P0
            Mh, _ = R.register(Ph, Pd, sig_b=sig_d)
            ls = G.line_stats(Ph, G.warped_partner(Ph, Pd, Mh), lm, det["n"])
            c = np.array(det["centers"])
            top = [l["density"] for l, ci in zip(ls, c) if l and ci < shape[0] / 2 - det["pitch"]]
            bot = [l["density"] for l, ci in zip(ls, c) if l and ci > shape[0] / 2 + det["pitch"]]
            if len(top) >= 3 and len(bot) >= 3:
                row["line_auc"] = auc(top, bot)
        rows.append(row)
    return {"host": hlab, "donor": dlab, "rows": rows}


if __name__ == "__main__":
    sp = pages.simple_pages()
    T = pages.transcription()
    rng = np.random.default_rng(C.SEED)
    text_pages = [l for l in sp if l in T and len(T[l]) >= 12]
    hosts = [text_pages[i] for i in rng.choice(len(text_pages), N_HOSTS, replace=False)]
    jobs = []
    for h in hosts:
        pool = [l for l in sp if abs(sp[l][1] - sp[h][1]) >= 3]
        for k in rng.choice(len(pool), DONORS_PER_HOST, replace=False):
            jobs.append((h, pool[k], int(rng.integers(1 << 31))))
    with mp.Pool(C.N_WORKERS) as pool:
        trials = []
        for t in pool.imap_unordered(trial, jobs):
            trials.append(t)
            print(t["host"], t["donor"], [(r["alpha"], round(r["z_fine"], 1), round(r["z_coarse"], 1),
                                          round(r["reg_err_px"], 1)) for r in t["rows"]], flush=True)
    summ = []
    for al in ALPHAS:
        rs = [r for t in trials for r in t["rows"] if r["alpha"] == al]
        aucs = [r["line_auc"] for r in rs if r["line_auc"] is not None]
        summ.append({
            "alpha": al, "n_trials": len(rs),
            "detect_fine": float(np.mean([r["z_fine"] > 3 for r in rs])),
            "detect_coarse": float(np.mean([r["z_coarse"] > 3 for r in rs])),
            "detect_any": float(np.mean([max(r["z_fine"], r["z_coarse"]) > 3 for r in rs])),
            "registered_within_3px": float(np.mean([r["reg_err_px"] <= 3 for r in rs])),
            "median_reg_err_px": float(np.median([r["reg_err_px"] for r in rs])),
            "median_z_fine": float(np.median([r["z_fine"] for r in rs])),
            "median_z_coarse": float(np.median([r["z_coarse"] for r in rs])),
            "median_alpha_fine_hat": float(np.median([r["alpha_fine_hat"] for r in rs])),
            "median_alpha_coarse_hat": float(np.median([r["alpha_coarse_hat"] for r in rs])),
            "n_line_auc": len(aucs), "median_line_auc": float(np.median(aucs)) if aucs else None,
        })
    fpr = summ[0]["detect_any"]
    lim = lambda k: next((s["alpha"] for s in summ[1:] if s[k] >= 0.9), None)
    s08 = next(s for s in summ if s["alpha"] == 0.08)
    s16 = next(s for s in summ if s["alpha"] == 0.16)
    verdict = {
        "false_positive_rate_alpha0": fpr,
        "limit_any": lim("detect_any"), "limit_fine": lim("detect_fine"), "limit_coarse": lim("detect_coarse"),
        "line_auc_at_0.16": s16["median_line_auc"],
        "pass": bool(s08["detect_any"] >= 0.9 and fpr <= 0.10 and (s16["median_line_auc"] or 0) >= 0.80),
        "note": "alpha_hat is lower than the planted alpha because the planted ghost is blurred (sigma 1.5 px)",
    }
    (C.RESULTS / "positive_control.json").write_text(json.dumps(
        {"alphas": ALPHAS, "summary": summ, "verdict": verdict, "trials": trials}, indent=1))
    for s in summ:
        print(s)
    print(verdict)
