#!/usr/bin/env python3
"""Round 33 step 4: descriptive sheet results33/nub_examples.png (eye labels only; no detector output).
Row 1: every eye-labelled nubbed gallows, red tick at the eye height on the marked side.
Row 2: eye-clean gallows of the same letters and hands, for contrast.
Row 3: bench crossings (exploratory), blue tick at the eye bench height.
Row 4: P-type bench gallows with a long stroke through the leg at mid height (exploratory)."""
import cv2
import numpy as np

import common33 as C

T, N = 190, 6


def tile(i, rec, cap, marks=()):
    c = 255 - C.full_crop(rec)
    h, w = c.shape
    s = (T - 8) / max(h, w)
    g = cv2.resize(c, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_CUBIC)
    t = np.full((T + 34, T, 3), 255, np.uint8)
    oy, ox = 34 + (T - g.shape[0]) // 2, (T - g.shape[1]) // 2
    t[oy:oy + g.shape[0], ox:ox + g.shape[1]] = g[..., None]
    for side, hh, col in marks:
        # leg spans roughly 10-90% of the crop height (round-28 crops carry a 12% margin)
        y = int(oy + (0.12 + 0.76 * hh) * g.shape[0])
        x = ox - 2 if side in ("L", "LR") else ox + g.shape[1] + 1
        if side in ("L", "LR"):
            cv2.arrowedLine(t, (2, y), (max(4, ox - 2), y), col, 2, tipLength=0.3)
        if side in ("R", "LR"):
            cv2.arrowedLine(t, (T - 3, y), (min(T - 5, ox + g.shape[1] + 1), y), col, 2, tipLength=0.3)
    for k, line in enumerate(cap.split("|")):
        cv2.putText(t, line, (3, 13 + 14 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
    return np.pad(t, ((2, 2), (2, 2), (0, 0)), constant_values=150)


def row(label, tiles):
    blank = np.full((T + 38, T + 4, 3), 255, np.uint8)
    tiles = tiles[:N] + [blank] * (N - len(tiles[:N]))
    lab = np.full((T + 38, 200, 3), 255, np.uint8)
    for k, part in enumerate(label.split("|")):
        cv2.putText(lab, part, (4, 40 + 20 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    return np.hstack([lab] + tiles)


def main():
    recs = C.records()
    eye = C.read_eye()
    nub = [i for i, v in eye.items() if v[0] == "Y"]
    r1 = [tile(i, recs[i], f"{i} {recs[i]['unit']} h{recs[i]['hand']}|{recs[i]['line']}", [(eye[i][1], eye[i][2][0], (0, 0, 220))]) for i in nub]
    clean = [i for i, v in eye.items() if v[0] == "N" and recs[i]["unit"] in ("k", "t") and recs[i]["hand"] in ("1", "2", "3")][:N]
    r2 = [tile(i, recs[i], f"{i} {recs[i]['unit']} h{recs[i]['hand']}|{recs[i]['line']}") for i in clean]
    bench = [i for i, v in eye.items() if v[0] != "U" and v[3] and v[3][0] == "Y" and recs[i]["unit"] in ("cth", "ckh", "cph", "cfh")]
    r3 = [tile(i, recs[i], f"{i} {recs[i]['unit']} h{recs[i]['hand']}|bench {eye[i][3][1]}", [(eye[i][3][2], float(eye[i][3][1]), (200, 80, 0))]) for i in bench[:N]]
    mids = [i for i, v in eye.items() if v[0] != "U" and len(v[3]) > 3 and "mid" in v[3][3]]
    r4 = []
    for i in mids:
        hh = float(eye[i][3][3].split(";")[0][3:-1])
        r4.append(tile(i, recs[i], f"{i} {recs[i]['unit']} h{recs[i]['hand']}|mid {hh}", [("L", hh, (0, 150, 0))]))
    sheet = np.vstack([row(f"eye: nub|n={len(nub)} of 212|red = eye height", r1),
                       row("eye: no nub|same letters|(contrast)", r2),
                       row("bench crossing|(exploratory)|blue = eye height", r3),
                       row("long stroke through|leg, mid height|(cph/cfh/p)", r4)])
    title = np.full((40, sheet.shape[1], 3), 255, np.uint8)
    cv2.putText(title, "Round 33: eye-labelled gallows (labels made blind to letter; letters shown here after labelling). Detector NOT validated.",
                (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
    cv2.imwrite(str(C.R33 / "nub_examples.png"), np.vstack([title, sheet]))
    print(len(nub), len(clean), len(bench), len(mids))


if __name__ == "__main__":
    main()
