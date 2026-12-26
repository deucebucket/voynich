#!/usr/bin/env python3
"""Stage 6: picture evidence for the top candidate lines.  For each: the host line band (top),
the mirrored registered partner at the same place (middle), and the host with contrast stretched
x4 around parchment level (bottom).  Writes results16/examples/*.jpg (for eyeballing, not statistics)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, cv2
from PIL import Image
from ghost16 import config as C, pipeline as PL

N = 10


def color(label):
    im = np.asarray(Image.open(PL.page_table()[label]).convert("RGB"), dtype=np.float32)
    return cv2.resize(im, None, fx=C.SCALE, fy=C.SCALE, interpolation=cv2.INTER_AREA)


if __name__ == "__main__":
    R = json.loads((C.RESULTS / "pairs.json").read_text())
    T = json.loads((C.RESULTS / "tests.json").read_text())
    out = C.RESULTS / "examples"
    out.mkdir(exist_ok=True)
    for c in T["candidate_lines_top"][:N]:
        page, ln = c["line_id"].split(":")
        i = int(ln) - 1
        r = R[page]
        det, span = r["lines"], r["spans"][i]
        if span is None:
            continue
        a = color(page)
        b = color(c["partner"])[:, ::-1]
        M = np.array(r["partners"][c["kind"]]["M"])
        bw = cv2.warpAffine(np.ascontiguousarray(b), M, (a.shape[1], a.shape[0]), borderValue=(0, 0, 0))
        x0, x1 = int(max(0, span[0] - 20)), int(min(a.shape[1], span[1] + 20))
        xc = (x0 + x1) / 2
        yc = det["centers"][i] / np.cos(det["theta"]) + xc * np.tan(det["theta"])
        y0, y1 = int(max(0, yc - 0.9 * det["pitch"])), int(min(a.shape[0], yc + 0.9 * det["pitch"]))
        ca, cb = a[y0:y1, x0:x1], bw[y0:y1, x0:x1]
        med = np.median(ca.reshape(-1, 3), 0)
        st = np.clip((ca - med) * 4 + 160, 0, 255)
        img = np.vstack([ca, cb, st]).astype(np.uint8)
        name = f"{page}_line{ln}_{c['kind']}_{c['partner']}.jpg"
        Image.fromarray(img).save(out / name, quality=88)
        print(name, c["density"], c["flags"])
