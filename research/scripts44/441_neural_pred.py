#!/usr/bin/env python3
"""Round 44 Part 1, transformer from scratch: 10 folds x every Part-1 corpus, plus the paired
own-shuffle (seed 44) copy of each language control (prereg scripts44/PREREG44_LM_TRANSFER.md).

Out: results44/neural_pred.jsonl (one line per corpus x fold).  Resumable.
"""
import os
import sys
import time
import pathlib
from multiprocessing import Pool

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lm44 as M  # noqa: E402

OUT = M.RES / "neural_pred.jsonl"
STEPS = 1000
EVERY = 100
# own-shuffle copies (seed 44) for the transformer cross-word comparison; Voynich's is the
# voynich_shuffled corpus itself.  Deviation D2 (CPU budget): only the two positive-control
# languages get a transformer shuffle copy; every corpus has the 30-seed KN null.
SHUF = ["latin_bede"]    # deviation D3: italian_dante dropped from the transformer runs


def corpus(name):
    C = M.build_all()
    if name.endswith("__shuf"):
        return M.shuffle_within_pages(C[name[:-6]], M.load_meta()["page_lengths"], M.SEED)
    return C[name]


def job(args):
    name, f = args
    t0 = time.time()
    tr, va, te = M.fold_split(corpus(name), f)
    model = M.make_model(f)
    info = M.train(model, tr, STEPS, f, val=va, eval_every=EVERY)
    bits, pb = M.evaluate(model, te, want_boundary=True)
    tgt = te[1:]
    return {"corpus": name, "fold": f, "n_sym": int(len(tgt)), "n_words": int((tgt == M.BND).sum()),
            "bits": bits, "bnd": M.boundary_stats(pb, tgt), "params": M.n_params(model),
            "secs": round(time.time() - t0, 1), **info}


def main():
    M.build_all()
    done = {(r["corpus"], r["fold"]) for r in M.read_jsonl(OUT)}
    # Deviation D3 (CPU shared with other jobs): the core corpora run first on all folds; the
    # pool languages only if PART1_ALL=1.
    core = ["voynich", "voynich_shuffled", "latin_bede"] + [c + "__shuf" for c in SHUF]
    rest = ["timm", "noise"] + [c for c in M.PART1 if c not in core + ["timm", "noise", "enc_latin"]]
    names = core + (rest if os.environ.get("PART1_ALL") == "1" else [])
    jobs = [(c, f) for f in range(10) for c in names if (c, f) not in done]
    print(len(jobs), "jobs", flush=True)
    with Pool(int(os.environ.get("N44", "8"))) as p:
        for k, rec in enumerate(p.imap_unordered(job, jobs)):
            M.append_jsonl(OUT, rec)
            print(k, rec["corpus"], rec["fold"], rec["secs"], flush=True)


if __name__ == "__main__":
    main()
