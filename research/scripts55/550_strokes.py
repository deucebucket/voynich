#!/usr/bin/env python3
"""Round 55 T1 (ductus) + T2 (mirror cues): per-page stroke measurements.

For each of the 48 seeded text pages and for f116v (direct-writing control):
  orig        the page as photographed
  sim_trace   its own skeleton redrawn at constant width and darkness (simulated tracing)
  sim_transfer  the page blurred sigma 2 px (crude pressed transfer; for M3)
  mirrored    the page flipped left-right (positive control for T2)
Output: results55/strokes.json (f116v also keeps per-segment values for the bootstrap).
CPU only, 4 worker processes.
"""
import sys, json, pathlib, multiprocessing as mp, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import cv2
import press55 as P


def run(label):
    t = time.time()
    g = P.load_full(label)
    keep = label == "f116v"
    rec, d, ink = P.page_record(g, keep_segments=keep)
    out = {"page": label}
    st = rec["stroke"]
    if st is None:
        return {"page": label, "error": "too little ink"}
    out["orig"] = {"stroke": P.strip_private(st), "axis": rec["axis"], "slant_deg": rec["slant_deg"],
                   "n_slant": rec["n_slant"]}
    if keep:
        out["orig"]["segments"] = {"cv_w": st["_seg_cv_w"].tolist(), "cv_d": st["_seg_cv_d"].tolist(),
                                   "taper": st["_taper"].tolist(), "spread": st["_spread"].tolist()}
    tr = P.sim_trace(g, d, ink, st)
    r2, _, _ = P.page_record(tr)
    out["sim_trace"] = {"stroke": P.strip_private(r2["stroke"])}
    r3, _, _ = P.page_record(cv2.GaussianBlur(g, (0, 0), 2.0))
    out["sim_transfer"] = {"stroke": P.strip_private(r3["stroke"])}
    r4, _, _ = P.page_record(np.ascontiguousarray(g[:, ::-1]))
    out["mirrored"] = {"axis": r4["axis"], "slant_deg": r4["slant_deg"], "stroke": P.strip_private(r4["stroke"])}
    out["seconds"] = round(time.time() - t, 1)
    print(label, out["seconds"], flush=True)
    return out


if __name__ == "__main__":
    P.RESULTS.mkdir(exist_ok=True)
    pages = P.sample_pages()
    with mp.Pool(4) as pool:
        res = pool.map(run, ["f116v"] + pages, chunksize=1)
    json.dump({"seed": P.SEED, "n_text_pages_total": len(P.text_pages()), "sample": pages,
               "pages": res}, open(P.RESULTS / "strokes.json", "w"), indent=1)
    print("done", len(res))
