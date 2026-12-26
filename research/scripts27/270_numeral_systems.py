#!/usr/bin/env python3
"""Round 27, step 0: build the numeral-systems reference catalogue and glyph set.

Reads scripts27/numeral_data27.py (hand-written records), renders every primitive numeral sign it
can from free fonts or procedural drawing, checks the cited URLs, and writes
  data27/numeral_systems.json
  data27/glyphs/<system>/<label>.png   (+ data27/glyphs/index.json with licence per file)
  data27/url_check.json
Network: only HTTP GETs on the cited URLs (no other service).  CPU only.
Usage: python3 scripts27/270_numeral_systems.py [--no-net]
"""
import glob, json, os, sys, time, unicodedata, math, hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib import request, error

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont, TTCollection

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts27"))
import numeral_data27 as D

OUT = BASE / "data27"
GL = OUT / "glyphs"
FONT_SIZE = 120
PAD = 10

# ---------------------------------------------------------------- fonts
FREE_DIRS = {  # directory fragment -> licence label (for the font; the PNG is a rendering of it)
    "google-noto-vf": "SIL OFL 1.1 (Noto)", "google-noto/": "SIL OFL 1.1 (Noto)", "noto-cjk": "SIL OFL 1.1 (Noto CJK)",
    "google-noto-sans-cjk-fonts": "SIL OFL 1.1 (Noto CJK)", "liberation": "SIL OFL 1.1 (Liberation)",
    "stix": "SIL OFL 1.1 (STIX Two)", "google-droid-sans-fonts": "Apache-2.0 (Droid)", "jomolhari": "SIL OFL 1.1 (Jomolhari)",
    "sil-padauk": "SIL OFL 1.1 (Padauk)", "data27/fonts": "SIL OFL 1.1 (Noto, fetched from notofonts.github.io)",
}
NOTO_FETCH = ["EgyptianHieroglyphs", "Cuneiform", "OldItalic", "Coptic", "Glagolitic", "Brahmi", "Kharoshthi", "Mongolian", "Ogham",
              "LinearB", "Phoenician", "ImperialAramaic", "Palmyrene", "Nabataean", "InscriptionalParthian", "InscriptionalPahlavi",
              "PsalterPahlavi", "Manichaean", "Sogdian", "OldSouthArabian", "Hatran"]

def fetch_fonts():
    """Download the ancient-script Noto fonts (SIL OFL) that the system lacks into data27/fonts/ (not committed)."""
    d = BASE / "data27" / "fonts"; d.mkdir(parents=True, exist_ok=True)
    for n in NOTO_FETCH:
        f = d / ("NotoSans%s-Regular.ttf" % n)
        if f.exists(): continue
        u = "https://github.com/notofonts/notofonts.github.io/raw/main/fonts/NotoSans%s/hinted/ttf/%s" % (n, f.name)
        try:
            with request.urlopen(request.Request(u, headers={"User-Agent": "research-catalogue-check/1.0"}), timeout=60) as r:
                f.write_bytes(r.read())
        except Exception as e:
            print("font fetch failed", n, e)
BAD = ("Bold", "Italic", "Condensed", "Light", "Thin", "Black", "Medium", "Semi", "Extra", "Display", "UI", "Mono", "Emoji", "Math", "Demi")

def font_files():
    fs = []
    for f in glob.glob("/usr/share/fonts/**/*", recursive=True) + glob.glob(str(BASE / "data27" / "fonts" / "*.ttf")):
        if not f.lower().endswith((".ttf", ".otf", ".ttc")):
            continue
        lic = next((v for k, v in FREE_DIRS.items() if k in f), None)
        if not lic or any(b in os.path.basename(f) for b in BAD):
            continue
        fs.append((f, lic))
    def key(t):
        n = os.path.basename(t[0])
        return (0 if n.startswith(("NotoSans", "NotoSerif")) else 1 if "Liberation" in n else 2, 0 if "Sans" in n else 1, len(n), n)
    return sorted(fs, key=key)

_CM = {}
def cmap(path):
    if path not in _CM:
        try:
            if path.lower().endswith(".ttc"):
                _CM[path] = set(TTCollection(path, lazy=True).fonts[0].getBestCmap().keys())
            else:
                _CM[path] = set(TTFont(path, lazy=True).getBestCmap().keys())
        except Exception:
            _CM[path] = set()
    return _CM[path]



def find_font(text, prefer=None):
    cps = [ord(c) for c in text]
    cand = [t for t in FONTS if prefer and prefer in t[0]] + FONTS if prefer else FONTS
    for path, lic in cand:
        cm = cmap(path)
        if all(c in cm for c in cps):
            return path, lic
    return None, None

def render_text(text, path, size=FONT_SIZE):
    f = ImageFont.truetype(path, size, index=0)
    W = int(size * (len(text) + 2))
    im = Image.new("L", (W, size * 3), 255)
    ImageDraw.Draw(im).text((size // 2, size // 2), text, font=f, fill=0)
    return crop(im)

def crop(im, pad=PAD):
    a = np.array(im)
    ys, xs = np.where(a < 160)
    if len(ys) == 0:
        return None
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    out = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 255)
    out.paste(im, (pad, pad))
    return out

# ---------------------------------------------------------------- procedural drawings (builder's own, CC0)
def _canvas(w, h, s=4):
    return Image.new("L", (w * s, h * s), 255), s

def draw_polys(polys, w=1.0, h=1.0, lw=0.09, height=110, closed=()):
    """polys: list of point lists in a (0..w, 0..h) box, y up."""
    sc = height / h
    W, H = int(w * sc) + 2 * PAD, height + 2 * PAD
    S = 4
    im = Image.new("L", (W * S, H * S), 255)
    d = ImageDraw.Draw(im)
    lwp = max(2, int(lw * sc * S))
    for i, pts in enumerate(polys):
        P = [((x * sc + PAD) * S, ((h - y) * sc + PAD) * S) for x, y in pts]
        if i in closed:
            P = P + [P[0]]
        d.line(P, fill=0, width=lwp, joint="curve")
        for (x, y) in (P[0], P[-1]):
            d.ellipse([x - lwp / 2, y - lwp / 2, x + lwp / 2, y + lwp / 2], fill=0)
    im = im.resize((W, H), Image.LANCZOS)
    return crop(im)

def cist_segments(n):
    """Cistercian numeral n (1-9999) -> list of segments, staff from (0,0) to (0,3), unit height 1.
    Quadrant marks are defined for the upper right; the others mirror/flip."""
    def quad(d):
        s = []
        if d in (1, 5, 7, 9): s.append(((0, 3), (1, 3)))
        if d in (2, 8, 9): s.append(((0, 2), (1, 2)))
        if d == 3: s.append(((0, 3), (1, 2)))
        if d in (4, 5): s.append(((0, 2), (1, 3)))
        if d in (6, 7, 8, 9): s.append(((1, 3), (1, 2)))
        return s
    segs = [((0, 0), (0, 3))]
    th = [n // 1000 % 10, n // 100 % 10, n // 10 % 10, n % 10]
    for d, (fx, fy) in zip(th, [(-1, -1), (1, -1), (-1, 1), (1, 1)]):  # thousands LL, hundreds LR, tens UL, units UR
        for (x0, y0), (x1, y1) in quad(d):
            if fy < 0: y0, y1 = 3 - y0, 3 - y1
            segs.append(((fx * x0, y0), (fx * x1, y1)))
    return segs

def draw_cist(n):
    return draw_polys([[a, b] for a, b in cist_segments(n)], w=2.0, h=3.0, lw=0.07, height=150)

def shift(poly, dx): return [(x + dx, y) for x, y in poly]

def draw_named(name):
    if name.startswith("cist"):
        n = int(name[4:])
        im = draw_cist(n)
        return im
    if name.startswith("aztec") and name[5:].isdigit():
        n = int(name[5:])
        S = 4; r = 9
        W = 6 * 28 + 20; im = Image.new("L", (W * S, 70 * S), 255); d = ImageDraw.Draw(im)
        for i in range(n):
            cx = (14 + i * 26) * S; cy = 35 * S
            d.ellipse([cx - r * S, cy - r * S, cx + r * S, cy + r * S], fill=0)
        return crop(im.resize((W, 70), Image.LANCZOS))
    if name == "aztec_flag":
        return draw_polys([[(0.2, 0), (0.2, 1)], [(0.2, 1), (0.9, 0.78), (0.2, 0.55)]], w=1.0, h=1.0, lw=0.1, height=110)
    if name == "etr1":
        return draw_polys([[(0.5, 0), (0.5, 1)]], w=1.0, lw=0.1)
    if name == "etr5":
        return draw_polys([[(0.1, 0), (0.5, 1), (0.9, 0)]], lw=0.1)
    if name == "etr10":
        return draw_polys([[(0.1, 0), (0.9, 1)], [(0.1, 1), (0.9, 0)]], lw=0.1)
    if name == "mha4":
        return draw_polys([[(0.3, 1), (0.75, 0.88), (0.65, 0.62), (0.3, 0.55), (0.2, 0.78), (0.3, 1)],
                           [(0.5, 0.58), (0.82, 0.25), (0.62, 0.02), (0.3, 0.1)]], lw=0.1)
    if name == "mha5":
        return draw_polys([[(0.3, 1), (0.2, 0.62), (0.58, 0.72), (0.84, 0.42), (0.72, 0.08), (0.38, 0.0)]], lw=0.1)
    if name == "mha7":
        return draw_polys([[(0.08, 0), (0.5, 1), (0.92, 0)]], lw=0.1)
    if name == "mha7v":
        return draw_polys([[(0.08, 1), (0.5, 0), (0.92, 1)]], lw=0.1)
    raise KeyError(name)

# ---------------------------------------------------------------- catalogue assembly
def check_url(u):
    if "#" in u: u0 = u.split("#")[0]
    else: u0 = u
    try:
        rq = request.Request(u0, headers={"User-Agent": "research-catalogue-check/1.0"})
        with request.urlopen(rq, timeout=20) as r:
            return u, r.status
    except error.HTTPError as e:
        return u, e.code
    except Exception as e:
        return u, "ERR " + type(e).__name__

def slug(label):
    return "".join(c if c.isalnum() or c in "_-" else "_" for c in label)

def main(net=True):
    global FONTS
    if net: fetch_fonts()
    FONTS = font_files()
    OUT.mkdir(exist_ok=True); GL.mkdir(exist_ok=True)
    cat = [dict(e) for e in D.CAT]
    # glyphs
    gindex = []; summary = {}
    for e in cat:
        sid = e["id"]; specs = D.GLYPHS.get(sid, [])
        got, miss = [], []
        for label, spec in specs:
            im = None; src = ""; lic = ""; fnt = ""; cps = ""
            if spec.startswith("draw:"):
                im = draw_named(spec[5:]); lic = "CC0 (drawn by the builder)"; fnt = "procedural"
                if sid == "medieval_hindu_arabic_europe": src = "schematic redraw, not a facsimile"
                elif sid == "cistercian": src = "geometry from published description"
                elif sid == "etruscan": src = "schematic redraw (no free font encodes U+10320-10323)"
            else:
                text = unicodedata.lookup(spec[5:]) if spec.startswith("name:") else spec
                prefer = "CJK" if any(0x3000 <= ord(c) < 0xA000 for c in text) else None
                path, lic = find_font(text, prefer)
                if path:
                    im = render_text(text, path); fnt = os.path.basename(path); cps = " ".join("U+%04X" % ord(c) for c in text)
                    lic = lic + "; PNG is a rendering of the Unicode character(s)"
            if im is None:
                miss.append(label); continue
            d = GL / sid; d.mkdir(exist_ok=True)
            fn = d / (slug(label) + ".png"); im.save(fn)
            gindex.append(dict(system=sid, label=label, file=str(fn.relative_to(OUT)), font=fnt, codepoints=cps,
                               licence=lic, note=src, size=list(im.size)))
            got.append(label)
        summary[sid] = dict(n_glyphs=len(got), labels=got, missing=miss)
        e["glyph_dir"] = "glyphs/" + sid if got else None
        e["glyph_labels"] = got
        e["glyphs_missing_font"] = miss
    # url check
    urls = sorted({u for e in cat for u in e["sources"] if u.startswith("http")})
    status = {}
    if net:
        with ThreadPoolExecutor(8) as ex:
            for u, st in ex.map(check_url, urls):
                status[u] = st
    for e in cat:
        ok, bad = [], []
        for u in e["sources"]:
            if not u.startswith("http"): ok.append(u); continue
            st = status.get(u)
            (ok if (st == 200 or not net) else bad).append(u)
        e["sources"] = ok
        e["sources_unreachable_at_build"] = bad
        e["n_free_glyphs"] = len(e["glyph_labels"])
    json.dump(status, open(OUT / "url_check.json", "w"), indent=1, ensure_ascii=False)
    json.dump(gindex, open(GL / "index.json", "w"), indent=1, ensure_ascii=False)
    meta = dict(built=time.strftime("%Y-%m-%d"), n_systems=len(cat), n_glyph_files=len(gindex), n_urls=len(urls),
                n_urls_ok=sum(1 for v in status.values() if v == 200), n_urls_bad=sum(1 for v in status.values() if v != 200),
                purpose="Descriptive reference for round 27 (issue #170). No claims about the Voynich text.",
                contact_scale="very high / high / medium / low / none: plausibility that a 15th-c. Latin-Europe scribe saw the system. Not a finding.",
                glyph_policy="Glyph PNGs are renderings of Unicode characters from OFL/Apache fonts, or procedural drawings by the builder (CC0). No scans of other people's images are included. Schematic = redrawn from description.",
                dates_note="Dates are as given by cited sources; entries with `caveat` say where uncertain.")
    json.dump(dict(meta=meta, systems=cat), open(OUT / "numeral_systems.json", "w"), indent=1, ensure_ascii=False)
    print("systems", len(cat), "glyph files", len(gindex), "urls ok/bad", meta["n_urls_ok"], meta["n_urls_bad"])
    for e in cat:
        if e["sources_unreachable_at_build"]: print("  dead:", e["id"], e["sources_unreachable_at_build"])
    for sid, s in summary.items():
        if s["missing"]: print("  no font:", sid, s["missing"])

if __name__ == "__main__":
    main(net="--no-net" not in sys.argv)
