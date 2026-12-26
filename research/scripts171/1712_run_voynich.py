#!/usr/bin/env python3
"""Round 171: Voynich run. Prereg: PREREG171_CURRIER_A_STEP.md. Requires results171/controls_power171.json (controls first).
Output: results171/currier_a_step171.json. Real data: 600 half-sample replicates, 499 permutations; own-shuffle null 40 seeds."""
import json
import multiprocessing as mp
import pathlib
import random
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common171 as C  # noqa: E402
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("m1711", str(pathlib.Path(__file__).resolve().parent / "1711_controls_power.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

G = {}


def own_shuffle(args):
    key, seed = args
    inl, brk = G["S"][key]
    rng = random.Random(seed)
    bi, bb = C.shuffle_right(inl, rng), C.shuffle_right(brk, rng)
    o = C.analyse(bi, bb, C.Att(bi + G["REF"][key[0]]), seed=seed, n_boot=0, R_obs=30)
    return {"step_P": o["step_P"], "step_W": o["step_W"], "in_P": o["P_inline"]["excess"], "brk_P": o["P_break"]["excess"],
            "in_W": o["W_inline_excess"], "brk_W": o["W_break_excess"]}


def verdict(o, power):
    if o.get("na"):
        return "N/A_FEWER_THAN_30_BREAKS"
    if o["rule_step_P"]:
        return "STEP"
    if o["P_inline"]["p"] >= 0.05:
        return "NO_INLINE_DEPENDENCE"
    gate = power is not None and power["P"]["c_B_size"]["detect_P"] >= 0.8 and power["null"]["fp_rate_P"] <= 0.10
    return "NO_STEP_POWERED" if gate else "BLIND"


def main():
    t0 = time.time()
    cp = json.load(open(C.RES / "controls_power171.json"))
    if not cp.get("reproduction", {}).get("pass") or "power" not in cp:
        raise SystemExit("controls/power stage incomplete")
    S1, all1 = M.strata_arm1()
    S2, all2 = M.strata_arm2()
    att1, att2 = C.Att(all1), C.Att(all2)
    G["S"] = {("arm1", k): v for k, v in S1.items()}
    G["S"].update({("arm2", k): v for k, v in S2.items()})
    G["REF"] = {"arm1": S1["B"][0], "arm2": S2["B_all"][0]}
    out = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "arms": {}}
    pool = mp.get_context("fork").Pool(6)
    for arm, S, att in (("arm1", S1, att1), ("arm2", S2, att2)):
        out["arms"][arm] = {}
        for st, (inl, brk) in S.items():
            o = C.analyse(inl, brk, att, seed=171, n_boot=600, R_obs=499, R_boot=12)
            pw = cp["power"].get(f"{arm}:{st}")
            o["power_gate"] = None if pw is None else {"detect_B_size": pw["P"]["c_B_size"]["detect_P"], "detect_A_size": pw["P"]["a_A_observed"]["detect_P"],
                                                      "fp": pw["null"]["fp_rate_P"], "W_detect_B_size": pw["W"]["c_B_size"]["detect_W"]}
            o["verdict_P"] = verdict(o, pw)
            if not o.get("na"):
                nul = pool.map(own_shuffle, [((arm, st), 9000 + s) for s in range(40)])
                sp = np.array([r["step_P"] for r in nul]); sw = np.array([r["step_W"] for r in nul])
                o["own_shuffle_null"] = {"n_seeds": 40, "step_P_mean": float(sp.mean()), "step_P_sd": float(sp.std(ddof=1)),
                                         "step_P_z": float((o["step_P"] - sp.mean()) / sp.std(ddof=1)),
                                         "step_P_ratio": float(o["step_P"] / sp.mean()) if sp.mean() > 0 else None,
                                         "step_W_mean": float(sw.mean()), "step_W_sd": float(sw.std(ddof=1)),
                                         "step_W_z": float((o["step_W"] - sw.mean()) / sw.std(ddof=1)),
                                         "in_P_mean": float(np.mean([r["in_P"] for r in nul])), "in_P_sd": float(np.std([r["in_P"] for r in nul], ddof=1))}
            out["arms"][arm][st] = o
            if not o.get("na"):
                print(arm, st, "n", o["n_inline"], o["n_break"], "inP %.4f(z%+.1f) brkP %.4f(p%.3f) stepP %.4f CI[%.3f,%.3f] stepW %.4f CI[%.3f,%.3f] -> %s | W rule %s"
                      % (o["P_inline"]["excess"], o["P_inline"]["z"], o["P_break"]["excess"], o["P_break"]["p"], o["step_P"], *o["step_P_ci"],
                         o["step_W"], *o["step_W_ci"], o["verdict_P"], o["rule_step_W"]), flush=True)
            else:
                print(arm, st, "n/a", o["n_inline"], o["n_break"], flush=True)
    out["elapsed_sec"] = round(time.time() - t0, 1)
    json.dump(out, open(C.RES / "currier_a_step171.json", "w"), indent=2)
    print("done", out["elapsed_sec"], flush=True)


if __name__ == "__main__":
    main()
