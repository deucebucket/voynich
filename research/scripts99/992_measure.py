#!/usr/bin/env python3
"""Round 99 measurement (PREREG99): distances from every query shape (all 144 mirror x 5-degree transforms, applied to
the query) to every upright reference: Unicode alchemical set U, dated sets, null-script letters, and the PC2 planted
copies.  Clean and fast-hand renderings.  Writes results99/dist.npz, results99/queries.json, results99/refs.json.
CPU only, 2 worker processes.  Shapes only; no meaning is assigned to any glyph."""
import json, os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib99 as L

T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)

U_TARGETS = {"tin_ore": ["u1F729"], "tin": ["u2643"], "distill": ["u1F760"], "sublimate": ["u1F75E"], "precipitate": ["u1F75F"],
             "dissolve": ["u1F761", "u1F762"], "retort": ["u1F76D"], "gum": ["u1F749"], "jupiter_sign": []}
D_ALIASES = {"tin_ore": {"tin_ore", "tin ore"}, "tin": {"tin", "jupiter", "tin/jupiter", "jupiter/tin"},
             "distill": {"distill", "distillation", "distil"}, "sublimate": {"sublimate", "sublimation"},
             "precipitate": {"precipitate", "precipitation"}, "dissolve": {"dissolve", "dissolution", "solution", "solve"},
             "retort": {"retort"}, "gum": {"gum"}}


def target_keys(refs):
    """named-case target -> set -> list of ref keys"""
    out = {t: {"U": ["U:" + c for c in cps]} for t, cps in U_TARGETS.items()}
    for r in refs:
        if r["set"] not in ("Dpre", "Dlater", "Dpartly"): continue
        s = str(r.get("sign") or "").strip().lower()
        if "jupiter" in str(r.get("id", "")): out["jupiter_sign"].setdefault(r["set"], []).append(r["key"])   # Zeus sign, glossed electrum
        for t, al in D_ALIASES.items():
            if s in al: out[t].setdefault(r["set"], []).append(r["key"])
    return out


# ------------------------------------------------------------------ worker
_DB = None
def _init(ref_shapes_clean, ref_shapes_fast):
    global _DB
    _DB = {"clean": L.T.DB(ref_shapes_clean), "fast": L.T.DB(ref_shapes_fast)}


def _one(args):
    mask, render = args
    M = L.L92.metric(); db = _DB[render]
    src = L.query_src(mask, render == "fast")
    D = np.empty((L.NT, db.n), np.float32)
    for t in range(L.NT):
        q = L.Shape(L.L92.transform(src, t))
        if not q.ok: D[t] = np.inf; continue
        hu, ch, dd = db.raw(q, L.T.descriptor(q)); D[t] = M.combine(hu, ch, dd)[2]
    free = D.min(0); arg = D.argmin(0).astype(np.int16); up = D[L.UPRIGHT].min(0); ident = D[0]
    return free, arg, up, ident


def main():
    rng = np.random.default_rng(L.SEED)
    # ---- references
    refs = L.unicode_set() + L.dated_sets()
    for r in refs: r["mask"] = L.ref_mask(r)
    nulls = L.null_letters(); log("refs U+dated", len(refs), "null", len(nulls))
    core, ext = L.masters()
    # PC2: 10 warped + randomly rotated primary masters planted as extra references
    planted = []
    for i in rng.choice(len(core), size=10, replace=False):
        m, ang, mir = L.warp_rotate(core[i]["mask"], rng, pen=True)
        planted.append(dict(key="P:%s" % core[i]["name"], set="P", sign=core[i]["name"], name="planted %s (rot %d, mirror %d)" % (core[i]["name"], ang, mir), mask=m))
    allrefs = refs + nulls + planted
    clean = [L.ref_shapes(r["mask"], False) for r in allrefs]
    fast = [L.ref_shapes(r["mask"], True) for r in allrefs]
    ok = [c.ok and f.ok for c, f in zip(clean, fast)]
    bad = [r["key"] for r, k in zip(allrefs, ok) if not k]
    allrefs = [r for r, k in zip(allrefs, ok) if k]; clean = [c for c, k in zip(clean, ok) if k]; fast = [f for f, k in zip(fast, ok) if k]
    log("refs total", len(allrefs), "dropped (no ink after normalising)", bad)
    # strata from the upright clean descriptor; edges = null-pool skeleton-length quintiles (round 45)
    desc = np.array([L.T.descriptor(s) for s in clean])
    isnull = np.array([r["set"] == "N" for r in allrefs])
    edges = np.quantile(desc[isnull, 4], [.2, .4, .6, .8])
    cells = np.array([int(np.digitize(d[4], edges)) * 4 + (1 if d[1] > 0 else 0) * 2 + (1 if d[3] > 0 else 0) for d in desc])

    # ---- queries
    Q = []
    Q += core + ext + L.ring_signs() + L.f1r_red() + L.split_openers() + L.latin_lower()
    tk = target_keys(allrefs)
    keyidx = {r["key"]: i for i, r in enumerate(allrefs)}
    # PC1: derived scripts (28 signs from a set, warped, rotated, mirrored, fast-hand pen)
    for sname in ("U", "Dpre", "Dlater"):
        mem = [i for i, r in enumerate(allrefs) if r["set"] == sname]
        if len(mem) < 10: log("PC1 skip", sname, len(mem)); continue
        for i in rng.choice(mem, size=min(28, len(mem)), replace=False):
            m, ang, mir = L.warp_rotate(allrefs[i]["mask"], rng, pen=True)
            Q.append(dict(id="pc1:%s:%s" % (sname, allrefs[i]["key"]), name="derived " + str(allrefs[i]["sign"]), group="pc1_" + sname,
                          source_key=allrefs[i]["key"], angle=ang, mirror=mir, mask=m))
    # PC3: every named target form, warped + rotated + fast-hand
    for t, bys in tk.items():
        for sname, keys in bys.items():
            for k in keys:
                if k not in keyidx: continue
                m, ang, mir = L.warp_rotate(allrefs[keyidx[k]]["mask"], rng, pen=True)
                Q.append(dict(id="pc3:%s:%s" % (t, k), name="derived %s %s" % (t, k), group="pc3", target=t, set=sname, source_key=k, angle=ang, mirror=mir, mask=m))
    log("queries", len(Q), {g: sum(q["group"] == g for q in Q) for g in sorted({q["group"] for q in Q})})

    out = {}
    with Pool(2, initializer=_init, initargs=(clean, fast)) as pool:
        for render in ("clean", "fast"):
            res = pool.map(_one, [(q["mask"], render) for q in Q], chunksize=4)
            out["free_" + render] = np.stack([r[0] for r in res]); out["arg_" + render] = np.stack([r[1] for r in res])
            out["up_" + render] = np.stack([r[2] for r in res]); out["id_" + render] = np.stack([r[3] for r in res])
            log("done", render)
    np.savez_compressed(L.OUT / "dist.npz", cells=cells, desc=desc, edges=edges, **out)
    json.dump([{k: v for k, v in q.items() if k != "mask"} for q in Q], open(L.OUT / "queries.json", "w"), indent=0)
    json.dump(dict(refs=[{k: v for k, v in r.items() if k != "mask"} for r in allrefs], dropped=bad, targets=tk), open(L.OUT / "refs.json", "w"), indent=0)
    # masks for the figure
    np.savez_compressed(L.OUT / "masks.npz", **{"q%d" % i: L.Shape(q["mask"]).mask for i, q in enumerate(Q) if L.Shape(q["mask"]).ok},
                        **{"r%d" % i: s.mask for i, s in enumerate(clean)})
    log("saved")


if __name__ == "__main__":
    main()
