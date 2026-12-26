#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 116 step 6: learn the ensemble weights on the dev pages only (prereg section 2) and freeze them.

Dev labels: the single-pass by-eye dev set (results116/gold/raw/dev_*.json, 16 windows on round 112's dev pages)
plus Owner's taps where present (none had been answered when this ran: see results116/taps.json).
Objective: dev boundary F1 + 0.5 x dev one-glyph share (score116).  Coordinate search, 3 sweeps, over the cut
weights (gap ink cross comp vert end ctc asc bias) and segment weights (tm wp seg rare), multiplicative grid.
Output: results116/frozen.json (weights, code hashes, dev scores), results116/tune_log.json.
Usage: 1166_tune.py [--try]
"""
import hashlib
import json
import os
import pickle
import sys

sys.path.insert(0, os.path.dirname(__file__))
import lib116 as L  # noqa: E402
import seg116 as S  # noqa: E402
import score116 as SC  # noqa: E402
seg_mod = __import__("1165_segment")

# local cache written by this script only (never untrusted input)
CACHE = L.VAR / "cache" / "dev_lines.pkl"


def dev_gold():
    wins = {w["wid"]: w for w in json.loads((L.RES / "gold" / "windows.json").read_text())["windows"]
            if w["set"] == "dev"}
    gold = {}
    for f in sorted((L.RES / "gold" / "raw").glob("dev_*.json")):
        for w in json.loads(f.read_text()):
            W = wins[w["window"]]
            gold[w["window"]] = [(W["xl"] + g[0] * L.GRID * W["p"], W["xl"] + g[1] * L.GRID * W["p"],
                                  L.fold(str(g[2]))) for g in w["glyphs"]]
    return wins, gold


def load_cache(wins):
    if CACHE.exists():
        return pickle.loads(CACHE.read_bytes())
    lines = L.load_lines()
    meta = L.page_meta()
    need = {}
    for w in wins.values():
        need.setdefault(w["page"], set()).add(w["line"])
    out = {}
    for page, lids in sorted(need.items()):
        for ln, P, T, tab, trace in seg_mod.prepare_page(page, lines[page], meta, only=lids):
            out[ln["id"].replace(".", ":")] = (ln, P, T, tab, trace)
            L.log("1166_tune", f"prepared {ln['id']}")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_bytes(pickle.dumps(out))
    return out


def evaluate(cache, wins, gold, w, variant="full"):
    counts = []
    for wid, g in sorted(gold.items()):
        W = wins[wid]
        ln, P, T, tab, trace = cache[W["line"]]
        segs = [] if P is None else seg_mod.segment_line(ln, P, T, tab, w, variant, trace)
        c = SC.window_counts([(s["x0"], s["x1"], s["type"]) for s in segs], g, W["p"])
        if c:
            counts.append(c)
    return SC.summarize(counts), counts


def objective(s):
    return s["F1"] + 0.5 * s["one"]


def main():
    wins, gold = dev_gold()
    cache = load_cache(wins)
    w = dict(S.W0)
    s0, _ = evaluate(cache, wins, gold, w)
    L.log("1166_tune", f"defaults: {s0}")
    if "--try" in sys.argv:
        return
    hist = [dict(step="defaults", w=dict(w), score=s0)]
    best = objective(s0)
    params = ["gap", "ink", "cross", "comp", "vert", "end", "ctc", "asc", "bias", "tm", "wp", "seg", "rare"]
    for sweep in range(3):
        improved = False
        for k in params:
            base = w[k]
            cands = [base * m for m in (0, 0.5, 0.75, 1.33, 2.0)] + ([base + d for d in (-0.5, 0.5)] if k == "bias" else [])
            for v in cands:
                w2 = dict(w)
                w2[k] = v
                s, _ = evaluate(cache, wins, gold, w2)
                o = objective(s)
                if o > best + 1e-4:
                    best, w = o, w2
                    improved = True
                    hist.append(dict(step=f"sweep{sweep}:{k}={v:.3f}", score=s))
                    L.log("1166_tune", f"sweep {sweep} {k}={v:.3f} F1 {s['F1']:.3f} one {s['one']:.3f} obj {o:.3f}")
        if not improved:
            break
    final, _ = evaluate(cache, wins, gold, w)
    abl = {v: evaluate(cache, wins, gold, w, v)[0] for v in ("a_only", "noctc")}
    hashes = {f: hashlib.sha256((L.BASE / "scripts116" / f).read_bytes()).hexdigest()[:16]
              for f in ("lib116.py", "seg116.py", "1165_segment.py", "score116.py")}
    L.dump(L.RES / "frozen.json", dict(note="weights learned on the dev pages only (1166_tune.py), frozen before any "
                                            "gold-window output was scored", weights=w, dev=final, dev_ablations=abl,
                                       dev_windows=len(gold), dev_glyphs=sum(len(g) for g in gold.values()),
                                       code=hashes), indent=1)
    L.dump(L.RES / "tune_log.json", hist, indent=1)
    L.log("1166_tune", f"frozen: {w}\ndev: {final}\nablations: {abl}")


if __name__ == "__main__":
    main()
