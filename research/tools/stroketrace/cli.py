"""python3 -m tools.stroketrace.cli run --images DIR --out DIR [options]   (resumable)

Traces every page image in DIR (files NNNN-<page id>.jpg) and writes, per page:
  OUT/pages/<page>.json   strokes (centreline points, widths, line/glyph, cross-line flags, origin,
                          pen direction, confidence), junctions, line geometry used, interline joins
  OUT/svg/<page>.svg      centreline Beziers with stroke width, coloured by class
  OUT/overlay/<page>.json workshop overlay layer (tools/workshop_sync 'overlays' group)
and OUT/run_summary.json. A page whose output exists with the same parameter hash is skipped.
CPU only; at most --workers processes (default 3), each single-threaded.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import cv2
from PIL import Image

Image.MAX_IMAGE_PIXELS = 200_000_000
cv2.setNumThreads(1)

from . import enhance, export, geometry, lines as LN, trace as T  # noqa: E402

VERSION = "stroketrace-v1"
CODE_REV = 2          # bump when tracing code changes results (re-traces every page)
SKIP = re.compile(r"(cover|flyleaf|head|tail|fore-edge|spine)")


def page_id(fname):
    return re.sub(r"^\d+-", "", Path(fname).stem)


def params_hash(a, model):
    h = hashlib.sha256(json.dumps(dict(v=VERSION, rev=CODE_REV, prm=T.DEFAULTS, method=a.method, model=model,
                                       tile=a.tile), sort_keys=True).encode()).hexdigest()
    return h[:16]


def legend(geo, method):
    return ("Ink trace (" + VERSION + "): centrelines of the ink found by the multi-contrast ensemble ("
            + method + "). Red: text stroke; magenta: stroke crossing into another text line (tap for the line it "
            "is attributed to); blue: other ink (drawing outlines, rules, long strokes). Line geometry: "
            + geo["source"] + " (" + geo["note"] + "). Confidence = mean ink probability x 0.8 if a gap was "
            "bridged x length factor. 'Mark wrong' records a correction note.")


def run_page(job):
    path, out, a, model, h = job
    pid = page_id(path)
    pj = Path(out) / "pages" / f"{pid}.json"
    if pj.exists():
        try:
            if json.loads(pj.read_text()).get("params_hash") == h:
                return pid, "skip", 0.0
        except Exception:  # noqa: BLE001 - a broken partial file is redone
            pass
    t0 = time.time()
    try:
        rgb = np.asarray(Image.open(path).convert("RGB"))
        H, W = rgb.shape[:2]
        prob, mask = enhance.page_probability(rgb, 6.0, model=model if a.method == "learned" else None, tile=a.tile)
        r = T.trace_image(rgb, prob=prob)
        del prob
        geo = a._geo.lines_for(pid, W, H, dark_fn=lambda: geometry.half_dark(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)))
        strokes = r["strokes"]
        for i, st in enumerate(strokes):
            st["id"] = f"s{i + 1}"
        joins = LN.assign(strokes, geo["lines"], geo["theta"], geo["ty"], geo["glyphs"]) if geo["lines"] else []
        if not geo["lines"]:
            for st in strokes:
                st.update(cls="other" if st["length"] > 400 else "text", line=None, glyph=None, cross=False)
        recs = export.stroke_records(strokes)
        n_text = sum(1 for s in strokes if s.get("cls") == "text")
        summ = dict(page=pid, image=Path(path).name, width=W, height=H, n_strokes=len(strokes), n_text=n_text,
                    n_cross=sum(1 for s in strokes if s.get("cross")), n_junctions=len(r["junctions"]),
                    n_bridges=r["n_bridges"], line_source=geo["source"], n_lines=len(geo["lines"]),
                    n_joins=len(joins), seconds=round(time.time() - t0, 1),
                    direction_determinable=round(float(np.mean([s["direction"] != "not determinable" for s in strokes])), 3) if strokes else None)
        doc = dict(version=VERSION, params_hash=h, method=a.method, summary=summ, geometry=dict(
            source=geo["source"], note=geo["note"], theta=geo["theta"], ty=geo["ty"], lines=geo["lines"]),
            junctions=[[round(x, 1), round(y, 1)] for x, y in r["junctions"]], joins=joins, strokes=recs)
        (Path(out) / "svg").mkdir(parents=True, exist_ok=True)
        (Path(out) / "svg" / f"{pid}.svg").write_text(export.svg(strokes, W, H, f"{pid} ink trace"))
        export.dump(Path(out) / "overlay" / f"{pid}.json", export.overlay(pid, strokes, W, H, legend(geo, a.method)))
        export.dump(pj, doc)
        return pid, "ok", time.time() - t0
    except Exception:  # noqa: BLE001 - one bad page must not stop the run; reported in the summary
        return pid, "error: " + traceback.format_exc()[-600:], time.time() - t0


def regroup_page(args):
    """Re-apply line grouping (lines.assign) to a finished page file; the trace itself is kept."""
    pj, out, a = args
    from .metrics import resample_xy
    d = json.loads(Path(pj).read_text())
    s = d["summary"]
    W, H = s["width"], s["height"]
    geo = d["geometry"]
    strokes = []
    for r in d["strokes"]:
        pts = np.asarray(r["pts"], float)
        dense = resample_xy(pts, 1.0) if len(pts) > 1 else pts
        t = np.linspace(0, 1, len(dense))
        dw = np.interp(t, np.linspace(0, 1, len(r["w"])), r["w"]) if len(r["w"]) > 1 else np.full(len(dense), r["w"][0])
        st = dict(id=r["id"], pts=pts, w=np.asarray(r["w"], float), dense=dense, dense_w=dw, length=r["length"],
                  mean_w=r["mean_w"], conf=r["conf"], direction=r["direction"], bridged=r["bridged"],
                  free_ends=r["free_ends"], closed=r["closed"], comp=r["comp"])
        strokes.append(st)
    glyphs = a._geo.glyphs.get(s["page"], []) if geo["source"] == "manifest" else []
    joins = LN.assign(strokes, geo["lines"], geo["theta"], geo["ty"], glyphs) if geo["lines"] else []
    if not geo["lines"]:
        for st in strokes:
            st.update(cls="other" if st["length"] > 400 else "text", line=None, glyph=None, cross=False)
    recs = export.stroke_records(strokes)
    s.update(n_text=sum(1 for x in strokes if x.get("cls") == "text"), n_cross=sum(1 for x in strokes if x.get("cross")),
             n_joins=len(joins))
    d.update(strokes=recs, joins=joins, regrouped=True)
    pid = s["page"]
    (Path(out) / "svg").mkdir(parents=True, exist_ok=True)
    (Path(out) / "svg" / f"{pid}.svg").write_text(export.svg(strokes, W, H, f"{pid} ink trace"))
    export.dump(Path(out) / "overlay" / f"{pid}.json",
                export.overlay(pid, strokes, W, H, legend(dict(source=geo["source"], note=geo["note"]), d.get("method", "learned"))))
    export.dump(Path(pj), d)
    return pid


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m tools.stroketrace.cli")
    ap.add_argument("cmd", choices=["run", "regroup"])
    ap.add_argument("--images")
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifest")
    ap.add_argument("--deskew-dir")
    ap.add_argument("--boxes")
    ap.add_argument("--transcription")
    ap.add_argument("--model", default=str(Path(__file__).with_name("fusion_model.json")))
    ap.add_argument("--method", choices=["learned", "vote"], default="learned")
    ap.add_argument("--pages", nargs="*", help="only these page ids")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--tile", type=int, default=1536)
    a = ap.parse_args(argv)
    if a.cmd == "regroup":
        a._geo = geometry.Geometry(a.manifest, a.deskew_dir, a.boxes, a.transcription)
        files = sorted((Path(a.out) / "pages").glob("*.json"))
        if a.pages:
            files = [f for f in files if f.stem in set(a.pages)]
        for f in files:
            print("regrouped", regroup_page((str(f), a.out, a)), flush=True)
        return 0
    model = json.loads(Path(a.model).read_text()) if a.method == "learned" else None
    h = params_hash(a, model)
    a._geo = geometry.Geometry(a.manifest, a.deskew_dir, a.boxes, a.transcription)
    files = sorted(p for p in Path(a.images).iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".tif"))
    files = [p for p in files if not SKIP.search(p.stem)]
    if a.pages:
        files = [p for p in files if page_id(p) in set(a.pages)]
    # pages with transcription-matched line geometry first (the join census needs them), small first
    matched = set(a._geo.man) | {k for k, v in a._geo.boxes.items() if v.get("verified")}
    files.sort(key=lambda p: (page_id(p) not in matched, p.stat().st_size))
    jobs = [(str(p), a.out, a, model, h) for p in files]
    res = []
    t0 = time.time()
    with Pool(a.workers, maxtasksperchild=4) as pool:
        for i, (pid, st, sec) in enumerate(pool.imap_unordered(run_page, jobs), 1):
            res.append(dict(page=pid, status=st if st in ("ok", "skip") else "error", seconds=round(sec, 1),
                            error=None if st in ("ok", "skip") else st))
            print(f"[{i}/{len(jobs)}] {pid} {st[:200]} {sec:.0f}s", flush=True)
    summ = dict(version=VERSION, params_hash=h, method=a.method, n_pages=len(jobs),
                ok=sum(r["status"] == "ok" for r in res), skipped=sum(r["status"] == "skip" for r in res),
                errors=[r for r in res if r["status"] == "error"], wall_seconds=round(time.time() - t0))
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / "run_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items() if k != "errors"}), "errors:", len(summ["errors"]))
    return 0 if not summ["errors"] else 1


if __name__ == "__main__":
    sys.exit(main())
