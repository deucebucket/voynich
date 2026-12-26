#!/usr/bin/env python3
"""Round 92 step 0: real crops for the core glyphs (PREREG92 'Data').  Writes results92/crops.npz and crops_meta.json.
Round-22 aligned records -> eva_canon.crop_rec (gallows taken whole) -> quality WITHOUT the shape term -> top 20 of up to 200."""
import json, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib92 as L
sys.path.insert(0, str(L.BASE / "tools"))
from glyphs import eva_canon as C, eva_font as E

CORE = ["a", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "v", "x", "y",
        "ch", "sh", "cth", "ckh", "cph", "cfh"]
KEEP, CAND, MIN_REC = 20, 200, 15


def clean_mask(c):
    ink = (c > 0.4).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    if n <= 1: return None
    tot = st[1:, cv2.CC_STAT_AREA].sum()
    keep = np.zeros(ink.shape, bool)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 0.05 * tot: keep |= lab == i
    return keep


def main():
    recs = json.loads((E.WORK / "aligned.json").read_text())["records"]
    rng = np.random.default_rng(20261121)
    by = {}
    for r in recs: by.setdefault(r["unit"], []).append(r)
    out, meta = {}, {}
    for g in CORE:
        rs = by.get(g, [])
        if len(rs) < MIN_REC:
            meta[g] = dict(n_records=len(rs), kept=0, note="fewer than %d aligned records: no crop-level check" % MIN_REC); continue
        if len(rs) > CAND: rs = [rs[i] for i in sorted(rng.choice(len(rs), CAND, replace=False))]
        scored = []
        for r in rs:
            c = C.crop_rec(r)
            if c is None: continue
            q, parts = C.quality(c, None)
            m = clean_mask(c)
            if m is None or m.sum() < 30: continue
            scored.append((q, m, dict(page=r["page"], line=r["line"], box=r["box"], quality=round(q, 3))))
        scored.sort(key=lambda t: -t[0])
        top = scored[:KEEP]
        out[g] = np.stack([t[1] for t in top])
        meta[g] = dict(n_records=len(by[g]), n_candidates=len(rs), n_cropped=len(scored), kept=len(top), crops=[t[2] for t in top])
        print(g, len(by[g]), len(scored), len(top), flush=True)
    np.savez_compressed(L.OUT / "crops.npz", **out)
    (L.OUT / "crops_meta.json").write_text(json.dumps(dict(note="PREREG92 Data: round-22 aligned records, eva_canon.crop_rec, quality without shape term, top 20 of up to 200 (seed 20261121); ink > 0.4, components < 5% dropped", glyphs=meta), indent=1))


if __name__ == "__main__":
    main()
