"""Round 101: segment one Homeyer (1870) plate of the Lübsche Sammlung (Taf. XIII-XVI) into numbered marks.

The plates are a grid: a row of small italic numbers above each row of marks, numbers running left to right,
top to bottom.  Label rows are the lines of >= 4 small components sharing one baseline and spanning the plate;
their digits are grouped into labels by horizontal proximity; every other component whose centre lies between
one label row and the next is given to the label whose centre is nearest in x.  Numbering is sequential from the plate's first number,
so the label count per plate must equal the expected count (checked by the caller)."""
import cv2
import numpy as np


def segment(ink, first_no, frame_pad=40):
    H, W = ink.shape
    n, l, st, cen = cv2.connectedComponentsWithStats(ink, connectivity=8)
    # the plate frame (double rule) is the widest component(s); work inside it
    frames = [k for k in range(1, n) if st[k, 2] > 0.6 * W and st[k, 3] > 0.6 * H]
    if frames:
        fx = max(st[k, 0] for k in frames) + frame_pad; fy = max(st[k, 1] for k in frames) + frame_pad
        fx1 = min(st[k, 0] + st[k, 2] for k in frames) - frame_pad; fy1 = min(st[k, 1] + st[k, 3] for k in frames) - frame_pad
    else:
        fx, fy, fx1, fy1 = 0, 0, W, H
    inside = [k for k in range(1, n) if k not in frames and st[k, 4] >= 6 and st[k, 0] >= fx and st[k, 1] >= fy
              and st[k, 0] + st[k, 2] <= fx1 and st[k, 1] + st[k, 3] <= fy1]
    # label rows: small components (digits) that line up on one baseline, >= 4 per row
    small = sorted([k for k in inside if 18 <= st[k, 3] < 75 and st[k, 2] < 150 and st[k, 4] >= 120],
                   key=lambda k: cen[k][1])
    clusters = []
    for k in small:
        if clusters and cen[k][1] - clusters[-1][-1][1] < 22:
            clusters[-1].append((k, cen[k][1]))
        else:
            clusters.append([(k, cen[k][1])])
    label_rows = []
    for c in clusters:
        ks = [k for k, _ in c]
        if len(ks) < 4:
            continue
        xs = sorted(st[k, 0] for k in ks)
        if xs[-1] - xs[0] < 0.4 * (fx1 - fx):      # a row of numbers spans most of the plate width
            continue
        label_rows.append(ks)
    rows = []
    for ri, ks in enumerate(label_rows):
        ks = sorted(ks, key=lambda k: st[k, 0])
        groups = []
        for k in ks:
            if groups and st[k, 0] - groups[-1]["x1"] < 35:
                g = groups[-1]; g["comps"].append(k); g["x1"] = max(g["x1"], st[k, 0] + st[k, 2])
            else:
                groups.append({"comps": [k], "x0": st[k, 0], "x1": st[k, 0] + st[k, 2], "cy": cen[k][1]})
        top = max(st[k, 1] + st[k, 3] for k in ks)
        bot = (min(st[k, 1] for k in label_rows[ri + 1]) if ri + 1 < len(label_rows) else fy1)
        rows.append({"band": (int(top), int(bot)), "labels": groups, "label_comps": set(ks)})
    # assign mark components
    used = set(k for r in rows for k in r["label_comps"])
    marks = []
    no = first_no
    for ri, r in enumerate(rows):
        a, b = r["band"]
        nxt_top = rows[ri + 1]["band"][0] if ri + 1 < len(rows) else fy1
        labs = r["labels"]
        if not labs:
            continue
        lc = np.array([(g["x0"] + g["x1"]) / 2 for g in labs])
        comp_of = {i: [] for i in range(len(labs))}
        for k in inside:
            if k in used:
                continue
            cy = cen[k][1]
            if not (a - 15 <= cy < b):
                continue
            i = int(np.argmin(np.abs(lc - cen[k][0])))
            comp_of[i].append(k)
        for i, g in enumerate(labs):
            ks = comp_of[i]
            # drop isolated specks (scan dust): tiny components with no other ink of this mark within 60 px
            def near(k, q, d=60):
                return not (st[q, 0] > st[k, 0] + st[k, 2] + d or st[q, 0] + st[q, 2] < st[k, 0] - d or
                            st[q, 1] > st[k, 1] + st[k, 3] + d or st[q, 1] + st[q, 3] < st[k, 1] - d)
            ks = [k for k in ks if st[k, 4] >= 250 or any(near(k, q) for q in ks if q != k)]
            if not ks:
                marks.append({"no": no, "empty": True}); no += 1; continue
            m = np.isin(l, ks).astype(np.uint8)
            m[:a + 3] = 0      # a printed number touching the top of its mark: cut at the label baseline
            ys, xs = np.nonzero(m)
            marks.append({"no": no, "mask": m[ys.min():ys.max() + 1, xs.min():xs.max() + 1],
                          "mask_bbox": [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)],
                          "label_bbox": [int(g["x0"]), int(min(st[q, 1] for q in g["comps"])), int(g["x1"] - g["x0"]),
                                         int(max(st[q, 1] + st[q, 3] for q in g["comps"]) - min(st[q, 1] for q in g["comps"]))],
                          "n_comps": len(ks), "row": ri})
            no += 1
    return marks, rows
