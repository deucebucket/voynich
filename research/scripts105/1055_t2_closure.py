#!/usr/bin/env python3
"""Round 105 T2 (Gemini #2, R86b): drawing-gap closure against run-length-matched within-line junctions.
Round 86 code (common86: records, Engine, dtest, generate, layout, prose_stream) unchanged.
-> results105/t2.json, log results105/run1055_log.txt
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import collections
import json
import random
import sys
import time
import pathlib
from multiprocessing import Pool

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE / "scripts86"))
sys.path.insert(0, str(BASE / "scripts78"))
import common86 as C  # noqa: E402

OUT = BASE / "results105"
CAP = 8
N_DRAW = 30
SEED = 20261122 + 2000
TEXTS = ["latin_bede", "herbarium_de", "pittura_it"]
_S = {}


def runs(r, gaps):
    """(a, b): words from the last interruption (gap or line start) to the junction, and from the junction
    to the next interruption (gap or line end)."""
    g = sorted(gaps.get(r["ln"], ()))
    k, n = r["k"], r["n"]
    prev = max([x for x in g if x < k], default=0)
    nxt = min([x for x in g if x > k], default=n)
    return (min(k - prev, CAP), min(nxt - k, CAP))


def match_rl(recs, gap_idx, gaps, seed):
    """One within-line junction from a gap-free line with identical (a, b) per gap junction: same page, else
    same cell, else anywhere; without replacement."""
    rng = random.Random(seed)
    by_p, by_c, by_a = (collections.defaultdict(list) for _ in range(3))
    for i, r in enumerate(recs):
        if r["type"] != "wl" or r["gapline"]:
            continue
        key = runs(r, gaps)
        by_p[(r["pg"], key)].append(i)
        by_c[(r["cell"], key)].append(i)
        by_a[key].append(i)
    for d in (by_p, by_c, by_a):
        for v in d.values():
            rng.shuffle(v)
    used, out, lvl = set(), [], collections.Counter()
    for gi in gap_idx:
        r = recs[gi]
        key = runs(r, gaps)
        pick = None
        for name, cand in (("page", by_p.get((r["pg"], key), [])), ("cell", by_c.get((r["cell"], key), [])),
                           ("any", by_a.get(key, []))):
            for c in cand:
                if c not in used:
                    pick = c
                    lvl[name] += 1
                    break
            if pick is not None:
                break
        if pick is None:
            lvl["none"] += 1
        else:
            used.add(pick)
        out.append(pick)
    return out, dict(lvl)


def analyse(tokens, gaps, seed, n_perm, n_draw, n_swap, n_swap_perm, group_of=None, cells=False):
    recs = C.records(tokens, gaps)
    gap_idx = [i for i, r in enumerate(recs) if r["type"] == "gap"]
    eng = C.Engine(recs, group_of=group_of)
    res = {"n_gap": len(gap_idx), "gap": eng.test(gap_idx, n_perm, seed, True)}
    res["runs_gap"] = collections.Counter(f"{a},{b}" for a, b in (runs(recs[i], gaps) for i in gap_idx))
    zs = {m: [] for m in C.MEASURES}
    lv0 = None
    pairs0 = None
    for d in range(n_draw):
        pk, lv = match_rl(recs, gap_idx, gaps, seed + 100 + d)
        if d == 0:
            pairs0, lv0 = list(zip(gap_idx, pk)), lv
        rw = eng.test([x for x in pk if x is not None], max(100, n_perm // 5), seed + 300 + d, True)
        for m in C.MEASURES:
            zs[m].append(rw.get(m, {}).get("z", float("nan")))
    res["rl_ref"] = {m: {"z_mean": float(np.nanmean(zs[m])), "z_median": float(np.nanmedian(zs[m])),
                         "z_sd": float(np.nanstd(zs[m])), "z_all": zs[m]} for m in C.MEASURES}
    res["match_levels"] = lv0
    res["D_rl"] = C.dtest(eng, pairs0, n_swap, n_swap_perm, seed + 500)
    if cells:
        res["cells"] = {}
        cc = collections.Counter(recs[i]["cell"] for i in gap_idx)
        for cell, n in cc.most_common():
            if n < 100:
                continue
            sub = [i for i in gap_idx if recs[i]["cell"] == cell]
            pk, _ = match_rl(recs, sub, gaps, seed + 901)
            res["cells"][cell] = {"n": n, "gap": eng.test(sub, n_perm, seed + 900, True),
                                  "rl": eng.test([x for x in pk if x is not None], n_perm, seed + 902, True),
                                  "D_rl": C.dtest(eng, list(zip(sub, pk)), n_swap, n_swap_perm, seed + 903)}
    return res


def setup():
    voy = C.K.with_par(C.K.voynich())
    gaps, st = C.gap_map(voy)
    _S.update(voy=voy, gaps=gaps, lay=C.layout(voy), streams={t: C.prose_stream(t) for t in TEXTS}, st=st)


def slim(r):
    return {"n_gap": r["n_gap"], "gap": {m: r["gap"][m]["z"] for m in C.MEASURES},
            "rl": {m: r["rl_ref"][m]["z_median"] for m in C.MEASURES},
            "D_rl": {m: {"z": r["D_rl"][m]["z"], "p": r["D_rl"][m]["p"]} for m in C.MEASURES}}


def ctl_job(args):
    name, text, s = args
    if not _S:
        setup()
    gaps = _S["gaps"]
    if name in ("NAT", "SEG"):
        mode, gr = ("run", False) if name == "NAT" else ("seg", True)
        seed = SEED + 10000 + 1000 * (name == "SEG") + 100 * TEXTS.index(text) + s
        tok = C.generate(_S["lay"], gaps, _S["streams"][text], mode, gr, seed)
    else:
        seed = SEED + 20000 + s
        tok = C.K.with_par(C.L.shuffle_tokens(_S["voy"], "within_page", seed))
    r = analyse(tok, gaps, seed, n_perm=200, n_draw=1, n_swap=100, n_swap_perm=30)
    return name, text, s, slim(r)


def main():
    t0 = time.time()
    setup()
    voy, gaps = _S["voy"], _S["gaps"]
    out = {"gap_map_stats": _S["st"]}
    out["voynich_page"] = analyse(voy, gaps, SEED, n_perm=1000, n_draw=N_DRAW, n_swap=200, n_swap_perm=40, cells=True)
    print("voynich page null done", round(time.time() - t0), flush=True)
    import lib78
    bif, _ = lib78.bifolium_map(sorted({t["pg"] for t in voy}))
    out["voynich_bifolium"] = analyse(voy, gaps, SEED + 1, n_perm=1000, n_draw=10, n_swap=200, n_swap_perm=40,
                                      group_of=bif)
    print("voynich bifolium done", round(time.time() - t0), flush=True)
    (OUT / "t2.json").write_text(json.dumps(out, indent=1, default=float))
    jobs = [(n, t, s) for n in ("NAT", "SEG") for t in TEXTS for s in range(30)] + [("VSHUF", "voynich", s) for s in range(30)]
    ctl = collections.defaultdict(list)
    with Pool(2) as pool:
        for k, (n, t, s, r) in enumerate(pool.imap_unordered(ctl_job, jobs)):
            ctl[f"{n}|{t}"].append(dict(r, seed=s))
            if (k + 1) % 10 == 0:
                print(f"controls {k + 1}/{len(jobs)} ({time.time() - t0:.0f}s)", flush=True)
                out["controls"] = ctl
                (OUT / "t2.json").write_text(json.dumps(out, indent=1, default=float))
    out["controls"] = ctl
    (OUT / "t2.json").write_text(json.dumps(out, indent=1, default=float))
    print("done", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
