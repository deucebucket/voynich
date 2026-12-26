#!/usr/bin/env python3
"""Round 86 controls (prereg scripts86/PREREG86_GAP_CLOSURE.md): prose NAT / LINE / SEG / SEGNR / LINEGR on
the Voynich layout (Bede, Herbarium 1485, Pittura), Voynich VSEG / VNEG / VSHUF; 30 seeds each.
-> results86/controls.json"""
import sys, time, pathlib, collections
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common86 as C  # noqa: E402

TEXTS = ["latin_bede", "herbarium_de", "pittura_it"]
GENS = {"NAT": ("run", False), "LINE": ("line", False), "SEG": ("seg", True),
        "SEGNR": ("seg", False), "LINEGR": ("line", True)}
VCTL = ["VSEG", "VNEG", "VSHUF"]
N_SEEDS = 30
KW = dict(n_perm=200, n_ref=5, n_swap=100, n_swap_perm=30, n_draw=500, gaussian_p=True)
_S = {}


def setup():
    voy = C.K.with_par(C.K.voynich())
    gaps, _ = C.gap_map(voy)
    _S.update(voy=voy, gaps=gaps, lay=C.layout(voy), streams={t: C.prose_stream(t) for t in TEXTS})


def slim(r):
    out = {"n_gap": r["n_gap"],
           "gap": {m: r["gap"][m]["z"] for m in C.MEASURES},
           "wl": {m: r["wl_ref"][m]["z_mean"] for m in C.MEASURES},
           "brk": {m: r["brk_ref"][m]["z_mean"] for m in C.MEASURES},
           "D_wl": {m: r["D_wl"][m]["z"] for m in C.MEASURES},
           "D_brk": {m: r["D_brk"][m]["z"] for m in C.MEASURES},
           "edge": {k: {"z": v["z"], "EI": v.get("EI"), "ratio": v.get("ratio")} for k, v in r["edge"].items()}}
    out["class"] = C.classify(r)
    return out


def job(args):
    name, text, s = args
    if not _S:
        setup()
    voy, gaps = _S["voy"], _S["gaps"]
    if name in GENS:
        mode, gr = GENS[name]
        ci = list(GENS).index(name) * 3 + TEXTS.index(text)
        seed = 8700 + 100 * ci + s
        tok = C.generate(_S["lay"], gaps, _S["streams"][text], mode, gr, seed)
        r = C.analyse(tok, gaps, seed=seed, **KW)
    elif name == "VSEG":
        seed = 10300 + s
        r = C.analyse(C.voynich_seg(voy, gaps, seed), gaps, seed=seed, **KW)
    elif name == "VNEG":
        seed = 10400 + s
        r = C.analyse(voy, gaps, seed=seed, gap_override=C.relabel_override(seed), **KW)
    elif name == "VSHUF":
        seed = 10500 + s
        tok = C.K.with_par(C.L.shuffle_tokens(voy, "within_page", seed))
        r = C.analyse(tok, gaps, seed=seed, **KW)
    return name, text, s, slim(r)


def main():
    t0 = time.time()
    jobs = [(g, t, s) for g in GENS for t in TEXTS for s in range(N_SEEDS)]
    jobs += [(v, "voynich", s) for v in VCTL for s in range(N_SEEDS)]
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    with Pool(2) as pool:
        for k, (name, text, s, r) in enumerate(pool.imap_unordered(job, jobs, chunksize=2)):
            out[name][text].append(dict(r, seed=s))
            if k % 30 == 0:
                print(k, len(jobs), name, text, r["class"]["label"], round(time.time() - t0), flush=True)
    out = {g: {t: sorted(v, key=lambda x: x["seed"]) for t, v in d.items()} for g, d in out.items()}
    C.jdump(out, C.RES / "controls.json")
    print("written", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
