#!/usr/bin/env python3
"""Round 94 runner: controls first, then voynich, then the natural closer check. 2 processes.

usage: python3 scripts94/941_run.py controls | voynich | natural | NAME [NAME ...]
Writes results94/<name>.json (':' -> '__') and appends to results94/run941_log.txt.
"""
import sys, time, multiprocessing as mp
import common94 as C


def fname(name):
    return C.RES / (name.replace(":", "__") + ".json")


def one(name):
    t0 = time.time()
    res = C.analyse(name, C.build(name), log=lambda s: None)
    res["seconds"] = round(time.time() - t0, 1)
    C.jdump(res, fname(name))
    s1 = [t for t in C.F1 if res["tests"][t].get("holm_sig")]
    s2 = [t for t in C.F2 if res["holm"]["F2"][t]["sig"]]; s3 = [t for t in C.F2T if res["holm"]["F2T"][t]["sig"]]
    return "%s  %.0fs  F1 holm: %s | F2 holm: %s | F2T holm: %s" % (name, res["seconds"], ",".join(s1) or "none", ",".join(s2) or "none", ",".join(s3) or "none")


def natural():
    out = {}
    for k, us in C.natural_units().items():
        out[k] = C.natural_check(k, us)
        print(k, len(us), "D1 p=%s z=%.1f" % (out[k]["D1"]["p"], out[k]["D1"]["z"]),
              "D3 p=%s z=%.1f" % (out[k]["D3"]["p"], out[k]["D3"]["z"]), out[k]["top_closers"][:5], flush=True)
    C.jdump(out, C.RES / "natural_closers.json")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["natural"]:
        natural()
        sys.exit()
    names = C.CONTROLS if args == ["controls"] else ["voynich"] if args == ["voynich"] else args
    with mp.Pool(min(2, len(names))) as pool, open(C.RES / "run941_log.txt", "a") as log:
        for line in pool.imap_unordered(one, names):
            print(line, flush=True)
            log.write(line + "\n")
            log.flush()
