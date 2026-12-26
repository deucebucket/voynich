#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""v2 single-crop glyphs: clipping audit and re-crop (issue #181).

Stages:  audit   every v2 glyph drawn from a single crop: does the crop's own ink continue past the box / past the
                 pipeline's crop window?  -> results30/canon/clipping_audit.json (+ clipping_audit.png, made by
                 `sheet`; the box vs 2x expanded context).
         fix     re-crop the clipped image-box glyphs with an expanded window, keep the glyph's own connected ink
                 (neighbouring glyphs / other lines erased per the OWN table below), write exemplar PNGs and
                 v2_shapes.npz entries, mark `recropped` in index.json (after `eva_canon.py build`).
Usage: python3 tools/glyphs/v2_clipfix.py audit|sheet|fix|ba
"""
import json, sys
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from glyphs import eva_font as E, imageprep  # noqa: E402
from glyphs import eva_canon as C  # noqa: E402

CANON, V2 = C.CANON, C.V2
BIG = 90          # px of context around the box for the audit / re-crop


def items():
    return json.loads((V2 / "glyphs" / "index.json").read_text())["items"]


def single_items():
    return [i for i in items() if (i.get("source_crops") or {}).get("method") in
            ("v2 best exemplar (single crop)", "v1 single pick (kept)")]


def descriptor(it):
    """-> dict(kind, img, box, pad, rel, floor, xh, bottom_at, record) for image-box glyphs, else dict(kind=...)"""
    ex = it["exemplar"]; src = ex["src"]
    if src == "r35-box":
        return dict(kind="image", img=ex["img"], box=ex["box"], pad=12, rel=.45, floor=45, xh=E.IMG_XH, bottom_at=0.0)
    if src == "v1-pick":
        r = ex["record"]
        if r["kind"] == "image":
            return dict(kind="image", img=r["img"], box=r["box"], pad=r.get("pad", 30), rel=r.get("ink_rel", .45),
                        floor=r.get("ink_floor", 45), xh=r.get("xh", E.IMG_XH), bottom_at=r.get("bottom_at", 0.0), record=r)
        return dict(kind=r["kind"], record=r)
    if src == "r26-ring":
        return dict(kind="ring", key=ex["key"])
    return dict(kind=src)


def ink_big(ds, big=BIG):
    """darkness + binary ink in a BIG window around the box, threshold as the pipeline derives it from its own window"""
    x0, y0, x1, y1 = ds["box"]; pad = ds["pad"]
    g0 = imageprep.load_gray(E.SRC / ds["img"], crop=(x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    d0 = imageprep.darkness(g0, close_k=31).astype(np.float32)
    thr = max(ds["rel"] * np.percentile(d0, 99.7), ds["floor"])
    g = imageprep.load_gray(E.SRC / ds["img"], crop=(x0 - big, y0 - big, x1 + big, y1 + big))
    d = imageprep.darkness(g, close_k=31).astype(np.float32)
    ink = cv2.morphologyEx((d > thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return g, d, ink, thr


def own_components(ink, box_rel, big):
    """pipeline rule: components whose centre is in the box and area >= 12% of the largest of those"""
    n, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
    bx0, by0, bx1, by1 = box_rel
    cand = [i for i in range(1, n) if bx0 <= cen[i][0] <= bx1 and by0 <= cen[i][1] <= by1]
    keep = np.zeros(ink.shape, bool)
    if cand:
        bg = max(st[i, cv2.CC_STAT_AREA] for i in cand)
        for i in cand:
            if st[i, cv2.CC_STAT_AREA] >= max(.12 * bg, 25):
                keep |= lab == i
    return keep


def faint_own(d, ink, own, thr, frac=0.5):
    """own ink grown through fainter ink (>= frac*thr): faint pen tails / loops the strict threshold drops"""
    lo = cv2.morphologyEx((d > frac * thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(lo, 8)
    ids = np.unique(lab[own & (lab > 0)])
    return np.isin(lab, ids[ids > 0])


def audit_image(it, ds):
    x0, y0, x1, y1 = ds["box"]; pad = ds["pad"]; big = BIG
    g, d, ink, thr = ink_big(ds)
    rel_box = (big, big, big + x1 - x0, big + y1 - y0)
    own = own_components(ink, rel_box, big)
    win = (big - pad, big - pad, big + x1 - x0 + pad, big + y1 - y0 + pad)     # the window the pipeline used
    ys, xs = np.nonzero(own)
    out = dict(kind="image", img=ds["img"], box=ds["box"], pipeline_pad=pad)
    if not len(ys):
        out.update(clipped=False, note="no own ink found"); return out, (g, d, ink, own, win, rel_box)
    # ink of the own component outside the box, per side (extent past the box edge)
    over = dict(left=int(max(0, rel_box[0] - xs.min())), right=int(max(0, xs.max() + 1 - rel_box[2])),
                top=int(max(0, rel_box[1] - ys.min())), bottom=int(max(0, ys.max() + 1 - rel_box[3])))
    wover = dict(left=int(max(0, win[0] - xs.min())), right=int(max(0, xs.max() + 1 - win[2])),
                 top=int(max(0, win[1] - ys.min())), bottom=int(max(0, ys.max() + 1 - win[3])))
    # ink touching the box edge (1 px band inside) and continuing one px outside
    def edge_run(a, b):          # a: ink in band inside, b: ink just outside
        return int((a & b).sum())
    inkb = ink > 0
    X0, Y0, X1, Y1 = rel_box
    cross = dict(left=edge_run(own[Y0:Y1, X0], inkb[Y0:Y1, X0 - 1]), right=edge_run(own[Y0:Y1, X1 - 1], inkb[Y0:Y1, X1]),
                 top=edge_run(own[Y0, X0:X1], inkb[Y0 - 1, X0:X1]), bottom=edge_run(own[Y1 - 1, X0:X1], inkb[Y1, X0:X1]))
    w, h = x1 - x0, y1 - y0
    grow = (xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1) / float(w * h)
    fo = faint_own(d, ink, own, thr)
    fy, fx = np.nonzero(fo)
    fover = dict(left=int(max(0, win[0] - fx.min())), right=int(max(0, fx.max() + 1 - win[2])),
                 top=int(max(0, win[1] - fy.min())), bottom=int(max(0, fy.max() + 1 - win[3]))) if len(fy) else {}
    clipped_window = any(v >= 2 for v in wover.values())
    box_cross = [k for k, v in cross.items() if v >= 3]
    out.update(box_edge_crossing_px=cross, own_ink_beyond_box_px=over, own_ink_beyond_pipeline_window_px=wover, faint_ink_beyond_pipeline_window_px=fover,
               own_bbox_area_over_box_area=round(float(grow), 2),
               clipped=bool(clipped_window or (box_cross and max(over.values()) >= 4)),
               possible_faint_tail=bool(fover and max(fover.values()) >= 4),
               clipped_by_window=bool(clipped_window), sides_crossing_box=box_cross,
               touches_big_window_edge=bool(own[0].any() or own[-1].any() or own[:, 0].any() or own[:, -1].any()))
    return out, (g, d, ink, own, win, rel_box)


def audit_other(it, ds):
    """aligned / gallows / ring crops: not a fixed page box (line-geometry crops, or round-26 ring masks)"""
    k = ds["kind"]
    if k == "ring":
        z = np.load(E.R26 / "f57v_symbols" / "crops.npz")
        key = ds.get("key") or ds["record"]["key"]
        m = z[key + "|m"] > 0; g = z[key + "|g"]
        th, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        ink = (g < th) & m
        edge = int(ink[0].sum() + ink[-1].sum() + ink[:, 0].sum() + ink[:, -1].sum())
        return dict(kind="ring", key=key, ink_px_on_crop_edge=edge, clipped=bool(edge >= 6),
                    note="round-26 ring crop (rotated, masked); cannot be expanded here, flagged only")
    return dict(kind=k, clipped=False, note="line-geometry / gallows crop: not a fixed box; component-whole (gallows) or "
                                            "aligned cell with margin; checked on the sheet by eye, not box-clipped")


def stage_audit():
    res = {}; ctx = {}
    for it in single_items():
        ds = descriptor(it)
        if ds["kind"] == "image":
            r, c = audit_image(it, ds); ctx[it["id"]] = c
        else:
            r = audit_other(it, ds)
        r["status"] = it["status"]; r["method"] = it["source_crops"]["method"]; r["exemplar_src"] = it["exemplar"]["src"]
        res[it["id"]] = r
    summary = dict(n_single_crop=len(res), n_image_box=sum(1 for r in res.values() if r["kind"] == "image"),
                   n_clipped=sum(1 for r in res.values() if r.get("clipped")),
                   clipped=[k for k, r in res.items() if r.get("clipped")])
    (CANON / "clipping_audit.json").write_text(json.dumps(dict(
        rule="image-box glyphs: the pipeline keeps components centred in the box, inside box+pad; clipped = the glyph's own "
             "component (same threshold) reaches past that window, or crosses the box edge and runs on >= 4 px; ring crops: "
             "ink on the crop edge; gallows / aligned crops are not fixed boxes.", summary=summary, glyphs=res), indent=1))
    print(summary)


def stage_sheet(only=None):
    """contact sheet: per clipped glyph, box (red) + pipeline window (blue) on the page crop, 2x expanded context,
    strict own ink (green), faint extension (orange)"""
    A = json.loads((CANON / "clipping_audit.json").read_text())["glyphs"]
    its = {i["id"]: i for i in single_items()}
    ids = [k for k, r in A.items() if r.get("clipped") and r["kind"] == "image"] if not only else only
    tiles = []
    for k in ids:
        ds = descriptor(its[k]); g, d, ink, thr = ink_big(ds)
        x0, y0, x1, y1 = ds["box"]; big = BIG; pad = ds["pad"]
        own = own_components(ink, (big, big, big + x1 - x0, big + y1 - y0), big); fo = faint_own(d, ink, own, thr)
        base = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
        a = base.copy(); b = base.copy()
        b[fo & ~own] = (0, 150, 255); b[own] = (0, 180, 0)
        for im in (a, b):
            cv2.rectangle(im, (big, big), (big + x1 - x0, big + y1 - y0), (0, 0, 255), 1)
            cv2.rectangle(im, (big - pad, big - pad), (big + x1 - x0 + pad, big + y1 - y0 + pad), (255, 0, 0), 1)
        t = np.hstack([a, b]); t = cv2.resize(t, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        cv2.putText(t, k, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 0, 200), 2)
        tiles.append(t)
    cols = 2
    H = max(t.shape[0] for t in tiles); W = max(t.shape[1] for t in tiles)
    rows = [np.hstack([np.pad(t, ((0, H - t.shape[0]), (0, W - t.shape[1]), (0, 0)), constant_values=255) for t in tiles[i:i + cols]]
                      + [np.full((H, W, 3), 255, np.uint8)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    out = CANON / ("clipping_audit.png" if not only else "_tmp_sheet.png")
    cv2.imwrite(str(out), np.vstack(rows)); print(out, len(tiles))


# per-glyph overrides decided by eye: thr (multiplier on the pipeline threshold), erase (page-coordinate rects x0,y0,x1,y1
# dropped: neighbouring glyphs / other lines), box (page-coordinate seed box if the round-35 box is displaced),
# note (ownership remarks that end up in the audit)
MARGIN = 16      # px a glyph may extend past its box in the re-crop (0.6 x-height); beyond it, ink is a neighbour's
# the foreign stroke on @165 (page coordinates, x0,y0,x1,y1,width): diagonal tail of line 10's 'y' with its end hook ('<')
AT165_FOREIGN = [(1356, 2668, 1307, 2727, 7), (1309, 2722, 1325, 2741, 9)]
OVR = {
    "at135": dict(margin=(8, 8, 4, 8), note="narrow box; the 'o' to its right touches the glyph: cut at the box edge + 4 px"),
    "at165": dict(thr=0.6, clean_thr=0.15, manual_clipped=True,
                  erase=[[1216, 2786, 1500, 2900], [1216, 2762, 1338, 2900], [1216, 2608, 1500, 2697]],
                  erase_lines=AT165_FOREIGN,
                  note="f54r line 11 cho@165: foreign ink removed (issue #181, Owner's report): the long diagonal and the '<' at its end "
                       "are the descending tail of the last glyph (y) of the word on line 10 ('oky' before the drawing gap): one straight "
                       "stroke of ~75 px at 44 deg from vertical, 4.6 px wide / darkness 61 (the glyph's own strokes: 3.8 px / 36-44, the line-10 y: "
                       "5.5 px / 51), continuous with the y at low threshold, ending in a pen-landing blob (apex) and a down-right flick (the lower arm of "
                       "the '<'). Erased along its line; the glyph's own small left curl and base bar kept. Descender kept to its end (faint, ~y 2790), "
                       "cut where it meets the 'o' of line 12 (y>=2786); the foot-loop variant is in results30/canon/pair_165_hudd93.json (exploratory)"),
}
ONLY = set(sys.argv[2:]) if len(sys.argv) > 2 and sys.argv[1] == "fix" else set()


def recrop(it, ds, ov):
    x0, y0, x1, y1 = ov.get("box", ds["box"]); big = ds.get("big", BIG)
    ds2 = dict(ds, box=[x0, y0, x1, y1])
    g, d, ink, thr = ink_big(ds2, big)
    f = ov.get("thr", 1.0)
    if f != 1.0:
        ink = cv2.morphologyEx((d > f * thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    for lx0, ly0, lx1, ly1, lw in ov.get("erase_lines", []):
        er = np.zeros(ink.shape, np.uint8)
        cv2.line(er, (lx0 - (x0 - big), ly0 - (y0 - big)), (lx1 - (x0 - big), ly1 - (y0 - big)), 1, lw)
        ink[er > 0] = 0
    for ex0, ey0, ex1, ey1 in ov.get("erase", []):
        ink[max(0, ey0 - (y0 - big)):max(0, ey1 - (y0 - big)), max(0, ex0 - (x0 - big)):max(0, ex1 - (x0 - big))] = 0
    # the expanded window: box grown by `margin` px per side (left, top, right, bottom), default MARGIN; ink beyond is dropped
    ml, mt, mr, mb = ov.get("margin", (MARGIN,) * 4)
    lim = np.zeros(ink.shape, bool)
    lim[big - mt:big + y1 - y0 + mb, big - ml:big + x1 - x0 + mr] = True
    ink = ink * lim
    rb = (big, big, big + x1 - x0, big + y1 - y0)
    own = own_components(ink, rb, big)
    # plus what the old rule kept (components centred in the box, seen through box+pad only): never lose old ink
    pw = np.zeros(ink.shape, np.uint8); pd_ = ds["pad"]
    pw[big - pd_:big + y1 - y0 + pd_, big - pd_:big + x1 - x0 + pd_] = 1
    own |= own_components(ink * pw, rb, big)
    keep = cv2.dilate(own.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    sub = E.norm_ink(np.where(keep & (d > .5 * f * thr), d, 0))
    ys, xs = np.nonzero(keep)
    newbox = [int(x0 - big + xs.min()), int(y0 - big + ys.min()), int(x0 - big + xs.max() + 1), int(y0 - big + ys.max() + 1)]
    c = E.place_free(sub, ds["xh"], bottom_at=ds["bottom_at"])
    # v2 exemplars are clean_patch masks (eva_canon.build_master); same cleaning here
    c = E.clean_patch(c, thr=ov.get("clean_thr", (ds.get("record") or {}).get("clean_thr")))
    return c, newbox, (g, keep)


def stage_fix():
    A = json.loads((CANON / "clipping_audit.json").read_text())["glyphs"]
    its = {i["id"]: i for i in single_items()}
    zs = dict(np.load(CANON / "v2_shapes.npz"))
    done = json.loads((CANON / "recrop_log.json").read_text()) if ONLY and (CANON / "recrop_log.json").exists() else {}
    for k, r in A.items():
        if r["kind"] != "image" or not (r.get("clipped") or k in OVR):
            continue
        if ONLY and k not in ONLY:
            continue
        if its[k]["name"] in C.KEEP_V1 and its[k]["exemplar"]["src"] != "v1-pick":
            continue        # v2 draws the v1 pick (tall stems), not the r35 box recorded as exemplar: leave alone
        ds = descriptor(its[k]); ov = OVR.get(k, {})
        if ov.get("skip"):
            continue
        c, nb, _ = recrop(its[k], ds, ov)
        code = its[k]["name"]
        assert code in zs, code
        zs[code] = np.clip(c, 0, 1).astype(np.float32)
        fn = k
        cv2.imwrite(str(CANON / "exemplars" / f"{fn}.png"), (255 - np.clip(c, 0, 1) * 255).astype(np.uint8))
        amb = ov.get("note")
        grow = (nb[2] - nb[0]) * (nb[3] - nb[1]) / float((ds["box"][2] - ds["box"][0]) * (ds["box"][3] - ds["box"][1]))
        if grow > 1.4 or (r.get("own_bbox_area_over_box_area") or 0) >= 1.4:
            amb = (amb + "; " if amb else "") + ("own ink touches neighbouring glyphs / the next line (own bbox %.1fx the box); "
                                                  "ownership not separable automatically, neighbour ink may remain" % max(grow, r.get("own_bbox_area_over_box_area") or 0))
        done[k] = dict(old_box=ds["box"], new_box=nb, ambiguous=bool(amb), note=amb)
    np.savez_compressed(CANON / "v2_shapes.npz", **zs)
    (CANON / "recrop_log.json").write_text(json.dumps(done, indent=1)); print(len(done), "recropped")


def stage_mark():
    """after `eva_canon.py build`: flag recropped glyphs in v2/glyphs/index.json and v2/glyph_table.json"""
    log = json.loads((CANON / "recrop_log.json").read_text())
    for fp, key in ((V2 / "glyphs" / "index.json", "items"), (V2 / "glyph_table.json", "glyphs")):
        d = json.loads(fp.read_text())
        for g in d[key]:
            k = (g.get("name") or "").replace("@", "at")
            if k in log:
                g["recropped"] = True; g["recrop_box"] = log[k]["new_box"]; g["recrop_old_box"] = log[k]["old_box"]
                if log[k]["note"]:
                    g["recrop_note"] = log[k]["note"]
                g["provenance"] = (g.get("provenance") or "") + "; re-cropped with an expanded box (issue #181)"
                if log[k].get("note") and "foreign" in log[k]["note"]:
                    g["foreign_stroke_removed"] = "foreign tail from line above removed"
                    g["provenance"] += "; foreign tail from line above removed"
        fp.write_text(json.dumps(d, indent=1, ensure_ascii=False))
    print("marked", len(log))


def stage_ba():
    """before / after sheet: real crop (box red, new own-ink box green) | old v2 shape | new v2 shape; @165 first"""
    import subprocess, io
    log = json.loads((CANON / "recrop_log.json").read_text())
    old = np.load(io.BytesIO(subprocess.check_output(["git", "-C", str(E.BASE), "show", "HEAD:results30/canon/v2_shapes.npz"])))
    new = np.load(CANON / "v2_shapes.npz")
    its = {i["id"]: i for i in single_items()}
    order = ["at165"] + sorted(k for k in log if k != "at165")
    tiles = []
    for k in order:
        ds = descriptor(its[k]); x0, y0, x1, y1 = ds["box"]; b = 60
        g = imageprep.load_gray(E.SRC / ds["img"], crop=(x0 - b, y0 - b, x1 + b, y1 + b)).astype(np.uint8)
        im = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
        cv2.rectangle(im, (b, b), (b + x1 - x0, b + y1 - y0), (0, 0, 255), 1)
        nb = log[k]["new_box"]; cv2.rectangle(im, (nb[0] - x0 + b, nb[1] - y0 + b), (nb[2] - x0 + b, nb[3] - y0 + b), (0, 160, 0), 1)
        im = cv2.resize(im, (300, int(300 * im.shape[0] / im.shape[1])))[:300]
        t = np.full((330, 300 + 2 * 170, 3), 255, np.uint8); t[:im.shape[0], :300] = im
        for j, a in enumerate((old, new)):
            q = a[its[k]["name"]][40:230, 60:220]
            q = cv2.resize(cv2.cvtColor(255 - (q * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR), (170, 190))
            t[:190, 300 + j * 170:470 + j * 170] = q
        cv2.putText(t, ("@" + k[2:]) + ("  (real | old v2 | new v2)" if k == "at165" else ""), (4, 322),
                    cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 200), 2)
        tiles.append(t)
    cols = 2
    rows = [np.hstack(tiles[i:i + cols] + [np.full_like(tiles[0], 255)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    cv2.imwrite(str(CANON / "recrop_before_after.png"), np.vstack(rows)); print("ba", len(tiles))


if __name__ == "__main__":
    for s in sys.argv[1:2]:
        globals()["stage_" + s]()
