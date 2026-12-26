#!/usr/bin/env python3
"""Round 92 step 2 (PREREG92 section 7): crop-level check.  Dc(A, t, B) = median over 20 x 20 real-crop pairs of
D(t(a_i), b_j); same twin rule on the crop-median tensor; twin index TI.  Writes results92/crops.json.  2 processes."""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib92 as L

T0 = time.time()
def log(*a): print("[%5.0fs]" % (time.time() - T0), *a, flush=True)


def src_of(m, fast):
    s = L.prep(m)
    return L.fast_src(s) if fast else s


def rows_job(args):
    masks, fast, up = args
    return L.cross([L.shapes_all_transforms(src_of(m, fast)) for m in masks], up)


def main():
    L.metric()
    z = np.load(L.OUT / "crops.npz"); names = list(z.files)
    items = [(g, i) for g in names for i in range(len(z[g]))]
    res = dict(meta=dict(note="PREREG92 sec. 7; crop-median distances over real crops (results92/crops.npz)", glyphs={g: int(len(z[g])) for g in names}))
    for fast in (False, True):
        tag = "fast_hand" if fast else "clean"
        masks = [z[g][i] for g, i in items]
        up = [L.Shape(L.transform(src_of(m, fast), 0)) for m in masks]
        with Pool(2) as p:
            parts = p.map(rows_job, [(masks[k:k + 20], fast, up) for k in range(0, len(masks), 20)])
        X = np.concatenate(parts)                         # (nc, NT, nc)
        log(tag, "crop tensor", X.shape)
        gi = {g: [k for k, (h, _) in enumerate(items) if h == g] for g in names}
        n = len(names); Dc = np.empty((n, L.NT, n), np.float32)
        for a, ga in enumerate(names):
            ia = gi[ga]
            for b, gb in enumerate(names):
                ib = gi[gb]
                sub = X[np.ix_(ia, range(L.NT), ib)]       # (na, NT, nb)
                if a == b:
                    msk = ~np.eye(len(ia), dtype=bool)
                    Dc[a, :, b] = np.median(np.transpose(sub, (1, 0, 2))[:, msk], axis=1)
                else:
                    Dc[a, :, b] = np.median(sub.reshape(len(ia), L.NT, len(ib)).transpose(1, 0, 2).reshape(L.NT, -1), axis=1)
        rows, tw, info = L.twins(Dc, names, L.FAMILIES)
        within = {g: float(Dc[i, 0, i]) for i, g in enumerate(names)}
        for r in rows:
            r["TI"] = r["D_best"] / (0.5 * (within[r["a"]] + within[r["b"]]))
            r["TI_identity"] = r["D_identity"] / (0.5 * (within[r["a"]] + within[r["b"]]))
        rat = np.array([r["ratio"] for r in rows])
        res[tag] = dict(n_glyphs=n, abs_thr=info["q_abs"], within=within, search_inflation_median_ratio=float(np.median(rat)),
                        twins=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} | dict(words=L.describe_transform(r["mirror"], r["angle"])) for r in tw],
                        all_pairs=rows)
        log(tag, "crop-level twins", [(r["a"], r["b"], r["transform"]) for r in tw])
        np.save(L.OUT / ("crop_median_tensor_%s.npy" % tag), Dc)
    (L.OUT / "crops.json").write_text(json.dumps(res, indent=1, default=float))
    log("done")


if __name__ == "__main__":
    main()
