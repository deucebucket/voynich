"""Generate v2 synthetic tiles into shards (resumable: existing shards are skipped).

python3 -m tools.stroketrace.v2.gendata --assets ASSETS.pkl --out DIR --split train --n 1500 --seed 101 [--workers 2]

Assets (backgrounds, paint colours, ink ratio, masters, fonts) come from v1 synth.harvest_backgrounds on the
v1 synthetic background pages (f2r f9v f13r f21r f25r f46r f49v f75r f107r; none is a held-out or dev page)
plus synth2.font_masters(). Families: pen 50 %, master 25 %, font 25 %; conditions uniform over
synth2.CONDITIONS. Each shard holds 50 tiles: img, gt_mask, centre, jheat (+ strokes / junctions / lines in
a pickle for the test split).
"""
import argparse
import pickle
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from . import synth2 as S2

SHARD = 50


def plan(n, seed):
    rng = np.random.default_rng(seed)
    fam = rng.choice(["pen", "pen", "master", "font"], n)
    cond = rng.choice(list(S2.CONDITIONS), n)
    return list(zip(fam, cond))


def make_shard(args):
    assets, out, split, k, items, seed = args
    f = Path(out) / f"{split}_{k:03d}.npz"
    if f.exists():
        return str(f)
    A = pickle.loads(Path(assets).read_bytes())          # local file written by our own asset step, not external data
    bgs = dict(clean=A["clean"], paint=A["paint"])
    rng = np.random.default_rng([seed, k])
    tiles = [S2.make_tile(rng, fam, cond, bgs, A["ink"], A["masters"], A["fonts"]) for fam, cond in items]
    np.savez_compressed(f.with_suffix(".tmp.npz"), img=np.stack([t["img"] for t in tiles]),
                        mask=np.packbits(np.stack([t["gt_mask"] for t in tiles]), axis=-1),
                        centre=np.packbits(np.stack([t["centre"] for t in tiles]), axis=-1),
                        jheat=np.packbits(np.stack([t["jheat"] for t in tiles]), axis=-1),
                        family=np.array([t["family"] for t in tiles]), condition=np.array([t["condition"] for t in tiles]))
    if split != "train":
        keep = [{k2: t[k2] for k2 in ("strokes", "junctions", "lines", "family", "condition", "conds", "base_w", "xh", "pitch")}
                for t in tiles]
        f.with_suffix(".pkl").write_bytes(pickle.dumps(keep))
    f.with_suffix(".tmp.npz").rename(f)
    return str(f)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--split", required=True); ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True); ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    items = plan(a.n, a.seed)
    jobs = [(a.assets, a.out, a.split, k, items[i:i + SHARD], a.seed) for k, i in enumerate(range(0, a.n, SHARD))]
    with Pool(a.workers) as p:
        for r in p.imap_unordered(make_shard, jobs):
            print(r, flush=True)


if __name__ == "__main__":
    main()
