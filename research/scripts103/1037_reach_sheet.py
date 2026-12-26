#!/usr/bin/env python3
"""Round 103 figure: contact sheet of the longest traced reaches (p, f, cph, cfh; all tiers) with
what lies under them (glyph boxes left of the bar end, transcription units).  The red line is the
traced bar end; the blue tick the leg.  Writes results103/reach_sheet.png and reach_sheet.json.
The automatic trace failed the eye gate (see eye_validation.json); each row says so."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np, cv2

N = 24
W = 1200


def main():
    L = c.jload("measure.json")["lines"]
    rows = []
    for l in L:
        gl = [b for w in l["glyphs"] for b in w]
        us = [u for w in l["units"][:l["nv"]] for u in w]
        for b in l["bars"]:
            if b["traced"] and b["type"] in c.TEST:
                O = (b["xr"] - b["xb"]) / l["p"]
                cov = [us[j] for j, (a, z) in enumerate(gl) if j != b["k"] and (a + z) / 2 > b["xb"] and (a + z) / 2 <= b["xr"]]
                rows.append(dict(l=l, b=b, O=O, cov=cov))
    rows.sort(key=lambda r: -r["O"])
    rows = rows[:N]
    m17 = json.loads((c.BASE / "results17" / "measure.json").read_text())["pages"]
    PT = c.G.page_table()
    darks, tiles, meta = {}, [], []
    for r in rows:
        l, b = r["l"], r["b"]
        if l["page"] not in darks:
            darks.clear()
            darks[l["page"]] = c.G.darkness_for(l["page"], PT[l["page"]], m17[l["page"]]["theta"])[0]
        d = darks[l["page"]]
        p = l["p"]
        r0, r1 = int(max(0, l["cy"] - 2.2 * p)), int(l["cy"] + 0.7 * p)
        x0, x1 = int(max(0, b["leg"] - 0.8 * p)), int(min(d.shape[1], b["xr"] + 1.5 * p))
        im = cv2.cvtColor(255 - d[r0:r1, x0:x1], cv2.COLOR_GRAY2BGR)
        cv2.line(im, (int(b["xr"] - x0), 0), (int(b["xr"] - x0), im.shape[0]), (0, 0, 255), 2)
        cv2.line(im, (int(b["leg"] - x0), im.shape[0] - 10), (int(b["leg"] - x0), im.shape[0]), (255, 0, 0), 3)
        s = min(1.5, (W / 2 - 10) / im.shape[1], 210 / im.shape[0])
        im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)))
        txt = f"{l['line_id']} {b['type']} reach {r['O']:.2f} lh | word {l['words'][b['w']]} | under: {''.join(r['cov']) or '-'}"
        lab = np.full((22, W // 2, 3), 255, np.uint8)
        cv2.putText(lab, txt[:70], (3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
        tile = np.full((22 + 212, W // 2, 3), 255, np.uint8)
        tile[:22] = lab
        h = min(212, im.shape[0]); w = min(W // 2, im.shape[1])
        tile[22:22 + h, :w] = im[:h, :w]
        tiles.append(tile)
        meta.append(dict(line_id=l["line_id"], type=b["type"], reach_lh=r["O"], word=l["words"][b["w"]], under="".join(r["cov"]),
                         clipped=b["clipped"], tier=l["tier"]))
    grid = [np.hstack(tiles[i:i + 2]) if i + 1 < len(tiles) else np.hstack([tiles[i], np.full_like(tiles[i], 255)]) for i in range(0, len(tiles), 2)]
    head = np.full((40, W, 3), 255, np.uint8)
    cv2.putText(head, "Round 103: longest traced gallows reaches (p f cph cfh). Red = traced bar end, blue = leg. Automatic trace: eye gate failed (74%), check by eye.",
                (5, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.imwrite(str(c.RES / "reach_sheet.png"), np.vstack([head] + grid))
    c.jdump(meta, "reach_sheet.json")
    print(len(meta))


if __name__ == "__main__":
    main()
