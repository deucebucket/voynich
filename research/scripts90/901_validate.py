#!/usr/bin/env python3
"""Round 90 validation on synthetic rings (prereg 'Validation'): V1 recovery, V2 stability, V3 locked
accuracy, language/generator controls, rotation invariance, opener positive/negative controls.

    python3 scripts90/901_validate.py [--part all|v|ctrl|rot|plant] [--procs 2]
-> results90/validation_<part>.json (merged by 903)."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import argparse, importlib.util, json, sys, time
from multiprocessing import Pool
import numpy as np
import lib90 as V
import common90 as C

ap = argparse.ArgumentParser()
ap.add_argument("--part", default="all")
ap.add_argument("--procs", type=int, default=2)
ap.add_argument("--n", type=int, default=0, help="debug: limit cases per set")
args = ap.parse_args()

PRM = V.load_params()
RINGS = C.eligible(C.ring_lines())
LINES = [r["u"] for r in RINGS]


def control_texts():
    """word unit lists per control, cut to the real ring lengths (same skeleton)."""
    spec = importlib.util.spec_from_file_location("nulls23", V.BASE / "scripts23/sf23/nulls.py")
    N23 = importlib.util.module_from_spec(spec); spec.loader.exec_module(N23)
    out = {}
    bede = [list(t["w"]) for t in V.L.load_corpus("latin_bede")]
    dante = [list(t["w"]) for t in V.L.load_corpus("italian_dante")]
    enc = [list(t["u"]) for t in V.L.substitution_encrypt(V.L.load_corpus("latin_bede"), seed=1)[0]]
    flat = [dict(u=u, w="".join(u)) for r in RINGS for u in r["u"]]
    timm = [g["u"] for g in N23.timm_tokens(flat, 90690)]
    out["latin_bede"] = (bede, True); out["italian_dante"] = (dante, True); out["enc_bede"] = (enc, True)
    out["timm"] = (timm, False)
    return out


CTRL = None


def case_words(kind, seed):
    """(units list in transcription order, letters flag, true rot) for a synthetic case."""
    rng = np.random.default_rng(seed + 7)
    r = RINGS[rng.integers(len(RINGS))]
    n = len(r["u"])
    if kind == "voy" or kind == "plant":
        wu, letters = r["u"], False
    elif kind == "shuffled_voynich":
        pool = [u for q in RINGS if q["pg"] == r["pg"] for u in q["u"]]
        idx = rng.permutation(len(pool))[:n]
        wu, letters = [pool[i] for i in idx], False
    else:
        text, letters = CTRL[kind]
        a = int(rng.integers(0, len(text) - n))
        wu = text[a:a + n]
    rot = int(rng.integers(n))
    if kind == "plant":
        ok = [i for i, u in enumerate(wu) if V.G.f_otok(u)]
        if ok and rng.random() < 0.57:
            rot = int(rng.choice(ok))
        elif ok:
            rest = [i for i in range(n) if i not in ok]
            rot = int(rng.choice(rest)) if rest else rot
    return wu, letters, rot


def one(job):
    kind, seed, rot_k = job
    wu, letters, rot = case_words(kind, seed)
    n = len(wu)
    t0 = time.time()
    im, tr, (cx, cy, th0, r0) = V.synth_case(wu, rot, seed, letters=letters)
    w = [V.word_weight(u, letters) for u in wu]
    tl = [V.word_tall(u, letters) for u in wu]
    if rot_k is not None:  # rotation invariance: give the aligner the list rotated by k
        k = rot_k % n
        a = V.run_ring(im, cx, cy, th0, r0, w, PRM, tall=tl)
        b = V.run_ring(im, cx, cy, th0, r0, w[k:] + w[:k], PRM, tall=tl[k:] + tl[:k])
        return dict(kind=kind, seed=seed, n=n, k=k, s0=a["start"], s1=(b["start"] + k) % n)
    res = C.full_ring(im, cx, cy, th0, r0, w, PRM, seed=seed + 1, tall=tl)
    start = res["start"]
    return dict(kind=kind, seed=seed, n=n, rot=rot, start=start, d=V.cyc_dist(start, rot, n),
                d_gap=V.cyc_dist(res["start_gap"], rot, n), d_crowd=V.cyc_dist(res["start_crowd"], rot, n),
                d_disc=V.cyc_dist(res["start_disc"], rot, n),
                d_mark=(V.cyc_dist(res["start_mark"], rot, n) if res["start_mark"] is not None else None),
                stable=res["stable"], valid=res.get("valid"), locked=res["locked"], n_agree=res["n_agree"],
                start_otok=bool(V.G.f_otok(wu[start])), true_otok=bool(V.G.f_otok(wu[rot])),
                p_otok=float(np.mean([V.G.f_otok(u) for u in wu])),
                start_o=bool(V.G.f_o(wu[start])), p_o=float(np.mean([V.G.f_o(u) for u in wu])),
                truth={k: v for k, v in tr.items() if k != "word_th"},
                calib=dict(empty_share=res["empty_share"], drawing_runs=res["drawing_runs"],
                           gap_q=[float(x) for x in np.percentile(np.array(res["gap_runs"]) * res["bin_px"], [25, 50, 75, 90])]
                           if res["gap_runs"] else None, bin_px=res["bin_px"], R=res["R"]),
                secs=time.time() - t0)


def main():
    global CTRL
    CTRL = control_texts()
    jobs = {}
    lim = (lambda xs: xs[:args.n]) if args.n else (lambda xs: xs)
    if args.part in ("all", "v"):
        jobs["v"] = lim([("voy", s, None) for s in range(90100, 90250)])
    if args.part in ("all", "ctrl"):
        js = []
        for k, kind in enumerate(["latin_bede", "italian_dante", "enc_bede", "timm", "shuffled_voynich"]):
            js += [(kind, s, None) for s in range(90300 + 40 * k, 90340 + 40 * k)]
        jobs["ctrl"] = lim(js)
    if args.part in ("all", "rot"):
        rng = np.random.default_rng(90950)
        jobs["rot"] = lim([("voy", s, int(rng.integers(1, 1000))) for s in range(90100, 90140)])
    if args.part in ("all", "plant"):
        jobs["plant"] = lim([("plant", s, None) for s in range(90500, 90650)])
    with Pool(args.procs, initializer=_init) as p:
        for part, js in jobs.items():
            t = time.time()
            res = p.map(one, js, chunksize=1)
            json.dump(dict(params=PRM, part=part, cases=res), open(V.RES / f"validation_{part}.json", "w"), indent=1, default=float)
            print(part, len(res), "%.0fs" % (time.time() - t), flush=True)


def _init():
    global CTRL
    if CTRL is None:
        CTRL = control_texts()


if __name__ == "__main__":
    main()
