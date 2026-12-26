"""Hand-traced ground truth: zoomed grid crops to trace from, and a renderer to check a tracing.

python3 -m tools.stroketrace.gt grid PAGE.jpg x0 y0 x1 y1 OUT.png [--zoom 6] [--stretch]
python3 -m tools.stroketrace.gt check GT.json SNIPPET_ID PAGE.jpg OUT.png

GT file: {"snippets": [{"id", "page", "image", "box": [x0, y0, x1, y1], "condition", "hand", "section",
"strokes": [{"id", "pts": [[x, y], ...], "line": "10", "note": ""}], "junctions": [[x, y], ...],
"foreign": [{"stroke": id, "from_line", "into_line", "note"}]}]}
Coordinates are page pixels. The grid crop shows the original pixels (nearest-neighbour zoom) with a
line every 10 px labelled in page coordinates; --stretch adds a plain linear contrast stretch
(no ensemble, so the tracer's own enhancement does not steer the tracing).
"""
import json
import sys

import numpy as np
import cv2
from PIL import Image


def grid(page, x0, y0, x1, y1, out, zoom=6, stretch=False):
    rgb = np.asarray(Image.open(page).convert("RGB"))[y0:y1, x0:x1].astype(np.float32)
    if stretch:
        lo, hi = np.percentile(rgb, [1, 99.5])
        rgb = np.clip((rgb - lo) / max(hi - lo, 1) * 255, 0, 255)
    im = cv2.resize(cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2BGR), None, fx=zoom, fy=zoom,
                    interpolation=cv2.INTER_NEAREST)
    pad = 44
    can = np.full((im.shape[0] + pad, im.shape[1] + pad, 3), 255, np.uint8)
    can[pad:, pad:] = im
    ov = can.copy()
    for x in range((x0 // 5 + 1) * 5, x1, 5):
        X = pad + (x - x0) * zoom
        c = (0, 140, 255) if x % 50 == 0 else ((255, 120, 0) if x % 10 == 0 else (190, 190, 190))
        cv2.line(ov, (X, pad), (X, can.shape[0]), c, 1)
        if x % 10 == 0:
            cv2.putText(can, str(x % 1000), (X - 10, 14 + 14 * ((x // 10) % 2)), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 0, 160), 1)
    for y in range((y0 // 5 + 1) * 5, y1, 5):
        Y = pad + (y - y0) * zoom
        c = (0, 140, 255) if y % 50 == 0 else ((255, 120, 0) if y % 10 == 0 else (190, 190, 190))
        cv2.line(ov, (pad, Y), (can.shape[1], Y), c, 1)
        if y % 10 == 0:
            cv2.putText(can, str(y % 1000), (2, Y + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 0, 160), 1)
    can[pad:, pad:] = cv2.addWeighted(ov, 0.45, can, 0.55, 0)[pad:, pad:]
    cv2.imwrite(out, can)


def check(gt_path, sid, page, out, zoom=5):
    g = json.load(open(gt_path))
    sn = next(s for s in g["snippets"] if s["id"] == sid)
    x0, y0, x1, y1 = sn["box"]
    rgb = np.asarray(Image.open(page).convert("RGB"))[y0:y1, x0:x1]
    im = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
    rng = np.random.default_rng(1)
    for s in sn["strokes"]:
        p = (np.array(s["pts"], float) - [x0, y0]) * zoom
        col = tuple(int(v) for v in rng.integers(0, 200, 3))
        cv2.polylines(im, [p.round().astype(np.int32).reshape(-1, 1, 2)], False, (col[0], col[1], 255), 1)
        cv2.putText(im, s["id"], tuple(int(v) for v in p[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 0, 0), 1)
    for j in sn.get("junctions", []):
        q = ((np.array(j) - [x0, y0]) * zoom).round().astype(int)
        cv2.circle(im, tuple(int(v) for v in q), 6, (0, 160, 0), 1)
    cv2.imwrite(out, im)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "grid":
        grid(a[1], *map(int, a[2:6]), a[6], zoom=int(a[a.index("--zoom") + 1]) if "--zoom" in a else 6,
             stretch="--stretch" in a)
    elif a[0] == "check":
        check(a[1], a[2], a[3], a[4])
