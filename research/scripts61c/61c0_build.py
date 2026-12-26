#!/usr/bin/env python3
"""Round 61c step 0 (PREREG61c): page split (calibration / held-out, by hand), real d and o crop pools per split,
the real-crop templates d_real and o_real (calibration pages only, round-30 canon routine), and the synthetic
composites (d, o, generic two-lobe; calibration, held-out and pilot sets).  Writes results61c/split.json,
templates.npz, templates.json, composites.npz, composites_meta.json and templates.png.  CPU only (4 processes).
Usage: python3 scripts61c/61c0_build.py"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61c as L

T0 = time.time()
def log(*a): print("[%6.0fs]" % (time.time() - T0), *a, flush=True)


def main():
    split = L.split = L.page_split()
    from collections import Counter
    log("pages", len(split), Counter(split.values()))
    C610 = L._load("c610_61c", L.BASE / "scripts61/610_crops.py")
    pools, n_avail = {}, {}
    with Pool(4) as p:
        for u in ("d", "o"):
            pools[(u, "cal")], n_avail[(u, "cal")] = L.core_pool(u, split, "cal", L.N_TPL_CAND + L.N_COMP + L.N_PILOT, p)
            pools[(u, "held")], n_avail[(u, "held")] = L.core_pool(u, split, "held", L.N_COMP, p)
            log("pool", u, {k[1]: len(v) for k, v in pools.items() if k[0] == u}, "records", {k[1]: v for k, v in n_avail.items() if k[0] == u})
    # templates: calibration crops [0:N_TPL_CAND] only
    masters, tinfo = {}, {}
    for u in ("d", "o"):
        m, info = L.build_real_template(pools[(u, "cal")][:L.N_TPL_CAND])
        masters[u + "_real"] = m; tinfo[u + "_real"] = info
        log("template", u, {k: info[k] for k in ("n_candidates", "n_used", "master_iou_mean", "ecc_mean")})
    np.savez_compressed(L.OUT / "templates.npz", **masters)
    T = L.templates61c()
    for k in T: tinfo.setdefault(k, {})["n_pts"] = int(len(T[k]))
    json.dump(dict(note="d_real / o_real = registered pixel majority of calibration-page 1:1 crops (round-30 canon "
                        "build_master, two passes); centre lines = Zhang-Suen skeleton, one point per 1/70 height",
                   info=tinfo), open(L.OUT / "templates.json", "w"), indent=1, default=str)

    # composites: calibration = crops [N_TPL_CAND : N_TPL_CAND + N_COMP] (never in a template); held-out = held pages;
    # pilot = calibration crops after those
    comps = []
    for which, seed, sl, n in (("cal", L.SEED_COMP, slice(L.N_TPL_CAND, L.N_TPL_CAND + L.N_COMP), L.N_COMP),
                               ("held", L.SEED_COMP + 1, slice(0, L.N_COMP), L.N_COMP),
                               ("pilot", L.SEED_PILOT, slice(L.N_TPL_CAND + L.N_COMP, None), L.N_PILOT)):
        src = "cal" if which in ("cal", "pilot") else "held"
        rng = np.random.default_rng(seed)
        cs = L.make_composites(pools[("d", src)][sl], pools[("o", src)][sl], rng, n, C610.composite)
        for c in cs: c["split"] = which
        comps += cs
        log("composites", which, len(cs))
    s, b = L.pack([c["mask"] for c in comps])
    np.savez_compressed(L.OUT / "composites.npz", ms=s, mb=b)
    json.dump(dict(note="one record per composite, in the order of composites.npz",
                   n_available_records={"%s_%s" % k: v for k, v in n_avail.items()},
                   n_pool={"%s_%s" % k: len(v) for k, v in pools.items()},
                   items=[{k: v for k, v in c.items() if k != "mask"} for c in comps]),
              open(L.OUT / "composites_meta.json", "w"), indent=0)
    json.dump(dict(seed=L.SEED_SPLIT, note="pages split in half within each hand", split=split),
              open(L.OUT / "split.json", "w"), indent=0)

    # figure: masters, centre lines, and example composites
    def tile(m, size=96):
        t = L.L61.tight(m, 2).astype(np.uint8) * 255
        f = size / max(t.shape); t = cv2.resize(t, (max(1, int(t.shape[1] * f)), max(1, int(t.shape[0] * f))))
        o = np.zeros((size, size), np.uint8); o[:t.shape[0], :t.shape[1]] = t; return o
    def pts_tile(P, size=96):
        o = np.zeros((size, size), np.uint8)
        q = (P - P.min(0)) / (P.max(0) - P.min(0)).max() * (size - 10) + 5
        for x, y in q: cv2.circle(o, (int(x), int(y)), 1, 255, -1)
        return o
    row1 = [tile(masters["d_real"] >= 0.5), tile(masters["o_real"] >= 0.5)] + [pts_tile(T[k]) for k in ("d_real", "o_real", "loop", "two_lobe", "d_master", "o_master")]
    rows = [np.hstack(row1)]
    for core in ("d", "o", "two_lobe"):
        ex = [c for c in comps if c["split"] == "held" and c["core"] == core][:8]
        rows.append(np.hstack([tile(c["mask"]) for c in ex]))
    cv2.imwrite(str(L.OUT / "templates.png"), 255 - np.vstack(rows))
    log("done")


if __name__ == "__main__":
    main()
