#!/usr/bin/env python3
"""Round 51r step 1: alternation (C3c), line-start prefix test (C3a) and the break null (A3, separate family).

Blocks: zl/glyph/split (primary), zl/s3, zl/glyph/merge, it/glyph, it/s3, rf/glyph, rf/s3, gc/raw.
Voynich cells: every stratum with >= 60 eligible lines, 2,000 permutations, every draw kept.  Statistics:
ALT1 ALT2 PSTRIP VNEW PLINE everywhere; ALT1_pi ALT1_noexc ALT1_rem in zl/glyph/split; A3 (C1_MI, C2_join,
C3_copy) in the A3 cells (zl/glyph/split all, A, B, hand 1-3; it/glyph, rf/glyph, gc/raw pooled).
Controls (lib_r10 seven, same transcription and carving, cut to the stratum), 1,000 permutations: primary strata
of zl/glyph/split, pooled stratum elsewhere.

    nice -n 10 python3 rounds_rerun/R51r/scripts/51r1_grid.py [--scale ci --out DIR] [--only zl/glyph/split,...]
-> results51r/grid_<tid>_<carving>_<spaces>.json
"""
import argparse
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common51r as C  # noqa: E402

BLOCKS = [("zl", "glyph", "split"), ("zl", "s3", "split"), ("zl", "glyph", "merge"), ("it", "glyph", "split"),
          ("it", "s3", "split"), ("rf", "glyph", "split"), ("rf", "s3", "split"), ("gc", "raw", "split")]
A3_POOLED = {("it", "glyph", "split"), ("rf", "glyph", "split"), ("gc", "raw", "split")}
SCALES = {"full": dict(n_voy=C.N_PERM_VOY, n_ctrl=C.N_PERM_CTRL, pilot=False),
          "ci": dict(n_voy=40, n_ctrl=30, pilot=True)}


def run_block(args):
    tid, carving, spaces, scale, outdir = args
    cfg = SCALES[scale]
    t0 = time.time()
    voy = C.load_voynich(tid, carving, spaces)
    sets = C.control_set(tid, carving, spaces, voy)
    primary = (tid, carving, spaces) == ("zl", "glyph", "split")
    strata = C.S.strata_of(voy)
    ctrl_labels = {s[2] for s in C.PRIMARY_STRATA} if primary else {"all"}
    a3_labels = {s[2] for s in C.A3_STRATA} if primary else ({"all"} if (tid, carving, spaces) in A3_POOLED
                                                               else set())
    cells = []
    for axis, value, label in strata:
        st = C.S.select(voy, axis, value)
        recs = C.stratum_records(st, cfg["n_voy"], full_alt=primary, with_a3=label in a3_labels)
        ctrl = {}
        if label in ctrl_labels:
            for name, toks in sets.items():
                if name == "voynich":
                    continue
                cst = C.S.select(toks, axis, value)
                ctrl[name] = C.stratum_records(cst, cfg["n_ctrl"], full_alt=primary,
                                               with_a3=(label == "all" and primary))
        for stat, r in recs.items():
            c = {"transcription": tid, "carving": carving, "spaces": spaces, "view": "running", "stratum": label,
                 "statistic": stat, **r}
            if "skipped" not in r:
                c["controls"] = {n: ({"skipped": cr[stat]["skipped"], "n_items": cr[stat].get("n_items")}
                                     if "skipped" in cr[stat] else cr[stat])
                                 for n, cr in ctrl.items() if stat in cr}
            cells.append(c)
    doc = C.W.document(C.ROUND, C.PREREG, cells, pilot=cfg["pilot"],
                       config={"block": f"{tid}/{carving}/{spaces}", "n_perm_voynich": cfg["n_voy"],
                               "n_perm_controls": cfg["n_ctrl"], "control_strata": sorted(ctrl_labels),
                               "a3_strata": sorted(a3_labels), "min_eligible_lines": C.MIN_LINES,
                               "seeds": {"ALT": "5150 + lag", "A2": C.SEED_A2, "A3": C.SEED_A3},
                               "primary_block": primary, "directions": C.DIRECTION},
                       runtime={"seconds": round(time.time() - t0, 1)})
    path = pathlib.Path(outdir) / f"grid_{tid}_{carving}_{spaces}.json"
    C.write_compact(path, doc)
    return f"{tid}/{carving}/{spaces} {len(cells)} cells {time.time() - t0:.0f}s"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="full")
    ap.add_argument("--out", default=None)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    if a.scale == "ci" and not a.out:
        raise SystemExit("--out is required for a CI run")
    outdir = pathlib.Path(a.out) if a.out else C.RES
    only = set(a.only.split(",")) if a.only else None
    jobs = [(t, c, s, a.scale, str(outdir)) for t, c, s in BLOCKS if only is None or f"{t}/{c}/{s}" in only]
    t0 = time.time()
    with mp.Pool(min(4, len(jobs))) as pool:
        for msg in pool.imap_unordered(run_block, jobs):
            print(msg, f"[{time.time() - t0:.0f}s]", flush=True)


if __name__ == "__main__":
    main()
