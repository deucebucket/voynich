#!/usr/bin/env python3
"""Round 51r step 2: shuffled-Voynich gate (30 seeds), positive-control power curves, NC-LEX.

SH        within-page shuffles of zl/glyph (seeds 20261117 + k, k < 30); ALT1 and PSTRIP in the six primary
          strata, 1,000 permutations each.
PC-ALT    round-51 ALT scribe at rate e on a within-page shuffle; detection ALT1 z < 0 and two-sided p < 0.05.
PC-PSTRIP round-51 SIGN scribe at rate e; detection PSTRIP z > 0 and one-sided p < 0.05.
          Effects 0, .02, .05, .10, .25, .50; 30 seeds each (seed0 51500); pooled corpus and Currier A.
NC-LEX    round-51 LEX scribe (rate 0.3), 30 seeds; PC-PSTRIP's detection rule must fire in <= 10%.
-> results51r/seeded.json
"""
import argparse
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common51r as C  # noqa: E402
from lib_r10 import power as P  # noqa: E402

SCALES = {"full": dict(n_perm=1000, sh=30, pc=30), "ci": dict(n_perm=40, sh=2, pc=2)}
EFFECTS = (0.02, 0.05, 0.10, 0.25, 0.50)
SEED0 = 51500
SH_SEED0 = 20261117
_ST = {}


def _init():
    _ST["voy"] = C.load_voynich("zl", "glyph")


def stat_rows(tokens, strata, n_perm, stats=("ALT1", "PSTRIP")):
    out = {}
    for axis, value, label in strata:
        st = C.S.select(tokens, axis, value)
        recs = C.stratum_records(st, n_perm, full_alt=False, stats=set(stats))
        out[label] = {k: [recs[k].get("z"), recs[k].get("p_emp")] for k in stats if k in recs}
    return out


def job(a):
    kind, e, seed, n_perm = a
    voy = _ST["voy"]
    if kind == "SH":
        tok = C.K.with_par(C.KC.shuffled(voy, seed))
        return kind, e, seed, stat_rows(tok, C.PRIMARY_STRATA, n_perm)
    strata = [("all", None, "all"), ("currier", "A", "currier=A")]
    if kind == "PC-ALT":
        tok = C.plant_alt(voy, e, seed)
        return kind, e, seed, stat_rows(tok, strata, n_perm, ("ALT1",))
    if kind == "PC-PSTRIP":
        tok = C.plant_sign(voy, e, seed)
        return kind, e, seed, stat_rows(tok, strata, n_perm, ("PSTRIP",))
    if kind == "NC-LEX":
        tok = C.plant_lex(voy, seed)
        return kind, e, seed, stat_rows(tok, strata, n_perm, ("ALT1", "PSTRIP"))
    raise ValueError(kind)


def detected(kind_stat, zp):
    z, p = zp
    if z is None or p is None:
        return False
    return (z < 0 and p < 0.05) if kind_stat == "ALT1" else (z > 0 and p < 0.05)


def curve(results, kind, stat, label, n_seeds, negatives=None):
    """lib_r10.power.power_curve over precomputed runs (the runs were made in a pool; nothing is selected)."""
    neg = {name: ("neg", nk, ns) for name, (nk, ns) in (negatives or {}).items()}

    def plant(base, e, s):
        return ("pc", e, s)

    def detect(d, s):
        zp = results[(kind, d[1], d[2])][label][stat] if d[0] == "pc" else results[(d[1], None, s)][label][d[2]]
        return {"detected": detected(stat, zp), "stat": zp[0]}
    return P.power_curve(plant, detect, None, EFFECTS, n_seeds=n_seeds, seed0=SEED0, negatives=neg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=SCALES, default="full")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.scale == "ci" and not a.out:
        raise SystemExit("--out is required for a CI run")
    cfg = SCALES[a.scale]
    outdir = pathlib.Path(a.out) if a.out else C.RES
    n = cfg["n_perm"]
    J = [("SH", None, SH_SEED0 + k, n) for k in range(cfg["sh"])]
    for kind in ("PC-ALT", "PC-PSTRIP"):
        for e in (0.0,) + EFFECTS:
            J += [(kind, e, SEED0 + s, n) for s in range(cfg["pc"])]
    J += [("NC-LEX", None, SEED0 + s, n) for s in range(cfg["pc"])]
    t0 = time.time()
    res = {}
    with mp.Pool(4, initializer=_init) as pool:
        for k, (kind, e, seed, r) in enumerate(pool.imap_unordered(job, J, chunksize=2)):
            res[(kind, e, seed)] = r
            if k % 40 == 0:
                print(k, len(J), kind, e, seed, f"[{time.time() - t0:.0f}s]", flush=True)
    sh = {str(s): r for (k, e, s), r in res.items() if k == "SH"}
    out = {"round_id": C.ROUND, "prereg": C.PREREG, "scale": a.scale, "pilot": a.scale != "full", "n_perm": n,
           "SH": sh, "curves": {}, "raw": {f"{k}|{e}|{s}": r for (k, e, s), r in res.items() if k != "SH"}}
    for label in ("all", "currier=A"):
        out["curves"][f"PC-ALT/{label}"] = curve(res, "PC-ALT", "ALT1", label, cfg["pc"])
        out["curves"][f"PC-PSTRIP/{label}"] = curve(res, "PC-PSTRIP", "PSTRIP", label, cfg["pc"],
                                                    negatives={"NC-LEX": ("NC-LEX", "PSTRIP")})
    C.jdump(out, outdir / "seeded.json")
    print("done", f"[{time.time() - t0:.0f}s]")


if __name__ == "__main__":
    main()
