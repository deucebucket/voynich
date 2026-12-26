#!/usr/bin/env python3
"""Round 36 T1 (slot constraint), T2 (entry templates) and T4 (register-like repeated
rows) on every corpus and cell (prereg scripts36/PREREG36_STRUCTURE_FINDER.md + A1).
Writes results36/t1_t2_t4.json."""
import sys, pathlib, time
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common36 as C

ORDER = ["sim", "litany", "timm", "bede", "italian", "bede_nat", "voynich"]


def drop_para_edges(lines):
    """remove the first and the last line of every paragraph (sensitivity for T1)"""
    first, last = {}, {}
    for i, (pg, l) in enumerate(lines):
        par = l[0].get("par")
        first.setdefault(par, i)
        last[par] = i
    edge = set(first.values()) | set(last.values())
    return [x for i, x in enumerate(lines) if i not in edge]


def job(args):
    name, cell, test = args
    corp = C.corpora()
    lines = C.cells_for(name, corp[name])[cell]
    t0 = time.time()
    if test == "T1_fl":
        r = C.t1(lines, "fl")
    elif test == "T1_word":
        r = C.t1(lines, "word")
    elif test == "T1_fl_noparaedge":
        r = C.t1(drop_para_edges(lines), "fl")
    elif test == "T2_last":
        r = C.t2(lines, "last")
    elif test == "T2_first":
        r = C.t2(lines, "first")
    elif test == "T2A1_last":
        r = C.t2(lines, "last", sig=C.SIG_A1, nmin=5)
    elif test == "T2A1_first":
        r = C.t2(lines, "first", sig=C.SIG_A1, nmin=5)
    elif test == "T4":
        r = C.t4(lines)
    return name, cell, test, r, time.time() - t0


def main():
    corp = C.corpora()
    jobs = []
    for name in ORDER:
        for cell in C.cells_for(name, corp[name]):
            tests = ["T1_fl", "T1_word", "T2_last", "T2_first", "T2A1_last", "T2A1_first", "T4"]
            if name in ("voynich", "sim", "timm"):
                tests.append("T1_fl_noparaedge")
            jobs += [(name, cell, t) for t in tests]
    out = {}
    with Pool(14) as pool:
        for name, cell, test, r, dt in pool.imap_unordered(job, jobs):
            out.setdefault(name, {}).setdefault(cell, {})[test] = r
            print(f"{name:9s} {cell:16s} {test:18s} {dt:6.1f}s", flush=True)
    out["_meta"] = {"seed": C.SEED, "n_perm": C.N_PERM, "alpha": C.ALPHA,
                    "slots": C.SLOTS, "version": C.VERSION}
    C.dump(out, "t1_t2_t4.json")


if __name__ == "__main__":
    main()
