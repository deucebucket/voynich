#!/usr/bin/env python3
"""Line inputs for round 108.

For every ZL line in the line map v1 (ok and weak), every unmapped row (for the full-book reading)
and the 3 test lines missing from the map (round-17 row), cut two inputs from the page darkness:
  v2   ink-derived crop (common108.crop_v2, prereg component LINE)
  r46  round 46's crop rule at the same row (ablation -LINE; v1 on corrected lines)
Also the round-46 published crop's clipping flags for the 257 test lines (v1 as published).

Writes var/round108/in/{v2,r46}/<name>.npy and results108/lines108.json (labels, split, hand, quire,
geometry, clipping flags).
"""
import json
import sys

import numpy as np

import common108 as C

HDR = C.page_headers()
ZL, RF = C.C46.raw_lines(C.C46.ZL), C.C46.raw_lines(C.C46.RF)
L46 = {l["id"]: l for l in json.loads((C.R46 / "lines46.json").read_text())["lines"]}
TEST_IDS = sorted(i for i, l in L46.items() if l["page"] in C.TEST_PAGES and not l["zl_q"] and l["zl"])


def lab(lid):
    if lid not in ZL:
        return None
    z, zk, zq = C.encode(ZL[lid][1])
    r, rk, rq = C.encode(RF[lid][1]) if lid in RF else (None, None, True)
    return dict(zl=z, zl_kinds=zk, zl_q=zq, rf=r, rf_kinds=rk, rf_q=rq, locus=ZL[lid][0])


def do_page(args):
    page, pv = args
    out = []
    try:
        d, ty, th = C.darkness(page, pv["frame"])
    except Exception as e:                                  # listed, not silently dropped
        return [dict(page=page, error=str(e))]
    thr = C.ink_threshold(d)
    pitches = [x["pitch"] for x in pv.get("lines", {}).values()]
    pmed = float(np.median(pitches)) if pitches else 70.0
    items = [(lid, x["cy"], x["pitch"], x["x0"], x["x1"], x["status"], "map") for lid, x in pv.get("lines", {}).items()]
    for r in pv.get("rows_unmapped", []):
        items.append((f"{page}.row{r['row']}", r["cy"], pmed, r["x0"], r["x1"], "unmapped", "row"))
    for lid in TEST_IDS:                                    # test lines missing from the map: round-17 row
        if L46[lid]["page"] == page and lid not in pv.get("lines", {}):
            b = L46[lid]["box"]
            g_x0 = b["c0"] + 0.8 * b["p"]
            g_x1 = b["c1"] - 0.8 * b["p"]
            items.append((lid, b["cy"], b["p"], g_x0, g_x1, "r17", "r17"))
    for lid, cy, p, x0, x1, status, src in items:
        name = lid.replace(".", "_")
        rec = dict(id=lid, name=name, page=page, status=status, src=src, cy=cy, p=p, x0=x0, x1=x1,
                   hand=HDR.get(page, {}).get("H", "?"), quire=HDR.get(page, {}).get("Q", "?"),
                   theta=th, ty=ty)
        if src != "row":
            lb = lab(lid)
            if lb:
                rec.update(lb)
        te = C.text_extent(d, cy, p, x0, x1, thr) if src != "r17" else (x0, x1)
        if te is None:
            te = (x0, x1)
            rec["no_text"] = True
        tx0, tx1 = te
        rec["tx0"], rec["tx1"] = float(tx0), float(tx1)
        a2, i2 = C.crop_v2(d, cy, p, tx0, tx1, thr)
        a1, i1 = C.crop_r46(d, cy, p, tx0, tx1)
        np.save(C.VAR / "in" / "v2" / f"{name}.npy", a2.astype(np.float16))
        np.save(C.VAR / "in" / "r46" / f"{name}.npy", a1.astype(np.float16))
        rec["v2"] = i2
        rec["r46"] = i1
        rec["clip_v2"] = C.clipped(d, cy, p, i2["c0"], i2["c1"], thr)
        rec["clip_r46"] = C.clipped(d, cy, p, i1["c0"], i1["c1"], thr)
        if lid in L46 and lid in TEST_IDS:                  # round-46 published crop (round-17 row)
            b = L46[lid]["box"]
            if C.DARK17.joinpath(f"{page}.npz").exists():
                d17 = np.load(C.DARK17 / f"{page}.npz")["d"]
                rec["clip_pub46"] = C.clipped(d17, b["cy"], b["p"], b["c0"], b["c1"], C.ink_threshold(d17))
        out.append(rec)
    return out


def main():
    m = C.load_map()
    for k in ("v2", "r46"):
        (C.VAR / "in" / k).mkdir(parents=True, exist_ok=True)
    pages = [(p, v) for p, v in m["pages"].items() if v.get("status") == "mapped"]
    if len(sys.argv) > 1:
        pages = [x for x in pages if x[0] in sys.argv[1:]]
    recs, errs = [], []
    for i, pg in enumerate(pages):                       # serial: a process pool hung with cv2 (forkserver)
        for x in do_page(pg):
            (errs if "error" in x else recs).append(x)
        print(i + 1, len(pages), pg[0], flush=True)
    test, val = set(C.TEST_PAGES), set(C.VAL_PAGES)
    for r in recs:
        if r["page"] in test:
            r["split"] = "test" if r["id"] in TEST_IDS else "test_other"
        elif r["page"] in val:
            r["split"] = "val" if r["status"] == "ok" and r.get("zl") and not r.get("zl_q") else "val_other"
        else:
            r["split"] = "train" if r["status"] == "ok" and r.get("zl") and not r.get("zl_q") else "other"
    recs.sort(key=lambda r: (r["page"], r["name"]))
    C.dump(C.RESULTS / "lines108.json", dict(map="data108/line_zl_map.v1.json (= data96v2 @ 390ac553)",
                                              n=len(recs), errors=errs, lines=recs))
    from collections import Counter
    print(Counter(r["split"] for r in recs), "errors", errs)
    print("test ids covered", sum(1 for r in recs if r["split"] == "test"), "of", len(TEST_IDS))


if __name__ == "__main__":
    main()
