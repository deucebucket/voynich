#!/usr/bin/env python3
# Redacted copy: owner quotations, name, local paths or private links removed in this public copy; see kit_tools/alignment.tsv.
"""Round 99 addendum: word-shape crop DATA for a shape study.  Data only: no comparison with any reference signs, no meaning
assigned.  Three groups of Voynich "words" cut from the page images (ink black on white, tight crop):

  zodiac_label : every ZL star label (locus type Lz, 299), boxed by eye on the 12 zodiac panels, boxed by eye
  other_label  : seeded sample (seed 9901: the first 260 of a shuffle of the non-zodiac label loci, rosette foldout excluded, tried in order, at most 14 per page, first 150 that could be located) of ZL label loci (L0/La/Lc/Lf/Ln/Ls/Lt), boxed by eye
  para_word    : words of ordinary paragraph lines (@P*), seed 9902, EVA-length bins matched to the zodiac labels, max 20 per page

Inputs
  scripts99/996_hand_boxes.json  rough boxes made by eye (zodiac_label, other_label): {locus: {box, conf, note, source}} or null box = missing
  ZL transliteration (ledger/sources/..., not in git, see README data policy), page images (library/..., not in git),
  results22/work/voynich_manifest.json + results17/cache/dark/*.npz (round 17/22 line bands, used for para_word only).
Method per box (as scripts99/995_split_openers.py): background flattening (median 51 of a blurred gray), Otsu plus a fixed darkness
floor of 0.13, saturated paint dropped (HSV S >= 115), 3x3 close, keep components >= max(12, 3 % of the largest in the hand box);
then components that touch the box edge and lie mostly outside the word are dropped (centroid outside the hand box and less than half
of their area inside), and, for labels, strokes longer than 200 px (figure outlines).  The final box is the tight box of the kept ink.
The crop is axis-aligned and never rotated; angle_deg is the principal axis of the ink (image coordinates, y down, clockwise
positive, folded to (-90, 90]); null for words under 3 letters or nearly isotropic ink.
Writes data99/word_crops/{png/<id>.png, index.json, sheet_<group>_<k>.png, README.md}."""
import sys as _vsys, pathlib as _vpl
_vsys.path.append(str(next(q for q in _vpl.Path(__file__).resolve().parents if (q / "voyconfig.py").exists())))
from voyconfig import main_root, require  # noqa: E402  (portability: no hard-coded paths)
import json, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, cv2

cv2.setNumThreads(2)
BASE = Path(__file__).resolve().parent.parent
MAIN = main_root()
def pick(rel):
    for r in (BASE, MAIN):
        if (r / rel).exists(): return r / rel
    raise FileNotFoundError(rel)
SRC = pick("library/manuscripts/voynich/source")
ZL = pick("ledger/sources/voynich_nu_transliterations/ZL3b-n.txt")
OUT = BASE / "data99/word_crops"; (OUT / "png").mkdir(parents=True, exist_ok=True)
HAND = BASE / "scripts99/996_hand_boxes.json"
SEED_OTHER, SEED_PARA = 9901, 9902
PANEL_IMAGE = {"f70v2": "0127-70v-part.jpg", "f70v1": "0128-70v-part-2.jpg", "f71r": "0129-f71r.jpg", "f71v": "0130-71v-and-72r.jpg",
               "f72r1": "0130-71v-and-72r.jpg", "f72r2": "0130-71v-and-72r.jpg", "f72r3": "0130-71v-and-72r.jpg",
               "f72v3": "0131-72v-part.jpg", "f72v2": "0131-72v-part.jpg", "f72v1": "0132-72v-part-2.jpg",
               "f73r": "0133-f73r.jpg", "f73v": "0134-f73v.jpg"}


# ---------------------------------------------------------------- ZL
def zl_lines():
    out = []
    for line in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"<(f[^.>]+)\.(\d+),(.)(\w+)>\s*(?:<!([\d:]+)>)?\s*(.*)", line)
        if m: out.append(dict(page=m[1], n=int(m[2]), sep=m[3], typ=m[4], clock=m[5], text=m[6].strip(), locus=f"{m[1]}.{m[2]}"))
    return out

def clean_zl(t):
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    return re.sub(r"\{[^}]*\}", lambda m: "#" if ("@" in m[0] or ";" in m[0]) else m[0][1:-1], t)

def nchars(t): return len(re.sub(r"[^a-zA-Z#]", "", clean_zl(t)))


# ---------------------------------------------------------------- ink
def ink_components(crop, floor=0.13, minarea=12, sat=115):
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.medianBlur(cv2.GaussianBlur(g, (0, 0), 3).astype(np.uint8), 51).astype(np.float32) + 1
    dark = np.clip(1 - g / bg, 0, 1)
    d8 = (dark * 255 / max(dark.max(), 1e-6)).astype(np.uint8)
    _, m = cv2.threshold(d8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    m = np.maximum(m, ((dark > floor) * 255).astype(np.uint8))
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    m = (m > 0) & (hsv[:, :, 1] < sat)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    return cv2.connectedComponentsWithStats(m, 8)

def ink_binary(crop, minarea=12):
    n, lab, st, cen = ink_components(crop)
    ok = np.zeros(n, bool)
    if n > 1: ok[1:] = st[1:, cv2.CC_STAT_AREA] >= minarea
    return ok[lab]

def extract(im, hand, label=False, pad=14, ymax=None):
    """hand = rough box [x0,y0,x1,y1].  Returns (final tight box, bool mask over that box, notes) or None."""
    H, W = im.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in hand]
    px0, py0, px1, py1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    n, lab, st, cen = ink_components(im[py0:py1, px0:px1])
    if n <= 1: return None
    ok = np.zeros(n, bool)
    inside = []
    for i in range(1, n):
        gx, gy = cen[i][0] + px0, cen[i][1] + py0
        if x0 <= gx <= x1 and y0 <= gy <= y1: inside.append(st[i, cv2.CC_STAT_AREA])
    if not inside: return None
    thr = max(12, 0.03 * max(inside))
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]
        if a < thr: continue
        x, y, w, h = st[i, 0] + px0, st[i, 1] + py0, st[i, 2], st[i, 3]
        gx, gy = cen[i][0] + px0, cen[i][1] + py0
        cin = x0 <= gx <= x1 and y0 <= gy <= y1
        if not cin:
            ox = max(0, min(x + w, x1) - max(x, x0)); oy = max(0, min(y + h, y1) - max(y, y0))
            if ox * oy < 0.5 * w * h: continue            # touches the box edge, mostly outside the word
        if label and max(w, h) > 200: continue            # figure outline stroke
        ok[i] = True
    if not ok.any(): return None
    if ymax is not None:                                    # paragraph words: drop strokes of the neighbouring lines
        idx = np.nonzero(ok)[0]
        areas = st[idx, cv2.CC_STAT_AREA].astype(float)
        wy = float((cen[idx, 1] * areas).sum() / areas.sum())
        for i in idx:
            if abs(cen[i][1] - wy) > ymax: ok[i] = False
        if not ok.any(): return None
    m = ok[lab]
    ys, xs = np.nonzero(m)
    fb = [int(xs.min()) + px0, int(ys.min()) + py0, int(xs.max()) + 1 + px0, int(ys.max()) + 1 + py0]
    return fb, m[fb[1] - py0:fb[3] - py0, fb[0] - px0:fb[2] - px0]

def ink_stats(mask):
    n, _, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    a = st[1:, cv2.CC_STAT_AREA]
    return int(n - 1), float(a.max() / a.sum()) if len(a) else 1.0

def angle_of(mask, n):
    if n < 3: return None
    ys, xs = np.nonzero(mask)
    if len(xs) < 40: return None
    X = np.stack([xs, ys], 1).astype(np.float64); X -= X.mean(0)
    w, v = np.linalg.eigh(np.cov(X.T))
    if math.sqrt(w[1] / max(w[0], 1e-9)) < 1.5: return None
    a = math.degrees(math.atan2(v[1, 1], v[0, 1]))
    a = (a + 90) % 180 - 90
    return round(a, 1)


# ---------------------------------------------------------------- para words (round 17/22 line bands)
def para_candidates():
    sys.path.insert(0, str(require("workshop_sync_dir")))   # tools/workshop_sync of the workshop tree (not on main)
    from boxes import read_geometry, warped_shape
    man = json.load(open(pick("results22/work/voynich_manifest.json")))
    files = {}
    for f in SRC.iterdir():
        m = re.match(r"\d+-(f\d+[rv]\d*)\.jpg$", f.name)
        if m: files[m[1]] = f.name
    byp = defaultdict(dict)
    for z in zl_lines():
        if z["typ"].startswith("P"): byp[z["page"]][z["n"]] = z
    out = []
    for pg in man["pages"]:
        pid = pg["id"]
        if pid not in files or pid not in byp: continue
        th, ty, shape = read_geometry(str(pick(f"results17/cache/dark/{pid}.npz")))
        im = cv2.imread(str(SRC / files[pid])); h, w = im.shape[:2]
        if warped_shape(w, h, th) != shape: continue
        c, s = math.cos(th), math.sin(th)
        dw = cv2.warpAffine(im, np.array([[c, s, 0], [-s, c, ty]], np.float64), (shape[1], shape[0]), flags=cv2.INTER_LINEAR, borderValue=(200, 200, 200))
        back = lambda xp, yp: (c * xp - s * (yp - ty), s * xp + c * (yp - ty))
        for ln in pg["lines"]:
            n = int(ln["id"].split(":")[1]); z = byp[pid].get(n)
            if not z or "<->" in z["text"]: continue
            t = re.sub(r"<[^>]*>", "", z["text"])
            if re.search(r"[?!<>]", t): continue
            words = re.split(r"[.,]", t); seps = re.findall(r"[.,]", t); k = len(words)
            if any(not clean_zl(wd) for wd in words): continue
            y0 = max(0, int(ln["cy"] - ln["pitch"] / 2)); y1 = min(shape[0], int(ln["cy"] + ln["pitch"] / 2))
            x0 = max(0, int(ln["x0"] - 30)); x1 = min(shape[1], int(ln["x1"] + 30))
            py0, py1 = max(0, y0 - 40), min(shape[0], y1 + 40)
            sub = ink_binary(dw[py0:py1, x0:x1])[y0 - py0:y1 - py0].astype(np.uint8)    # cut to the band, then label
            nn, lab, st, cen = cv2.connectedComponentsWithStats(sub, 8)
            keep = np.zeros_like(sub)
            for i in range(1, nn):
                if st[i, 4] >= 12 and (y1 - y0) * 0.10 < cen[i][1] < (y1 - y0) * 0.90: keep[lab == i] = 1
            xs = np.nonzero(keep.sum(0) > 0)[0]
            if len(xs) < 5: continue
            gaps = [(x - p - 1, p, x) for p, x in zip(xs[:-1], xs[1:]) if x - p > 1]
            if len(gaps) < k - 1: continue
            g = sorted(gaps, key=lambda t: -t[0]); cut = sorted(g[:k - 1], key=lambda t: t[1])
            nextg = g[k - 1][0] if len(g) > k - 1 else 0
            mingap = g[k - 2][0] if k > 1 else 99
            conf = "high" if (k == 1 or mingap >= max(8, 1.5 * nextg)) else ("medium" if mingap > nextg else "low")
            bounds = [xs[0]] + [v for gp in cut for v in (gp[1], gp[2])] + [xs[-1]]
            for i, wd in enumerate(words):
                bx0, bx1 = bounds[2 * i], bounds[2 * i + 1] + 1
                yy = np.nonzero(keep[:, bx0:bx1].sum(1))[0]
                if len(yy) == 0: continue
                wy0, wy1 = int(yy.min()) + y0, int(yy.max()) + 1 + y0
                X0, X1 = bx0 + x0, bx1 + x0
                pts = [back(X0, wy0), back(X1, wy0), back(X0, wy1), back(X1, wy1)]
                box = [int(min(p[0] for p in pts)), int(min(p[1] for p in pts)), int(max(p[0] for p in pts)) + 1, int(max(p[1] for p in pts)) + 1]
                unc = (i > 0 and seps[i - 1] == ",") or (i < len(seps) and seps[i] == ",")
                out.append(dict(page=pid, image=files[pid], locus=f"{pid}.{n}", wi=i, nw=k, zl=wd, n=nchars(wd), box=box, wpc=(X1 - X0) / max(1, nchars(wd)),
                                dw=X1 - X0, conf=conf, unc=bool(unc)))
    return out

def length_bin(n): return 0 if n <= 3 else 1 if n <= 5 else 2 if n <= 7 else 3
BIN_NAMES = ["1-3", "4-5", "6-7", "8+"]

def sample_para(cands, zod_bins):
    byl = defaultdict(list)
    for x in cands: byl[x["locus"]].append(x)
    pool = []
    for ws in byl.values():
        if ws[0]["nw"] != len(ws) or len(ws) < 2: continue                 # every word of the line segmented
        tot = sum(x["dw"] for x in ws) / sum(x["n"] for x in ws)
        if all(0.55 <= x["wpc"] / tot <= 1.7 and 14 <= x["wpc"] <= 55 for x in ws if x["n"] >= 3):
            pool += [x for x in ws if x["n"] > 0 and not x["unc"]]        # no word next to an uncertain space (',')
    r = random.Random(SEED_PARA); r.shuffle(pool)
    tot_z = sum(zod_bins.values())
    for N in range(400, 100, -2):
        quota = {b: round(N * zod_bins[b] / tot_z) for b in range(4)}
        got, cnt, pg = [], Counter(), Counter()
        for x in pool:
            b = length_bin(x["n"])
            if cnt[b] >= quota[b] or pg[x["page"]] >= 20: continue
            got.append(x); cnt[b] += 1; pg[x["page"]] += 1
        if all(cnt[b] >= quota[b] for b in range(4)): return got, quota, len(pool)
    return got, quota, len(pool)


# ---------------------------------------------------------------- run
def main():
    hand = json.load(open(HAND))
    Z = zl_lines()
    zl_by = {z["locus"]: z for z in Z}
    imgs = {}
    def img(name):
        if name not in imgs:
            imgs.clear(); imgs[name] = cv2.imread(str(SRC / name))
        return imgs[name]
    rows = []; missing = []
    def emit(gid, group, loc, text, image, hbox, conf, note, named=None, label=True, source=""):
        text = re.sub(r"<![^>]*>", "", text).strip()
        res = extract(img(image), hbox, label=label, ymax=None if label else 36)
        if res is None:
            missing.append(dict(group=group, locus=loc, zl_text=text, reason="no ink found in hand box"))
            return
        fb, mask = res
        n = nchars(text)
        ncomp, big = ink_stats(mask)
        dens = float(mask.mean())
        if label and (ncomp > 1.6 * max(n, 1) or (n >= 5 and big > 0.6) or dens < 0.045):      # speckle / blob: not a usable word shape
            missing.append(dict(group=group, locus=loc, zl_text=text, reason=f"box found by eye but ink extraction unusable ({ncomp} components for {n} letters, largest {big:.2f} of ink, density {dens:.3f})"))
            return
        cv2.imwrite(str(OUT / "png" / (gid + ".png")), np.where(mask, 0, 255).astype(np.uint8))
        rows.append(dict(id=gid, group=group, page=loc.split(".")[0], image="library/manuscripts/voynich/source/" + image, locus=loc, zl_text=text,
                         n_chars=n, box=fb, angle_deg=angle_of(mask, n), confidence=conf, named=named, note=note, n_components=ncomp))
    # 1. zodiac labels
    zl_z = [z for z in Z if z["typ"] == "Lz"]
    for z in zl_z:
        h = hand["zodiac_label"].get(z["locus"])
        gid = "zod_" + z["locus"].replace(".", "_")
        if not h or not h.get("box"):
            missing.append(dict(group="zodiac_label", locus=z["locus"], zl_text=z["text"], reason=(h or {}).get("note", "not found")))
            continue
        named = "oncia_71v72r_17" if z["locus"] == "f72r1.4" else None
        emit(gid, "zodiac_label", z["locus"], z["text"], PANEL_IMAGE[z["page"]], h["box"], h["conf"], h.get("note", ""), named)
    # 2. other labels
    zod_bins = Counter(length_bin(r["n_chars"]) for r in rows if r["group"] == "zodiac_label")   # bins of the labels actually found
    cand_loci = [z for z in Z if z["typ"].startswith("L") and z["typ"] not in ("Lz", "Lp", "Lx") and z["page"] != "fRos"]
    idx = list(range(len(cand_loci))); random.Random(SEED_OTHER).shuffle(idx)
    perm = [cand_loci[i] for i in idx[:260]]
    per_page = Counter(); taken = 0
    for z in perm:
        h = hand["other_label"].get(z["locus"])
        if not h or not h.get("box"):
            missing.append(dict(group="other_label", locus=z["locus"], zl_text=z["text"], reason=(h or {}).get("note", "not found")))
            continue
        if taken >= 150 or per_page[z["page"]] >= 14: continue
        before = len(rows)
        emit("lab_" + z["locus"].replace(".", "_"), "other_label", z["locus"], z["text"], h["image"], h["box"], h["conf"], (h.get("note", "") + " type " + z["typ"]).strip())
        if len(rows) > before: taken += 1; per_page[z["page"]] += 1
    # 3. paragraph words
    cands = para_candidates()
    got, quota, npool = sample_para(cands, zod_bins)
    for x in got:
        hb = [x["box"][0], x["box"][1] - 3, x["box"][2], x["box"][3] + 3]
        emit(f"para_{x['page']}_{x['locus'].split('.')[1]}_{x['wi']}", "para_word", x["locus"], x["zl"], x["image"], hb, x["conf"],
             f"word {x['wi'] + 1} of {x['nw']} in line; boxed by line band + ink column gaps", label=False)
    json.dump(dict(note=__doc__.strip().split("\n")[0], seeds=dict(other_label=SEED_OTHER, para_word=SEED_PARA), para_quota=dict(zip(BIN_NAMES, quota.values())),
                   zodiac_bins=dict(zip(BIN_NAMES, [zod_bins[b] for b in range(4)])), items=rows, missing=missing), open(OUT / "index.json", "w"), indent=1)
    sheets(rows); write_readme()
    print(Counter(r["group"] for r in rows), Counter((r["group"], r["confidence"]) for r in rows), len(missing))

def write_readme():
    d = json.load(open(OUT / "index.json")); rows, miss = d["items"], d["missing"]
    cnt = {g: Counter(r["confidence"] for r in rows if r["group"] == g) for g in ("zodiac_label", "other_label", "para_word")}
    mc = Counter((m["group"], m["reason"].split(" (")[0]) for m in miss)
    named = [r for r in rows if r["named"]]
    L = ["# word_crops: word-shape crop data (round 99 addendum)", "",
         "Data only: ink-only crops of Voynich words for a later shape study. No comparison with any reference signs is made here and no meaning is assigned.",
         "Built by `scripts99/996_label_crops.py` (rough hand boxes in `scripts99/996_hand_boxes.json`); `index.json` lists every crop.", "",
         "## Files", "- `png/<id>.png`: ink black on white, tight box, never rotated (axis-aligned crop of the page image).",
         "- `index.json`: `items` (id, group, page, image, locus = ZL locus id, zl_text, n_chars, box [x0,y0,x1,y1] in full-resolution px of the image, angle_deg, confidence, named, note, n_components) and `missing`.",
         "- `sheet_<group>_<k>.png`: contact sheets of the ink crops (caption: locus, ZL text, confidence initial).", "",
         "## Counts", "| group | crops | high | medium | low |", "|---|---|---|---|---|"]
    for g, c in cnt.items(): L.append(f"| {g} | {sum(c.values())} | {c['high']} | {c['medium']} | {c['low']} |")
    L += ["", "## Method",
          "- zodiac_label: all 299 ZL loci of type Lz on the 12 panels (f70v1, f70v2, f71r, f71v, f72r1-3, f72v1-3, f73r, f73v; images 0127-0134, panel to image map as in `scripts64/lib64.py`). Boxes: automatic ink-cluster candidates around the star of the figure linked in `results64/labels.json` (ring order and clock position), chosen or drawn by eye on gridded contact sheets with the clock-direction ray (by agents reading the images, not by a human expert), then re-snapped to ink.",
          "- other_label: ZL label loci of non-zodiac pages (L0/La/Lc/Lf/Ln/Ls/Lt; rosette foldout excluded), seed 9901 shuffle, the first 260 tried in order, located by eye with the ZL line order of the page, max 14 per page, first 150 located are kept.",
          "- para_word: paragraph lines (@P*) of the round 22 pages, line bands from round 17/22 (deskewed frame), words split at the largest ink-column gaps (k-1 gaps for k ZL words; lines with uncertain-space commas count the comma as a gap, words next to a comma are excluded; lines with `?`, `!`, `<->` skipped), lines accepted only if every word width per letter is within 0.55-1.7 of the line mean and 14-55 px; seed 9902; at most 20 per page; sampled so the EVA letter-count bins 1-3, 4-5, 6-7, 8+ have the proportions of the zodiac labels found (quota shown in index.json `para_quota` against `zodiac_bins`). The bin 8+ is the scarcest, which caps the sample size.",
          "- Ink: background flattening, Otsu plus fixed darkness floor 0.13, saturated paint (HSV S >= 115) dropped, 3x3 close, components >= max(12, 3 % of the largest in the hand box) kept; components touching the box edge and mostly outside the word dropped; for labels strokes longer than 200 px dropped (figure outlines); for para words strokes of neighbouring lines (centroid more than 36 px from the word's ink centre of mass) dropped.",
          "- Labels whose ink is speckle, a blob or very thin (more than 1.6 components per letter, largest component > 0.6 of the ink, or ink density < 0.045) are moved to `missing`: the box was found but no usable word shape can be extracted (faded ink, wash, figure texture).",
          "- angle_deg: principal axis of the ink (image coordinates, y down, clockwise positive, folded to (-90, 90]); null for words of fewer than 3 letters or near-isotropic ink. The baseline direction is not known more precisely than this (text on the wheels is written at odd angles, often upside down; the sign of the direction is not recorded).",
          "- Confidence: zodiac/other = reading by eye (high: glyph shapes and length match the EVA text and position; medium: position and length match; low: plausible only). para_word: high = a clear gap structure (largest k-1 gaps at least 1.5x the next gap and >= 8 px), medium/low weaker; all para boxes were checked on contact sheets.", ""]
    if named: L += ["## Named item", f"- `{named[0]['id']}`: `named: \"oncia_71v72r_17\"`; label beside the held star object 71v-and-72r_17 (data56; star bbox px [3156,489,3351,730], image 0130, holder woman) = ZL locus {named[0]['locus']} `{named[0]['zl_text']}` (box {named[0]['box']}, confidence {named[0]['confidence']}).", ""]
    L += ["## Missing and why"]
    for (g, why), c in sorted(mc.items()): L.append(f"- {g}: {c} x {why}")
    L += ["", "Per-locus reasons are in `index.json` `missing`. Zodiac loci not found are mostly faded panels (f72v3), multi-word inner-ring labels written among ring text and figure strokes, and labels that could not be told from ring text. Other-label misses: loci whose page region could not be matched to the ZL order (e.g. f67v1, f68r1/r2 star panels, single-letter margin labels)."]
    open(OUT / "README.md", "w").write("\n".join(L) + "\n")

def sheets(rows):
    cw, ch, cols, per = 230, 100, 6, 66
    for grp in ("zodiac_label", "other_label", "para_word"):
        R = [r for r in rows if r["group"] == grp]
        tiles = []
        for r in R:
            m = cv2.imread(str(OUT / "png" / (r["id"] + ".png")), 0)
            s = min((cw - 10) / m.shape[1], (ch - 28) / m.shape[0], 1.0)
            t = cv2.resize(m, (max(1, int(m.shape[1] * s)), max(1, int(m.shape[0] * s))), interpolation=cv2.INTER_AREA)
            cell = np.full((ch, cw), 255, np.uint8); cell[4:4 + t.shape[0], 4:4 + t.shape[1]] = t
            cv2.putText(cell, f"{r['locus']} {r['zl_text'][:18]} {r['confidence'][0]}", (3, ch - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.38, 90, 1)
            cv2.rectangle(cell, (0, 0), (cw - 1, ch - 1), 200, 1)
            tiles.append(cell)
        for k in range(0, len(tiles), per):
            ts = tiles[k:k + per]; ts += [np.full((ch, cw), 255, np.uint8)] * (-len(ts) % cols)
            cv2.imwrite(str(OUT / f"sheet_{grp}_{k // per}.png"), np.vstack([np.hstack(ts[i:i + cols]) for i in range(0, len(ts), cols)]))


if __name__ == "__main__":
    main()
