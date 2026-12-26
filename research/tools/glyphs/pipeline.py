"""The stages chained.  run(manifest, outdir) is what cli.py calls.

Manifest (JSON or dict):
    name      font family / run name
    pages     [ {id, image: path}                      image file; lines are detected
              | {id, image, crop: [x0, y0, x1, y1]}    only this region of the image
              | {id, darkness_npz: path, lines: [...]} darkness map (array `d`, uint8, already
                                                       deskewed) with caller-supplied lines
                                                       [{id, cy, pitch, x0, x1}] ]
    params    optional: segment {...}, lines {...}, describe {vcentre, w_geom}, k, k_grid, k_min, k_tol, n_micro, reseg_rounds,
              reseg_lam, reseg_tau, reseg_compound_share, extra_k, seed, workers (<= 4), font_file, sheets (bool)
"""
import json
import os
import pathlib
import multiprocessing as mp
import numpy as np
import cv2
from . import imageprep, lines as lines_mod, segment, describe, cluster, resegment, font, transcribe, sheets

MAX_WORKERS = 4


def load_page(pg, line_params=None):
    """(darkness, lines, info) for one manifest page."""
    if "darkness_npz" in pg:
        dark = np.load(pg["darkness_npz"])["d"]
        det = None
    else:
        gray = imageprep.load_gray(pg["image"], scale=pg.get("scale", 1.0), crop=pg.get("crop"))
        dark = imageprep.darkness(gray, close_k=pg.get("close_k"))
        det = None
    if pg.get("lines"):
        return dark, pg["lines"], dict(source="supplied", n_lines=len(pg["lines"]))
    dark, det = lines_mod.deskew_and_detect(dark, **(line_params or {}))
    if det is None:
        return dark, [], dict(source="detected", n_lines=0)
    return dark, det["lines"], dict(source="detected", n_lines=len(det["lines"]), theta=det["theta"],
                                    pitch=det["pitch"], glyph_h=det["glyph_h"])


def _seg_job(args):
    pg, seg_params, line_params = args
    cv2.setNumThreads(1)
    dark, lns, info = load_page(pg, line_params)
    res = segment.segment_page(dark, lns, seg_params, page=pg["id"])
    return pg["id"], res, info


def segment_all(pages, seg_params=None, line_params=None, workers=MAX_WORKERS):
    jobs = [(pg, seg_params, line_params) for pg in pages]
    workers = max(1, min(MAX_WORKERS, workers, len(jobs)))
    if workers == 1:
        res = [_seg_job(j) for j in jobs]
    else:
        with mp.Pool(workers) as pool:
            res = pool.map(_seg_job, jobs, chunksize=1)
    glyphs, line_info, page_info = [], {}, {}
    for pid, lines_, info in res:
        page_info[pid] = info
        for r in lines_:
            line_info[(pid, r["id"])] = dict(cy=r["cy"], xh=r["xh"], thr=r["thr"], word_boxes=r["words"])
            glyphs += r["glyphs"]
    return glyphs, line_info, page_info


def run(manifest, outdir, log=print):
    """Run all stages; at most MAX_WORKERS processes or threads at any time."""
    from threadpoolctl import threadpool_limits
    cv2.setNumThreads(MAX_WORKERS)
    with threadpool_limits(limits=MAX_WORKERS):
        return _run(manifest, outdir, log)


def _run(manifest, outdir, log):
    if not isinstance(manifest, dict):
        manifest = json.loads(pathlib.Path(manifest).read_text())
    P = manifest.get("params", {})
    seed = int(P.get("seed", 0))
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    report = dict(name=manifest.get("name"), params=P)
    describe.CONFIG.update(P.get("describe", {}))

    # 1 segment
    atoms, line_info, page_info = segment_all(manifest["pages"], P.get("segment"), P.get("lines"), P.get("workers", MAX_WORKERS))
    report["pages"] = page_info
    report["n_candidates_pass1"] = len(atoms)
    log(f"segment: {len(manifest['pages'])} pages, {len(line_info)} lines, {len(atoms)} gap-separated candidates")
    if len(atoms) < 30:
        raise RuntimeError("too few glyph candidates to cluster")

    # 2 resegment (valley cuts chosen by recognition)
    glyphs = atoms
    report["resegment"] = []
    for r in range(int(P.get("reseg_rounds", 2))):
        glyphs, st = resegment.resegment(atoms, glyphs, lam=P.get("reseg_lam", 0.15), tau=P.get("reseg_tau", 1.6),
                                         compound_share=P.get("reseg_compound_share", 0.35), n_micro=P.get("n_micro"), seed=seed + r)
        report["resegment"].append(st)
        log(f"resegment round {r + 1}: {st}")

    # 3 describe + cluster
    imgs, X = describe.describe(glyphs)
    N = len(glyphs)
    grid = P.get("k_grid") or [k for k in (5, 8, 10, 12, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 100, 120, 150) if k < N // 6]
    stab = cluster.stability(X, grid, n_rep=int(P.get("stability_reps", 8)), seed=seed, n_micro=P.get("n_micro"))
    k_auto = cluster.pick_k(stab, k_min=int(P.get("k_min", 10)), tol=float(P.get("k_tol", 0.03))) if stab else min(20, N // 6)
    k = int(P.get("k") or k_auto)
    model = cluster.fit(X, n_micro=P.get("n_micro"), seed=seed).cut(k)
    cls, conf, micro, fit = model.predict(X)
    E = model.embed(X)
    protos = cluster.prototypes(imgs, E, cls, micro, model)
    try:
        hd = cluster.hdbscan_count(X, seed=seed)
    except Exception as e:  # cross-check only
        hd = dict(error=str(e))
    report.update(n_glyphs=N, k=model.k, k_auto=int(k_auto), k_forced=bool(P.get("k")), stability=stab, hdbscan=hd,
                  n_micro=int(len(model.centres)), mean_conf=float(conf.mean()))
    log(f"cluster: N={N} k={model.k} (auto {k_auto}) hdbscan={hd}")
    log("stability: " + " ".join(f"{kk}:{v['ari']:.2f}" for kk, v in sorted(stab.items())))

    # 4 font + glyphs.json
    font_file = out / P.get("font_file", "glyphs.ttf")
    area = {c: float((imgs[cls == c] > 64).sum((1, 2)).mean()) for c in protos}
    pimg = {}
    for c, pr in protos.items():
        mean_area = float((pr["mean"] > 0.45 * max(np.percentile(pr["mean"], 99), 1)).sum())
        # a blurred mean loses strokes (members misaligned) or fills in to a blob (mixed class):
        # in both cases the medoid, one real member, is the prototype
        pimg[c] = pr["mean"] if 0.6 * area[c] <= mean_area <= 1.6 * area[c] else imgs[pr["medoid"]].astype(np.float32)
    finfo = font.build(pimg, font_file, family=manifest.get("name") or "Glyph Clusters")
    (out / "prototypes").mkdir(exist_ok=True)
    gj = dict(font=font_file.name, n_classes=model.k, image_size=describe.SIZE, xheight_px=describe.XH_PX, classes=[])
    rng = np.random.default_rng(seed)
    for c in sorted(protos):
        pr = protos[c]
        idx = np.nonzero(cls == c)[0]
        ex = idx[np.argsort(-conf[idx])[:5]].tolist() + rng.choice(idx, min(5, len(idx)), replace=False).tolist()
        pm = np.clip(pimg[c] / max(pimg[c].max(), 1e-6) * 255, 0, 255).astype(np.uint8)
        pf = out / "prototypes" / f"{font.glyph_name(c)}.png"
        cv2.imwrite(str(pf), 255 - pm)
        g0 = glyphs[pr["medoid"]]
        gj["classes"].append(dict(
            id=font.glyph_name(c), number=int(c), codepoint=finfo[c]["codepoint"], char=chr(font.codepoint(c)),
            n=pr["n"], share=round(pr["n"] / N, 5), n_variants=pr["n_variants"], mean_conf=round(float(conf[idx].mean()), 3),
            prototype=str(pf.relative_to(out)), prototype_kind="mean" if pimg[c] is pr["mean"] else "medoid",
            medoid=dict(page=g0["page"], line=g0["line"], box=[g0["x0"], g0["y0"], g0["x1"], g0["y1"]]),
            mean_width_xh=round(float(np.mean([glyphs[i]["patch"].shape[1] / glyphs[i]["xh"] for i in idx])), 3),
            examples=[dict(page=glyphs[i]["page"], line=glyphs[i]["line"], box=[glyphs[i]["x0"], glyphs[i]["y0"], glyphs[i]["x1"], glyphs[i]["y1"]],
                           conf=round(float(conf[i]), 3)) for i in ex],
            font=finfo[c]))
    (out / "glyphs.json").write_text(json.dumps(gj, indent=1))

    # 5 transcription
    tr = transcribe.build(glyphs, cls, conf, {k_: {kk: v for kk, v in d.items() if kk != "word_boxes"} for k_, d in line_info.items()})
    (out / "transcription_auto.json").write_text(json.dumps(dict(name=manifest.get("name"), font=font_file.name, pages=tr)))

    for k2 in P.get("extra_k", []):               # the same fit cut at other k (sensitivity only)
        m2 = cluster.fit(X, n_micro=P.get("n_micro"), seed=seed).cut(int(k2))
        c2, f2, _, _ = m2.predict(X)
        (out / f"transcription_auto_k{int(k2)}.json").write_text(json.dumps(dict(
            name=manifest.get("name"), k=m2.k, pages=transcribe.build(glyphs, c2, f2))))

    # 6 contact sheets + glyph store
    if P.get("sheets", True):
        sd = out / "sheets"
        sd.mkdir(exist_ok=True)
        for c in sorted(protos):
            idx = np.nonzero(cls == c)[0]
            sheets.class_sheet(pimg[c], imgs[idx[np.argsort(-conf[idx])]], sd / f"{font.glyph_name(c)}.png", seed=seed)
        sheets.overview(pimg, {c: protos[c]["n"] for c in protos}, out / "classes_overview.png")
    pages = sorted({g["page"] for g in glyphs})
    pidx = {p: i for i, p in enumerate(pages)}
    np.savez_compressed(out / "glyph_store.npz", imgs=imgs, cls=cls.astype(np.int16), conf=conf.astype(np.float32),
                        fit=fit.astype(np.float32), page=np.array([pidx[g["page"]] for g in glyphs], np.int32),
                        pages=np.array(pages), line=np.array([str(g["line"]) for g in glyphs]),
                        word=np.array([g["word"] for g in glyphs], np.int32),
                        box=np.array([[g["x0"], g["y0"], g["x1"], g["y1"]] for g in glyphs], np.int32),
                        bconf=np.array([[g["bl"], g["br"]] for g in glyphs], np.float32))
    (out / "cluster_report.json").write_text(json.dumps(report, indent=1, default=float))
    return dict(report=report, glyphs=glyphs, cls=cls, conf=conf, imgs=imgs, model=model, transcription=tr)
