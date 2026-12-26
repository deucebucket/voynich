#!/usr/bin/env python3
"""#68 repeated phrases.  Usage: run_68_phrases.py [n_seeds] [n_proc] -> results13/phrases68.json"""
import sys, time, multiprocessing as mp
from hybrid.common import L, CORPORA, LANGS, save, summ, N_SEEDS
from hybrid import phrases as P, controls as C, normalize as NM

LANG_OF = {"latin_bede": "latin", "latin_caesar": "latin", "italian_dante": "italian",
           "italian_prose": "italian", "voynich_running": None}
FULL = {None: P.stats_plain, "latin": P.stats_latin, "italian": P.stats_italian}
LIGHT = {None: P.stats_light, "latin": P.stats_light_latin, "italian": P.stats_light_italian}
_T = {}


def _rot(args):
    name, seed = args
    return P.stats_plain(P.rotate_lines(_T[name], seed))


def run(name, tokens, fn, pool, n_seeds, kinds=("within_page", "within_line")):
    out = {"n_tokens": len(tokens)}
    for kind in kinds:
        out[kind] = L.null_dist(fn, tokens, kind, n_seeds, seed0=6800, pool=pool)
    return out


def main():
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else N_SEEDS
    n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    t0 = time.time()
    corp = {c: L.load_corpus(c) for c in CORPORA}
    res = {"n_seeds": n_seeds, "corpora": {}, "scrambled": {}, "formula": {}, "affixes": {}, "top": {}}
    # controls built before the pool forks
    scr = {c: C.scramble_endings(corp[c], LANG_OF[c], seed=68) for c in LANGS}
    inj = {}
    for base in ("voynich_running", "latin_bede"):
        shuf = L.shuffle_tokens(corp[base], "within_page", 4242)      # a text with no phrases
        suf = NM.affix_tables(shuf)["suf2"][:5]
        for copies in (2, 3, 5, 10):
            inj[f"{base}|exact|c{copies}"] = C.inject_formulas(shuf, 3, copies, seed=68)
            inj[f"{base}|inflected|c{copies}"] = C.inject_formulas(shuf, 3, copies, seed=68, inflect=suf)
        inj[f"{base}|aligned|c5"] = C.inject_formulas(shuf, 3, 5, seed=68, aligned=True)
        inj[f"{base}|none|c0"] = shuf
    _T.update(corp)
    with mp.get_context("fork").Pool(n_proc) as pool:
        for c, t in corp.items():
            r = run(c, t, FULL[LANG_OF[c]], pool, n_seeds)
            real = P.stats_plain(t)
            rows = pool.map(_rot, [(c, 6900 + s) for s in range(n_seeds)])
            r["rotate_lines"] = {k: summ(real[k], [x[k] for x in rows]) for k in real
                                 if "|al" in k or "|any" in k or "tmpl" in k}
            res["corpora"][c] = r
            norms, aff = NM.make_norms(t, LANG_OF[c])
            res["affixes"][c] = {k: ["".join(x) if isinstance(x, tuple) else x for x in v] for k, v in aff.items()}
            res["top"][c] = {f"{nm}|n{n}": P.top_repeats(t, norms[nm], n) for nm in norms for n in (3, 4, 5)}
            print(c, round(time.time() - t0), flush=True)
        for c, t in scr.items():
            res["scrambled"][c] = run(c, t, LIGHT[LANG_OF[c]], pool, n_seeds)
            print("scrambled", c, round(time.time() - t0), flush=True)
        for c, t in inj.items():
            fn = P.stats_plain if "aligned" in c or "none" in c else P.stats_light
            res["formula"][c] = run(c, t, fn, pool, n_seeds)
            res["formula"][c]["n_injected_tokens"] = sum(1 for x in t if x.get("formula") is not None)
            print("formula", c, round(time.time() - t0), flush=True)
    save("phrases68.json", res)
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
