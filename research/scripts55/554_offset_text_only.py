#!/usr/bin/env python3
"""Round 55, exploratory (not in the prereg): for the facing pairs flagged in 552, is the offset carried by the
partner's TEXT ink or by its drawings/paint outlines?  Partner template restricted to (a) text-like regions
(round 16 lines.textish, dilated) or (b) everything else; same host, same 12 decoys (restricted the same way).
Output: results55/offset_text_only.json
"""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, cv2
import press55 as P
from ghost16 import prep, register as R, pipeline as PL, lines as Ln
import importlib
pc = importlib.import_module("551_ghost_pc")


def part(label, which):
    Pf = R.flip(prep.prep_page(label, PL.page_table()[label]))
    t = Ln.textish(Pf["ink"], Pf["mask"]).astype(np.uint8)
    t = cv2.dilate(t, np.ones((15, 15), np.uint8)).astype(bool)
    keep = t if which == "text" else ~t
    Q = dict(Pf)
    Q["d_fine"] = np.where(keep, Pf["d_fine"], 0).astype(np.float32)
    s, m = P.partner_sig(Q)
    return Pf, (s, m & keep), float(keep[Pf["mask"]].mean())


def job(a):
    host, partner = a
    Ph = prep.prep_page(host, PL.page_table()[host])
    out = {"host": host, "partner": partner}
    for which in ("text", "nontext"):
        ps = [part(l, which) for l in [partner] + PL.decoys_for(host)]
        pk = pc.detect(Ph, [(p[0], p[1]) for p in ps])
        null = np.array(pk[1:])
        out[which] = {"z": float((pk[0] - null.mean()) / (null.std(ddof=1) + 1e-9)), "area_share": ps[0][2]}
    print(out, flush=True)
    return out


if __name__ == "__main__":
    G = json.load(open(P.RESULTS / "ghost_real.json"))
    jobs = [(h, p) for h, p, z in G["detected_pairs"]]
    with mp.Pool(4) as pool:
        res = pool.map(job, jobs, chunksize=1)
    zt = np.array([r["text"]["z"] for r in res]); zn = np.array([r["nontext"]["z"] for r in res])
    out = {"n": len(res), "text_detected": int((zt > 3).sum()), "nontext_detected": int((zn > 3).sum()),
           "median_z_text": float(np.median(zt)), "median_z_nontext": float(np.median(zn)), "pairs": res}
    json.dump(out, open(P.RESULTS / "offset_text_only.json", "w"), indent=1)
    print({k: v for k, v in out.items() if k != "pairs"})
