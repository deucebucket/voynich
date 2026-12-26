"""Round 69: validate the by-eye text boxes, check them against round-17 line boxes (f79r, f80v, f81r),
assign paragraphs and labels to groups (PREREG69 section 3).
-> results69/textpos_check.json, results69/assign.json."""
import json, math, struct, zipfile, ast
import numpy as np
from PIL import Image
import lib69
from lib69 import PAGES, D69, R69, BASE

CHECK = ["f79r", "f80v", "f81r"]
PARA_MAX, LABEL_MAX = 0.10, 0.06


# --- round-17 line boxes on the scan (same mapping as tools/workshop_sync/boxes.py, copied here)
def _npy_header(f):
    assert f.read(6) == b"\x93NUMPY"
    major = f.read(1)[0]; f.read(1)
    n = struct.unpack("<H", f.read(2))[0] if major == 1 else struct.unpack("<I", f.read(4))[0]
    return ast.literal_eval(f.read(n).decode("latin1"))


def read_geometry(path):
    out = {}
    with zipfile.ZipFile(path) as z:
        for name in ("theta", "ty", "d"):
            with z.open(name + ".npy") as f:
                h = _npy_header(f)
                if name == "d":
                    out["shape"] = tuple(h["shape"])
                else:
                    out[name] = struct.unpack("<d", f.read(8))[0]
    return out["theta"], out["ty"], out["shape"]


def line_box(line, theta, ty, w, h):
    c, s = math.cos(theta), math.sin(theta)
    xp, yp = (line["x0"] + line["x1"]) / 2.0, line["cy"]
    y0 = yp - ty
    cx, cy = c * xp - s * y0, s * xp + c * y0
    bw, bh = abs(line["x1"] - line["x0"]), float(line["pitch"])
    return [max(cx - bw / 2, 0) / w, max(cy - bh / 2, 0) / h, min(cx + bw / 2, w) / w, min(cy + bh / 2, h) / h]


def r17_boxes(page):
    man = json.load(open(BASE / "results22/work/voynich_manifest.json"))
    pg = next(p for p in man["pages"] if p["id"] == page)
    theta, ty, shape = read_geometry(BASE / f"results17/cache/dark/{page}.npz")
    w, h = Image.open(lib69.lib66.image_for(page)).size
    s = math.sin(theta)
    ok = (h + int(abs(w * s)) + 6, w + int(abs(h * s)) + 4) == shape
    return ok, {ln["id"]: line_box(ln, theta, ty, w, h) for ln in pg["lines"]}


def iou(a, b):
    return lib69.lib66.iou(a, b)


def main():
    toks = lib69.page_tokens()
    F = lib69.figures()
    check = {"pages": {}, "validation": {}}
    assign = {"rule": {"paragraph_max_gap": PARA_MAX, "label_max_gap": LABEL_MAX}, "paragraphs": [], "labels": []}
    for p in PAGES:
        tp = json.load(open(D69 / f"textpos_{p}.json"))
        pars, labs = lib69.text_units(toks[p])
        got_p = {x["paragraph"]: x for x in tp["paragraphs"]}
        got_l = {x["label"]: x for x in tp["labels"]}
        errs = [f"paragraph {k} missing" for k in pars if k not in got_p or not got_p[k].get("pieces")]
        errs += [f"label {k} missing" for k in labs if k not in got_l]
        check["validation"][p] = {"errors": errs, "paragraphs": len(pars), "labels": len(labs),
                                  "labels_found": sum(1 for k in labs if got_l.get(k, {}).get("found")),
                                  "label_confidence": dict(__import__("collections").Counter(
                                      got_l[k].get("confidence") for k in labs if got_l.get(k, {}).get("found")))}
        figs = [f for f in F if f["page"] == p]
        groups = {}
        for f in figs:
            g = lib69.gid(f)
            if g:
                groups.setdefault(g, []).append(f["box"])

        def nearest_group(box):
            best = None
            for g, bs in groups.items():
                gap = min(lib69.box_gap(box, b) for b in bs)
                cd = min(math.dist(lib69.bcentre(box), lib69.bcentre(b)) for b in bs)
                if best is None or (gap, cd) < (best[0], best[1]):
                    best = (gap, cd, g)
            return best
        for k, r in pars.items():
            pieces = [pc["box"] for pc in got_p[k]["pieces"]]
            words = [t["w"] for ln in r["lines"].values() for t in ln]
            nb = None
            for b in pieces:
                x = nearest_group(b)
                if x and (nb is None or x[:2] < nb[:2]):
                    nb = x
            g = nb[2] if nb and nb[0] <= PARA_MAX else None
            assign["paragraphs"].append({"page": p, "id": k if k else f"{p}.unnumbered", "order": r["order"], "words": words, "boxes": pieces,
                                         "group": g, "gap": nb[0] if nb else None})
        for k, r in labs.items():
            x = got_l.get(k, {})
            if not x.get("found") or not x.get("box"):
                assign["labels"].append({"page": p, "id": k, "words": r["words"], "units": r["units"], "group": None,
                                         "found": False}); continue
            b = x["box"]
            best = None
            for f in figs:
                gap = lib69.box_gap(b, f["box"]); cd = math.dist(lib69.bcentre(b), lib69.bcentre(f["box"]))
                if best is None or (gap, cd) < best[:2]:
                    best = (gap, cd, f)
            g = lib69.gid(best[2]) if best and best[0] <= LABEL_MAX else None
            assign["labels"].append({"page": p, "id": k, "words": r["words"], "units": r["units"], "box": b,
                                     "group": g, "found": True, "confidence": x.get("confidence"),
                                     "nearest_figure": best[2]["figure"] if best else None, "gap": best[0] if best else None})
    # round-17 check
    ious = []
    for p in CHECK:
        ok, lb = r17_boxes(p)
        tp = json.load(open(D69 / f"textpos_{p}.json"))
        pars, _ = lib69.text_units(toks[p])
        rec = {"geometry_ok": ok, "paragraphs": {}}
        for k, r in pars.items():
            ids = [ln for ln in r["lines"] if ln in lb]
            if not ids:
                continue
            u17 = lib69.union([lb[i] for i in ids])
            ue = lib69.union([pc["box"] for pc in next(x for x in tp["paragraphs"] if x["paragraph"] == k)["pieces"]])
            v = iou(u17, ue); ious.append(v)
            rec["paragraphs"][k] = {"iou": v, "lines_boxed_r17": len(ids), "lines": len(r["lines"]), "r17": u17, "eye": ue}
        check["pages"][p] = rec
    check["median_iou"] = float(np.median(ious)) if ious else None
    check["n_paragraphs_compared"] = len(ious)
    check["gate"] = 0.5
    check["text_positions_reliable"] = bool(ious) and float(np.median(ious)) >= 0.5
    pa = [x for x in assign["paragraphs"]]; la = [x for x in assign["labels"]]
    check["assignment"] = {"paragraphs": len(pa), "paragraphs_assigned": sum(1 for x in pa if x["group"]),
                           "labels": len(la), "labels_found": sum(1 for x in la if x["found"]),
                           "labels_assigned": sum(1 for x in la if x["group"])}
    json.dump(check, open(R69 / "textpos_check.json", "w"), indent=1)
    json.dump(assign, open(R69 / "assign.json", "w"), indent=1)
    print(json.dumps({k: check[k] for k in ("median_iou", "n_paragraphs_compared", "text_positions_reliable", "assignment")}, indent=1))
    for p in PAGES:
        v = check["validation"][p]
        if v["errors"]:
            print(p, v["errors"])


if __name__ == "__main__":
    main()
