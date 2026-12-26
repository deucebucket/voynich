"""Score trace configurations on a ground-truth set (dev set D or the held-out set H).

Every snippet is processed in its 1024 px window (as a page tile, v1 protocol) and scored inside its box
(3 px inset) with v1's metrics. Probability maps per window are cached (npz) so configurations can be
compared without recomputing the ensemble / U-Net.

python3 -m tools.stroketrace.v2.evalset --gt G1.json [G2.json] --images DIR --cache DIR --out OUT.json
        --configs NAME=JSONCFG ... [--regression data96v2/regression.json] [--conditions COND.json]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from .. import metrics as M
from ..validate_real import window
from . import trace2

V1_MODEL = Path(__file__).resolve().parents[1] / "fusion_model.json"


def load_probs(cache, key, crop, need):
    """need: set of map names {'v1','unet','centre','junc','paint'}; computes and caches what is missing."""
    f = Path(cache) / f"{key}.npz"
    have = dict(np.load(f)) if f.exists() else {}
    changed = False
    if "v1" in need and "v1" not in have:
        from .. import enhance
        have["v1"] = enhance.ink_probability(crop, 6.0, model=json.loads(V1_MODEL.read_text())).astype(np.float16)
        changed = True
    if need & {"unet", "centre", "junc"} and "unet" not in have:
        from . import unet
        have.update({k: v.astype(np.float16) for k, v in unet.predict(crop).items()})
        changed = True
    if "paint" in need and "paint" not in have:
        from . import paint
        have["paint"] = paint.paint_posterior(crop).astype(np.float16)
        changed = True
    if changed:
        Path(cache).mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, **have)
    return {k: v.astype(np.float32) for k, v in have.items()}


def needs(cfg):
    n = set()
    if cfg.get("prob", "v1") in ("v1", "mix"):
        n.add("v1")
    if cfg.get("prob") in ("unet", "mix") or cfg.get("centre"):
        n.add("unet")
    if cfg.get("paint"):
        n.add("paint")
    return n


def score_snippet(sn, crop, off, res):
    x0, y0 = off
    bx0, by0, bx1, by1 = sn["box"]
    region = np.zeros(crop.shape[:2], bool)
    region[max(0, by0 - y0 + 3):by1 - y0 - 3, max(0, bx0 - x0 + 3):bx1 - x0 - 3] = True
    gt = [np.asarray(s["pts"], float) - [x0, y0] for s in sn["strokes"]]
    gj = [(j[0] - x0, j[1] - y0) for j in sn.get("junctions", [])]
    pred = [s["dense"] for s in res["strokes"]]
    return M.evaluate(gt, pred, crop.shape[:2], gj, res["junctions"], region=region)


def regression_score(sn, off, res, shape):
    """Share of each target stroke's length within 3 px of the trace, and whether a closed traced stroke
    covers a target loop (>= 80 % of the traced loop within 3 px of the target)."""
    x0, y0 = off
    dm = M.dist_map([s["dense"] for s in res["strokes"]], shape)
    out = {}
    for s in sn["strokes"]:
        if s["id"] not in sn.get("target", []):
            continue
        g = M.resample_xy(np.asarray(s["pts"], float) - [x0, y0])
        cover = float((M._sample(dm, g) <= 3).mean())
        closed_hit = False
        if np.hypot(*(np.asarray(s["pts"][0]) - s["pts"][-1])) < 1:
            dg = M.dist_map([g], shape)
            for t in res["strokes"]:
                if t["closed"] and len(t["dense"]) > 4 and float((M._sample(dg, np.asarray(t["dense"])) <= 3).mean()) >= 0.8:
                    closed_hit = True
        out[s["id"]] = dict(cover=round(cover, 3), passed=cover >= 0.8, closed_loop_traced=closed_hit)
    return out


def run(gt_files, images, cache, configs, conditions=None, regression=None, model=None, prm=None, log=print, hook=None):
    by = {}
    for gf in gt_files:
        g = json.loads(Path(gf).read_text())
        for sn in g["snippets"]:
            by.setdefault(sn["id"], []).append((g.get("tracer", "?"), sn))
    regs = [r for r in json.loads(Path(regression).read_text())["snippets"] if r.get("strokes")] if regression else []   # attribution-only cases have no strokes
    cond = json.loads(Path(conditions).read_text()) if conditions else {}
    allneed = set().union(*[needs(c) for c in configs.values()])
    per = {name: {} for name in configs}
    regres = {name: {} for name in configs}
    imgcache = {}
    jobs = [(sid, lst[0][1]) for sid, lst in sorted(by.items())] + [(r["id"], r) for r in regs]
    for sid, sn in jobs:
        f = sn["image"]
        if f not in imgcache:
            imgcache = {f: np.asarray(Image.open(Path(images) / f).convert("RGB"))}
        img = imgcache[f]
        x0, y0, x1, y1 = window(img.shape, sn["box"])
        crop = img[y0:y1, x0:x1]
        probs = load_probs(cache, f"{sn['page']}_{x0}_{y0}", crop, allneed)
        for name, cfg in configs.items():
            if cfg.get("impl") == "v1":                    # v1 exactly as merged (PR #419)
                from .. import trace as T
                res = T.trace_image(crop, prob=probs["v1"])
            else:
                res = trace2.trace_image(crop, cfg=cfg, prm=prm, probs=probs)
            if hook is not None:
                hook(name, sid, sn, crop, (x0, y0), res)
            if sid in by:
                for k, (tracer, s2) in enumerate(by[sid]):
                    key = sid if k == 0 else f"{sid}#{tracer}"
                    per[name][key] = dict(condition=cond.get(sid, sn.get("condition", "?")), tracer=tracer,
                                          hand=sn.get("hand"), metrics=score_snippet(s2, crop, (x0, y0), res))
            else:
                regres[name][sid] = regression_score(sn, (x0, y0), res, crop.shape[:2])
        log(sid, {n: round(per[n][sid]["metrics"]["cl_f"], 3) if sid in per[n] else regres[n].get(sid) for n in configs})
    table = {}
    for name in configs:
        for c in sorted({v["condition"] for v in per[name].values()}) + ["all"]:
            rs = [v["metrics"] for k, v in per[name].items() if "#" not in k and (c == "all" or v["condition"] == c)]
            if rs:
                table.setdefault(name, {})[c] = M.pool(rs)
    return dict(configs=configs, table=table, per_snippet=per, regression=regres)


def fmt(table):
    lines = []
    for name, t in table.items():
        a = t["all"]
        sf = 2 * a["stroke_recall"] * a["stroke_precision"] / max(a["stroke_recall"] + a["stroke_precision"], 1e-9)
        jf = 2 * a["junction_recall"] * a["junction_precision"] / max(a["junction_recall"] + a["junction_precision"], 1e-9)
        lines.append(f"{name:28s} F {a['cl_f']:.3f} P {a['cl_precision']:.3f} R {a['cl_recall']:.3f} | strokeR/P "
                     f"{a['stroke_recall']:.3f}/{a['stroke_precision']:.3f} F {sf:.3f} | juncR/P {a['junction_recall']:.3f}/"
                     f"{a['junction_precision']:.3f} F {jf:.3f} | " +
                     " ".join(f"{c}:{v['cl_f']:.3f}" for c, v in t.items() if c != "all"))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", nargs="+", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--configs", nargs="+", required=True, help="name=json")
    ap.add_argument("--conditions"); ap.add_argument("--regression"); ap.add_argument("--prm", default="{}")
    a = ap.parse_args(argv)
    configs = {c.split("=", 1)[0]: json.loads(c.split("=", 1)[1]) for c in a.configs}
    r = run(a.gt, a.images, a.cache, configs, a.conditions, a.regression, prm=json.loads(a.prm))
    Path(a.out).write_text(json.dumps(r, indent=1, default=float))
    print(fmt(r["table"]))
    print(json.dumps(r["regression"], indent=1))


if __name__ == "__main__":
    main()
