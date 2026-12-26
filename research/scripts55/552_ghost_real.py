#!/usr/bin/env python3
"""Round 55 T3 real test: mirrored offset of the facing page (current binding), both directions, with the
detector validated in 551.  Null per host: 12 wrong-leaf decoys (round 16 seeded list); each decoy is also
scored against the other 11 to give the decoy false-positive rate.  C6 = one-sided Fisher exact test.
Output: results55/ghost_real.json
"""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from scipy.stats import fisher_exact
import press55 as P
from ghost16 import prep, pipeline as PL, pages as PG
import importlib
pc = importlib.import_module("551_ghost_pc")


def host_job(args):
    host, partner = args
    Ph = prep.prep_page(host, PL.page_table()[host])
    decoys = PL.decoys_for(host)
    parts = [pc.partner_cached(partner)] + [pc.partner_cached(l) for l in decoys]
    pk = pc.detect(Ph, parts)
    null = np.array(pk[1:])
    z = float((pk[0] - null.mean()) / (null.std(ddof=1) + 1e-9))
    dz = [float((pk[i] - np.delete(null, i - 1).mean()) / (np.delete(null, i - 1).std(ddof=1) + 1e-9))
          for i in range(1, len(pk))]
    print(host, partner, round(z, 2), flush=True)
    return {"host": host, "partner": partner, "peak": pk[0], "z": z, "decoy_z": dz, "decoys": decoys}


if __name__ == "__main__":
    fp = PG.facing_pairs()
    jobs = [(a, b) for a, b, _ in fp] + [(b, a) for a, b, _ in fp]
    with mp.Pool(4) as pool:
        res = pool.map(host_job, jobs, chunksize=1)
    z = np.array([r["z"] for r in res])
    dz = np.concatenate([r["decoy_z"] for r in res])
    k1, n1 = int((z > 3).sum()), len(z)
    k0, n0 = int((dz > 3).sum()), len(dz)
    odds, p = fisher_exact([[k1, n1 - k1], [k0, n0 - k0]], alternative="greater")
    out = {"n_openings": len(fp), "n_hosts": n1, "detected": k1, "share_detected": k1 / n1,
           "decoy_detected": k0, "decoy_n": n0, "decoy_share": k0 / n0, "fisher_p_one_sided": float(p),
           "median_z": float(np.median(z)), "detected_pairs": [[r["host"], r["partner"], r["z"]] for r in res if r["z"] > 3],
           "pairs": res}
    json.dump(out, open(P.RESULTS / "ghost_real.json", "w"), indent=1)
    print({k: v for k, v in out.items() if k not in ("pairs",)})
