#!/usr/bin/env python3
"""Run the battery.  Usage: 153_battery.py STAGE [STAGE ...]

  half    positive-control samples (10,000 tokens, first and last) of every base corpus
  full    Voynich, every base corpus and alternate scheme with >= 34,873 tokens
  mid     20,000-token samples of every corpus with >= 20,000 tokens, and 3 Voynich samples
  even    POST HOC: interleaved 10,000-token split of every base corpus (diagnostic only)
  trans   every transform of every base corpus with >= 34,873 tokens (full size)

Each job is one (corpus, transform, size) and runs lib10.null_dist with 30 seeds for both
nulls.  At most 4 worker processes; results are appended to results15/battery_<stage>.jsonl
and finished jobs are skipped on a rerun."""
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world import features as F  # noqa: E402
from world.build import load_manifest  # noqa: E402
from world.criteria import SIZES  # noqa: E402
from world.layout import tokens_for  # noqa: E402
from world.paths import N_WORKERS, RESULTS  # noqa: E402
from world.transforms import TRANSFORMS  # noqa: E402


def jobs(stage):
    man = load_manifest()
    base = [n for n, m in man.items() if not m["variant_of"]]
    big = lambda n: man[n]["tokens_available"] >= SIZES["full"]
    if stage == "half":
        out = [("voynich", "none", "halfA"), ("voynich", "none", "halfB")]
        out += [(n, "none", h) for n in man if man[n]["tokens_available"] >= 2 * SIZES["half"] for h in ("halfA", "halfB")]
    elif stage == "even":      # post-hoc diagnostic, added after the positive control was seen
        out = [("voynich", "none", "evenA"), ("voynich", "none", "evenB")]
        out += [(n, "none", h) for n in base if man[n]["tokens_available"] >= 2 * SIZES["half"] for h in ("evenA", "evenB")]
    elif stage == "full":
        out = [("voynich", "none", "full")] + [(n, "none", "full") for n in man if big(n)]
    elif stage == "mid":
        out = [("voynich", "none", f"mid{i}") for i in (1, 2, 3)]
        out += [(n, "none", "mid") for n in man if man[n]["tokens_available"] >= SIZES["mid"]]
    elif stage == "trans":
        out = [(n, t, "full") for t in TRANSFORMS if t != "none" for n in base if big(n)]
    else:
        raise SystemExit(f"unknown stage {stage}")
    return out


def work(job):
    t0 = time.time()
    try:
        res = F.compute(tokens_for(*job))
    except Exception as e:  # recorded, not hidden
        return {"job": job, "error": f"{type(e).__name__}: {e}"}
    res.update({"job": job, "seconds": round(time.time() - t0, 1)})
    return res


def main(stages):
    for stage in stages:
        path = RESULTS / f"battery_{stage}.jsonl"
        done = set()
        if path.exists():
            done = {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}
        todo = [j for j in jobs(stage) if j not in done]
        print(f"[{stage}] {len(todo)} jobs to run, {len(done)} done", flush=True)
        with mp.Pool(N_WORKERS) as pool, open(path, "a") as f:
            for k, res in enumerate(pool.imap_unordered(work, todo), 1):
                f.write(json.dumps(res) + "\n")
                f.flush()
                print(f"[{stage}] {k}/{len(todo)} {res['job']} {res.get('seconds', res.get('error'))}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["half", "full", "mid", "trans"])
