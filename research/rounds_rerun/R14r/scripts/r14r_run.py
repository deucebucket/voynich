#!/usr/bin/env python3
"""Round 14r: rule-10 rerun of round 14's paragraph-opener once-only effect (constraint C12; K01, K02, K28).

    python3 rounds_rerun/R14r/scripts/r14r_run.py --scale ci   --out /scratch/r14r_ci.json   # pipeline test, pilot
    python3 rounds_rerun/R14r/scripts/r14r_run.py --scale full                               # writes results14r/

The preregistration is rounds_rerun/R14r/PREREG14R_OPENER.md; every count, cell, gate and verdict rule below is the
one written there.  Statistics: stats14r.py (round 14's once-only share at P_first; the stripped residual).
"""
import argparse
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "rounds_rerun"))
sys.path.insert(0, str(REPO / "scripts14"))
import rerun_common as RC  # noqa: E402
import stats14r as S14  # noqa: E402
from lib_r10 import controls as K, nulls as N, paths, power as P, results as W, strata as S, transcriptions as T  # noqa: E402
from lib_r10.frame import Frame  # noqa: E402
from lib_r10.gates import GateSet  # noqa: E402
from positional.controls import decorate_starts, inject_titles  # noqa: E402  (round 14's own planters)
from positional.profile import profile_stat  # noqa: E402  (round 14's own statistic, for the equivalence gate)

ROUND = "14r"
PREREG = "rounds_rerun/R14r/PREREG14R_OPENER.md"
SCALES = {
    "ci": dict(n_seeds=30, control_seeds=30, natural_seeds=30, plant_seeds=30, detect_seeds=20, pilot=True),
    "full": dict(n_seeds=3000, control_seeds=200, natural_seeds=1000, plant_seeds=30, detect_seeds=200, pilot=False),
}
SEED0 = 14000
EFFECTS_TITLE = (0.01, 0.02, 0.05, 0.10, 0.25, 0.50, 1.00)
EFFECTS_DECOR = (0.25, 0.50, 1.00)
Z_DETECT = 4.0
NC_Z = 4.0
FPR_MAX = 0.10
MIN_STARTS = 111            # paragraph starts for 90% power at half the original excess, global Holm (prereg section 4)
BLOCKS = [   # (transcription, carving, spaces, axes)
    ("zl", "glyph", "split", ("all", "currier", "hand", "section")),
    ("zl", "glyph", "merge", ("all", "currier")),
    ("rf", "glyph", "split", ("all", "currier", "hand")),
    ("rf", "glyph", "merge", ("all", "currier")),
    ("it", "glyph", "split", ("all", "currier", "hand")),
    ("gc", "raw", "split", ("all", "currier", "hand")),
    ("gc", "raw", "merge", ("all", "currier")),
]
PRIMARY_STRATA = ("all", "currier=A", "currier=B", "hand=1", "hand=2", "hand=3")
REPL_SPLIT = [(t, s) for t in ("rf", "it", "gc") for s in ("all", "currier=A", "currier=B")]
REPL_MERGE = [(t, "all") for t in ("zl", "rf", "gc")]
DIRECTION = {"once_pi": "greater", "once_strip": "greater"}


# ------------------------------------------------------------------ grid blocks
def run_block(tid, carving, spaces, axes, n_seeds, control_seeds):
    fn = S14.stats if T.alphabet_of(tid) == "eva" else S14.stats_pi_only
    return S.run_grid({"r14": fn}, transcriptions=(tid,), carvings=(carving,), spaces=(spaces,), axes=axes,
                      n_seeds=n_seeds, control_seeds=control_seeds, seed0=SEED0, direction=DIRECTION)


def n_starts(cell):
    tid, carving, spaces = cell["transcription"], cell["carving"], cell["spaces"]
    key = (tid, carving, spaces)
    if key not in _FR:
        _FR[key] = Frame.from_tokens(T.load(tid, "running", carving, spaces))
    axis, _, value = cell["stratum"].partition("=")
    G = S.select_frame(_FR[key], axis if value else "all", value or None)
    return int(len(S14.p_first_index(G)))


_FR = {}


# ------------------------------------------------------------------ planted controls
_BASE = {}


def plant_titles(base, effect, seed):
    L = paths.ensure_lib10()
    toks = L.shuffle_tokens(base, "within_page", seed)
    return inject_titles(toks, rate=effect, seed=seed, mode="replace") if effect > 0 else toks


def plant_decor(base, effect, seed):
    L = paths.ensure_lib10()
    toks = L.shuffle_tokens(base, "within_page", seed)
    return decorate_starts(toks, glyph="p", rate=effect, seed=seed) if effect > 0 else toks


def make_detect(stat_name, n_draws):
    def detect(tokens, seed):
        r = N.run_null(S14.stats, Frame.from_tokens(tokens), "within_page", n_draws, seed0=seed * 7919,
                       min_draws=n_draws)[stat_name]
        z = r["z"] if r["z"] is not None else 0.0
        return {"detected": z > Z_DETECT, "stat": z}
    return detect


def power_stage(cfg, base, neg, log):
    out = {}
    for name, plant, effects, stat, negatives in (
            ("titles_once_pi", plant_titles, EFFECTS_TITLE, "once_pi", neg),
            ("titles_once_strip", plant_titles, EFFECTS_TITLE, "once_strip", None),
            ("decoration_once_pi", plant_decor, EFFECTS_DECOR, "once_pi", None),
            ("decoration_once_strip", plant_decor, EFFECTS_DECOR, "once_strip", None)):
        t0 = time.time()
        out[name] = P.power_curve(plant, make_detect(stat, cfg["detect_seeds"]), base, effects,
                                  n_seeds=cfg["plant_seeds"], negatives=negatives)
        log(f"power {name}: {[(r['effect'], r['rate']) for r in out[name]['curve']]} fpr={out[name]['false_positive']['rate']} "
            f"({time.time() - t0:.0f}s)")
    return out


# ------------------------------------------------------------------ equivalence, invariance, natural controls
def equivalence(tol=1e-12):
    sets = K.load_set("zl", "glyph", "split", include=K.LANGUAGE + ("voynich_shuffled", "timm_generated"))
    rows = []
    for name, toks in sets.items():
        if name == "voynich":
            continue
        a = profile_stat(toks)["all|P_first|once"]
        b = S14.once_pi(Frame.from_tokens(toks))
        rows.append({"text": name, "original": a, "frame": b, "abs_diff": abs(a - b), "ok": abs(a - b) <= tol})
    return rows


def carving_invariance():
    vals = {}
    for c in ("glyph", "s3", "stolfi", "raw"):
        vals[c] = S14.once_pi(Frame.from_tokens(T.load("zl", "running", c, "split")))
    return {"values": vals, "ok": len({round(v, 12) for v in vals.values()}) == 1}


def natural_controls(n_draws):
    sets = K.load_set("zl", "glyph", "split", seg="natural", include=K.LANGUAGE)
    out = {}
    for name in K.LANGUAGE:
        F = Frame.from_tokens(sets[name])
        r = N.run_null(S14.stats_pi_only, F, "within_page", n_draws, seed0=SEED0 + 77, direction="greater",
                       min_draws=n_draws)
        out[name] = dict(r["once_pi"], n_paragraph_starts=int(len(S14.p_first_index(F))))
    return out


# ------------------------------------------------------------------ gates and verdict
def gates(cells, power, eq, inv, nat):
    G = GateSet(ROUND)
    G.record("EQ once_pi equals round 14 profile_stat on every non-Voynich text", passed=all(r["ok"] for r in eq),
             value=max(r["abs_diff"] for r in eq), threshold="abs diff <= 1e-12", run="zl/glyph/split controls")
    G.record("INV once_pi identical under glyph, s3, stolfi, raw carvings", passed=inv["ok"], value=inv["values"],
             threshold="identical", run="zl/split/all")
    for c in K.ALL_CONTROLS:
        gate = f"NC {c}: once_pi |z| < {NC_Z:g} in every non-pilot cell"
        G.expect(gate)
        for cell in cells:
            if cell.get("not_applicable") or cell.get("skipped") or cell.get("pilot") or cell.get("statistic") != "once_pi":
                continue
            z = cell["controls"][c].get("z")
            G.record(gate, passed=z is not None and abs(z) < NC_Z, value=z, threshold=f"|z| < {NC_Z:g}",
                     run=f"{cell['transcription']}/{cell['spaces']}/{cell['stratum']}")
    for c, r in nat.items():
        G.record(f"NAT {c} (natural paragraphs): no opener excess, z < {NC_Z:g}", passed=r["z"] is not None and r["z"] < NC_Z,
                 value=r["z"], threshold=f"z < {NC_Z:g}", run="zl/glyph/split natural", detail={"n": r["n_paragraph_starts"]})
    row = {r["effect"]: r for r in power["titles_once_pi"]["curve"]}
    for e in (1.00, 0.50, 0.25):
        G.record(f"PC titles at {int(e * 100)}% of openers, once_pi: detection >= 0.90", passed=row[e]["rate"] >= 0.9,
                 value=row[e]["rate"], threshold=f">= 0.90 of {row[e]['n_seeds']} seeds", run="zl/glyph/split plant")
    rows = {r["effect"]: r for r in power["titles_once_strip"]["curve"]}
    for e in (1.00, 0.50):
        G.record(f"PC titles at {int(e * 100)}% of openers, once_strip: detection >= 0.90", passed=rows[e]["rate"] >= 0.9,
                 value=rows[e]["rate"], threshold=f">= 0.90 of {rows[e]['n_seeds']} seeds", run="zl/glyph/split plant")
    fp = power["titles_once_pi"]
    G.record("FPR effect 0 (shuffled ZL): detection rate <= 0.10", passed=fp["false_positive"]["rate"] <= FPR_MAX,
             value=fp["false_positive"]["rate"], threshold=f"<= {FPR_MAX}", run="zl/glyph/split plant")
    for name, rec in fp["negatives"].items():
        G.record(f"FPR {name}: detection rate <= 0.10", passed=rec["rate"] <= FPR_MAX, value=rec["rate"],
                 threshold=f"<= {FPR_MAX}", run="zl/glyph/split negatives")
    d_pi = {r["effect"]: r for r in power["decoration_once_pi"]["curve"]}[1.0]
    d_st = {r["effect"]: r for r in power["decoration_once_strip"]["curve"]}[1.0]
    G.record("PC decoration at 100%, once_pi: detection >= 0.90", passed=d_pi["rate"] >= 0.9, value=d_pi["rate"],
             threshold=">= 0.90", run="zl/glyph/split plant")
    G.record("PC decoration at 100%, once_strip: detection <= 0.10 (stripping removes decoration)",
             passed=d_st["rate"] <= FPR_MAX, value=d_st["rate"], threshold="<= 0.10", run="zl/glyph/split plant")
    return G.verdict()


def _cell(idx, tid, carving, spaces, stratum, stat):
    return idx.get((tid, carving, spaces, stratum, stat))


def verdict(cells, gv):
    idx = RC.cell_index(cells)
    prim = [_cell(idx, "zl", "glyph", "split", s, "once_pi") for s in PRIMARY_STRATA]
    prim_ok = {c["stratum"]: bool(c["z"] is not None and c["z"] > Z_DETECT and c["p_holm_primary"] < 0.05) for c in prim}
    repl = []
    for tid, s in REPL_SPLIT:
        c = _cell(idx, tid, "glyph" if tid != "gc" else "raw", "split", s, "once_pi")
        repl.append((f"{tid}/split/{s}", c))
    for tid, s in REPL_MERGE:
        c = _cell(idx, tid, "glyph" if tid != "gc" else "raw", "merge", s, "once_pi")
        repl.append((f"{tid}/merge/{s}", c))
    repl_ok = {k: bool(c and c.get("z") is not None and c["z"] > 0 and c["p_emp"] < 0.05) for k, c in repl}
    zl_all = prim_ok["all"]
    if not gv["all_passed"]:
        v = "BLIND"
    elif not zl_all:
        v = "DOES_NOT_REPLICATE"
    elif all(prim_ok.values()) and all(repl_ok.values()):
        v = "REPLICATES"
    else:
        v = "NARROWER"
    resid = _cell(idx, "zl", "glyph", "split", "all", "once_strip")
    return {"verdict": v, "primary_cells_pass": prim_ok, "replication_cells_pass": repl_ok,
            "failed_gates": gv["failed"],
            "residual_zl_all": {"z": resid["z"], "p_emp": resid["p_emp"], "observed": resid["observed"],
                                "null_mean": resid["null_mean"]} if resid else None}


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="ci")
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    cfg = SCALES[a.scale]
    if a.scale == "full" and a.out is None:
        out = REPO / "results14r" / "eval_14r.json"
    elif a.out:
        out = pathlib.Path(a.out)
    else:
        raise SystemExit("--out is required for a CI run (scratch path, never results*/)")
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.0f}s] {m}", flush=True)  # noqa: E731
    timing = {}

    eq = equivalence()
    inv = carving_invariance()
    log(f"equivalence {all(r['ok'] for r in eq)}; invariance {inv['ok']}")

    jobs = [(run_block, dict(tid=t, carving=c, spaces=s, axes=ax, n_seeds=cfg["n_seeds"],
                             control_seeds=cfg["control_seeds"])) for t, c, s, ax in BLOCKS]
    cells = [c for blk in RC.run_blocks(jobs, a.workers) for c in blk]
    timing["grid_seconds"] = round(time.time() - t0, 1)
    log(f"grid: {len(cells)} cells")

    # primary family Holm (6 cells), global Holm (every tested cell), pilot labels
    for c in cells:
        c["primary"] = False
    prim = [c for c in cells if (c["transcription"], c["carving"], c["spaces"], c["statistic"]) == ("zl", "glyph", "split", "once_pi")
            and c["stratum"] in PRIMARY_STRATA]
    for c, h in zip(prim, N.holm([c["p_emp"] for c in prim])):
        c["primary"], c["p_holm_primary"] = True, h
    RC.flag_pilot(cells, lambda c: (lambda n: (n >= MIN_STARTS, n, MIN_STARTS))(n_starts(c)))
    holm_all = S.apply_holm(cells)   # Holm over every tested cell of the file (pilot cells included, as quoted)
    for c in prim:  # a primary cell below the size is a deviation; flagged, still reported
        c["primary_pilot"] = bool(c.get("pilot"))

    base = T.load("zl", "running", "glyph")
    neg = K.load_set("zl", "glyph", "split", include=K.LANGUAGE + ("latin_encrypted", "timm_generated"))
    RC.patch_parallel_power(a.workers)
    power = power_stage(cfg, base, neg, log)
    timing["power_seconds"] = round(time.time() - t0 - timing["grid_seconds"], 1)
    nat = natural_controls(cfg["natural_seeds"])
    gv = gates(cells, power, eq, inv, nat)
    vd = verdict(cells, gv)
    log(f"VERDICT {vd['verdict']}; failed gates: {gv['failed']}")
    timing["total_seconds"] = round(time.time() - t0, 1)

    doc = W.document(ROUND, PREREG, cells,
                     config={"scale": a.scale, **cfg, "seed0": SEED0, "blocks": BLOCKS, "primary_strata": PRIMARY_STRATA,
                             "min_starts_for_adequate_power": MIN_STARTS, "effects_title": EFFECTS_TITLE,
                             "effects_decoration": EFFECTS_DECOR, "z_detect": Z_DETECT, "nc_abs_z": NC_Z,
                             "null_kind": "within_page", "direction": DIRECTION},
                     power=power, gates=gv, runtime=timing, pilot=cfg["pilot"],
                     extra={"holm_all": holm_all, "verdict": vd, "equivalence": eq, "carving_invariance": inv,
                            "natural_controls": nat},
                     notes=["Rule-10 rerun of round 14's opener once-only effect; preregistration "
                            f"{PREREG}.", "CI scale: pilot, not evidence." if cfg["pilot"] else "Full counts."])
    W.write(out, doc, overwrite=(a.scale == "ci"))
    pathlib.Path(out).with_suffix(".md").write_text(
        "# R14r cells (once_pi and once_strip)\n\n" + S.table(cells) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
