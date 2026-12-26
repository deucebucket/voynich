#!/usr/bin/env python3
"""Round 164 shared code (prereg scripts164/PREREG164_PROPOSAL_W_GENRE_SIGNATURE_BATTERY.md).

Corpus builders for the pre-1450 genre texts fetched by 1640_fetch_genre_corpora.py, plus the generic-prose and
Voynich entry views.  Every builder returns a document {"id", "genre", "lang", "entries": [[word, ...], ...]} where a
word is a list of units (letters for text, EVA glyphs for Voynich) and an entry is the natural unit of the genre
(one recipe, one paragraph, one chapter; rule stated per builder).  Titles / rubrics / headings are removed from every
text so that an entry is body text only.  Editorial footnotes, line numbers and running heads are removed.
Built corpora are cached as data164/corpora/<name>.json.gz (git-ignored; rebuilt on demand).

No meanings are assigned anywhere: words are symbols that are counted.
"""
import gzip
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data164" / "raw"
CORP = ROOT / "data164" / "corpora"
CORP.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "scripts163"))
sys.path.insert(0, str(ROOT / "scripts10"))
import common163 as C163  # noqa: E402  (fold_letters / words_of reused)

GENRES = {
    "INSTRUCTION": ["FORME_OF_CURY", "MASTER_OF_GAME", "CENNINI"],
    "TRAVEL": ["MANDEVILLE", "MILIONE"],
    "WOMENS_MED": ["HILDEGARD_CC"],
    "GENERIC": ["latin_bede", "latin_caesar"],
}
TEXT_GENRE = {t: g for g, ts in GENRES.items() for t in ts}


def words(s, latin=False):
    return C163.words_of(s, latin_fold=latin)


def paragraphs(lines):
    out, cur = [], []
    for l in lines:
        if l.strip():
            cur.append(l.rstrip())
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _pg_body(path):
    t = path.read_text(encoding="utf-8", errors="replace").splitlines()
    a = next(i for i, l in enumerate(t) if l.startswith("*** START"))
    b = next(i for i, l in enumerate(t) if l.startswith("*** END"))
    return t[a + 1:b]


def _clean_inline(s):
    s = re.sub(r"\[\d+\]", " ", s)          # footnote references
    s = s.replace("_", " ")
    return s


# ------------------------------------------------------------------ Forme of Cury (PG 8102)
FOC_HEAD = re.compile(r"^([IVXLC]+\.\s+)?[A-Z][A-Z0-9 .,'&;:\-\[\]()ÞþÆæ]*$")


def build_foc():
    """Recipes of the Forme of Cury roll and of the 1381 'Ancient Cookery' (Pegge 1780).  Recipe section = from the
    first heading 'FOR TO MAKE GRONDEN BENES' to 'INDEX AND GLOSSARY'.  A heading line (all capitals, recipe number)
    opens an entry and is dropped; the entry is the following body paragraph(s); footnote paragraphs ('[n] ...') and
    in-text '[n]' references are dropped.  Thorn/yogh kept as letters only after folding (th/gh not restored)."""
    t = _pg_body(RAW / "foc_pg8102.txt")
    a = next(i for i, l in enumerate(t) if l.startswith("FOR TO MAKE GRONDEN BENES"))
    b = next(i for i, l in enumerate(t) if l.startswith("INDEX AND GLOSSARY"))
    entries, cur = [], []
    for p in paragraphs(t[a:b]):
        first = p[0].strip()
        if re.match(r"^\[\d+\]", first) or first.startswith("_Hic incipiunt") or first == "[1].":
            continue
        if len(p) == 1 and FOC_HEAD.match(first) and len(first) < 90 and first.upper() == first:
            if cur:
                entries.append(cur)
            cur = []
            continue
        if first.startswith("ANCIENT COOKERY"):
            continue
        w = words(_clean_inline(" ".join(x.strip() for x in p)).replace("þ", "th").replace("Þ", "th")
                  .replace("ȝ", "gh"))
        cur += w
    if cur:
        entries.append(cur)
    return {"id": "FORME_OF_CURY", "genre": "INSTRUCTION", "lang": "Middle English", "entries": [e for e in entries if e]}


# ------------------------------------------------------------------ Master of Game (PG 43452)
def build_mog():
    """Chapters I-XXXVI of the Master of Game (Baillie-Grohman 1909, modernised spelling), from 'CHAPTER I' to
    'APPENDIX'.  Entry = paragraph.  Dropped: 'CHAPTER n' and all-capital title lines, footnote paragraphs
    ('[n] ...'), '[Illustration ...]' blocks, in-text '[n]' references and editorial glosses in parentheses."""
    t = _pg_body(RAW / "mog_pg43452.txt")
    a = next(i for i, l in enumerate(t) if l.strip() == "CHAPTER I")
    b = next(i for i, l in enumerate(t) if l.strip() == "APPENDIX")
    entries = []
    for p in paragraphs(t[a:b]):
        s = " ".join(x.strip() for x in p)
        if re.match(r"^\[(\d+|Illustration|Footnote)", s) or s.startswith("CHAPTER") or s == "FINIS":
            continue
        if s.upper() == s:
            continue
        s = re.sub(r"\[Illustration[^\]]*\]", " ", s)
        s = re.sub(r"\([^()]*\)", " ", _clean_inline(s))
        w = words(s)
        if w:
            entries.append(w)
    return {"id": "MASTER_OF_GAME", "genre": "INSTRUCTION", "lang": "English (modernised ME)", "entries": entries}


# ------------------------------------------------------------------ Mandeville (PG 782)
def build_mandeville():
    """Cotton version, modern spelling (Macmillan 1900).  From 'CHAPTER I' to the end of the PG body.  Entry =
    paragraph.  Dropped: 'CHAPTER n' lines and the italic chapter-title line that follows it, all-capital lines.
    Editorial square brackets (supplied words) are kept as text, brackets removed."""
    t = _pg_body(RAW / "mandeville_pg782.txt")
    a = next(i for i, l in enumerate(t) if l.strip() == "CHAPTER I")
    entries = []
    for p in paragraphs(t[a:]):
        s = " ".join(x.strip() for x in p)
        if s.startswith("CHAPTER") or s.upper() == s:
            continue
        if s.startswith("_") and s.endswith("_") and len(s) < 300:
            continue                     # chapter title line
        w = words(s.replace("[", " ").replace("]", " ").replace("_", " "))
        if w:
            entries.append(w)
    return {"id": "MANDEVILLE", "genre": "TRAVEL", "lang": "English (modernised ME)", "entries": entries}


# ------------------------------------------------------------------ Hildegard, Causae et curae (Kaiser 1903, IA OCR)
HILD_HEAD = re.compile(r"(CAUSAE ET CU[RE]AE|HILDEGARDIS)")


def build_hildegard():
    """Text from 'BEATAE HILDEGARDIS CAUSAE ET CUEAE.' to the first 'INDEX RERUM'.  Running heads (lines containing
    CAUSAE ET CURAE / HILDEGARDIS), lone page/book numerals and the edition's marginal line numbers (1-2 digit
    numbers at line start or end) are removed; line-end hyphens are joined.  Paragraphs split by a page break (the
    previous paragraph does not end in . ? ! :) are joined.  Entry = paragraph.  A leading rubric 'De ... .' or
    'De ... ,' (at most 90 characters; OCR variants 'Do', '2>e' and up to one leading OCR fragment allowed) is removed from the entry (titles are dropped in every text).  Latin folding j->i, v->u."""
    t = (RAW / "hildegard_kaiser1903_djvu.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    a = next(i for i, l in enumerate(t) if l.startswith("BEATAE HILDEGARDIS"))
    b = next(i for i, l in enumerate(t) if l.startswith("INDEX RERUM"))
    lines = []
    for l in t[a + 1:b]:
        s = l.strip()
        if HILD_HEAD.search(s) or re.fullmatch(r"[\dIVXLHU .,'’]{0,8}", s) and s:
            continue
        s = re.sub(r"\s+\d{1,2}\s*$", "", s)
        s = re.sub(r"^\d{1,2}\s+", "", s)
        lines.append(s)
    paras = [" ".join(p) for p in paragraphs(lines)]
    joined = []
    for p in paras:
        if joined and not re.search(r"[.?!:]\s*$", joined[-1]):
            joined[-1] = joined[-1] + " " + p
        else:
            joined.append(p)
    entries = []
    for p in joined:
        p = re.sub(r"(\w)-\s+(\w)", r"\1\2", p)
        p = re.sub(r"^\s*(\S{1,4}\s+)?[DdS2][eo]\s+[^.,;]{1,90}?[.,;]\s", " ", p)
        w = words(p, latin=True)
        if len(w) >= 3:
            entries.append(w)
    return {"id": "HILDEGARD_CC", "genre": "WOMENS_MED", "lang": "Latin", "entries": entries}


# ------------------------------------------------------------------ Wikisource texts (Addendum A form)
KEEP_TPL = {"pt": 1, "sc": 1, "ec": 1, "ac": 1, "smaller": 1, "larger": 1, "maiuscoletto": 1, "wl": 1}


def _strip_wikitext(t):
    """Wikitext -> plain text.  Innermost templates first: {{Pt|a|b}} (page-break hyphenation) -> a, {{Sc|x}} and
    similar inline styling -> x; every other template (headings {{Centrato|..}}, running heads, notes) is removed, so
    chapter titles / rubrics disappear with their template.  <ref> notes, <noinclude> blocks, links, HTML tags and
    bold/italic quotes are removed (link text kept)."""
    t = re.sub(r"<noinclude>.*?</noinclude>", " ", t, flags=re.S)
    t = re.sub(r"<ref[^>/]*>.*?</ref>|<ref[^>]*/>", " ", t, flags=re.S)
    for _ in range(20):
        n = re.subn(r"\{\{([^{}|]*)(\|[^{}]*)?\}\}",
                    lambda m: (m.group(2) or "|").split("|")[KEEP_TPL[m.group(1).strip().lower()]]
                    if m.group(1).strip().lower() in KEEP_TPL and m.group(2) else " ", t)
        t = n[0]
        if not n[1]:
            break
    t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"<[^>]+>", " ", t).replace("\'\'\'", "").replace("\'\'", "")
    return t


PAGES_RE = re.compile(r'<pages\s+index="([^"]+)"\s+from=(\d+)\s+to=(\d+)([^>]*)/>')
SEC_RE = re.compile(r'<section\s+(begin|end)="([^"]+)"\s*/>')


def _segments(page_text):
    """[(section name or None, text)] in page order."""
    out, cur, pos = [], None, 0
    for m in SEC_RE.finditer(page_text):
        if m.start() > pos:
            out.append((cur, page_text[pos:m.start()]))
        cur = m.group(2) if m.group(1) == "begin" else None
        pos = m.end()
    out.append((cur, page_text[pos:]))
    return out


def _wiki_chapters(fn, title_key):
    """Chapter texts in chapter order.  A chapter page transcludes scan pages <pages index from to section..>; the
    first directive whose section name does not start with 'v' (Milione 'Varianti' blocks) is used.  onlysection=s
    keeps the segments of section s; fromsection/tosection keeps the segments from the first occurrence of
    fromsection to the last occurrence of tosection; no section attribute keeps the pages whole."""
    d = json.load(open(RAW / fn, encoding="utf-8"))
    out = []
    for title in sorted([t for t in d["chapters"] if title_key(t) is not None], key=title_key):
        for m in PAGES_RE.finditer(d["chapters"][title]):
            attrs = dict(re.findall(r'(\w+)="?([^"\s/]+)"?', m.group(4)))
            sec = attrs.get("onlysection") or attrs.get("fromsection") or ""
            if sec.startswith("v"):
                continue
            segs = []
            for n in range(int(m.group(2)), int(m.group(3)) + 1):
                segs += _segments(d["scan_pages"].get(f"Pagina:{m.group(1)}/{n}", ""))
            if "onlysection" in attrs:
                keep = [t for s, t in segs if s == attrs["onlysection"]]
            elif "fromsection" in attrs:
                names = [s for s, _ in segs]
                f, l = attrs["fromsection"], attrs.get("tosection", attrs["fromsection"])
                i0 = names.index(f) if f in names else 0
                i1 = len(names) - 1 - names[::-1].index(l) if l in names else len(names) - 1
                keep = [t for _, t in segs[i0:i1 + 1]]
            else:
                keep = [t for _, t in segs]
            out.append((title, _strip_wikitext(" ".join(keep))))
            break
    return out


def _roman(s):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    n, prev = 0, 0
    for ch in reversed(s):
        x = v.get(ch, 0)
        n = n - x if x < prev else n + x
        prev = max(prev, x)
    return n


def _cennini_key(t):
    m = re.search(r"/Capitolo ([IVXLC]+)$", t)
    return _roman(m.group(1)) if m else None


def _milione_key(t):
    if t.endswith("/Del Prologo"):
        return 0
    m = re.search(r"/([IVXLC]+)$", t)
    return _roman(m.group(1)) if m else None


def build_cennini():
    """Cennini, Il libro dell'arte (Milanesi 1859), it.wikisource 'Il libro dell'arte/Capitolo N' in chapter order
    (Addendum A: text read from the transcluded scan pages).  Entry = chapter (one procedure).  Chapter titles and
    rubrics are template headings and are removed with their templates; editor notes (<ref>) removed."""
    entries = [words(t) for _, t in _wiki_chapters("cennini_wikisource.json", _cennini_key)]
    return {"id": "CENNINI", "genre": "INSTRUCTION", "lang": "Italian (Tuscan)", "entries": [e for e in entries if e]}


def build_milione():
    """Il Milione, Tuscan version, ed. Olivieri (Laterza 1912), it.wikisource subpages 'Del Prologo', I..N in order
    (Addendum A: Laterza edition, because only 30 chapters of the Pagani 1827 Crusca text are on Wikisource; text
    read from the transcluded scan pages; any 'v' (Varianti) sections unused).  Entry = chapter.  Titles are
    template headings and are removed with them; editor notes (<ref>) removed."""
    entries = [words(t) for _, t in _wiki_chapters("milione_wikisource.json", _milione_key)]
    return {"id": "MILIONE", "genre": "TRAVEL", "lang": "Italian (Tuscan)", "entries": [e for e in entries if e]}


# ------------------------------------------------------------------ generic prose and Voynich (data10, 10b)
def build_generic(name):
    """latin_bede / latin_caesar, natural segmentation (lib10 seg='natural'): entry = natural paragraph (npi)."""
    import lib10 as L10
    c = L10.load_corpus(name, version="10b", seg="natural")
    entries = []
    for t in c:
        if t["pi"] or not entries:
            entries.append([])
        entries[-1].append(list(t["u"]))
    return {"id": name, "genre": "GENERIC", "lang": "Latin", "entries": [e for e in entries if e]}


def build_voynich():
    """voynich_running (10b), entry = paragraph ('par' id), folio order; units = EVA glyphs."""
    import lib10 as L10
    v = L10.load_corpus("voynich_running", version="10b")
    entries, last = [], None
    for t in v:
        if t["par"] != last:
            entries.append([])
            last = t["par"]
        entries[-1].append(list(t["u"]))
    return {"id": "VOYNICH", "genre": "VOYNICH", "lang": "EVA", "entries": [e for e in entries if e]}


BUILDERS = {"FORME_OF_CURY": build_foc, "MASTER_OF_GAME": build_mog, "CENNINI": build_cennini,
            "MANDEVILLE": build_mandeville, "MILIONE": build_milione, "HILDEGARD_CC": build_hildegard,
            "latin_bede": lambda: build_generic("latin_bede"), "latin_caesar": lambda: build_generic("latin_caesar")}


def cached(name):
    p = CORP / f"{name}.json.gz"
    if p.exists():
        return json.load(gzip.open(p, "rt"))
    obj = BUILDERS[name]()
    json.dump(obj, gzip.open(p, "wt"))
    return obj


def stream(doc):
    return ["".join(w) for e in doc["entries"] for w in e]


if __name__ == "__main__":
    for nm in BUILDERS:
        d = cached(nm)
        lens = [len(e) for e in d["entries"]]
        firsts = [("".join(e[0])) for e in d["entries"]]
        import collections
        print(nm, "entries", len(lens), "tokens", sum(lens), "median entry", sorted(lens)[len(lens) // 2],
              "top openers", collections.Counter(firsts).most_common(4))
