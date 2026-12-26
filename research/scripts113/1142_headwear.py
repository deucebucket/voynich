"""Round 113 addendum D (exploratory): zodiac headwear census and the f4r bud caps (ADDENDUM113D_HEADWEAR_AND_CAPS.md).

python3 scripts113/1142_headwear.py candidates   # figure candidates + blind sheets (var/r113/eye/d1) + completeness sheets
python3 scripts113/1142_headwear.py census       # adjudicate passes -> results113/headwear_census.json
python3 scripts113/1142_headwear.py shapes       # f4r caps vs headwear vs random plant tips -> results113/crowns_shapes.json
Seed 113. Shape and counts only.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib113 as L  # noqa: E402
import shape113 as SH  # noqa: E402
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

SEED = 113
ZOD = ["70v-part", "70v-part-2", "f71r", "71v-and-72r", "72v-part", "72v-part-2", "f73r", "f73v"]
EYE = L.VAR / "eye" / "d1"
WORK = L.VAR / "crowns113"
CLASSES = ["bare", "cap", "beaded_cap", "crown_pointed", "crown_knobbed", "other_headwear", "no_head_visible", "not_a_figure"]
F4R_CAPS = [[1425, 146, 1487, 238], [1487, 146, 1544, 238], [1544, 146, 1601, 238], [1601, 146, 1659, 238], [1659, 146, 1720, 238],
            [1532, 536, 1686, 728], [1954, 824, 2088, 977], [1283, 1264, 1425, 1425], [1896, 1226, 2011, 1364], [2260, 1448, 2433, 1621]]
try:
    FONT = ImageFont.truetype(next((p for p in ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if __import__("os").path.exists(p)), "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"), 22)
except Exception:
    FONT = ImageFont.load_default()


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0


def candidates():
    paths = dict(L.pages())
    d56 = json.loads((L.BASE / "data56/objects/index.json").read_text())["entries"]
    objs = json.loads((L.DATA / "objects.json").read_text())["objects"]
    med = json.loads((L.DATA / "zodiac_medallions.json").read_text())["images"]
    out = []
    for p in ZOD:
        W, H = Image.open(paths[p]).size
        boxes = []
        for e in d56:
            if e["page"] == p and e.get("holder_bbox"):
                b = e["holder_bbox"]
                boxes.append(([int(b[0] * W), int(b[1] * H), int(b[2] * W), int(b[3] * H)], "data56"))
        acc = json.loads((L.DATA / "accounting" / f"{p}.json").read_text())
        pitch = acc["pitch_half"] / L.SCALE
        for o in objs:
            if o["page"] != p:
                continue
            h = (o["bbox"][3] - o["bbox"][1]) / pitch
            if o["type"] == "figure" or (o["type"] == "other" and 1 <= h <= 5):
                boxes.append((o["bbox"], "r113"))
        keep = []
        for b, src in boxes:
            if all(iou(b, k[0]) < 0.3 for k in keep):
                keep.append((b, src))
        cents = [m["centre"] for m in med[p]]
        if any(c is None for c in cents):
            cx = float(np.mean([(b[0] + b[2]) / 2 for b, _ in keep])) if keep else W / 2
            cy = float(np.mean([(b[1] + b[3]) / 2 for b, _ in keep])) if keep else H / 2
            cents = [c if c is not None else [cx, cy] for c in cents]
        for i, (b, src) in enumerate(keep):
            c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            j = int(np.argmin([np.hypot(c[0] - m[0], c[1] - m[1]) for m in cents]))
            out.append(dict(id=f"{p}#{i}", page=p, box=b, source=src, diagram=med[p][j]["diagram"], month_word=med[p][j]["month_word"],
                            centre=cents[j]))
    rng = np.random.default_rng(SEED)
    order = rng.permutation(len(out))
    for n, k in enumerate(order, 1):
        out[k]["num"] = n
    # blind sheets: 12 crops per sheet (box + 15 %), numbered
    EYE.mkdir(parents=True, exist_ok=True)
    tiles = []
    cache = {}
    for c in sorted(out, key=lambda c: c["num"]):
        p = c["page"]
        if p not in cache:
            cache.clear()
            cache[p] = L.load_rgb(paths[p])
        img = cache[p]
        x0, y0, x1, y1 = c["box"]
        mx, my = int(0.15 * (x1 - x0)) + 8, int(0.15 * (y1 - y0)) + 8
        cr = img[max(0, y0 - my):y1 + my, max(0, x0 - mx):x1 + mx]
        s = 300 / max(cr.shape[:2])
        cr = cv2.resize(cr, (max(1, int(cr.shape[1] * s)), max(1, int(cr.shape[0] * s))), interpolation=cv2.INTER_AREA)
        pad = np.full((300, 300, 3), 255, np.uint8)
        pad[:cr.shape[0], :cr.shape[1]] = cr
        tiles.append((c["num"], pad))
    for s in range(0, len(tiles), 12):
        im = Image.new("RGB", (4 * 300, 3 * 330), "white")
        d = ImageDraw.Draw(im)
        for i, (num, t) in enumerate(tiles[s:s + 12]):
            r, cc = divmod(i, 4)
            im.paste(Image.fromarray(t), (cc * 300, r * 330 + 30))
            d.text((cc * 300 + 4, r * 330 + 4), f"#{num}", fill=(0, 0, 0), font=FONT)
        im.save(EYE / f"sheet_{s // 12 + 1:02d}.jpg", quality=88)
    # completeness sheets: each image with numbered boxes
    for p in ZOD:
        img = L.load_rgb(paths[p])
        s = 1800 / max(img.shape[:2])
        sm = Image.fromarray(cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))
        d = ImageDraw.Draw(sm)
        for c in out:
            if c["page"] == p:
                b = [v * s for v in c["box"]]
                d.rectangle(b, outline=(255, 0, 255), width=2)
                d.text((b[0] + 2, b[1] + 2), str(c["num"]), fill=(255, 0, 255), font=FONT)
        sm.save(EYE / f"complete_{p}.jpg", quality=85)
    L.atomic_json(dict(candidates=out, classes=CLASSES), L.RES / "eye_d1_key.json")
    print(len(out), "figure candidates;", Counter(c["page"] for c in out), Counter(c["source"] for c in out))


def census():
    key = json.loads((L.RES / "eye_d1_key.json").read_text())["candidates"]
    ld = lambda n: {int(k): v for k, v in json.loads((L.RES / f"eye_d1_pass{n}.json").read_text())["items"].items()} if (L.RES / f"eye_d1_pass{n}.json").exists() else {}  # noqa: E731
    A, B, C = ld("A"), ld("B"), ld("C")
    from importlib import util
    sp = util.spec_from_file_location("s", Path(__file__).with_name("1137_score_eye.py"))
    S = util.module_from_spec(sp)
    sp.loader.exec_module(S)
    both = [c["num"] for c in key if c["num"] in A and c["num"] in B]
    kap = S.kappa([A[n] for n in both], [B[n] for n in both])
    grp = lambda v: "crown" if v and v.startswith("crown") else v  # noqa: E731
    kap_g = S.kappa([grp(A[n]) for n in both], [grp(B[n]) for n in both])
    for c in key:
        n = c["num"]
        c["A"], c["B"], c["C"] = A.get(n), B.get(n), C.get(n)
        c["label"] = A.get(n) if A.get(n) is not None and A.get(n) == B.get(n) else C.get(n)
    missed = json.loads((L.RES / "eye_d1_missed.json").read_text()) if (L.RES / "eye_d1_missed.json").exists() else {}
    per = {}
    for c in key:
        m = per.setdefault(c["diagram"], dict(image=c["page"], month_word=c["month_word"], counts=Counter()))
        m["counts"][c["label"] or "unresolved"] += 1
    rows = []
    for dgm, m in per.items():
        cnt = m["counts"]
        figs = sum(v for k, v in cnt.items() if k not in ("not_a_figure", "unresolved"))
        head = figs - cnt.get("no_head_visible", 0)
        crowns = cnt.get("crown_pointed", 0) + cnt.get("crown_knobbed", 0)
        rows.append(dict(diagram=dgm, image=m["image"], month_word=m["month_word"], counts=dict(cnt), figures=figs, head_visible=head,
                         crowns=crowns, crown_share=round(crowns / head, 4) if head else None,
                         missed_by_eye=missed.get(dgm)))
    rows.sort(key=lambda r: -(r["crown_share"] or 0))
    out = dict(kappa_AB=kap, kappa_AB_crowns_grouped=kap_g, n_candidates=len(key), per_diagram=rows,
               top=rows[0] if rows else None, all_or_most=[r["diagram"] for r in rows if (r["crown_share"] or 0) >= 0.8],
               totals=dict(Counter(c["label"] or "unresolved" for c in key)), figures=[{k: c[k] for k in ("id", "num", "page", "box", "diagram", "month_word", "label")} for c in key])
    L.atomic_json(out, L.RES / "headwear_census.json")
    print(json.dumps({k: v for k, v in out.items() if k != "figures"}, indent=1)[:3000])


def close5(m):
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0


def shape_of(img, box):
    x0, y0, x1, y1 = [int(v) for v in box]
    return close5(L.classify(np.ascontiguousarray(img[y0:y1, x0:x1]))["marked"])


def least_d(m, refs, transforms):
    best = 1e3
    for t, mm in SH.transforms(m):
        if t not in transforms:
            continue
        c = SH.place(mm, 48, maxw=96)
        for r in refs:
            W = max(c.shape[1], r.shape[1])
            A = np.zeros((48, W), bool)
            B = np.zeros((48, W), bool)
            A[:, :c.shape[1]] = c
            B[:, :r.shape[1]] = r
            best = min(best, SH.chamfer(A, B))
    return best


def upright_head(img, box, centre):
    """Top 35 % of the figure box after turning it so that 'away from the medallion centre' is up."""
    x0, y0, x1, y1 = [int(v) for v in box]
    cr = img[y0:y1, x0:x1]
    cx, cy = (x0 + x1) / 2 - centre[0], (y0 + y1) / 2 - centre[1]
    ang = np.degrees(np.arctan2(cx, -cy))        # 0 = figure above the centre (already upright)
    k = int(round(ang / 90.0)) % 4
    cr = np.rot90(cr, k)                          # coarse: nearest quarter turn
    h = cr.shape[0]
    return np.ascontiguousarray(cr[: max(4, int(0.35 * h))])


def shapes():
    rng = np.random.default_rng(SEED)
    paths = dict(L.pages())
    f4r = L.load_rgb(paths["f4r"])
    caps = [SH.place(shape_of(f4r, b), 48, maxw=96) for b in F4R_CAPS]
    cen = json.loads((L.RES / "headwear_census.json").read_text())["figures"]
    WORK.mkdir(parents=True, exist_ok=True)
    rows = []
    cache = {}
    def page(p):
        if p not in cache:
            cache.clear()
            cache[p] = L.load_rgb(paths[p])
        return cache[p]
    for c in cen:
        if c["label"] in ("cap", "beaded_cap", "crown_pointed", "crown_knobbed"):
            med = json.loads((L.DATA / "zodiac_medallions.json").read_text())["images"][c["page"]]
            centre = next((m["centre"] for m in med if m["diagram"] == c.get("diagram")), None) or [0, 0]
            head = upright_head(page(c["page"]), c["box"], centre)
            m = close5(L.classify(head)["marked"])
            d = least_d(m, caps, ["rot0", "rot0m", "rot90", "rot90m", "rot180", "rot180m", "rot270", "rot270m"])
            rows.append(dict(group="zodiac_" + c["label"], id=c["id"], page=c["page"], d=round(d, 4)))
    d56 = json.loads((L.BASE / "data56/objects/index.json").read_text())["entries"]
    for e in d56:
        if e["type"] == "worn_item" and "crown" in (e.get("subtype") or "") and e["section"] != "zodiac":
            m = shape_of(page(e["page"]), e["bbox_px"])
            rows.append(dict(group="bath_crown_data56", id=e["id"], page=e["page"], d=round(least_d(m, caps, ["rot0", "rot0m"]), 4)))
    objs = json.loads((L.DATA / "objects.json").read_text())["objects"]
    tips = [o for o in objs if o["page"] != "f4r" and (o["type"] in ("plant", "flower"))]
    pick = [tips[i] for i in rng.choice(len(tips), min(300, len(tips)), replace=False)]
    def top15(o):
        x0, y0, x1, y1 = o["bbox"]
        return [x0, y0, x1, y0 + max(8, int(0.15 * (y1 - y0)))]
    for o in pick:
        m = shape_of(page(o["page"]), top15(o))
        rows.append(dict(group="null_random_plant_tip", id=o["id"], page=o["page"], d=round(least_d(m, caps, ["rot0", "rot0m"]), 4)))
    null = np.array([r["d"] for r in rows if r["group"] == "null_random_plant_tip"])
    from scipy.stats import mannwhitneyu
    res = {}
    for g in sorted({r["group"] for r in rows} - {"null_random_plant_tip"}):
        v = np.array([r["d"] for r in rows if r["group"] == g])
        if len(v) >= 3:
            u = mannwhitneyu(v, null, alternative="less")
            res[g] = dict(n=len(v), median=round(float(np.median(v)), 4), null_median=round(float(np.median(null)), 4), p=float(u.pvalue),
                          effect_P_lt=round(float((v[:, None] < null[None, :]).mean()), 4))
    # crown-like plant tops book-wide: least d to the crown set (zodiac crowns + bath crowns)
    crown_refs = []
    for r in rows:
        if r["group"] in ("zodiac_crown_pointed", "zodiac_crown_knobbed", "bath_crown_data56"):
            pass
    crown_masks = []
    for c in cen:
        if c["label"] in ("crown_pointed", "crown_knobbed"):
            med = json.loads((L.DATA / "zodiac_medallions.json").read_text())["images"][c["page"]]
            centre = next((m["centre"] for m in med if m["diagram"] == c.get("diagram")), None) or [0, 0]
            crown_masks.append(SH.place(close5(L.classify(upright_head(page(c["page"]), c["box"], centre))["marked"]), 48, maxw=96))
    for e in d56:
        if e["type"] == "worn_item" and "crown" in (e.get("subtype") or "") and e["section"] != "zodiac":
            crown_masks.append(SH.place(shape_of(page(e["page"]), e["bbox_px"]), 48, maxw=96))
    tops = []
    for o in [o for o in objs if o["type"] in ("plant", "flower")]:
        m = shape_of(page(o["page"]), top15(o))
        tops.append(dict(id=o["id"], page=o["page"], box=top15(o), d_crown=round(least_d(m, crown_masks, ["rot0", "rot0m"]), 4)))
    nullc = []
    for o in pick:
        m = shape_of(page(o["page"]), top15(o))
        nullc.append(least_d(m, crown_masks, ["rot0", "rot0m"]))
    nullc = np.array(nullc)
    tops.sort(key=lambda t: t["d_crown"])
    for t in tops[:20]:
        t["pct_in_random_tips"] = round(float((nullc < t["d_crown"]).mean() * 100), 2)
    out = dict(headwear_vs_f4r_caps=res, rows=rows, n_crown_refs=len(crown_masks), closest_crown_like_tops=tops[:20],
               f4r_caps_boxes=F4R_CAPS)
    L.atomic_json(out, L.RES / "crowns_shapes.json")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1)[:3000])


if __name__ == "__main__":
    dict(candidates=candidates, census=census, shapes=shapes)[sys.argv[1]]()
