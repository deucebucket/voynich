#!/usr/bin/env python3
"""Round 105, T1 image controls (prereg G1, G2): CATMuS Medieval line images stacked into pseudo-pages and
traced with the round-96 stroke tracer, exactly like a Voynich page.

  fetch : download the six CATMuS parquet files to data105/raw/catmus/ (git-ignored; CC-BY 4.0)
  build : lines -> 64 px height, stacked in dataset order, up to 20 per pseudo-page; print also degraded
  trace : stroketrace (learned fusion, default parameters) per pseudo-page -> results105/work/ctl/<id>.json

Run from anywhere:  nice -n 10 python3 scripts105/1050_controls.py fetch|build|trace [--workers 2]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse
import io
import json
import pathlib
import subprocess
import sys
import time
import unicodedata
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
sys.path.insert(0, str(BASE))
RAW = BASE / "data105" / "raw" / "catmus"
WORK = BASE / "results105" / "work" / "ctl"
HF = "https://huggingface.co/datasets/CATMuS/medieval/resolve/main/"
SETS = {   # id: (path in the dataset, kind, n lines used or None = all)
    "lat14_cur_cambridge_ff128": ("dev/L-Lat.C-14.S-Cur.Cambridge__University_Library__MS_Ff_1_28.H-31684.Part-0.parquet", "hand", None),
    "lat15_cur_bnf_lat14650": ("test/L-Lat.C-15.S-Cur.Paris__BnF__lat__14650.H-79d19.Part-0.parquet", "hand", None),
    "lat15_hyb_berlin_oct511": ("train/L-Lat.C-15.S-Hyb.Berlin__Staatsbibliothek__Germ__Oct__511.H-91296.Part-0.parquet", "hand", None),
    "ita15_cur_bodl_canital160": ("train/L-Ita.C-15.S-Cur.Oxford__Bodleian_Library__MS__Canon__Ital__160.H-a88ae.Part-0.parquet", "hand", None),
    "ita15_hum_strasbourg_1808": ("test/L-Ita.C-15.S-Hum.Strasbourg__Bibliotheque_nationale_et_universitaire__Ms_1_808.H-249f1.Part-0.parquet", "hand", None),
    "lat15_print_mazarine_inc59": ("train/L-Lat.C-15.S-Pri.Paris__Mazarine__Inc__59.H-b3e2e.Part-0.parquet", "print", 300),
}
H = 64
PER_PAGE = 20
SEED = 20261122


def units_of(text):
    """Letters after NFD with combining marks removed; every other non-space character is a unit.
    Returns units and the word index of each unit (spaces separate words)."""
    t = unicodedata.normalize("NFD", text)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn" and c not in "⟦⟧")
    units, widx, w = [], [], 0
    for word in t.split():
        for c in word:
            units.append(c)
            widx.append(w)
        w += 1
    return units, widx


def unmask(im, rng):
    """CATMuS line images are polygon crops with black (or transparent) outside the polygon: fill the
    outside with the line's own median background colour plus mild noise so the tracer sees vellum."""
    a = np.asarray(im.convert("RGB")).astype(float)
    from scipy.ndimage import binary_dilation
    out = binary_dilation(a.max(2) < 18, iterations=3)     # polygon edge pixels are antialiased
    if (~out).sum() < 50:
        return im.convert("RGB"), None
    inside = a[~out]
    g = inside.mean(1)
    bg = np.median(inside[g >= np.percentile(g, 50)], 0)
    a[out] = bg + rng.normal(0, 3, (int(out.sum()), 3))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), bg


def degrade(im, rng):
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2))).astype(float)
    bg = np.median(a.reshape(-1, 3), 0)
    a = bg + 0.6 * (a - bg)
    g = a.mean(2)
    thr = np.percentile(g, 20)
    ink = g < thr
    blk = rng.random((a.shape[0] // 2 + 1, a.shape[1] // 2 + 1)) < 0.03
    drop = np.kron(blk, np.ones((2, 2), bool))[:a.shape[0], :a.shape[1]] & ink
    a[drop] = bg
    a = a + rng.normal(0, 8, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    for sid, (path, _, _) in SETS.items():
        out = RAW / pathlib.Path(path).name
        if not out.exists():
            subprocess.run(["curl", "-sSL", "-o", str(out), HF + path], check=True)
        print(sid, out.stat().st_size, flush=True)


def build():
    import pyarrow.parquet as pq
    WORK.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    index = []
    for sid, (path, kind, nmax) in SETS.items():
        pf = pq.ParquetFile(RAW / pathlib.Path(path).name)
        rows = []
        for g in range(pf.num_row_groups):
            rows += pf.read_row_group(g, columns=["text", "im", "shelfmark", "century", "script_type", "language"]).to_pylist()
            if nmax and len(rows) >= nmax:
                break
        rows = rows[:nmax] if nmax else rows
        variants = [("", False)] + ([("_deg", True)] if kind == "print" else [])
        for suf, deg in variants:
            for p0 in range(0, len(rows), PER_PAGE):
                chunk = rows[p0:p0 + PER_PAGE]
                ims, lines, bgs = [], [], []
                for r in chunk:
                    im, bgc = unmask(Image.open(io.BytesIO(r["im"]["bytes"])), rng)
                    if bgc is not None:
                        bgs.append(bgc)
                    w = max(8, int(round(im.size[0] * H / im.size[1])))
                    ims.append(im.resize((w, H), Image.LANCZOS))
                    u, wi = units_of(r["text"])
                    lines.append({"text": r["text"], "units": u, "widx": wi})
                W = max(i.size[0] for i in ims) + 100
                bg = tuple(int(v) for v in np.median(np.array(bgs), 0))
                page = Image.new("RGB", (W, H * len(ims) + 80), bg)
                geo = []
                for k, (im, ln) in enumerate(zip(ims, lines)):
                    page.paste(im, (50, 40 + k * H))
                    geo.append({"id": f"L{k + 1}", "cy": 40 + k * H + H / 2, "pitch": float(H), "x0": 50.0,
                                "x1": 50.0 + im.size[0]})
                    ln["ln"] = f"L{k + 1}"
                if deg:
                    page = degrade(page, rng)
                pid = f"{sid}{suf}_p{p0 // PER_PAGE + 1:02d}"
                page.save(WORK / f"{pid}.png")
                meta = {"pid": pid, "set": sid + suf, "kind": kind + ("_degraded" if deg else ""),
                        "shelfmark": chunk[0]["shelfmark"], "century": chunk[0]["century"],
                        "script": chunk[0]["script_type"], "language": chunk[0]["language"],
                        "geometry": {"source": "placed", "theta": 0.0, "ty": 0.0, "lines": geo}, "lines": lines}
                (WORK / f"{pid}.meta.json").write_text(json.dumps(meta, ensure_ascii=False))
                index.append(pid)
        print(sid, len(rows), flush=True)
    (WORK / "index.json").write_text(json.dumps(index))


def trace_one(pid):
    from tools.stroketrace import enhance, trace as T, export
    out = WORK / f"{pid}.json"
    if out.exists():
        return pid, "skip", 0.0
    t0 = time.time()
    model = json.loads((BASE / "tools" / "stroketrace" / "fusion_model.json").read_text())
    rgb = np.asarray(Image.open(WORK / f"{pid}.png").convert("RGB"))
    prob, _ = enhance.page_probability(rgb, 6.0, model=model, tile=1536)
    r = T.trace_image(rgb, prob=prob)
    for i, st in enumerate(r["strokes"]):
        st["id"] = f"s{i + 1}"
    recs = export.stroke_records(r["strokes"])
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps({"strokes": recs}))
    tmp.rename(out)
    return pid, "ok", time.time() - t0


def trace(workers):
    index = json.loads((WORK / "index.json").read_text())
    t0 = time.time()
    with Pool(workers) as pool:
        for k, (pid, st, dt) in enumerate(pool.imap_unordered(trace_one, index)):
            print(f"{k + 1}/{len(index)} {pid} {st} {dt:.0f}s (elapsed {time.time() - t0:.0f}s)", flush=True)


# ------------------------------------------------------------------ round 105b: harder pseudo-pages
def build_jitter(out_dir):
    """Round 105b (post-results, Gemini third pass item 4): hand-written sets only, lines overlapping
    (pitch 52 px for 64 px crops, darker pixel wins), vertical jitter sd 4 px, horizontal jitter +-25 px,
    and the whole page rotated by 0.6 degrees (the pipeline is told theta = 0)."""
    import pyarrow.parquet as pq
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED + 105)
    index = []
    pitch = 52
    for sid, (path, kind, nmax) in SETS.items():
        if kind != "hand":
            continue
        pf = pq.ParquetFile(RAW / pathlib.Path(path).name)
        rows = []
        for g in range(pf.num_row_groups):
            rows += pf.read_row_group(g, columns=["text", "im", "shelfmark", "century", "script_type", "language"]).to_pylist()
        for p0 in range(0, len(rows), PER_PAGE):
            chunk = rows[p0:p0 + PER_PAGE]
            ims, lines, bgs = [], [], []
            for r in chunk:
                im, bgc = unmask(Image.open(io.BytesIO(r["im"]["bytes"])), rng)
                if bgc is not None:
                    bgs.append(bgc)
                w = max(8, int(round(im.size[0] * H / im.size[1])))
                ims.append(im.resize((w, H), Image.LANCZOS))
                u, wi = units_of(r["text"])
                lines.append({"text": r["text"], "units": u, "widx": wi})
            W = max(i.size[0] for i in ims) + 160
            bg = np.median(np.array(bgs), 0)
            page = np.ones((pitch * len(ims) + 140, W, 3)) * bg
            geo = []
            for k, (im, ln) in enumerate(zip(ims, lines)):
                y0 = int(40 + k * pitch + rng.normal(0, 4))
                x0 = int(80 + rng.integers(-25, 26))
                a = np.asarray(im).astype(float)
                sub = page[y0:y0 + H, x0:x0 + a.shape[1]]
                page[y0:y0 + H, x0:x0 + a.shape[1]] = np.minimum(sub, a[:sub.shape[0], :sub.shape[1]])
                geo.append({"id": f"L{k + 1}", "cy": y0 + H / 2, "pitch": float(pitch), "x0": float(x0),
                            "x1": float(x0 + a.shape[1])})
                ln["ln"] = f"L{k + 1}"
            img = Image.fromarray(np.clip(page, 0, 255).astype(np.uint8))
            img = img.rotate(0.6, resample=Image.BICUBIC, expand=False, fillcolor=tuple(int(v) for v in bg))
            pid = f"{sid}_jit_p{p0 // PER_PAGE + 1:02d}"
            img.save(out_dir / f"{pid}.png")
            meta = {"pid": pid, "set": sid + "_jit", "kind": "hand_jitter", "shelfmark": chunk[0]["shelfmark"],
                    "century": chunk[0]["century"], "script": chunk[0]["script_type"], "language": chunk[0]["language"],
                    "geometry": {"source": "placed", "theta": 0.0, "ty": 0.0, "lines": geo,
                                 "note": "cy before the 0.6 degree rotation"}, "lines": lines}
            (out_dir / f"{pid}.meta.json").write_text(json.dumps(meta, ensure_ascii=False))
            index.append(pid)
        print(sid, len(rows), flush=True)
    (out_dir / "index.json").write_text(json.dumps(index))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "build", "trace"])
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    {"fetch": fetch, "build": build, "trace": lambda: trace(a.workers)}[a.cmd]()
