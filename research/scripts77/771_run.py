#!/usr/bin/env python3
"""Round 77: Voynich cells at equal N vs the bifolium-block null (prereg scripts77/PREREG77_SECTION_SCALING.md).
Usage: 771_run.py [R_primary] [R_sens]   Out: results77/voynich_N{N}_b{b}.json"""
import sys, json, time, pathlib
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common77 as C
import analysis77 as A


def job(args):
    N, b, R, tag = args
    units = C.voynich_units()
    t = time.time()
    res = A.analyze(units, N, b=b, R=R, seed=7701,
                    progress=lambda r, d: print(f"N={N} b={b} rep {r} used {d} {time.time()-t:.0f}s", flush=True))
    res["seconds"] = time.time() - t
    out = C.RES / f"voynich_N{N}_b{b}{tag}.json"
    out.write_text(json.dumps(res, indent=1))
    return str(out), {k: v["class"] for k, v in res["pairs"].items()}


if __name__ == "__main__":
    Rp = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    Rs = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    tag = sys.argv[3] if len(sys.argv) > 3 else ""
    jobs = [(N, 2, Rp, tag) for N in (5000, 2000, 1000)] + [(N, b, Rs, tag) for b in (1, 4) for N in (5000, 2000, 1000)]
    with Pool(2) as p:
        for o, cl in p.imap_unordered(job, jobs):
            print(o, cl, flush=True)
