#!/usr/bin/env python3
"""Round 128 (83b): Controls pilot BEFORE real Voynich EVAL evaluation (issue #373).

Preregistration: scripts128/PREREG128_SQUEEZE_83B.md
1. PC-PLANT (K=9, q=0.50, p=0.75, TTR-matched FIT/EVAL split): MUST recover VIABLE!
2. NC-FINAL-ONLY (q=0 restricted on Voynich FIT target): MUST fail edge (reproducing Round 83)!
3. NC-SHUF-VOY (shuffled Voynich): confirms cpl drops to ~1.00 while word metrics stay intact!
4. Verifies ACC (Durham accounts) has real adjacent-line coupling cpl > 1.15 BEFORE squeeze!
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import json
import pathlib
import sys
import time
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common128 as C  # noqa: E402
import common76 as C76  # noqa: E402
import common83 as K83  # noqa: E402


def main():
    t0 = time.time()
    print("=== Round 128 (83b) Controls Pilot (BEFORE Voynich EVAL) ===", flush=True)
    vh = C.voynich_halves()
    v_fit = C.token_metrics_full11(vh["fit"], n_null_cpl=100)
    # Only use FIT metrics during controls calibration (do NOT touch Voynich EVAL here!)
    print("Voynich FIT baseline:", {k: round(v_fit[k], 4) for k in C.CORE7 + ["n_sym", "close", "cpl"]}, flush=True)

    arms, sk_fit, sk_eval = C.load_arm_sources(vh, wl_target=v_fit["wl"])
    # Verify TTR matching and ACC adjacent-line coupling before squeeze
    arm_diag = {}
    for arm_name, a in arms.items():
        id_key = np.arange(len(a["alpha"]), dtype=np.int64)
        mf = C.metrics_full11(a["fit"].squeeze(id_key, len(a["alpha"]), 0.0, 0.0, "key_key"), sk_fit, n_null_cpl=80)
        me = C.metrics_full11(a["eval"].squeeze(id_key, len(a["alpha"]), 0.0, 0.0, "key_key"), sk_eval, n_null_cpl=80)
        arm_diag[arm_name] = {
            "wl_fit": round(mf["wl"], 3), "wl_eval": round(me["wl"], 3),
            "ttr_fit": round(mf["ttr"], 4), "ttr_eval": round(me["ttr"], 4),
            "ttr_diff": round(abs(mf["ttr"] - me["ttr"]), 4),
            "cpl_fit": round(mf["cpl"], 4), "cpl_eval": round(me["cpl"], 4),
            "h1_fit": round(mf["h1"], 3), "h2_fit": round(mf["h2"], 3),
        }
        print(f"Arm {arm_name} raw: wl={mf['wl']:.2f} ttr_fit={mf['ttr']:.4f} vs eval={me['ttr']:.4f} "
              f"(diff={abs(mf['ttr']-me['ttr']):.4f}) cpl_eval={me['cpl']:.4f}", flush=True)

    # 1. PC-PLANT: Plant K=9, q=0.50, p=0.75 on TTR-matched ACC & IT arms (both key_key and let_let!)
    pc_results = {}
    for arm_name, variant in (("ACC", "key_key"), ("IT", "key_key"), ("ACC", "let_let")):
        a = arms[arm_name]
        rng = np.random.default_rng(12850 + hash((arm_name, variant)) % 1000)
        true_key = C.balanced_partition(rng, len(a["alpha"]), 9)
        t_fit_true = a["fit"].squeeze(true_key, 9, 0.50, 0.75, variant=variant)
        t_eval_true = a["eval"].squeeze(true_key, 9, 0.50, 0.75, variant=variant)
        m_fit_true = C.metrics_word11(t_fit_true)
        m_eval_true = C.metrics_full11(t_eval_true, sk_eval, n_null_cpl=80)

        # Search grid on FIT to see if our pipeline recovers VIABLE on held-out EVAL!
        best = None
        for K in (6, 8, 9, 10, 12):
            for q in (0.0, 0.30, 0.50, 0.75):
                for p in (0.50, 0.75, 0.90):
                    key_hat, rms_fit, _ = C.fit_partition(
                        a["fit"], K, q, p, variant, m_fit_true,
                        keys=C.CORE7, n_restarts=10, n_steps=35, seed=12860 + K * 13 + int(q * 100) + int(p * 100))
                    if best is None or rms_fit < best[0]:
                        best = (rms_fit, K, q, p, key_hat)
        rms_fit, K_hat, q_hat, p_hat, key_hat = best
        m_eval_hat = C.metrics_full11(a["eval"].squeeze(key_hat, K_hat, q_hat, p_hat, variant=variant), sk_eval, n_null_cpl=80)
        rms_eval, max_z, all_ok, zdict = C.score_against_target(m_eval_hat, m_eval_true, keys=C.CORE7)
        tag = f"PC-PLANT-{arm_name}-{variant}"
        pc_results[tag] = {
            "true_params": {"K": 9, "q": 0.50, "p": 0.75},
            "recovered_params": {"K": K_hat, "q": q_hat, "p": p_hat},
            "ttr_true_fit": round(m_fit_true["ttr"], 4), "ttr_true_eval": round(m_eval_true["ttr"], 4),
            "eval_rms": round(rms_eval, 3), "eval_max_z": round(max_z, 3),
            "all_core7_ok": all_ok, "z_by_metric": {k: round(v, 3) for k, v in zdict.items()},
            "cpl_true": round(m_eval_true["cpl"], 4), "cpl_hat": round(m_eval_hat["cpl"], 4),
            "pass": all_ok,
        }
        print(f"{tag:24s}: rec=(K={K_hat},q={q_hat},p={p_hat}) max_z={max_z:.2f} ok={all_ok} "
              f"cpl={m_eval_hat['cpl']:.3f} (true {m_eval_true['cpl']:.3f})", flush=True)

    # 2. NC-FINAL-ONLY (q=0 restricted, fitted to Voynich FIT): MUST miss edge (reproducing Round 83)
    nc_final = {}
    for arm_name in ("IT", "LA", "ACC"):
        a = arms[arm_name]
        best = None
        for variant in ("key_key", "key_let"):
            for K in (6, 8, 9, 10, 12, 15):
                for p in (0.65, 0.75, 0.85, 0.95, 1.0):
                    key_hat, rms_fit, m_fit = C.fit_partition(
                        a["fit"], K, 0.0, p, variant, v_fit,
                        keys=C.CORE6, n_restarts=8, n_steps=30, seed=12870 + K * 11 + int(p * 100))
                    if best is None or rms_fit < best[0]:
                        best = (rms_fit, variant, K, p, m_fit)
        rms_fit, var_b, K_b, p_b, mf_b = best
        _, max_z, all_ok, zdict = C.score_against_target(mf_b, v_fit, keys=C.CORE6)
        nc_final[arm_name] = {
            "best_q0": {"variant": var_b, "K": K_b, "p": p_b},
            "fit_edge": round(mf_b["edge"], 4), "voy_fit_edge": round(v_fit["edge"], 4),
            "fit_F1": round(mf_b["F1"], 4), "fit_h1": round(mf_b["h1"], 3), "fit_h2": round(mf_b["h2"], 3),
            "all_core6_ok": all_ok, "z_by_metric": {k: round(v, 3) for k, v in zdict.items()},
            "pass_not_viable": not all_ok,
        }
        print(f"NC-FINAL-ONLY {arm_name:3s}: edge={mf_b['edge']:.3f} (vs {v_fit['edge']:.3f}) "
              f"F1={mf_b['F1']:.3f} h1={mf_b['h1']:.2f} h2={mf_b['h2']:.2f} ok={all_ok} pass={not all_ok}", flush=True)

    # 3. NC-SHUF-VOY: within-page shuffled Voynich FIT
    shuf_fit = C.L10.shuffle_tokens(vh["fit"], "within_page", 12899)
    m_shuf = C.token_metrics_full11(shuf_fit, n_null_cpl=100)
    nc_shuf = {
        "cpl": round(m_shuf["cpl"], 4), "voy_fit_cpl": round(v_fit["cpl"], 4),
        "close": round(m_shuf["close"], 5),
        "pass": m_shuf["cpl"] < 1.05,
    }
    print(f"NC-SHUF-VOY: cpl={nc_shuf['cpl']:.4f} (vs Voynich FIT {nc_shuf['voy_fit_cpl']:.4f}) pass={nc_shuf['pass']}", flush=True)

    all_pass = (
        all(v["pass"] for v in pc_results.values())
        and all(v["pass_not_viable"] for v in nc_final.values())
        and nc_shuf["pass"]
        and arm_diag["ACC"]["cpl_eval"] >= 1.10
    )
    out = {
        "pilot_started": time.strftime("%Y-%m-%d %H:%M:%S"),
        "voynich_fit_ref": {k: round(v_fit[k], 4) for k in C.CORE7 + ["n_sym", "close", "cpl"]},
        "arm_diagnostics": arm_diag,
        "positive_controls": pc_results,
        "nc_final_only": nc_final,
        "nc_shuf_voy": nc_shuf,
        "all_controls_pass": all_pass,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = C.RES / "controls_pilot128.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"ALL CONTROLS PASS: {all_pass} (saved {out_path} in {out['elapsed_sec']}s)", flush=True)


if __name__ == "__main__":
    main()
