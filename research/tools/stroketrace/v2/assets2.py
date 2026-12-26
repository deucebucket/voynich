"""Build the synthetic-asset pickle that gendata.py reads (backgrounds, paint colours, ink ratio, masters, fonts).

python3 -m tools.stroketrace.v2.assets2 --images DIR --out ASSETS.pkl [--seed 0]

The original v2 asset file was a local scratch file on the build VM and is not in git; this rebuilds an
equivalent one from the same nine v1 synthetic background pages (none is a dev or held-out page) with
v1 synth.harvest_backgrounds, the round-30 glyph masters and synth2.font_masters(). Tiles generated from a
rebuilt asset file are NOT bit-identical to the 2026-11-22 tiles (different harvest order / seed), so
synthetic numbers from it are compared only with each other, never with the V2_REPORT tables.
"""
import argparse
import pickle
from pathlib import Path

import numpy as np

from .. import synth as S1
from . import synth2 as S2

ROOT = Path(__file__).resolve().parents[3]
BG_PAGES = ("f2r", "f9v", "f13r", "f21r", "f25r", "f46r", "f49v", "f75r", "f107r")


def build(images, seed=0):
    files = sorted(p for p in Path(images).glob("*.jpg") if p.stem.split("-", 1)[-1] in BG_PAGES)
    clean, paint, ink = S1.harvest_backgrounds([str(f) for f in files], n_clean=60, n_paint=60, seed=seed)
    masters = {k: v for k, v in np.load(ROOT / "results30/canon/v2_shapes.npz").items() if not k.startswith("@")}
    return dict(clean=clean, paint=paint, ink=ink, masters=masters, fonts=S2.font_masters(),
                pages=[f.name for f in files], seed=seed)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    A = build(a.images, a.seed)
    Path(a.out).write_bytes(pickle.dumps(A))
    print(len(A["clean"]), "clean bgs,", len(A["paint"]), "paint cols, ink", A["ink"], len(A["masters"]), "masters,",
          len(A["fonts"]), "fonts")


if __name__ == "__main__":
    main()
