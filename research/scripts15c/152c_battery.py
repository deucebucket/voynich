#!/usr/bin/env python3
"""Round 15c battery.  Usage: 152c_battery.py STAGE ...   (appends to results15c/battery_<stage>.jsonl)
  even   Americas usable, evenA/evenB (control)
  full   Americas usable, full 34,873
  mid    Americas usable + Popol Vuh OCR, first 20,000
  k5     every pool corpus (41 old + 60 Americas + 3 OCR) first 5,000 words; Voynich 3 page sets (k51..k53)
  trans  trans_jobs.json (written by 153c_rank.py)
30-seed nulls, <= 4 workers."""
import json, multiprocessing as mp, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15c as C  # noqa: E402
from world.transforms import TRANSFORMS  # noqa: E402


def jobs(stage):
    if stage == "even":
        return [(n, "none", h) for n in C.AM_USABLE for h in ("evenA", "evenB")]
    if stage == "full":
        return [(n, "none", "full") for n in C.AM_USABLE]
    if stage == "mid":
        return [(n, "none", "mid") for n in C.AM_USABLE + ["kiche_popol_vuh_1861_ocr"]]
    if stage == "k5":
        return [("voynich", "none", f"k5{i}") for i in (1, 2, 3)] + \
               [(n, "none", "k5") for n in C.OLD_BASE + C.AM_USABLE + C.AM_OCR]
    if stage == "trans":
        return [tuple(j) for j in json.load(open(C.R15C / "trans_jobs.json"))]
    raise SystemExit(stage)


def work(job):
    t0 = time.time()
    try:
        res = C.W.F.compute(C.tokens_for(*job))
    except Exception as e:
        return {"job": job, "error": f"{type(e).__name__}: {e}"}
    res.update({"job": job, "seconds": round(time.time() - t0, 1)})
    return res


def main(stages):
    for stage in stages:
        path = C.R15C / f"battery_{stage}.jsonl"
        done = set()
        if path.exists():
            done = {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l}
        todo = [j for j in jobs(stage) if j not in done]
        print(f"[{stage}] {len(todo)} to run, {len(done)} done", flush=True)
        with mp.Pool(C.W.N_WORKERS) as pool, open(path, "a") as f:
            for k, res in enumerate(pool.imap_unordered(work, todo), 1):
                f.write(json.dumps(res) + "\n"); f.flush()
                print(f"[{stage}] {k}/{len(todo)} {res['job']} {res.get('seconds', res.get('error'))}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
