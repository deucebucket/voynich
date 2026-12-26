#!/usr/bin/env python3
"""Round 44b transfer retest (prereg scripts44b/PREREG44b_TRANSFER_RETEST.md).

Jobs (seeds 11..30, in seed order so partial output always holds complete seeds):
  pretrain   10 sources x 600 steps                           -> results44b/pretrain.jsonl
  rank       5 targets x (10 sources + scratch) x 300 steps   -> results44b/transfer.jsonl
  reinit-1   enc_latin, enc_nahuatl x 10 sources (gate)       -> results44b/transfer.jsonl
  reinit-2   voynich, noise, timm x 10 sources, queued only when the reinit gate passes
Reinit-1 futility (prereg): stop it once more than 4 complete seeds fail to put the true
source on top for either encrypted target (16/20 can no longer be reached).

Resumable: done jobs are read back from the jsonl files; checkpoints are written atomically.
At most N44B (default 4) single-thread workers.  Run under nice -n 10.
"""
import json
import os
import sys
import time
import pathlib
from multiprocessing import Pool

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lm44b as B  # noqa: E402

M = B.M
PRE = B.RES / "pretrain.jsonl"
OUT = B.RES / "transfer.jsonl"
STATE = B.RES / "reinit_gate_state.json"


def job_pre(src, s):
    torch = M._torch()
    t0 = time.time()
    C = B.build_all()
    model = M.make_model(100 + s)
    M.train(model, M.to_stream(C["src_" + src]), B.PRE_STEPS, 100 + s)
    p = B.ckpt(src, s)
    tmp = p.with_suffix(".tmp")
    torch.save(model.state_dict(), tmp)
    os.replace(tmp, p)
    return "pre", {"source": src, "seed": s, "secs": round(time.time() - t0, 1)}


def job_ft(tgt, src, variant, s):
    torch = M._torch()
    t0 = time.time()
    C = B.build_all()
    ft, va, te = B.split44b(C[tgt], s)
    model = M.make_model(300 + s)
    if src != "scratch":
        model.load_state_dict(torch.load(B.ckpt(src, s), weights_only=True))
        if variant == "reinit":
            M.reinit_embeddings(model, 400 + s)
    info = M.train(model, ft, B.FT_STEPS, 200 + s, val=va, eval_every=B.FT_EVERY, warmup=B.FT_WARMUP)
    bits = M.evaluate(model, te)
    return "ft", {"target": tgt, "source": src, "variant": variant, "seed": s,
                  "test_bits": bits / (len(te) - 1), "n_test": int(len(te) - 1),
                  "n_ft": int(len(ft)), "n_val": int(len(va)), "secs": round(time.time() - t0, 1), **info}


def _run(j):
    kind, args = j
    return (job_pre if kind == "pre" else job_ft)(*args)


def ft_key(r):
    return (r["target"], r["source"], r["variant"], r["seed"])


def gate_status(recs):
    """Reinit stage-1 recovery per encrypted target over complete seeds."""
    g = {}
    for tgt, true in B.TRUE_SOURCE.items():
        ok = fail = 0
        for s in B.SEEDS:
            sc = recs.get((tgt, "scratch", "none", s))
            rows = {src: recs.get((tgt, src, "reinit", s)) for src in B.SOURCES}
            if sc is None or any(v is None for v in rows.values()):
                continue
            top = min(rows, key=lambda k: rows[k]["test_bits"])
            ok += top == true
            fail += top != true
        g[tgt] = {"recovered": ok, "failed": fail}
    futile = any(v["failed"] > 4 for v in g.values())
    passed = all(v["recovered"] >= 16 for v in g.values())
    return {"per_target": g, "futile": futile, "passed": passed}


CORE_SOURCES = ["latin", "nahuatl", "hebrew", "italian", "german"]
CORE_TARGETS = ["voynich", "noise", "timm"]


def plan(recs, pre_done, state):
    # Order only (no change to the design): the core block first (rank, Voynich and its two
    # calibrators, the two leads and three comparison sources, all 20 seeds), then the rest.
    jobs = []
    for s in B.SEEDS:
        for src in CORE_SOURCES:
            if (src, s) not in pre_done:
                jobs.append(("pre", (src, s)))
        for tgt in CORE_TARGETS:
            jobs.append(("ft", (tgt, "scratch", "none", s)))
            for src in CORE_SOURCES:
                jobs.append(("ft", (tgt, src, "rank", s)))
    for s in B.SEEDS:
        for src in B.SOURCES:
            if (src, s) not in pre_done:
                jobs.append(("pre", (src, s)))
        for tgt in B.RANK_TARGETS:
            jobs.append(("ft", (tgt, "scratch", "none", s)))
            for src in B.SOURCES:
                jobs.append(("ft", (tgt, src, "rank", s)))
        if not state.get("futile"):
            for tgt in B.GATE_TARGETS:
                for src in B.SOURCES:
                    jobs.append(("ft", (tgt, src, "reinit", s)))
    if state.get("passed"):
        for s in B.SEEDS:
            for tgt in B.REINIT_STAGE2:
                for src in B.SOURCES:
                    jobs.append(("ft", (tgt, src, "reinit", s)))
    seen, out = set(), []
    for j in jobs:
        if j in seen or (j[0] == "ft" and tuple(j[1]) in recs):
            continue
        seen.add(j)
        out.append(j)
    return out


def ready(j, pre_done):
    if j[0] == "pre":
        return True
    src, s = j[1][1], j[1][3]
    return src == "scratch" or (src, s) in pre_done


def main():
    B.build_all()
    (B.CACHE / "pre").mkdir(parents=True, exist_ok=True)
    n = int(os.environ.get("N44B", "4"))
    recs = {ft_key(r): r for r in M.read_jsonl(OUT)}
    pre_done = {(r["source"], r["seed"]) for r in M.read_jsonl(PRE) if B.ckpt(r["source"], r["seed"]).exists()}
    state = gate_status(recs)
    running = {}
    with Pool(n, maxtasksperchild=20) as pool:
        while True:
            todo = [j for j in plan(recs, pre_done, state) if j not in running]
            if not todo and not running:
                break
            for j in todo:
                if len(running) >= n:
                    break
                if ready(j, pre_done):
                    running[j] = pool.apply_async(_run, (j,))
            time.sleep(2)
            for j in [j for j, a in running.items() if a.ready()]:
                kind, rec = running.pop(j).get()
                if kind == "pre":
                    M.append_jsonl(PRE, rec)
                    pre_done.add((rec["source"], rec["seed"]))
                else:
                    M.append_jsonl(OUT, rec)
                    recs[ft_key(rec)] = rec
                    if rec["variant"] == "reinit":
                        state = gate_status(recs)
                        json.dump(state, open(STATE, "w"), indent=1)
                print(time.strftime("%H:%M:%S"), kind, json.dumps(rec), "| running", len(running),
                      "| todo", len(todo), flush=True)
    state = gate_status(recs)
    json.dump(state, open(STATE, "w"), indent=1)
    print("done", json.dumps(state), flush=True)


if __name__ == "__main__":
    main()
