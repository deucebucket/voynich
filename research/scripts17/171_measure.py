#!/usr/bin/env python3
"""Stage 1: map lines, build the full-resolution darkness cache, measure every mapped running-text
line (paragraph starts and, as a baseline, all other lines).  Writes results17/measure.json.
No hit is scored here."""
import sys, json, pathlib, collections, multiprocessing as mp
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gallows17 import config as C, transcript as T, pagegeom as G, measure as M

PL = RL = PT = None


def init():
    global PL, RL, PT
    PL, RL, PT = T.page_lines(), T.running_lines(), G.page_table()


def measure_page(label, det, spans, mode):
    dark, ty = G.darkness_for(label, PT[label], det["theta"])
    out = []
    for ti, tl in enumerate(PL[label]):
        d = RL.get(tl["line_id"])
        geo = G.line_geometry(det, spans, ti, ty)
        if d is None or geo is None:
            continue
        crop, g = M.crop_line(dark, geo)
        rec, _ = M.measure(crop, g, d["units"])
        rec.update(page=label, line_id=tl["line_id"], tidx=ti, mode=mode, pi=d["pi"], brk=d["brk"],
                   hd=d["hd"], cu=d["cu"], se=d["se"], par=d["par"], words=d["words"], units=d["units"],
                   sa=d["sa"], geo={k: (float(v) if not isinstance(v, bool) else v) for k, v in g.items()},
                   n_drawing_breaks=len(tl["drawing_breaks"]))
        out.append(rec)
    return out


def job(label):
    if label not in PL or not all(x["line_type"] == "paragraph" for x in PL[label]):
        return label, None, []
    cands = G.candidates(label, PT[label], len(PL[label]))
    if not cands:
        return label, dict(mode="none"), []
    best = None
    for setting, det, spans in cands[:3]:
        recs = measure_page(label, det, spans, "strict" if setting == G.GRID[0] else "grid")
        sc = G.mapping_score([r["n_blobs"] for r in recs], [r["n_words"] for r in recs])
        if setting == G.GRID[0]:
            best = (setting, det, recs, sc)
            break                                              # the round-16 rule: accepted as is
        better = sc["rho"] is not None and len(recs) >= C.MAP_MIN_LINES and sc["rho"] >= C.MAP_RHO and all(
            x is None or x < sc["rho"] for x in sc["rho_shift"])
        if better and (best is None or sc["rho"] > best[3]["rho"]):
            best = (setting, det, recs, sc)
    if best is None:
        return label, dict(mode="rejected", n_candidates=len(cands)), []
    setting, det, recs, sc = best
    G.darkness_for(label, PT[label], det["theta"])            # leave the cache at the chosen angle
    info = dict(mode=recs[0]["mode"] if recs else "strict", setting=list(setting), n_lines=len(PL[label]),
                theta=det["theta"], pitch=det["pitch"], score=sc)
    return label, info, [r for r in recs if not r["brk"]]


def main():
    C.CACHE.mkdir(parents=True, exist_ok=True)
    init()
    labels = list(PT)
    with mp.Pool(C.N_WORKERS, initializer=init) as pool:
        res = pool.map(job, labels, chunksize=2)
    pages = {l: i for l, i, _ in res if i}
    recs = [r for _, _, rs in res for r in rs]
    (C.RESULTS / "measure.json").write_text(json.dumps(dict(pages=pages, records=recs)))
    pi = [r for r in recs if r["pi"]]
    print("pages", collections.Counter(i["mode"] for i in pages.values()))
    print("lines measured", len(recs), "paragraph starts", len(pi),
          "tiers", collections.Counter(str(r["tier"]) for r in pi),
          "with stroke", sum(r["stroke"] is not None for r in pi),
          "tier count with stroke", sum(r["tier"] == "count" and r["stroke"] is not None for r in pi))
    print("all lines by tier", collections.Counter(str(r["tier"]) for r in recs))


if __name__ == "__main__":
    main()
