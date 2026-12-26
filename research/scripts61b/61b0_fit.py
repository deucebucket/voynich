#!/usr/bin/env python3
"""Round 61b step 1 (PREREG61b): fit the generative models (M_d, M_o, M_loop; M_two_d, M_two_o, M_two_loop) to whole
glyphs, no erasure.  Groups: all f/p with ink, 400 k + 400 t (seed 61101), stemmed null-script letters, the round-61
synthetic d/o composites, new synthetic two-d / two-o p (seed 61102), and the named cases (f66r m08/m15/m16, f57v ring
3 positions 3, 8, 9).  Writes results61b/fits.json and results61b/synth_two.npz.  CPU only (16 cores, about 1 h).
Usage: python3 scripts61b/61b0_fit.py"""
import json, sys, time
import multiprocessing as mp
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61b as L

T0 = time.time()
def log(*a): print("[%6.0fs]" % (time.time() - T0), *a, flush=True)

SEED_KT, SEED_TWO, N_KT, N_TWO = 61101, 61102, 400, 100
TPL = None


def job(a):
    key, mask, seed, two = a
    try:
        r = L.fit_all(mask, seed, TPL, do_two=two)
    except Exception as e:          # recorded, not hidden
        r = dict(error=repr(e))
    return key, r


def main():
    global TPL
    meta, masks = L.load61()
    TPL = L.templates()
    T616 = L._load("t616_61b", L.BASE / "scripts61/616_two_eights.py")
    rng = np.random.default_rng(SEED_KT)
    items = []
    def add(i, group, two, **kw):
        items.append(dict(key="r61_%d" % i, idx=i, group=group, two=two, **kw))

    for i, it in enumerate(meta):
        if it["group"] == "gallows" and it["unit"] in ("f", "p") and masks[i] is not None:
            add(i, it["unit"], True, unit=it["unit"], hand=it["hand"], page=it["page"], style=it.get("style"),
                v101=it.get("v101"), eye=it.get("eye"), rid=it["id"])
    for u in ("k", "t"):
        cand = [i for i, it in enumerate(meta) if it["group"] == "gallows" and it["unit"] == u and masks[i] is not None]
        for i in sorted(rng.choice(cand, size=N_KT, replace=False).tolist()):
            it = meta[i]; add(i, u, True, unit=u, hand=it["hand"], page=it["page"], rid=it["id"])
    for i, it in enumerate(meta):
        if it["group"] == "null" and it["status"] in ("ok", "empty") and masks[i] is not None:
            add(i, "null", True, script=it["script"], ch=it["ch"])
        if it["group"] in ("synthetic_d", "synthetic_o") and masks[i] is not None:
            add(i, it["group"], False, kind=it["kind"])
        if it["group"] == "f66r_column" and masks[i] is not None:
            add(i, "named", True, name=it["id"])
        if it["group"] == "f57v_ring" and masks[i] is not None and it.get("seq_index") in (2, 7, 8):
            add(i, "named", True, name="f57v ring3 r%d pos%d (%s)" % (it["repeat"], it["seq_index"] + 1, it["code"]))

    # new synthetic two-core p (PC3, PC4)
    cores = {u: [masks[i] for i, it in enumerate(meta) if it["group"] == "core_" + u] for u in "do"}
    rng = np.random.default_rng(SEED_TWO)
    two_masks = {}
    for u in "do":
        for j in range(N_TWO):
            a, b = rng.choice(len(cores[u]), 2, replace=False)
            mk = T616.synthetic_p(cores[u][a], cores[u][b], rng)
            k = "two_%s_%d" % (u, j); two_masks[k] = mk
            items.append(dict(key=k, idx=None, group="synthetic_two_" + u, two=True))
    np.savez_compressed(L.OUT / "synth_two.npz", **two_masks)

    jobs = []
    for it in items:
        mk = masks[it["idx"]] if it["idx"] is not None else two_masks[it["key"]]
        seed = 610000 + (it["idx"] if it["idx"] is not None else 900000 + len(jobs))
        it["seed"] = seed
        jobs.append((it["key"], mk, seed, it["two"]))
    from collections import Counter
    log("items", len(items), dict(Counter(it["group"] for it in items)))
    # longest first-ish: two-core jobs first
    order = sorted(range(len(jobs)), key=lambda j: -int(jobs[j][3]))
    res = {}
    with mp.get_context("fork").Pool(15) as p:
        for n, (k, r) in enumerate(p.imap_unordered(job, [jobs[j] for j in order], chunksize=2)):
            res[k] = r
            if n % 100 == 0: log("done", n, "/", len(jobs))
    for it in items: it["fit"] = res[it["key"]]
    json.dump(dict(note="round 61b fits; cost = symmetric truncated centre-line chamfer (px at 64-px height); theta per lib61b.render_pts",
                   params=dict(HN=L.HN, PAD=L.PAD, TAU=L.TAU, N_RAND=L.N_RAND, N_LOCAL=L.N_LOCAL, MAXFEV=L.MAXFEV,
                               seed_kt=SEED_KT, seed_two=SEED_TWO, n_kt=N_KT, n_two=N_TWO),
                   items=items), open(L.OUT / "fits.json", "w"))
    log("wrote fits.json; errors:", sum("error" in it["fit"] for it in items))


if __name__ == "__main__":
    main()
