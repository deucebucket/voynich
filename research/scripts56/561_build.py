# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 56: build the drawn-object catalogue (issue #181, #109, #165).

Descriptive data only: no statistics, no meanings.  CPU only.

Input : data56/objects/catalogue_eye.json   (by-eye entries, see data56/objects/README.md)
        var/workshop.db (read-only; Owner's pinned notes, linked to entries whose box holds the pin)
        results26/f1r_red_marks.json, results26/f57v_symbols/positions.json, results35/same_shape_groups.json,
        results40/sequences.json, data24 paint classifier (scripts24/paintlib24.py) for per-object paint shares.
Output: data56/objects/index.json, crops/<id>.png, svg/<id>.svg (clean traces only), lab/<id>.svg (Symbol Lab
        item: the trace if clean, else the crop embedded as an image), adjacency.json, owner_annotations.json,
        results56/objects_<section>.png (contact sheets), and the "voynich_drawn_objects" set in
        data32/symbollab_sets.json (replaced in place if present, otherwise appended).
"""
import sys, json, pathlib, collections, base64, io, sqlite3, math
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common56 as C
BASE = C.BASE
sys.path.insert(0, str(BASE / "scripts24"))
import paintlib24 as P

OUT = BASE / "data56" / "objects"
RES = BASE / "results56"
SET_FILE = BASE / "data32" / "symbollab_sets.json"
SET_ID = "voynich_drawn_objects"

TYPES = {"held_object", "worn_item", "container", "tube_pipe", "star", "cross", "ring", "red_mark",
         "coloured_mark", "margin_sign", "other_object"}
SECTIONS = {"bath", "zodiac", "rosettes", "pharma", "herbal", "astro", "text", "other"}
# Round-41 merchant-mark part vocabulary (scripts41/PREREG41_MARK_PARTS.md), in long form; free_cross = round-41 xf,
# crescent = cres.  'none' = no part plausibly matches.
PARTS = ["staff", "bar_s", "bar_c", "bar_h", "bar_d", "four", "streamer", "orb_p", "orb_s", "orb_x", "orb_d", "orb_o",
         "cross_top", "free_cross", "shield", "initial", "loop", "base2", "foot_hook", "star", "heart", "tri",
         "crescent", "none"]
R41_CODE = {"bar_s": "bs", "bar_c": "bc", "bar_h": "bh", "bar_d": "bd", "streamer": "str", "orb_p": "op", "orb_s": "os",
            "orb_x": "ox", "orb_d": "od", "orb_o": "oo", "cross_top": "ct", "free_cross": "xf", "shield": "sh",
            "initial": "init", "loop": "lp", "base2": "b2", "foot_hook": "fh", "crescent": "cres"}
HANDS = {"viewer-left", "viewer-right", "both", "unclear", "n/a"}


def validate(entries):
    ids, errs = set(), []
    for e in entries:
        i = e.get("id")
        if i in ids:
            errs.append(f"duplicate id {i}")
        ids.add(i)
        b = e.get("bbox")
        if not (isinstance(b, list) and len(b) == 4 and 0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
            errs.append(f"{i}: bad bbox {b}")
        if e.get("type") not in TYPES:
            errs.append(f"{i}: type {e.get('type')}")
        if e.get("section") not in SECTIONS:
            errs.append(f"{i}: section {e.get('section')}")
        bad = [p for p in e.get("mark_parts", []) if p not in PARTS]
        if bad or not e.get("mark_parts"):
            errs.append(f"{i}: mark_parts {e.get('mark_parts')}")
        if e.get("hand") not in HANDS:
            errs.append(f"{i}: hand {e.get('hand')}")
        if e["page"] not in C.PAGES:
            errs.append(f"{i}: page {e['page']}")
    for e in entries:
        for a in e.get("adjacent_to") or []:
            if a not in ids:
                errs.append(f"{e['id']}: adjacent_to unknown {a}")
    if errs:
        raise SystemExit("catalogue errors:\n" + "\n".join(errs[:80]))


def trace(crop_rgb):
    """Ink+paint mask by local-background subtraction -> (svg text, clean flag, mask fraction)."""
    lab = cv2.cvtColor(crop_rgb.astype(np.float32) / 255.0, cv2.COLOR_RGB2Lab)
    h, w = lab.shape[:2]
    k = max(31, (max(h, w) // 6) | 1)
    bg = np.stack([cv2.medianBlur(np.ascontiguousarray(lab[..., c]).astype(np.float32), 5) for c in range(3)], -1)
    bg = cv2.GaussianBlur(cv2.dilate(lab[..., 0], np.ones((k // 3 | 1, k // 3 | 1))), (0, 0), k / 3)
    dL = lab[..., 0] - bg
    med_ab = np.median(lab[..., 1:].reshape(-1, 2), 0)
    chroma = np.hypot(lab[..., 1] - med_ab[0], lab[..., 2] - med_ab[1])
    m = ((dL < -22) | (chroma > 14)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, labm, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    min_area = max(12, int(0.0004 * h * w))
    for j in range(1, n):
        if st[j, cv2.CC_STAT_AREA] >= min_area:
            keep[labm == j] = 1
    frac = float(keep.mean())
    ncomp = int(sum(1 for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= min_area))
    cnts, _ = cv2.findContours(keep, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    d = []
    for c in cnts:
        c = cv2.approxPolyDP(c, 0.8, True)
        if len(c) < 3:
            continue
        d.append("M" + " L".join(f"{p[0][0]},{p[0][1]}" for p in c) + " Z")
    path = " ".join(d)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
           f'<path d="{path}" fill="#000" fill-rule="evenodd"/></svg>')
    clean = 0.02 <= frac <= 0.40 and ncomp <= 25 and len(svg) < 60000
    return svg, clean, round(frac, 3), ncomp


def image_svg(crop):
    im = crop.copy()
    im.thumbnail((240, 240))
    for q in (80, 65, 50):
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=q)
        b64 = base64.b64encode(buf.getvalue()).decode()
        if len(b64) < 55000:
            break
    w, h = im.size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<image width="{w}" height="{h}" href="data:image/jpeg;base64,{b64}"/></svg>')


def owner_notes():
    db = BASE / "var" / "workshop.db"
    if not db.exists():
        return []
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    out = []
    for i, a, p, r, k, b, t in con.execute("select id,author,page,region,kind,body,tags from annotations order by id"):
        r = json.loads(r) if r else None
        pt = [r["shape"].get("x"), r["shape"].get("y")] if r and r["shape"].get("type") == "point" else None
        out.append({"id": i, "author": a, "page": p, "point": pt, "kind": k, "body": b, "tags": json.loads(t)})
    return out


def gap(a, b):
    dx = max(0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
    return math.hypot(dx, dy)


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix * iy
    return ix * iy / u if u > 0 else 0


def adjacency(entries):
    """Pairs of held/worn objects whose holders are neighbouring figures.  'eye' = listed by the cataloguer in
    adjacent_to (either direction; the cataloguer's method is in each entry's adjacency_method); 'geom' = different
    holder boxes on one page whose gap is < 0.02 (normalised), where each holder is the other's nearest holder, and at
    least one of the two items is held.  both_held = both items are held_object.  Descriptive only."""
    byid = {e["id"]: e for e in entries}
    pairs = {}
    figure_item = lambda x: x["type"] in ("held_object", "worn_item") and x.get("holder") in ("woman", "figure")
    for e in entries:
        for a in e.get("adjacent_to") or []:
            if a == e["id"] or not (figure_item(e) and figure_item(byid[a])):
                continue
            k = tuple(sorted((e["id"], a)))
            pairs.setdefault(k, set()).add("eye")
    held = [e for e in entries if e["type"] in ("held_object", "worn_item") and e.get("holder_bbox")]
    bypage = collections.defaultdict(list)
    for e in held:
        bypage[e["page"]].append(e)
    for page, es in bypage.items():
        holders = []
        for e in es:
            for h in holders:
                if iou(h["box"], e["holder_bbox"]) > 0.5:
                    h["items"].append(e); break
            else:
                holders.append({"box": e["holder_bbox"], "items": [e]})
        for i, h in enumerate(holders):
            others = [(gap(h["box"], o["box"]), j) for j, o in enumerate(holders) if j != i]
            if not others:
                continue
            g, j = min(others)
            back = min((gap(holders[j]["box"], o["box"]), q) for q, o in enumerate(holders) if q != j)
            if g < 0.02 and back[1] == i:
                for a in h["items"]:
                    for b in holders[j]["items"]:
                        if a["type"] == "held_object" or b["type"] == "held_object":
                            pairs.setdefault(tuple(sorted((a["id"], b["id"]))), set()).add("geom")
    out = []
    for (a, b), src in sorted(pairs.items()):
        ea, eb = byid[a], byid[b]
        pa = set(ea["mark_parts"]) - {"none"}; pb = set(eb["mark_parts"]) - {"none"}
        out.append({"a": a, "b": b, "page": ea["page"], "section": ea["section"], "source": sorted(src),
                    "a_type": f"{ea['type']}/{ea.get('subtype','')}", "b_type": f"{eb['type']}/{eb.get('subtype','')}",
                    "a_parts": ea["mark_parts"], "b_parts": eb["mark_parts"],
                    "parts_union": sorted(pa | pb), "parts_shared": sorted(pa & pb),
                    "both_held": ea["type"] == "held_object" and eb["type"] == "held_object",
                    "both_star": ea.get("subtype") == "star" and eb.get("subtype") == "star"})
    return out


def contact_sheet(entries, crops, out, cols=8, cell=190):
    rows = (len(entries) + cols - 1) // cols
    lab_h = 34
    sheet = Image.new("RGB", (cols * cell, max(1, rows) * (cell + lab_h) + 40), "white")
    d = ImageDraw.Draw(sheet)
    d.text((6, 8), f"{out.stem}: {len(entries)} objects (round 56, descriptive; ids as in data56/objects/index.json)",
           fill="black", font=C.FONT(18))
    for i, e in enumerate(entries):
        c = crops[e["id"]].copy(); c.thumbnail((cell - 8, cell - 8))
        x, y = (i % cols) * cell, 40 + (i // cols) * (cell + lab_h)
        sheet.paste(c, (x + (cell - c.size[0]) // 2, y + (cell - c.size[1]) // 2))
        d.text((x + 4, y + cell), e["id"], fill="black", font=C.FONT(13))
        d.text((x + 4, y + cell + 15), f"{e['type'][:10]}/{e.get('subtype','')}"[:28], fill=(90, 90, 90), font=C.FONT(12))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)


def main():
    cat = json.load(open(OUT / "catalogue_eye.json"))
    entries = cat["entries"]
    validate(entries)
    notes = owner_notes()
    json.dump(notes, open(OUT / "owner_annotations.json", "w"), indent=1, ensure_ascii=False)
    for d in ("crops", "svg", "lab"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    for f in list((OUT / "svg").glob("*.svg")):
        f.unlink()
    crops = {}
    bypage = collections.defaultdict(list)
    for e in entries:
        bypage[e["page"]].append(e)
    for page, es in sorted(bypage.items()):
        im = C.load(page); W, H = im.size
        rgb = np.asarray(im)
        cls = P.classify(rgb)["cls"]
        for e in es:
            x0, y0, x1, y1 = C.to_px(e["bbox"], (W, H))
            crop = im.crop((x0, y0, x1, y1))
            crops[e["id"]] = crop
            c2 = crop.copy()
            if max(c2.size) > 480:
                c2.thumbnail((480, 480), Image.LANCZOS)
            c2.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(OUT / "crops" / f"{e['id']}.png", optimize=True)
            sub = cls[int(y0 * P.SCALE):max(int(y1 * P.SCALE), int(y0 * P.SCALE) + 1),
                      int(x0 * P.SCALE):max(int(x1 * P.SCALE), int(x0 * P.SCALE) + 1)]
            sh, n = P.shares(sub)
            e["paint_shares"] = {k: v for k, v in sh.items() if k in ("ink", "red_brown", "blue", "green", "yellow_ochre", "other_pigment")}
            e["paint_px_half_res"] = n
            e["bbox_px"] = [x0, y0, x1, y1]
            e["image"] = str(C.image_path(page).relative_to(BASE))
            arr = np.asarray(crop)
            if min(arr.shape[:2]) >= 8:
                svg, clean, frac, ncomp = trace(arr)
            else:
                svg, clean, frac, ncomp = None, False, 0.0, 0
            area = (e["bbox"][2] - e["bbox"][0]) * (e["bbox"][3] - e["bbox"][1])
            clean = clean and area <= 0.01 and e.get("confidence") != "low"
            e["trace"] = {"clean": clean, "mask_fraction": frac, "components": ncomp}
            if clean:
                (OUT / "svg" / f"{e['id']}.svg").write_text(svg)
                e["svg"] = f"svg/{e['id']}.svg"
                lab = svg
            else:
                e["svg"] = None
                lab = image_svg(crop)
            (OUT / "lab" / f"{e['id']}.svg").write_text(lab)
            e["crop"] = f"crops/{e['id']}.png"
            pins = [n_["id"] for n_ in notes if n_["page"] == page and n_["point"]
                    and e["bbox"][0] <= n_["point"][0] <= e["bbox"][2] and e["bbox"][1] <= n_["point"][1] <= e["bbox"][3]]
            e["owner_pins_inside"] = pins
        print(page, len(es), flush=True)

    adj = adjacency(entries)
    json.dump({"note": adjacency.__doc__.strip(), "pairs": adj}, open(OUT / "adjacency.json", "w"), indent=1)

    # counts
    cnt = lambda key: dict(sorted(collections.Counter(key(e) for e in entries).items()))
    parts = collections.Counter(p for e in entries for p in e["mark_parts"])
    counts = {"n": len(entries), "by_section": cnt(lambda e: e["section"]), "by_type": cnt(lambda e: e["type"]),
              "by_page": cnt(lambda e: e["page"]),
              "by_section_type": {s: dict(collections.Counter(e["type"] for e in entries if e["section"] == s))
                                  for s in sorted({e["section"] for e in entries})},
              "mark_parts": dict(parts.most_common()),
              "entries_with_any_part": sum(1 for e in entries if set(e["mark_parts"]) - {"none"}),
              "clean_svg": sum(1 for e in entries if e["svg"]),
              "adjacency_pairs": len(adj),
              "adjacency_pairs_both_held": sum(1 for p in adj if p["both_held"]),
              "adjacency_pairs_both_held_not_star_star": sum(1 for p in adj if p["both_held"] and not p["both_star"])}
    index = {"round": 56, "issues": [181, 109, 165], "built_by": "scripts56/561_build.py",
             "note": "Descriptive catalogue of non-text drawn objects and odd marks. No meanings. Boxes and descriptions "
                     "by eye (see README); paint_shares from the data24 classifier inside each box (box includes "
                     "background, so shares are of the box, not of the object). hand = side as seen by the viewer.",
             "part_vocabulary": PARTS, "round41_codes": R41_CODE,
             "sources_harvested": cat.get("sources", {}), "counts": counts, "entries": entries}
    json.dump(index, open(OUT / "index.json", "w"), indent=1, ensure_ascii=False)

    for s in sorted({e["section"] for e in entries}):
        es = [e for e in entries if e["section"] == s]
        contact_sheet(es, crops, RES / f"objects_{s}.png", cols=10 if len(es) > 120 else 8,
                      cell=150 if len(es) > 120 else 190)

    # Symbol Lab set
    sets = json.load(open(SET_FILE))
    items = [{"id": f"{SET_ID}.{e['id'].replace('-', '_')}",
              "name": f"{e['page']} {e['type']}: {e.get('subtype','')}"[:120],
              "svg_path": f"../data56/objects/lab/{e['id']}.svg",
              "meaning": None,
              "date": "Voynich MS (vellum radiocarbon 1404-1438)",
              "source": f"library/manuscripts/voynich/source/{C.image_path(e['page']).name} bbox {e['bbox']}",
              "tags": [f"page: {e['page']}", f"section: {e['section']}", f"type: {e['type']}",
                       f"holder: {e.get('holder')}", f"hand: {e.get('hand')}", "colour: " + ",".join(e.get("colour") or [])]
                      + [f"part: {p}" for p in e["mark_parts"] if p != "none"]
                      + ([] if e["svg"] else ["image crop (no clean trace)"])}
             for e in entries]
    new = {"set_id": SET_ID, "name": "Voynich drawn objects (round 56)",
           "description": "Non-text drawn objects and odd marks from the bath, zodiac, rosette, pharmaceutical and "
                          "marginal pages (round 56, data56/objects). Descriptive only, no meanings. Items are clean "
                          "ink traces where segmentation allowed, otherwise the photo crop. Tags carry the round-41 "
                          "merchant-mark part tags assigned by eye.",
           "items": items}
    sets = [s for s in sets if s.get("set_id") != SET_ID] + [new]
    json.dump(sets, open(SET_FILE, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
