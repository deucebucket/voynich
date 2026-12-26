#!/usr/bin/env python3
"""Round 49 search on Voynich, the five language controls (correct order), 30 shuffled-Voynich
and 30 Timm corpora.  Identical order set and hill-climb budget for all.
Appends to results49/search.jsonl (finished jobs are skipped on a rerun)."""
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common49 as M  # noqa: E402

OUT = M.RES / "search.jsonl"
_VNM = {}


def vnm():
    if "nm" not in _VNM:
        p = M.RES / "voynich_null_means.json"
        if p.exists():
            _VNM["nm"] = json.load(open(p))
        else:
            _VNM["nm"] = M.null_means(M.voynich())
            json.dump(_VNM["nm"], open(p, "w"), indent=1)
    return _VNM["nm"]


def jobs():
    out = [("voynich", 0)] + [(l, 0) for l in M.CONTROL_LANGS]
    out += [("shuffled", s) for s in range(M.N_NULL)] + [("timm", s) for s in range(M.N_NULL)]
    return out


def work(job):
    kind, s = job
    t0 = time.time()
    if kind == "voynich":
        tok, nm = M.voynich(), vnm()
    elif kind == "shuffled":
        tok, nm = M.shuffled_voynich(s), vnm()      # same page contents -> same nulls
    elif kind == "timm":
        tok = M.timm(s)
        nm = M.null_means(tok)
    else:
        tok = M.language(kind)
        nm = M.null_means(tok)
    r = M.search_corpus(tok, kind, 4910 + s, nm=nm)
    r["job"] = [kind, s]
    r["nwce_null_sd"] = nm["nwce_null_sd"]
    r["seconds"] = round(time.time() - t0, 1)
    return r


def main():
    vnm()
    done = set()
    if OUT.exists():
        done = {tuple(json.loads(l)["job"]) for l in open(OUT)}
    todo = [j for j in jobs() if j not in done]
    print(len(todo), "jobs", flush=True)
    with mp.Pool(M.N_WORKERS) as pool, open(OUT, "a") as f:
        for k, r in enumerate(pool.imap_unordered(work, todo), 1):
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(k, r["job"], r["seconds"], {fm: round(v["gain"], 4) for fm, v in r["families"].items()}, flush=True)


if __name__ == "__main__":
    main()
