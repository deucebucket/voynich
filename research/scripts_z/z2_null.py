#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Proposal Z stage 2: NC-STRUCT-NULL, the meaningless structured null.

Design locked in PREREG_Z_WAVE6A.md (2026-11-27) before this script ran.
A finite-state generator over the 3-slot skeleton (scripts154
split_natural_3slot), fitted on FIT only. It reuses FIT's page/line layout
slot for slot (each generated token inherits its slot's metadata and only
the word is new). No word bank: every word is assembled fresh from slot
distributions, a first-order core chain, and a suffix-class transition
table. Three calibration knobs only: suffix-state persistence, leaf
catalog strength, line-1 mixture weight.

Subcommands: targets (FIT target values), calibrate (grid, 1 seed each),
verify (frozen knobs, fresh seeds), gen (write one corpus for stage 3).
"""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import code_root  # noqa: E402  (portability: no hard-coded paths)
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import collections
import importlib
import json
import pathlib
import random
import sys
import time

import numpy as np

BASE = code_root()
for d in ("scripts107", "scripts144", "scripts150", "scripts154", "scripts165", "scripts163", "scripts168", "scripts119"):
    sys.path.insert(0, str(BASE / d))

import lib107 as L107  # noqa: E402
c144 = importlib.import_module("144_controls")
m150 = importlib.import_module("1501_proposal_l_markov_barcode")
m154 = importlib.import_module("1541_m4_lexicalized_barcode")

OUT = BASE / "results_z"
SEED = 170100
TOL = {"h2": 0.02, "slot_balance": 0.02, "line1_pf": 0.02, "r121_turn": 0.03}
FROZEN_PATH = OUT / "null_frozen.json"


def slot_balance(words):
    toks = [list(w) for w in words if w]
    if len(toks) < 500:
        return 0.0
    a2 = c144.eval_positional_semantics(toks, min_freq=5, n_perm=100, seed=148)
    gi, gm, gf = a2["gain_init"], a2["gain_med"], a2["gain_final"]
    if min(gi, gm, gf) > 0.005 and max(gi, gm, gf) > 0.01:
        return float(min(gi, gm, gf) / max(gi, gm, gf))
    return 0.0


def h2_of(run):
    import common76 as C76
    m = C76.metrics(C76.text_from_tokens(run), C76.Skel(run))
    return float(m["h2"])


def line1_pf(run):
    sel = [t for t in run if t.get("pi")]
    if not sel:
        return float("nan")
    return float(np.mean([1.0 if t["u"] and t["u"][0] in ("p", "f") else 0.0 for t in sel]))


def r121_of(run):
    r = m150.eval_r121_leaf_turn(run, n_perm=300, seed=150)
    return float(r["turn_whole"])


def target_values(run):
    return {"h2": h2_of(run), "slot_balance": slot_balance(["".join(t["u"]) for t in run]),
            "line1_pf": line1_pf(run), "r121_turn": r121_of(run)}


# ------------------------------------------------------------------ fitting
def fit_tables(fr):
    dec = [m154.split_natural_3slot(tuple(t["u"])) for t in fr]
    pre_c = collections.Counter(d[0] for d in dec)
    suf_c = collections.Counter(d[2] for d in dec)
    core_len = collections.Counter(min(len(d[1]), 6) for d in dec)
    core_start = collections.Counter()
    core_bi = collections.defaultdict(collections.Counter)
    core_uni = collections.Counter()
    for _, co, _ in dec:
        if co:
            core_start[co[0]] += 1
            for a, b in zip(("^",) + co, co + ("$",)):
                core_bi[a][b] += 1
            core_uni.update(co)
    top_suf = [s for s, _ in suf_c.most_common(12)]

    def suf_class(s):
        return s if s in top_suf else ("<OTHER>",)

    classes = list(dict.fromkeys([suf_class(s) for s, _ in suf_c.most_common(13)]))
    trans = collections.defaultdict(collections.Counter)
    marg = collections.Counter()
    prev = None
    cur_line = None
    for t, d in zip(fr, dec):
        if t["ln"] != cur_line:
            cur_line = t["ln"]
            prev = None
        c = suf_class(d[2])
        marg[c] += 1
        if prev is not None:
            trans[prev][c] += 1
        prev = c
    suf_in_class = collections.defaultdict(collections.Counter)
    for s, n in suf_c.items():
        suf_in_class[suf_class(s)][s] += n
    # line-1 (paragraph-initial line) tables
    l1 = [d for t, d in zip(fr, dec) if t.get("pi")]
    l1_pre = collections.Counter(d[0] for d in l1)
    l1_suf = collections.Counter(d[2] for d in l1)
    core_pool = [d[1] for d in dec if d[1]]
    return {"pre": pre_c, "suf": suf_c, "core_len": core_len, "core_start": core_start,
            "core_bi": {k: dict(v) for k, v in core_bi.items()}, "core_uni": core_uni,
            "classes": classes, "trans": {k: dict(v) for k, v in trans.items()}, "marg": marg,
            "suf_in_class": {k: dict(v) for k, v in suf_in_class.items()},
            "l1_pre": l1_pre, "l1_suf": l1_suf, "core_pool": core_pool}


def _draw(counter, rng):
    tot = sum(counter.values())
    x = rng.random() * tot
    acc = 0.0
    for k, v in counter.items():
        acc += v
        if x <= acc:
            return k
    return next(iter(counter))


def _draw_core(T, rng, from_catalog=None):
    if from_catalog:
        return list(rng.choice(from_catalog))
    L = _draw(T["core_len"], rng)
    if L == 0:
        return []
    out = [_draw(T["core_start"], rng)]
    while len(out) < L:
        nxt = T["core_bi"].get(out[-1])
        if not nxt:
            break
        b = _draw(nxt, rng)
        if b == "$":
            break
        out.append(b)
    return out


def generate(T, fr, knobs, seed):
    persist, leaf_s, l1_q = knobs["persist"], knobs["leaf_s"], knobs["l1_q"]
    rng = random.Random(seed)
    catalogs = {}
    out = []
    prev_class = None
    cur_line = None
    for t in fr:
        if t["ln"] != cur_line:
            cur_line = t["ln"]
            prev_class = None
        stem = t["pg"][:-1] if t["pg"] and t["pg"][-1] in "rv" else t["pg"]
        if stem not in catalogs:
            pool = T["core_pool"]
            catalogs[stem] = [pool[rng.randrange(len(pool))] for _ in range(40)]
        use_l1 = t.get("pi") and rng.random() < l1_q
        pre = _draw(T["l1_pre"] if use_l1 else T["pre"], rng)
        # suffix class via transition, sharpened by the persistence knob
        if prev_class is None:
            cls = _draw(T["marg"], rng)
        else:
            if rng.random() < persist:
                cls = prev_class
            else:
                cls = _draw(T["trans"].get(prev_class, T["marg"]), rng)
        if use_l1:
            suf = _draw(T["l1_suf"], rng)
        else:
            suf = _draw(T["suf_in_class"].get(cls, T["suf"]), rng)
        core = _draw_core(T, rng, catalogs[stem] if rng.random() < leaf_s else None)
        u = list(pre) + core + list(suf)
        if not u:
            u = ["o"]
        nt = dict(t)
        nt["u"] = u
        nt["w"] = "".join(u)
        out.append(nt)
        prev_class = cls
    return out


def score_against(gen_run, targets):
    vals = target_values(gen_run)
    dev = {k: abs(vals[k] - targets[k]) for k in TOL}
    worst = max(dev[k] / TOL[k] for k in TOL)
    return vals, dev, worst


# ------------------------------------------------------------------ stages
def stage_targets():
    fr, _ = L107.half("fit")
    tg = target_values(fr)
    (OUT / "null_targets.json").write_text(json.dumps(tg, indent=1))
    print("FIT targets:", json.dumps(tg, indent=3))


def stage_calibrate():
    fr, _ = L107.half("fit")
    T = fit_tables(fr)
    targets = json.loads((OUT / "null_targets.json").read_text())
    grid = []
    for persist in (0.0, 0.3, 0.6):
        for leaf_s in (0.0, 0.25, 0.5):
            for l1_q in (0.6, 1.0):
                grid.append({"persist": persist, "leaf_s": leaf_s, "l1_q": l1_q})
    results = []
    t0 = time.time()
    for i, knobs in enumerate(grid):
        gen = generate(T, fr, knobs, SEED + 200)
        vals, dev, worst = score_against(gen, targets)
        results.append({"knobs": knobs, "values": vals, "dev": dev, "worst_ratio": worst})
        print(f"[{i + 1}/{len(grid)}] {knobs} worst {worst:.2f} "
              f"h2 {vals['h2']:.3f} sb {vals['slot_balance']:.3f} "
              f"l1 {vals['line1_pf']:.3f} r121 {vals['r121_turn']:.3f} ({time.time() - t0:.0f}s)", flush=True)
    results.sort(key=lambda r: r["worst_ratio"])
    best = results[0]
    frozen = {"knobs": best["knobs"], "calibration_seed": SEED + 200,
              "calibration_values": best["values"], "targets": targets}
    FROZEN_PATH.write_text(json.dumps(frozen, indent=1))
    (OUT / "null_calibration.json").write_text(json.dumps(results, indent=1))
    print("BEST:", json.dumps(best["knobs"]), "worst ratio", round(best["worst_ratio"], 3))


def stage_verify():
    fr, _ = L107.half("fit")
    T = fit_tables(fr)
    frozen = json.loads(FROZEN_PATH.read_text())
    targets = frozen["targets"]
    rows = []
    ok_all = True
    for s in range(5):
        gen = generate(T, fr, frozen["knobs"], SEED + 300 + s)
        vals, dev, worst = score_against(gen, targets)
        ok = all(dev[k] <= TOL[k] for k in TOL)
        ok_all = ok_all and ok
        rows.append({"seed": SEED + 300 + s, "values": vals, "dev": dev, "within_tol": ok})
        print(f"seed {SEED + 300 + s}: within_tol {ok} worst {worst:.2f} {vals}", flush=True)
    out = {"knobs": frozen["knobs"], "targets": targets, "tolerances": TOL,
           "seeds": rows, "all_within_tol": ok_all}
    (OUT / "null_verification.json").write_text(json.dumps(out, indent=1))
    print("VERIFY all within tol:", ok_all)


def stage_gen():
    fr, _ = L107.half("fit")
    T = fit_tables(fr)
    frozen = json.loads(FROZEN_PATH.read_text())
    gen = generate(T, fr, frozen["knobs"], SEED + 900)
    words = ["".join(t["u"]) for t in gen]
    (OUT / "null_corpus_words.json").write_text(json.dumps(words))
    print(f"null corpus written: {len(words)} tokens")


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "targets"
    {"targets": stage_targets, "calibrate": stage_calibrate,
     "verify": stage_verify, "gen": stage_gen}[stage]()
