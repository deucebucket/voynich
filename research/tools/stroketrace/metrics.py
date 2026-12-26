"""Accuracy of a trace against ground-truth centrelines.

GT and predictions are lists of polylines in pixel (x, y). Everything is resampled at 1 px.

- centreline precision / recall at tolerance tau: share of predicted (GT) centreline length lying
  within tau px of the GT (predicted) centreline; F = harmonic mean.
- mean distance: mean distance (px) of the matched points (within tau), both directions pooled;
  `mean_dist_all` clips unmatched GT points at 2 x tau so missing ink is not hidden.
- stroke recall: GT strokes with >= cover of their length within tau of the prediction;
  stroke precision: predicted strokes with >= cover of their length within tau of the GT.
- junctions: GT junction points matched one-to-one (greedy, nearest first) to predicted junction
  points within jtol px; recall, precision.
- ink mask F1 (when a GT mask exists).
"""
import numpy as np
import cv2


def resample_xy(pts, step=1.0):
    pts = np.asarray(pts, np.float64)
    if len(pts) < 2:
        return pts
    d = np.sqrt((np.diff(pts, axis=0) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] == 0:
        return pts[:1]
    t = np.arange(0, s[-1] + 1e-9, step)
    return np.stack([np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])], 1)


def raster(polys, shape):
    m = np.zeros(shape, np.uint8)
    for p in polys:
        q = resample_xy(p, 0.5)
        if len(q) == 0:
            continue
        x = np.clip(q[:, 0].round().astype(int), 0, shape[1] - 1)
        y = np.clip(q[:, 1].round().astype(int), 0, shape[0] - 1)
        m[y, x] = 1
    return m


def dist_map(polys, shape):
    m = raster(polys, shape)
    if not m.any():
        return np.full(shape, 1e6, np.float32)
    return cv2.distanceTransform((1 - m).astype(np.uint8), cv2.DIST_L2, 5)


def _sample(dm, pts):
    x = np.clip(pts[:, 0].round().astype(int), 0, dm.shape[1] - 1)
    y = np.clip(pts[:, 1].round().astype(int), 0, dm.shape[0] - 1)
    return dm[y, x]


def match_points(a, b, tol):
    a, b = np.asarray(a, float).reshape(-1, 2), np.asarray(b, float).reshape(-1, 2)
    if len(a) == 0 or len(b) == 0:
        return 0
    d = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1])
    pairs = np.argwhere(d <= tol)
    order = np.argsort(d[pairs[:, 0], pairs[:, 1]])
    ua, ub, n = set(), set(), 0
    for i, j in pairs[order]:
        if i in ua or j in ub:
            continue
        ua.add(i); ub.add(j); n += 1
    return n


def evaluate(gt_polys, pred_polys, shape, gt_junc=(), pred_junc=(), tau=3.0, cover=0.8, jtol=6.0, region=None):
    """region: optional bool mask; only points inside it are scored (for crops with margins)."""
    gt = [resample_xy(p) for p in gt_polys if len(p) >= 2]
    pr = [resample_xy(p) for p in pred_polys if len(p) >= 2]
    if region is not None:
        def inside(q):
            if len(q) == 0:
                return q
            x = np.clip(q[:, 0].round().astype(int), 0, shape[1] - 1)
            y = np.clip(q[:, 1].round().astype(int), 0, shape[0] - 1)
            return q[region[y, x]]
        gt = [inside(q) for q in gt]
        pr = [inside(q) for q in pr]
        gt = [q for q in gt if len(q) >= 2]
        pr = [q for q in pr if len(q) >= 2]
        gt_junc = [j for j in gt_junc if region[int(round(min(max(j[1], 0), shape[0] - 1))), int(round(min(max(j[0], 0), shape[1] - 1)))]]
        pred_junc = [j for j in pred_junc if region[int(round(min(max(j[1], 0), shape[0] - 1))), int(round(min(max(j[0], 0), shape[1] - 1)))]]
    dg = dist_map(gt, shape)
    dp = dist_map(pr, shape)
    d_pred = [_sample(dg, q) for q in pr]
    d_gt = [_sample(dp, q) for q in gt]
    allp = np.concatenate(d_pred) if d_pred else np.zeros(0)
    allg = np.concatenate(d_gt) if d_gt else np.zeros(0)
    prec = float((allp <= tau).mean()) if len(allp) else 0.0
    rec = float((allg <= tau).mean()) if len(allg) else 0.0
    f = 2 * prec * rec / (prec + rec) if prec + rec > 0 else 0.0
    matched = np.concatenate([allp[allp <= tau], allg[allg <= tau]]) if len(allp) + len(allg) else np.zeros(0)
    mean_d = float(matched.mean()) if len(matched) else float("nan")
    mean_all = float(np.minimum(allg, 2 * tau).mean()) if len(allg) else float("nan")
    s_rec = float(np.mean([(d <= tau).mean() >= cover for d in d_gt])) if d_gt else 0.0
    s_prec = float(np.mean([(d <= tau).mean() >= cover for d in d_pred])) if d_pred else 0.0
    nm = match_points(gt_junc, pred_junc, jtol)
    j_rec = nm / len(gt_junc) if len(gt_junc) else float("nan")
    j_prec = nm / len(pred_junc) if len(pred_junc) else float("nan")
    return dict(cl_precision=prec, cl_recall=rec, cl_f=f, mean_dist=mean_d, mean_dist_all=mean_all,
                stroke_recall=s_rec, stroke_precision=s_prec, n_gt_strokes=len(gt), n_pred_strokes=len(pr),
                junction_recall=j_rec, junction_precision=j_prec, n_gt_junc=len(gt_junc), n_pred_junc=len(pred_junc),
                gt_len=float(len(allg)), pred_len=float(len(allp)))


def mask_f1(pred, gt, region=None):
    if region is not None:
        pred, gt = pred[region], gt[region]
    tp = float((pred & gt).sum())
    p = tp / max(pred.sum(), 1)
    r = tp / max(gt.sum(), 1)
    return dict(mask_precision=p, mask_recall=r, mask_f1=2 * p * r / (p + r) if p + r else 0.0)


def pool(rows, keys=None):
    """Length-weighted pooling of per-tile metric dicts (rates weighted by their denominators)."""
    out = {}
    if not rows:
        return out
    def wavg(k, wk):
        num = sum(r[k] * r[wk] for r in rows if r.get(k) == r.get(k) and r.get(wk))
        den = sum(r[wk] for r in rows if r.get(k) == r.get(k) and r.get(wk))
        return num / den if den else float("nan")
    out["cl_precision"] = wavg("cl_precision", "pred_len")
    out["cl_recall"] = wavg("cl_recall", "gt_len")
    p, r = out["cl_precision"], out["cl_recall"]
    out["cl_f"] = 2 * p * r / (p + r) if p + r else 0.0
    out["mean_dist"] = float(np.nanmean([r["mean_dist"] for r in rows]))
    out["mean_dist_all"] = wavg("mean_dist_all", "gt_len")
    out["stroke_recall"] = wavg("stroke_recall", "n_gt_strokes")
    out["stroke_precision"] = wavg("stroke_precision", "n_pred_strokes")
    out["junction_recall"] = wavg("junction_recall", "n_gt_junc")
    out["junction_precision"] = wavg("junction_precision", "n_pred_junc")
    for k in ("n_gt_strokes", "n_pred_strokes", "n_gt_junc", "n_pred_junc"):
        out[k] = int(sum(r[k] for r in rows))
    if all("mask_f1" in r for r in rows):
        out["mask_f1"] = float(np.mean([r["mask_f1"] for r in rows]))
    out["n_tiles"] = len(rows)
    return out
