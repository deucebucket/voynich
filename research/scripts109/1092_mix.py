#!/usr/bin/env python3
"""Round 109 H3K: mixture of K key-variants (K = 1..6) on page glyph transitions (prereg section 6).

Per corpus: observed held-out curve, full-data fits (assignments for cross-tabs), 30 global-shuffle nulls,
30 page bootstraps.  Checkpointed per task in results109/mix_<corpus>.jsonl.
Usage: 1092_mix.py [corpus ...]
"""
import lib109 as X
import sys, json, collections
from multiprocessing import Pool
import numpy as np
import gen109 as Gn
import lib10 as L

log = X.Log("run1092_log.txt")
N_NULL = 30
N_BOOT = 30
MIN_PAGE = 80

CORPORA = ["K1_k4_latin", "K2_k4_latin", "K3_k4_latin", "K4_k4_latin", "K3_k8_latin", "K3_k4_italian",
           "topic2_latin", "topicdis_latin", "timm", "voynich"]


def build(name):
    """-> (tokens, true page->group or None)"""
    if name == "voynich":
        return Gn.voynich(), None
    if name == "timm":
        return Gn.timm(), None
    if name == "topic2_latin":
        return Gn.topic_two_source("latin", 109020)[0], None
    if name == "topicdis_latin":
        return Gn.topic_disjoint("latin", 109030)[0], None
    K, k, lang = name.split("_")
    return Gn.kkey(lang, int(K[1:]), int(k[1:]), 109040 + int(K[1:]) * 10 + int(k[1:]))


def pages(toks):
    P = {}
    order = []
    for i, t in enumerate(toks):
        if t["pg"] not in P:
            P[t["pg"]] = []
            order.append(t["pg"])
        P[t["pg"]].append(i)
    pg = [p for p in order if len(P[p]) >= MIN_PAGE]
    return pg, [P[p] for p in pg]


_C = {}


def corpus(name):
    if name not in _C:
        _C.clear()
        toks, lab = build(name)
        pg, U = pages(toks)
        labels = X.label_set([[t["u"] for t in toks]], minc=20)
        _C[name] = (toks, lab, pg, U, labels)
    return _C[name]


def task(arg):
    name, kind, s = arg
    toks, lab, pg, U, labels = corpus(name)
    if kind == "obs":
        hll, curves = X.mix_curve(toks, U, labels, seed=109)
        K = len(labels)
        full = [X.tmatrix(X.words_of(toks, u), labels) for u in U]
        fit = X.mix_heldout(full, full, K, X.unit_maps(full, K), seed=109)
        return {"kind": "obs", "s": 0, "hll": hll, "pages": pg, "labels": labels,
                "fit_full": {k: {"z": v["z"], "moved": v["moved"]} for k, v in fit.items()},
                "true": [lab[p] for p in pg] if lab else None}
    if kind == "null":
        tn = L.shuffle_tokens(toks, "global", 109100 + s)
        hll, _ = X.mix_curve(tn, U, labels, seed=109100 + s)
        return {"kind": "null", "s": s, "hll": hll}
    rng = np.random.default_rng(109200 + s)
    pick = rng.integers(0, len(U), len(U))
    hll, _ = X.mix_curve(toks, [U[i] for i in pick], labels, seed=109200 + s)
    return {"kind": "boot", "s": s, "hll": hll}


def main():
    want = sys.argv[1:] or CORPORA
    for name in CORPORA:
        if name not in want:
            continue
        path = X.RES / ("mix_%s.jsonl" % name)
        done = set()
        if path.exists():
            for line in open(path):
                d = json.loads(line)
                done.add((d["kind"], d["s"]))
        jobs = [(name, "obs", 0)] + [(name, "null", s) for s in range(N_NULL)] + [(name, "boot", s) for s in range(N_BOOT)]
        jobs = [j for j in jobs if (j[1], j[2]) not in done]
        log(name, "tasks", len(jobs), "done", len(done))
        if not jobs:
            continue
        with Pool(2) as pool, open(path, "a") as f:
            for d in pool.imap_unordered(task, jobs, chunksize=1):
                d["corpus"] = name
                f.write(json.dumps(X.clean(d)) + "\n")
                f.flush()
                h = d["hll"]
                log(name, d["kind"], d["s"], "dHLL", [round(h[str(k)] - h[str(k - 1)] if str(k) in h else
                                                         h[k] - h[k - 1], 5) for k in range(2, X.MAX_K + 1)])
    log("finished", want)


if __name__ == "__main__":
    main()
