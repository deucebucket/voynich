#!/usr/bin/env python3
"""Round 12, step 1: positive-control grid.

Transforms applied to seeded samples of each of the four language texts, laid on the
Voynich skeleton (34,873 written units), with the full statistic suite.
    python3 scripts12/120_grid.py singles 30          -> results12/grid_singles.json
    python3 scripts12/120_grid.py combos 10           -> results12/grid_combos.json (screen)
    python3 scripts12/120_grid.py top 30 NAME,NAME    -> results12/grid_top.json
Output format: {transform: {language: {stat: [values, one per seed]}}}.
The combination grid is screened at 10 seeds because of a 4-process cap on a shared
machine; the nearest combinations are then rerun at 30 seeds (mode top).
"""
import multiprocessing as mp
import pathlib
import random
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from spacing import common as C, stats as S, transforms as T  # noqa: E402
from spacing.criteria import N_SEEDS  # noqa: E402


def job(args):
    lang, seed, mode, names = args
    voy = C.voynich()
    voy_len = [len(t["u"]) for t in voy]
    voy_ld = S.length_distribution(voy)
    A, B, Cc = T.build(voy_len)
    words = C.sample_words(lang, seed, 2 * len(voy))
    out = {}
    reg = T.single_transforms(A, B, Cc)
    if mode != "singles":
        reg = {"none": reg["none"], **T.combo_transforms(A, B, Cc)}
    if names:
        reg = {k: v for k, v in reg.items() if k in names or k == "none"}
    for name, fn in reg.items():
        w = fn([list(x) for x in words], random.Random(f"{name}:{lang}:{seed}"))
        toks = C.lay(w, seed)
        s = S.suite(toks, perms=5, seed=seed)
        s["wl_tv_voynich"] = S.tv_distance(S.length_distribution(toks), voy_ld)
        out[name] = s
    return lang, seed, out


def main():
    mode = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else N_SEEDS
    names = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    jobs = [(lang, s, mode, names) for s in range(n) for lang in C.LANGS]
    t0 = time.time()
    res = {}
    with mp.Pool(C.N_WORKERS) as pool:
        for k, (lang, seed, out) in enumerate(pool.imap_unordered(job, jobs)):
            for name, s in out.items():
                d = res.setdefault(name, {}).setdefault(lang, {})
                for stat, v in s.items():
                    d.setdefault(stat, {})[seed] = v
            print(f"{k + 1}/{len(jobs)} {lang} seed {seed} {time.time() - t0:.0f}s", flush=True)
    for name in res:
        for lang in res[name]:
            for stat, d in res[name][lang].items():
                res[name][lang][stat] = [d[s] for s in sorted(d)]
    C.save(f"grid_{mode}.json", {"n_seeds": n, "languages": C.LANGS, "grid": res})


if __name__ == "__main__":
    main()
