#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Proposal Z stage 2, null v3 (see PREREG_Z_WAVE6A.md amendments 2026-11-27).

NC-STRUCT-NULL v3: v2 plus a self-copy mechanism (amendment 2) over the 3-slot
skeleton, fitted on FIT only, poured onto FIT's page/line layout.

- Word assembly: one Markov chain over units, state = (slot phase,
  previous unit), phases PRE -> CORE -> SUF -> END, fitted from the FIT
  split_natural_3slot decompositions. Every junction (inside slots and
  across slot boundaries) is fitted. No word bank.
- Context: the initial distribution is conditioned on the previous
  word's suffix class; a core-class (first core unit) transition runs
  along each line and the drawn class is forced as the word's first
  core unit. This is what gives slot parts distributional coherence
  (the R148 slot_balance statistic) without a lexicon.
- Line-1: paragraph-initial lines draw their start from a separate
  fitted distribution with mixture weight l1_q.
- Leaf coupling: on a verso page, the word at index i copies the recto
  page's word at index i with probability leaf_s.
Knobs: persist (core-class identity mixture), leaf_s, l1_q.

Subcommands: calibrate / verify / gen. Targets and tolerances are read
from results_z/null_targets.json (computed by z2_null.py stage targets).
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
FROZEN_PATH = OUT / "null_frozen_v3.json"
END = "<END>"
MAXLEN = 14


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


def score_against(gen_run, targets):
    vals = target_values(gen_run)
    dev = {k: abs(vals[k] - targets[k]) for k in TOL}
    worst = max(dev[k] / TOL[k] for k in TOL)
    return vals, dev, worst


# ------------------------------------------------------------------ fitting
def labeled(u):
    pre, core, suf = m154.split_natural_3slot(tuple(u))
    return ([(x, 0) for x in pre] + [(x, 1) for x in core] + [(x, 2) for x in suf],
            pre, core, suf)


def fit_tables(fr):
    top_suf = [s for s, _ in collections.Counter(
        m154.split_natural_3slot(tuple(t["u"]))[2] for t in fr).most_common(8)]

    def suf_class(suf):
        return suf if suf in top_suf else ("<OTHER>",)

    start = collections.defaultdict(collections.Counter)     # ctx -> (unit, phase)
    start_l1 = collections.Counter()
    trans = collections.defaultdict(collections.Counter)     # (phase, unit) -> (unit, phase|END)
    trans_phase = collections.defaultdict(collections.Counter)
    cc_trans = collections.defaultdict(collections.Counter)  # prev core class -> core class
    cc_marg = collections.Counter()
    prev_suf_cls, prev_cc, cur_line = None, None, None
    for t in fr:
        lab, pre, core, suf = labeled(t["u"])
        if t["ln"] != cur_line:
            cur_line = t["ln"]
            prev_suf_cls, prev_cc = None, None
        if not lab:
            continue
        ctx = "LINESTART" if prev_suf_cls is None else prev_suf_cls
        start[ctx][lab[0]] += 1
        if t.get("pi"):
            start_l1[lab[0]] += 1
        for (u0, p0), (u1, p1) in zip(lab, lab[1:]):
            trans[(p0, u0)][(u1, p1)] += 1
            trans_phase[p0][(u1, p1)] += 1
        trans[(lab[-1][1], lab[-1][0])][END] += 1
        trans_phase[lab[-1][1]][END] += 1
        cc = core[0] if core else "<NONE>"
        cc_marg[cc] += 1
        if prev_cc is not None:
            cc_trans[prev_cc][cc] += 1
        prev_cc = cc
        prev_suf_cls = suf_class(suf)
    return {"start": {k: dict(v) for k, v in start.items()}, "start_l1": dict(start_l1),
            "trans": {k: dict(v) for k, v in trans.items()},
            "trans_phase": {k: dict(v) for k, v in trans_phase.items()},
            "cc_trans": {k: dict(v) for k, v in cc_trans.items()}, "cc_marg": dict(cc_marg),
            "suf_class": suf_class}


def _draw(counter, rng):
    tot = sum(counter.values())
    x = rng.random() * tot
    acc = 0.0
    last = None
    for k, v in counter.items():
        acc += v
        last = k
        if x <= acc:
            return k
    return last


def _gen_word(T, rng, ctx, cc_star, use_l1):
    """Run the phase chain. Returns (units, phases). cc_star forces the
    first CORE unit when a CORE phase is entered."""
    if use_l1 and T["start_l1"]:
        first = _draw(T["start_l1"], rng)
    else:
        first = _draw(T["start"].get(ctx, T["start"]["LINESTART"]), rng)
    units, phases = [first[0]], [first[1]]
    if phases[0] == 1 and cc_star not in (None, "<NONE>"):
        units[0] = cc_star
    entered_core = phases[0] == 1
    while len(units) < MAXLEN:
        p, u = phases[-1], units[-1]
        nxt = T["trans"].get((p, u)) or T["trans_phase"][p]
        step = _draw(nxt, rng)
        if step == END:
            break
        u1, p1 = step
        if p1 == 1 and not entered_core:
            entered_core = True
            if cc_star not in (None, "<NONE>"):
                u1 = cc_star
            elif cc_star == "<NONE>":
                # drawn class says no core: skip CORE by jumping to SUF table
                alt = {k: v for k, v in nxt.items() if k != END and k[1] == 2}
                if alt:
                    u1, p1 = _draw(alt, rng)
        units.append(u1)
        phases.append(p1)
    return units, phases


def generate(T, fr, knobs, seed):
    persist, leaf_s, l1_q = knobs["persist"], knobs["leaf_s"], knobs["l1_q"]
    rng = random.Random(seed)
    out = []
    page_words = {}          # pg -> list of unit-lists, for leaf copying
    prev_suf_cls, prev_cc, cur_line = None, None, None
    word_idx_in_page = collections.Counter()
    line_start = True
    for t in fr:
        pg = t["pg"]
        if t["ln"] != cur_line:
            cur_line = t["ln"]
            prev_suf_cls, prev_cc = None, None
            line_start = True
        idx = word_idx_in_page[pg]
        word_idx_in_page[pg] += 1
        units = None
        # self-copy: repeat an own word from this page (never at a line start)
        hist = page_words.get(pg)
        if units is None and not line_start and hist and rng.random() < knobs["copy_p"]:
            units = list(hist[rng.randrange(max(0, len(hist) - 20), len(hist))])
        line_start = False
        # leaf coupling: verso copies recto at same index
        if pg.endswith("v") and leaf_s > 0:
            recto = pg[:-1] + "r"
            src = page_words.get(recto)
            if src is not None and idx < len(src) and rng.random() < leaf_s:
                units = list(src[idx])
        if units is None:
            ctx = "LINESTART" if prev_suf_cls is None else prev_suf_cls
            if prev_cc is None:
                cc_star = _draw(T["cc_marg"], rng)
            elif rng.random() < persist:
                cc_star = prev_cc
            else:
                cc_star = _draw(T["cc_trans"].get(prev_cc, T["cc_marg"]), rng)
            use_l1 = bool(t.get("pi")) and rng.random() < l1_q
            units, phases = _gen_word(T, rng, ctx, cc_star, use_l1)
            # state updates from the generated word itself
            core_units = [u for u, p in zip(units, phases) if p == 1]
            suf_units = tuple(u for u, p in zip(units, phases) if p == 2)
            prev_cc = core_units[0] if core_units else "<NONE>"
            prev_suf_cls = T["suf_class"](suf_units)
        else:
            # copied word: state from its decomposition
            _, core, suf = m154.split_natural_3slot(tuple(units))
            prev_cc = core[0] if core else "<NONE>"
            prev_suf_cls = T["suf_class"](suf)
        page_words.setdefault(pg, []).append(units)
        nt = dict(t)
        nt["u"] = units
        nt["w"] = "".join(units)
        out.append(nt)
    return out


# ------------------------------------------------------------------ stages
def _targets():
    return json.loads((OUT / "null_targets.json").read_text())


def stage_calibrate():
    fr, _ = L107.half("fit")
    T = fit_tables(fr)
    targets = _targets()
    grid = [{"persist": p, "leaf_s": l, "l1_q": q, "copy_p": c}
            for p in (0.3, 0.6) for l in (0.0, 0.2) for q in (0.85, 1.0)
            for c in (0.05, 0.12, 0.20)]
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
    FROZEN_PATH.write_text(json.dumps(
        {"knobs": best["knobs"], "calibration_seed": SEED + 200,
         "calibration_values": best["values"], "targets": targets}, indent=1))
    (OUT / "null_calibration_v3.json").write_text(json.dumps(results, indent=1))
    print("BEST:", json.dumps(best["knobs"]), "worst ratio", round(best["worst_ratio"], 3))


def stage_verify():
    fr, _ = L107.half("fit")
    T = fit_tables(fr)
    frozen = json.loads(FROZEN_PATH.read_text())
    targets = frozen["targets"]
    rows, ok_all = [], True
    for s in range(5):
        gen = generate(T, fr, frozen["knobs"], SEED + 300 + s)
        vals, dev, worst = score_against(gen, targets)
        ok = all(dev[k] <= TOL[k] for k in TOL)
        ok_all = ok_all and ok
        rows.append({"seed": SEED + 300 + s, "values": vals, "dev": dev, "within_tol": ok})
        print(f"seed {SEED + 300 + s}: within_tol {ok} worst {worst:.2f} {vals}", flush=True)
    (OUT / "null_verification_v3.json").write_text(json.dumps(
        {"knobs": frozen["knobs"], "targets": targets, "tolerances": TOL,
         "seeds": rows, "all_within_tol": ok_all}, indent=1))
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
    stage = sys.argv[1] if len(sys.argv) > 1 else "calibrate"
    {"calibrate": stage_calibrate, "verify": stage_verify, "gen": stage_gen}[stage]()
