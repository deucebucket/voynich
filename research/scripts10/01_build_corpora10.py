#!/usr/bin/env python3
"""Round 10, step 1: build the corrected corpora.

Reads (never writes)  data/eva_words.jsonl, data/bede{1..5}.html, data/dante.txt
Reads                 data10/raw/latinlibrary_caesar/gall{1..7}.shtml
                      data10/raw/wikisource_decameron/*.html      (scripts10/fetch_raw10.py)
Writes                data10/corpora10.json      matched corpora, one token format
                      data10/full_texts10.json   full cleaned control texts (natural lines)
                      data10/build_log10.json    counts and every cleaning decision

Token format and corpus list: see scripts10/lib10.py module docstring.

Cleaning decisions (all counted in build_log10.json)
  Voynich   same filter and glyph tokenizer as round 1.  voynich_raw keeps the 253
            non-[a-z] records (ok=False); voynich_all = ok records; voynich_running =
            ok records with line_type == "paragraph".  `brk` marks every adjacency
            across which a record was removed.
  Latin     (both texts, same code) tags, section numbers and digits removed; ae/oe
            ligatures expanded, accents folded; Roman numerals (all-caps valid
            numerals, with ordinal endings) removed; praenomen and date abbreviations
            (C. L. M. Q. Kal. ...) removed; lines = sentences ([.!?] + space);
            natural pages = numbered chapters; paragraphs = HTML <p>.  Lowercased.
            NO u/v or i/j merge: Bede's edition writes u for v, Caesar's writes v.
            Use lib10.fold_latin_uv on both for cross-text work.
  Bede      additionally dropped: page head, navigation, footer, verse blocks
            (class=poetry and runs of >= 3 short verse paragraphs), papal letter
            salutations, valedictions and dating clauses, "Exemplar epistulae"
            headings, the "Interrogatio Augustini / Respondit Gregorius" labels, and
            book V chapter 24 (annal list and Bede's list of his works).
  Caesar    books 1-7 only (book 8 is by Hirtius).  h1 title, navigation, footer dropped.
  Dante     Gutenberg header/footer, title lines, canto headings and the trailing
            character table dropped.  Accents folded to base vowels, apostrophes split
            elided forms (as in round 1), every letter kept (including z, v, j).
            Lines = verses, pages = cantos, paragraphs = terzine.
  Prose     Boccaccio, Decameron (it.wikisource, ed. Massera 1927): Proemio and days
            1-2.  Page numbers, titles, novella rubrics, songs and notes dropped.
            Same folding as Dante.  Lines = sentences, pages = novelle.
  Matching  each control is cut to the first N tokens, N = voynich_running token
            count, and laid on the voynich_running page/line skeleton with the pages
            in a seeded random order (pseudo-lines, pseudo-pages).
"""
import collections
import html
import json
import pathlib
import re
import sys
import unicodedata
from html.parser import HTMLParser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lib10 as L

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA = BASE / "data"
DATA10 = BASE / "data10"
RAW = DATA10 / "raw"
SKELETON_SEEDS = {"latin_bede": 10101, "latin_caesar": 10102, "italian_dante": 10103, "italian_prose": 10104}
LOG = {"sources": {}, "voynich": {}, "controls": {}}


# ------------------------------------------------------------------ Voynich
def build_voynich():
    raw = []
    with open(DATA / "eva_words.jsonl") as f:
        for line in f:
            r = json.loads(line)
            w = (r.get("word") or "").strip().lower()
            ok = bool(w) and re.fullmatch(r"[a-z]+", w) is not None
            raw.append({
                "w": w, "u": L.tokenize(w) if ok else None,
                "pg": r.get("page_id"), "ln": r.get("line_id"),
                "li": bool(r.get("line_initial")), "lf": bool(r.get("line_final")),
                "pi": bool(r.get("paragraph_initial")), "brk": False,
                "cu": r.get("currier_language"), "hd": r.get("hand"), "se": r.get("section"),
                "sa": r.get("space_after"), "lt": r.get("line_type"), "loc": r.get("locus_type"),
                "par": r.get("paragraph_id"), "ok": ok,
            })

    def view(keep):
        """Keep a subset; set brk where a removed record sat between two kept ones on
        the same page; recompute li/lf over the kept tokens of each line."""
        out, pending, prev_pg = [], False, None
        for t in raw:
            if not keep(t):
                pending = True
                continue
            t2 = dict(t)
            t2["brk"] = bool(pending and prev_pg == t["pg"])
            pending, prev_pg = False, t["pg"]
            out.append(t2)
        for idxs in L.groups(out, "ln"):
            for j, i in enumerate(idxs):
                out[i]["li"], out[i]["lf"] = j == 0, j == len(idxs) - 1
        return out

    v_all = view(lambda t: t["ok"])
    v_run = view(lambda t: t["ok"] and t["lt"] == "paragraph")
    lt = collections.Counter(t["lt"] for t in raw)
    LOG["voynich"] = {
        "raw_records": len(raw),
        "dropped_non_az": sum(1 for t in raw if not t["ok"]),
        "dropped_non_az_by_line_type": dict(collections.Counter(t["lt"] for t in raw if not t["ok"])),
        "raw_by_line_type": dict(lt),
        "voynich_all_tokens": len(v_all), "voynich_all_brk": sum(t["brk"] for t in v_all),
        "voynich_all_non_paragraph_tokens": sum(1 for t in v_all if t["lt"] != "paragraph"),
        "voynich_running_tokens": len(v_run), "voynich_running_brk": sum(t["brk"] for t in v_run),
        "voynich_running_pages": len(L.page_units(v_run)), "voynich_running_lines": len(L.line_units(v_run)),
        "uncertain_spaces_all": sum(1 for t in v_all if t["sa"] == "uncertain"),
        "uncertain_spaces_running": sum(1 for t in v_run if t["sa"] == "uncertain"),
        "glyphs_all": sum(len(t["u"]) for t in v_all), "glyphs_running": sum(len(t["u"]) for t in v_run),
    }
    return raw, v_all, v_run


# ------------------------------------------------------------------ shared text helpers
def fold(s):
    """Lowercase-independent folding: ligatures expanded, diacritics removed."""
    s = s.replace("æ", "ae").replace("Æ", "Ae").replace("œ", "oe").replace("Œ", "Oe")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


ROMAN = re.compile(r"^M{0,4}(CM|CD|D?C{0,4})(XC|XL|L?X{0,4})(IX|IV|V?I{0,4})$")
ROMAN_TOKEN = re.compile(r"\b((?:[IVXLCDM]+o)+|[IVXLCDM]+)(mo|ma|mi|am|um|us|ae|ia|a|o)?\b")
PRAENOMEN = re.compile(r"\b(Cn|Ti|Sex|Ser|Sp|Ap|C|L|M|D|Q|P|T|A|K)\.(?=\s*[A-Z])")
DATE_ABBR = re.compile(r"\ba\.\s*d\.|\b(Kal|Id|Non|Ian|Feb|Mart|Apr|Mai|Iun|Iul|Quint|Sext|Aug|Sept|Oct|Nov|Dec)\.(?=\s)")


def latin_plain(s, counts):
    """HTML fragment -> plain Latin with numerals and abbreviations removed (case kept)."""
    s = re.sub(r"(?is)<font[^>]*>\s*\d+\s*</font>", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = fold(html.unescape(s))
    s = re.sub(r"\[\s*\d+\s*\]", " ", s)
    s = re.sub(r"\d+", " ", s)
    s, n = DATE_ABBR.subn(" ", s); counts["date_abbreviations_removed"] += n
    s, n = PRAENOMEN.subn(" ", s); counts["praenomen_abbreviations_removed"] += n
    s = re.sub(r"(?<=[IVXLCDM])\.(?=\s+(?:Kal|Id|Non|[a-z]))", " ", s)

    def rom(m):
        body, suf = m.group(1), m.group(2)
        core = body.replace("o", "")
        # single capital + ending is a word (Cum, Dum, Do), not a numeral
        if not ROMAN.match(core) or (len(core) == 1 and (suf or "o" in body)):
            return m.group(0)
        counts["roman_numerals_removed"] += 1
        return " "
    s = ROMAN_TOKEN.sub(rom, s)
    return re.sub(r"\s+", " ", s).strip()


def sentences(s):
    return [x for x in re.split(r"(?<=[.!?])[\"'’”»)\]]*\s+", s) if x.strip()]


def words_az(s):
    return re.findall(r"[a-z]+", s.lower())


def paragraphs_ll(raw):
    """Latin Library page -> [(class or '', inner html)] for every <p>, footer cut off."""
    raw = re.split(r'(?i)<div class="footer"', raw)[0]
    out = []
    for m in re.finditer(r"(?is)<p\b([^>]*)>(.*?)(?=<p\b|</body|<table|\Z)", raw):
        cm = re.search(r"(?i)class\s*=\s*[\"']?([\w-]+)", m.group(1))
        out.append((cm.group(1).lower() if cm else "", m.group(2)))
    return out


CHAPTER = re.compile(r"\[\s*(?:<a[^>]*>)?\s*(\d+)\s*(?:</a>)?\s*\]")


class Collector:
    """Accumulates natural lines: each {"pg", "pi", "w": [words]}."""

    def __init__(self):
        self.lines = []

    def add_paragraph(self, page, sents):
        first = True
        for ws in sents:
            if ws:
                self.lines.append({"pg": page, "pi": first, "w": ws})
                first = False

    def records(self):
        recs = []
        for k, ln in enumerate(self.lines):
            n = len(ln["w"])
            for j, w in enumerate(ln["w"]):
                recs.append({"w": w, "u": list(w), "npg": ln["pg"], "nln": f"n{k + 1}",
                             "nli": j == 0, "nlf": j == n - 1, "npi": ln["pi"] and j == 0})
        return recs


# ------------------------------------------------------------------ Bede
BEDE_DROP_SENT = [
    ("salutation_seruus_seruorum_dei", re.compile(r"seru(us|i) seruorum dei", re.I)),
    ("dating_clause_data_die", re.compile(r"^\W*data die\b", re.I)),
    ("exemplar_epistulae_heading", re.compile(r"^\W*exemplar epistulae\b", re.I)),
    ("valediction_incolumem_custodiat", re.compile(r"^\W*(deus te incolumem custodiat|incolumem excellentiam uestram gratia superna custodiat)", re.I)),
    ("salutation_dilectissimo_fratri", re.compile(r"^\W*dilectissimo fratri \w+ \w+\.?$", re.I)),
]
BEDE_LABEL = re.compile(r"(Interrogatio Augustini|Respondit Gregorius)\s*:")


def build_bede():
    c = collections.Counter()
    col = Collector()
    for book in range(1, 6):
        raw = (DATA / f"bede{book}.html").read_text(encoding="utf-8", errors="replace")
        paras = paragraphs_ll(raw)
        chapter, stop = 0, False
        kept = []  # (page, plain text)
        for cls, inner in paras:
            if cls:
                c[f"paragraph_dropped_class_{cls}"] += 1
                continue
            m = CHAPTER.search(inner)
            if m:
                chapter = int(m.group(1))
                inner = CHAPTER.sub(" ", inner)
            if book == 5 and chapter >= 24:
                stop = True
            if stop:
                c["paragraph_dropped_book5_ch24"] += 1
                continue
            txt = latin_plain(inner, c)
            if txt:
                kept.append((f"bede{book}.{chapter}", txt))
        # verse runs: >= 3 consecutive paragraphs of <= 10 words
        short = [len(words_az(t)) <= 10 for _, t in kept]
        drop = [False] * len(kept)
        i = 0
        while i < len(kept):
            j = i
            while j < len(kept) and short[j]:
                j += 1
            if j - i >= 3:
                for k in range(i, j):
                    drop[k] = True
            i = max(j, i + 1)
        for (page, txt), d in zip(kept, drop):
            if d:
                c["paragraph_dropped_verse_run"] += 1
                continue
            txt, n = BEDE_LABEL.subn(" ", txt)
            c["speaker_labels_removed"] += n
            sents = []
            for s in sentences(txt):
                # a formula may follow a colon inside a narrative sentence: test each clause
                parts = re.split(r"(?<=:)\s+", s)
                keep_parts = []
                for part in parts:
                    hit = next((name for name, rx in BEDE_DROP_SENT if rx.search(part.strip(" ‘’'\""))), None)
                    if hit and len(words_az(part)) <= 40:
                        c[f"formula_dropped_{hit}"] += 1
                        c["formula_words_dropped"] += len(words_az(part))
                    else:
                        keep_parts.append(part)
                ws = words_az(" ".join(keep_parts))
                if ws:
                    sents.append(ws)
            col.add_paragraph(page, sents)
    LOG["controls"]["latin_bede"] = {"cleaning_counts": dict(c)}
    LOG["sources"]["latin_bede"] = "data/bede{1..5}.html (The Latin Library, Bede, Historia ecclesiastica I-V; round-1 download)"
    return col


# ------------------------------------------------------------------ Caesar
def build_caesar():
    c = collections.Counter()
    col = Collector()
    for book in range(1, 8):
        raw = (RAW / "latinlibrary_caesar" / f"gall{book}.shtml").read_text(encoding="utf-8", errors="replace")
        chapter = 0
        for cls, inner in paragraphs_ll(raw):
            if cls:
                c[f"paragraph_dropped_class_{cls}"] += 1
                continue
            m = CHAPTER.search(inner)
            if m:
                chapter = int(m.group(1))
                inner = CHAPTER.sub(" ", inner)
            txt = latin_plain(inner, c)
            col.add_paragraph(f"caes{book}.{chapter}", [words_az(s) for s in sentences(txt)])
    LOG["controls"]["latin_caesar"] = {"cleaning_counts": dict(c)}
    LOG["sources"]["latin_caesar"] = "data10/raw/latinlibrary_caesar/gall{1..7}.shtml (thelatinlibrary.com/caesar/gallN.shtml; Latin; book 8, Hirtius, downloaded but not used)"
    return col


# ------------------------------------------------------------------ Italian
def italian_words(s):
    s = fold(s).lower()
    s = re.sub(r"[’'‘`]", " ", s)
    return re.findall(r"[a-z]+", s)


CANTO = re.compile(r"^\s*(Inferno|Purgatorio|Paradiso)\s*\W\s*Canto\s+([IVXL]+)\s*$")


def build_dante():
    c = collections.Counter()
    raw = (DATA / "dante.txt").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\*\*\* START OF.*?\*\*\*", raw, re.S)
    raw = raw[m.end():]
    raw = raw[:re.search(r"\*\*\* END OF", raw).start()]
    cut = raw.find("TAVOLA DEI CARATTERI SPECIALI")
    assert cut > 0
    c["trailing_character_table_chars_dropped"] = len(raw) - cut
    raw = raw[:cut]
    col = Collector()
    page, para_first = None, True
    for line in raw.splitlines():
        m = CANTO.match(line)
        if m:
            page = f"{m.group(1).lower()[:3]}.{m.group(2)}"
            c["canto_headings_dropped"] += 1
            para_first = True
            continue
        if not line.strip():
            para_first = True
            continue
        if page is None:
            c["front_matter_lines_dropped"] += 1
            continue
        if line.strip() == line.strip().upper() or not re.search(r"[a-zàèéìòù]", line):
            c["nonverse_lines_dropped"] += 1
            continue
        ws = italian_words(line)
        if ws:
            col.lines.append({"pg": page, "pi": para_first, "w": ws})
            para_first = False
    assert c["canto_headings_dropped"] == 100, c
    LOG["controls"]["italian_dante"] = {"cleaning_counts": dict(c)}
    LOG["sources"]["italian_dante"] = "data/dante.txt (Project Gutenberg, La Divina Commedia; round-1 download)"
    return col


class WSParagraphs(HTMLParser):
    """Paragraph texts of a rendered it.wikisource page: <p> inside div.prp-pages-output,
    skipping page numbers, titles, rubrics, songs, notes, tables and styles."""
    VOID = {"br", "img", "link", "meta", "hr", "input", "wbr", "area", "col", "source"}
    SKIP_CLASS = ("numeropagina", "ws-noexport", "noprint", "centertext", "smaller-block", "poem",
                  "reference", "references", "mw-editsection", "metadata", "ct")
    SKIP_TAG = {"style", "script", "sup", "table", "h1", "h2", "h3", "h4"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []      # (tag, skip?, is_output_root)
        self.in_out = 0
        self.skip = 0
        self.p_depth = 0
        self.cur = []
        self.paras = []
        self.skipped = collections.Counter()

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        cls = dict(attrs).get("class") or ""
        ctoks = cls.split()
        skip = (tag in self.SKIP_TAG or any(k in self.SKIP_CLASS for k in ctoks)
                or any(k.startswith("numeropagina") for k in ctoks))
        root = tag == "div" and "prp-pages-output" in cls
        if skip and not root:
            self.skip += 1
            if self.in_out:
                self.skipped[tag + "." + cls.split(" ")[0] if cls else tag] += 1
        if root:
            self.in_out += 1
            skip = False
        self.stack.append((tag, skip and not root, root))
        if tag == "p" and self.in_out and not self.skip:
            self.p_depth += 1
            self.cur = []

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        while self.stack:
            t, skip, root = self.stack.pop()
            if t == "p" and self.in_out and not self.skip and self.p_depth:
                self.p_depth -= 1
                txt = re.sub(r"\s+", " ", "".join(self.cur)).strip()
                if txt:
                    self.paras.append(txt)
                self.cur = []
            if skip:
                self.skip -= 1
            if root:
                self.in_out -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if self.in_out and not self.skip and self.p_depth:
            self.cur.append(data)


def build_prose():
    c = collections.Counter()
    col = Collector()
    files = sorted((RAW / "wikisource_decameron").glob("*.html"))
    assert len(files) == 25, len(files)
    for fp in files:
        p = WSParagraphs()
        p.feed(fp.read_text(encoding="utf-8"))
        c["paragraphs_kept"] += len(p.paras)
        for k, v in p.skipped.items():
            c[f"skipped_{k}"] += v
        page = "dec." + fp.stem
        for txt in p.paras:
            txt = re.sub(r"\[\s*\d+\s*\]", " ", txt)
            col.add_paragraph(page, [italian_words(s) for s in sentences(txt)])
    LOG["controls"]["italian_prose"] = {"cleaning_counts": dict(c)}
    LOG["sources"]["italian_prose"] = ("data10/raw/wikisource_decameron/*.html (it.wikisource.org, Boccaccio, Decameron, "
                                       "ed. Massera, Laterza 1927: Proemio, Giornata prima, Giornata seconda)")
    return col


# ------------------------------------------------------------------ assemble
def main():
    raw, v_all, v_run = build_voynich()
    N = len(v_run)
    skel = L.skeleton_of(v_run)
    assert sum(n for p in skel for n, _ in p["lines"]) == N
    corpora = {"voynich_raw": {"tokens": raw}, "voynich_all": {"tokens": v_all}, "voynich_running": {"tokens": v_run}}
    full = {}
    builders = {"latin_bede": build_bede, "latin_caesar": build_caesar,
                "italian_dante": build_dante, "italian_prose": build_prose}
    for name, fn in builders.items():
        col = fn()
        recs = col.records()
        assert len(recs) >= N, (name, len(recs), N)
        toks = L.apply_skeleton(recs[:N], L.shuffled_skeleton(skel, SKELETON_SEEDS[name]))
        assert len(toks) == N
        # the cut can end inside a natural line: close it
        toks[-1]["nlf"] = True
        corpora[name] = {"tokens": toks}
        full[name] = col.lines
        lens = [len(l["w"]) for l in col.lines]
        LOG["controls"][name].update({
            "full_tokens": len(recs), "full_types": len({r["w"] for r in recs}),
            "full_natural_lines": len(col.lines), "full_natural_pages": len({l["pg"] for l in col.lines}),
            "full_mean_words_per_natural_line": round(sum(lens) / len(lens), 2),
            "matched_tokens": len(toks), "matched_types": len({t["w"] for t in toks}),
            "matched_natural_lines": len({t["nln"] for t in toks}),
            "matched_natural_pages": len({t["npg"] for t in toks}),
            "matched_pseudo_lines": len(L.line_units(toks)), "matched_pseudo_pages": len(L.page_units(toks)),
            "skeleton_seed": SKELETON_SEEDS[name],
            "letters": "".join(sorted({ch for t in toks for ch in t["w"]})),
        })
    wpl = [n for p in skel for n, _ in p["lines"]]
    meta = {
        "token_format": "see scripts10/lib10.py module docstring",
        "matched_token_count": N,
        "voynich_running_skeleton": {"pages": len(skel), "lines": len(wpl),
                                     "mean_words_per_line": round(sum(wpl) / len(wpl), 3),
                                     "mean_lines_per_page": round(len(wpl) / len(skel), 3)},
        "skeleton_seeds": SKELETON_SEEDS,
        "latin_orthography": "source letters kept; Bede edition has no v, Caesar edition has v; use lib10.fold_latin_uv on both for cross-text work",
        "log": LOG,
    }
    DATA10.mkdir(exist_ok=True)
    with open(DATA10 / "corpora10.json", "w") as f:
        json.dump({"meta": meta, "corpora": corpora}, f, ensure_ascii=False)
    with open(DATA10 / "full_texts10.json", "w") as f:
        json.dump(full, f, ensure_ascii=False)
    with open(DATA10 / "build_log10.json", "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print(json.dumps(meta, indent=1, ensure_ascii=False))
    for name, cdict in corpora.items():
        print(f"{name}: {len(cdict['tokens'])} tokens")


if __name__ == "__main__":
    main()
