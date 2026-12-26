#!/usr/bin/env python3
"""Word bank for the real-crop collages (synth108): words cut from training-split v2 crops whose ZL word
count equals 1 + the number of ink gaps >= 6 px.  Also writes a contact sheet of synthetic lines
(results108/synth_examples.png) and the bank counts (results108/wordbank108.json).
Our own pickle (VAR/wordbank.pkl), read only by synth108."""
import json
import pickle

import numpy as np
from PIL import Image

import common108 as C
import synth108 as S


def main():
    L = [r for r in json.loads((C.RESULTS / "lines108.json").read_text())["lines"] if r["split"] == "train"]
    arrays = {r["name"]: np.load(C.VAR / "in" / "v2" / f"{r['name']}.npy") for r in L}
    words, n_ok = S.build_bank(L, arrays)
    S.BANK.write_bytes(pickle.dumps(dict(words=words)))
    from collections import Counter
    C.dump(C.RESULTS / "wordbank108.json", dict(train_lines=len(L), lines_segmented=n_ok, words=len(words),
                                                 by_hand=dict(Counter(h for _, _, h in words))))
    print(len(L), n_ok, len(words))
    alphabet = C.vocab_v2([r["zl"] for r in L])
    g = S.SynthGen(alphabet)
    rows = []
    for i in range(12):
        a, lab = g(i)
        rows.append((a, lab))
        print(i, C.readable(lab))
    W = max(a.shape[1] for a, _ in rows)
    img = np.ones((len(rows) * 68, min(W, 1600)))
    for i, (a, _) in enumerate(rows):
        w = min(a.shape[1], 1600)
        img[i * 68:i * 68 + 64, :w] = 1 - a[:, :w]
    Image.fromarray((img * 255).astype(np.uint8)).save(C.RESULTS / "synth_examples.png")


if __name__ == "__main__":
    main()
