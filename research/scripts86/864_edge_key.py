#!/usr/bin/env python3
"""Round 86 deviation D1 (post hoc, see REPORT86 Deviations): edge tests rerun on every control seed with
matched words that have the same distance from both line ends (key (min(j,4), min(n-1-j,4)), edge positions
included).  Corpora are regenerated from the same seeds as 862_controls.py.  -> results86/controls_edge_key.json"""
import sys, time, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common86 as C  # noqa: E402
import importlib
c862 = importlib.import_module("862_controls")


def job(name, text, s):
    S = c862._S
    voy, gaps = S["voy"], S["gaps"]
    kw = dict(n_perm=0, n_draw=500, only_edge=True)
    if name in c862.GENS:
        mode, gr = c862.GENS[name]
        ci = list(c862.GENS).index(name) * 3 + c862.TEXTS.index(text)
        seed = 8700 + 100 * ci + s
        tok = C.generate(S["lay"], gaps, S["streams"][text], mode, gr, seed)
        r = C.analyse(tok, gaps, seed=seed, **kw)
    elif name == "VSEG":
        seed = 10300 + s
        r = C.analyse(C.voynich_seg(voy, gaps, seed), gaps, seed=seed, **kw)
    elif name == "VNEG":
        seed = 10400 + s
        r = C.analyse(voy, gaps, seed=seed, gap_override=C.relabel_override(seed), **kw)
    else:
        seed = 10500 + s
        r = C.analyse(C.K.with_par(C.L.shuffle_tokens(voy, "within_page", seed)), gaps, seed=seed, **kw)
    return {"seed": s, "edge_key": r["edge_key"], "edge": r["edge"]}


def main():
    t0 = time.time()
    c862.setup()
    out = collections.defaultdict(dict)
    for g in list(c862.GENS) + c862.VCTL:
        for t in (c862.TEXTS if g in c862.GENS else ["voynich"]):
            out[g][t] = [job(g, t, s) for s in range(c862.N_SEEDS)]
            print(g, t, round(time.time() - t0), flush=True)
    C.jdump(out, C.RES / "controls_edge_key.json")
    print("written", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
