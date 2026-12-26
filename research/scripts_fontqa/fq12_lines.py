#!/usr/bin/env python3
"""Font v5 / v6 line comparison sheets, the final judge.  Real transcription lines set in each hand's font
(v3 | v5 | v6; the v5 sheets of PR #744 showed v3 | v4 | v5) next to the manuscript line itself, all seen through the
workshop's Manuscript ink filter.

  lines     per hand, the lines with the highest share of clean round-112 instances among lines with >= 25
            located glyphs on a page that has an image (LINES_PER_HAND per hand; the unified family gets one line
            of every hand).  Line box = union of the line's instance boxes, padded by one x-height.
  text      the line's words as located by round 112 (EVA, words joined by '.', the fonts' input convention),
            shaped with hb-view so ligatures, benches and @-codes go through the font's GSUB.
  scale     font size so the font's x-height (400 / 1000 em) equals the page x-height (fq02), both drawn 3x.
  ink       the set line is laid as ink on vellum with the page's photographic noise: the line image's median ink and
            paper colours, blurred like the
            photograph (Gaussian sigma = PHOTO_SIGMA native px: the median 10-90% edge rise of clean stroke profiles in
            the raw page crops / 2.56, measured by fq10_pen.py 'psf'), then the same filter.
  weight    ink area through the filter (pixels darker than the manuscript line's Otsu level, in pieces of at least
            (0.15 x-height)^2 so paper texture is not counted) inside the line's x-height core band (line_measure),
            font row / manuscript line, at native scale: 1.0 = the same visual weight (lines.json).  (PR #744 counted the whole glyph boxes, which also hold the neighbouring lines'
            ascenders and descenders; that version read every font as too light.)
  filter    Manuscript ink (manuscript-workshop crates/ws-filters): CLAHE clip 2.5 on an 8 x 8 tile grid (on the
            lightness channel), gamma 1.3, unsharp mask radius 1.5 px amount 0.6, applied to the whole page
            before the crop.
-> results_fontqa/v6/lines/lines_<family>.jpg (+ lines.json: which lines, which text, the ratios)
usage: fq12_lines.py [v6 font dir]
"""
import collections
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fq_common as K  # noqa: E402

FAMILIES = ["VoynichWorkshop"] + [f"VoynichWorkshop-Hand{i}" for i in range(1, 6)]
LINES_PER_HAND = 3
UP = 3
PHOTO_SIGMA = None      # read from results_fontqa/v5/pen_controls.json 'photo_psf'
OUT = K.OUT / "v6" / "lines"


def manuscript_ink(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    L = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(lab[..., 0])
    lab[..., 0] = L
    x = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32) / 255.0
    x = np.power(x, 1.3)
    blur = cv2.GaussianBlur(x, (0, 0), 1.5)
    x = np.clip(x + 0.6 * (x - blur), 0, 1)
    return (x * 255).astype(np.uint8)


def pick_lines():
    idx = K.image_index()
    lines = collections.defaultdict(list)
    for r in K.iter_glyph_instances():
        lines[r["line"]].append(r)
    by_hand = collections.defaultdict(list)
    for l, rs in lines.items():
        if len(rs) < 25 or rs[0]["page"] not in idx:
            continue
        by_hand[str(rs[0]["hand"])].append((sum(r["clean"] for r in rs) / len(rs), l))
    out = {}
    for h in "12345":
        out[h] = [l for _, l in sorted(by_hand[h], reverse=True)[:LINES_PER_HAND]]
    return out, lines


def line_text(rs):
    words = collections.OrderedDict()
    for r in sorted(rs, key=lambda r: (r["word_index"], r["k"])):
        words.setdefault(r["word_index"], r["word"])
    return ".".join(w for w in words.values() if w)


_page_cache = {}


def page_view(page):
    if page not in _page_cache:
        _page_cache.clear()
        bgr = cv2.imread(str(K.image_index()[page]))
        _page_cache[page] = (bgr, manuscript_ink(bgr))
    return _page_cache[page]


def xh_of(rs):
    import fq03_qa  # noqa: F401  (crop cache readers)
    vals = []
    for u in ("o", "a", "e", "y"):
        for r in K.load_instances(u):
            if r["page"] == rs[0]["page"]:
                vals.append(r["xh_page"])
                break
    return float(np.median(vals)) if vals else 24.0


def shaped(ttf, text, px):
    for attempt in range(4):                   # hb-view occasionally fails under load: retried
        with tempfile.TemporaryDirectory() as td:
            o = pathlib.Path(td) / "s.png"
            r = subprocess.run(["hb-view", str(ttf), text, f"--font-size={px}", "--margin=0", "--background=#FFFFFFFF",
                                "--foreground=#000000FF", "-o", str(o), "-O", "png"], capture_output=True)
            im = cv2.imread(str(o), cv2.IMREAD_UNCHANGED) if r.returncode == 0 else None
        if im is not None:
            break
        time.sleep(2 + 3 * attempt)
    if im is None:
        raise RuntimeError(f"hb-view failed 4 times: {r.stderr[:200]!r}")
    if im.ndim == 3 and im.shape[2] == 4:
        a = im[..., 3].astype(np.float32) / 255
        g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32)
        im = (g * a + 255 * (1 - a))
    elif im.ndim == 3:
        im = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return 1.0 - im.astype(np.float32) / 255.0          # ink coverage 0..1


def as_ink(cov, ink_c, paper_c, blur):
    cov = cv2.GaussianBlur(cov, (0, 0), blur)
    img = paper_c[None, None, :] * (1 - cov[..., None]) + ink_c[None, None, :] * cov[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


CORE_UNITS = ("o", "a", "e", "i", "n", "r", "s", "ch")
SPECK = 0.15          # ink pieces smaller than (SPECK x-height)^2 are paper texture, not strokes (not counted)


def ink_area(gray, T, xh_px):
    """pixels darker than T in connected pieces of at least (SPECK x-height)^2 (paper texture and specks dropped;
    the fq20 positive control found that counting every dark pixel made a line read about 20% heavier)."""
    m = (gray < T).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = st[1:, cv2.CC_STAT_AREA] >= (SPECK * xh_px) ** 2
    return float(st[1:, cv2.CC_STAT_AREA][keep].sum())


def line_measure(rs, sigma):
    """the manuscript side of the weight check for one line: crop through the filter, its ink / paper colours, the Otsu
    level of the filtered line inside its glyph boxes, and the ink area inside the line's x-height core band
    (baseline = median box bottom of the x-height glyphs, band = one x-height above it, across the line's boxes).
    Counting only the core band keeps the ascenders / descenders of the lines above and below out of the count."""
    page = rs[0]["page"]
    bgr, ink_view = page_view(page)
    xh = xh_of(rs)
    B = np.array([r["box_page"] for r in rs])
    H, W = bgr.shape[:2]
    x0, y0 = int(max(0, B[:, 0].min() - xh)), int(max(0, B[:, 1].min() - 0.6 * xh))
    x1, y1 = int(min(W, B[:, 2].max() + xh)), int(min(H, B[:, 3].max() + 0.6 * xh))
    crop = ink_view[y0:y1, x0:x1]
    raw = bgr[y0:y1, x0:x1]
    g = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
    ink_c = np.median(raw[g <= np.percentile(g, 12)], 0)
    paper_c = np.median(raw[g >= np.percentile(g, 60)], 0)
    gm = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    inbox = np.zeros(gm.shape, bool)
    for bx in B:
        inbox[max(0, int(bx[1]) - y0):max(0, int(bx[3]) - y0), max(0, int(bx[0]) - x0):max(0, int(bx[2]) - x0)] = True
    T, _ = cv2.threshold(gm[inbox].reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    core = [r["box_page"][3] for r in rs if r["eva"] in CORE_UNITS] or list(B[:, 3])
    base = float(np.median(core)) - y0
    top = base - xh
    bx0, bx1 = int(B[:, 0].min()) - x0, int(B[:, 2].max()) - x0
    band = gm[int(max(0, top)):int(max(0, base)), max(0, bx0):max(0, bx1)]
    return dict(crop=crop, raw=raw, B=B, xy=(x0, y0, x1, y1), xh=xh, ink_c=ink_c, paper_c=paper_c, T=float(T),
                area_core=ink_area(band, T, xh), sigma=sigma, text=line_text(rs),
                noise=float(np.std(g[g >= np.percentile(g, 60)])))


_BASE = {}


def baseline_row(ttf, px):
    """row of the baseline in an hb-view rendering of this font at this size (the bottom of a set 'o')."""
    k = (str(ttf), px)
    if k not in _BASE:
        cov = shaped(ttf, "o", px)
        rows = np.nonzero((cov >= 0.5).any(1))[0]
        _BASE[k] = int(rows.max()) + 1 if len(rows) else int(1.5 * px)
    return _BASE[k]


def font_row(cov, st, base_row, noise=0.0, seed=0):
    """set text (coverage) -> (filtered row image, ink area in its x-height core band at native scale)."""
    im = as_ink(cov, st["ink_c"], st["paper_c"], st["sigma"] * UP)
    if noise > 0:
        rng = np.random.default_rng(seed)
        im = np.clip(im.astype(np.float32) + rng.normal(0, noise, im.shape), 0, 255).astype(np.uint8)
    padn = int(0.6 * st["xh"] * UP)
    pad = np.zeros((padn, im.shape[1], 3), np.uint8) + st["paper_c"].astype(np.uint8)
    im = manuscript_ink(np.vstack([pad, im, pad]))
    b = padn + base_row
    band = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[int(max(0, b - st["xh"] * UP)):b]
    return im, ink_area(band, st["T"], st["xh"] * UP) / (UP * UP)


def label(img, s):
    bar = np.full((22, img.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, s, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (40, 40, 40), 1, cv2.LINE_AA)
    return np.vstack([bar, img])


def fit_w(img, w):
    if img.shape[1] > w:
        img = cv2.resize(img, (w, int(img.shape[0] * w / img.shape[1])), interpolation=cv2.INTER_AREA)
    return np.pad(img, ((0, 0), (0, w - img.shape[1]), (0, 0)), constant_values=255)


def main():
    v5dir = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else K.OUT / "fonts_v6"
    sigma = json.loads((K.OUT / "v5" / "pen_controls.json").read_text())["photo_psf"]["sigma_px"]
    picks, lines = pick_lines()
    OUT.mkdir(parents=True, exist_ok=True)
    record = {}
    for fam in FAMILIES:
        hand = fam.split("Hand")[-1] if "Hand" in fam else None
        use = picks[hand] if hand else [picks[h][0] for h in "12345" if picks[h]]
        fonts = [("v3", K.BASE / "results95/font_v3/fonts" / fam / f"{fam}.ttf"), ("v5", K.OUT / "fonts_v5" / fam / f"{fam}.ttf"),
                 ("v6", v5dir / fam / f"{fam}.ttf")]
        blocks = []
        for l in use:
            rs = lines[l]
            page = rs[0]["page"]
            st = line_measure(rs, sigma)
            x0, y0, x1, y1 = st["xy"]
            xh, crop, text = st["xh"], st["crop"], st["text"]
            ms = cv2.resize(crop, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
            rows = [label(ms, f"{l}  hand {rs[0]['hand']}  manuscript (Manuscript ink filter)")]
            areas = {}
            for tag, ttf in fonts:
                if not ttf.exists():
                    continue
                px = int(round(UP * xh / 0.4))
                cov = shaped(ttf, text, px)
                im, a = font_row(cov, st, baseline_row(ttf, px), noise=st["noise"], seed=7)
                areas[tag] = round(a / max(st["area_core"], 1.0), 3)
                rows.append(label(im, f"{tag} {fam}: {text}   ink area / manuscript (x-height band) {areas[tag]}"))
            w = max(r.shape[1] for r in rows)
            blocks.append(np.vstack([fit_w(r, w) for r in rows] + [np.full((14, w, 3), 255, np.uint8)]))
            record.setdefault(fam, []).append(dict(line=l, page=page, hand=rs[0]["hand"], text=text, xh=xh,
                                                    box=[x0, y0, x1, y1], clean_share=round(sum(r["clean"] for r in rs) / len(rs), 3),
                                                    ink_area_vs_manuscript_core=areas, photo_sigma_px=sigma))
        w = min(2400, max(b.shape[1] for b in blocks))
        sheet = np.vstack([fit_w(b, w) for b in blocks])
        cv2.imwrite(str(OUT / f"lines_{fam}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
        print(fam, sheet.shape, flush=True)
    K.dump(OUT / "lines.json", record)


if __name__ == "__main__":
    main()
