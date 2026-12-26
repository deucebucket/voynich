#!/usr/bin/env python3
"""Zero-training test of ready-made early-print OCR models on the hard colonial books.

Reuses scripts15/world_americas_ocr.py exactly: render(), prep() (flatten photo, crop, column split),
the same 0.6 rescale used for the tesseract runs, classify_page() (language line filter, f/long-s -> s
for these sources) and the cer() scoring (norm_cmp + approx_substring_dist) against the hand
transcriptions in data15/americas_ocr_qc.json.  Long s: line_words() maps U+017F and f to s for the
sources with f_to_s (all three hard books), so a model that prints a long s as ſ or f is scored the
same as the baseline; no other normalisation is added.  CPU only.

Models live under var/ocr-models/ (gitignored): tess/*.traineddata (tessdata_best lat, spa, spa_old,
script/Latin; UB Mannheim german_print), kraken/*.mlmodel (CATMuS-Print large/small, Reichenau Latin
incunabula/early prints) and a kraken venv (kraken/venv).  Kraken uses its default baseline
segmentation (blla), CPU.

  python3 scripts15/world_americas_histocr.py run     # prepare images, run every model, score
  python3 scripts15/world_americas_histocr.py score   # re-score existing outputs
Output: data15/americas_histocr_qc.json (new file; existing QC/results untouched).
"""
import json
import os
import pathlib
import subprocess
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts15"))
import world_americas_ocr as O  # noqa: E402
from PIL import Image  # noqa: E402

MODELS_DIR = BASE / "var" / "ocr-models"
TESSDATA = MODELS_DIR / "tess"
KRAKEN = MODELS_DIR / "kraken"
WORK = MODELS_DIR / "work"
OUT = BASE / "data15" / "americas_histocr_qc.json"
HARD = ["doctrina_1584", "tercero_1585", "catecismo_mexicano_1758"]
SEP = "\n=====COL=====\n"

# (name, kind, spec)  kind tess: -l spec with TESSDATA_PREFIX (system dir when spec is dict-less 'sys:')
TESS_MODELS = [
    ("tess_stock_spa (baseline)", "sys:spa"),
    ("tessbest_spa", "spa"),
    ("tessbest_lat", "lat"),
    ("tessbest_spa_old", "spa_old"),
    ("tessbest_script_Latin", "Latin"),
    ("tessbest_spa_old+lat", "spa_old+lat"),
    ("ubma_german_print", "german_print"),
]
KRAKEN_MODELS = [
    ("kraken_catmus_print_large", "catmus-print-large.mlmodel"),
    ("kraken_catmus_print_small", "catmus-print-small.mlmodel"),
    ("kraken_reichenau_lat", "reichenau_lat.mlmodel"),
]


def samples():
    qc = json.loads(O.QC_FILE.read_text(encoding="utf-8"))
    return {k: qc[k] for k in HARD}


def make_images():
    """{(key,page): [(col_index, scaled_png, full_png)]} using the baseline pipeline."""
    imgs = {}
    for key in HARD:
        s = O.BY_KEY[key]
        d = O.src_dir(s)
        for page in sorted({p["page"] for p in samples()[key]}):
            wd = WORK / key
            wd.mkdir(parents=True, exist_ok=True)
            png = O.render(d / "scan.pdf", page, wd / f"r{page:04d}", s.get("dpi", O.DPI))
            try:
                cols = O.prep(png, s)
            finally:
                pathlib.Path(png).unlink(missing_ok=True)
            row = []
            for i, c in enumerate(cols):
                full = wd / f"p{page:04d}_c{i}_full.png"
                c.save(full)
                sc = c
                if s.get("scale"):
                    sc = c.resize((int(c.size[0] * s["scale"]), int(c.size[1] * s["scale"])), Image.LANCZOS)
                scp = wd / f"p{page:04d}_c{i}_scaled.png"
                sc.save(scp)
                row.append((i, scp, full))
            imgs[(key, page)] = row
    return imgs


def tess_text(spec, png, psm):
    env = dict(os.environ)
    lang = spec[4:] if spec.startswith("sys:") else spec
    if not spec.startswith("sys:"):
        env["TESSDATA_PREFIX"] = str(TESSDATA)
    r = subprocess.run(["nice", "-n", "10", "tesseract", str(png), "-", "-l", lang, "--psm", str(psm)],
                       capture_output=True, text=True, timeout=900, env=env)
    return r.stdout


def kraken_text(model, png, txt):
    if txt.exists() and txt.stat().st_size:
        return txt.read_text(encoding="utf-8")
    kbin = KRAKEN / "venv" / "bin" / "kraken"
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="", OMP_NUM_THREADS="8")
    r = subprocess.run(["nice", "-n", "10", str(kbin), "-i", str(png), str(txt), "segment", "-bl", "ocr", "-m",
                        str(KRAKEN / model)], capture_output=True, text=True, timeout=1800, env=env)
    if not txt.exists():
        print("kraken failed", model, png.name, r.stderr[-300:])
        return ""
    return txt.read_text(encoding="utf-8")


def collect(imgs):
    """{model_variant: {(key,page): page_text}}"""
    outs = {}
    odir = WORK / "out"
    odir.mkdir(parents=True, exist_ok=True)
    for name, spec in TESS_MODELS:
        res = outs.setdefault(name, {})
        for (key, page), cols in imgs.items():
            s = O.BY_KEY[key]
            f = odir / f"{name}__{key}_{page}.txt"
            if f.exists():
                res[(key, page)] = f.read_text(encoding="utf-8")
                continue
            t = SEP.join(tess_text(spec, sc, s.get("psm", 6)) for _, sc, _ in cols)
            f.write_text(t, encoding="utf-8")
            res[(key, page)] = t
        print("done", name, flush=True)
    for name, model in KRAKEN_MODELS:
        for variant, idx in (("scaled", 1), ("full", 2)):
            vn = f"{name}[{variant}]"
            res = outs.setdefault(vn, {})
            for (key, page), cols in imgs.items():
                f = odir / f"{vn}__{key}_{page}.txt"
                if f.exists():
                    res[(key, page)] = f.read_text(encoding="utf-8")
                    continue
                parts = []
                for c in cols:
                    png = c[idx]
                    parts.append(kraken_text(model, png, png.with_suffix(f".{name}.txt")))
                t = SEP.join(parts)
                f.write_text(t, encoding="utf-8")
                res[(key, page)] = t
            print("done", vn, flush=True)
    return outs


def score(outs):
    qc = samples()
    table = {}
    for mname, pages in outs.items():
        groups = {}
        for key, smps in qc.items():
            s = O.BY_KEY[key]
            stops = O.make_stops(s["foreign"], s.get("stop_exclude", ()))
            for smp in smps:
                txt = pages.get((key, smp["page"]))
                if txt is None:
                    continue
                crows = O.classify_page(s, txt, stops)
                col = smp.get("column")
                kept = [" ".join(w) for _, w, c in crows if w and (col is None or c == col)]
                ocr_txt = O.norm_cmp(" ".join(kept))
                ref = O.norm_cmp(smp["reference"])
                d = O.approx_substring_dist(ref, ocr_txt)
                g = key if col is None else f"{key}#{col}"
                groups.setdefault(g, []).append({"page": smp["page"], "ref_chars": len(ref), "edits": d,
                                                 "cer": round(d / len(ref), 4), "kept_words": len(ocr_txt.split())})
        table[mname] = {}
        for g, rows in groups.items():
            tot, errs = sum(r["ref_chars"] for r in rows), sum(r["edits"] for r in rows)
            table[mname][g] = {"cer": round(errs / tot, 4), "ref_chars": tot, "pages": rows}
    return table


def load_outputs():
    outs = {}
    for f in sorted((WORK / "out").glob("*__*_*.txt")):
        name, rest = f.stem.split("__", 1)
        key, page = rest.rsplit("_", 1)
        outs.setdefault(name, {})[(key, int(page))] = f.read_text(encoding="utf-8")
    return outs


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "run"
    outs = collect(make_images()) if cmd == "run" else load_outputs()
    table = score(outs)
    OUT.write_text(json.dumps({"note": "CER via scripts15/world_americas_ocr.py scoring on the hard-book QC samples; "
                               "models run zero-shot on CPU", "results": table}, indent=1, ensure_ascii=False),
                   encoding="utf-8")
    cols = ["doctrina_1584#0", "doctrina_1584#1", "tercero_1585#0", "catecismo_mexicano_1758"]
    print("%-36s" % "model" + "".join("%12s" % c[:12] for c in cols))
    for m, r in table.items():
        print("%-36s" % m + "".join("%12s" % (f"{r[c]['cer']*100:.1f}%" if c in r else "-") for c in cols))


if __name__ == "__main__":
    main(sys.argv)
