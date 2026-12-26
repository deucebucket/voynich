#!/usr/bin/env python3
"""Round 91 runner: analyse named corpora (controls first, then voynich), 3 processes.

usage: python3 scripts91/911_run.py controls | voynich | NAME [NAME ...]
Writes results91/<name>.json (':' -> '__') and results91/run911_log.txt.
"""
import sys, time, multiprocessing as mp
import common91 as C


def fname(name):
    return C.RES / (name.replace(":", "__") + ".json")


def one(name):
    t0 = time.time()
    toks = C.build(name)
    res = C.analyse(name, toks, log=lambda s: None)
    res["seconds"] = round(time.time() - t0, 1)
    C.jdump(res, fname(name))
    sig = [t for t in C.TESTS if res["primary"][t]["holm_sig"]]
    return "%s  %.0fs  holm-significant: %s" % (name, res["seconds"], ",".join(sig) or "none")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["controls"]:
        names = C.CONTROLS
    elif args == ["voynich"]:
        names = ["voynich"]
    else:
        names = args
    with mp.Pool(min(3, len(names))) as pool, open(C.RES / "run911_log.txt", "a") as log:
        for line in pool.imap_unordered(one, names):
            print(line, flush=True)
            log.write(line + "\n")
            log.flush()
