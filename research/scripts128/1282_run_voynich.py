#!/usr/bin/env python3
"""Round 128 (83b): Real Voynich held-out EVAL evaluation of initial+final positional-sign squeeze (#373).

Preregistration: scripts128/PREREG128_SQUEEZE_83B.md
MUST only be run AFTER scripts128/1281_controls_pilot.py passes ALL control gates.
Fits (K, q, p, partition) strictly on FIT across IT, LA, and line-coupled ACC for all 3 variants
(key_key, key_let, let_let), then evaluates strictly on held-out Voynich EVAL!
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
import common128 as C  # noqa: E402


def _search_task(args):
    arm_name, variant, K, q, p, src_fit, target_fit, tol = args
    key_hat, rms_fit, m_fit = C.fit_partition(
        src_fit, K, q, p, variant, target_fit, tol=tol, keys=C.CORE6,
        n_restarts=12, n_steps=40, seed=128100 + hash((arm_name, variant, K, q, p)) % 100000)
    return {
        "arm": arm_name, "variant": variant, "K": K, "q": q, "p": p,
        "rms_fit": rms_fit, "m_fit": m_fit, "key": key_hat.tolist(),
    }


def main():
    t0 = time.time()
    pilot_path = C.RES / "controls_pilot128.json"
    if not pilot_path.exists():
        raise SystemExit("ERROR: Run scripts128/1281_controls_pilot.py BEFORE Voynich EVAL!")
    pilot = json.loads(pilot_path.read_text())
    if not pilot.get("all_controls_pass"):
        raise SystemExit("ERROR: Controls pilot failed! Inspect results128/controls_pilot128.json.")

    vh = C.voynich_halves()
    v_fit = C.token_metrics_full11(vh["fit"], n_null_cpl=150)
    v_eval = C.token_metrics_full11(vh["eval"], n_null_cpl=150)

    # Empirical own-half tolerance = max(DEFAULT_TOL, |v_fit - v_eval|)
    own_diff = {k: abs(v_fit[k] - v_eval[k]) for k in C.CORE7 + ["cpl"]}
    tol = {k: max(C.DEFAULT_TOL[k], own_diff[k]) for k in C.DEFAULT_TOL}
    print("=== Round 128 (83b): Real Voynich Held-Out EVAL ===", flush=True)
    print("Voynich FIT :", {k: round(v_fit[k], 4) for k in C.CORE7 + ["n_sym", "close", "cpl"]}, flush=True)
    print("Voynich EVAL:", {k: round(v_eval[k], 4) for k in C.CORE7 + ["n_sym", "close", "cpl"]}, flush=True)
    print("Tolerance   :", {k: round(tol[k], 4) for k in C.CORE7 + ["cpl"]}, flush=True)

    arms, sk_fit, sk_eval = C.load_arm_sources(vh, wl_target=v_fit["wl"])

    # Build full grid search jobs on FIT ONLY
    K_grid = [6, 8, 9, 10, 12, 15, 18, 22]
    q_grid = [0.0, 0.30, 0.45, 0.55, 0.70, 0.85, 1.0]
    p_grid = [0.55, 0.70, 0.75, 0.85, 0.95]
    variants = ["key_key", "key_let", "let_let"]

    jobs = []
    for arm_name in ("IT", "LA", "ACC"):
        a = arms[arm_name]
        for variant in variants:
            for K in K_grid:
                if K > len(a["alpha"]):
                    continue
                for q in q_grid:
                    for p in p_grid:
                        jobs.append((arm_name, variant, K, q, p, a["fit"], v_fit, tol))
    print(f"Searching {len(jobs)} (arm, variant, K, q, p) configurations on FIT...", flush=True)

    with mp.get_context("fork").Pool(4) as pool:
        results = pool.map(_search_task, jobs)

    # Evaluate top FIT-selected configs per (arm, variant) AND top-3 overall strictly on held-out EVAL!
    by_av = {}
    for r in results:
        k = (r["arm"], r["variant"])
        by_av.setdefault(k, []).append(r)

    eval_table = []
    any_viable_core6 = False
    any_viable_full = False

    # Also build Pareto summary: among ALL configs on FIT that match F1 AND edge (|z_F1|<=1 & |z_edge|<=1),
    # what are the closest achievable (h1, h2, n_sym99) on EVAL?
    edge_f1_ok_configs = []

    for (arm_name, variant), lst in sorted(by_av.items()):
        lst.sort(key=lambda x: x["rms_fit"])
        top = lst[0]
        a = arms[arm_name]
        key_arr = np.asarray(top["key"], dtype=np.int64)
        K_eff = min(top["K"], len(a["alpha"]))
        m_ev = C.metrics_full11(a["eval"].squeeze(key_arr, K_eff, top["q"], top["p"], variant=variant), sk_eval, n_null_cpl=150)
        rms_ev, max_z6, ok6, z6 = C.score_against_target(m_ev, v_eval, tol=tol, keys=C.CORE6)
        _, max_z7, ok7, z7 = C.score_against_target(m_ev, v_eval, tol=tol, keys=C.CORE7)
        cpl_ok = m_ev["cpl"] >= 1.10
        if ok6:
            any_viable_core6 = True
            if arm_name == "ACC" and cpl_ok:
                any_viable_full = True

        row = {
            "arm": arm_name, "variant": variant,
            "K": top["K"], "q": top["q"], "p": top["p"],
            "rms_fit": round(top["rms_fit"], 3),
            "rms_eval_core6": round(rms_ev, 3),
            "max_z_core6": round(max_z6, 3),
            "ok_core6": ok6, "ok_core7": ok7, "cpl_ok": cpl_ok,
            "eval_metrics": {k: round(m_ev[k], 4) for k in C.CORE7 + ["n_sym", "close", "cpl"]},
            "eval_z": {k: round(v, 2) for k, v in z7.items()},
        }
        eval_table.append(row)
        print(f"  {arm_name:3s} {variant:7s} K={top['K']:2d} q={top['q']:.2f} p={top['p']:.2f} | "
              f"h2={m_ev['h2']:.3f}({z6['h2']:+.1f}) h1={m_ev['h1']:.3f}({z6['h1']:+.1f}) "
              f"F1={m_ev['F1']:.3f}({z6['F1']:+.1f}) edge={m_ev['edge']:.3f}({z6['edge']:+.1f}) "
              f"n99={int(m_ev['n_sym99']):2d}({z6['n_sym99']:+.1f}) ttr={m_ev['ttr']:.3f} cpl={m_ev['cpl']:.3f} "
              f"| ok6={ok6}", flush=True)

        # Pareto check: best h2/h1 among configs matching BOTH F1 and edge on FIT
        fe_ok = [x for x in lst if abs(x["m_fit"]["F1"] - v_fit["F1"]) <= tol["F1"]
                 and abs(x["m_fit"]["edge"] - v_fit["edge"]) <= tol["edge"]]
        if fe_ok:
            # Sort by joint (h1, h2) distance on FIT
            fe_ok.sort(key=lambda x: ((x["m_fit"]["h2"] - v_fit["h2"]) / tol["h2"]) ** 2 + ((x["m_fit"]["h1"] - v_fit["h1"]) / tol["h1"]) ** 2)
            best_fe = fe_ok[0]
            k_fe = np.asarray(best_fe["key"], dtype=np.int64)
            m_fe_ev = C.metrics_word11(a["eval"].squeeze(k_fe, min(best_fe["K"], len(a["alpha"])), best_fe["q"], best_fe["p"], variant=variant))
            _, mz_fe, ok6_fe, z_fe = C.score_against_target(m_fe_ev, v_eval, tol=tol, keys=C.CORE6)
            edge_f1_ok_configs.append({
                "arm": arm_name, "variant": variant, "K": best_fe["K"], "q": best_fe["q"], "p": best_fe["p"],
                "n_fe_ok_on_fit": len(fe_ok),
                "eval_h2": round(m_fe_ev["h2"], 3), "eval_h1": round(m_fe_ev["h1"], 3),
                "eval_F1": round(m_fe_ev["F1"], 3), "eval_edge": round(m_fe_ev["edge"], 3),
                "eval_n99": int(m_fe_ev["n_sym99"]), "eval_ttr": round(m_fe_ev["ttr"], 3),
                "ok6": ok6_fe, "z": {k: round(v, 2) for k, v in z_fe.items()},
            })

    verdict = "VIABLE" if any_viable_core6 else "NOT_VIABLE"
    print(f"\n=== FINAL VERDICT (held-out EVAL): {verdict} (any_core6={any_viable_core6}, acc_full={any_viable_full}) ===", flush=True)
    print("Pareto check (best h1/h2 on EVAL among configs matching F1 & edge on FIT):")
    for r in edge_f1_ok_configs:
        print(f"  {r['arm']:3s} {r['variant']:7s} K={r['K']:2d} q={r['q']:.2f} p={r['p']:.2f} -> "
              f"h2={r['eval_h2']:.3f} (voy {v_eval['h2']:.3f}), h1={r['eval_h1']:.3f} (voy {v_eval['h1']:.3f}), "
              f"F1={r['eval_F1']:.3f}, edge={r['eval_edge']:.3f}, n99={r['eval_n99']} (voy {int(v_eval['n_sym99'])}) ok6={r['ok6']}", flush=True)

    out = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "voynich_fit": {k: round(v_fit[k], 4) for k in C.CORE7 + ["n_sym", "close", "cpl"]},
        "voynich_eval": {k: round(v_eval[k], 4) for k in C.CORE7 + ["n_sym", "close", "cpl"]},
        "tolerances": {k: round(tol[k], 4) for k in tol},
        "eval_best_by_arm_variant": eval_table,
        "pareto_when_F1_and_edge_match": edge_f1_ok_configs,
        "verdict": verdict,
        "any_viable_core6": any_viable_core6,
        "any_viable_with_cpl": any_viable_full,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    out_path = C.RES / "squeeze83b_voynich.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path} in {out['elapsed_sec']}s", flush=True)


if __name__ == "__main__":
    main()
