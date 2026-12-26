#!/usr/bin/env python3
"""Demo on a script with no transcription: the three Rohonc Codex images in the library.

The images are 630 px wide photographs of whole openings (glyphs about 10 px high).  They are
enlarged 3x before segmentation so that strokes are a few pixels wide; this adds no information.
Nothing is evaluated (there is no reference); the script reports what was segmented and how
stable the classes are.  Writes results22/rohonc/ and results22/rohonc_demo.json.
"""
import shutil
import common22 as C
from glyphs import pipeline

SRC = C.BASE / "library" / "manuscripts" / "rohonc-codex" / "source"


def main():
    pages = [dict(id=f.stem, image=str(f), scale=3.0) for f in sorted(SRC.glob("*.jpg"))]
    man = dict(name="Rohonc Demo Clusters", pages=pages,
               params=dict(seed=C.SEED, font_file="rohonc_demo.ttf", segment=dict(thr_rel=0.45, thr_max=0.5)))
    out = C.WORK / "rohonc"
    run = pipeline.run(man, out)
    dst = C.RESULTS / "rohonc"
    dst.mkdir(exist_ok=True)
    for f in ("rohonc_demo.ttf", "glyphs.json", "transcription_auto.json", "classes_overview.png"):
        shutil.copy(out / f, dst / f)
    rep = run["report"]
    sizes = sorted((c["n"] for c in __import__("json").loads((out / "glyphs.json").read_text())["classes"]), reverse=True)
    C.dump(C.RESULTS / "rohonc_demo.json", dict(
        pages=rep["pages"], n_candidates_pass1=rep["n_candidates_pass1"], n_glyphs=rep["n_glyphs"], k=rep["k"],
        stability=rep["stability"], hdbscan=rep["hdbscan"], resegment=rep["resegment"], class_sizes=sizes,
        singleton_or_tiny_classes=sum(s < 5 for s in sizes), mean_conf=rep["mean_conf"],
        note="no reference transcription exists; nothing here is an agreement figure"))
    print(rep["pages"])
    print("glyphs", rep["n_glyphs"], "k", rep["k"], "sizes", sizes[:20])


if __name__ == "__main__":
    main()
