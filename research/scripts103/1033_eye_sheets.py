#!/usr/bin/env python3
"""Round 103 eye validation: a seeded sample of traced bars (>= 30 test set, >= 20 reference),
drawn on their line crops: word blobs (blue ticks), glyph boxes (grey), the gallows box (green),
the traced leg (yellow) and bar end xr (red).  Writes results103/eye/sheet_NN.png and
results103/eye/sample.json (case ids in sheet order).  The eye verdicts are typed into
results103/eye_validation.json by hand afterwards."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np, cv2

OUT = c.RES / "eye"
OUT.mkdir(exist_ok=True)


def line_img(dark, l, b, extra=5.0):
    p = l["p"]
    r0, r1 = int(l["cy"] - 2.0 * p), int(l["cy"] + 0.7 * p)
    x0 = int(max(0, b["xa"] - 1.0 * p))
    x1 = int(min(dark.shape[1], max(b["xr"], b["xb"]) + extra * p))
    im = cv2.cvtColor(255 - dark[r0:r1, x0:x1], cv2.COLOR_GRAY2BGR)
    for w in l["glyphs"]:
        for xa, xb in w:
            cv2.rectangle(im, (int(xa - x0), int(l["cy"] - 0.25 * p - r0)), (int(xb - x0), int(l["cy"] + 0.25 * p - r0)), (170, 170, 170), 1)
    for a, bb in l["blobs"]:
        for x in (a, bb):
            cv2.line(im, (int(x - x0), r1 - r0 - 8), (int(x - x0), r1 - r0 - 1), (255, 0, 0), 2)
    cv2.rectangle(im, (int(b["xa"] - x0), int(l["cy"] - 0.25 * p - r0)), (int(b["xb"] - x0), int(l["cy"] + 0.25 * p - r0)), (0, 160, 0), 2)
    cv2.line(im, (int(b["leg"] - x0), 0), (int(b["leg"] - x0), 10), (0, 200, 255), 3)
    cv2.line(im, (int(b["xr"] - x0), 0), (int(b["xr"] - x0), r1 - r0), (0, 0, 255), 1)
    return im


def main():
    rng = np.random.default_rng(c.SEED + 1)
    L = c.jload("measure.json")["lines"]
    cases = [(li, bi) for li, l in enumerate(L) if l["tier"] == "count" for bi, b in enumerate(l["bars"]) if b["traced"]]
    test = [x for x in cases if L[x[0]]["bars"][x[1]]["type"] in c.TEST]
    ref = [x for x in cases if L[x[0]]["bars"][x[1]]["type"] in c.REF]
    pick = [test[i] for i in rng.choice(len(test), 32, replace=False)] + [ref[i] for i in rng.choice(len(ref), 22, replace=False)]
    rng.shuffle(pick)
    m17 = json.loads((c.BASE / "results17" / "measure.json").read_text())["pages"]
    PT = c.G.page_table()
    darks, sample = {}, []
    for n0 in range(0, len(pick), 9):
        rows = []
        for k, (li, bi) in enumerate(pick[n0:n0 + 9]):
            l, b = L[li], L[li]["bars"][bi]
            if l["page"] not in darks:
                darks[l["page"]] = c.G.darkness_for(l["page"], PT[l["page"]], m17[l["page"]]["theta"])[0]
            im = line_img(darks[l["page"]], l, b)
            s = 1100 / im.shape[1] if im.shape[1] > 1100 else 1.0
            im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)))
            cid = n0 + k + 1
            lab = np.full((22, 1100, 3), 255, np.uint8)
            cov = [u for w in l["units"] for u in w]
            cv2.putText(lab, f"#{cid} {l['line_id']} {b['type']} w{b['w']}: {' '.join(l['words'][b['w']:b['w'] + 4])}", (4, 16),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            pad = np.full((im.shape[0], 1100 - im.shape[1], 3), 255, np.uint8)
            rows += [lab, np.hstack([im, pad])]
            sample.append(dict(id=cid, li=li, bi=bi, line_id=l["line_id"], type=b["type"], w=b["w"], i=b["i"]))
        cv2.imwrite(str(OUT / f"sheet_{n0 // 9 + 1:02d}.png"), np.vstack(rows))
    (OUT / "sample.json").write_text(json.dumps(sample, indent=1))
    print(len(sample), "cases")


if __name__ == "__main__":
    main()
