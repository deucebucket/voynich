"""Validation on hand-traced real snippets (GT JSON from tools/stroketrace/gt.py workflow).

python3 -m tools.stroketrace.validate_real --gt A.json B.json --images DIR --out DIR --conditions COND.json
       [--synth SYNTH_METRICS.json] [--manifest M --deskew-dir D]

For every snippet a 1024 x 1024 window around it is processed exactly as a page tile is (same view
statistics regime as the page run), then scored inside the snippet box (3 px inset) against the
hand tracing. Methods: the best single view/threshold picked on synthetic train tiles, the next
four singles, the unweighted vote and the learned fusion (both with their synthetic-picked
hysteresis thresholds). Snippets traced by both tracers give the inter-tracer agreement (the
noise floor of the ground truth). Foreign strokes: hand-marked interline strokes are matched to
traced strokes and the tool's cross flag and origin line are compared with the hand judgement.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

from . import enhance, lines as LN, metrics as M, trace as T
from .geometry import Geometry

WIN = 1024


def window(img_shape, box):
    H, W = img_shape[:2]
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    x0 = int(np.clip(cx - WIN // 2, 0, max(0, W - WIN)))
    y0 = int(np.clip(cy - WIN // 2, 0, max(0, H - WIN)))
    return x0, y0, min(W, x0 + WIN), min(H, y0 + WIN)


def methods_from_synth(sm):
    picks = sm["picks"]
    singles = [k for k in sm["train_mean_cl_f"] if k.startswith("single:")][:5]
    thr = lambda k: tuple(float(v) for v in k.split("@")[1].split("/")) if "@" in k else (0.5, 0.5)
    out = {k: (0.5, 0.5) for k in singles}
    out["ensemble:vote"] = thr(picks["vote"])
    out["ensemble:learned"] = thr(picks["learned"])
    return out, picks["best_single"]


def run_snippet(sn, img, model, methods):
    x0, y0, x1, y1 = window(img.shape, sn["box"])
    crop = img[y0:y1, x0:x1]
    names, V, vnames, votes, aux = enhance.views(crop, 6.0)
    vf = enhance.vote_fraction(votes)
    probs = {"ensemble:vote": vf, "ensemble:learned": enhance.lr_prob(enhance.feature_stack(V, votes, vf), model)}
    for n, v in zip(vnames, votes):
        probs["single:" + n] = v.astype(np.float32)
    bx0, by0, bx1, by1 = sn["box"]
    region = np.zeros(crop.shape[:2], bool)
    region[by0 - y0 + 3:by1 - y0 - 3, bx0 - x0 + 3:bx1 - x0 - 3] = True
    gt = [np.asarray(s["pts"], float) - [x0, y0] for s in sn["strokes"]]
    gj = [(j[0] - x0, j[1] - y0) for j in sn.get("junctions", [])]
    res, traces = {}, {}
    for m, (th, tl) in methods.items():
        key = m.split("@")[0]
        r = T.trace_image(crop, prm=dict(t_hi=th, t_lo=tl), prob=probs[key], keep_maps=True)
        pred = [s["dense"] for s in r["strokes"]]
        res[m] = M.evaluate(gt, pred, crop.shape[:2], gj, r["junctions"], region=region)
        traces[m] = r
    ghost = sn.get("ghost") or []
    if ghost:
        g = [np.asarray(s["pts"], float) - [x0, y0] for s in ghost]
        dm = M.dist_map([s["dense"] for s in traces["ensemble:learned"]["strokes"]], crop.shape[:2])
        gp = np.concatenate([M.resample_xy(q) for q in g])
        res["ghost_traced_share"] = float((dm[np.clip(gp[:, 1].round().astype(int), 0, crop.shape[0] - 1),
                                              np.clip(gp[:, 0].round().astype(int), 0, crop.shape[1] - 1)] <= 3).mean())
    return res, traces, (x0, y0), crop, dict(vf=vf, learned=probs["ensemble:learned"])


def foreign_check(sn, trace_res, offset, geo):
    """Hand-marked foreign strokes vs the tool's cross flag and origin (page line geometry)."""
    out = []
    if not sn.get("foreign") or geo is None or not geo["lines"]:
        return out
    x0, y0 = offset
    strokes = []
    for i, s in enumerate(trace_res["strokes"]):
        s2 = dict(s)
        s2["dense"] = np.asarray(s["dense"]) + [x0, y0]
        s2["id"] = f"t{i}"
        strokes.append(s2)
    LN.assign(strokes, geo["lines"], geo["theta"], geo["ty"])
    gts = {s["id"]: s for s in sn["strokes"]}
    for f in sn["foreign"]:
        g = gts.get(f["stroke"])
        if g is None:
            continue
        G = M.resample_xy(np.asarray(g["pts"], float))
        best, bc = None, 0.0
        for s in strokes:
            D = s["dense"]
            d = np.min(np.hypot(G[:, None, 0] - D[None, :, 0], G[:, None, 1] - D[None, :, 1]), 1)
            c = float((d <= 3).mean())
            if c > bc:
                best, bc = s, c
        # compare by position: the hand line ids and the page geometry's ids can differ (e.g. a line the
        # geometry skipped), so each side's origin is turned into the y of that line and matched
        def hand_cy(lid):
            ys = [p[1] for s in sn["strokes"] if str(s.get("line")) == str(lid) and not any(
                  ff["stroke"] == s["id"] for ff in sn["foreign"]) for p in s["pts"]]
            return float(np.median(ys)) if ys else None
        lines_by_id = {l["id"]: l for l in geo["lines"]}
        def tool_cy(lid):
            l = lines_by_id.get(lid)
            if l is None:
                return None
            c, s_ = np.cos(geo["theta"]), np.sin(geo["theta"])
            xm = float(np.median(G[:, 0]))
            # invert y' = -x s + y c + ty at the stroke's x
            return (l["cy"] - geo["ty"] + xm * s_) / c
        hf, hi = hand_cy(f["from_line"]), hand_cy(f["into_line"])
        to = best.get("origin") if best else None
        tc = tool_cy(to) if to not in (None, "uncertain") else None
        verdict = None
        if tc is not None and hf is not None and hi is not None:
            verdict = "agree" if abs(tc - hf) < abs(tc - hi) else "disagree"
        elif best is not None and best.get("cross") and to == "uncertain":
            verdict = "uncertain"
        out.append(dict(snippet=sn["id"], stroke=f["stroke"], hand_from=str(f["from_line"]), hand_into=str(f["into_line"]),
                        verdict=verdict, hand_from_y=hf, tool_origin_y=tc,
                        cover=round(bc, 2), flagged=bool(best and best.get("cross")),
                        tool_origin=best.get("origin") if best else None, tool_conf=best.get("origin_conf") if best else None,
                        tool_lines=best.get("lines_touched") if best else None, why=best.get("origin_why") if best else None,
                        hand_note=f.get("note", "")))
    return out


def hand_lines(sn):
    """Line geometry from the hand tracing itself: per hand line label, cy = median y of its (non-foreign)
    strokes, x extent from them, pitch = spacing of the line centres (unrotated frame)."""
    foreign = {f["stroke"] for f in sn.get("foreign", [])}
    by = {}
    for s in sn["strokes"]:
        if s.get("cls", "text") != "text" or s["id"] in foreign or s.get("line") in (None, ""):
            continue
        by.setdefault(str(s["line"]), []).extend(s["pts"])
    if len(by) < 2:
        return None
    ls = sorted(((k, float(np.median([p[1] for p in v])), float(min(p[0] for p in v)), float(max(p[0] for p in v)))
                 for k, v in by.items()), key=lambda t: t[1])
    gaps = np.diff([t[1] for t in ls])
    pitch = float(np.median(gaps)) if len(gaps) else 60.0
    return dict(source="hand", theta=0.0, ty=0.0,
                lines=[dict(id=k, cy=cy, pitch=pitch, x0=x0, x1=x1) for k, cy, x0, x1 in ls])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", nargs="+", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--conditions", required=True)
    ap.add_argument("--synth", required=True)
    ap.add_argument("--model", default=str(Path(__file__).with_name("fusion_model.json")))
    ap.add_argument("--manifest"); ap.add_argument("--deskew-dir"); ap.add_argument("--boxes")
    a = ap.parse_args(argv)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cond = json.loads(Path(a.conditions).read_text())
    model = json.loads(Path(a.model).read_text())
    methods, best_single = methods_from_synth(json.loads(Path(a.synth).read_text()))
    geo_src = Geometry(a.manifest, a.deskew_dir, a.boxes)
    gts = [json.loads(Path(p).read_text()) for p in a.gt]
    by_snip = {}
    for g in gts:
        for sn in g["snippets"]:
            by_snip.setdefault(sn["id"], []).append((g.get("tracer", "?"), sn))
    imgs = {}
    rows, foreign, agree, per = [], [], [], {}
    for sid, lst in sorted(by_snip.items()):
        tracer, sn = lst[0]
        f = sn["image"]
        if f not in imgs:
            imgs = {f: np.asarray(Image.open(Path(a.images) / f).convert("RGB"))}
        img = imgs[f]
        res, traces, off, crop, probs = run_snippet(sn, img, model, methods)
        per[sid] = dict(condition=cond.get(sid, "?"), tracer=tracer, n_gt_strokes=len(sn["strokes"]),
                        n_gt_junctions=len(sn.get("junctions", [])), metrics=res)
        H, W = img.shape[:2]
        geo = geo_src.lines_for(sn["page"], W, H)
        for fc in foreign_check(sn, traces["ensemble:learned"], off, geo):
            fc["geometry"] = "page (" + geo["source"] + ")"
            foreign.append(fc)
        hl = hand_lines(sn)
        if hl is not None:
            for fc in foreign_check(sn, traces["ensemble:learned"], off, hl):
                fc["geometry"] = "hand-traced line positions"
                fc["verdict"] = ("agree" if fc["tool_origin"] == fc["hand_from"] else
                                 "uncertain" if fc["tool_origin"] == "uncertain" else
                                 "not flagged" if not fc["flagged"] else "disagree")
                foreign.append(fc)
        if len(lst) > 1:            # inter-tracer agreement: tracer 2 scored against tracer 1
            (_, s1), (_, s2) = lst[0], lst[1]
            bx = s1["box"]
            reg = np.zeros((H, W), bool); reg[bx[1] + 3:bx[3] - 3, bx[0] + 3:bx[2] - 3] = True
            agree.append(dict(snippet=sid, **M.evaluate([np.asarray(s["pts"], float) for s in s1["strokes"]],
                                                        [np.asarray(s["pts"], float) for s in s2["strokes"]], (H, W),
                                                        s1.get("junctions", []), s2.get("junctions", []), region=reg)))
            res2, _, _, _, _ = run_snippet(s2, img, model, methods)
            per[sid + "#B"] = dict(condition=cond.get(sid, "?"), tracer=lst[1][0], n_gt_strokes=len(s2["strokes"]),
                                   n_gt_junctions=len(s2.get("junctions", [])), metrics=res2)
        # before/after figure: original | flattened | vote | learned | trace
        bx0, by0, bx1, by1 = sn["box"]
        m = 12
        sl = (slice(max(0, by0 - off[1] - m), by1 - off[1] + m), slice(max(0, bx0 - off[0] - m), bx1 - off[0] + m))
        o = cv2.cvtColor(crop[sl], cv2.COLOR_RGB2BGR)
        g = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY).astype(np.float32)
        fl = np.clip(g / enhance.background(g, 6.0) * 220, 0, 255).astype(np.uint8)[sl]
        pv = (255 - probs["vf"][sl] * 255).astype(np.uint8)
        pl = (255 - probs["learned"][sl] * 255).astype(np.uint8)
        tr = o.copy()
        for s in traces["ensemble:learned"]["strokes"]:
            p = (np.asarray(s["pts"]) - [sl[1].start, sl[0].start]).round().astype(np.int32).reshape(-1, 1, 2)
            cv2.polylines(tr, [p], False, (0, 0, 255), 1)
        panels = [o, cv2.cvtColor(fl, cv2.COLOR_GRAY2BGR), cv2.cvtColor(pv, cv2.COLOR_GRAY2BGR), cv2.cvtColor(pl, cv2.COLOR_GRAY2BGR), tr]
        z = 3
        panels = [cv2.resize(p, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST) for p in panels]
        lab = ["original", "flattened (vellum divided out)", "vote fraction (all views)", "learned fusion", "trace (learned)"]
        for p, t in zip(panels, lab):
            cv2.putText(p, t, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 0, 0), 2)
        cv2.imwrite(str(out / f"enhance_{sid}.jpg"), np.vstack(panels), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(sid, per[sid]["condition"], {k: round(v["cl_f"], 3) for k, v in res.items() if isinstance(v, dict)}, flush=True)
    # pooled table by condition
    table = {}
    for meth in methods:
        for c in sorted(set(v["condition"] for v in per.values())) + ["all"]:
            rs = [v["metrics"][meth] for k, v in per.items() if "#" not in k and (c == "all" or v["condition"] == c)]
            if rs:
                table.setdefault(meth, {})[c] = M.pool(rs)
    res = dict(methods={k: list(v) for k, v in methods.items()}, best_single_synth=best_single, table=table,
               per_snippet=per, inter_tracer=agree, foreign=foreign)
    (out / "real_metrics.json").write_text(json.dumps(res, indent=1, default=float))
    for meth in methods:
        print(meth, {c: (round(t["cl_f"], 3), round(t["mean_dist"], 2)) for c, t in table[meth].items()})
    print("inter-tracer", [(x["snippet"], round(x["cl_f"], 3), round(x["mean_dist"], 2)) for x in agree])
    print("foreign", json.dumps(foreign, indent=1))


if __name__ == "__main__":
    main()
