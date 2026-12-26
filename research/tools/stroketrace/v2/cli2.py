"""stroketrace v2 page run (resumable): python3 -m tools.stroketrace.v2.cli2 run --images DIR --out DIR
       [--manifest M --deskew-dir D --boxes B --transcription T --meta data/eva_lines.jsonl] [--pages ...] [--workers 1]
       [--rung v2.5]   (a named ladder rung; default = the shipped rung, which is what the workshop uses)

Same outputs as v1 (pages/<id>.json, svg/<id>.svg, overlay/<id>.json; formats unchanged, version
"stroketrace-v2"). Pipeline: tools.stroketrace.v2.trace2 with the frozen final config
(docs/stroketrace/v2_ladder.json "final"), v2 direction model, line geometry rebuilt from the traced ink
(lines2.rebuild; manifest pages only), v1 grouping (lines.assign) for line / glyph / cross flags, and the origin
of cross-line strokes from the pen-direction attribution only where it was validated (see V2_REPORT.md);
otherwise origin stays as v1's pointer, labelled not validated.
"""
import argparse
import collections
import hashlib
import json
import os
import re
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import numpy as np
import cv2
from PIL import Image

Image.MAX_IMAGE_PIXELS = 200_000_000

from .. import enhance, export, geometry, lines as LN  # noqa: E402
from ..cli import page_id, SKIP  # noqa: E402
from . import trace2, direction as D, lines2 as L2, unet  # noqa: E402

VERSION = "stroketrace-v2"
LADDER = Path(__file__).resolve().parents[3] / "docs/stroketrace/v2_ladder.json"


def final_cfg(rung=None):
    """The shipped rung (default), or a named ladder rung (--rung, e.g. v2.5; not the dashboard default)."""
    lad = json.loads(LADDER.read_text())
    return lad["configs"][rung or lad.get("shipped", lad["final"])], lad


def params_hash(cfg, zlmap_path=None):
    w = unet.WEIGHTS.read_bytes() if unet.WEIGHTS.exists() else b""
    dm = D.MODEL.read_bytes() if D.MODEL.exists() else b""
    zm = Path(zlmap_path).read_bytes() if zlmap_path and Path(zlmap_path).exists() else b""
    return hashlib.sha256(json.dumps(dict(v=VERSION, cfg=cfg, prm=trace2.V2_DEFAULTS), sort_keys=True).encode() + hashlib.sha256(zm).digest()
                          + hashlib.sha256(w).digest() + hashlib.sha256(dm).digest()).hexdigest()[:16]


def legend(geo):
    return ("Ink trace (" + VERSION + "): centrelines from the U-Net + v2 stroke graph. Red: text stroke; magenta: stroke "
            "crossing into another text line; blue: other ink. Line geometry: " + geo["source"] + ". Pen direction only "
            "where the model is confident (synthetic-validated; not established on real pages). Origin of crossing "
            "strokes: the line where the pen started (synthetic-validated, a pointer on real pages; see V2_REPORT.md). 'Mark wrong' records a typed correction.")


def run_page(job):
    path, out, a, cfg, h, n_lines = job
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
        probs = {}
        if cfg.get("prob") in ("v1", "mix"):
            probs["v1"], _ = enhance.page_probability(rgb, 6.0, model=json.loads((Path(enhance.__file__).with_name("fusion_model.json")).read_text()))
        r = trace2.trace_image(rgb, cfg=cfg, probs=probs)
        strokes = r["strokes"]
        D.annotate(strokes, rgb)
        for i, st in enumerate(strokes):
            st["id"] = f"s{i + 1}"
        geo = a._geo.lines_for(pid, W, H, dark_fn=lambda: geometry.half_dark(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)))
        zm = (a._zlmap or {}).get(pid)
        if zm and zm.get("status") == "mapped" and zm.get("n_mapped", 0) >= 2:
            # OCR-verified rows (data96v2/line_zl/line_zl_map.v1): row positions from the traced ink, ids = ZL line numbers
            fr = zm["frame"]
            lines = sorted((dict(id=str(v["zl_line"]), cy=v["cy"], pitch=v["pitch"], x0=v["x0"], x1=v["x1"], status=v["status"])
                            for v in zm["lines"].values() if v["status"] == "ok"), key=lambda l: l["cy"])
            geo = dict(geo, theta=fr["theta"], ty=fr["ty"], lines=lines, glyphs=[], source="line_zl_map.v1",
                       note="rows from the traced ink, identified with ZL lines by OCR signature (data96v2/line_zl)")
        elif geo["lines"]:
            g2 = L2.rebuild(strokes, geo, n_lines.get(pid))
            if g2.get("rebuild", {}).get("accepted"):
                geo = dict(geo, lines=g2["lines"], source=g2["source"], glyphs=[], note=geo["note"] + "; rows rebuilt from the traced ink")
        joins = LN.assign(strokes, geo["lines"], geo["theta"], geo["ty"], geo.get("glyphs") or None) if geo["lines"] else []
        if not geo["lines"]:
            for st in strokes:
                st.update(cls="other" if st["length"] > 400 else "text", line=None, glyph=None, cross=False)
        for st in strokes:
            if st.get("cross"):
                o, c, why = L2.attribute_direction(st, geo["lines"], geo["theta"], geo["ty"])
                st["origin"], st["origin_conf"] = o, c
                st["origin_why"] = "; ".join(why) + " [pen-direction attribution: synthetic test 68 % correct (Wilson 0.64-0.73) " \
                                   "at 47 % coverage; not established on real pages]"
        recs = export.stroke_records(strokes)
        for rec, st in zip(recs, strokes):
            rec["dir_p"] = st.get("dir_p")
        summ = dict(page=pid, image=Path(path).name, width=W, height=H, n_strokes=len(strokes),
                    n_text=sum(1 for s in strokes if s.get("cls") == "text"), n_cross=sum(1 for s in strokes if s.get("cross")),
                    n_junctions=len(r["junctions"]), line_source=geo["source"], n_lines=len(geo["lines"]), n_joins=len(joins),
                    seconds=round(time.time() - t0, 1),
                    direction_determinable=round(float(np.mean([s["direction"] != "not determinable" for s in strokes])), 3) if strokes else None)
        doc = dict(version=VERSION, params_hash=h, config=cfg, summary=summ,
                   geometry=dict(source=geo["source"], note=geo["note"], theta=geo["theta"], ty=geo["ty"], lines=geo["lines"]),
                   junctions=[[round(x, 1), round(y, 1)] for x, y in r["junctions"]], joins=joins, strokes=recs)
        (Path(out) / "svg").mkdir(parents=True, exist_ok=True)
        (Path(out) / "svg" / f"{pid}.svg").write_text(export.svg(strokes, W, H, f"{pid} ink trace v2"))
        export.dump(Path(out) / "overlay" / f"{pid}.json", export.overlay(pid, strokes, W, H, legend(geo)))
        export.dump(pj, doc)
        return pid, "ok", time.time() - t0
    except Exception:  # noqa: BLE001 - one bad page must not stop the run; reported in the summary
        return pid, "error: " + traceback.format_exc()[-600:], time.time() - t0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("--images", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--manifest"); ap.add_argument("--deskew-dir"); ap.add_argument("--boxes"); ap.add_argument("--transcription")
    ap.add_argument("--meta"); ap.add_argument("--pages", nargs="*"); ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--rung", default=None, help="ladder rung from docs/stroketrace/v2_ladder.json (default: the shipped one)")
    ap.add_argument("--zlmap", default=str(Path(__file__).resolve().parents[3] / "data96v2/line_zl/line_zl_map.v1.json"))
    a = ap.parse_args(argv)
    cfg, _ = final_cfg(a.rung)
    h = params_hash(cfg, a.zlmap)
    a._geo = geometry.Geometry(a.manifest, a.deskew_dir, a.boxes, a.transcription)
    a._zlmap = json.loads(Path(a.zlmap).read_text())["pages"] if a.zlmap and Path(a.zlmap).exists() else {}
    n_lines = collections.Counter(json.loads(l)["page_id"] for l in open(a.meta)) if a.meta else {}
    files = sorted(p for p in Path(a.images).iterdir() if p.suffix.lower() in (".jpg", ".png") and not SKIP.search(p.name))
    if a.pages:
        files = [f for f in files if page_id(f) in set(a.pages)]
    order = sorted(files, key=lambda f: (0 if page_id(f) in a._geo.man else 1, f.name))     # matched geometry first
    Path(a.out).mkdir(parents=True, exist_ok=True)
    t0 = time.time(); stat = collections.Counter(); errs = {}
    jobs = [(str(f), a.out, a, cfg, h, n_lines) for f in order]
    with Pool(a.workers) as pool:
        for pid, st, dt in pool.imap_unordered(run_page, jobs):
            k = "ok" if st == "ok" else ("skipped" if st == "skip" else "errors")
            stat[k] += 1
            if k == "errors":
                errs[pid] = st
            print(pid, st[:80], round(dt, 1), flush=True)
            (Path(a.out) / "run_summary.json").write_text(json.dumps(dict(version=VERSION, params_hash=h, n_pages=len(jobs), ok=stat["ok"],
                                                                         skipped=stat["skipped"], errors=errs, wall_s=round(time.time() - t0))))


if __name__ == "__main__":
    main()
