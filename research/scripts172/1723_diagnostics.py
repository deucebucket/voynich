#!/usr/bin/env python3
"""Round 172 diagnostics (prereg sec. 2): is R144's slot instrument an order statistic?

DX-144-ORDER: R144's own eval_positional_semantics on R144's own token stream (eva_words.jsonl,
paragraph lines, raw chars and atomic regex), real vs 30 within-line and 30 within-page shuffles;
and on corpus 10b units, real vs 30 within-line shuffles.  n_perm = 50 (z not used).
DX-144-PC: the same instrument on the planted corpora of 1722 (PC-PRE / PC-CORE / PC-SUF, p = 0.10,
10 seeds each) and on their unplanted within-line-shuffled bases.
Writes results172/diag_172.json.
"""
import importlib
import json
import multiprocessing as mp
import os
import pathlib
import random
import re
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "results172"
sys.path.insert(0, str(BASE / "scripts144"))
sys.path.insert(0, str(BASE / "scripts172"))
c144 = importlib.import_module("144_controls")
e144 = importlib.import_module("144_eval")
h2h = importlib.import_module("1722_head_to_head")
KEYS = ("gain_pos", "gain_init", "gain_med", "gain_final")


def r144_stream(mode):
    """e144.load_voynich_tokens(mode, None, None) with the line id kept (same filters, same order)."""
    toks, lines = [], []
    for row in map(json.loads, open(BASE / "data/eva_words.jsonl")):
        if row.get("line_type") != "paragraph":
            continue
        w = row.get("word", "")
        if not w or "?" in w or "*" in w:
            continue
        w = re.sub(r"[^a-z]", "", w)
        if not w:
            continue
        toks.append(e144.ATOMIC_RE.findall(w) if mode == "atomic" else list(w))
        lines.append(row["page_id"] + "|" + row["line_id"] if mode != "page" else row["page_id"])
    return toks, lines


def shuffle_groups(toks, keys, seed):
    rng = random.Random(seed)
    out = list(toks)
    groups = {}
    for i, k in enumerate(keys):
        groups.setdefault(k, []).append(i)
    for g in groups.values():
        pm = g[:]
        rng.shuffle(pm)
        for a, b in zip(g, pm):
            out[a] = toks[b]
    return out


def ev(toks, seed):
    r = c144.eval_positional_semantics(toks, min_freq=5, n_perm=50, seed=seed)
    return {k: r[k] for k in KEYS}


def job(a):
    kind, mode, seed = a[:3]
    if kind == "r144":
        toks, lines = r144_stream(mode)
        assert toks == e144.load_voynich_tokens(mode, None, None) if seed == 0 else True
        if seed:
            pages = [l.split("|")[0] for l in lines]
            toks = shuffle_groups(toks, lines if a[3] == "line" else pages, seed)
        return {"a": a, "r": ev(toks, 300)}
    if kind == "10b":
        t = h2h.vtoks()
        if seed:
            t = h2h.L.shuffle_tokens(t, "within_line", seed)
        return {"a": a, "r": ev([list(x["u"]) for x in t], 300)}
    if kind == "pc":
        sh, units, _ = h2h.plant(h2h.vtoks(), [h2h.SI[mode]], 0.10, seed)
        return {"a": a, "r": ev([list(u) for u in units], 300),
                "base": ev([list(x["u"]) for x in sh], 300)}


if __name__ == "__main__":
    e144.WT = BASE
    t0 = time.time()
    jobs = [("r144", m, 0, "none") for m in ("raw", "atomic")]
    jobs += [("r144", m, 172100 + k, lvl) for m in ("raw", "atomic") for lvl in ("line", "page") for k in range(1, 31)]
    jobs += [("10b", "units", 0, "none")] + [("10b", "units", 172200 + k, "line") for k in range(1, 31)]
    jobs += [("pc", s, 1780000 + 100 * h2h.SI[s] + k, "plant") for s in h2h.SLOTS for k in range(10)]
    with mp.Pool(14) as pool:
        rs = pool.map(job, jobs)
    out = {}
    for m in ("raw", "atomic"):
        real = next(r["r"] for r in rs if r["a"][:3] == ("r144", m, 0))
        d = {"real": real}
        for lvl in ("line", "page"):
            g = [r["r"] for r in rs if r["a"][0] == "r144" and r["a"][1] == m and r["a"][3] == lvl]
            d[lvl] = {k: {"mean": float(np.mean([x[k] for x in g])), "sd": float(np.std([x[k] for x in g], ddof=1)),
                          "kept_frac": float(np.mean([x[k] for x in g]) / real[k])} for k in KEYS}
        d["ORDER_BLIND"] = all(d["line"][k]["kept_frac"] >= 0.80 for k in ("gain_init", "gain_med", "gain_final"))
        out[f"r144_{m}"] = d
    real = next(r["r"] for r in rs if r["a"][:3] == ("10b", "units", 0))
    g = [r["r"] for r in rs if r["a"][0] == "10b" and r["a"][2]]
    out["units_10b"] = {"real": real, "line": {k: {"mean": float(np.mean([x[k] for x in g])), "sd": float(np.std([x[k] for x in g], ddof=1)),
                                                   "kept_frac": float(np.mean([x[k] for x in g]) / real[k])} for k in KEYS}}
    out["units_10b"]["ORDER_BLIND"] = all(out["units_10b"]["line"][k]["kept_frac"] >= 0.80 for k in ("gain_init", "gain_med", "gain_final"))
    out["pc"] = {}
    for s in h2h.SLOTS:
        g = [r for r in rs if r["a"][0] == "pc" and r["a"][1] == s]
        out["pc"][s] = {"planted": {k: float(np.mean([x["r"][k] for x in g])) for k in KEYS},
                        "base": {k: float(np.mean([x["base"][k] for x in g])) for k in KEYS},
                        "planted_minus_base": {k: float(np.mean([x["r"][k] - x["base"][k] for x in g])) for k in KEYS}}
    out["runtime_s"] = round(time.time() - t0)
    (OUT / "diag_172.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, json.dumps(v)[:600])
