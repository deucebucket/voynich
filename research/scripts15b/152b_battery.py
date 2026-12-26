#!/usr/bin/env python3
"""Round 15b battery.  Usage: 152b_battery.py STAGE [STAGE ...]
  even   control samples A/B (interleaved blocks) of every base corpus with >= 20,000 words, plus Voynich
  full   Voynich 10b (34,873), every base corpus and alternate scheme with >= 34,873 words
  mid    three 20,000-token Voynich page sets, every corpus with >= 20,000 words
  kaq    kaqchikel_annals, first 10,000 words (10,000-token tier)
  trans  every transform of every base corpus with >= 34,873 tokens (full size)
30-seed nulls (world.features.compute).  At most 4 workers; appends to results15b/battery_<stage>.jsonl,
finished jobs are skipped on a rerun."""
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15b as W  # noqa: E402
from world.transforms import TRANSFORMS  # noqa: E402


def jobs(stage):
    man = W.load_manifest()
    base = [n for n, m in man.items() if not m["variant_of"]]
    avail = lambda n: man[n]["tokens_available"]
    if stage == "even":
        out = [("voynich", "none", "evenA"), ("voynich", "none", "evenB")]
        out += [(n, "none", h) for n in base if avail(n) >= 2 * W.HALF_N for h in ("evenA", "evenB")]
    elif stage == "full":
        out = [("voynich", "none", "full")] + [(n, "none", "full") for n in man if avail(n) >= W.FULL_N]
    elif stage == "mid":
        out = [("voynich", "none", f"mid{i}") for i in (1, 2, 3)]
        out += [(n, "none", "mid") for n in man if avail(n) >= W.SIZES["mid"]]
    elif stage == "kaq":
        out = [(W.NEW, "none", "halfA")]
    elif stage == "trans":
        out = [(n, t, "full") for t in TRANSFORMS if t != "none" for n in base if avail(n) >= W.FULL_N]
    else:
        raise SystemExit(f"unknown stage {stage}")
    return out


def work(job):
    t0 = time.time()
    try:
        res = W.F.compute(W.tokens_for(*job))
    except Exception as e:
        return {"job": job, "error": f"{type(e).__name__}: {e}"}
    res.update({"job": job, "seconds": round(time.time() - t0, 1)})
    return res


def main(stages):
    for stage in stages:
        path = W.R15B / f"battery_{stage}.jsonl"
        done = set()
        if path.exists():
            done = {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}
        todo = [j for j in jobs(stage) if j not in done]
        print(f"[{stage}] {len(todo)} jobs to run, {len(done)} done", flush=True)
        with mp.Pool(W.N_WORKERS) as pool, open(path, "a") as f:
            for k, res in enumerate(pool.imap_unordered(work, todo), 1):
                f.write(json.dumps(res) + "\n")
                f.flush()
                print(f"[{stage}] {k}/{len(todo)} {res['job']} {res.get('seconds', res.get('error'))}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
