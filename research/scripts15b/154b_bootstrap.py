#!/usr/bin/env python3
"""Page SUBSAMPLING bootstrap (80% of pages, no page twice; criteria.json "bootstrap").  60 replicates per job.
Jobs come from results15b/boot_jobs.json (written by 153b_rank.py); appends to results15b/boot_<tier>.jsonl;
finished jobs are skipped.  At most 4 workers."""
import json
import multiprocessing as mp
import pathlib
import random
import sys
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15b as W  # noqa: E402

N_BOOT = 60
FRAC = 0.8


def compute_boot_sub(tokens, seed):
    """One replicate.  The corpus is shuffled once per null on the full data, then the SAME 80% page subset
    is cut from the real and both shuffled corpora (no page repeats, so nothing is duplicated)."""
    L, F = W.L, W.F
    pages = L.groups(tokens, "pg")
    rng = random.Random(seed)
    order = sorted(rng.sample(range(len(pages)), int(round(FRAC * len(pages)))))
    cut = lambda t: L._resample_pages(t, pages, order)
    res = cut(tokens)
    wsh = cut(L.shuffle_tokens(tokens, "within_page", seed + 1))
    gsh = cut(L.shuffle_tokens(tokens, "glyph_within_word", seed + 2))
    return F.assemble(F.invariant_stats(res), F.word_order_stats(res), F.word_order_stats(wsh),
                      F.glyph_stats(res), F.glyph_stats(gsh))


def work(job):
    toks = W.tokens_for(*job)
    seed0 = 70000 + zlib.crc32("|".join(job).encode()) % 100000 * 1000
    reps = [compute_boot_sub(toks, seed0 + 10 * b) for b in range(N_BOOT)]
    return {"job": job, "reps": [[r[f] for f in W.FEATURES] for r in reps]}


def main(tiers):
    plan = json.load(open(W.R15B / "boot_jobs.json"))
    for tier in tiers or plan:
        path = W.R15B / f"boot_{tier}.jsonl"
        done = {tuple(json.loads(l)["job"]) for l in open(path)} if path.exists() else set()
        todo = [tuple(j) for j in plan[tier] if tuple(j) not in done]
        print(f"[boot {tier}] {len(todo)} to run", flush=True)
        with mp.Pool(W.N_WORKERS) as pool, open(path, "a") as f:
            for k, res in enumerate(pool.imap_unordered(work, todo), 1):
                f.write(json.dumps(res) + "\n")
                f.flush()
                print(f"[boot {tier}] {k}/{len(todo)} {res['job']}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
