#!/usr/bin/env python3
"""Round 127 (Round 88b): Controls pilot BEFORE real Voynich EVAL/FULL (issue #371).

Preregistration: scripts127/PREREG127_LINE_START_88B.md
1. Selects PFX strictly on FIT (re-carved dch/tch/sch, LS/MID > 1.5).
2. Calibrates SPELL-ANY, SPELL-TOP10, SET strictly on FIT (30 seeds each on EVAL skeleton).
3. Pilots Positive Controls (PC-SPELL-ANY, PC-SET) and Negative Controls (NC-SHUF, NC-NAT, NC-TIMM).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import collections
import json
import multiprocessing as mp
import pathlib
import random
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common127 as C  # noqa: E402
import sim37  # noqa: E402

L88 = C.L88
L10 = C.L10


def eval_model_seeds(args):
    kind, v_rec, cal, pfx, lf, seed_idx, n_null = args
    c = C.build_model_88b(kind, v_rec, cal, pfx, 127200 + (0 if kind == "SPELL-ANY" else 200 if kind == "SPELL-TOP10" else 400) + seed_idx)
    r = L88.score(c, pfx, lf, n_null=n_null, seed0=2_000_000 + seed_idx * 100, lm=True)
    return C.brief_score(r)


def summ_rows(rows):
    keys = ("R_prereg", "E_z", "M2_zS", "M3_zCs", "M4_D", "M5_B18", "C_z", "P_z", "phi_ex")
    out = {}
    for k in keys:
        arr = np.array([r[k] for r in rows], dtype=float)
        out[k] = [float(arr.mean()), float(arr.std(ddof=1))]
    return out


def make_natural_corp(name, sk):
    ft = L10.load_full_text(name)
    words = [list(w) for ln in ft for w in ln["w"] if w]
    while len(words) < len(sk):
        words = words + words
    toks = sim37.lay(words[:len(sk)])
    return L88.M.Corp(toks)


def main():
    t0 = time.time()
    print("=== Round 127 (88b) Controls Pilot (FIT calibration + Controls BEFORE Voynich EVAL) ===", flush=True)
    v0 = L88.voynich_corp()
    v_rec = C.recarve(v0)
    fit_pages = L88.quire_pages(v_rec, "fit")
    eval_pages = L88.quire_pages(v_rec, "eval")
    lf_eval = L88.line_filter(v_rec, eval_pages)

    pfx_fit, fit_table = C.select_pfx_on_fit(v_rec, fit_pages, ratio_thr=1.5, min_ls=15)
    print(f"FIT-selected PFX (LS/MID > 1.5, n_LS >= 15): {pfx_fit}", flush=True)
    for row in fit_table[:10]:
        print(f"  {row['unit']:5s}: LS={row['rate_ls']:.4f} ({row['n_ls']:3d}) MID={row['rate_mid']:.4f} ({row['n_mid']:4d}) ratio={row['ratio']} sel={row['selected']}", flush=True)

    cal = C.calibrate_88b(v_rec, fit_pages, pfx_fit)
    print(f"FIT calibration: R_prereg={cal['R_prereg']:.3f}, set_q={cal['set_q']:.3f}, "
          f"spell_any_n_stems={len(cal['spell_any_map'])}, spell_any_bg_pi={cal['spell_any_bg_pi']:.3f}", flush=True)

    # 1. Calibrate 30 seeds each of SPELL-ANY, SPELL-TOP10, SET on EVAL skeleton
    model_dists = {}
    with mp.get_context("fork").Pool(4) as pool:
        for kind in ("SPELL-ANY", "SPELL-TOP10", "SET"):
            jobs = [(kind, v_rec, cal, pfx_fit, lf_eval, j, 30) for j in range(30)]
            rows = pool.map(eval_model_seeds, jobs)
            model_dists[kind] = {"summary": summ_rows(rows), "rows": rows}
            s = model_dists[kind]["summary"]
            print(f"Model {kind:11s} (30 seeds, EVAL): R={s['R_prereg'][0]:.3f}+-{s['R_prereg'][1]:.3f} "
                  f"z_Cs={s['M3_zCs'][0]:.2f}+-{s['M3_zCs'][1]:.2f} "
                  f"D={s['M4_D'][0]:.3f}+-{s['M4_D'][1]:.3f} "
                  f"B18={s['M5_B18'][0]:.1f}+-{s['M5_B18'][1]:.1f}", flush=True)

    sp_dist = model_dists["SPELL-ANY"]["summary"]
    set_dist = model_dists["SET"]["summary"]

    # 2. Evaluate positive control recovery (using independent held-out seeds 30..44)
    pos_res = {}
    with mp.get_context("fork").Pool(4) as pool:
        for cname, kind, exp in (("PC-SPELL-ANY", "SPELL-ANY", "SPELLING_RULE"),
                                 ("PC-SET", "SET", "SELECTED_SET")):
            jobs = [(kind, v_rec, cal, pfx_fit, lf_eval, 30 + j, 30) for j in range(15)]
            rows = pool.map(eval_model_seeds, jobs)
            verdicts = collections.Counter(C.classify_88b(r, sp_dist, set_dist) for r in rows)
            pos_res[cname] = {"expected": exp, "n_seeds": 15, "verdicts": dict(verdicts),
                              "pass_rate": verdicts[exp] / 15.0, "summary": summ_rows(rows)}
            print(f"{cname:12s}: pass_rate={pos_res[cname]['pass_rate']:.2f} verdicts={dict(verdicts)}", flush=True)

    # 3. Negative controls: NC-SHUF (10 seeds), NC-NAT (latin_bede, italian_prose, italian_dante), NC-TIMM (5 seeds)
    neg_res = {}
    shuf_rows = []
    for s in range(10):
        cs = L88.shuffle(v_rec, 127500 + s)
        r = L88.score(cs, pfx_fit, lf_eval, n_null=30, seed0=3_000_000 + s * 100, lm=True)
        shuf_rows.append(C.brief_score(r))
    shuf_v = collections.Counter(C.classify_88b(r, sp_dist, set_dist) for r in shuf_rows)
    neg_res["NC-SHUF"] = {"expected": "NULL_NO_EXCESS", "n_seeds": 10, "verdicts": dict(shuf_v),
                          "pass_rate": shuf_v["NULL_NO_EXCESS"] / 10.0, "summary": summ_rows(shuf_rows)}
    print(f"NC-SHUF     : pass_rate={neg_res['NC-SHUF']['pass_rate']:.2f} verdicts={dict(shuf_v)}", flush=True)

    sk = sim37.skeleton()
    nat_rows = {}
    for nm in ("latin_bede", "italian_prose", "italian_dante"):
        cn = make_natural_corp(nm, sk)
        # Use top-4 most common initial letters as test PFX or FIT-selected on natural text
        pfx_n, _ = C.select_pfx_on_fit(cn, fit_pages, ratio_thr=1.5, min_ls=15)
        if not pfx_n:
            nat_rows[nm] = {"pfx_fit": [], "verdict": "NULL_NO_EXCESS", "note": "zero units exceeded LS/MID > 1.5 on FIT"}
        else:
            r = L88.score(cn, pfx_n, lf_eval, n_null=30, seed0=3_100_000, lm=True)
            b = C.brief_score(r)
            nat_rows[nm] = {"pfx_fit": list(pfx_n), "brief": b, "verdict": C.classify_88b(b, sp_dist, set_dist)}
        print(f"NC-NAT {nm:14s}: pfx_fit={nat_rows[nm]['pfx_fit']} verdict={nat_rows[nm]['verdict']}", flush=True)
    neg_res["NC-NAT"] = nat_rows

    timm_rows = []
    for s in range(5):
        ct = C.recarve(L88.M.Corp(sim37.f3_timm(127600 + s)))
        r = L88.score(ct, pfx_fit, lf_eval, n_null=30, seed0=3_200_000 + s * 100, lm=True)
        timm_rows.append(C.brief_score(r))
    timm_v = collections.Counter(C.classify_88b(r, sp_dist, set_dist) for r in timm_rows)
    neg_res["NC-TIMM"] = {"expected": "NULL_NO_EXCESS", "n_seeds": 5, "verdicts": dict(timm_v),
                          "pass_rate": timm_v["NULL_NO_EXCESS"] / 5.0, "summary": summ_rows(timm_rows)}
    print(f"NC-TIMM     : pass_rate={neg_res['NC-TIMM']['pass_rate']:.2f} verdicts={dict(timm_v)}", flush=True)

    all_pass = (
        pos_res["PC-SPELL-ANY"]["pass_rate"] >= 0.80
        and pos_res["PC-SET"]["pass_rate"] >= 0.80
        and neg_res["NC-SHUF"]["pass_rate"] >= 0.90
        and all(v["verdict"] == "NULL_NO_EXCESS" for v in nat_rows.values())
    )
    out = {
        "pilot_started": time.strftime("%Y-%m-%d %H:%M:%S"),
        "pfx_fit": list(pfx_fit),
        "fit_unit_table": fit_table,
        "calibration_summary": {
            "N_fit": cal["N_fit"], "R_prereg": cal["R_prereg"], "R_code": cal["R_code"],
            "set_q": cal["set_q"], "n_set_V": len(cal["set_V"]),
            "spell_any_n_stems": len(cal["spell_any_map"]),
            "spell_any_bg_pi": cal["spell_any_bg_pi"],
            "spell_any_bg_dist": cal["spell_any_bg_dist"],
        },
        "model_dists_eval": {k: v["summary"] for k, v in model_dists.items()},
        "positive_controls": pos_res,
        "negative_controls": neg_res,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = C.RES / "controls_pilot88b.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"ALL CONTROLS PASS: {all_pass} (saved {out_path} in {out['elapsed_sec']}s)", flush=True)


if __name__ == "__main__":
    main()
