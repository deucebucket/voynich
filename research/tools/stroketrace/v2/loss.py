"""Loss accounting: where along the pipeline does hand-traced centreline coverage get lost?

python3 -m tools.stroketrace.v2.loss --images DIR --cache DIR --out OUT.json [--cfg NAME] [--png DIR]

Development data only (data96/gt_A.json, data96/gt_B.json, data96v2/regression.json). The held-out set is not
read. For each snippet the trace is re-run stage by stage with the same parameters as trace2.trace_image:

  mask      ink mask (hysteresis on the probability map)
  mskel     Zhang-Suen skeleton of the mask (what v2.1/v2.2 thin)
  skel      the skeleton actually used (centre-ridge skeleton when cfg centre, + heavy/assembly extras)
  graph     pixels of the graph edges (S.graph drops tiny loops inside a junction cluster)
  pruned    after spur pruning
  bridged   after bridging (adds gap pixels)
  chains    chained strokes, before the min-length / speck filters
  final     the output strokes (smoothed, resampled 'dense' polylines)

Per stage: share of GT centreline points (1 px resampled, inside the box with the 3 px scoring inset) within
2 px ('cover') and within 3 px ('cover3', the metric's tau) of the stage's pixels. Each GT point that the final
trace misses (> 3 px) is charged to the FIRST stage where it drops out of 3 px reach (a stage-to-stage loss is
only real at the metric's own tolerance), and is tagged by where it lies: near a GT junction (<= 6 px),
near a GT stroke end (<= 6 px, legs and tails), on a closed GT stroke (loop), faint (mask probability < 0.5).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

from .. import metrics as M, skeleton as S
from ..validate_real import window
from . import trace2, graph2 as G, evalset as E

ROOT = Path(__file__).resolve().parents[3]
DEV = ("data96/gt_A.json", "data96/gt_B.json", "data96v2/regression.json")
STAGES = ("mask", "mskel", "skel", "graph", "pruned", "bridged", "chains", "final")
REACH = 2.0
TAU = 3.0


def _paths_raster(paths, shape):
    r = np.zeros(shape, bool)
    for p in paths:
        p = np.asarray(p)
        if len(p) == 0:
            continue
        if len(p) >= 2:
            q = M.resample_xy(p[:, ::-1].astype(float), 0.5)[:, ::-1]
        else:
            q = p.astype(float)
        y = np.clip(q[:, 0].round().astype(int), 0, shape[0] - 1)
        x = np.clip(q[:, 1].round().astype(int), 0, shape[1] - 1)
        r[y, x] = True
    return r


def stage_rasters(crop, cfg, probs, prm=None):
    """Re-run trace2 with keep_maps and return {stage: bool raster} plus the trace result."""
    res = trace2.trace_image(crop, cfg=cfg, prm=prm, probs=probs, keep_maps=True)
    cfg2 = dict(dict(prob="v1", paint=False, graph="v2", centre=False), **cfg)
    prmx = trace2.params(cfg2, prm)
    p, m, sk, width = res["prob"], res["mask"], res["skel"], res["width"]
    shape = m.shape
    out = dict(mask=m, mskel=S.thin(m), skel=sk)
    st = trace2.build_strokes(p, m, prmx, graph=cfg2["graph"], sk=sk.copy(), trace=True, cfg=cfg2)
    tr = st[-1]
    for k in ("graph", "pruned", "bridged"):
        out[k] = _paths_raster([e["path"] for e in tr[k]], shape)
        for nd in tr.get(k + "_nodes", []):            # junction-cluster pixels belong to the stage too
            for (y, x) in nd.get("pix", []):
                out[k][int(y), int(x)] = True
    out["chains"] = _paths_raster([c["path"] for c in tr["chains"]], shape)
    out["final"] = _paths_raster([np.asarray(s["dense"])[:, ::-1] for s in res["strokes"]], shape)
    return out, res


def gt_points(sn, off):
    """GT strokes -> list of (points (N,2 xy), stroke id, closed)."""
    x0, y0 = off
    out = []
    for s in sn["strokes"]:
        g = M.resample_xy(np.asarray(s["pts"], float) - [x0, y0])
        closed = len(s["pts"]) > 3 and np.hypot(*(np.asarray(s["pts"][0], float) - s["pts"][-1])) < 3
        out.append((g, s.get("id"), bool(closed)))
    return out


def account(sn, off, rasters, prob, shape, region=None):
    """Per-stage GT coverage and the first-loss attribution of finally-missed points."""
    pts, tags = [], []
    gj = np.asarray([(j[0] - off[0], j[1] - off[1]) for j in sn.get("junctions", [])], float).reshape(-1, 2)
    for g, sid, closed in gt_points(sn, off):
        if len(g) < 2:
            continue
        ends = np.stack([g[0], g[-1]])
        for q in g:
            pts.append(q)
            dj = np.hypot(*(gj - q).T).min() if len(gj) else 1e9
            de = np.hypot(*(ends - q).T).min() if not closed else 1e9
            tags.append(dict(junction=bool(dj <= 6), end=bool(de <= 6), loop=closed, sid=sid))
    pts = np.asarray(pts, float).reshape(-1, 2)
    if region is not None and len(pts):
        x = np.clip(pts[:, 0].round().astype(int), 0, shape[1] - 1)
        y = np.clip(pts[:, 1].round().astype(int), 0, shape[0] - 1)
        keep = region[y, x]
        pts = pts[keep]
        tags = [t for t, k in zip(tags, keep) if k]
    xi = np.clip(pts[:, 0].round().astype(int), 0, shape[1] - 1)
    yi = np.clip(pts[:, 1].round().astype(int), 0, shape[0] - 1)
    dist = {}
    for k in STAGES:
        r = rasters[k]
        d = cv2.distanceTransform((~r).astype(np.uint8), cv2.DIST_L2, 5) if r.any() else np.full(shape, 1e6, np.float32)
        dist[k] = d[yi, xi]
    cover = {k: float((dist[k] <= REACH).mean()) if len(pts) else float("nan") for k in STAGES}
    cover3 = {k: float((dist[k] <= TAU).mean()) if len(pts) else float("nan") for k in STAGES}
    faint = prob[yi, xi] < 0.5
    missed = dist["final"] > TAU
    chain = ("mask", "skel", "graph", "pruned", "bridged", "chains", "final")
    lost_at = []
    for i in np.nonzero(missed)[0]:
        st = next((k for k in chain if dist[k][i] > TAU), "final")
        if st == "final":
            st = "smooth/tau"       # every stage within 2 px but final > 3 px: smoothing / resampling drift
        lost_at.append(st)
    first = {k: int(sum(1 for s in lost_at if s == k)) for k in ("mask", "skel", "graph", "pruned", "bridged", "chains", "smooth/tau")}
    where = {}
    mi = np.nonzero(missed)[0]
    for tag in ("junction", "end", "loop"):
        where[tag] = int(sum(1 for i in mi if tags[i][tag]))
    where["faint"] = int(faint[mi].sum())
    where["other"] = int(sum(1 for i in mi if not (tags[i]["junction"] or tags[i]["end"] or tags[i]["loop"] or faint[i])))
    by_stage_where = {}
    for i, s in zip(mi, lost_at):
        t = "junction" if tags[i]["junction"] else "end" if tags[i]["end"] else "loop" if tags[i]["loop"] else "faint" if faint[i] else "other"
        by_stage_where.setdefault(s, {}).setdefault(t, 0)
        by_stage_where[s][t] += 1
    return dict(n_gt_pts=int(len(pts)), cover=cover, cover3=cover3, n_missed=int(missed.sum()), first_loss=first, where=where,
                stage_x_where=by_stage_where), dict(pts=pts, missed=missed, lost_at=lost_at, idx=mi)


COL = {"mask": (255, 0, 255), "skel": (255, 128, 0), "graph": (255, 255, 0), "pruned": (255, 0, 0), "bridged": (0, 200, 255),
       "chains": (160, 0, 255), "smooth/tau": (0, 255, 0)}


def overlay(crop, off, sn, rasters, info, path, scale=4, pad=12):
    """Box crop, x scale: grey image, final trace in cyan, mask skeleton not reached by the trace in pale blue, GT in thin white,
    missed GT points coloured by the stage where they were lost."""
    x0, y0 = off
    bx0, by0, bx1, by1 = [int(v) for v in sn["box"]]
    X0, Y0 = max(0, bx0 - x0 - pad), max(0, by0 - y0 - pad)
    X1, Y1 = min(crop.shape[1], bx1 - x0 + pad), min(crop.shape[0], by1 - y0 + pad)
    im = cv2.cvtColor(cv2.cvtColor(crop[Y0:Y1, X0:X1], cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
    im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    im = (im * 0.75).astype(np.uint8)

    def dots(r, col, rad):
        ys, xs = np.nonzero(r[Y0:Y1, X0:X1])
        for y, x in zip(ys, xs):
            cv2.circle(im, (int(x * scale + scale // 2), int(y * scale + scale // 2)), rad, col, -1)
    far = cv2.distanceTransform((~rasters["final"]).astype(np.uint8), cv2.DIST_L2, 5) > 2.0
    dots(rasters["mskel"] & far, (120, 120, 255), 1)                    # mask skeleton the final trace does not reach
    dots(rasters["final"], (0, 230, 230), 1)
    for s in sn["strokes"]:
        q = (np.asarray(s["pts"], float) - [x0 + X0, y0 + Y0]) * scale + scale / 2
        cv2.polylines(im, [q.round().astype(np.int32).reshape(-1, 1, 2)], False, (255, 255, 255), 1, cv2.LINE_AA)
    for i, st in zip(info["idx"], info["lost_at"]):
        x, y = info["pts"][i]
        cv2.circle(im, (int((x - X0) * scale + scale / 2), int((y - Y0) * scale + scale / 2)), 3, COL[st], -1)
    yy = 14
    for k, c in COL.items():
        cv2.putText(im, "lost@" + k, (4, yy), cv2.FONT_HERSHEY_SIMPLEX, 0.4, c, 1, cv2.LINE_AA)
        yy += 14
    Image.fromarray(im).save(path)


def snippets():
    for f in DEV:
        g = json.loads((ROOT / f).read_text())
        for s in g["snippets"]:
            if s.get("strokes"):
                yield f, g.get("tracer", "?"), s


def run(images, cache, cfg, png_dir=None, prm=None, log=print):
    rows = []
    for f, tracer, sn in snippets():
        img = np.asarray(Image.open(Path(images) / sn["image"]).convert("RGB"))
        x0, y0, x1, y1 = window(img.shape, sn["box"])
        crop = np.ascontiguousarray(img[y0:y1, x0:x1])
        probs = E.load_probs(cache, f"{sn['page']}_{x0}_{y0}", crop, E.needs(cfg) | {"unet"})
        rasters, res = stage_rasters(crop, cfg, probs, prm)
        bx0, by0, bx1, by1 = sn["box"]
        region = np.zeros(crop.shape[:2], bool)
        if "target" in sn:      # regression cases: score the whole small box (no inset)
            region[max(0, by0 - y0):by1 - y0, max(0, bx0 - x0):bx1 - x0] = True
        else:
            region[max(0, by0 - y0 + 3):by1 - y0 - 3, max(0, bx0 - x0 + 3):bx1 - x0 - 3] = True
        acc, info = account(sn, (x0, y0), rasters, res["prob"], crop.shape[:2], region)
        acc.update(source=f, tracer=tracer, id=sn["id"])
        rows.append(acc)
        log(sn["id"], tracer, {k: round(v, 3) for k, v in acc["cover3"].items()}, acc["first_loss"])
        if png_dir:
            Path(png_dir).mkdir(parents=True, exist_ok=True)
            overlay(crop, (x0, y0), sn, rasters, info, Path(png_dir) / f"{sn['id']}_{tracer}.png",
                    scale=8 if "target" in sn else 4)
    tot = dict(n_gt_pts=sum(r["n_gt_pts"] for r in rows), n_missed=sum(r["n_missed"] for r in rows))
    for ck in ("cover", "cover3"):
        tot[ck] = {k: sum(r[ck][k] * r["n_gt_pts"] for r in rows) / max(1, tot["n_gt_pts"]) for k in rows[0][ck]}
    for key in ("first_loss", "where"):
        tot[key] = {k: sum(r[key][k] for r in rows) for k in rows[0][key]}
    sxw = {}
    for r in rows:
        for s, d in r["stage_x_where"].items():
            for t, n in d.items():
                sxw.setdefault(s, {}).setdefault(t, 0)
                sxw[s][t] += n
    tot["stage_x_where"] = sxw
    return dict(cfg=cfg, rows=rows, total=tot)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True); ap.add_argument("--cache", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--png")
    ap.add_argument("--cfg", default="v2.3.1", help="rung name in docs/stroketrace/v2_ladder.json, or a JSON config")
    a = ap.parse_args(argv)
    cfg = json.loads(a.cfg) if a.cfg.startswith("{") else json.loads((ROOT / "docs/stroketrace/v2_ladder.json").read_text())["configs"][a.cfg]
    r = run(a.images, a.cache, cfg, a.png)
    r["rung"] = a.cfg
    Path(a.out).write_text(json.dumps(r, indent=1, default=float))
    print(json.dumps(r["total"], indent=1))


if __name__ == "__main__":
    main()
