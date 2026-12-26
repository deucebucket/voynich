#!/usr/bin/env python3
"""lib_r10 worked example: round 14's paragraph-opener once-only rate, end to end, across every transcription x
carving x spaces x stratum, with all seven controls, saved null draws, a planted-title power curve, a
sample-size table and per-control gates.

THIS IS A HARNESS DEMONSTRATION, NOT A RERUN ROUND.  It writes no REPORT, claims no verdict, and its CI-scale
output is marked "pilot": true.  A real R14 rerun copies rounds_rerun/TEMPLATE/, merges its own prereg, runs
--scale full and writes results14r/.

    python3 rounds_rerun/r14_opener_demo/run_demo.py --scale ci          # ~minutes; out/demo_ci.json
    python3 rounds_rerun/r14_opener_demo/run_demo.py --scale ci --calibrate
        # also times one transcription x carving x spaces block at the full counts, to check the projection
    python3 rounds_rerun/r14_opener_demo/run_demo.py --scale full --out <path>   # the full counts below

Statistics (round 14, scripts14/positional/profile.py "once" and "len" at position P_first):
    once_pi   share of paragraph-first words whose type occurs once (type counts inside the stratum)
    len_pi    mean units per paragraph-first word (carving-dependent; once_pi is carving-invariant by
              construction, which the grid shows as a check)
Null: within-page word shuffle (round 14's headline null).  Positive control: round 14's own title injector
(scripts14/positional/controls.inject_titles, mode="replace") planted at 1/2/5/10/25/50/100% of paragraph starts
into a within-page-shuffled ZL text; detection = z > 4 against the within-page null (round 14's C1 rule).

Counts: --scale ci  : 20 null draws per Voynich cell and per control, 30 plant seeds x 7 effects, 20 draws per
                      detection null (pilot).
        --scale full: 1,000 null draws per Voynich cell (p-values), 200 per control, 30 plant seeds x 7
                      effects, 200 draws per detection null.  The scope review asked for 100/50/25/10%; the
                      CI run detected every 10% plant, so 1/2/5% were added to find where the curve bends.
"""
import argparse
import collections
import json
import pathlib
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts14"))
from lib_r10 import controls as K, nulls as N, power as P, results as W, strata as S, transcriptions as T  # noqa: E402
from lib_r10 import paths  # noqa: E402
from lib_r10.frame import Frame  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402
from positional.controls import inject_titles  # noqa: E402  (round 14's own planter, reused)

ROUND = "r14-demo"
PREREG = "rounds_rerun/r14_opener_demo/PREREG_R14_DEMO.md"
SCALES = {
    "ci": dict(n_seeds=20, control_seeds=20, plant_seeds=30, detect_seeds=20, pilot=True),
    "full": dict(n_seeds=1000, control_seeds=200, plant_seeds=30, detect_seeds=200, pilot=False),
}
CARVINGS = ("glyph", "s3", "stolfi", "raw")
SPACES = ("split", "merge")
AXES = ("all", "hand", "currier", "section")
EFFECTS = (0.01, 0.02, 0.05, 0.10, 0.25, 0.50, 1.00)
Z_DETECT = 4.0
NC_Z = 4.0
DIRECTION = {"once_pi": "greater", "len_pi": "two-sided"}


def r14_stats(F):
    """once_pi and len_pi on a Frame (one permutation serves both)."""
    if not F.pi.any():
        return {"once_pi": float("nan"), "len_pi": float("nan")}
    once = F.counts()[F.wid] == 1
    return {"once_pi": float(once[F.pi].mean()), "len_pi": float(F.nunits[F.pi].mean())}


def once_pi(F):
    return r14_stats(F)["once_pi"]


def plant(base, effect, seed):
    L = paths.ensure_lib10()
    toks = L.shuffle_tokens(base, "within_page", seed)
    return inject_titles(toks, rate=effect, seed=seed, mode="replace") if effect > 0 else toks


def make_detect(n_draws):
    def detect(tokens, seed):
        r = N.run_null(once_pi, Frame.from_tokens(tokens), "within_page", n_draws, seed0=seed * 7919,
                       min_draws=n_draws)
        z = r["z"] if r["z"] is not None else 0.0
        return {"detected": z > Z_DETECT, "stat": z}
    return detect


def sample_sizes(cells):
    """For every once_pi cell of zl/glyph/split: paragraph starts needed for 90% power, treating this run's z
    and its number of paragraph starts as the pilot (lib_r10.power.n_for_power_from_pilot)."""
    toks = T.load("zl", "running", "glyph")
    F = Frame.from_tokens(toks)
    out = []
    for c in cells:
        if (c.get("transcription"), c.get("carving"), c.get("spaces"), c.get("statistic")) != ("zl", "glyph", "split", "once_pi"):
            continue
        if c.get("z") is None:
            continue
        axis, _, value = c["stratum"].partition("=")
        G = S.select_frame(F, axis if value else "all", value or None)
        n_pi = int(G.pi.sum())
        r = P.n_for_power_from_pilot(c["z"], n_pi)
        out.append({"stratum": c["stratum"], "n_pi": n_pi, "z": c["z"], "n_pi_for_90pct_power": r["n"],
                    "available_is_enough": n_pi >= r["n"]})
    return out


def gates(cells, curve):
    G = GateSet(ROUND)
    for c in cells:
        if c.get("stratum") != "all" or c.get("statistic") != "once_pi" or c.get("z") is None:
            continue
        run = f"{c['transcription']}/{c['carving']}/{c['spaces']}"
        for name, rec in c["controls"].items():
            z = rec.get("z")
            G.record(f"NC {name}: once_pi |z| < {NC_Z:g} (within-page null)", passed=z is not None and abs(z) < NC_Z,
                     value=z, threshold=f"|z| < {NC_Z:g}", run=run)
    row = next(r for r in curve["curve"] if r["effect"] == 0.25)
    G.record("PC titles at 25% of paragraph starts: detection rate >= 0.90", passed=row["rate"] >= 0.90,
             value=row["rate"], threshold=f">= 0.90 of {row['n_seeds']} seeds", run="zl/glyph/split")
    G.record("PC false-positive rate (effect 0 and every negative) <= 0.10", passed=bool(curve["fpr_ok"]),
             value=curve["false_positive"]["rate"], threshold="<= 0.10", run="zl/glyph/split")
    return G.verdict()


def summary_table(cells):
    keep = [c for c in cells if c.get("statistic") == "once_pi" and (c.get("stratum") == "all" or c.get("not_applicable"))]
    return S.table(keep)


def _work(cells, n_v, n_c):
    """Token-draws of a grid: sum over tested cells of n_items x (Voynich draws + draws per control x controls),
    counted once per permutation (one permutation serves every statistic of the function)."""
    names = {c["statistic"] for c in cells if c.get("statistic")}
    tot = 0.0
    for c in cells:
        if c.get("not_applicable") or c.get("skipped"):
            continue
        tot += c["n_items"] * (n_v + n_c * len(c["controls"])) / max(len(names), 1)
    return tot


def projection(cells, timing, cfg, full, cal=None, n_detect_runs=0):
    """Runtime at the full counts.  Grid: t_load per block + c * token-draws, with c fitted on the full-count
    calibration block when there is one (else on the CI grid, where loading dominates and c is rough).
    Power stage: the CI time plus the extra detection draws at c * tokens per draw."""
    blocks = {(c["transcription"], c["carving"], c["spaces"]) for c in cells if not c.get("not_applicable")}
    t0 = time.time()
    K.load_set("zl", "glyph", "split")
    t_load = time.time() - t0
    if cal:
        zl = [c for c in cells if (c.get("transcription"), c.get("carving"), c.get("spaces")) == ("zl", "glyph", "split")]
        c_rate = max(cal["seconds"] - t_load, 1e-9) / _work(zl, full["n_seeds"], full["control_seeds"])
        basis = "full-count calibration block zl/glyph/split"
    else:
        c_rate = max(timing["grid_seconds"] - t_load * len(blocks), 1e-9) / _work(cells, cfg["n_seeds"], cfg["control_seeds"])
        basis = "CI grid (rough: loading dominates)"
    grid_full = t_load * len(blocks) + c_rate * _work(cells, full["n_seeds"], full["control_seeds"])
    n_tok = len(T.load("zl", "running", "glyph"))
    power_full = timing["power_seconds"] + n_detect_runs * (full["detect_seeds"] - cfg["detect_seeds"]) * c_rate * n_tok
    return {"basis": basis, "blocks": len(blocks), "load_seconds_per_block": round(t_load, 2),
            "seconds_per_token_draw": c_rate, "ci_grid_seconds": timing["grid_seconds"],
            "full_grid_seconds_projected": round(grid_full, 1),
            "full_grid_seconds_per_block_projected": round(grid_full / len(blocks), 1),
            "power_detection_runs": n_detect_runs, "full_power_seconds_projected": round(power_full, 1),
            "full_total_minutes_projected": round((grid_full + power_full) / 60, 1),
            "machine_note": "measured on a shared 16-core machine under load (load average 20-35), one core, nice 10"}


def calibrate(full):
    """Time one block (zl / glyph / split, all strata, all controls) at the full counts."""
    t0 = time.time()
    cells = S.run_grid({"r14": r14_stats}, transcriptions=("zl",), carvings=("glyph",), spaces=("split",), axes=AXES,
                       n_seeds=full["n_seeds"], control_seeds=full["control_seeds"], direction=DIRECTION)
    return {"block": "zl/glyph/split", "n_seeds": full["n_seeds"], "control_seeds": full["control_seeds"],
            "seconds": round(time.time() - t0, 1), "cells": len(cells)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="ci")
    ap.add_argument("--out", default=None)
    ap.add_argument("--calibrate", action="store_true")
    a = ap.parse_args()
    cfg, full = SCALES[a.scale], SCALES["full"]
    out = pathlib.Path(a.out) if a.out else HERE / "out" / f"demo_{a.scale}.json"
    tids = [t for t in ("zl", "it", "rf", "gc", "cd", "fg") if t in T.available()]
    timing = {}

    t0 = time.time()
    cells = S.run_grid({"r14": r14_stats}, transcriptions=tids, carvings=CARVINGS, spaces=SPACES, axes=AXES,
                       n_seeds=cfg["n_seeds"], control_seeds=cfg["control_seeds"], direction=DIRECTION,
                       min_draws=N.N_SEEDS, log=lambda m: print("  grid", m, flush=True))
    timing["grid_seconds"] = round(time.time() - t0, 1)
    print(f"grid: {len(cells)} cells, {timing['grid_seconds']}s", flush=True)

    t0 = time.time()
    base = T.load("zl", "running", "glyph")
    neg = K.load_set("zl", "glyph", include=("voynich",) + K.LANGUAGE + ("latin_encrypted", "timm_generated"))
    neg.pop("voynich")
    curve = P.power_curve(plant, make_detect(cfg["detect_seeds"]), base, EFFECTS, n_seeds=cfg["plant_seeds"],
                          negatives=neg)
    timing["power_seconds"] = round(time.time() - t0, 1)
    print("power:", [(r["effect"], r["rate"]) for r in curve["curve"]], "fpr", curve["false_positive"]["rate"],
          f"{timing['power_seconds']}s", flush=True)

    t0 = time.time()
    sizes = sample_sizes(cells)
    gv = gates(cells, curve)
    timing["gates_power_analysis_seconds"] = round(time.time() - t0, 1)

    holm = S.apply_holm(cells)
    print("holm:", holm, flush=True)
    cal = None
    if a.calibrate and a.scale == "ci":
        cal = calibrate(full)
        print("calibration:", cal, flush=True)
    n_detect = cfg["plant_seeds"] * (len(EFFECTS) + 1 + len(neg))
    if a.scale == "ci":
        timing["projection"] = projection(cells, timing, cfg, full, cal, n_detect)
        timing["projection"]["calibration"] = cal

    notes = ["Harness demonstration only: no verdict is claimed and no REPORT is written.",
             "CI scale: null draw counts are below rule 10; the document is marked pilot."
             if cfg["pilot"] else "Full counts.",
             "once_pi is carving-invariant by construction (word identity does not depend on the glyph carving); "
             "identical values across carvings are the expected check, not a replication.  A real rerun should not "
             "cross a carving-invariant statistic with carvings: it inflates the Holm family.",
             f"Holm family {holm['family_size']} cells: an empirical p needs >= {holm['draws_needed_for_empirical_holm']} "
             f"draws before any cell can pass ({holm['cells_floor_blocked']} cells floor-blocked at this scale); "
             "p_holm_z (from z, parametric) is reported beside p_holm."]
    doc = W.document(ROUND, PREREG, cells,
                     config={"scale": a.scale, **cfg, "transcriptions": tids, "carvings": CARVINGS, "spaces": SPACES,
                             "axes": AXES, "null_kind": "within_page", "effects": EFFECTS, "z_detect": Z_DETECT,
                             "nc_abs_z": NC_Z, "direction": DIRECTION},
                     power={"planted_titles": curve, "sample_size_90pct": sizes}, gates=gv, runtime=timing,
                     extra={"holm": holm},
                     notes=notes, pilot=cfg["pilot"])
    W.write(out, doc, overwrite=True)
    (out.with_suffix(".md")).write_text(
        "# lib_r10 demo: R14 opener once-only rate (stratum all; harness demonstration, no verdict)\n\n"
        + summary_table(cells) + "\n\n## Coverage\n\n" + T.coverage_markdown(T.coverage_report()) + "\n")
    summary = {k: doc[k] for k in ("round_id", "prereg", "pilot", "config", "gates", "runtime", "notes", "holm")}
    summary["power"] = {"curve": [{k: r[k] for k in ("effect", "n_seeds", "detected", "rate", "wilson_lo", "wilson_hi")}
                                  | {"mean_z": sum(r["planted_stat"]) / len(r["planted_stat"])} for r in curve["curve"]],
                        "false_positive_rate": curve["false_positive"]["rate"],
                        "negatives": {k: v["rate"] for k, v in curve["negatives"].items()},
                        "min_detectable_effect": curve["min_detectable_effect"], "sample_size_90pct": sizes}
    summary["cells"] = {"total": len(cells), "tested": holm["family_size"],
                        "not_applicable": sum(bool(c.get("not_applicable")) for c in cells),
                        "skipped_small": sum(bool(c.get("skipped")) for c in cells)}
    out.with_name(out.stem + "_summary.json").write_text(json.dumps(W._clean(summary), indent=1))
    print("wrote", out, f"({out.stat().st_size / 1e6:.1f} MB)")
    print(json.dumps(timing, indent=1))


if __name__ == "__main__":
    main()
