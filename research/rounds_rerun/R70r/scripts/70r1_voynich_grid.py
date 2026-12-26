#!/usr/bin/env python3
"""Round 70r step 1: the Voynich grid with its standard controls, plus natural prose (C1) and Timm (T1).

Blocks (one per transcription x spaces): zl/split (primary), zl/merge, it, rf, gc, cd, fg.  In each block every
stratum with >= 150 breaks gets the 18 tests (6 operations x G P W) at 2,000 permutations, every draw kept.
The seven lib_r10 controls (same transcription skeleton, cut to the stratum by page metadata) get 1,000
permutations: in the primary strata of zl/split and in the pooled stratum of every other block.  The matched
within-line reference (30 draws) is computed for the primary strata of zl/split and the pooled cell of every
block.  Natural prose (C1): the 11 texts at 2,000 permutations with their within-line reference.

    nice -n 10 python3 rounds_rerun/R70r/scripts/70r1_voynich_grid.py [--scale ci --out DIR]
-> results70r/grid_<block>.json (lib_r10 results schema), results70r/prose_natural.json
"""
import argparse
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common70r as C  # noqa: E402

BLOCKS = [("zl", "split"), ("zl", "merge"), ("it", "split"), ("rf", "split"), ("gc", "split"),
          ("cd", "split"), ("fg", "split")]
SCALES = {"full": dict(n_voy=C.N_PERM_VOY, n_ctrl=C.N_PERM_CTRL, n_ref=C.N_REF, pilot=False),
          "ci": dict(n_voy=50, n_ctrl=30, n_ref=2, pilot=True)}
PROSE_KIND = {"timm_generated": "voynich", "voynich_shuffled": "voynich"}


def cells_for(name, tokens, pfx, mrk, strata, n_perm, seed, ref_strata, n_ref, tid, spaces, carving):
    Cp = C.Corpus(tokens, pfx, mrk)
    out, refs = [], {}
    for axis, value, label in strata:
        pages = None if axis == "all" else C.pages_of(tokens, axis, value)
        nb = Cp.n_breaks(pages)
        if label in ref_strata and nb >= C.MIN_CELL:
            refs[label] = {op: Cp.within_ref(op, pages, n_draws=n_ref) for op in C.OPS}
        for op in C.OPS:
            base = {"transcription": tid, "carving": carving, "spaces": spaces, "view": "running",
                    "stratum": label, "corpus": name}
            if nb < C.MIN_CELL:
                for m in C.MEASURES:
                    out.append(dict(base, statistic=f"{op}.{m}", n_items=nb, skipped="below 150 breaks"))
                continue
            res, n = Cp.test(op, pages, n_perm, seed)
            for k, m in enumerate(C.MEASURES):
                if res is None:
                    out.append(dict(base, statistic=f"{op}.{m}", n_items=n, skipped="below 30 pairs"))
                    continue
                obs, null = res
                out.append(dict(base, statistic=f"{op}.{m}", **C.record(obs[k], null[:, k], seed, n)))
    return out, refs


def run_block(args):
    tid, spaces, scale, outdir = args
    cfg = SCALES[scale]
    t0 = time.time()
    carving = C.carving_for(tid)
    voy = C.voynich(tid, spaces)
    pfx, mrk, rule = C.edge_sets(tid, voy)
    sets = C.control_set(tid, spaces, voy=voy)
    strata = C.S.strata_of(voy)
    primary = tid == "zl" and spaces == "split"
    ref_strata = {s[2] for s in C.PRIMARY_STRATA} if primary else {"all"}
    vcells, vrefs = cells_for("voynich", voy, pfx, mrk, strata, cfg["n_voy"], C.SEED_MAIN, ref_strata,
                              cfg["n_ref"], tid, spaces, carving)
    ctrl_strata = C.PRIMARY_STRATA if primary else [("all", None, "all")]
    ctrl = {}
    for name, toks in sets.items():
        if name == "voynich":
            continue
        if name in PROSE_KIND:
            p, m_ = pfx, mrk
        else:
            p, m_ = C.M.PFX_P, C.M.MRK_P
        # controls are cut to the Voynich stratum's pages-shape through their skeleton metadata
        cc, _ = cells_for(name, toks, p, m_, ctrl_strata, cfg["n_ctrl"], C.SEED_MAIN, set(), 0, tid, spaces, carving)
        for c in cc:
            ctrl[(c["stratum"], c["statistic"], name)] = c
    cells = []
    for c in vcells:
        c = dict(c)
        c.pop("corpus", None)
        if "skipped" not in c:
            cc = {}
            for name in sets:
                r = ctrl.get((c["stratum"], c["statistic"], name))
                if r is not None:
                    r = {k: v for k, v in r.items() if k not in C.W.CELL_KEYS and k != "corpus"}
                    cc[name] = r if "skipped" not in r else {"skipped": r["skipped"], "n_items": r.get("n_items")}
            c["controls"] = cc
        cells.append(c)
    doc = C.W.document(C.ROUND, C.PREREG, cells, pilot=cfg["pilot"],
                       config={"block": f"{tid}/{spaces}", "carving": carving, "edge_sets": {
                           "pfx": sorted(pfx), "mrk": sorted(mrk), "rule": rule},
                           "n_perm_voynich": cfg["n_voy"], "n_perm_controls": cfg["n_ctrl"],
                           "control_strata": [s[2] for s in ctrl_strata], "null": "B permuted within page",
                           "seed": C.SEED_MAIN, "min_breaks": C.MIN_CELL, "primary_block": primary},
                       runtime={"seconds": round(time.time() - t0, 1)},
                       extra={"within_line_reference": vrefs})
    path = pathlib.Path(outdir) / f"grid_{tid}_{spaces}.json"
    C.write_compact(path, doc)
    return f"{tid}/{spaces} {len(cells)} cells {time.time() - t0:.0f}s"


def run_prose(args):
    name, scale = args
    cfg = SCALES[scale]
    toks = C.prose_texts()[name]
    Cp = C.Corpus(toks, C.M.PFX_P, C.M.MRK_P)
    row = {"n_breaks": Cp.n_breaks(), "tests": {}}
    for op in C.OPS:
        res, n = Cp.test(op, None, cfg["n_voy"], C.SEED_MAIN)
        for k, m in enumerate(C.MEASURES):
            row["tests"][f"{op}.{m}"] = C.record(res[0][k], res[1][:, k], C.SEED_MAIN, n) if res else {"n": n}
    row["within_ref"] = {op: Cp.within_ref(op, None, n_draws=cfg["n_ref"]) for op in C.OPS}
    return name, row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="full")
    ap.add_argument("--out", default=None)
    ap.add_argument("--only", default=None, help="comma list: blocks like zl/split, or 'prose'")
    a = ap.parse_args()
    outdir = pathlib.Path(a.out) if a.out else C.RES
    if a.scale == "ci" and not a.out:
        raise SystemExit("--out is required for a CI run")
    only = set(a.only.split(",")) if a.only else None
    jobs = [(t, s, a.scale, str(outdir)) for t, s in BLOCKS if only is None or f"{t}/{s}" in only]
    t0 = time.time()
    with mp.Pool(4) as pool:
        res_prose = None
        if only is None or "prose" in only:
            names = C.GATED_C1 + ["coloquios_pt"]
            res_prose = pool.map_async(run_prose, [(n, a.scale) for n in names])
        for msg in pool.imap_unordered(run_block, jobs):
            print(msg, f"[{time.time() - t0:.0f}s]", flush=True)
        if res_prose is not None:
            prose = dict(res_prose.get())
            C.jdump({"round_id": C.ROUND, "pilot": SCALES[a.scale]["pilot"], "n_perm": SCALES[a.scale]["n_voy"],
                     "texts": prose}, outdir / "prose_natural.json")
            print("prose done", f"[{time.time() - t0:.0f}s]", flush=True)


if __name__ == "__main__":
    main()
