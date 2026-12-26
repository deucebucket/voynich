#!/usr/bin/env python3
"""Round 55 T3 positive control: plant a faint mirrored offset of a wrong-leaf donor on a host page and
see whether the band-passed detector finds it against 12 wrong-leaf decoys (z > 3).

16 hosts x 2 donors x contrast c in {0, 2, 5, 10, 16}%.  gray' = gray x (1 - c x D), D = donor fine darkness,
flipped, placed at the page-centroid alignment plus a hidden shift (|dx|, |dy| <= 40 px) and rotation
(<= 0.15 deg), blurred sigma 1.5.  Pass (prereg): detection >= 90% at 5%, false positives <= 10% at 0.
Output: results55/ghost_pc.json
"""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import cv2
import press55 as P
from ghost16 import config as C, prep, register as R, pipeline as PL, pages as PG

LEVELS = [0.0, 0.02, 0.05, 0.10, 0.16]
N_HOSTS, N_DONORS = 16, 2
WIN = (0.03, 0.08)          # y window widened from round 16's 0.02 so a 40 px planted shift is inside it


def partner_cached(label):
    Pf = R.flip(prep.prep_page(label, PL.page_table()[label]))
    return Pf, P.partner_sig(Pf)


def detect(Ph, partners):
    a, va = P.host_sig(Ph)
    shape = Ph["mask"].shape
    out = []
    for Pf, (s, vs) in partners:
        M0 = R.mask_init(Ph, Pf)
        pk, sh, psr = P.ncc_search(a, va, s, vs, M0, shape, win=WIN)
        out.append(pk)
    return out


def trial(args):
    host, donor, rs = args
    rng = np.random.default_rng(rs)
    g = prep.load_gray(PL.page_table()[host])
    Ph0 = prep.prep_page(host, PL.page_table()[host])
    Pd = R.flip(prep.prep_page(donor, PL.page_table()[donor]))
    M0 = R.mask_init(Ph0, Pd)
    dx, dy = rng.uniform(-40, 40, 2)
    ang = rng.uniform(-0.15, 0.15)
    H, W = g.shape
    Rm = np.eye(3)
    Rm[:2] = cv2.getRotationMatrix2D((W / 2, H / 2), ang, 1.0)
    M = R.translation(dx, dy) @ Rm @ M0
    D = cv2.GaussianBlur(R.warp(Pd["d_fine"], M, g.shape), (0, 0), C.PARTNER_BLUR)
    decoys = [l for l in PL.decoys_for(host) if l != donor][:12]
    parts = [partner_cached(donor)] + [partner_cached(l) for l in decoys]
    res = []
    for c in LEVELS:
        Ph = prep.prep_from_gray(g * (1 - c * D))
        pk = detect(Ph, parts)
        null = np.array(pk[1:])
        z = float((pk[0] - null.mean()) / (null.std(ddof=1) + 1e-9))
        res.append({"c": c, "peak": pk[0], "null_mean": float(null.mean()), "null_sd": float(null.std(ddof=1)), "z": z,
                    "decoy_z": [float((pk[i] - np.delete(null, i - 1).mean()) / (np.delete(null, i - 1).std(ddof=1) + 1e-9))
                                for i in range(1, len(pk))]})
    print(host, donor, [round(r["z"], 1) for r in res], flush=True)
    return {"host": host, "donor": donor, "shift": [float(dx), float(dy)], "rot_deg": float(ang), "levels": res}


if __name__ == "__main__":
    tp = P.text_pages()
    sp = PG.simple_pages()
    rng = np.random.default_rng(P.SEED + 3)
    hosts = [tp[i] for i in rng.choice(len(tp), N_HOSTS, replace=False)]
    jobs = []
    for h in hosts:
        pool_d = [l for l in tp if abs(sp[l][1] - sp[h][1]) >= 3 and l not in PL.decoys_for(h)]
        for k, i in enumerate(rng.choice(len(pool_d), N_DONORS, replace=False)):
            jobs.append((h, pool_d[i], int(rng.integers(1 << 30))))
    with mp.Pool(4) as pool:
        res = pool.map(trial, jobs, chunksize=1)
    summ = {}
    for j, c in enumerate(LEVELS):
        zs = np.array([r["levels"][j]["z"] for r in res])
        dz = np.concatenate([r["levels"][j]["decoy_z"] for r in res])
        summ[str(c)] = {"detected": float((zs > 3).mean()), "median_z": float(np.median(zs)),
                        "decoy_false_positive": float((dz > 3).mean())}
    passed = summ["0.05"]["detected"] >= 0.90 and summ["0.0"]["detected"] <= 0.10
    out = {"levels": LEVELS, "window": WIN, "summary": summ, "pass": bool(passed), "trials": res}
    json.dump(out, open(P.RESULTS / "ghost_pc.json", "w"), indent=1)
    print(json.dumps(summ, indent=1), "PASS" if passed else "FAIL")
