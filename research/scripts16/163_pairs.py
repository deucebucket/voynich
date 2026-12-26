#!/usr/bin/env python3
"""Stage 3: every simple page as host against (a) the other side of its leaf [show-through],
(b) its facing page in the current binding [offset], (c) 12 wrong-leaf decoys [null].
Also detects text lines on the host and measures per-line ghost density for (a) and (b).
Output: results16/pairs.json
"""
import sys, json, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from ghost16 import config as C, pages, ghost as G, lines as Ln, pipeline as PL


def partners_of():
    sp = pages.simple_pages()
    out = {l: {} for l in sp}
    for r, v in pages.rv_pairs(sp):
        out[r]["rv"], out[v]["rv"] = v, r
    for v, r, gap in pages.facing_pairs(sp):
        out[v]["facing"], out[r]["facing"] = r, v
        out[v]["facing_gap"] = out[r]["facing_gap"] = gap
    return out


def work(item):
    label, part = item
    P, sig = PL.host(label)
    det = Ln.detect_lines(P)
    lm = spans = None
    if det and det["n"] >= 2:
        lm, spans = Ln.line_map(P, det)
    dec_labels = PL.decoys_for(label)
    dec = [PL.eval_pair(P, sig, d) for d in dec_labels]
    out = {"host": label, "lines": det, "spans": spans, "decoys": dec_labels,
           "null": {k: [d[k] for d in dec] for k in ("r_fine", "r_coarse", "alpha_fine", "alpha_coarse", "psr")},
           "partners": {}}
    for kind in ("rv", "facing"):
        if kind not in part:
            continue
        st, W = PL.eval_pair(P, sig, part[kind], want_w=True)
        st["partner"] = part[kind]
        for k in ("r_fine", "r_coarse", "psr"):
            st["z_" + k] = PL.z_against(st[k], out["null"][k])
        st["detected"] = bool(st["z_r_fine"] > 3 or st["z_r_coarse"] > 3)
        st["ink_overlap"] = G.ink_overlap(P, W, rng=np.random.default_rng([C.SEED, len(label)]))
        if lm is not None:
            st["line_stats"] = G.line_stats(P, W, lm, det["n"], st["alpha_fine"], st["alpha_coarse"])
        if kind == "facing":
            st["folio_gap"] = part.get("facing_gap")
        out["partners"][kind] = st
    return out


if __name__ == "__main__":
    items = list(partners_of().items())
    res = {}
    with mp.Pool(C.N_WORKERS) as pool:
        for r in pool.imap_unordered(work, items):
            res[r["host"]] = r
            print(r["host"], {k: (v["partner"], round(v["z_r_fine"], 1), round(v["z_r_coarse"], 1),
                                  round(v["alpha_fine"], 3), round(v["alpha_coarse"], 3))
                              for k, v in r["partners"].items()}, flush=True)
    order = [l for l, _ in items]
    (C.RESULTS / "pairs.json").write_text(json.dumps({l: res[l] for l in order}))
    print("wrote pairs.json", len(res))
