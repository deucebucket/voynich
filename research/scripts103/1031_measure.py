#!/usr/bin/env python3
"""Round 103 stage 1: trace the top structure of every gallows on the round-17 mapped lines
(tier 'count'; tier 'prefix' words kept as a sensitivity set) with corpus-10b units.
Writes results103/measure.json: one record per line (glyph boxes, word blobs, meta) with a list of
gallows bars.  Coordinates are page pixels of the deskewed round-17 darkness map."""
import sys, json, pathlib, collections, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common103 as c
import numpy as np

RL = None


def init():
    global RL
    RL = c.running_lines_10b()


def page_geo(rec):
    g = rec["geo"]
    return dict(cy=g["cy"] + g["r0"], p=g["p"], x0=g["x0"] + g["c0"], x1=g["x1"] + g["c0"], top=g["top"])


def asc_after(units_flat, boxes_flat, k, xa, xb, p):
    n = 0
    for j in range(k + 1, len(units_flat)):
        if boxes_flat[j][0] > xb + 3 * p:
            break
        if units_flat[j] in c.ASC:
            n += 1
    return n


def do_line(dark, rec):
    d = RL.get(rec["line_id"])
    if d is None:
        return None
    units = d["units"]
    nv = len(units) if rec["tier"] == "count" else rec["n_valid"]
    if rec["tier"] == "count" and len(units) != rec["n_words"]:
        return None
    crop, g = c.M.crop_line(dark, page_geo(rec))
    p, cy = g["p"], g["cy"]
    ink, thr = c.M.ink_of(crop, g)
    blobs = c.W.word_blobs(ink, cy, p, g["x0"], g["x1"], gap=rec["seg"]["gap"])
    if rec["tier"] == "count" and len(blobs) != len(units):
        return None
    if len(blobs) < nv:
        return None
    gl, how = [], []
    for (a, b), u in zip(blobs[:nv], units[:nv]):
        bd, h = c.W.glyph_bounds(ink, cy, p, a, b, u)
        gl.append([list(e) for e in bd]); how.append(h)
    uf = [u for w in units[:nv] for u in w]
    bf = [b for w in gl for b in w]
    wid = [wi for wi, w in enumerate(units[:nv]) for _ in w]
    bars = []
    k = -1
    for wi, w in enumerate(units[:nv]):
        for gi, u in enumerate(w):
            k += 1
            if u not in c.GALL:
                continue
            xa, xb = gl[wi][gi]
            st = c.trace(ink, cy, p, xa - 0.15 * p, xb + 0.05 * p, top=g.get("top", False))
            st0 = c.S.top_stroke(ink, cy, p, xa - 0.15 * p, xb + 0.05 * p, top_line=g.get("top", False), chain=False,
                                 allow_floating=False)
            b = dict(w=wi, i=gi, k=k, type=u, xa=float(xa), xb=float(xb), traced=st is not None,
                     asc_next3=asc_after(uf, bf, k, xa, xb, p))
            if st is not None:
                b.update(leg=float(st["leg"]), xr=float(st["xr"]), xr_nochain=float(st0["xr"]) if st0 else None,
                         height=float(st["height"]) / p, clipped=bool(st["clipped"]), end_form=st["end_form"],
                         n_legs=int(st["n_legs"]), floating=bool(st.get("floating", False)),
                         **c.M.context(crop, ink, st, g))
            bars.append(b)
    col = lambda v: float(v + g["c0"])
    out = dict(page=rec["page"], line_id=rec["line_id"], tier=rec["tier"], nv=nv, tidx=rec["tidx"],
               p=float(p), cy=float(cy + g["r0"]), x0=col(g["x0"]), x1=col(g["x1"]), top=bool(g.get("top", False)),
               c0=int(g["c0"]), r0=int(g["r0"]), hd=d["hd"], cu=d["cu"], se=d["se"], par=d["par"], first=d["first"],
               words=d["words"], units=units, blobs=[[col(a), col(b)] for a, b in blobs],
               glyphs=[[[col(x), col(y)] for x, y in w] for w in gl], glyph_how=how, wid=wid,
               mean_glyph_w=float(np.mean([y - x for x, y in bf]) / p) if bf else None)
    for b in bars:
        for key in ("xa", "xb", "leg", "xr", "xr_nochain"):
            if b.get(key) is not None:
                b[key] = col(b[key])
    out["bars"] = bars
    return out


def job(args):
    page, recs = args
    pt = PT[page]
    th = PAGES[page]["theta"]
    dark, ty = c.G.darkness_for(page, pt, th)
    return [x for x in (do_line(dark, r) for r in recs) if x is not None]


PT = PAGES = None


def init2():
    global PT, PAGES
    init()
    PT = c.G.page_table()
    PAGES = json.loads((c.BASE / "results17" / "measure.json").read_text())["pages"]


def main():
    m = json.loads((c.BASE / "results17" / "measure.json").read_text())
    by = collections.defaultdict(list)
    for r in m["records"]:
        if r["tier"] in ("count", "prefix"):
            by[r["page"]].append(r)
    with mp.Pool(2, initializer=init2) as pool:
        res = pool.map(job, sorted(by.items()), chunksize=1)
    lines = [l for rs in res for l in rs]
    c.jdump(dict(lines=lines), "measure.json")
    cnt = collections.Counter((l["tier"], b["type"], b["traced"]) for l in lines for b in l["bars"])
    print(len(lines), "lines"); print(sorted(cnt.items()))


if __name__ == "__main__":
    main()
