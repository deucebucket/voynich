#!/usr/bin/env python3
"""Round 19r: rule-10 rerun of round 19's same-line doubling (test 1) and first-line step (test 3, K02).

    python3 rounds_rerun/R19r/scripts/r19r_run.py doubling --scale ci --out <scratch>.json
    python3 rounds_rerun/R19r/scripts/r19r_run.py step     --scale ci --out <scratch>.json
    python3 rounds_rerun/R19r/scripts/r19r_run.py doubling --scale full        # results19r/eval_19r_doubling.json
    python3 rounds_rerun/R19r/scripts/r19r_run.py step     --scale full        # results19r/eval_19r_step.json

Preregistration: rounds_rerun/R19r/PREREG19R_DOUBLING_STEP.md.  Statistics: stats19r.py.
"""
import argparse
import pathlib
import random
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "rounds_rerun"))
import rerun_common as RC  # noqa: E402
import stats19r as S19  # noqa: E402
from lib_r10 import controls as K, nulls as N, paths, power as P, results as W, strata as S, transcriptions as T  # noqa: E402
from lib_r10.frame import Frame  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402

ROUND = "19r"
PREREG = "rounds_rerun/R19r/PREREG19R_DOUBLING_STEP.md"
SCALES = {
    "ci": dict(n_seeds=30, control_seeds=30, plant_seeds=30, detect_seeds=20, pilot=True),
    "full": dict(n_seeds=3000, control_seeds=200, plant_seeds=30, detect_seeds=200, pilot=False),
}
STEP_SCALES = {
    "ci": dict(n_seeds=20, control_seeds=20, plant_seeds=30, detect_seeds=12, pilot=True),
    "full": dict(n_seeds=2000, control_seeds=200, plant_seeds=30, detect_seeds=200, pilot=False),
}
SEED0 = 19000
Z_DETECT = 4.0
RATIO_MIN = 1.10          # round 19 criteria.json test 1: ratio >= 1.10 and z >= 4
FPR_MAX = 0.10
NC_Z = 4.0
DOUBLING_BLOCKS = [      # (transcription, carving, spaces, axes)
    ("zl", "glyph", "split", ("all", "currier")),
    ("zl", "glyph", "merge", ("all", "currier")),
    ("rf", "glyph", "split", ("all", "currier")),
    ("rf", "glyph", "merge", ("all", "currier")),
    ("it", "glyph", "split", ("all", "currier")),
    ("gc", "raw", "split", ("all", "currier")),
    ("gc", "raw", "merge", ("all", "currier")),
]
MIN_TOKENS_ADEQUATE = 18693       # prereg: 90% power at the original z +4.44, alpha 0.05 (power.n_for_power_from_pilot)
EFFECTS_DOUBLING = (0.03, 0.05, 0.10, 0.20, 0.29, 0.50, 1.00)   # planted excess over the null expectation
DIRECTION = {"doubles": "greater", "doubles_ex_top2": "greater"}
STEP_DIRECTION = {"ll_step_minus_decay": "greater", "dll_best": "greater", "paired_z_decay_minus_step_line": "less"}
EVA = ("zl", "rf", "it")


# ------------------------------------------------------------------ doubling
def run_block(tid, carving, spaces, axes, n_seeds, control_seeds):
    return S.run_grid({"d19": S19.doubles_stats}, transcriptions=(tid,), carvings=(carving,), spaces=(spaces,),
                      axes=axes, n_seeds=n_seeds, control_seeds=control_seeds, seed0=SEED0, direction=DIRECTION)


def plant_doubling(base, effect, seed):
    """Within-page shuffle of the base, then each adjacent same-line pair (no brk) becomes an exact repeat with
    probability p = effect * E / M (E expected doubles under the shuffle, M eligible pairs), the round 19
    'planted reduplication' mechanism with the rate set by the excess it should create."""
    L = paths.ensure_lib10()
    toks = L.shuffle_tokens(base, "within_page", seed)
    if effect <= 0:
        return toks
    F = Frame.from_tokens(toks)
    M = S19.doubles_mask(F)
    E = _expected(F, M)
    p = effect * E / M.sum()
    rng = random.Random(seed + 91)
    out = [dict(t) for t in toks]
    prev = out[0]["w"], out[0]["u"]
    for i in range(1, len(out)):
        if M[i - 1] and rng.random() < p:
            out[i]["w"], out[i]["u"] = prev
        prev = out[i]["w"], out[i]["u"]
    return out


def _expected(F, M):
    rng = np.random.default_rng(5)
    vals = []
    for s in range(20):
        G = F.permuted("within_page", int(rng.integers(1 << 30)))
        vals.append(float((M & (G.wid[:-1] == G.wid[1:])).sum()))
    return float(np.mean(vals))


def detect_doubling(n_draws):
    def detect(tokens, seed):
        r = N.run_null(S19.doubles_only, Frame.from_tokens(tokens), "within_page", n_draws, seed0=seed * 7919,
                       min_draws=n_draws)["doubles"]
        z = r["z"] if r["z"] is not None else 0.0
        ratio = r["ratio"] if r["ratio"] is not None else 0.0
        return {"detected": bool(z >= Z_DETECT and ratio >= RATIO_MIN), "stat": z, "z_only": bool(z >= Z_DETECT)}
    return detect


def doubling_gates(cells, power):
    G = GateSet(ROUND)
    lang = ("latin_bede", "latin_caesar", "italian_dante", "italian_prose", "latin_encrypted")
    for c in lang:
        g1, g2 = f"NC {c}: doubles z < +{NC_Z:g} in every cell", f"AV {c}: doubling avoided (z <= -{NC_Z:g}) in every 'all' stratum"
        G.expect(g1, g2)
        for cell in cells:
            if cell.get("not_applicable") or cell.get("skipped") or cell.get("statistic") != "doubles":
                continue
            z = cell["controls"][c].get("z")
            run = f"{cell['transcription']}/{cell['spaces']}/{cell['stratum']}"
            if not cell.get("pilot"):
                G.record(g1, passed=z is not None and z < NC_Z, value=z, threshold=f"z < {NC_Z:g}", run=run)
            if cell["stratum"] == "all":
                G.record(g2, passed=z is not None and z <= -NC_Z, value=z, threshold=f"z <= -{NC_Z:g}", run=run)
    g, gt = f"NC voynich_shuffled: doubles |z| < {NC_Z:g} in every cell", "PCT timm_generated: doubles z >= +4 in every 'all' stratum (self-citation doubling is seen)"
    G.expect(g, gt)
    for cell in cells:
        if cell.get("not_applicable") or cell.get("skipped") or cell.get("statistic") != "doubles":
            continue
        run = f"{cell['transcription']}/{cell['spaces']}/{cell['stratum']}"
        z = cell["controls"]["voynich_shuffled"].get("z")
        if not cell.get("pilot"):
            G.record(g, passed=z is not None and abs(z) < NC_Z, value=z, threshold=f"|z| < {NC_Z:g}", run=run)
        if cell["stratum"] == "all":
            zt = cell["controls"]["timm_generated"].get("z")
            G.record(gt, passed=zt is not None and zt >= NC_Z, value=zt, threshold=f"z >= {NC_Z:g}", run=run)
    curve = {r["effect"]: r for r in power["planted_doubling"]["curve"]}
    for e in (1.00, 0.50):
        G.record(f"PC planted doubling, excess +{int(e * 100)}%: detection >= 0.90", passed=curve[e]["rate"] >= 0.9,
                 value=curve[e]["rate"], threshold=f">= 0.90 of {curve[e]['n_seeds']} seeds", run="zl plant")
    fp = power["planted_doubling"]
    G.record("FPR effect 0 (shuffled ZL): detection <= 0.10", passed=fp["false_positive"]["rate"] <= FPR_MAX,
             value=fp["false_positive"]["rate"], threshold="<= 0.10", run="zl plant")
    for name, rec in fp["negatives"].items():
        G.record(f"FPR {name}: detection <= 0.10", passed=rec["rate"] <= FPR_MAX, value=rec["rate"], threshold="<= 0.10",
                 run="zl negatives")
    return G.verdict()


def doubling_verdict(cells, gv):
    idx = RC.cell_index(cells)

    def get(t, sp, s):
        carving = "raw" if t == "gc" else "glyph"
        return idx.get((t, carving, sp, s, "doubles"))

    def excess(c):
        return bool(c and c["z"] is not None and c["z"] >= Z_DETECT and c["ratio"] >= RATIO_MIN and c["p_emp"] < 0.05)

    def same_sign(c):
        return bool(c and c["z"] is not None and c["ratio"] is not None and c["ratio"] > 1 and c["p_emp"] < 0.05)

    zl = get("zl", "split", "all")
    repl = {f"{t}/split/all": same_sign(get(t, "split", "all")) for t in ("rf", "it", "gc")}
    repl.update({f"{t}/merge/all": same_sign(get(t, "merge", "all")) for t in ("zl", "rf", "gc")})
    zlB = get("zl", "split", "currier=B")
    zlB_ok = same_sign(zlB)
    if not gv["all_passed"]:
        v = "BLIND"
    elif not excess(zl):
        v = "DOES_NOT_REPLICATE"
    elif all(repl.values()) and zlB_ok:
        v = "REPLICATES"
    else:
        v = "NARROWER"
    return {"verdict": v, "zl_split_all_excess": excess(zl), "replication_cells_same_sign_p05": repl,
            "zl_split_B_same_sign_p05": zlB_ok, "failed_gates": gv["failed"]}


def run_doubling(a):
    cfg = SCALES[a.scale]
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.0f}s] {m}", flush=True)  # noqa: E731
    jobs = [(run_block, dict(tid=t, carving=c, spaces=s, axes=ax, n_seeds=cfg["n_seeds"],
                             control_seeds=cfg["control_seeds"])) for t, c, s, ax in DOUBLING_BLOCKS]
    cells = [c for blk in RC.run_blocks(jobs, a.workers) for c in blk]
    log(f"grid: {len(cells)} cells")
    for c in cells:
        c["primary"] = (c["transcription"], c["spaces"], c["stratum"], c["statistic"]) == ("zl", "split", "all", "doubles")
    prim = [c for c in cells if c["primary"]]
    for c in prim:
        c["p_holm_primary"] = c["p_emp"]            # a family of one: the single preregistered confirmatory cell
    holm_all = S.apply_holm(cells)

    def tokens_of(c):
        return c["n_items"]
    RC.flag_pilot(cells, lambda c: (c["n_items"] >= MIN_TOKENS_ADEQUATE, c["n_items"], MIN_TOKENS_ADEQUATE))
    base = T.load("zl", "running", "glyph")
    neg = K.load_set("zl", "glyph", "split", include=("latin_bede", "latin_caesar", "italian_dante", "italian_prose",
                                                     "latin_encrypted"))
    RC.patch_parallel_power(a.workers)
    power = {"planted_doubling": P.power_curve(plant_doubling, detect_doubling(cfg["detect_seeds"]), base,
                                               EFFECTS_DOUBLING, n_seeds=cfg["plant_seeds"], negatives=neg)}
    pc = power["planted_doubling"]
    log(f"power: {[(r['effect'], r['rate']) for r in pc['curve']]} fpr {pc['false_positive']['rate']}")
    gv = doubling_gates(cells, power)
    vd = doubling_verdict(cells, gv)
    log(f"VERDICT {vd['verdict']}; failed gates {gv['failed']}")
    return cells, power, gv, vd, holm_all, {"total_seconds": round(time.time() - t0, 1)}, cfg


# ------------------------------------------------------------------ step (K02)
def step_cell(tid, tokens_fn, anchors, stratum, n_seeds, control_seeds, controls_sets):
    """Run the first-line step statistics for one transcription / stratum / anchor rule, with controls."""
    voy = tokens_fn()
    cell_rows = {}

    def one(tokens, n):
        prob = S19.StepProblem(tokens, anchors)
        obs = prob.stats()
        rows = [prob.draw(SEED0 + 5000 + s) for s in range(n)]
        out = {}
        for k in STEP_DIRECTION:
            out[k] = N.summarize(obs[k], [r[k] for r in rows], STEP_DIRECTION[k], "within_page", SEED0 + 5000,
                                 min_draws=N.N_SEEDS)
            out[k]["n_items"] = prob.ncl
        return out, obs["verdict"], prob.ncl

    main, verdict_label, n_anchors = one(voy, n_seeds)
    ctr = {}
    for name, toks in controls_sets.items():
        ctr[name], _, _ = one(toks, control_seeds)
    return main, ctr, verdict_label, n_anchors


def _step_stratum_tokens(tokens, axis, value):
    return S.select(tokens, axis, value)


def run_step_block(tid, anchors, axis, value, n_seeds, control_seeds):
    carving = "raw" if tid == "gc" else "glyph"
    sets = K.load_set(tid, carving, "split", include=("voynich",) + K.ALL_CONTROLS)
    label = "all" if axis == "all" else f"{axis}={value}"
    voy = S.select(sets["voynich"], axis, value)
    ctl = {}
    for c in K.ALL_CONTROLS:
        # controls are cut to the same pages-shape through their skeleton metadata (lib_r10.strata.select)
        ctl[c] = S.select(sets[c], axis, value)
    main, ctr, vlabel, n_anchors = step_cell(tid, lambda: voy, anchors, label, n_seeds, control_seeds, ctl)
    cells = []
    for stat, rec in main.items():
        cell = {"transcription": tid, "carving": carving, "spaces": "split", "view": "running", "stratum": label,
                "statistic": stat, "anchors": anchors, "original_verdict_label": vlabel, "n_anchors": n_anchors}
        cell.update(rec)
        cell["controls"] = {c: ctr[c][stat] for c in K.ALL_CONTROLS}
        cells.append(cell)
    return cells


STEP_JOBS = ([(t, "all_pi", ax, v) for t in ("zl", "it", "rf", "gc") for ax, v in (("all", None), ("currier", "A"), ("currier", "B"))]
             + [(t, "gallows_pi", "all", None) for t in EVA])


def run_step(a):
    cfg = STEP_SCALES[a.scale]
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.0f}s] {m}", flush=True)  # noqa: E731
    jobs = [(run_step_block, dict(tid=t, anchors=an, axis=ax, value=v, n_seeds=cfg["n_seeds"],
                                  control_seeds=cfg["control_seeds"])) for t, an, ax, v in STEP_JOBS]
    cells = [c for blk in RC.run_blocks(jobs, a.workers) for c in blk]
    log(f"step grid: {len(cells)} cells")
    for c in cells:
        c["primary"] = (c["transcription"], c["stratum"], c["anchors"], c["statistic"]) == ("zl", "all", "all_pi", "ll_step_minus_decay")
        c["pilot"] = c["n_anchors"] < STEP_MIN_ANCHORS
    holm_all = S.apply_holm(cells)
    prim = [c for c in cells if c["primary"]]
    for c in prim:
        c["p_holm_primary"] = c["p_emp"]
    RC.patch_parallel_power(a.workers)
    base = T.load("zl", "running", "glyph")
    neg = K.load_set("zl", "glyph", "split", include=K.LANGUAGE + ("latin_encrypted", "timm_generated"))
    power = {}
    for name, plant, effects in (("planted_step", plant_step, STEP_EFFECTS), ("planted_decay", plant_decay, STEP_DECAY_EFFECTS)):
        power[name] = P.power_curve(plant, detect_step(cfg["detect_seeds"]), base, effects, n_seeds=cfg["plant_seeds"],
                                    negatives=neg if name == "planted_step" else None)
        log(f"power {name}: {[(r['effect'], r['rate']) for r in power[name]['curve']]} fpr {power[name]['false_positive']['rate']}")
    gv = step_gates(cells, power)
    vd = step_verdict(cells, gv)
    log(f"VERDICT {vd['verdict']}; failed gates {gv['failed']}")
    return cells, power, gv, vd, holm_all, {"total_seconds": round(time.time() - t0, 1)}, cfg


STEP_MIN_ANCHORS = 634    # prereg: 90% power at the original all-opener z -3.5 (739 anchors), alpha 0.05
STEP_EFFECTS = (0.05, 0.10, 0.20, 0.35, 0.70)     # probability that a word inside the opener's first line is replaced by a unique type
STEP_DECAY_EFFECTS = (0.70,)                       # decay plant: q0 = 0.70, q_d = q0 * 0.8^(d-1)


def _plant_unique(base, q_fn, seed):
    L = paths.ensure_lib10()
    toks = [dict(t) for t in L.shuffle_tokens(base, "within_page", seed)]
    rng = random.Random(seed + 17)
    n = len(toks)
    i, k = 0, 0
    while i < n:
        if toks[i].get("pi"):
            j = i + 1
            d = 1
            while j < n and not toks[j].get("pi") and toks[j]["pg"] == toks[i]["pg"] and d <= 20:
                if rng.random() < q_fn(d, toks[j]["ln"] == toks[i]["ln"]):
                    k += 1
                    w = f"{toks[j]['w']}!{k}"
                    toks[j]["w"], toks[j]["u"] = w, list(w)
                j += 1
                d += 1
            i = j
        else:
            i += 1
    return toks


def plant_step(base, effect, seed):
    if effect <= 0:
        return paths.ensure_lib10().shuffle_tokens(base, "within_page", seed)
    return _plant_unique(base, lambda d, same_line: effect if same_line else 0.0, seed)


def plant_decay(base, effect, seed):
    if effect <= 0:
        return paths.ensure_lib10().shuffle_tokens(base, "within_page", seed)
    return _plant_unique(base, lambda d, same_line: effect * (0.8 ** (d - 1)), seed)


def detect_step(n_draws):
    def detect(tokens, seed):
        prob = S19.StepProblem(tokens, "all_pi")
        obs = prob.stats()
        rows = [prob.draw(seed * 7919 + s) for s in range(n_draws)]
        r = N.summarize(obs["ll_step_minus_decay"], [x["ll_step_minus_decay"] for x in rows], "greater")
        e = N.summarize(obs["dll_best"], [x["dll_best"] for x in rows], "greater")
        z = r["z"] if r["z"] is not None else 0.0
        ze = e["z"] if e["z"] is not None else 0.0
        return {"detected": bool(z > Z_DETECT and ze > Z_DETECT), "stat": z, "z_exist": ze}
    return detect


def step_gates(cells, power):
    G = GateSet(ROUND)
    for c in K.ALL_CONTROLS:
        g = f"NC {c}: step statistics |z| < {NC_Z:g} in every 'all_pi' 'all' cell"
        G.expect(g)
        for cell in cells:
            if cell["anchors"] != "all_pi" or cell["stratum"] != "all":
                continue
            z = cell["controls"][c].get("z")
            G.record(g, passed=z is not None and abs(z) < NC_Z, value=z, threshold=f"|z| < {NC_Z:g}",
                     run=f"{cell['transcription']}/{cell['statistic']}")
    cs = {r["effect"]: r for r in power["planted_step"]["curve"]}
    for e in (0.70, 0.35):
        G.record(f"PC planted step q={e}: step and existence detected >= 0.90", passed=cs[e]["rate"] >= 0.9, value=cs[e]["rate"],
                 threshold=">= 0.90 of 30 seeds", run="zl plant")
    G.record("FPR effect 0: detection <= 0.10", passed=power["planted_step"]["false_positive"]["rate"] <= FPR_MAX,
             value=power["planted_step"]["false_positive"]["rate"], threshold="<= 0.10", run="zl plant")
    for name, rec in power["planted_step"]["negatives"].items():
        G.record(f"FPR {name}: detection <= 0.10", passed=rec["rate"] <= FPR_MAX, value=rec["rate"], threshold="<= 0.10",
                 run="zl negatives")
    cd = power["planted_decay"]["curve"][0]
    G.record("PC planted decay: 'step over decay' not claimed (detection <= 0.10)", passed=cd["rate"] <= FPR_MAX,
             value=cd["rate"], threshold="<= 0.10", run="zl plant")
    return G.verdict()


def step_verdict(cells, gv):
    idx = {(c["transcription"], c["stratum"], c["anchors"], c["statistic"]): c for c in cells}

    def passes(t, s, an):
        a, b = idx.get((t, s, an, "ll_step_minus_decay")), idx.get((t, s, an, "dll_best"))
        return bool(a and b and a["p_emp"] is not None and a["p_emp"] < 0.05 and b["p_emp"] < 0.05)

    prim = passes("zl", "all", "all_pi")
    repl = {t: passes(t, "all", "all_pi") for t in ("it", "rf", "gc")}
    if not gv["all_passed"]:
        v = "BLIND"
    elif not prim:
        v = "DOES_NOT_REPLICATE"
    elif all(repl.values()):
        v = "REPLICATES"
    else:
        v = "NARROWER"
    return {"verdict": v, "zl_all_pi_step_and_existence": prim, "replication_all_pi_all": repl, "failed_gates": gv["failed"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=("doubling", "step"))
    ap.add_argument("--scale", choices=SCALES, default="ci")
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.scale == "full" and a.out is None:
        out = REPO / "results19r" / f"eval_19r_{a.which}.json"
    elif a.out:
        out = pathlib.Path(a.out)
    else:
        raise SystemExit("--out is required for a CI run")
    cells, power, gv, vd, holm_all, timing, cfg = (run_doubling if a.which == "doubling" else run_step)(a)
    doc = W.document(ROUND, PREREG, cells,
                     config={"test": a.which, "scale": a.scale, **cfg, "seed0": SEED0, "z_detect": Z_DETECT,
                             "ratio_min": RATIO_MIN, "null_kind": "within_page"},
                     power=power, gates=gv, runtime=timing, pilot=cfg["pilot"],
                     extra={"holm_all": holm_all, "verdict": vd},
                     notes=[f"Rule-10 rerun of round 19 ({a.which}); preregistration {PREREG}.",
                            "CI scale: pilot, not evidence." if cfg["pilot"] else "Full counts."])
    W.write(out, doc, overwrite=(a.scale == "ci"))
    pathlib.Path(out).with_suffix(".md").write_text(f"# R19r {a.which} cells\n\n" + S.table(cells) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
