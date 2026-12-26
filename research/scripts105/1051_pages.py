#!/usr/bin/env python3
"""Round 105: rows and row-to-line records for every Voynich page of the stroketrace run, and for the
CATMuS control pseudo-pages (prereg 'Common instrument' steps 1-3 and 7, deviation D1 shift check).

Voynich manifest pages: manifest geometry rows, plus (a) the off-by-k shift check (round-46 finding)
and (b) the tracked pipeline run on the same page for the mapping check G4.
Tracked pages: rows rebuilt from the trace and mapped by length + spacing.
-> results105/work/pages/<pid>.json (checkpoint per page), log results105/work/run1051_log.txt
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import sys
import time
import pathlib
from multiprocessing import Pool

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib105 as X  # noqa: E402

OUT = X.RES / "work" / "pages"
CTL = X.RES / "work" / "ctl"
_S = {}


def setup():
    tok = X.L.load_corpus("voynich_running", version="10b")
    _S["TL"] = X.transcription_lines([t for t in tok if t.get("lt") == "paragraph"])


def job_voy(pid):
    out = OUT / f"{pid}.json"
    if out.exists():
        return pid, "skip", 0.0
    if not _S:
        setup()
    t0 = time.time()
    d = json.loads((X.ST_PAGES / f"{pid}.json").read_text())
    g = d["geometry"]
    tl = [t for t in _S["TL"][pid] if not t["brk"]]
    hd = tl[-1]["hd"] if tl else None
    W = X.font_widths(hd)
    res = {"pid": pid, "kind": "voynich", "source": g["source"], "hd": hd, "se": tl[-1]["se"] if tl else None,
           "cu": tl[-1]["cu"] if tl else None, "n_tlines": len(tl)}
    if g["source"] == "manifest":
        rows = X.manifest_rows(d["strokes"], g)
        res["shift"] = {str(k): v for k, v in X.shift_check(rows, tl, W).items()}
        exp_ = {t["ln"].split(":")[1]: sum(X.unit_width(u, W) for u in t["units"]) for t in tl}
        import numpy as np
        rat = [np.log(rows[l]["ink"] / exp_[l]) for l in rows if l in exp_ and exp_[l] > 0]
        s0 = float(np.median(rat)) if rat else 0.0
        tlid = {t["ln"].split(":")[1]: t for t in tl}
        res["lines"] = [dict(X._line_rec(rows[l], tlid[l], float(np.log(rows[l]["ink"] / exp_[l]) - s0)))
                        for l in rows if l in tlid and exp_.get(l, 0) > 0]
        # G4: the tracked pipeline on the same page, compared with the manifest centres
        pr, recs = X.tracked_lines(d["strokes"], g, tl, W)
        cyl = {str(l["id"]): l for l in g["lines"]}
        ok = bad = 0
        for r in recs:
            lid = r["ln"].split(":")[1]
            if lid in cyl:
                if abs(cyl[lid]["cy"] - r["cy"]) < 0.5 * cyl[lid]["pitch"]:
                    ok += 1
                else:
                    bad += 1
        res["map_check"] = {"ok": ok, "bad": bad, "n_rows": len(pr["rows"]) if pr else 0}
    else:
        pr, recs = X.tracked_lines(d["strokes"], g, tl, W)
        res["pitch"] = pr["pitch"] if pr else None
        res["n_rows"] = len(pr["rows"]) if pr else 0
        res["lines"] = recs
    res["seconds"] = round(time.time() - t0, 1)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(res))
    tmp.rename(out)
    return pid, "ok", time.time() - t0


def job_ctl(pid):
    out = OUT / f"ctl__{pid}.json"
    if out.exists():
        return pid, "skip", 0.0
    t0 = time.time()
    meta = json.loads((CTL / f"{pid}.meta.json").read_text())
    d = json.loads((CTL / f"{pid}.json").read_text())
    tl = []
    for ln in meta["lines"]:
        if len(ln["units"]) < 2:
            continue
        labs = ["S" if ln["widx"][i + 1] != ln["widx"][i] else "N" for i in range(len(ln["units"]) - 1)]
        tl.append({"ln": f"{pid}:{ln['ln']}", "units": ln["units"], "labs": labs, "widx": ln["widx"]})
    pr, recs = X.tracked_lines(d["strokes"], meta["geometry"], tl, {})
    # mapping check against the known placement
    cyl = {f"{pid}:{l['id']}": l for l in meta["geometry"]["lines"]}
    ok = sum(abs(cyl[r["ln"]]["cy"] - r["cy"]) < 0.5 * cyl[r["ln"]]["pitch"] for r in recs)
    res = {"pid": pid, "kind": meta["kind"], "set": meta["set"], "source": "tracked", "hd": None,
           "se": meta["script"], "language": meta["language"], "century": meta["century"],
           "shelfmark": meta["shelfmark"], "n_tlines": len(tl), "lines": recs,
           "map_check": {"ok": int(ok), "bad": len(recs) - int(ok), "n_rows": len(pr["rows"]) if pr else 0},
           "tlines": tl, "seconds": round(time.time() - t0, 1)}
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, ensure_ascii=False))
    tmp.rename(out)
    return pid, "ok", time.time() - t0


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tok = X.L.load_corpus("voynich_running", version="10b")
    pages = sorted({t["pg"] for t in tok if t.get("lt") == "paragraph"})
    voy = [p for p in pages if (X.ST_PAGES / f"{p}.json").exists()]
    ctl = json.loads((CTL / "index.json").read_text())
    jobs = [("c", p) for p in ctl] + [("v", p) for p in voy]
    print(f"{len(voy)} Voynich pages, {len(ctl)} control pages", flush=True)
    t0 = time.time()
    with Pool(2) as pool:
        for k, (pid, st, dt) in enumerate(pool.imap_unordered(run, jobs)):
            print(f"{k + 1}/{len(jobs)} {pid} {st} {dt:.0f}s (elapsed {time.time() - t0:.0f}s)", flush=True)


def run(j):
    try:
        return job_ctl(j[1]) if j[0] == "c" else job_voy(j[1])
    except Exception as e:  # noqa: BLE001
        import traceback
        return j[1], "error " + traceback.format_exc()[-400:], 0.0


if __name__ == "__main__":
    main()
