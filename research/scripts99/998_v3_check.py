#!/usr/bin/env python3
"""Round 99 robustness (deviation: font v3, round 95, was merged during the round): the primary masters group re-made
from the v3 VoynichWorkshop masters (results95/font_v3/glyphs/VoynichWorkshop, same 27 core glyphs + qo unit), same
references, null letters, strata, 144 transforms and statistics as 992/993.  Set-level tests (U, Dpre, Dlater; clean
primary + fast-hand) and the named cases that use masters (N1 qo, N2/N2b q, N5-N8 cth/ckh, N9 f_hook, N10 d).
Writes results99/v3_check.json.  Shapes only."""
import importlib.util, json, os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib99 as L
def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, Path(__file__).resolve().parent / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
_DB = None
def _init(rc, rf):
    global _DB
    _DB = {"clean": L.T.DB(rc), "fast": L.T.DB(rf)}


def _one(args):   # same as 992_measure._one (copied: forkserver workers cannot import a digit-named module)
    mask, render = args
    Mtr = L.L92.metric(); db = _DB[render]; src = L.query_src(mask, render == "fast")
    D = np.empty((L.NT, db.n), np.float32)
    for t in range(L.NT):
        q = L.Shape(L.L92.transform(src, t))
        if not q.ok: D[t] = np.inf; continue
        hu, ch, dd = db.raw(q, L.T.descriptor(q)); D[t] = Mtr.combine(hu, ch, dd)[2]
    return D.min(0), D.argmin(0).astype(np.int16)
V3 = L.BASE / "results95/font_v3/glyphs/VoynichWorkshop"


def v3_mask(n): return L.T.svg_mask(V3 / (n + ".svg"), 1000)


def main():
    rng = np.random.default_rng(L.SEED)
    names = L.CORE + ["f_hook"]
    Q = [dict(id="v3:" + n, name=L.L92.label(n), mask=v3_mask(n)) for n in names]
    q, o = v3_mask("q"), v3_mask("o")
    def cols(m):
        xs = np.nonzero(m.any(0))[0]; return m[:, xs.min():xs.max() + 1]
    qc, oc = cols(q), cols(o)
    Q.append(dict(id="v3:qo", name="qo", mask=np.hstack([qc, np.zeros((q.shape[0], max(1, int(round(0.15 * oc.shape[1])))), bool), oc])))
    R = json.load(open(L.OUT / "refs.json")); refs = R["refs"]; TK = R["targets"]
    Z = np.load(L.OUT / "dist.npz"); cells = Z["cells"]
    # rebuild the same reference masks in the same order (992 order: U + dated + null + planted; planted not needed -> masked out)
    allr = L.unicode_set() + L.dated_sets()
    for r in allr: r["mask"] = L.ref_mask(r)
    allr += L.null_letters()
    keys = [r["key"] for r in allr]
    assert keys == [r["key"] for r in refs if r["set"] != "P"], "reference order differs from 992"
    clean = [L.ref_shapes(r["mask"], False) for r in allr]; fast = [L.ref_shapes(r["mask"], True) for r in allr]
    out = {}
    with Pool(2, initializer=_init, initargs=(clean, fast)) as pool:
        for render in ("clean", "fast"):
            res = pool.map(_one, [(x["mask"], render) for x in Q], chunksize=2)
            out[render] = np.stack([r[0] for r in res]); out["arg_" + render] = np.stack([r[1] for r in res])
    setof = np.array([r["set"] for r in allr]); cells = cells[:len(allr)]
    NULL = np.flatnonzero(setof == "N"); core = [i for i, x in enumerate(Q) if x["name"] != "f_hook"]
    res = dict(note=__doc__.strip().splitlines()[0], n_core=len(core), sets={}, named=[])
    for render in ("clean", "fast"):
        for s in ("U", "Dpre", "Dlater"):
            r = L.T.perm_test(out[render][core], np.flatnonzero(setof == s), NULL, cells, 2000, rng, True)
            res["sets"]["%s|%s" % (s, render)] = {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()}
    qid = {x["name"]: i for i, x in enumerate(Q)}; kidx = {k: i for i, k in enumerate(keys)}
    CASES = [("N1", "tin_ore", "qo"), ("N2", "tin", "q"), ("N2b", "jupiter_sign", "q"), ("N5", "sublimate", "cth"), ("N6", "sublimate", "ckh"),
             ("N7", "precipitate", "cth"), ("N8", "precipitate", "ckh"), ("N9", "dissolve", "f_hook"), ("N10", "retort", "d")]
    for cid, t, qn in CASES:
        for s in ("U", "Dpre", "Dlater"):
            tc = [kidx[k] for k in TK.get(t, {}).get(s, []) if k in kidx]
            if not tc: continue
            for render in ("clean", "fast"):
                D = out[render]; i = qid[qn]; d = float(D[i, tc].min())
                pools = [NULL[cells[NULL] == cells[c]] if (cells[NULL] == cells[c]).sum() >= 5 else NULL for c in tc]
                nd = np.array([D[i, [rng.choice(p) for p in pools]].min() for _ in range(2000)])
                res["named"].append(dict(case=cid, target=t, set=s, query=qn, render=render, d=round(d, 4), null_mean=round(float(nd.mean()), 4),
                                         ratio=round(d / float(nd.mean()), 3), p=float((1 + (nd <= d).sum()) / 2001),
                                         rank_in_set=int((D[i, setof == s] < d).sum()) + 1))
    json.dump(res, open(L.OUT / "v3_check.json", "w"), indent=1)
    for k, v in res["sets"].items(): print(k, v["ratio"], v["p"])
    for r in res["named"]: print(r)


if __name__ == "__main__":
    main()
