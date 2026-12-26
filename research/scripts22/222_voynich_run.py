#!/usr/bin/env python3
"""The pipeline on the Voynich pages whose lines round 17 mapped to the transcription.

Inputs reused from round 17 (not recomputed): the 90 mapped pages (results17/measure.json, modes
strict + grid), their full-resolution deskewed darkness maps (results17/cache/dark/) and the
geometry of every mapped running-text line.  The generic tool gets the darkness maps and the line
geometry; it is not told what the lines say.

Writes results22/work/voynich/ (run directory), and copies the deliverables to results22/:
voynich_glyphs.ttf, glyphs.json, transcription_auto.json, classes_overview.png, sheets/.
Also writes results22/reference.json: the corpus-10b units of the same lines (for 223).
"""
import json
import shutil
import sys
import common22 as C
from glyphs import pipeline
import lib10 as L

R17 = C.BASE / "results17"
K_MAIN = 120      # forced: the stability curve has no preferred k on these pages (REPORT22 section 4)
SPLIT = {"qo": ["q", "o"], "pch": ["p", "ch"], "tch": ["t", "ch"], "fch": ["f", "ch"], "dch": ["d", "ch"], "sch": ["s", "ch"]}


def written(units):
    """Corpus-10b units as written symbols: qo and the gallows+ch pairs are two symbols each."""
    out = []
    for u in units:
        out += SPLIT.get(u, [u])
    return out


def build_manifest(k=None):
    m = json.loads((R17 / "measure.json").read_text())
    ok = {p for p, v in m["pages"].items() if v["mode"] in ("strict", "grid")}
    pages = {}
    for r in m["records"]:
        if r["page"] not in ok:
            continue
        g = r["geo"]
        pages.setdefault(r["page"], []).append(dict(id=r["line_id"], cy=g["cy"] + g["r0"], pitch=g["p"],
                                                    x0=g["x0"] + g["c0"], x1=g["x1"] + g["c0"]))
    man = dict(name="Voynich Glyph Clusters", pages=[
        dict(id=p, darkness_npz=str(R17 / "cache" / "dark" / f"{p}.npz"), lines=ls) for p, ls in pages.items()],
        params=dict(segment=dict(thr_rel=0.45, thr_min=0.10, thr_max=0.40), seed=C.SEED, font_file="voynich_glyphs.ttf",
                    describe=dict(vcentre="ink"),          # baselines wander: centre each glyph on its own ink
                    reseg_rounds=1, reseg_compound_share=2.0,   # cut rare blobs only (see REPORT22 section 4)
                    k=k or K_MAIN, extra_k=[60, 200]))
    ref, meta = {}, {}
    for t in L.load_corpus("voynich_running", version="10b"):
        ref.setdefault(t["ln"], []).append(written(t["u"]))
        meta[t["ln"]] = dict(hd=t["hd"], cu=t["cu"], se=t["se"])
    keep = {l["id"] for ls in pages.values() for l in ls}
    reference = dict(units="corpus 10b units; qo, pch, tch, fch, dch, sch written as two symbols",
                     lines={f"{lid.split(':')[0]}|{lid}": ws for lid, ws in ref.items() if lid in keep},
                     meta={lid: meta[lid] for lid in ref if lid in keep},
                     page_modes={p: m["pages"][p]["mode"] for p in pages})
    return man, reference


def main():
    k = int(sys.argv[1]) if len(sys.argv) > 1 else None
    man, reference = build_manifest(k)
    C.dump(C.RESULTS / "reference.json", reference)
    C.dump(C.WORK / "voynich_manifest.json", man)
    out = C.WORK / "voynich"
    pipeline.run(man, out)
    for f in ("voynich_glyphs.ttf", "glyphs.json", "transcription_auto.json", "classes_overview.png", "cluster_report.json",
              "transcription_auto_k60.json", "transcription_auto_k200.json"):
        shutil.copy(out / f, C.RESULTS / f)
    for d in ("sheets", "prototypes"):
        if (C.RESULTS / d).exists():
            shutil.rmtree(C.RESULTS / d)
        shutil.copytree(out / d, C.RESULTS / d)


if __name__ == "__main__":
    main()
