#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 96 figures: synthetic examples (truth vs trace per condition) and page overlay examples.
python3 scripts96/960_figures.py SYNTH_DIR RUN_DIR OUT_DIR
SYNTH_DIR holds synth_tiles.pkl (written by validate_synth; local cache, not in git) and fusion_model.json."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import images_dir  # noqa: E402  (portability: no hard-coded paths)
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from tools.stroketrace import enhance, trace as T  # noqa: E402

SRC = BASE / "library" / "manuscripts" / "voynich" / "source"
if not SRC.is_dir():          # library/ is git-ignored; a worktree reads the main checkout's copy
    SRC = images_dir()


def synth_examples(sd, out):
    tiles, _ = pickle.loads((Path(sd) / "synth_tiles.pkl").read_bytes())   # own local cache
    model = json.loads((Path(sd) / "fusion_model.json").read_text())
    rows = []
    for fam in ("pen", "master"):
        for cond in ("clean", "faded", "paint", "drawings"):
            t = next(x for x in tiles if x["split"] == "test" and x["family"] == fam and x["condition"] == cond)
            names, V, vn, votes, aux = enhance.views(t["img"], 6.0)
            p = enhance.lr_sum(V, votes, enhance.vote_fraction(votes), model)
            r = T.trace_image(t["img"], prm=dict(t_hi=0.7, t_lo=0.4), prob=p)
            a = cv2.cvtColor(t["img"], cv2.COLOR_RGB2BGR)
            g = a.copy()
            for s in t["strokes"]:
                cv2.polylines(g, [s["pts"].round().astype(np.int32).reshape(-1, 1, 2)], False, (0, 160, 0), 1)
            b = a.copy()
            for s in r["strokes"]:
                cv2.polylines(b, [np.asarray(s["pts"]).round().astype(np.int32).reshape(-1, 1, 2)], False, (0, 0, 230), 1)
            for im, lab in ((a, f"{fam} / {cond}"), (g, "truth (green)"), (b, "trace (red)")):
                cv2.putText(im, lab, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 0, 0), 1)
            rows.append(np.hstack([a, g, b]))
    cv2.imwrite(str(Path(out) / "synth_examples.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])


def page_overlays(run, out, pages):
    col = {"text": (40, 40, 220), "cross": (220, 0, 220), "other": (220, 120, 0)}
    for pid, box in pages.items():
        pj = Path(run) / "pages" / f"{pid}.json"
        if not pj.exists():
            continue
        d = json.loads(pj.read_text())
        f = next(SRC.glob(f"*-{pid}.jpg"))
        im = cv2.cvtColor(np.asarray(Image.open(f).convert("RGB")), cv2.COLOR_RGB2BGR)
        for s in d["strokes"]:
            c = col["other"] if s["cls"] != "text" else (col["cross"] if s["cross"] else col["text"])
            cv2.polylines(im, [np.asarray(s["pts"]).round().astype(np.int32).reshape(-1, 1, 2)], False, c, 2)
        small = cv2.resize(im, None, fx=0.3, fy=0.3, interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(Path(out) / f"overlay_{pid}_page.jpg"), small, [cv2.IMWRITE_JPEG_QUALITY, 82])
        x0, y0, x1, y1 = box
        z = cv2.resize(im[y0:y1, x0:x1], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(str(Path(out) / f"overlay_{pid}_zoom.jpg"), z, [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == "__main__":
    sd, run, out = sys.argv[1:4]
    Path(out).mkdir(parents=True, exist_ok=True)
    synth_examples(sd, out)
    page_overlays(run, out, {"f4r": (400, 1250, 1000, 1500), "f54r": (1150, 2560, 1500, 2850),
                             "f1r": (450, 1900, 1100, 2150), "f103r": (600, 380, 1300, 700), "f66r": (800, 1150, 1500, 1400)})
