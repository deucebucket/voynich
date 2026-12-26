#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 44 Part 2, transfer (Owner's idea): pretrain the small transformer on each source
language (equal compute), fine-tune on a fixed small budget of each target, compare held-out
target loss with training from scratch (prereg scripts44/PREREG44_LM_TRANSFER.md).

Phase 1: 10 sources x 10 seeds pretraining, weights cached in results44/cache/pre/.
Phase 2: 7 targets x (10 sources x 2 variants + scratch) x 10 seeds fine-tunes.
Out: results44/pretrain.jsonl, results44/transfer.jsonl.  Resumable at job level.
"""
import os
import sys
import time
import pathlib
from multiprocessing import Pool

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lm44 as M  # noqa: E402

PRE = M.RES / "pretrain.jsonl"
OUT = M.RES / "transfer.jsonl"
PDIR = M.CACHE / "pre"
SEEDS = range(1, 11)
PRE_STEPS = 600         # deviation D6 (prereg 1000), CPU shared with other sessions
FT_STEPS = 100           # deviation D5 (prereg 200 / 25 / 20), CPU shared with other sessions
FT_EVERY = 20
FT_WARMUP = 10


def ckpt(src, s):
    return PDIR / ("%s_s%d.pt" % (src, s))


def job_pre(args):
    src, s = args
    torch = M._torch()
    t0 = time.time()
    C = M.build_all()
    stream = M.to_stream(C["src_" + src])
    model = M.make_model(100 + s)
    M.train(model, stream, PRE_STEPS, 100 + s)
    tmp = ckpt(src, s).with_suffix(".tmp")
    torch.save(model.state_dict(), tmp)
    os.replace(tmp, ckpt(src, s))
    return PRE, {"source": src, "seed": s, "secs": round(time.time() - t0, 1)}


def _done():
    return {(r["target"], r["source"], r["variant"], r["seed"]) for r in M.read_jsonl(OUT)}


def job_ft(args):
    tgt, src, variant, s = args
    if args in _done():                 # another runner (FT_ONLY helper) already did it
        return None, None
    torch = M._torch()
    t0 = time.time()
    C = M.build_all()
    ft, va, te = M.transfer_split(C[tgt], s)
    if src == "scratch":
        model = M.make_model(300 + s)
    else:
        model = M.make_model(300 + s)
        model.load_state_dict(torch.load(ckpt(src, s), weights_only=True))
        if variant == "reinit":
            M.reinit_embeddings(model, 400 + s)
    info = M.train(model, ft, FT_STEPS, 200 + s, val=va, eval_every=FT_EVERY, warmup=FT_WARMUP)
    bits = M.evaluate(model, te)
    return OUT, {"target": tgt, "source": src, "variant": variant, "seed": s,
                 "test_bits": bits / (len(te) - 1), "n_test": int(len(te) - 1),
                 "n_ft": int(len(ft)), "secs": round(time.time() - t0, 1), **info}


def all_ft_jobs():
    jobs = []
    for s in SEEDS:
        for tgt in M.TARGETS:
            jobs.append((tgt, "scratch", "none", s))
            for src in M.SOURCES:
                for v in ("rank", "reinit"):
                    jobs.append((tgt, src, v, s))
    return jobs


def ft_helper(n):
    """Fine-tune jobs whose pretrained weights already exist, while phase 1 still runs elsewhere."""
    while True:
        done = _done()
        todo = [j for j in all_ft_jobs() if j not in done]
        ready = [j for j in todo if j[1] == "scratch" or ckpt(j[1], j[3]).exists()]
        print(len(todo), "todo,", len(ready), "ready", flush=True)
        if not todo:
            return
        if not ready:
            time.sleep(60)
            continue
        import random
        random.Random(os.getpid() + len(todo)).shuffle(ready)   # several helpers rarely collide
        with Pool(n) as p:
            for rec in p.imap_unordered(_run, [(job_ft, j) for j in ready[:n * 8]]):
                if rec[1] is not None:
                    M.append_jsonl(rec[0], rec[1])


def _run(j):
    return j[0](j[1])


def main():
    M.build_all()
    PDIR.mkdir(parents=True, exist_ok=True)
    n = int(os.environ.get("N44", "8"))
    if os.environ.get("FT_ONLY") == "1":
        return ft_helper(n)
    pre_jobs = [(job_pre, (src, s)) for s in SEEDS for src in M.SOURCES if not ckpt(src, s).exists()]
    print(len(pre_jobs), "pretrain jobs", flush=True)
    with Pool(n) as p:
        for k, (path, rec) in enumerate(p.imap_unordered(_run, pre_jobs)):
            M.append_jsonl(path, rec)
            print("pre", k, rec, flush=True)
    done = {(r["target"], r["source"], r["variant"], r["seed"]) for r in M.read_jsonl(OUT)}
    jobs = []
    for s in SEEDS:
        for tgt in M.TARGETS:
            jobs.append((tgt, "scratch", "none", s))
            for src in M.SOURCES:
                for v in ("rank", "reinit"):
                    jobs.append((tgt, src, v, s))
    jobs = [(job_ft, j) for j in jobs if j not in done]
    print(len(jobs), "fine-tune jobs", flush=True)
    with Pool(n) as p:
        for k, (path, rec) in enumerate(p.imap_unordered(_run, jobs)):
            if rec is None:
                continue
            M.append_jsonl(path, rec)
            if k % 20 == 0:
                print("ft", k, rec["target"], rec["source"], rec["variant"], rec["seed"], rec["secs"], flush=True)


if __name__ == "__main__":
    main()
