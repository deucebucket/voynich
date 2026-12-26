#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 61 EXPLORATORY add-on (requested after PREREG61 was merged; not preregistered).
Owner sees the f57v ring-3 position-9 sign (f), rotated about 135 degrees left, as a handwritten apothecary pound
sign; earlier he linked the 8/d with the dram and ounce signs.  The f57v ring-3 signs at positions 3 (d), 8 (m), 9 (f),
all 4 repeats, against the handwritten apothecary signs of data61/apothecary_hand (Wellcome MS.683, MS.542, Cappelli
1901 drawings), each sign rotated every 5 degrees.  Baseline with the same rotation freedom: the other 15 ring
signs (all repeats) and null-script letters.  Metric: round-45 combined distance.  Writes results61/apothecary.json."""
import json, sys
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61 as L
import importlib.util
spec = importlib.util.spec_from_file_location("t611c", Path(__file__).resolve().parent / "611_shape_test.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

ANG = list(range(0, 360, 5))
SEED = 6117


def rotate(m, deg):
    m = L.tight(m, 0).astype(np.uint8)
    h, w = m.shape; dgn = int(np.ceil(np.hypot(h, w))) + 4
    c = np.zeros((dgn, dgn), np.uint8); y0, x0 = (dgn - h) // 2, (dgn - w) // 2; c[y0:y0 + h, x0:x0 + w] = m
    R = cv2.getRotationMatrix2D((dgn / 2, dgn / 2), deg, 1.0)        # positive = counter-clockwise ("left")
    return cv2.warpAffine(c, R, (dgn, dgn), flags=cv2.INTER_NEAREST) > 0


def main():
    idx = json.load(open(L.BASE / "data61/apothecary_hand/index.json"))
    items = idx["items"] if isinstance(idx, dict) else idx
    signs = []
    for it in items:
        g = cv2.imread(str(L.BASE / "data61/apothecary_hand/png" / (it["id"] + ".png")), 0)
        signs.append(dict(id=it["id"], sign=it["sign"], mask=g < 128))
    shapes, keys = [], []
    for s in signs:
        for a in ANG:
            sh = L.S27.Shape(rotate(s["mask"], a))
            shapes.append(sh); keys.append((s["id"], a))
    db = L.S45.DB(shapes)
    print("reference shapes", len(shapes), flush=True)

    def dists(mask):
        sh = L.S27.Shape(mask)
        hu, ch, dd = db.raw(sh, L.S45.descriptor(sh))
        return L.METRIC.combine(hu, ch, dd)[2]

    meta, masks, rems, _ = T.load()
    ring = [(i, it) for i, it in enumerate(meta) if it["group"] == "f57v_ring" and it["repeat"] is not None and masks[i] is not None]
    rng = np.random.default_rng(SEED)
    nulls = [i for i, it in enumerate(meta) if it["group"] == "null" and masks[i] is not None]
    nulls = sorted(rng.choice(nulls, size=min(500, len(nulls)), replace=False))
    sid = np.array([k[0] for k in keys]); ang = np.array([k[1] for k in keys])
    types = {s["id"]: s["sign"] for s in signs}
    def best(v, which=None):
        sel = np.ones(len(v), bool) if which is None else np.array([types[x] == which for x in sid])
        j = np.where(sel)[0][np.argmin(v[sel])]
        return float(v[j]), sid[j], int(ang[j])
    allv = {i: dists(masks[i]) for i, _ in ring}
    nullv = {i: dists(masks[i]) for i in nulls}
    out = dict(note=__doc__.strip().splitlines()[0] + " EXPLORATORY.", angles="0..355 step 5, counter-clockwise (left)",
               signs=[dict(id=s["id"], sign=s["sign"]) for s in signs], rows=[])
    for target in (None, "libra", "uncia", "drachma"):
        tkey = target or "any"
        base_ring = {i: best(allv[i], target)[0] for i, it in ring if it["seq_index"] not in (2, 7, 8)}
        base_null = {i: best(nullv[i], target)[0] for i in nulls}
        br, bn = np.array(list(base_ring.values())), np.array(list(base_null.values()))
        for i, it in ring:
            if it["seq_index"] not in (2, 7, 8): continue
            Dq, s_, a_ = best(allv[i], target)
            # rank of this query among the other 15 ring signs of the same repeat
            same = [best(allv[j], target)[0] for j, jt in ring if jt["repeat"] == it["repeat"] and jt["seq_index"] not in (2, 7, 8)]
            out["rows"].append(dict(target=tkey, repeat=it["repeat"], position=it["seq_index"] + 1, code=it["code"], best_D=round(Dq, 4),
                                    best_sign=s_, best_angle_ccw=a_, rank_among_ring_signs_same_repeat=int(1 + sum(x < Dq for x in same)),
                                    n_ring_signs_same_repeat=len(same) + 1,
                                    chance_vs_other_ring_signs=float((1 + (br <= Dq).sum()) / (1 + len(br))),
                                    chance_vs_null_letters=float((1 + (bn <= Dq).sum()) / (1 + len(bn)))))
    json.dump(out, open(L.OUT / "apothecary.json", "w"), indent=1)
    for r in out["rows"]: print(r)


if __name__ == "__main__":
    main()
