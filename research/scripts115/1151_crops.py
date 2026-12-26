#!/usr/bin/env python3
"""Round 115 step 1: a normalised 32x32 ink image of every round-112 glyph instance (own-ink hull mask).

Used for the atlas shape-outlier score and for template matching in the ink transcription.
Output: DATA_ROOT/var/round115/crops/<page>.npz  (ids, img uint8), resumable per page.

    nice -n 10 python3 scripts115/1151_crops.py
"""
import collections
import sys
import time

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
import lib115 as L  # noqa: E402
import cv2  # noqa: E402

cv2.setNumThreads(2)
OUT = L.VAR / "crops"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    by_page = collections.defaultdict(list)
    for r in L.read_jsonl_gz(L.INST112):
        by_page[r["page"]].append((r["id"], r["box_page"], r.get("hull_page")))
    t0 = time.time()
    pages = sorted(by_page)
    for n, page in enumerate(pages):
        f = OUT / f"{page}.npz"
        if f.exists():
            continue
        g = L.load_gray(page)
        ids, imgs = [], []
        for iid, box, hull in by_page[page]:
            c = L.norm_crop(g, box, hull)
            if c is None:
                c = np.zeros((L.CROP, L.CROP), np.float32)
            ids.append(iid)
            imgs.append(np.round(c * 255).astype(np.uint8))
        tmp = OUT / f"{page}.tmp.npz"
        np.savez_compressed(tmp, ids=np.array(ids), img=np.stack(imgs))
        tmp.replace(f)
        L.log("1151_crops", f"{page} {len(ids)} ({n + 1}/{len(pages)}, {time.time() - t0:.0f}s)")
    L.log("1151_crops", "DONE")


if __name__ == "__main__":
    main()
