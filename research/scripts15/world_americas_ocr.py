#!/usr/bin/env python3
"""OCR corpora from public-domain SCANS of old indigenous-Americas texts, for the round-15 battery.

Companion to scripts15/world_americas.py (which builds the machine-readable corpora).  Here the
source is page images of printed editions (archive.org / Google Books scans), turned into text
with tesseract, then reduced to the indigenous-language lines only.

Pipeline per source (see SOURCES):
  fetch   polite sequential download of the scan PDF         -> data15/raw/americas_scans/<key>/scan.pdf
  ocr     pdftoppm 300 dpi, crop (header, footnote rule, margins), optional column split by the widest
          vertical whitespace valley, tesseract (spa/fra/deu/eng model, no GPU, no LLM)
                                                              -> data15/raw/americas_scans/<key>/ocr/pNNNN.txt
  build   line-level language filter (drop the European-language lines using unambiguous stop-word lists,
          a line is dropped when stop-word hits are >= 4, or >= 2 and >= 20 percent of its tokens), OCR-noise
          token filter, lowercase letters -> units (world_americas.latin_glottal), corpus JSON in the
          same format as the other round-15 corpora         -> data15/corpora/<name>.json
          and the manifest entry in data15/manifest15_americas.json plus a section appended to
          data15/AMERICAS_SOURCES.md (between americas-ocr markers; rebuilt in place on each run).
  qc      writes the prepared page image and the kept/dropped lines for pages named in the QC file
  cer     character error rate of the OCR against hand transcriptions in data15/americas_ocr_qc.json
          (lowercase letters and single spaces; approximate-substring edit distance, so the OCR page
          may hold more text than the reference sample)

A corpus is marked usable only when BOTH hold: tokens >= MIN_TOKENS_OK (20,000, same as the rest of
round 15) and the measured sample CER <= CER_MAX (5 percent, on the QC pages).

Commands
    python3 scripts15/world_americas_ocr.py fetch [key ...]
    python3 scripts15/world_americas_ocr.py ocr [key ...]
    python3 scripts15/world_americas_ocr.py build            # all sources that have OCR text
    python3 scripts15/world_americas_ocr.py qc <key> <page> [<page> ...]
    python3 scripts15/world_americas_ocr.py cer
    python3 scripts15/world_americas_ocr.py all [key ...]    # fetch + ocr + build

NOTE: world_americas.py build rewrites manifest15_americas.json and AMERICAS_SOURCES.md from its own
catalogue and so drops the entries made here.  Run this script's `build` after it.

Rules kept: generic User-Agent, 1 s between requests, a host is dropped after 2 errors of 403/429,
tesseract only (no GPU, no local LLM), at most 3 OCR workers at nice 10 (the machine is shared).
"""
import json
import pathlib
import re
import subprocess
import sys
import time
import unicodedata as ucd
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import world_americas as WA  # noqa: E402
from PIL import Image  # noqa: E402
from world.paths import DATA, RAW, USER_AGENT  # noqa: E402

SCANS = RAW / "americas_scans"
CORP = DATA / "corpora"
MANIFEST = DATA / "manifest15_americas.json"
SOURCES_DOC = DATA / "AMERICAS_SOURCES.md"
QC_FILE = DATA / "americas_ocr_qc.json"
DPI = 300
WORKERS = 3
SLEEP = 1.0
MAX_WORDS = WA.MAX_WORDS
MIN_TOKENS_OK = WA.MIN_TOKENS_OK
CER_MAX = 0.05
MARK_B, MARK_E = "<!-- americas-ocr:begin -->", "<!-- americas-ocr:end -->"

# ------------------------------------------------------------------ foreign-language stop words
# Only forms that are not ordinary words of the indigenous languages treated here.  Words that
# exist in K'iche' (la, le, ri), Quechua (ca, ña, ni, pi), Nahuatl (in, ic, ca), Yucatec (he, ti)
# are left out on purpose.
STOP = {
    "fr": set("les des du et est qui dans pour aux une ses leur leurs cette ces mais avec sont fut comme "
              "nous vous ils elle elles qu'il c'est d'un d'une l'on n'est ne pas plus aussi ainsi "
              "mot dit leur etre être était sa son sur par donc cet quand lorsque ceux celui celle "
              "entre sous tous tout toute toutes".split()),
    "es": set("de la que el los las y en con por para del se su no es un una como sus al lo mas más este "
              "esta estos estas ha han si pero sin sobre porque cuando quien quienes todos todas todo "
              "nuestro nuestra nuestros nuestras vuestro vuestra les nos fue ser son era hijo padre "
              "señor senor dios jesu iesu christo cristo".split()),
    "la": set("et est in ad non cum quod qui quae sed sunt esse per pro ab ex enim autem sicut eius "
              "mihi tibi nobis vobis super omnes domine deus".split()),
    "de": set("der die das und ist ein eine einen einem einer nicht von zu mit den dem des auf für fur sich im "
              "auch als aus bei nach wie wir sie ihr ihm ihn ihre ihren ihrem dass daß oder wenn werden wird "
              "wurde wurden sind hat haben über uber zum zur durch noch nur schon sehr diese dieser dieses "
              "diesen seine seinen seinem seiner sein sei war waren er es ich du mein dein dann doch hier dort "
              "weil denn aber alle allen auch unter vor um an bis gegen ohne ob so da nun kann können konnte "
              "soll sollte will wollte muss musste habe hatte wo was wer wem wen mir dir uns euch ihnen "
              "welche welcher welches welchen dessen deren worden gewesen sagt sagen sprach spricht "
              "scene abtheilung vers anmerkung".split()),
    "en": set("the of and is that for with by from this which are was were be it his her their thou thy thee "
              "shall will may there they we our my me who what where when if not all have has had so then here "
              "one upon into through those these them us hath doth let but or you your he she its been being "
              "would could should must can do does did also such than very more most some any each every "
              "translation line verse stanza note notes see compare literally signifies means word words "
              "text poem song songs".split()),
}

# ------------------------------------------------------------------ catalogue
SOURCES = [
    dict(key="popol_vuh_1861", name="kiche_popol_vuh_1861_ocr", ia="popolvuyhlelivr01bourgoog",
         lang="K'iche'", family="Mayan", region="Mesoamerica",
         edition="Brasseur de Bourbourg, Popol Vuh: Le livre sacre ... (Paris: Arthus Bertrand, 1861), K'iche' text "
                 "of the Ximenez manuscript, French translation on separate pages",
         year=1861, period="1861 print of the c. 1701-1703 Ximenez copy of a c. 1554-58 text",
         pages=(296, 631), lex_cover=0.6, foreign=["fr", "es"], tess="eng", psm=6, top=0.07, min_page_words=60, stop_exclude=("qui", "la", "ha", "y", "le", "se", "ne"), foot_marker=True,
         margin=(0.12, 0.0, 0.10, 0.0), keep1="uxaeio", split=False,
         ia_note="Google Books scan on archive.org, not in copyright",
         caveat="K'iche' pages alternate with French translation pages; a page is kept only if at least 60 percent of "
                "its words are in a lexicon learnt from the clearly K'iche' pages (166 of the 336 pages in range kept; the rest are the French pages). "
                "Black smears from the scan blank out the last 1-3 letters of many right-hand line ends (about 5-10 "
                "percent of words on affected pages); the hand transcriptions leave those words out, so the CER does "
                "NOT count them. French footnotes (with K'iche' quotations) leak in partly: kept words on full-page "
                "samples are 1.05 times the hand count. Brasseur's spelling (x-qui, ch'u, qu, tz) is not normalised; "
                "hyphenated words (x-qui, Ma-habi) are split at the hyphen into separate tokens; apostrophes stay "
                "with the preceding letter. The text is Brasseur's printing of Ximenez's c. 1701 copy."),
    dict(key="doctrina_1584", name="quechua_aymara_doctrina_1584_ocr", ia="doctrinachristia00cath",
         lang="Quechua and Aymara", family="Quechuan/Aymaran", region="S. America",
         edition="Doctrina christiana y catecismo para instruccion de los indios (Ciudad de los Reyes [Lima]: "
                 "Antonio Ricardo, 1584), Spanish, Quechua and Aymara",
         year=1584, period="1584 print (first book printed in South America)",
         pages=(1, 192), foreign=["es", "la"], tess="spa", psm=4, scale=0.6, top=0.0, keep1="y", split=True, photo=True, dpi=400,
         f_to_s=True, ia_note="scan of an original print on archive.org", valley_rows=(0.6, 1.0), no_corpus=True,
         outputs=[dict(name="quechua_doctrina_1584_ocr", col=0, lang="Quechua", family="Quechuan"),
                  dict(name="aymara_doctrina_1584_ocr", col=1, lang="Aymara", family="Aymaran")],
         caveat="Sampled only (3 pages, 40/70/100); the 192-page OCR run was abandoned. Photographed 1584 print "
                "(dark surround, shading, show-through), long s, ct ligatures and abbreviation marks; tesseract's "
                "Spanish model cannot read the type (CER 16-26 percent on pages 70 and 100; page 40 failed the column "
                "split with the layout setting used; best of 9 settings tried on page 40/100/150 before this). The page layout also varies (a full-width Spanish block above "
                "the Quechua|Aymara columns on some pages, a plain table on others), so the column split is "
                "unreliable for a bulk run: a first full run assigned Quechua and Aymara text to the wrong or "
                "merged columns on the pages that carry a Spanish block, and its output was discarded. "
                "No corpus was built."),
    dict(key="ollanta_1875", name="quechua_ollanta_tschudi_1875_ocr", ia="ollantaeinaltpe00tschgoog",
         lang="Quechua", family="Quechuan", region="S. America",
         edition="Tschudi, Ollanta: ein altperuanisches Drama aus der Kechuasprache (Vienna, 1875), Quechua text with "
                 "German translation",
         year=1875, period="drama of uncertain date (colonial, 18th c. manuscript tradition), printed 1875",
         pages=(74, 148), foreign=["de", "es"], tess="spa", psm=6, top=0.05, keep1="y", split=True, min_page_words=0,
         foot_marker=True, foot_re=r"^\W{0,2}v\.\s*[\dlIO]{1,4}", ia_note="Google Books scan on archive.org, not in copyright",
         outputs=[dict(name="quechua_ollanta_tschudi_1875_ocr", col=0, lang="Quechua", family="Quechuan")],
         caveat="Only the left column of each page is taken (Quechua verse; the German translation is the right "
                "column) and only pages 74-148, the numbered verses; German footnotes below each verse block are "
                "cut at the first 'v. NNN' line. Tschudi's special letters (c with a hook, k with a dot, s with a "
                "dot, etc.) are printed as diacritics that tesseract does not read, so they come out as plain c, k, s: "
                "this is a systematic loss NOT counted in the CER (the hand transcriptions are base letters). "
                "Speaker names (Ollanta, Piki Chaki) and stage directions are included as words. The verse text "
                "of the whole drama is about 5,500 tokens, below the 20,000-token size line."),
    dict(key="catecismo_mexicano_1758", name="nahuatl_catecismo_ripalda_1758_ocr", ia="catecismomexican00ripa",
         lang="Nahuatl", family="Uto-Aztecan", region="Mesoamerica",
         edition="Ripalda, Catecismo mexicano (Mexico, 1758), Nahuatl catechism",
         year=1758, period="1758 print of a 17th-c. Nahuatl catechism",
         pages=(1, 216), foreign=["es", "la"], tess="spa", psm=6, top=0.0, keep1="", split=False, photo=True, f_to_s=True,
         ia_note="scan of an original print on archive.org", no_corpus=True,
         caveat="Sampled only (3 pages, 40/100/160): photographed 1758 pages with the right-hand ends of lines "
                "clipped and long s; tesseract's CER on the hand-checked lines is about 30 percent, so the other 212 "
                "pages were NOT OCR'd and no corpus was built."),
    dict(key="nahuatl_poetry_1887", name="nahuatl_cantares_brinton_1887_ocr", ia="ancientnahuatlpo00brinrich",
         lang="Nahuatl", family="Uto-Aztecan", region="Mesoamerica",
         edition="Brinton, Ancient Nahuatl Poetry (Philadelphia, 1887), Nahuatl text of 27 Cantares mexicanos poems "
                 "with English notes",
         year=1887, period="poems of the 16th-c. Cantares Mexicanos, printed 1887",
         pages=(59, 133), foreign=["en", "es"], tess="eng", psm=6, top=0.07, keep1="", split=False, min_page_words=60,
         stop_exclude=("no", "la", "se", "ha", "y"),
         ia_note="scan on archive.org, not in copyright",
         caveat="Only the Nahuatl text pages (even pages 60-132, one poem per page group; the English translation is "
                "on the facing odd pages, dropped by a 60-word page rule and an English stop-word line filter). "
                "Printed diacritics (macrons, accents on a, o) are dropped by tesseract's English model (used because "
                "the type is a modern English-style face); the hand transcriptions include them, so the CER counts "
                "that loss. The total is the whole Nahuatl text of the book, below the 20,000-token line."),
    dict(key="tercero_1585", name="quechua_aymara_tercero_cathecismo_1585_ocr", ia="tercerocathecism00cath",
         lang="Quechua and Aymara", family="Quechuan/Aymaran", region="S. America",
         edition="Tercero cathecismo y exposicion de la doctrina christiana, por sermones (Ciudad de los Reyes [Lima]: "
                 "Antonio Ricardo, 1585), Spanish, Quechua and Aymara sermons",
         year=1585, period="1585 print (Third Lima Council catechism)",
         pages=(1, 454), foreign=["es", "la"], tess="spa", psm=4, scale=0.6, top=0.0, keep1="y", split=True, photo=True, dpi=400,
         f_to_s=True, ia_note="scan of an original print on archive.org", valley_rows=(0.45, 1.0), no_corpus=True,
         caveat="Sampled only (3 pages, 60/130/250): photographed 1585 sermons, thin paper with show-through, long s, "
                "ct ligature and abbreviation marks; CER on the Quechua column about 29 percent with the best "
                "settings found, so the remaining 450 pages were NOT OCR'd and no corpus was built. The book "
                "(Quechua and Aymara sermons, about 220 parallel pages) is the largest early Quechua and Aymara text "
                "in the set and would need a trained model, not the stock tesseract one.",
         outputs=[dict(name="quechua_tercero_1585_ocr", col=0, lang="Quechua", family="Quechuan"),
                  dict(name="aymara_tercero_1585_ocr", col=1, lang="Aymara", family="Aymaran")]),
]
BY_KEY = {s["key"]: s for s in SOURCES}

# Targets looked at and not turned into corpora, written into AMERICAS_SOURCES.md by write_doc().
NOT_DONE = [
    ("Huarochiri Manuscript (c. 1608, BNE Ms. 3169)", "Not attempted. It is a handwritten secretary-hand "
     "manuscript, which tesseract's print models cannot read, and no edition printed before 1925 exists (the first "
     "printed editions, Trimborn 1939 and Arguedas 1966, are in copyright)."),
    ("Book of Chilam Balam of Chumayel, Gordon 1913 (archive.org bookofchilambala00hoil)", "Fetched and rejected "
     "after looking at the scan: scan pages 40, 100 and 160 are blank images (a 159-byte ink mask), and the English "
     "introduction on page 12 is the only printed type found; the edition's Maya text is a manuscript facsimile, "
     "not printed type. No OCR was run and the scan was deleted."),
    ("Molina 1571 Vocabulario, Sahagun excerpts", "Not done. The Molina dictionary mixes Spanish headwords with "
     "Nahuatl glosses line by line (a different filtering problem), and no Sahagun Nahuatl edition printed before "
     "1925 was located in time."),
    ("Yucatec pre-1925 print candidates found but not processed", "archive.org: mayachronicles00bringoog (Brinton, "
     "The Maya Chronicles, 1882), declaracindelad00beltgoog (Declaracion de la doctrina cristiana en el idioma "
     "yucateco, 1860, 21 pages), doctrinanecesari00unse (Doctrina necesaria para confesarse, 1883), "
     "cartillaenlengua00bere (Cartilla en lengua maya, 1871). Other Nahuatl prints found: "
     "rigvedaamericanus00brin_0 (Brinton 1890), espeiodivinoenle00mija (1607), doctrinachristia00juan_0 (1575, "
     "Spanish and Nahuatl)."),
]


# ------------------------------------------------------------------ fetch
class Net:
    def __init__(self):
        self.bad = 0

    def get(self, url, dest):
        if dest.exists() and dest.stat().st_size > 10000:
            return True
        if self.bad >= 2:
            print(f"  host dropped after repeated 403/429: {url}")
            return False
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
        except urllib.error.HTTPError as e:
            print(f"  HTTP {e.code} {url}")
            if e.code in (403, 429):
                self.bad += 1
            return False
        except OSError as e:
            print(f"  error {e} {url}")
            return False
        time.sleep(SLEEP)
        return True


def src_dir(s):
    d = SCANS / s["key"]
    (d / "ocr").mkdir(parents=True, exist_ok=True)
    return d


def pdf_url(s):
    return f"https://archive.org/download/{s['ia']}/{s.get('pdf', s['ia'] + '.pdf')}"


def fetch(keys=None):
    net = Net()
    for s in SOURCES:
        if keys and s["key"] not in keys:
            continue
        d = src_dir(s)
        ok = net.get(pdf_url(s), d / "scan.pdf")
        print(f"{s['key']:28s} {'ok' if ok else 'FAILED'} {(d / 'scan.pdf').stat().st_size if ok else 0} bytes", flush=True)


# ------------------------------------------------------------------ page preparation
def render(pdf, page, out_prefix, dpi=DPI):
    subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-f", str(page), "-l", str(page), "-png", str(pdf),
                    str(out_prefix)], check=True, capture_output=True)
    found = sorted(out_prefix.parent.glob(f"{out_prefix.name}-*{page}.png"))
    return found[-1]


def flatten_photo(im):
    """Photographed page with a dark surround (Google/IA camera scans): crop to the bright page, divide by a
    heavy blur to remove shading and shadows, so tesseract sees dark ink on an even white ground."""
    from PIL import Image, ImageFilter
    import numpy as np
    small = im.resize((im.size[0] // 8, im.size[1] // 8))
    a = np.array(small).astype(float)
    bright = a > 0.55 * np.percentile(a, 90)
    rows, cols = bright.mean(axis=1) > 0.35, bright.mean(axis=0) > 0.35
    if rows.any() and cols.any():
        y0, y1 = np.where(rows)[0][[0, -1]]
        x0, x1 = np.where(cols)[0][[0, -1]]
        pad = 3
        im = im.crop((max((x0 + pad) * 8, 0), max((y0 + pad) * 8, 0), (x1 - pad) * 8, (y1 - pad) * 8))
    arr = np.array(im).astype(float)
    bg = np.array(im.filter(ImageFilter.GaussianBlur(35))).astype(float)
    out = np.clip(arr / np.maximum(bg, 1) * 235, 0, 255).astype("uint8")
    dark = out < 110
    h, w = dark.shape
    x0, x1, y0, y1 = 0, w, 0, h
    while x0 < w * 0.25 and dark[:, x0].mean() > 0.30:      # binding / page edge as a black bar
        x0 += 1
    while x1 > w * 0.75 and dark[:, x1 - 1].mean() > 0.30:
        x1 -= 1
    while y0 < h * 0.15 and dark[y0, :].mean() > 0.30:
        y0 += 1
    while y1 > h * 0.85 and dark[y1 - 1, :].mean() > 0.30:
        y1 -= 1
    m = int(0.012 * w)
    return Image.fromarray(out).crop((x0 + m, y0 + m, x1 - m, y1 - m))


def prep(img_path, s):
    """Crop header and margins; optionally split into columns.  Returns a list of PIL images."""
    from PIL import Image
    import numpy as np
    im = Image.open(img_path).convert("L")
    if s.get("photo"):
        im = flatten_photo(im)
    w, h = im.size
    l, t, r, b = s.get("margin", (0.0, 0.0, 0.0, 0.0))
    im = im.crop((int(w * l), int(h * (s.get("top", 0.0) + t)), int(w * (1 - r)), int(h * (1 - b))))
    if s.get("split"):
        arr = np.array(im) < 140
        vr = s.get("valley_rows")
        if vr:
            arr = arr[int(arr.shape[0] * vr[0]):int(arr.shape[0] * vr[1])]
        w2 = arr.shape[1]
        prof = arr.sum(axis=0).astype(float)
        k = max(5, w2 // 100)
        sm = np.convolve(prof, np.ones(k) / k, mode="same")
        lo, hi = int(w2 * 0.30), int(w2 * 0.70)
        seg = sm[lo:hi]
        thr = max(seg.max() * 0.04, 0.45 * float(np.percentile(sm[int(w2 * 0.1):int(w2 * 0.9)], 75)))
        best = None
        run0 = None
        for i, v in enumerate(list(seg < thr) + [False]):
            if v and run0 is None:
                run0 = i
            if not v and run0 is not None:
                if best is None or i - run0 > best[1] - best[0]:
                    best = (run0, i)
                run0 = None
        if best and best[1] - best[0] >= w2 * 0.015:
            mid = lo + (best[0] + best[1]) // 2
            return [im.crop((0, 0, mid, im.size[1])), im.crop((mid, 0, w2, im.size[1]))]
    return [im]


def tess(im, lang, psm, tmpdir):
    p = tmpdir / f"ocr_{time.time_ns()}.png"
    im.save(p)
    try:
        r = subprocess.run(["nice", "-n", "10", "tesseract", str(p), "-", "-l", lang, "--psm", str(psm)],
                           capture_output=True, text=True, timeout=600)
    finally:
        p.unlink(missing_ok=True)
    return r.stdout


def ocr_page(s, page, force=False):
    d = src_dir(s)
    out = d / "ocr" / f"p{page:04d}.txt"
    if out.exists() and not force:
        return
    tmp = d / "tmp"
    tmp.mkdir(exist_ok=True)
    pfx = tmp / f"r{page:04d}"
    png = render(d / "scan.pdf", page, pfx, s.get("dpi", DPI))
    try:
        cols = prep(png, s)
        if s.get("scale"):
            cols = [c.resize((int(c.size[0] * s["scale"]), int(c.size[1] * s["scale"])), Image.LANCZOS) for c in cols]
        txt = "\n=====COL=====\n".join(tess(c, s.get("tess", "spa"), s.get("psm", 6), tmp) for c in cols)
    finally:
        png.unlink(missing_ok=True)
    out.write_text(txt, encoding="utf-8")


def ocr(keys=None, force=False):
    for s in SOURCES:
        if keys and s["key"] not in keys:
            continue
        d = src_dir(s)
        if not (d / "scan.pdf").exists():
            print(f"{s['key']}: no scan.pdf, run fetch")
            continue
        a, b = s["pages"]
        if s.get("no_corpus"):          # sampled sources: only the hand-checked QC pages are OCR'd
            qcp = json.loads(QC_FILE.read_text(encoding="utf-8")).get(s["key"], []) if QC_FILE.exists() else []
            a, b = 0, -1
            todo = sorted({x["page"] for x in qcp if force or not (d / "ocr" / f"p{x['page']:04d}.txt").exists()})
            print(f"{s['key']}: sampled source, OCR {len(todo)} QC pages")
            with ThreadPoolExecutor(WORKERS) as ex:
                list(ex.map(lambda p: ocr_page(s, p, force), todo))
            continue
        todo = [p for p in range(a, b + 1) if (s.get("parity") is None or p % 2 == s["parity"])
                and (force or not (d / "ocr" / f"p{p:04d}.txt").exists())]
        print(f"{s['key']}: OCR {len(todo)} pages ({a}-{b})", flush=True)
        t0 = time.time()
        with ThreadPoolExecutor(WORKERS) as ex:
            for i, _ in enumerate(ex.map(lambda p: ocr_page(s, p, force), todo)):
                if (i + 1) % 25 == 0:
                    print(f"  {i + 1}/{len(todo)} {time.time() - t0:.0f}s", flush=True)


# ------------------------------------------------------------------ language filter and cleaning
class Stops:
    """Stop-word set for the European language(s) of a source; French/Spanish elisions (l' d' qu') count too."""

    def __init__(self, langs, exclude=()):
        self.words = set().union(*(STOP[l] for l in langs)) - set(exclude)
        self.elide = "fr" in langs


def make_stops(langs, exclude=()):
    return Stops(langs, exclude)


def line_foreign(line, stops):
    toks = [t.lower() for t in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", line, re.U)]
    if not toks:
        return False
    hits = sum(1 for t in toks if t in stops.words or (stops.elide and re.match(r"(l|d|qu|n|s|j)['’]\w", t)))
    return hits >= 4 or (hits >= 2 and hits / len(toks) >= 0.2)


def clean_words(line, keep1="", count_rejects=False):
    """Words of one line: letters only, hyphen splits, OCR garbage dropped (smear, capital inside a word,
    digits, symbols, triple letters, stray single letters).  With count_rejects also the number rejected."""
    out, rej = [], 0
    for raw in re.split(r"[\s\-‐–—]+", line):
        raw = raw.strip(".,;:!?()[]{}«»\"“”‘’*·|_=<>/\\~^`")
        if not raw:
            continue
        w = raw.lower()
        letters = re.sub(r"['’ʼ]", "", w)
        if (re.search(r"\d", raw) or re.search(r"[a-zà-ÿ][A-ZÀ-Ý]", raw)
                or re.search(r"[^\w'’ʼ]", raw, re.U) or re.search(r"(.)\1\1", w)
                or (len(letters) == 1 and letters not in keep1) or not letters):
            rej += 1
            continue
        out.append(w)
    return (out, rej) if count_rejects else out


def line_words(line, stops, keep1="", f_to_s=False):
    """Cleaned words of an OCR line, or None when the whole line is dropped: it is European-language text
    (stop-word test) or garbled (at least 4 tokens and more than 40 percent rejected, typically footnote
    columns run together or a smeared margin)."""
    if f_to_s:       # long s printed as f-like glyph; neither Quechua nor Aymara has an f
        line = line.replace("ſ", "s").replace("f", "s").replace("F", "S")
    if line_foreign(line, stops):
        return None
    ws, rej = clean_words(line, keep1, True)
    if ws and len(ws) + rej >= 4 and rej / (len(ws) + rej) > 0.4:
        return None
    return ws


FOOT = re.compile(r"^\W{0,2}[\(\[]\s*[\dlI]{1,2}\s*[\)\]]")


def classify_page(s, text, stops):
    """[(line, words_or_None, column)] for one OCR page.  words is None for dropped lines: European text,
    garbled lines, footnotes (from the first '(1)'-type line of a column to its end, when s['foot_marker']),
    and every line of a page with fewer than s['min_page_words'] kept words (a page of the translation)."""
    out, col, in_foot = [], 0, False
    for ln in text.splitlines():
        ln = ln.strip()
        if ln == "=====COL=====":
            col, in_foot = col + 1, False
            continue
        if not ln:
            continue
        if s.get("foot_marker") and re.match(s.get("foot_re") or FOOT, ln):
            in_foot = True
        ws = None if in_foot else line_words(ln, stops, s.get("keep1", ""), s.get("f_to_s", False))
        out.append((ln, ws, col))
    if sum(len(w) for _, w, _ in out if w) < s.get("min_page_words", 0):
        out = [(ln, None, c) for ln, _, c in out]
    return out


def source_lines(s):
    """(page, kept_word_lists_with_column, dropped_lines) for each OCR'd page of a source in its page range.
    With s['lex_cover'] a second, page-level test runs: a lexicon is learnt from the pages that are clearly in
    the target language (at least 150 kept words; words seen 3 times or more) and a page is kept only if at
    least that fraction of its kept words are in the lexicon (translation pages that slipped through the
    line filter score 0.3-0.5, target-language pages 0.63-0.9)."""
    d = SCANS / s["key"] / "ocr"
    stops = make_stops(s["foreign"], s.get("stop_exclude", ()))
    pages = []
    for f in sorted(d.glob("p*.txt")):
        pg = int(f.stem[1:])
        if not (s["pages"][0] <= pg <= s["pages"][1]) or (s.get("parity") is not None and pg % 2 != s["parity"]):
            continue
        rows = classify_page(s, f.read_text(encoding="utf-8"), stops)
        pages.append((pg, [(w, c) for _, w, c in rows if w], [ln for ln, w, _ in rows if w is None]))
    cover = s.get("lex_cover")
    if cover:
        seed = {}
        for _, kept, _ in pages:
            ws = [w for k, _ in kept for w in k]
            if len(ws) >= 150:
                for w in ws:
                    seed[w] = seed.get(w, 0) + 1
        lex = {w for w, n in seed.items() if n >= 3}
        out = []
        for pg, kept, dropped in pages:
            ws = [w for k, _ in kept for w in k]
            if ws and sum(w in lex for w in ws) / len(ws) < cover:
                dropped, kept = dropped + [" ".join(k) for k, _ in kept], []
            out.append((pg, kept, dropped))
        pages = out
    yield from pages


# ------------------------------------------------------------------ CER
def norm_cmp(t):
    t = ucd.normalize("NFC", t.lower())
    t = re.sub(r"[^\w' ]|_|\d", " ", t.replace("’", "'"))
    return re.sub(r"\s+", " ", t).strip()


def approx_substring_dist(ref, text):
    """Smallest edit distance between ref and any substring of text."""
    prev = [0] * (len(text) + 1)
    for i, rc in enumerate(ref, 1):
        cur = [i] + [0] * len(text)
        for j, tc in enumerate(text, 1):
            cur[j] = min(prev[j - 1] + (rc != tc), prev[j] + 1, cur[j - 1] + 1)
        prev = cur
    return min(prev)


def cer():
    """CER per source (and per column for two-language sources: key 'source#col')."""
    if not QC_FILE.exists():
        print("no QC file")
        return {}
    qc = json.loads(QC_FILE.read_text(encoding="utf-8"))
    groups = {}
    for key, samples in qc.items():
        if key not in BY_KEY:
            continue
        s = BY_KEY[key]
        stops = make_stops(s["foreign"], s.get("stop_exclude", ()))
        for smp in samples:
            f = SCANS / key / "ocr" / f"p{smp['page']:04d}.txt"
            if not f.exists():
                continue
            crows = classify_page(s, f.read_text(encoding="utf-8"), stops)
            col = smp.get("column")
            kept = [" ".join(w) for _, w, c in crows if w and (col is None or c == col)]
            ocr_txt = norm_cmp(" ".join(kept))
            ref = norm_cmp(smp["reference"])
            d = approx_substring_dist(ref, ocr_txt)
            groups.setdefault(key if col is None else f"{key}#{col}", []).append(
                {"page": smp["page"], "ref_chars": len(ref), "edits": d, "cer": round(d / len(ref), 4),
                 "kept_words": len(ocr_txt.split()), "ref_words": len(ref.split()),
                 "full_page": bool(smp.get("full_page"))})
    res = {}
    for g, rows in groups.items():
        tot, errs = sum(r["ref_chars"] for r in rows), sum(r["edits"] for r in rows)
        fp = [r for r in rows if r["full_page"]]       # only pages transcribed whole say anything about leakage
        kw, rw = sum(r["kept_words"] for r in fp), sum(r["ref_words"] for r in fp)
        res[g] = {"pages": rows, "cer": round(errs / tot, 4) if tot else None, "ref_chars": tot,
                  "kept_over_ref_words": round(kw / rw, 3) if rw else None}
        print(f"{g}: CER {res[g]['cer']} over {tot} reference chars, kept/ref words on full-page samples "
              f"{res[g]['kept_over_ref_words']}; " + ", ".join(f"p{r['page']}={r['cer']:.3f}" for r in rows))
    return res


# ------------------------------------------------------------------ build
def outputs(s):
    return s.get("outputs") or [dict(name=s["name"], col=None, lang=s["lang"], family=s["family"])]


def build_one(s, col):
    words = []
    dropped_lines = pages = 0
    for page, kept, dropped in source_lines(s):
        pages += 1
        dropped_lines += len(dropped)
        for ws, c in kept:
            if col is not None and c != col:
                continue
            for w in ws:
                u = WA.latin_glottal(w)
                if u:
                    words.append(u)
    return words[:MAX_WORDS], pages, dropped_lines


def build():
    CORP.mkdir(parents=True, exist_ok=True)
    cers = cer()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    rows, tried = [], []
    for s in SOURCES:
        od = SCANS / s["key"] / "ocr"
        if not od.exists() or not list(od.glob("p*.txt")):
            continue
        if s.get("no_corpus"):
            for o in outputs(s):            # a corpus built by an earlier, larger run of this source is withdrawn
                manifest.pop(o["name"], None)
                (CORP / f"{o['name']}.json").unlink(missing_ok=True)
            g = [(k, v) for k, v in cers.items() if k.split("#")[0] == s["key"]]
            desc = "; ".join(f"{k}: {v['cer']} (" + ", ".join(f"p{r['page']} {r['cer']}" for r in v["pages"]) + ")"
                             for k, v in g) or None
            tried.append((s, len(list(od.glob("p*.txt"))), desc))
            print(f"{s['key']:40s} sample only, {tried[-1][1]} pages, CER {desc}: no corpus")
            continue
        for o in outputs(s):
            words, pages, dl = build_one(s, o["col"])
            if not words:
                continue
            with open(CORP / f"{o['name']}.json", "w", encoding="utf-8") as f:
                json.dump(words, f, ensure_ascii=False)
            n = len(words)
            units = sorted({x for w in words for x in w})
            g = s["key"] if o["col"] is None else f"{s['key']}#{o['col']}"
            c = (cers.get(g) or {}).get("cer")
            size_ok, cer_ok = n >= MIN_TOKENS_OK, c is not None and c <= CER_MAX
            manifest[o["name"]] = {
                "tokens_available": n, "capped_at": MAX_WORDS, "types": len({tuple(w) for w in words}),
                "n_units": len(units), "mean_len": round(sum(map(len, words)) / n, 3), "dropped_nonword_tokens": 0,
                "scheme": "latin_glottal", "text": f"{o['lang']}: {s['edition']}",
                "part": f"OCR of scan pages {s['pages'][0]}-{s['pages'][1]} ({pages} pages), "
                        f"{o['lang']} text only" + (f" (column {o['col']})" if o["col"] is not None else ""),
                "period": "americas", "period_note": s["period"], "attested": s["period"], "traveller": False,
                "family": o["family"], "region": s["region"], "variant_of": None, "source": f"archive.org/{s['ia']}",
                "source_url": f"https://archive.org/details/{s['ia']}",
                "licence": f"public domain (edition printed {s['year']}; {s['ia_note']})",
                "licence_year": str(s["year"]), "oldest_attested": True, "ocr": True, "ocr_cer": c,
                "ocr_cer_threshold": CER_MAX, "ocr_pages": pages, "ocr_dropped_european_lines": dl,
                "ocr_size_ok": size_ok, "ocr_cer_ok": cer_ok, "usable": bool(size_ok and cer_ok),
                "ocr_grade": "none" if c is None else ("good" if c <= CER_MAX else "borderline" if c <= 0.08 else "poor"),
                "sample": " ".join("".join(w) for w in words[200:212]),
            }
            rows.append((s, o, manifest[o["name"]], pages, dl))
            print(f"{o['name']:40s} {n:6d} tok {manifest[o['name']]['types']:6d} typ  CER {c}  "
                  f"size_ok={size_ok} cer_ok={cer_ok} usable={size_ok and cer_ok}", flush=True)
    MANIFEST.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    write_doc(rows, tried)


def write_doc(rows, tried=()):
    sec = [MARK_B, "", "## Scanned old editions, OCR (scripts15/world_americas_ocr.py)", "",
           "Page images of public-domain printed editions (all printed before 1925), OCR'd with tesseract only "
           "(300 dpi, Spanish model unless stated), the European-language parallel text removed line by line "
           "with stop-word lists, OCR garbage tokens dropped. Raw scans in `data15/raw/americas_scans/` (gitignored). "
           f"`usable` here means at least {MIN_TOKENS_OK} tokens AND a measured sample character error rate "
           f"(CER) of at most {int(CER_MAX * 100)} percent on hand-transcribed pages "
           "(`data15/americas_ocr_qc.json`). CER is on lowercase letters and spaces, the form the corpus uses.", ""]
    for s, o, m, pages, dl in rows:
        sec += [f"### {o['name']}", "",
                f"- **Text / edition:** {s['edition']} ({s['year']})",
                f"- **Source URL:** {m['source_url']}  (PDF `{s['ia']}.pdf`)",
                f"- **Licence status:** {m['licence']}",
                f"- **Pages OCR'd:** {pages} (scan pages {s['pages'][0]}-{s['pages'][1]}); {dl} European-language lines dropped",
                f"- **Language kept:** {o['lang']}" + (f" (column {o['col']} of the parallel page)" if o["col"] is not None else ""),
                f"- **Tokens:** {m['tokens_available']} ({m['types']} types); sample CER {m['ocr_cer']}; "
                f"size >= {MIN_TOKENS_OK}: {m['ocr_size_ok']}; CER <= {int(CER_MAX * 100)} percent: {m['ocr_cer_ok']}; "
                f"grade {m['ocr_grade']}; **usable: {m['usable']}**"]
        if s.get("caveat"):
            sec.append(f"- **Caveats:** {s['caveat']}")
        sec.append("")
    for s, n, c in tried:
        sec += [f"### {s['name']} (sampled, no corpus built)", "",
                f"- **Text / edition:** {s['edition']} ({s['year']})",
                f"- **Source URL:** https://archive.org/details/{s['ia']}  (PDF `{s['ia']}.pdf`)",
                f"- **Licence status:** public domain (edition printed {s['year']}; {s['ia_note']})",
                f"- **Pages OCR'd:** {n} sample pages only; sample CER {c} (limit {int(CER_MAX * 100)} percent; page values "
                f"in brackets): **not usable**",
                f"- **Caveats:** {s.get('caveat', '')}", ""]
    sec += ["### Looked at, not built", ""] + [f"- **{a}:** {b}" for a, b in NOT_DONE] + [""]
    sec.append(MARK_E)
    block = "\n".join(sec) + "\n"
    doc = SOURCES_DOC.read_text(encoding="utf-8") if SOURCES_DOC.exists() else ""
    if MARK_B in doc and MARK_E in doc:
        a, b = doc.index(MARK_B), doc.index(MARK_E) + len(MARK_E)
        doc = doc[:a] + block.rstrip("\n") + doc[b:]
    else:
        doc = doc.rstrip("\n") + "\n\n" + block
    SOURCES_DOC.write_text(doc, encoding="utf-8")


# ------------------------------------------------------------------ qc helper
def qc(key, pages):
    s = BY_KEY[key]
    d = src_dir(s)
    stops = make_stops(s["foreign"], s.get("stop_exclude", ()))
    out = d / "qc"
    out.mkdir(exist_ok=True)
    for p in pages:
        png = render(d / "scan.pdf", p, out / f"raw{p:04d}", s.get("dpi", DPI))
        cols = prep(png, s)
        for i, c in enumerate(cols):
            c.save(out / f"prep{p:04d}_{i}.png")
        pathlib.Path(png).rename(out / f"raw{p:04d}.png")
        f = d / "ocr" / f"p{p:04d}.txt"
        print(f"--- page {p}: prepared image(s) in {out}")
        if f.exists():
            for ln, ws, c in classify_page(s, f.read_text(encoding="utf-8"), stops):
                print(("DROP " if ws is None else f"KEEP{c} ") + ln)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    keys = argv[2:] or None
    if cmd == "qc":
        qc(argv[2], [int(x) for x in argv[3:]])
    elif cmd == "ocrpages":          # ocrpages <key> <page> [<page> ...]: just these pages (QC samples)
        with ThreadPoolExecutor(WORKERS) as ex:
            list(ex.map(lambda p: ocr_page(BY_KEY[argv[2]], int(p)), argv[3:]))
    elif cmd == "fetch":
        fetch(keys)
    elif cmd == "ocr":
        ocr(keys)
    elif cmd == "build":
        build()
    elif cmd == "cer":
        cer()
    elif cmd == "all":
        fetch(keys)
        ocr(keys)
        build()
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
