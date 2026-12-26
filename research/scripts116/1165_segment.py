#!/usr/bin/env python3
"""Round 116 step 5: the book run of the ink segmenter (prereg section 2), with the weights frozen in
results116/frozen.json by 1166_tune.py.

Per page (resumable, one file per page in var/round116/seg/<page>.json.gz, advancing log):
  own strokes per mapped line (lib116.assign_lines), CTC peaks (1161), per-hand font v3 templates,
  seg116.prepare -> segment_table -> run_dp.
Each segment: frame x0/x1 (ink-trimmed), cut columns, type, top 3, ncc, ptype, cut confidences, conf, polygon
(page px), trace.  No transcription is read here.
Env: PAGES=f1r,f2v (subset), VARIANT=full|noctc|a_only|acd (ablations; default full), OUT=<dir name>.
"""
import gzip
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import lib116 as L  # noqa: E402
import seg116 as S  # noqa: E402

_TCACHE = {}


def templates(hand):
    h = hand if hand in ("1", "2", "3", "4", "5") else None
    if h not in _TCACHE:
        _TCACHE[h] = S.Templates(h)
    return _TCACHE[h]


def variant_weights(w, variant):
    w = dict(w)
    if variant == "a_only":         # stroke-graph cuts + flat segment prior, no templates, no CTC
        w["tm"] = 0.0
        w["wp"] = 0.0
        w["asc"] = 0.0
    elif variant == "acd":
        pass
    return w


def prepare_page(page, lines, meta, peaks_dir=L.VAR / "peaks", only=None):
    """yields (line, P, T, table) for every mapped line on the page."""
    ls = sorted(lines, key=lambda r: r["cy"])
    if not ls:
        return
    st, trace, _J = L.page_strokes(page, ls[0]["theta"], ls[0]["ty"])
    own = L.assign_lines(st, ls)
    pk = {}
    pf = peaks_dir / f"{page}.json"
    if pf.exists():
        pk = json.loads(pf.read_text())
    T = templates(meta.get(page, {}).get("hand", "None"))
    for li, ln in enumerate(ls):
        lid = ln["id"].replace(".", ":")
        if only is not None and lid not in only:
            continue
        strokes = [s for s, o in zip(st, own) if o == li]
        P = S.prepare(ln, strokes, pk.get(lid))
        if P is None:
            yield ln, None, T, None, trace
            continue
        tab = S.segment_table(P, T)
        yield ln, P, T, tab, trace


def segment_line(ln, P, T, tab, w, variant="full", trace=None):
    segs, cache, Sm = tab
    out = S.run_dp(P, T, segs, cache, Sm, variant_weights(w, variant), use_ctc=(variant not in ("noctc", "acd", "a_only")))
    recs = []
    for k, s in enumerate(out):
        x0 = S.to_frame_x(P, s["ia"])
        x1 = S.to_frame_x(P, s["ib"] + 1)
        poly = S.seg_polygon(P, s)
        ppoly = None
        if poly is not None:
            pp = L.to_page(poly, ln["theta"], ln["ty"])
            ppoly = [[round(float(a), 1), round(float(b), 1)] for a, b in pp]
        recs.append(dict(k=k, x0=round(float(x0), 1), x1=round(float(x1), 1), type=L.fold(s["type"]),
                         key=s["type"], top3=[L.fold(t) for t in s["top3"]], ncc=round(s["ncc"], 4),
                         ptype=round(s["ptype"], 4), cut=s["cut"], conf=s["conf"], poly=ppoly, trace=trace))
    return recs


def main():
    fz = L.RES / "frozen.json"
    if not fz.exists():
        sys.exit("frozen.json missing: run 1166_tune.py first")
    frozen = json.loads(fz.read_text())
    w = frozen["weights"]
    variant = os.environ.get("VARIANT", "full")
    outd = L.VAR / os.environ.get("OUT", "seg" if variant == "full" else f"seg_{variant}")
    only_pages = [x for x in os.environ.get("PAGES", "").split(",") if x]
    lines = L.load_lines()
    meta = L.page_meta()
    outd.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    pages = sorted(lines)
    for pi, page in enumerate(pages):
        if only_pages and page not in only_pages:
            continue
        f = outd / f"{page}.json.gz"
        if f.exists():
            continue
        res = []
        n = 0
        for ln, P, T, tab, trace in prepare_page(page, lines[page], meta):
            lid = ln["id"].replace(".", ":")
            if P is None:
                res.append(dict(line=lid, segs=[], note="no own ink"))
                continue
            recs = segment_line(ln, P, T, tab, w, variant, trace)
            n += len(recs)
            res.append(dict(line=lid, p=ln["p"], cy=ln["cy"], theta=ln["theta"], ty=ln["ty"], xh=P["xh"] / P["k"],
                            trace=trace, segs=recs))
        tmp = f.with_suffix(".tmp")
        with gzip.open(tmp, "wt") as fh:
            json.dump(res, fh, separators=(",", ":"))
        tmp.replace(f)
        L.log(f"1165_segment_{variant}", f"{page} {len(res)} lines {n} segments ({pi + 1}/{len(pages)}, "
              f"{time.time() - t0:.0f}s)")
    L.log(f"1165_segment_{variant}", "DONE")


if __name__ == "__main__":
    main()
