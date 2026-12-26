#!/usr/bin/env python3
"""Round 83 line metrics, overfitting guard, p sweep, closure check (prereg PREREG83).

For each (target, arm, variant, mode): reported K = argmin FIT J of (c); held-out nine metrics for
(c) and the FIT-selected (b) at that K (guard: (c) J_eval9 < (b) J_eval9, else (b) is reported).
For Voynich also every K's (c) (descriptive). Per (target, arm) the FIT-selected setting = lowest
(c) FIT J over variant, mode, K. For Voynich and the PCs: p sweep at the FIT-selected partition.
For Voynich: closure instrument check (running laying, gap 0) and the plain (p = 0) candidate.
Writes results83/lines.json.
"""
import sys, json, pathlib, time, collections
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common83 as K  # noqa: E402

C, W7, M9 = K.C, K.W7, K.M9
_W = {}


def setup():
    if "cal" in _W:
        return
    cal = K.jload(K.RES / "calibration.json")
    H = C.halves(C.voynich_tokens())
    _W.update(cal=cal, H=H, SK={h: C.Skel(H[h]) for h in H}, words={}, src={})


def src(arm, h, gap=1):
    k = (arm, h, gap)
    if k not in _W["src"]:
        cal, H = _W["cal"], _W["H"]
        if arm not in _W["words"]:
            _W["words"][arm] = K.arm_words(arm, cal["voynich"]["fit"]["wl"])[0]
        ai, j = K.ARMS.index(arm), ("fit", "eval").index(h)
        _W["src"][k] = K.Source(K.lay_words(H[h], _W["words"][arm][h], gap=gap), cal["arms"][arm]["alpha"],
                                tok_seed=8301 + 10 * ai + j)
    return _W["src"][k]


def eval_setting(task):
    """task: (tag, target, arm, variant, mode, K, key, p, half, gap, nine) -> metrics and z."""
    tag, target, arm, variant, mode, Kk, key, p, h, gap, nine = task
    setup()
    cal = _W["cal"]
    t = src(arm, h, gap).squeeze(np.asarray(key), Kk, p, variant, mode)
    m = K.metrics9(t, _W["SK"][h]) if nine else C.metrics(t, _W["SK"][h])
    ms = M9 if nine else W7
    T = cal["targets"][target]["metrics"][h]
    sdw, sdm = cal["sd_w"][arm][h], cal["sd_m"][h]
    z = K.zvec(m, T, sdw, ms)
    return tag, {"metrics": m, "z": z, "z_m": K.zvec(m, T, sdm, ms), "J": K.jdist(z, ms)}


def main():
    t0 = time.time()
    rows = [json.loads(l) for l in open(K.RES / "search.jsonl")]
    G = collections.defaultdict(dict)
    for r in rows:
        G[(r["target"], r["arm"], r["variant"], r["mode"])][r["K"]] = r
    tasks = []
    rep = {}
    for g, byk in G.items():
        target, arm, variant, mode = g
        kb = min(byk, key=lambda k: byk[k]["c"]["Jfit"])
        rep[g] = kb
        for fam in ("c", "b"):
            s = byk[kb][fam]
            tasks.append(((g, kb, fam), target, arm, variant, mode, kb, s["key"], s["p"], "eval", 1, True))
        if target == "voynich":
            for k, r in byk.items():
                if k != kb:
                    s = r["c"]
                    tasks.append(((g, k, "c"), target, arm, variant, mode, k, s["key"], s["p"], "eval", 1, True))
    # FIT-selected per (target, arm)
    fitsel = {}
    for g, kb in rep.items():
        ta = (g[0], g[1])
        j = G[g][kb]["c"]["Jfit"]
        if ta not in fitsel or j < fitsel[ta][1]:
            fitsel[ta] = (g, j)
    # p sweep + closure + plain for Voynich and PCs (partition of (c); the guard is applied in 834)
    for (target, arm), (g, _) in fitsel.items():
        if target not in ("voynich", f"pc_{arm}"):
            continue
        kb = rep[g]
        for fam in ("c", "b"):
            s = G[g][kb][fam]
            for p in K.PSWEEP:
                for h in ("fit", "eval"):
                    tasks.append((("sweep", target, arm, fam, p, h), target, arm, g[2], g[3], kb, s["key"], p, h, 1, h == "eval"))
            if target == "voynich":
                tasks.append((("gap0", target, arm, fam), target, arm, g[2], g[3], kb, s["key"], s["p"], "eval", 0, True))
    print(f"{len(tasks)} evaluations", flush=True)
    res = {}
    with Pool(3) as pool:
        for i, (tag, r) in enumerate(pool.imap_unordered(eval_setting, tasks, chunksize=2)):
            res[tag] = r
            if (i + 1) % 20 == 0:
                print(f"  {i + 1}/{len(tasks)} {time.time() - t0:.0f}s", flush=True)
    out = {"groups": [], "fit_selected": {}, "sweeps": {}, "gap0": {}}
    for g, kb in rep.items():
        target, arm, variant, mode = g
        byk = G[g]
        e = {"target": target, "arm": arm, "variant": variant, "mode": mode, "K": kb,
             "Jfit_byK": {k: byk[k]["c"]["Jfit"] for k in sorted(byk)},
             "p_byK": {k: byk[k]["c"]["p"] for k in sorted(byk)},
             "c": res[(g, kb, "c")], "b": res[(g, kb, "b")]}
        for fam in ("c", "b", "a"):
            e.setdefault("search", {})[fam] = {k: byk[kb][fam][k] for k in ("key", "p", "Jfit", "fit")}
            e["search"][fam]["eval7"] = byk[kb][fam]["eval"]
        e["null_a_J7"], e["null_b_J7"] = byk[kb]["null_a_J7"], byk[kb]["null_b_J7"]
        e["guard_pass"] = e["c"]["J"] < e["b"]["J"]
        e["reported"] = "c" if e["guard_pass"] else "b"
        if target == "voynich":
            e["allK_c"] = {k: (res[(g, k, "c")] if k != kb else e["c"]) for k in sorted(byk)}
            e["allK_c_meta"] = {k: {"p": byk[k]["c"]["p"], "Jfit": byk[k]["c"]["Jfit"], "key": byk[k]["c"]["key"]}
                                for k in sorted(byk)}
        out["groups"].append(e)
    for (target, arm), (g, j) in fitsel.items():
        out["fit_selected"][f"{target}|{arm}"] = {"variant": g[2], "mode": g[3], "K": rep[g], "Jfit": j}
        if target in ("voynich", f"pc_{arm}"):
            for fam in ("c", "b"):
                out["sweeps"][f"{target}|{arm}|{fam}"] = {str(p): {h: res[("sweep", target, arm, fam, p, h)]
                                                                for h in ("fit", "eval")} for p in K.PSWEEP}
                if target == "voynich":
                    out["gap0"][f"{arm}|{fam}"] = res[("gap0", target, arm, fam)]
    out["seconds"] = time.time() - t0
    K.jdump(out, K.RES / "lines.json")
    print(f"done {out['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
