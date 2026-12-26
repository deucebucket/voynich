#!/usr/bin/env python3
"""Font QA step 2: cut manuscript instances of every EVA unit from the page photographs.

Pool: round 112's clean pool (data112/clean_pool.json), best first, at most CAP per unit and hand.  A unit with
fewer than RARE_MIN clean instances also gets every other round-112 instance of it (any label), carried with its
label so the sheets show it but the score uses clean ones only.  Paragraph-initial gallows (word 0 of a
paragraph's first line) are tagged for the para_* alternates.  Each page also gets up to 20 clean 'o' crops for its
x-height (median own-ink height of 'o').

Every crop is seen through the workshop's CLAHE clip 2.5 view (fq_common.clahe_view) and kept raw as well.
Output (not in git): var/fontqa_work/crops/<unit>.npz.  CPU only, <= 4 workers.
"""
import collections
import json
import os
import multiprocessing as mp
import sys
import pathlib

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

CAP = 90
RARE_MIN = 12
THIN = 40
WORKERS = 4


def plan():
    pool = json.loads((K.BASE / "data112" / "clean_pool.json").read_text())["pool"]
    para_lines = set()
    for line in open(K.BASE / "data" / "eva_words.jsonl"):
        r = json.loads(line)
        if r.get("line_in_paragraph") == 1:
            para_lines.add(r["line_id"])
    meta = {}
    by_unit = collections.defaultdict(list)
    for r in K.iter_glyph_instances():
        meta[r["id"]] = r
        by_unit[r["eva"]].append(r)
    jobs = collections.defaultdict(list)
    counts = {}
    for u, hands in pool.items():
        n_clean = sum(len(v) for v in hands.values())
        got = 0
        for h, rs in hands.items():
            for r in rs[:CAP]:
                m = meta.get(r["id"], {})
                jobs[r["page"]].append(dict(unit=u, id=r["id"], page=r["page"], line=r["line"], hand=h,
                                            box=r["box_page"], label="CLEAN", clean=True,
                                            para=bool(m.get("word_index") == 0 and m.get("word_pos") == 0 and
                                                      _zl_line(r["line"]) in para_lines)))
                got += 1
        counts[u] = dict(clean=n_clean, cut=got)
    # paragraph-initial gallows beyond the cap (all clean ones)
    seen = {j["id"] for v in jobs.values() for j in v}
    for u in "kptf":
        for r in by_unit.get(u, []):
            if r["id"] in seen or not r["clean"]:
                continue
            if r.get("word_index") == 0 and r.get("word_pos") == 0 and _zl_line(r["line"]) in para_lines:
                jobs[r["page"]].append(dict(unit=u, id=r["id"], page=r["page"], line=r["line"], hand=str(r["hand"]),
                                            box=r["box_page"], label="CLEAN", clean=True, para=True))
                seen.add(r["id"])
    # rare units: every instance, labelled
    for u, rs in by_unit.items():
        n_clean = sum(1 for r in rs if r["clean"])
        if n_clean >= RARE_MIN:
            continue
        for r in rs:
            if r["id"] in seen:
                continue
            jobs[r["page"]].append(dict(unit=u, id=r["id"], page=r["page"], line=r["line"], hand=str(r["hand"]),
                                        box=r["box_page"], label=r["primary"], clean=bool(r["clean"]), para=False))
            seen.add(r["id"])
        counts.setdefault(u, dict(clean=n_clean, cut=0))
        counts[u]["all"] = len(rs)
    # thin clean pools (gallows p / f, rare benches): add instances labelled MERGED only (joined to a neighbour),
    # cut to their own box by fq_common.own_ink; the QA medoid step then drops the ones that hold two glyphs
    for u, rs in by_unit.items():
        n_clean = sum(1 for r in rs if r["clean"])
        if n_clean >= THIN or n_clean < 1 and len(rs) < RARE_MIN:
            continue
        per = collections.Counter()
        for r in rs:
            if r["id"] in seen or r["primary"] != "MERGED" or per[str(r["hand"])] >= CAP:
                continue
            per[str(r["hand"])] += 1
            jobs[r["page"]].append(dict(unit=u, id=r["id"], page=r["page"], line=r["line"], hand=str(r["hand"]),
                                        box=r["box_page"], label="MERGED", clean=False,
                                        para=bool(r.get("word_index") == 0 and r.get("word_pos") == 0 and r["line"] in para_lines)))
            seen.add(r["id"])
    only = set(filter(None, os.environ.get("FQ_UNITS", "").split(",")))
    if only:
        jobs = {p: [j for j in v if j["unit"] in only] for p, v in jobs.items()}
        jobs = {p: v for p, v in jobs.items() if v}
    # x-height probes
    for page in list(jobs):
        os_ = [r for r in by_unit.get("o", []) if r["page"] == page and r["clean"]][:20]
        for r in os_:
            jobs[page].append(dict(unit="__xh", id=r["id"], page=page, line=r["line"], hand=str(r["hand"]),
                                   box=r["box_page"], label="CLEAN", clean=True, para=False))
    return jobs, counts


def _zl_line(line):
    # round-112 lines and eva_words line_id share the f43v:10 form
    return line


def page_job(args):
    page, items = args
    cv2.setNumThreads(1)
    idx = K.image_index()
    p = idx.get(page)
    if p is None:
        return page, [], None
    gray = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    flat = K.flat_view(gray)
    cl = K.clahe_view(flat)
    xs = []
    for it in items:
        if it["unit"] != "__xh":
            continue
        c = K.cut_instance(gray, flat, cl, it["box"], pad=0.5 * (it["box"][3] - it["box"][1]))
        ys = np.nonzero(c["ink"].any(1))[0]
        if len(ys) >= 4:
            xs.append(ys.max() - ys.min() + 1)
    xh = float(np.median(xs)) if len(xs) >= 3 else None
    out = []
    for it in items:
        if it["unit"] == "__xh":
            continue
        b = it["box"]
        h = b[3] - b[1]
        c = K.cut_instance(gray, flat, cl, b, pad=0.7 * max(h, b[2] - b[0]))
        if not c["ink"].any():
            continue
        ys, xs_ = np.nonzero(c["ink"])
        H, W = c["ink"].shape
        clipped = bool(ys.min() <= 1 or ys.max() >= H - 2 or xs_.min() <= 1 or xs_.max() >= W - 2)
        out.append(dict(it, raw=c["raw"], clahe=c["clahe"], ink=c["ink"], box_crop=c["box"],
                        origin=c["origin"], foreign=c["foreign"], joined=c["joined"], clipped=clipped, xh_page=xh))
    return page, out, xh


def main():
    jobs, counts = plan()
    print("pages", len(jobs), "crops", sum(len(v) for v in jobs.values()), flush=True)
    by = collections.defaultdict(list)
    xh_pages = {}
    with mp.Pool(WORKERS) as pool:
        for i, (page, out, xh) in enumerate(pool.imap_unordered(page_job, sorted(jobs.items()), chunksize=1)):
            xh_pages[page] = xh
            for r in out:
                by[r["unit"]].append(r)
            if i % 20 == 0:
                print(i, page, xh, flush=True)
    allx = [v for v in xh_pages.values() if v]
    gx = float(np.median(allx))
    (K.WORK / "crops").mkdir(parents=True, exist_ok=True)
    for u, rs in by.items():
        for r in rs:
            r["xh"] = r["xh_page"] or gx
        arr = np.empty(len(rs), object)
        arr[:] = rs
        np.savez_compressed(K.WORK / "crops" / f"{K.unit_slug(u)}.npz", items=arr)
    tagp = os.environ.get("FQ_UNITS", "").replace(",", "_")
    K.dump(K.WORK / "crops" / (f"plan_{tagp}.json" if tagp else "plan.json"), dict(counts=counts, xh_pages=xh_pages, xh_global=gx,
                                                 got={u: len(v) for u, v in by.items()}))
    print("done", {u: len(v) for u, v in sorted(by.items(), key=lambda kv: -len(kv[1]))})


if __name__ == "__main__":
    main()
