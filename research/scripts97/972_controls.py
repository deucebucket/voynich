#!/usr/bin/env python3
"""Round 97 controls (prereg scripts97/PREREG97_CLOSURE_DISTANCE.md).  All on the Voynich record skeleton
(same pages, junction types and distances), 30 seeds each:
  DIST   planted pairing law decaying to zero with distance, applied at every junction   -> must read DISTANCE
  UNIT   planted law with a floor inside runs of writing, none at breaks / drawing gaps  -> must read BELOW
  PROSE  Bede, Pliny, German herbarium laid on the imaged lines, running across breaks and gaps -> never BELOW
  SHUF   Voynich pairs, in-line widths permuted within page (negative)                   -> no decay
  DREL   Voynich, real drawing gaps replaced by relabelled ordinary spaces (negative)      -> D never BELOW
Usage: 972_controls.py [kinds,comma-separated] (default all).  Out: results97/controls.json (merged by kind)."""
import os, sys, json, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common97 as C

N_SEEDS = 30
KW = dict(n_perm=200, n_boot=100, n_boot_perm=10, n_point_perm=50, which=("G",))
_S = {}


def _init():
    d = C.build()
    base = C.prepare(d["recs"])
    C.adjust(base)
    _S.update(base=base, lines=d["lines"], words={t: C.prose_stream(t) for t in C.PROSE_TEXTS})


def job(args):
    kind, seed = args
    base = _S["base"]
    s = 9700 + 100 * ["DIST", "UNIT", "latin_bede", "pliny_la", "herbarium_de", "SHUF", "DREL"].index(kind) + seed
    if kind in ("DIST", "UNIT"):
        recs = C.gen_records(base, kind, s)
    elif kind in C.PROSE_TEXTS:
        recs = C.prose_records(base, _S["lines"], _S["words"][kind], s)
    elif kind == "SHUF":
        recs = C.shuffle_widths(base, s)
    else:
        recs = C.relabel_d(base, s)
    res = C.analyse(recs, seed=s, **KW)
    v = C.verdict(res)
    g = res["full"]["G"]
    return dict(kind=kind, seed=seed, verdict=v, bins=[g[f"bin{b + 1}"].get("excess") for b in range(C.N_BINS)],
                D=g["D"].get("excess"), B=g["B"].get("excess"), x=res["x"], curve=res["curve"],
                boot={k: res["boot"][k] for k in ("far", "trend", "B_minus_far", "D_minus_matched", "B_delta_m1", "D_delta_m1") if k in res["boot"]})


def main():
    kinds = sys.argv[1].split(",") if len(sys.argv) > 1 else ["DIST", "UNIT", *C.PROSE_TEXTS, "SHUF", "DREL"]
    out_path = C.RES / "controls.json"
    allres = json.loads(out_path.read_text()) if out_path.exists() else {}
    t0 = time.time()
    jobs = [(k, s) for k in kinds for s in range(N_SEEDS)]
    with Pool(2, initializer=_init) as pool:
        for r in pool.imap_unordered(job, jobs):
            allres.setdefault(r["kind"], {})[str(r["seed"])] = r
            v = r["verdict"]
            print(r["kind"], r["seed"], v["D"], v["B"], v["closure"], round(time.time() - t0), flush=True)
    C.jdump(allres, out_path)


if __name__ == "__main__":
    main()
