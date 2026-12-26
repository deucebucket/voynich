#!/usr/bin/env python3
"""Round 163 shared code (prereg scripts163/PREREG163_PROPOSAL_V_CHANT_VOLPIANO_PERIOD_LANGUAGES.md).

Corpus builders for the period corpora fetched by 1630_fetch_period_corpora.py.  Every builder returns a list of
documents; a document is {"id", "date", "lines": [[units, ...], ...]} where a word is a list of units (letters for
text, Volpiano pitch letters for melodies).  Stream order is the canonical document order stated per builder.
Built corpora are cached as data163/corpora/<name>.json.gz (git-ignored; rebuilt on demand).

No meanings are assigned anywhere: words and notes are symbols that are counted.
"""
import collections
import csv
import gzip
import json
import pathlib
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data163" / "raw"
CORP = ROOT / "data163" / "corpora"
CORP.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------ text normalisation
def fold_letters(s, keep_diacritics=False, latin_fold=False):
    """Lowercase; optionally strip combining marks (NFD); long s -> s; keep letters only (others -> space)."""
    s = s.replace("\u017f", "s").replace("\ua75b", "r")
    s = s.lower()
    if keep_diacritics:
        s = unicodedata.normalize("NFC", s)
        out = "".join(ch if ch.isalpha() else " " for ch in s)
    else:
        s = unicodedata.normalize("NFD", s)
        out = "".join(ch if ("a" <= ch <= "z") else (" " if not unicodedata.category(ch).startswith("M") else "")
                      for ch in s)
    if latin_fold:
        out = out.replace("j", "i").replace("v", "u")
    return out


def words_of(s, **kw):
    return [list(w) for w in fold_letters(s, **kw).split() if w]


# ------------------------------------------------------------------ CantusCorpus v1.0
PRE1450_15C = re.compile(r"1st half|first half|1400-1425|1425-1450|c\. 1400|early 15th")
NOTE = set("89abcdefghjklmnopqrs")
NOTE_UP = {c.upper(): c for c in NOTE if c.isalpha()}


def cantus_pre1450(src):
    """Prereg rule: num_century <= 14, or a 15th-century string explicitly in the first half."""
    n = src.get("num_century", "")
    if n and int(n) <= 14:
        return True
    return n == "15" and bool(PRE1450_15C.search(src.get("century", "")))


def folio_key(f):
    m = re.match(r"\s*(\d+)\s*([rv]?)", f or "")
    if not m:
        return (10 ** 9, f or "")
    return (int(m.group(1)), 0 if m.group(2) in ("", "r") else 1)


def volpiano_tokens(mel, level):
    """level 'syl': tokens split at runs of >= 2 hyphens (syllables); 'word': at runs of >= 3 hyphens.
    Units = pitch letters (liquescent capitals folded to the pitch); clef, barlines, accidentals dropped."""
    s = "".join(NOTE_UP.get(c, c) for c in mel)
    s = "".join(c if (c in NOTE or c == "-") else "" for c in s)
    k = 2 if level == "syl" else 3
    toks = re.split("-{%d,}" % k, s)
    return [[c for c in t if c in NOTE] for t in toks if any(c in NOTE for c in t)]


def build_cantus():
    """Returns dict name -> docs for CHANT_TEXT_OCC, CHANT_TEXT_TYPE, VOLP_SYL, VOLP_WORD.
    Order: chants sorted by (source link, folio key, sequence, CSV row); TYPE keeps the first occurrence of each
    cantus_id in that order.  One chant = one line; one source = one document."""
    csv.field_size_limit(10 ** 9)
    src = {s["srclink"]: s for s in csv.DictReader(open(RAW / "cantus/sources.csv", encoding="utf-8-sig"))}
    rows = []
    for i, r in enumerate(csv.DictReader(open(RAW / "cantus/chants.csv", encoding="utf-8-sig"))):
        s = src.get(r["srclink"])
        if s is None or not cantus_pre1450(s):
            continue
        ft, mel = r["full_text"].strip(), r["melody"].strip()
        if not ft and not mel:
            continue
        try:
            seq = int(r["sequence"] or 0)
        except ValueError:
            seq = 0
        rows.append((r["srclink"], folio_key(r["folio"]), seq, i, r["cantus_id"], ft, mel, s.get("century", "")))
    rows.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    out = {k: collections.OrderedDict() for k in ("CHANT_TEXT_OCC", "CHANT_TEXT_TYPE", "VOLP_SYL", "VOLP_WORD")}
    seen = set()
    meta = collections.Counter()
    for sl, fk, seq, i, cid, ft, mel, cent in rows:
        if ft:
            w = words_of(ft, latin_fold=True)
            if w:
                out["CHANT_TEXT_OCC"].setdefault(sl, {"id": sl, "date": cent, "lines": []})["lines"].append(w)
                meta["text_occ_chants"] += 1
                if cid and cid not in seen:
                    seen.add(cid)
                    out["CHANT_TEXT_TYPE"].setdefault(sl, {"id": sl, "date": cent, "lines": []})["lines"].append(w)
                    meta["text_type_chants"] += 1
        if mel:
            n_notes = sum(1 for c in mel if c in NOTE or c in NOTE_UP)
            if n_notes >= 20:
                meta["volpiano_melodies_ge20"] += 1
                for lev, key in (("syl", "VOLP_SYL"), ("word", "VOLP_WORD")):
                    t = volpiano_tokens(mel, lev)
                    if t:
                        out[key].setdefault(sl, {"id": sl, "date": cent, "lines": []})["lines"].append(t)
    res = {k: list(v.values()) for k, v in out.items()}
    res["_meta"] = dict(meta, n_sources_pre1450=len({r[0] for r in rows}))
    return res


# ------------------------------------------------------------------ PCEEC2 (parsed .psd)
LEAF = re.compile(r"\(([^\s()]+) ([^\s()]+)\)")
SKIP_TAGS = {"PUNC", "CODE", "ID", "LB"}


def _norm_pceec(w):
    w = w.replace("+t", "th").replace("+d", "th").replace("+g", "gh").replace("+a", "ae").replace("+e", "e")
    w = re.sub(r"=[^=]*=", lambda m: m.group(0).strip("="), w)
    return fold_letters(w).replace(" ", "")


def build_pceec2(max_year=1500):
    """Letters dated <= max_year.  Each sentence tree = one line; each letter = one document.
    Foreign-language passages are the (FOREIGN (FW ..)) constituents of the parsed corpus (the parsed form of the
    CEEC '(\\ ... \\)' bracketing); each word carries flag fw=1 inside FOREIGN or when tagged FW."""
    docs = collections.OrderedDict()
    d = RAW / "pceec2/x/pceec2-main/data/parsed"
    for f in sorted(d.glob("*.psd")):
        txt = f.read_text(encoding="utf-8", errors="replace")
        for block in re.split(r"\n(?=\( \()", txt):
            m = re.search(r"\(LETTER ([^:\s]+):[^:]*:([0-9?]+)", block)
            if not m:
                continue
            lid, yr = m.group(1), m.group(2).replace("?", "")
            if not yr.isdigit() or int(yr) > max_year:
                continue
            body = re.sub(r"\(METADATA.*?\)\)\s*\n", "", block, flags=re.S)
            # mark FOREIGN spans by depth tracking
            words, fws = [], []
            depth_stack, in_foreign = [], 0
            i = 0
            while i < len(body):
                c = body[i]
                if c == "(":
                    m2 = re.match(r"\(([^\s()]+)", body[i:])
                    tag = m2.group(1) if m2 else ""
                    is_f = tag.startswith("FOREIGN")
                    depth_stack.append(is_f)
                    in_foreign += is_f
                    lm = LEAF.match(body, i)
                    if lm:
                        t, w = lm.group(1), lm.group(2)
                        if t not in SKIP_TAGS and not w.startswith("*") and w != "0" and not t.startswith("CODE"):
                            nw = _norm_pceec(w)
                            if nw:
                                words.append(list(nw))
                                fws.append(1 if (in_foreign or t == "FW") else 0)
                        depth_stack.pop()
                        in_foreign -= is_f
                        i = lm.end()
                        continue
                    i += 1
                elif c == ")":
                    if depth_stack:
                        in_foreign -= depth_stack.pop()
                    i += 1
                else:
                    i += 1
            if words:
                doc = docs.setdefault(lid, {"id": lid, "date": int(yr), "lines": [], "fw": []})
                doc["lines"].append(words)
                doc["fw"].append(fws)
    return list(docs.values())


# ------------------------------------------------------------------ ReM v2.1 (TEI)
TEI = "{http://www.tei-c.org/ns/1.0}"


def build_rem():
    """All ReM v2.1 texts (1050-1350 by corpus definition), diplomatic surface of <w>, files sorted by id.
    Manuscript lines (<lb/>) are the lines; each file is one document."""
    docs = []
    d = RAW / "rem/x/ReM-v2.1_tei/tei"
    for f in sorted(d.glob("*.xml")):
        root = ET.parse(f).getroot()
        body = root.find(f".//{TEI}body")
        if body is None:
            continue
        lines, cur = [], []
        for el in body.iter():
            if el.tag == f"{TEI}lb":
                if cur:
                    lines.append(cur)
                cur = []
            elif el.tag == f"{TEI}w":
                s = "".join(el.itertext())
                w = fold_letters(s).replace(" ", "")
                if w:
                    cur.append(list(w))
        if cur:
            lines.append(cur)
        if lines:
            docs.append({"id": f.stem, "date": "1050-1350", "lines": lines})
    return docs


# ------------------------------------------------------------------ DIAKORP (HistCorp txt)
def build_diakorp(max_end=1438):
    """Old Czech texts whose originDate range ends <= max_end (pre-Hussite cut).  Sentence = line; text = document.
    Diacritics kept as distinct letters (NFC)."""
    docs = []
    d = RAW / "diakorp/x/czech/diakorp/txt"
    for f in sorted(d.glob("*.txt")):
        txt = f.read_text(encoding="utf-8", errors="replace").splitlines()
        hdr = {l[2:].split(":", 1)[0]: l[2:].split(":", 1)[1].strip() for l in txt if l.startswith("# ") and ":" in l}
        od = hdr.get("originDate", "")
        yrs = [int(y) for y in re.findall(r"\d{4}", od)]
        if not yrs or max(yrs) > max_end:
            continue
        lines = []
        for l in txt:
            if l.startswith("#") or not l.strip():
                continue
            w = words_of(l, keep_diacritics=True)
            if w:
                lines.append(w)
        if lines:
            docs.append({"id": f.stem, "date": od, "title": hdr.get("title", ""), "lines": lines})
    return docs


# ------------------------------------------------------------------ OSTA (Old Spanish)
_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def _xlsx_rows(p):
    z = zipfile.ZipFile(p)
    ss = ["".join(t.text or "" for t in si.iter("{%s}t" % _NS["m"]))
          for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", _NS)]
    sh = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for r in sh.iter("{%s}row" % _NS["m"]):
        row = {}
        for c in r.findall("m:c", _NS):
            ref = re.match(r"[A-Z]+", c.get("r")).group(0)
            v = c.find("m:v", _NS)
            row[ref] = (ss[int(v.text)] if c.get("t") == "s" else v.text) if v is not None else ""
        rows.append(row)
    hdr = rows[0]
    return [{hdr.get(k, k): v for k, v in r.items()} for r in rows[1:]]


def build_osta(max_end=1450):
    """OSTA codices that are manuscripts with production end date (SPDT-fin) <= max_end and whose works are all
    castellano; semi-paleographic text with expansions kept, editorial tags removed.  Line = transcription line."""
    base = RAW / "osta/x/OSTA-main"
    cod = _xlsx_rows(base / "tables/tabla-codices.xlsx")
    obras = _xlsx_rows(base / "tables/tabla-obras.xlsx")
    langs = collections.defaultdict(set)
    for o in obras:
        langs[o.get("Abreviatura HSMS", "")].add((o.get("lengua 1") or "").strip().lower())
    docs = []
    for c in sorted(cod, key=lambda r: r.get("HSMS ID", "")):
        ab = c.get("Abreviatura HSMS", "")
        yrs = [int(y) for y in re.findall(r"\d{4}", c.get("SPDT-fin", "") or "")]
        if not yrs or max(yrs) > max_end or (c.get("formato") or "").strip().lower() != "manuscrito":
            continue
        if langs.get(ab) != {"castellano"}:
            continue
        f = base / "transcriptions" / f"TEXT.{ab}.txt"
        if not f.exists():
            continue
        lines = []
        carry = ""
        for l in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if l.startswith("{RMK") or l.startswith("[fol") or not l.strip():
                continue
            l = re.sub(r"\{RMK:[^}]*\}", " ", l)
            l = re.sub(r"\{[A-Z0-9]+\.", " ", l).replace("}", " ")
            l = re.sub(r"\[[^\]]*\]", " ", l)
            l = l.replace("<", "").replace(">", "")
            l = carry + l
            carry = ""
            if l.rstrip().endswith("-"):
                parts = l.rstrip()[:-1].rsplit(None, 1)
                if len(parts) == 2:
                    l, carry = parts[0], parts[1]
            w = words_of(l, keep_diacritics=True)
            if w:
                lines.append(w)
        if lines:
            docs.append({"id": ab, "date": c.get("SPDT-fin", ""), "lines": lines})
    return docs


# ------------------------------------------------------------------ cache
def cached(name, fn):
    p = CORP / f"{name}.json.gz"
    if p.exists():
        return json.load(gzip.open(p, "rt"))
    obj = fn()
    json.dump(obj, gzip.open(p, "wt"))
    return obj


def stream(docs):
    """Flatten documents -> list of words (unit lists), in canonical order."""
    return [w for d in docs for ln in d["lines"] for w in ln]


def n_tokens(docs):
    return sum(len(ln) for d in docs for ln in d["lines"])
