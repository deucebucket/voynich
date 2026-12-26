#!/usr/bin/env python3
"""Round 44 Part 1, n-gram: Kneser-Ney orders 1-6 on 10 folds of every Part-1 corpus, plus the
30-seed own-shuffle null at KN-5 (prereg scripts44/PREREG44_LM_TRANSFER.md).

Out: results44/ngram_real.jsonl (one line per corpus x fold), results44/ngram_null.jsonl
(one line per corpus x seed, all 10 folds pooled).  Resumable.
"""
import os
import sys
import pathlib
from multiprocessing import Pool

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lm44 as M  # noqa: E402

REAL = M.RES / "ngram_real.jsonl"
NULL = M.RES / "ngram_null.jsonl"
N_SEEDS = 30


def job_real(args):
    """One proper KN model per order k = 1..6 (top order k uses raw counts).  Boundary decisions
    from the order-5 and order-6 models."""
    name, f = args
    C = M.build_all()
    w = C[name]
    tr, va, te = M.fold_split(w, f)
    bits, bnd = [], {}
    for k in range(1, 7):
        kn = M.KN(tr, k)
        b, pb = kn.score(te)
        bits.append(float(b[k - 1]))
        if k in (5, 6):
            bnd["bnd%d" % k] = M.boundary_stats(pb[k], te)
    nw = int((te == M.BND).sum())
    return REAL, {"corpus": name, "fold": f, "n_sym": int(len(te)), "n_words": nw, "bits": bits, **bnd}


def job_null(args):
    name, s = args
    C = M.build_all()
    meta = M.load_meta()
    w = M.shuffle_within_pages(C[name], meta["page_lengths"], s)
    tot, nsym = 0.0, 0
    for f in range(10):
        tr, va, te = M.fold_split(w, f)
        kn = M.KN(tr, 5)
        bits, _ = kn.score(te)
        tot += bits[4]
        nsym += len(te)
    return NULL, {"corpus": name, "seed": s, "bits5": tot / nsym}


def main():
    M.build_all()
    M.RES.mkdir(exist_ok=True)
    done_r = {(r["corpus"], r["fold"]) for r in M.read_jsonl(REAL)}
    done_n = {(r["corpus"], r["seed"]) for r in M.read_jsonl(NULL)}
    jobs = [(job_real, (c, f)) for c in M.PART1 for f in range(10) if (c, f) not in done_r]
    jobs += [(job_null, (c, s)) for c in M.PART1 if c != "voynich_shuffled"
             for s in range(1, N_SEEDS + 1) if (c, s) not in done_n]
    print(len(jobs), "jobs", flush=True)
    with Pool(int(os.environ.get("N44", "8"))) as p:
        for k, (path, rec) in enumerate(p.imap_unordered(_run, jobs)):
            M.append_jsonl(path, rec)
            if k % 50 == 0:
                print(k, flush=True)


def _run(j):
    fn, a = j
    return fn(a)


if __name__ == "__main__":
    main()
