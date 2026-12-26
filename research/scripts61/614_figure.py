#!/usr/bin/env python3
"""Round 61 figure: results61/decomposition.png -- per row, examples of original | staff and bar removed | nearest
v2 master (round-45 metric, 8 orientations).  Examples are chosen by a fixed seed, not by eye.  CPU only."""
import json, sys
from pathlib import Path
import numpy as np, cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib61 as L
import importlib.util
spec = importlib.util.spec_from_file_location("t611", Path(__file__).resolve().parent / "611_shape_test.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

CELL = 78


def tile(m):
    t = np.full((CELL, CELL), 255, np.uint8)
    if m is None:
        cv2.putText(t, "-", (CELL // 2 - 4, CELL // 2), 0, 0.5, 150, 1); return t
    h, w = m.shape; f = (CELL - 8) / max(h, w)
    r = cv2.resize((~m).astype(np.uint8) * 255, (max(1, int(w * f)), max(1, int(h * f))), interpolation=cv2.INTER_AREA)
    y, x = (CELL - r.shape[0]) // 2, (CELL - r.shape[1]) // 2
    t[y:y + r.shape[0], x:x + r.shape[1]] = r
    return t


def main():
    meta, masks, rems, _ = T.load()
    z = np.load(L.OUT / "dist.npz"); D = z["D"]; names = list(z["names"])
    M = {m["name"]: L.tight(m["mask"]) for m in L.masters()}
    rng = np.random.default_rng(6108)
    ok = lambda i: rems[i] is not None and not np.isnan(D[i]).any()
    rows = [
        ("f", lambda it: it["group"] == "gallows" and it["unit"] == "f"),
        ("p", lambda it: it["group"] == "gallows" and it["unit"] == "p"),
        ("flat bar (eye/v101)", lambda it: it["group"] == "gallows" and it.get("style") in ("flat", "both")),
        ("hook (eye/v101)", lambda it: it["group"] == "gallows" and it.get("style") in ("hook", "both")),
        ("k", lambda it: it["group"] == "gallows" and it["unit"] == "k"),
        ("t", lambda it: it["group"] == "gallows" and it["unit"] == "t"),
        ("synthetic d+staff+bar", lambda it: it["group"] == "synthetic_d"),
        ("synthetic o+staff+bar", lambda it: it["group"] == "synthetic_o"),
        ("f66r column m08 m15 m16", lambda it: it["group"] == "f66r_column"),
        ("f57v ring pos 9 (f), exploratory", lambda it: it["group"] == "f57v_ring" and it["seq_index"] == 8),
    ]
    K = 4
    hdr = 150
    out = []
    for lab, pred in rows:
        idx = [i for i, it in enumerate(meta) if pred(it) and ok(i)]
        if len(idx) > K: idx = sorted(rng.choice(idx, K, replace=False))
        cells = []
        for i in idx:
            j = int(np.argmin(D[i]))
            trip = np.hstack([tile(masks[i]), tile(rems[i]), tile(M[names[j]])])
            band = np.full((14, trip.shape[1]), 255, np.uint8)
            cv2.putText(band, "nearest: %s" % names[j], (2, 11), 0, 0.36, 0, 1)
            cells.append(np.vstack([trip, band]))
            cells.append(np.full((CELL + 14, 8), 200, np.uint8))
        while len(cells) < 2 * K: cells.append(np.full((CELL + 14, 3 * CELL if len(cells) % 2 == 0 else 8), 255, np.uint8))
        lbl = np.full((CELL + 14, hdr), 255, np.uint8)
        words = lab.split(" "); line, y = "", 20
        for w_ in words:
            if len(line + w_) > 18: cv2.putText(lbl, line, (4, y), 0, 0.4, 0, 1); line, y = "", y + 15
            line += w_ + " "
        cv2.putText(lbl, line, (4, y), 0, 0.4, 0, 1)
        out.append(np.hstack([lbl] + cells))
        out.append(np.full((3, out[-1].shape[1]), 120, np.uint8))
    top = np.full((22, out[0].shape[1]), 255, np.uint8)
    cv2.putText(top, "each example: original | staff + left bar/hook removed (prereg rule) | nearest v2 master", (4, 15), 0, 0.45, 0, 1)
    img = np.vstack([top] + out)
    cv2.imwrite(str(L.OUT / "decomposition.png"), img)
    print(img.shape)


if __name__ == "__main__":
    main()
