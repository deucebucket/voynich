#!/usr/bin/env python3
"""Round 33 step 1: draw the eye-label sample (seeded, before any detector is run) and render
numbered contact sheets with no letter shown (results33/eye_sheets/sheet_XX.png).
Half the sample (alternating in draw order) is the tuning half, the other half is held out."""
import random
import sys

import cv2
import numpy as np

import common33 as C

N_SAMPLE = 280
COLS, ROWS, T = 6, 4, 230


def tile(c, cap):
    c = 255 - c
    h, w = c.shape
    s = (T - 6) / max(h, w)
    c = cv2.resize(c, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_CUBIC)
    t = np.full((T + 22, T), 255, np.uint8)
    oy, ox = 22 + (T - c.shape[0]) // 2, (T - c.shape[1]) // 2
    t[oy:oy + c.shape[0], ox:ox + c.shape[1]] = c
    cv2.putText(t, cap, (3, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 2)
    return np.pad(t, 3, constant_values=128)


def main():
    recs = C.records()
    rng = random.Random(C.SEED)
    ids = [r["id"] for r in recs if r["unit"] in C.GALLOWS]
    samp = rng.sample(ids, N_SAMPLE)
    C.dump(C.R33 / "eye_sample.json", dict(seed=C.SEED, tuning=samp[0::2], heldout=samp[1::2],
                                           note="drawn before any detector run; letters not shown on sheets"))
    out = C.R33 / "eye_sheets"
    out.mkdir(parents=True, exist_ok=True)
    per = COLS * ROWS
    for s in range(0, len(samp), per):
        tiles = [tile(C.full_crop(recs[i]), str(i)) for i in samp[s:s + per]]
        blank = np.full_like(tiles[0], 255)
        tiles += [blank] * (per - len(tiles))
        rows = [np.hstack(tiles[r * COLS:(r + 1) * COLS]) for r in range(ROWS)]
        cv2.imwrite(str(out / f"sheet_{s // per:02d}.png"), np.vstack(rows))
    print(len(samp), "sheets:", (len(samp) + per - 1) // per)


if __name__ == "__main__":
    main()
