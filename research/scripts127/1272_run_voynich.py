#!/usr/bin/env python3
"""Round 127 (Round 88b): Real Voynich EVAL, FULL, Currier A, Currier B evaluation (issue #371).

Preregistration: scripts127/PREREG127_LINE_START_88B.md
MUST only be run AFTER scripts127/1271_controls_pilot.py passes control gates.
Writes results88b/voynich88b.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json
import multiprocessing as mp
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common127 as C  # noqa: E402

L88 = C.L88


def _eval_model_job(args):
    kind, v_rec, cal, pfx, lf, seed_idx, n_null = args
    c = C.build_model_88b(kind, v_rec, cal, pfx, 127700 + (0 if kind == "SPELL-ANY" else 200 if kind == "SPELL-TOP10" else 400) + seed_idx)
    r = L88.score(c, pfx, lf, n_null=n_null, seed0=4_000_000 + seed_idx * 100, lm=True)
    return C.brief_score(r)


def summ_rows(rows):
    keys = ("R_prereg", "E_z", "M2_zS", "M3_zCs", "M4_D", "M5_B18", "C_z", "P_z", "phi_ex")
    return {k: [float(np.mean([r[k] for r in rows])), float(np.std([r[k] for r in rows], ddof=1))] for k in keys}


def eval_target(label, v_rec, pfx, lf, cal, pool, n_null_voy=100, n_seeds=30):
    r_voy = L88.score(v_rec, pfx, lf, n_null=n_null_voy, seed0=127800 + hash(label) % 10000,
                      pool=pool, lm=True, detail=True, empirical=True)
    vb = C.brief_score(r_voy)
    models = {}
    for kind in ("SPELL-ANY", "SPELL-TOP10", "SET"):
        jobs = [(kind, v_rec, cal, pfx, lf, j, 30) for j in range(n_seeds)]
        rows = pool.map(_eval_model_job, jobs)
        models[kind] = summ_rows(rows)
    verdict = C.classify_88b(vb, models["SPELL-ANY"], models["SET"])

    print(f"\n=== {label} (N={vb['N']} lines) -> VERDICT: {verdict} ===", flush=True)
    print(f"  VOYNICH    : R={vb['R_prereg']:.3f} z_S={vb['M2_zS']:+.2f} z_Cs={vb['M3_zCs']:+.2f} D={vb['M4_D']:.3f} B18={vb['M5_B18']}/18 (P_z={vb['P_z']:+.2f})", flush=True)
    for kind in ("SPELL-ANY", "SPELL-TOP10", "SET"):
        s = models[kind]
        print(f"  {kind:11s}: R={s['R_prereg'][0]:.3f}+-{s['R_prereg'][1]:.3f} "
              f"z_S={s['M2_zS'][0]:+.1f}+-{s['M2_zS'][1]:.1f} "
              f"z_Cs={s['M3_zCs'][0]:+.2f}+-{s['M3_zCs'][1]:.2f} "
              f"D={s['M4_D'][0]:.3f}+-{s['M4_D'][1]:.3f} "
              f"B18={s['M5_B18'][0]:.1f}+-{s['M5_B18'][1]:.1f}", flush=True)
    if label in ("EVAL", "FULL"):
        print(f"  Top-18 stems ({label}):")
        for st in r_voy["obs"]["stems"]:
            bp = {u: n for u, n in st["by_prefix"].items() if n}
            print(f"    {st['stem'].replace('.', ''):10s} bare={st['O_bare']:3d} pfx={st['O_pfx']:3d} O/E={st['O_fam']:3d}/{st['E_fam_LM']:5.1f} ratio={st['ratio']:.2f} {bp}", flush=True)

    return {
        "label": label,
        "verdict": verdict,
        "voynich": vb,
        "models_30seeds": models,
        "stems": r_voy["obs"]["stems"],
        "r_u": r_voy["obs"]["r_u"],
        "holm": r_voy["summary"]["holm"],
    }


def main():
    t0 = time.time()
    pilot_path = C.RES / "controls_pilot88b.json"
    if not pilot_path.exists():
        raise SystemExit("ERROR: Run scripts127/1271_controls_pilot.py BEFORE Voynich!")
    pilot = json.loads(pilot_path.read_text())
    if not pilot.get("all_controls_pass"):
        raise SystemExit("ERROR: Controls pilot failed! Inspect results88b/controls_pilot88b.json.")

    v0 = L88.voynich_corp()
    v_rec = C.recarve(v0)
    fit_pages = L88.quire_pages(v_rec, "fit")
    eval_pages = L88.quire_pages(v_rec, "eval")
    pfx_fit = tuple(pilot["pfx_fit"])
    cal_fit = C.calibrate_88b(v_rec, fit_pages, pfx_fit)

    # Also compute FIT-calibrated models separately on Currier A FIT and Currier B FIT
    pages_A = {p for p, cu in zip(v_rec.pg, v_rec.cu) if cu == "A"}
    pages_B = {p for p, cu in zip(v_rec.pg, v_rec.cu) if cu == "B"}
    cal_A = C.calibrate_88b(v_rec, fit_pages & pages_A, pfx_fit)
    cal_B = C.calibrate_88b(v_rec, fit_pages & pages_B, pfx_fit)

    out = {"generated_at": time.strftime("%Y-%m-%d %H:%M:%S"), "pfx_fit": list(pfx_fit), "targets": {}}
    with mp.get_context("fork").Pool(4) as pool:
        out["targets"]["EVAL"] = eval_target("EVAL", v_rec, pfx_fit, L88.line_filter(v_rec, eval_pages), cal_fit, pool)
        out["targets"]["FULL"] = eval_target("FULL", v_rec, pfx_fit, None, cal_fit, pool)
        out["targets"]["CURRIER_A"] = eval_target("CURRIER_A", v_rec, pfx_fit, L88.line_filter(v_rec, pages_A), cal_A, pool)
        out["targets"]["CURRIER_B"] = eval_target("CURRIER_B", v_rec, pfx_fit, L88.line_filter(v_rec, pages_B), cal_B, pool)
        out["targets"]["CURRIER_A_EVAL"] = eval_target("CURRIER_A_EVAL", v_rec, pfx_fit, L88.line_filter(v_rec, eval_pages & pages_A), cal_A, pool)
        out["targets"]["CURRIER_B_EVAL"] = eval_target("CURRIER_B_EVAL", v_rec, pfx_fit, L88.line_filter(v_rec, eval_pages & pages_B), cal_B, pool)

        # Sensitivity: published Round 88 carving (unsplit, s/d/t/o/sh) on EVAL for direct comparison
        r_old = L88.score(v0, L88.PFX_V, L88.line_filter(v0, eval_pages), n_null=30, seed0=127999, pool=pool, lm=True)
        out["reference_round88_published_eval"] = C.brief_score(r_old)

    out["elapsed_sec"] = round(time.time() - t0, 2)
    out_path = C.RES / "voynich88b.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved {out_path} in {out['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
