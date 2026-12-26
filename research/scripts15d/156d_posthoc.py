#!/usr/bin/env python3
"""POST-HOC controls (added after seeing that word-level and fused mixtures of Chinese move toward Voynich on F5/F7):
 shuf:<parent>   parent words in random global order (word-order structure destroyed, vocabulary intact)
 selfw:<parent>|<variant> run/alternation mixing of the parent's first half with its own second half (no second language)
 self:<parent>|q fused(parent stems, parent's own affix pattern) at fraction q: the fusion mechanism with no second language
Appends to results15d/battery_posthoc.jsonl.  4 workers."""
import json, multiprocessing as mp, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import w15d as X  # noqa: E402

PAR = ["chinese_classical", "latin_caesar", "greek_herodotus", "nahuatl_huasteca_central_ot", "nahuatl_axolotl", "quechua_huallaga_ot"]


def jobs():
    js = [[f"shuf:{p}", t, "full"] for p in PAR for t in X.TRANS]
    js += [[f"self:{p}|{q}", t, "full"] for p in ("chinese_classical", "latin_caesar") for q in (0.3, 0.5) for t in X.TRANS]
    js += [[f"selfw:{p}|{v}", t, "full"] for p in ("chinese_classical", "quechua_huallaga_ot") for v in ("word70", "word50", "seg70") for t in X.TRANS]
    return js


def work(job):
    t0 = time.time()
    try:
        res = X.W.F.compute(X.tokens_job(job))
    except Exception as e:
        return {"job": job, "error": f"{type(e).__name__}: {e}"}
    res.update({"job": job, "seconds": round(time.time() - t0, 1)})
    return res


if __name__ == "__main__":
    path = X.R15D / "battery_posthoc.jsonl"
    done = {tuple(json.loads(l)["job"]) for l in open(path) if '"error"' not in l} if path.exists() else set()
    todo = [j for j in jobs() if tuple(j) not in done]
    print(f"[posthoc] {len(todo)} to run", flush=True)
    with mp.Pool(X.W.N_WORKERS) as pool, open(path, "a") as f:
        for k, res in enumerate(pool.imap_unordered(work, todo), 1):
            f.write(json.dumps(res) + "\n"); f.flush()
            print(f"[posthoc] {k}/{len(todo)} {res['job']} {res.get('seconds', res.get('error'))}", flush=True)
