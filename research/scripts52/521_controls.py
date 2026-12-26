#!/usr/bin/env python3
"""Round 52 positive controls and gate (prereg PREREG52_PUNCTUATION.md, A1, A2).

Bede, Dante (gate) and psalms (supplementary) with real punctuation, standalone and
attached, 30 page-block bootstrap seeds each, laid out on Voynich line widths.
Writes results52/pc_runs.jsonl and results52/pc_gate.json.
"""
import sys, json, time, pathlib, multiprocessing as mp
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common52 as C

TEXTS = ["bede", "dante", "psalms"]
MODES = ["standalone", "attached"]
GATE = [("bede", "standalone"), ("bede", "attached"), ("dante", "standalone"), ("dante", "attached")]
SIGS = ("S1", "S2", "S3", "S4")


def is_punct(item):
    return item.startswith("P") and len(item) == 2 and item[1] in C.MARKS


def score_corpus(P, family, extra=(), gfinal=False, seed=0):
    items = P.word_items(extra) if family == "word" else P.glyph_items(gfinal)
    rows = [C.score_item(P, it, family, seed) for it in items]
    rows = C.combine(rows)
    pv = {}
    for r in rows:
        r["null"] = C.relocation_null(P, r["item"], family)
        for s in ("S1", "S2", "S4"):
            pv[(r["item"], s)] = r["null"][s]["p"]
    h = C.holm(pv)
    for r in rows:
        sig = [s for s in ("S1", "S2", "S4") if h[(r["item"], s)][1] and r["null"][s]["z"] > 0]
        r["holm"] = {s: h[(r["item"], s)][0] for s in ("S1", "S2", "S4")}
        r["sig"] = sig
        r["certifiable"] = r["rank"] <= 3 and len(sig) >= 2
    return rows


def task(args):
    text, mode, seed = args
    t0 = time.time()
    corp = C.control(text, mode, seed)
    P = C.Prep(corp)
    fam = "word" if mode == "standalone" else "glyph"
    rows = score_corpus(P, fam, seed=seed)
    return {"text": text, "mode": mode, "seed": seed, "family": fam, "n_tokens": P.n,
            "rows": rows, "secs": time.time() - t0}


def sig_rank(rows, s):
    vals = sorted([r for r in rows if r[s] == r[s]], key=lambda r: -r[s])
    return {r["item"]: k + 1 for k, r in enumerate(vals)}


def evaluate(runs):
    out = {}
    for text in TEXTS:
        for mode in MODES:
            rs = [r for r in runs if r["text"] == text and r["mode"] == mode]
            if not rs:
                continue
            hits, kp, cert, best_ranks, false_cert = [], [], [], [], 0
            sig_hits = {s: [] for s in SIGS}
            real_top = {}
            punct_counts = []
            for run in rs:
                rows = run["rows"]
                pun = [r for r in rows if is_punct(r["item"])]
                punct_counts.append(len(pun))
                best = min((r["rank"] for r in pun), default=999)
                best_ranks.append(best)
                hits.append(best <= 3)
                cert.append(any(r["certifiable"] for r in pun))
                false_cert += sum(1 for r in rows if r["certifiable"] and not is_punct(r["item"]))
                for s in SIGS:
                    sr = sig_rank(rows, s)
                    sig_hits[s].append(min((sr.get(r["item"], 999) for r in pun), default=999) <= 3)
                kp.append(len(pun))
            k_P = int(min(3, np.median(kp)))
            for run in rs:
                for r in run["rows"]:
                    if not is_punct(r["item"]):
                        real_top.setdefault(r["item"], 0)
                        if r["rank"] <= k_P:
                            real_top[r["item"]] += 1
            n = len(rs)
            worst_real = max(real_top.items(), key=lambda kv: kv[1]) if real_top else (None, 0)
            sens = float(np.mean(hits))
            spec_ok = worst_real[1] / n < 0.9
            out[f"{text}_{mode}"] = {
                "n_seeds": n, "sensitivity": sens, "sens_pass": sens >= 0.9,
                "k_P": k_P, "punct_items_median": float(np.median(punct_counts)),
                "worst_real_item": worst_real[0], "worst_real_share_top_kP": worst_real[1] / n,
                "spec_pass": spec_ok, "pass": sens >= 0.9 and spec_ok,
                "best_punct_rank_median": float(np.median(best_ranks)),
                "best_punct_rank_max": int(max(best_ranks)),
                "per_signature_recovery": {s: float(np.mean(v)) for s, v in sig_hits.items()},
                "punct_certified_rate": float(np.mean(cert)),
                "real_items_certified_total": false_cert,
                "gate_condition": (text, mode) in GATE,
            }
    gate = all(out[f"{t}_{m}"]["pass"] for t, m in GATE)
    return {"conditions": out, "gate_pass": gate}


def main():
    tasks = [(t, m, s) for t in TEXTS for m in MODES for s in range(C.N_SEEDS)]
    outf = C.RES / "pc_runs.jsonl"
    done = set()
    if outf.exists():
        for line in open(outf):
            d = json.loads(line)
            done.add((d["text"], d["mode"], d["seed"]))
    todo = [t for t in tasks if t not in done]
    log = open(C.RES / "run_log.txt", "a")
    log.write(f"[521] {time.ctime()} start, {len(todo)} tasks to do\n")
    log.flush()
    with mp.Pool(C.WORKERS) as pool, open(outf, "a") as f:
        for res in pool.imap_unordered(task, todo):
            C.jdump(res, C.RES / "_tmp.json")
            f.write(open(C.RES / "_tmp.json").read().replace("\n", "") + "\n")
            f.flush()
            log.write(f"[521] {res['text']} {res['mode']} seed {res['seed']} {res['secs']:.0f}s\n")
            log.flush()
    (C.RES / "_tmp.json").unlink(missing_ok=True)
    runs = [json.loads(l) for l in open(outf)]
    ev = evaluate(runs)
    C.jdump(ev, C.RES / "pc_gate.json")
    log.write(f"[521] {time.ctime()} done; gate_pass={ev['gate_pass']}\n")
    print(json.dumps(ev, indent=1))


if __name__ == "__main__":
    main()
