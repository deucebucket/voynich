"""Two-tracer adjudication for the held-out ground truth (V2_PLAN.md section 2).

python3 -m tools.stroketrace.v2.adjudicate prepare --a A1.json A2.json ... --b B1.json ... --images DIR --out DIR
    -> DIR/gt_A.json, DIR/gt_B.json (merged per team), DIR/disputes.json, DIR/sheets/<id>.png
python3 -m tools.stroketrace.v2.adjudicate apply --dir DIR --decisions DECISIONS.json --out GT.json

Agreement: a stroke of one tracer is agreed when >= 80 % of its length lies within 3 px of the union of the
other tracer's strokes. Agreed strokes enter the final truth with tracer A's polyline. Strokes that are not
agreed (A-only, B-only) are disputed; the adjudicator keeps or drops each. Junctions: A/B pairs within 6 px
(one-to-one, nearest first) are agreed and enter at their midpoint; the rest are disputed. Direction: a
stroke marked dir "sure" by either tracer is listed for confirmation (both sure and same order = agreed).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

from .. import metrics as M


def merge(files, team):
    sn = {}
    for f in files:
        for s in json.loads(Path(f).read_text())["snippets"]:
            s = dict(s, tracer=json.loads(Path(f).read_text()).get("tracer", team))
            sn[s["id"]] = s
    return dict(tracer=team, snippets=[sn[k] for k in sorted(sn)])


def cover(poly, others, tol=3.0):
    P = M.resample_xy(np.asarray(poly, float))
    if len(P) < 2 or not others:
        return 0.0
    Q = np.concatenate([M.resample_xy(np.asarray(o, float)) for o in others if len(o) >= 2])
    d = np.min(np.hypot(P[:, None, 0] - Q[None, :, 0], P[:, None, 1] - Q[None, :, 1]), 1)
    return float((d <= tol).mean())


def match_junctions(ja, jb, tol=6.0):
    ja, jb = np.asarray(ja, float).reshape(-1, 2), np.asarray(jb, float).reshape(-1, 2)
    pairs, ua, ub = [], set(), set()
    if len(ja) and len(jb):
        d = np.hypot(ja[:, None, 0] - jb[None, :, 0], ja[:, None, 1] - jb[None, :, 1])
        for i, j in sorted(np.argwhere(d <= tol).tolist(), key=lambda ij: d[ij[0], ij[1]]):
            if i in ua or j in ub:
                continue
            ua.add(i); ub.add(j); pairs.append((i, j))
    return pairs, [i for i in range(len(ja)) if i not in ua], [j for j in range(len(jb)) if j not in ub]


def prepare(a_files, b_files, images, out):
    out = Path(out); (out / "sheets").mkdir(parents=True, exist_ok=True)
    A, B = merge(a_files, "A"), merge(b_files, "B")
    (out / "gt_A.json").write_text(json.dumps(A, indent=1)); (out / "gt_B.json").write_text(json.dumps(B, indent=1))
    bmap = {s["id"]: s for s in B["snippets"]}
    disputes = {}
    for sa in A["snippets"]:
        sb = bmap.get(sa["id"])
        if sb is None:
            continue
        pa = [s["pts"] for s in sa["strokes"] if len(s["pts"]) >= 2]
        pb = [s["pts"] for s in sb["strokes"] if len(s["pts"]) >= 2]
        a_only = [s for s in sa["strokes"] if len(s["pts"]) >= 2 and cover(s["pts"], pb) < 0.8]
        b_only = [s for s in sb["strokes"] if len(s["pts"]) >= 2 and cover(s["pts"], pa) < 0.8]
        pairs, ja, jb = match_junctions(sa.get("junctions", []), sb.get("junctions", []))
        dirs = [dict(tracer="A", stroke=s["id"], why=s.get("dir_why", "")) for s in sa["strokes"] if s.get("dir") == "sure"] + \
               [dict(tracer="B", stroke=s["id"], why=s.get("dir_why", "")) for s in sb["strokes"] if s.get("dir") == "sure"]
        disputes[sa["id"]] = dict(a_only=[s["id"] for s in a_only], b_only=[s["id"] for s in b_only],
                                  a_junctions=[sa["junctions"][i] for i in ja], b_junctions=[sb["junctions"][j] for j in jb],
                                  agreed_junctions=len(pairs), n_a=len(sa["strokes"]), n_b=len(sb["strokes"]), direction=dirs)
        # sheet: original | A-only red + B-only blue over a faint agreed layer, 5x
        img = np.asarray(Image.open(Path(images) / sa["image"]).convert("RGB"))
        x0, y0, x1, y1 = sa["box"]; m = 8
        X0, Y0 = max(0, x0 - m), max(0, y0 - m)
        crop = cv2.cvtColor(img[Y0:y1 + m, X0:x1 + m], cv2.COLOR_RGB2BGR)
        z = 5
        base = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
        ov = base.copy()
        T = lambda p: ((np.asarray(p, float) - [X0, Y0]) * z + (z - 1) / 2).round().astype(np.int32).reshape(-1, 1, 2)
        for s in sa["strokes"]:
            if s not in a_only and len(s["pts"]) >= 2:
                cv2.polylines(ov, [T(s["pts"])], False, (0, 170, 0), 1)
        for s in a_only:
            cv2.polylines(ov, [T(s["pts"])], False, (0, 0, 230), 2)
            q = T(s["pts"])[len(s["pts"]) // 2, 0]
            cv2.putText(ov, "a:" + s["id"], (int(q[0]) + 3, int(q[1]) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1)
        for s in b_only:
            cv2.polylines(ov, [T(s["pts"])], False, (230, 80, 0), 2)
            q = T(s["pts"])[len(s["pts"]) // 2, 0]
            cv2.putText(ov, "b:" + s["id"], (int(q[0]) + 3, int(q[1]) + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 60, 0), 1)
        for k, j in enumerate(disputes[sa["id"]]["a_junctions"]):
            q = T([j])[0, 0]; cv2.circle(ov, (int(q[0]), int(q[1])), 9, (0, 0, 230), 1)
            cv2.putText(ov, f"ja{k}", (int(q[0]) + 9, int(q[1])), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 200), 1)
        for k, j in enumerate(disputes[sa["id"]]["b_junctions"]):
            q = T([j])[0, 0]; cv2.circle(ov, (int(q[0]), int(q[1])), 11, (230, 80, 0), 1)
            cv2.putText(ov, f"jb{k}", (int(q[0]) + 11, int(q[1]) + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 60, 0), 1)
        cv2.rectangle(ov, tuple(T([[x0, y0]])[0, 0]), tuple(T([[x1, y1]])[0, 0]), (120, 120, 120), 1)
        cv2.imwrite(str(out / "sheets" / f"{sa['id']}.png"), np.vstack([base, ov]))
    (out / "disputes.json").write_text(json.dumps(disputes, indent=1))
    n = sum(len(d["a_only"]) + len(d["b_only"]) for d in disputes.values())
    print(len(disputes), "snippets,", n, "disputed strokes,",
          sum(len(d["a_junctions"]) + len(d["b_junctions"]) for d in disputes.values()), "disputed junctions")


def agreement(dirpath, images=None):
    """Inter-tracer agreement per snippet (B scored against A with v1 metrics, inside the box)."""
    d = Path(dirpath)
    A = {s["id"]: s for s in json.loads((d / "gt_A.json").read_text())["snippets"]}
    B = {s["id"]: s for s in json.loads((d / "gt_B.json").read_text())["snippets"]}
    rows = {}
    for k in sorted(set(A) & set(B)):
        a, b = A[k], B[k]
        x0, y0, x1, y1 = a["box"]
        shape = (y1 + 20, x1 + 20)
        reg = np.zeros(shape, bool); reg[y0 + 3:y1 - 3, x0 + 3:x1 - 3] = True
        rows[k] = dict(condition=a.get("condition"), metrics=M.evaluate([np.asarray(s["pts"], float) for s in a["strokes"]],
                                                                         [np.asarray(s["pts"], float) for s in b["strokes"]], shape,
                                                                         a.get("junctions", []), b.get("junctions", []), region=reg))
    return rows


def apply(dirpath, decisions, out):
    d = Path(dirpath)
    A = {s["id"]: s for s in json.loads((d / "gt_A.json").read_text())["snippets"]}
    B = {s["id"]: s for s in json.loads((d / "gt_B.json").read_text())["snippets"]}
    disp = json.loads((d / "disputes.json").read_text())
    dec = json.loads(Path(decisions).read_text())
    final = []
    for k in sorted(disp):
        a, b, ds, dk = A[k], B[k], disp[k], dec.get(k, {})
        keep_a = set(dk.get("keep_a", [])); keep_b = set(dk.get("keep_b", []))
        strokes = []
        for s in a["strokes"]:
            if len(s["pts"]) < 2:
                continue
            if s["id"] not in ds["a_only"] or s["id"] in keep_a:
                strokes.append(dict(s, id="A." + s["id"], src="A" if s["id"] in ds["a_only"] else "agreed"))
        for s in b["strokes"]:
            if s["id"] in ds["b_only"] and s["id"] in keep_b:
                strokes.append(dict(s, id="B." + s["id"], src="B"))
        pairs, ja, jb = match_junctions(a.get("junctions", []), b.get("junctions", []))
        junc = [[(a["junctions"][i][0] + b["junctions"][j][0]) / 2, (a["junctions"][i][1] + b["junctions"][j][1]) / 2] for i, j in pairs]
        junc += [a["junctions"][i] for n_, i in enumerate(ja) if f"ja{n_}" in set(dk.get("keep_junctions", []))]
        junc += [b["junctions"][j] for n_, j in enumerate(jb) if f"jb{n_}" in set(dk.get("keep_junctions", []))]
        dirs = []
        for x in ds["direction"]:
            conf = x["stroke"] in set(dk.get("confirm_direction_" + x["tracer"], []))
            src = a if x["tracer"] == "A" else b
            st = next(s for s in src["strokes"] if s["id"] == x["stroke"])
            if conf:
                dirs.append(dict(tracer=x["tracer"], pts=st["pts"], why=x["why"]))
        final.append(dict(id=k, page=a["page"], image=a["image"], box=a["box"], condition=a.get("condition"), hand=a.get("hand"),
                          section=a.get("section"), strokes=strokes, junctions=junc, direction_labels=dirs,
                          foreign=a.get("foreign", []), adjudication=dict(n_a_only=len(ds["a_only"]), n_b_only=len(ds["b_only"]),
                                                                          kept_a=sorted(keep_a), kept_b=sorted(keep_b),
                                                                          note=dk.get("note", ""))))
    Path(out).write_text(json.dumps(dict(tracer="adjudicated (A, B, adjudicator)", snippets=final), indent=1))
    print(len(final), "snippets,", sum(len(s["strokes"]) for s in final), "strokes,", sum(len(s["junctions"]) for s in final),
          "junctions,", sum(len(s["direction_labels"]) for s in final), "direction labels")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--a", nargs="*"); ap.add_argument("--b", nargs="*"); ap.add_argument("--images")
    ap.add_argument("--out"); ap.add_argument("--dir"); ap.add_argument("--decisions")
    a = ap.parse_args(argv)
    if a.cmd == "prepare":
        prepare(a.a, a.b, a.images, a.out)
    elif a.cmd == "apply":
        apply(a.dir, a.decisions, a.out)
    elif a.cmd == "agreement":
        r = agreement(a.dir)
        Path(a.out).write_text(json.dumps(r, indent=1, default=float))
        for c in sorted({v["condition"] for v in r.values()}) + ["all"]:
            p = M.pool([v["metrics"] for v in r.values() if c == "all" or v["condition"] == c])
            print(c, {k: round(v, 3) for k, v in p.items() if isinstance(v, float)})


if __name__ == "__main__":
    main()
