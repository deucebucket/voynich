#!/usr/bin/env python3
"""Round 103 section 6: crops for the leg-landing census.
Long-bar p / f / cph / cfh: the union of (a) round-103 traced bars with overhang >= 1.0 line heights and
(b) round-17 paragraph-start strokes of p / f with length >= 1.0 (round 17 traced these with the
first-word rule on all mapped lines).  Split gallows come from 1035 (results103/split).
Writes results103/landing/crops/L###.png, results103/landing/cases.json and blind sheets
results103/landing/blind_NN.png (case id only, no transcription)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np, cv2

OUT = c.RES / "landing"
(OUT / "crops").mkdir(parents=True, exist_ok=True)


def main():
    m17 = json.loads((c.BASE / "results17" / "measure.json").read_text())
    pages = m17["pages"]
    cand = []
    for l in c.jload("measure.json")["lines"]:
        for b in l["bars"]:
            if b["traced"] and b["type"] in c.TEST and (b["xr"] - b["xb"]) / l["p"] >= 1.0:
                cand.append(dict(src="r103", page=l["page"], line_id=l["line_id"], type=b["type"], leg=b["leg"], xr=b["xr"],
                                 cy=l["cy"], p=l["p"], word=l["words"][b["w"]], w=b["w"], hd=l["hd"], se=l["se"],
                                 L=(b["xr"] - b["leg"]) / l["p"]))
    for r in m17["records"]:
        s = r.get("stroke")
        if not s or r["gallows"] not in ("p", "f"):
            continue
        Lr = (s["xr"] - s["leg"]) / r["p"]
        if Lr < 1.0:
            continue
        g = r["geo"]
        leg, xr = s["leg"] + g["c0"], s["xr"] + g["c0"]
        if any(x["line_id"] == r["line_id"] and abs(x["leg"] - leg) < 0.5 * r["p"] for x in cand):
            continue
        cand.append(dict(src="r17", page=r["page"], line_id=r["line_id"], type=r["gallows"], leg=leg, xr=xr,
                         cy=g["cy"] + g["r0"], p=r["p"], word=r["words"][0], w=0, hd=r["hd"], se=r["se"], L=Lr))
    cand.sort(key=lambda x: (x["page"], x["line_id"], x["leg"]))
    PT = c.G.page_table()
    darks = {}
    for i, x in enumerate(cand):
        x["id"] = f"L{i + 1:03d}"
        if x["page"] not in darks:
            darks.clear()
            darks[x["page"]] = c.G.darkness_for(x["page"], PT[x["page"]], pages[x["page"]]["theta"])[0]
        d = darks[x["page"]]
        p = x["p"]
        r0, r1 = int(max(0, x["cy"] - 2.4 * p)), int(x["cy"] + 0.7 * p)
        c0, c1 = int(max(0, x["leg"] - 1.0 * p)), int(min(d.shape[1], x["xr"] + 1.2 * p))
        im = 255 - d[r0:r1, c0:c1]
        x["crop_box"] = [c0, r0, c1, r1]
        cv2.imwrite(str(OUT / "crops" / f"{x['id']}.png"), im)
    (OUT / "cases.json").write_text(json.dumps(cand, indent=1))
    # blind sheets: 8 per sheet, id only
    for n0 in range(0, len(cand), 8):
        rows = []
        for x in cand[n0:n0 + 8]:
            im = cv2.imread(str(OUT / "crops" / f"{x['id']}.png"))
            s = min(2.0, 1000 / im.shape[1])
            im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)))
            lab = np.full((24, 1000, 3), 255, np.uint8)
            cv2.putText(lab, x["id"], (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2)
            rows += [lab, np.hstack([im, np.full((im.shape[0], 1000 - im.shape[1], 3), 255, np.uint8)])]
        cv2.imwrite(str(OUT / f"blind_{n0 // 8 + 1:02d}.png"), np.vstack(rows))
    print(len(cand), "long-bar cases")


if __name__ == "__main__":
    main()
