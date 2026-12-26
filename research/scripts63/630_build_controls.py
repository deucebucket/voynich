#!/usr/bin/env python3
"""Round 63: build the genre-control documents as sequences of units (entries, recipes,
paragraphs, verses, headings), each unit a list of tokens.  Prereg section 1.

Inputs (data63/raw/, not in git; see data63/SOURCES.md):
  tcp/<ID>.xml            EEBO-TCP TEI files
  ia/willsandinvento01raingoog_djvu.txt, ia/durhamhouseholdb18surtuoft_djvu.txt, ia/8cury10.txt
plus data38/celsus_tokens.json and data10 (lib10) for the prose controls.
Output: data63/units63.json
"""
import json, pathlib, re, sys, unicodedata
import xml.etree.ElementTree as ET

BASE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts10"))
import lib10 as L  # noqa: E402

RAW = BASE / "data63" / "raw"
OUT = BASE / "data63" / "units63.json"
NS = "{http://www.tei-c.org/ns/1.0}"
TOK = re.compile(r"[a-z0-9]+")


def norm_tokens(text):
    text = text.replace("ſ", "s").replace("ʒ", "z").replace("&", " and ")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return TOK.findall(text)


# ------------------------------------------------------------------ TCP
DROP = {"note", "desc", "gap", "figure", "figDesc", "front", "back"}
UNIT_TAGS = {"item", "row", "p", "head", "l"}


def _text(el):
    """Text of an element with dropped children removed; EOL hyphen glyphs joined."""
    out = []

    def rec(e):
        tag = e.tag.replace(NS, "")
        if tag in DROP:
            if e.tail:
                out.append(e.tail)
            return
        if tag == "g" and "EOLhyphen" in (e.get("ref") or ""):
            out.append("\x00")  # join marker
        elif e.text:
            out.append(e.text)
        if tag == "cell":
            out.append(" ")
        for c in e:
            rec(c)
        if tag == "cell":
            out.append(" ")
        if e.tail:
            out.append(e.tail)

    rec(el)
    s = "".join(out)
    s = re.sub(r"\x00\s*", "", s)
    return s


def tcp_units(tcp_id, max_tokens=None):
    root = ET.parse(RAW / "tcp" / f"{tcp_id}.xml").getroot()
    bodies = root.iter(NS + "body")
    units = []
    for body in bodies:
        def walk(e):
            tag = e.tag.replace(NS, "")
            if tag in DROP:
                return
            if tag in UNIT_TAGS:
                # an <item> or <p> may contain a nested <list>/<table>: split those out
                nested = [c for c in e.iter() if c is not e and c.tag.replace(NS, "") in UNIT_TAGS]
                if nested and tag in ("item", "p"):
                    # own text outside nested units
                    own = (e.text or "")
                    toks = norm_tokens(own)
                    if toks:
                        units.append({"k": tag, "t": toks})
                    for c in e:
                        walk(c)
                    return
                toks = norm_tokens(_text(e))
                if toks:
                    units.append({"k": tag, "t": toks})
                return
            for c in e:
                walk(c)
        walk(body)
    return units


# ------------------------------------------------------------------ OCR helpers
def ocr_join(lines):
    """Join OCR lines, rejoining words hyphenated at the line end."""
    s = ""
    for ln in lines:
        ln = ln.rstrip()
        if s.endswith("-"):
            s = s[:-1] + ln.lstrip()
        else:
            s = s + " " + ln
    return s


MAX_OCR_UNIT = 80  # deviation D1: OCR list units longer than this are prose (wills, notes, index) and dropped
_NUMW = re.compile(r"^(?:[ivxlcdmjy]+|\d+)$")
_UNITW = re.compile(r"^(?:li|s|d|ob|u)$")
_FUSED = re.compile(r"^(?:[ivxlcdmjy]+|\d+)(?:li|s|d|ob)$")


def cut_values(text):
    """Cut a run-on inventory after each money value (numeral + li/s/d/ob, or fused 'xxs')
    that is followed by a word that is neither a numeral nor a money unit."""
    words = text.split()
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        k = re.sub(r"[^a-z0-9]", "", w.lower())
        prev = re.sub(r"[^a-z0-9]", "", words[i - 1].lower()) if i else ""
        is_val = _FUSED.match(k) or (_UNITW.match(k) and _NUMW.match(prev))
        if is_val and i + 1 < len(words):
            nk = re.sub(r"[^a-z0-9]", "", words[i + 1].lower())
            if nk and not (_NUMW.match(nk) or _UNITW.match(nk) or _FUSED.match(nk)):
                out.append(" ".join(cur))
                cur = []
    if cur:
        out.append(" ".join(cur))
    return out


def richmond():
    lines = (RAW / "ia" / "willsandinvento01raingoog_djvu.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    # drop running heads / page numbers (no lower-case letter)
    lines = [ln for ln in lines if re.search(r"[a-z]", ln)]
    text = ocr_join(lines)
    units = []
    # spans from Inprimis/Imprimis to the next Summa
    for m in re.finditer(r"\b(?:Inprimis|Imprimis)\b(.*?)\bSumma\b", text, flags=re.S):
        span = "Inprimis" + m.group(1)
        if len(span) > 20000:  # a runaway span (missing Summa): skip
            continue
        parts = re.split(r"\b(?=Item\b|Inprimis\b|Imprimis\b)", span)
        for p in parts:
            # deviation D1: run-on inventories are also cut after a money value
            # (roman or arabic numeral + li/s/d/ob) that is followed by a non-value word,
            # restoring the one-item-per-line layout of the manuscript inventories
            for q in cut_values(p):
                toks = norm_tokens(q)
                if toks and len(toks) <= MAX_OCR_UNIT:
                    units.append({"k": "entry", "t": toks})
        units.append({"k": "entry", "t": ["summa"]})
    return units


def durham():
    lines = (RAW / "ia" / "durhamhouseholdb18surtuoft_djvu.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    start = next(i for i, ln in enumerate(lines) if re.search(r"\bEt\s+in\b", ln))
    lines = [ln for ln in lines[start:] if re.search(r"[a-z]", ln)]
    text = ocr_join(lines)
    # cut before upper-case headings ending in a dash, and before "Et " + lower-case word
    text = re.sub(r"(?=\b[A-Z][A-Z ,^]{4,}\.\s*[—-])", "\n", text)
    text = re.sub(r"(?=\bEt\s+[a-z])", "\n", text)
    units = []
    for p in text.split("\n"):
        toks = norm_tokens(p)
        if toks and len(toks) <= MAX_OCR_UNIT:
            units.append({"k": "entry", "t": toks})
    return units


def forme_of_cury():
    lines = (RAW / "ia" / "8cury10.txt").read_text(encoding="latin-1").splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("FOR TO MAKE GRONDEN BENES"))
    end = next((i for i, ln in enumerate(lines) if i > start and re.match(r"\s*(INDEX|GLOSSARY|End of (the )?Project Gutenberg)", ln, re.I)), len(lines))
    body = lines[start:end]
    units, cur, in_note = [], [], False
    for ln in body:
        if re.match(r"\[\d+\]", ln):  # footnote block starts
            in_note = True
            continue
        if in_note:
            if ln.startswith(" ") and ln.strip():
                continue
            in_note = False
        if not ln.strip():
            if cur:
                units.append(" ".join(cur))
                cur = []
            continue
        cur.append(re.sub(r"\[\d+\]", " ", ln))
    if cur:
        units.append(" ".join(cur))
    out = []
    for u in units:
        toks = norm_tokens(u)
        if toks:
            k = "head" if u.isupper() or u.startswith("FOR TO") else "p"
            out.append({"k": k, "t": toks})
    return out


def celsus():
    d = json.loads((BASE / "data38" / "celsus_tokens.json").read_text())
    return [{"k": "p", "t": c["words"]} for c in d["chapters"] if c["book"] in (5, 6) and c["words"]]


def data10_natural(name, verse=False):
    toks = L.load_corpus(name, seg="natural")
    units, cur = [], []
    for t in toks:
        start = t["li"] if verse else t["pi"]
        if start and cur:
            units.append(cur)
            cur = []
        cur.append(t["w"])
    if cur:
        units.append(cur)
    return [{"k": "l" if verse else "p", "t": u} for u in units]


DOCS = [
    ("tariff_1550", "list", lambda: tcp_units("A21347"), "EEBO-TCP A21347"),
    ("rome_rates_1673", "list", lambda: tcp_units("A38175"), "EEBO-TCP A38175"),
    ("music_catalogue_1691", "list", lambda: tcp_units("A31255"), "EEBO-TCP A31255"),
    ("tcp_tables", "list", lambda: tcp_units("A22113") + tcp_units("B03010") + tcp_units("A24509"), "EEBO-TCP A22113 + B03010 + A24509"),
    ("richmond_inventories", "list", richmond, "archive.org willsandinvento01raingoog"),
    ("durham_accounts", "list", durham, "archive.org durhamhouseholdb18surtuoft"),
    ("forme_of_cury", "recipe", forme_of_cury, "Gutenberg #8102 (archive.org theformeofcury08102gut)"),
    ("good_huswife_1587", "recipe", lambda: tcp_units("A19957"), "EEBO-TCP A19957"),
    ("widowes_treasure_1588", "recipe", lambda: tcp_units("A09123"), "EEBO-TCP A09123"),
    ("gentlewoman_1653", "recipe", lambda: tcp_units("A47270"), "EEBO-TCP A47270"),
    ("celsus_5_6", "recipe", celsus, "data38/celsus_tokens.json books 5-6"),
    ("herball_1552", "herbal", lambda: tcp_units("A03040"), "EEBO-TCP A03040"),
    ("gerard_1633", "herbal", lambda: tcp_units("A01622"), "EEBO-TCP A01622"),
    ("compleat_herbal_1694", "herbal", lambda: tcp_units("A53912"), "EEBO-TCP A53912"),
    ("bede", "prose", lambda: data10_natural("latin_bede"), "data10 latin_bede"),
    ("caesar", "prose", lambda: data10_natural("latin_caesar"), "data10 latin_caesar"),
    ("italian_prose", "prose", lambda: data10_natural("italian_prose"), "data10 italian_prose"),
    ("dante", "prose", lambda: data10_natural("italian_dante", verse=True), "data10 italian_dante"),
]


def main():
    out = {"meta": {"note": "round 63 genre controls; units = entries/recipes/paragraphs/verses/headings"}, "docs": []}
    for did, cls, fn, src in DOCS:
        units = fn()
        ntok = sum(len(u["t"]) for u in units)
        print(f"{did:24s} {cls:7s} units {len(units):6d} tokens {ntok:7d}  e.g. {' '.join(units[min(5, len(units)-1)]['t'][:14])}")
        out["docs"].append({"id": did, "class": cls, "source": src, "units": units})
    lit = json.loads((BASE / "data20" / "genres20.json").read_text())
    for name in ("litany_all", "psalms"):
        toks = lit[name]["tokens_natural"]
        units, cur, last = [], [], None
        for t in toks:
            if t["ln"] != last and cur:
                units.append({"k": "l", "t": cur})
                cur = []
            last = t["ln"]
            cur.append(t["w"])
        if cur:
            units.append({"k": "l", "t": cur})
        out["docs"].append({"id": name, "class": "extra", "source": f"data20 {name} natural lines", "units": units})
        print(f"{name:24s} extra   units {len(units):6d}")
    OUT.write_text(json.dumps(out))


if __name__ == "__main__":
    main()
