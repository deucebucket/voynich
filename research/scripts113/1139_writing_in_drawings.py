"""Round 113 addendum A (exploratory): glyph-like marks inside drawn objects (ADDENDUM113_WRITING_IN_DRAWINGS.md).

python3 scripts113/1139_writing_in_drawings.py detect    # Voynich objects -> data113/writing_in_drawings.json
python3 scripts113/1139_writing_in_drawings.py nullb     # shuffled drawing fragments (null b)
python3 scripts113/1139_writing_in_drawings.py positive  # planted font v3 glyphs inside leaves/plants
python3 scripts113/1139_writing_in_drawings.py herbals   # null a (boxes in data113/herbal_boxes.json, set by eye first)
python3 scripts113/1139_writing_in_drawings.py summary   # -> results113/writing_in_drawings.json
Seed 113. Working frame 0.5x. Pass-2 maps (var/r113/maps2).
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import shape113 as SH  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

SEED = 113
OUT = L.DATA / "writing_in_drawings.json"
CROPS = L.VAR / "writing_crops"
WORK = L.VAR / "writing113"
_GLYPHS = None


def glyphs():
    global _GLYPHS
    if _GLYPHS is None:
        _GLYPHS = SH.glyph_canvases()
    return _GLYPHS


def comp_rules(lab, st, n, pitch, tw, ink):
    """Indices of components passing the addendum's size / width / skeleton rules."""
    if n <= 1:
        return []
    wid = L.comp_widths(lab, n, ink)
    skl = L.skeleton_lengths(lab, n)
    keep = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if not (0.25 * pitch <= h <= 1.6 * pitch and w <= 2.0 * pitch):
            continue
        if not (0.6 * tw <= wid[k] <= 1.6 * tw):
            continue
        if not (0.3 * pitch <= skl[k] <= 3.0 * pitch):
            continue
        keep.append(k)
    return keep


def match(lab, st, k):
    x, y, w, h, _ = st[k]
    m = lab[y:y + h, x:x + w] == k
    d, g = SH.best_glyph(m, glyphs())
    return d, g


def text_distribution(cls, pitch, tw, rng, n=200):
    """d of the page's real text components (class text) under the same rules."""
    ink = cls == L.C_TEXT
    nn, lab, st, _ = L.components(ink)
    ks = comp_rules(lab, st, nn, pitch, tw, ink)
    if len(ks) > n:
        ks = list(rng.choice(ks, n, replace=False))
    return [match(lab, st, k)[0] for k in ks]


def page_inputs(p):
    z = np.load(L.VAR / "maps2" / f"{p}.npz")
    acc = json.loads((L.DATA / "accounting" / f"{p}.json").read_text())
    return z, acc


def object_region(o, shape):
    m = np.zeros(shape, np.uint8)
    pts = (np.asarray(o["polygon"], np.float32) * L.SCALE).round().astype(np.int32)
    if len(pts) >= 3:
        cv2.fillPoly(m, [pts.reshape(-1, 1, 2)], 1)
    return cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0


def candidate_ink(cls, C):
    dark_cls = np.isin(cls, (L.C_LABEL, L.C_DRAW)) | ((cls == L.C_UNACC) & (C < 16))
    return dark_cls


def detect():
    rng = np.random.default_rng(SEED)
    cat = json.loads((L.DATA / "objects.json").read_text())
    by_page = {}
    for o in cat["objects"]:
        by_page.setdefault(o["page"], []).append(o)
    paths = dict(L.pages())
    CROPS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    book_text = []
    page_rows = {}
    for p, objs in sorted(by_page.items()):
        z, acc = page_inputs(p)
        cls, C = z["cls"], z["C"].astype(np.float32)
        pitch, tw = acc["pitch_half"], acc["text_stroke_w_half"]
        td = text_distribution(cls, pitch, tw, rng)
        book_text += td
        page_rows[p] = dict(td=td, pitch=pitch, tw=tw)
    book_text = np.sort(np.asarray(book_text))
    results = []
    known_text_cross = {}
    for p, objs in sorted(by_page.items()):
        z, acc = page_inputs(p)
        cls, C = z["cls"], z["C"].astype(np.float32)
        H, W = cls.shape
        pr = page_rows[p]
        dist = np.sort(np.asarray(pr["td"])) if len(pr["td"]) >= 50 else book_text
        thr = float(np.percentile(dist, 80)) if len(dist) else 0.0
        small = None
        for o in objs:
            reg = object_region(o, (H, W))
            known_text_cross[o["id"]] = int((reg & (cls == L.C_TEXT)).sum())
            ink = candidate_ink(cls, C) & reg
            n, lab, st, _ = L.components(ink)
            if n <= 1:
                results.append(dict(object=o["id"], page=p, type=o["type"], level=o["level"], n_candidates=0, flags=[]))
                continue
            largest = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            ks = [k for k in comp_rules(lab, st, n, pr["pitch"], pr["tw"], ink) if k != largest]
            flags = []
            for k in ks:
                d, g = match(lab, st, k)
                if d <= thr:
                    conf = 1.0 - float(np.searchsorted(dist, d, side="right")) / max(1, len(dist))
                    x, y, w, h, _ = (int(v) for v in st[k])
                    fid = f"{o['id']}_c{k}"
                    if small is None:
                        small = cv2.resize(L.load_rgb(paths[p]), (W, H), interpolation=cv2.INTER_AREA)
                    pad = int(pr["pitch"])
                    cr = small[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad]
                    Image.fromarray(cr).save(CROPS / f"{fid}.png", optimize=True)
                    flags.append(dict(id=fid, box_full=[int(x / L.SCALE), int(y / L.SCALE), int((x + w) / L.SCALE), int((y + h) / L.SCALE)],
                                      glyph=g, d=round(d, 4), conf=round(conf, 4), crop=f"var/r113/writing_crops/{fid}.png"))
            area = int(reg.sum())
            results.append(dict(object=o["id"], page=p, type=o["type"], level=o["level"], area_half=area, n_candidates=len(ks), flags=flags,
                                thr=round(thr, 4), known_text_px=known_text_cross[o["id"]]))
        print(f"{time.strftime('%H:%M:%S')} {p} {sum(len(r['flags']) for r in results if r['page'] == p)} flags", flush=True)
    L.atomic_json(dict(note="Exploratory (addendum A). Flags are glyph-like marks by shape only; not readings.", objects=results,
                       book_text_d_p80=round(float(np.percentile(book_text, 80)), 4)), OUT)


def nullb():
    """Null b: in every object, text removed; 1-pitch windows at random on its drawing ink; fragments through the same rules."""
    rng = np.random.default_rng(SEED + 1)
    det = json.loads(OUT.read_text())
    cat = {o["id"]: o for o in json.loads((L.DATA / "objects.json").read_text())["objects"]}
    rows = []
    cur, z, acc = None, None, None
    for r in det["objects"]:
        o = cat[r["object"]]
        if o["page"] != cur:
            cur = o["page"]
            z, acc = page_inputs(cur)
            dist = None
        cls, C = z["cls"], z["C"].astype(np.float32)
        H, W = cls.shape
        pitch, tw = acc["pitch_half"], acc["text_stroke_w_half"]
        reg = object_region(o, (H, W))
        draw = reg & (cls == L.C_DRAW)
        ys, xs = np.nonzero(draw)
        nwin = max(5, r["n_candidates"])
        flagged = 0
        tested = 0
        if len(xs) == 0:
            continue
        s = int(round(pitch))
        for _ in range(nwin):
            j = int(rng.integers(len(xs)))
            y0, x0 = max(0, ys[j] - s // 2), max(0, xs[j] - s // 2)
            win = draw[y0:y0 + s, x0:x0 + s]
            n, lab, st, _ = L.components(win)
            ks = comp_rules(lab, st, n, pitch, tw, win)
            tested += 1
            hit = False
            for k in ks:
                d, g = match(lab, st, k)
                if d <= r.get("thr", 0):
                    hit = True
                    break
            flagged += hit
        rows.append(dict(object=o["id"], type=o["type"], windows=tested, flagged_windows=flagged, area_half=r.get("area_half", 0)))
    L.atomic_json(dict(rows=rows), WORK / "nullb.json")
    print("null b windows", sum(x["windows"] for x in rows), "flagged", sum(x["flagged_windows"] for x in rows))


def positive():
    """Plant 5 font v3 glyphs at x-height inside 40 leaf/plant objects; reclassify the crop; rerun the rules."""
    rng = np.random.default_rng(SEED + 2)
    det = {r["object"]: r for r in json.loads(OUT.read_text())["objects"]}
    cat = [o for o in json.loads((L.DATA / "objects.json").read_text())["objects"] if o["type"] in ("leaf", "plant") and o["id"] in det]
    pick = [cat[i] for i in rng.choice(len(cat), min(40, len(cat)), replace=False)]
    gl = [g for g in SH.glyph_table() if g["kind"] in ("base", "ligature")]
    font = SH.FONT
    paths = dict(L.pages())
    planted, found = 0, 0
    rows = []
    for o in pick:
        p = o["page"]
        z, acc = page_inputs(p)
        cls = z["cls"]
        H, W = cls.shape
        pitch, tw = acc["pitch_half"], acc["text_stroke_w_half"]
        rgb = L.load_rgb(paths[p])
        x0, y0, x1, y1 = o["bbox"]
        crop = rgb[y0:y1, x0:x1].copy()
        reg_full = cv2.resize(object_region(o, (H, W)).astype(np.uint8), (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_NEAREST)[y0:y1, x0:x1] > 0
        inkfull = cv2.resize((np.isin(cls, (L.C_DRAW, L.C_TEXT, L.C_LABEL))).astype(np.uint8), (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_NEAREST)[y0:y1, x0:x1] > 0
        free = reg_full & ~(cv2.dilate(inkfull.astype(np.uint8), np.ones((int(4 * tw / L.SCALE) | 1,) * 2, np.uint8)) > 0)
        ink_rgb = np.array([80, 60, 40], np.float32)
        xh = int(0.45 * pitch / L.SCALE)                          # x-height ~ 0.45 pitch (full size)
        boxes = []
        for _ in range(5):
            g = gl[int(rng.integers(len(gl)))]
            f = ImageFont.truetype(str(font), int(xh * 2.0), layout_engine=ImageFont.Layout.RAQM)
            l, t, r_, b = f.getbbox(g["ch"])
            im = Image.new("L", (r_ - l + 4, b - t + 4), 0)
            ImageDraw.Draw(im).text((2 - l, 2 - t), g["ch"], font=f, fill=255)
            gm = np.asarray(im).astype(np.float32) / 255
            gm = cv2.GaussianBlur(gm, (0, 0), 0.7)
            gh, gw = gm.shape
            ok = False
            for _try in range(100):
                yy, xx = int(rng.integers(0, max(1, crop.shape[0] - gh))), int(rng.integers(0, max(1, crop.shape[1] - gw)))
                if yy + gh <= crop.shape[0] and xx + gw <= crop.shape[1] and free[yy:yy + gh, xx:xx + gw].all():
                    ok = True
                    break
            if not ok:
                continue
            a = gm[..., None] * 0.85
            crop[yy:yy + gh, xx:xx + gw] = (crop[yy:yy + gh, xx:xx + gw] * (1 - a) + ink_rgb * a).astype(np.uint8)
            free[max(0, yy - gh):yy + 2 * gh, max(0, xx - gw):xx + 2 * gw] = False
            boxes.append((xx, yy, xx + gw, yy + gh, g["name"]))
        if not boxes:
            continue
        r = L.classify(crop)
        h2, w2 = r["mask"].shape
        ink = r["dark"] & (r["C"] < 16)
        reg2 = cv2.resize(reg_full.astype(np.uint8), (w2, h2), interpolation=cv2.INTER_NEAREST) > 0
        ink &= cv2.erode(reg2.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
        n, lab, st, _ = L.components(ink)
        largest = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])) if n > 1 else -1
        ks = [k for k in comp_rules(lab, st, n, pitch, tw, ink) if k != largest]
        thr = det[o["id"]]["thr"]
        hits = []
        for k in ks:
            d, gname = match(lab, st, k)
            if d <= thr:
                x, y, w, h, _ = st[k]
                hits.append((x / L.SCALE, y / L.SCALE, (x + w) / L.SCALE, (y + h) / L.SCALE))
        for bx in boxes:
            planted += 1
            cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
            hit = any(a <= cx <= c and b <= cy <= d_ for a, b, c, d_ in hits)
            found += hit
            rows.append(dict(object=o["id"], glyph=bx[4], found=bool(hit)))
        print(f"{time.strftime('%H:%M:%S')} positive {o['id']} planted {len(boxes)} recall so far {found}/{planted}", flush=True)
    L.atomic_json(dict(planted=planted, found=found, recall=round(found / max(1, planted), 4), pass_=found / max(1, planted) >= 0.8, rows=rows), WORK / "positive.json")
    print("recall", found, "/", planted)


def herbals():
    """Null a: drawing-only boxes and one text box per herbal page (data113/herbal_boxes.json, set by eye first)."""
    hb = json.loads((L.DATA / "herbal_boxes.json").read_text())
    man = json.loads((L.MAIN / "ledger/sources/herbals113/manifest.json").read_text())
    files = {(m["id"], p["label"]): L.MAIN / "ledger/sources/herbals113" / p["file"] for m in man["manuscripts"] for p in m["pages"]}
    gl_thr = json.loads(OUT.read_text())["book_text_d_p80"]
    rows = []
    for pg in hb["pages"]:
        img = np.asarray(Image.open(files[(pg["ms"], pg["page"])]).convert("RGB"))
        tx0, ty0, tx1, ty1 = pg["text_box"]
        rt = L.classify(np.ascontiguousarray(img[ty0:ty1, tx0:tx1]))
        tink = rt["dark"] & (rt["C"] < 16)
        n, lab, st, _ = L.components(tink)
        hts = np.array([st[k, 3] for k in range(1, n) if st[k, 4] >= 6]) if n > 1 else np.array([10])
        pitch = float(np.median(hts)) * 2.2
        wid = L.comp_widths(lab, n, tink)[1:] if n > 1 else np.array([2.0])
        tw = float(np.median(wid))
        for i, b in enumerate(pg["drawing_boxes"]):
            x0, y0, x1, y1 = b
            r = L.classify(np.ascontiguousarray(img[y0:y1, x0:x1]))
            ink = r["dark"] & (r["C"] < 16)
            n, lab, st, _ = L.components(ink)
            largest = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])) if n > 1 else -1
            ks = [k for k in comp_rules(lab, st, n, pitch, tw, ink) if k != largest]
            fl = 0
            for k in ks:
                d, g = match(lab, st, k)
                fl += d <= gl_thr
            rows.append(dict(ms=pg["ms"], page=pg["page"], box=i, area_half=int(ink.size), n_candidates=len(ks), n_flags=int(fl),
                             pitch_half=round(pitch, 1), tw_half=round(tw, 2)))
            print(f"{pg['ms']} {pg['page']} box {i}: {len(ks)} candidates, {fl} flags", flush=True)
    L.atomic_json(dict(note="threshold: book-wide Voynich text 80th percentile (no Voynich text on herbal pages)", thr=gl_thr, rows=rows),
                  WORK / "nulla.json")


def summary():
    det = json.loads(OUT.read_text())
    rows = det["objects"]
    by = {}
    for r in rows:
        t = r["type"]
        b = by.setdefault(t, dict(objects=0, area_half=0, candidates=0, flags=0, objects_with_flags=0))
        b["objects"] += 1
        b["area_half"] += r.get("area_half", 0)
        b["candidates"] += r["n_candidates"]
        b["flags"] += len(r["flags"])
        b["objects_with_flags"] += bool(r["flags"])
    for b in by.values():
        b["flags_per_1e5_px_full"] = round(b["flags"] / max(1, b["area_half"] / L.SCALE ** 2) * 1e5, 3)
    tot_area = sum(r.get("area_half", 0) for r in rows) / L.SCALE ** 2
    tot_flags = sum(len(r["flags"]) for r in rows)
    out = dict(by_type=by, total_flags=tot_flags, total_objects=len(rows), flags_per_1e5_px_full=round(tot_flags / max(1, tot_area) * 1e5, 3),
               known_text_px_inside_objects=sum(r.get("known_text_px", 0) for r in rows))
    for nm in ("nullb", "positive", "nulla"):
        f = WORK / f"{nm}.json"
        out[nm] = json.loads(f.read_text()) if f.exists() else None
    if out["nullb"]:
        nb = out["nullb"]["rows"]
        out["nullb_flag_rate_per_window"] = round(sum(x["flagged_windows"] for x in nb) / max(1, sum(x["windows"] for x in nb)), 4)
        cand = sum(r["n_candidates"] for r in rows)
        out["real_flag_rate_per_candidate"] = round(tot_flags / max(1, cand), 4)
        out["nullb"] = {k: v for k, v in out["nullb"].items() if k != "rows"}
    if out["nulla"]:
        na = out["nulla"]["rows"]
        a = sum(x["area_half"] for x in na) / L.SCALE ** 2
        out["herbal_flags_per_1e5_px_full"] = round(sum(x["n_flags"] for x in na) / max(1, a) * 1e5, 3)
        out["herbal_flags"] = sum(x["n_flags"] for x in na)
        out["herbal_candidates"] = sum(x["n_candidates"] for x in na)
    L.atomic_json(out, L.RES / "writing_in_drawings.json")
    print(json.dumps({k: v for k, v in out.items() if k not in ("nulla", "positive")}, indent=1)[:3000])


if __name__ == "__main__":
    dict(detect=detect, nullb=nullb, positive=positive, herbals=herbals, summary=summary)[sys.argv[1]]()
