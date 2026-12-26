#!/usr/bin/env python3
"""Stage 1: preprocess every page image into cached darkness maps (results16/cache/prep)."""
import sys, pathlib, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ghost16 import config as C, pages, prep


def _one(item):
    order, label, path = item
    P = prep.prep_page(label, path)
    return label, list(P["mask"].shape), float(P["mask"].mean()), float(P["ink"].mean())


if __name__ == "__main__":
    inv = [x for x in pages.inventory() if 3 <= x[0] <= 206]     # all manuscript pages incl. foldout images
    with mp.Pool(C.N_WORKERS) as pool:
        for r in pool.imap_unordered(_one, inv):
            print(*r, flush=True)
