#!/usr/bin/env python3
"""Round 170 shared library: per-hand decomposition of the certified constraints.

Design locked in PREREG170_PER_HAND_CONSTRAINTS.md.  Metric functions are NOT reimplemented:
every battery metric is `lib107.battery` (the 14-constraint vote battery).  `page_groups`,
`hand_split`, `clean_bat` are verbatim copies of scripts_aa/aa1_aa.py (that file hardcodes
a worktree path for its imports, so it is copied rather than imported); `hand_split` iterates in sorted order:
the AA original iterated a set, so its splits depended on PYTHONHASHSEED and are not reproducible across processes
(found in round 170; AA's saved batteries are one realisation of that randomness).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import json
import math
import pathlib
import random
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
RES = BASE / "results170"
SETS = BASE / "data170" / "sets"
for sub in ("scripts107", "scripts51", "scripts10"):
    sys.path.insert(0, str(BASE / sub))

import lib107 as L  # noqa: E402
import common51 as K51  # noqa: E402

AA_SEED = 171100
K_SPLITS = 12                      # splits per pseudo-hand / hand used for Q (PREREG170 section 3)
HANDS = ("H1", "H2", "H3")
HAND_INDEX = {"H1": 0, "H2": 1, "H3": 2, "H45": 3}

# metric -> constraint (lib107.CONSTRAINTS); C9 (labels) is firewalled and excluded
CONSTRAINTS = {c: ms for c, ms in L.CONSTRAINTS.items() if c != "C9"}
METRIC_OF = {m: c for c, ms in CONSTRAINTS.items() for m in ms}
METRICS = [m for ms in CONSTRAINTS.values() for m in ms]
ALIAS = {"R80/82": "C11 (cpl)", "R98": "R98", "R106": "R106", "SPEC": "SPEC"}


def clean_bat(b):                                   # verbatim: scripts_aa/aa1_aa.py
    return {k: float(v) for k, v in b.items()
            if isinstance(v, (int, float)) and math.isfinite(v)}


def page_groups():                                  # verbatim: scripts_aa/aa1_aa.py
    run = L.voynich()
    by_page = collections.defaultdict(collections.Counter)
    for t in run:
        by_page[t["pg"]][t["hd"]] += 1
    majority = {p: c.most_common(1)[0][0] for p, c in by_page.items()}
    groups = {"H1": set(), "H2": set(), "H3": set(), "H45": set()}
    for p, h in majority.items():
        if h in ("1", "2", "3"):
            groups[f"H{h}"].add(p)
        elif h in ("4", "5"):
            groups["H45"].add(p)
    return run, groups


def hand_split(pages_set, seed, tol):               # copy of scripts_aa/aa1_aa.py with sorted iteration (see note)
    order, meta = L.page_meta()
    pc = collections.Counter(t["pg"] for t in L.voynich())
    bif = collections.defaultdict(list)
    for p in sorted(pages_set):
        bif[meta[p][1]].append(p)
    votes = {}
    tok = {}
    for b, ps in sorted(bif.items()):
        c = collections.Counter()
        for p in ps:
            c[(meta[p][0][0], meta[p][0][1])] += pc[p]
        votes[b] = c.most_common(1)[0][0]
        tok[b] = sum(pc[p] for p in ps)
    by = collections.defaultdict(list)
    for b in sorted(bif):
        by[votes[b]].append(b)
    total = sum(tok.values())
    cap = max(4 * tol, round(0.15 * total)) if total < 3000 else max(4 * tol, round(0.03 * total))
    rng = random.Random(seed)
    best, best_imb = None, None
    for draw in range(20000):
        side_b = {}
        for k, bs0 in sorted(by.items(), key=lambda kv: str(kv[0])):
            bs = bs0[:]
            rng.shuffle(bs)
            nf = len(bs) // 2 + (1 if (len(bs) % 2 and rng.random() < 0.5) else 0)
            for i, b in enumerate(bs):
                side_b[b] = "fit" if i < nf else "eval"
        n_fit = sum(tok[b] for b, s in side_b.items() if s == "fit")
        n_eval = sum(tok[b] for b, s in side_b.items() if s == "eval")
        imb = abs(n_fit - n_eval)
        if imb <= tol:
            return {p: side_b[b] for b, ps in bif.items() for p in ps}
        if best_imb is None or imb < best_imb:
            best, best_imb = side_b, imb
        if draw >= 2000 and best_imb <= cap:
            break
    if best is not None and best_imb <= cap:
        return {p: best[b] for b, ps in bif.items() for p in ps}
    raise RuntimeError(f"no split within cap {cap} (best {best_imb})")


def tol_of(n_tokens):
    return max(60, round(0.006 * n_tokens))


_SIDE_CACHE = {}


def real_sides(hand):
    """Page -> fit/eval side for the first K_SPLITS saved AA split seeds of a real hand."""
    if hand not in _SIDE_CACHE:
        run, groups = page_groups()
        pages = groups[hand]
        n = sum(1 for t in run if t["pg"] in pages)
        gi = HAND_INDEX[hand]
        _SIDE_CACHE[hand] = [hand_split(pages, AA_SEED + gi * 1000 + s, tol_of(n)) for s in range(K_SPLITS)]
    return _SIDE_CACHE[hand]


def battery_split(toks, sides, errors=None):
    """List of {fit, eval} clean batteries, one per side map in `sides` (lab = [] firewall)."""
    out = []
    for si, side in enumerate(sides):
        row = {}
        for half in ("fit", "eval"):
            sub = [t for t in toks if side[t["pg"]] == half]
            try:
                row[half] = clean_bat(L.battery(sub, []))
            except Exception as e:                      # recorded, never silent
                row[half] = {}
                if errors is not None:
                    errors.append(f"split{si}/{half}: {type(e).__name__}: {e}")
        out.append(row)
    return out


# ------------------------------------------------------------------ heterogeneity statistic
def hand_estimate(rows, metric):
    """theta (mean over splits of the mean of the two halves) and SE = RMS(fit-eval)/2."""
    th, df = [], []
    for r in rows:
        f, e = r["fit"].get(metric), r["eval"].get(metric)
        if f is None or e is None:
            continue
        th.append(0.5 * (f + e))
        df.append(f - e)
    if len(th) < 6:
        return None
    se = math.sqrt(float(np.mean(np.square(df)))) / 2.0
    return float(np.mean(th)), se


def cochran_q(rows_by_hand, metric):
    """Q = sum_h (theta_h - theta_w)^2 / SE_h^2 over the hands; None if undefined."""
    est = [hand_estimate(rows_by_hand[h], metric) for h in HANDS]
    if any(e is None or e[1] <= 0 for e in est):
        return None
    th = np.array([e[0] for e in est])
    w = np.array([1.0 / e[1] ** 2 for e in est])
    bar = float((w * th).sum() / w.sum())
    q = float((w * (th - bar) ** 2).sum())
    dev = ((th - bar) * np.sqrt(w)).tolist()                 # standardized deviation per hand
    return {"Q": q, "theta": th.tolist(), "se": [e[1] for e in est], "bar": bar, "dev": dev}


def q_all(rows_by_hand):
    out = {}
    for m in METRICS:
        r = cochran_q(rows_by_hand, m)
        if r is not None:
            out[m] = r
    return out


def save_json(obj, path):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f)
