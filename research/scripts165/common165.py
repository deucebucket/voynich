#!/usr/bin/env python3
"""Round 165 shared code (prereg scripts165/PREREG165_PROPOSAL_X_GLOBAL_NONLATIN_PRE1450.md).

Corpus loaders for the global non-Latin pre-1450 pool.  A corpus is a stream of words in text order; a word is a list
of units (strings).  One unit is one symbol for every statistic.  Unit schemes are the round-15 romanization functions
(`scripts15/world/romanize.py`), imported, not reimplemented:

  * alphabets: one unit per base letter (`greek`, `letters_bare`, `cyrillic_old`, Coptic/Armenian/Georgian letters);
  * abjads: `*_ABJAD` = consonant text as normally written (`arabic_abjad`, `hebrew_abjad`; Syriac and Persian sources
    are unpointed); `*_VOC` = the same words with written short vowels as extra units (`arabic_vocalized`,
    `hebrew_vocalized`);
  * abugidas: `*_PHON` = consonant + vowel units (`ethiopic_phonemic`, `iast_phonemic`); `*_AKSHARA` / `*_FIDEL` =
    one unit per written syllable sign (`iast_syllabic`, `ethiopic_syllabic`);
  * Classical Chinese: `CHINESE_PINYIN` = pinyin letters + tone unit (Unihan kMandarin, anachronistic modern reading;
    the round-79 romanization caveat); `CHINESE_HANZI` = one unit per character.  Words are UD (Kyoto) word tokens.

Existing round-15 corpora are read from data15/corpora/<name>.json (git-ignored; rebuild
`python3 scripts15/150_fetch.py && python3 scripts15/151_build.py`).  The three new texts are built from
data165/raw/ (fetched by scripts165/1650_fetch_global.py) and cached in data165/corpora/<name>.json.gz.
No meanings are assigned anywhere: words are symbol strings that are counted.
"""
import gzip
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts15"))
from world import romanize as RZ  # noqa: E402

RAW = ROOT / "data165" / "raw"
CORP = ROOT / "data165" / "corpora"
D15 = ROOT / "data15" / "corpora"

# name -> (source, scheme / data15 file, family (source text), script type, composition date, licence)
CORPORA = {
    # abjad / Semitic & Perso-Arabic
    "ARABIC_QURAN_VOC": ("d15", "arabic_quran", "arabic_quran", "abjad+vowels", "7th c.", "CC BY 3.0 (Tanzil)"),
    "ARABIC_QURAN_ABJAD": ("d15", "arabic_quran__abjad", "arabic_quran", "abjad", "7th c.", "CC BY 3.0 (Tanzil)"),
    "ARABIC_QANUN_ABJAD": ("new", "qanun", "arabic_qanun", "abjad", "before 1037 (Ibn Sina d. 428 AH)",
                           "CC BY-NC-SA 4.0 (OpenITI)"),
    "HEBREW_BIB_VOC": ("d15", "hebrew_biblical", "hebrew_biblical", "abjad+vowels", "antiquity; pointing c. 10th c.",
                       "CC BY-SA 4.0 (UD PTNK)"),
    "HEBREW_BIB_ABJAD": ("d15", "hebrew_biblical__abjad", "hebrew_biblical", "abjad", "antiquity",
                         "CC BY-SA 4.0 (UD PTNK)"),
    "SYRIAC_PESHITTA_ABJAD": ("d15", "syriac_peshitta", "syriac_peshitta", "abjad", "2nd-5th c.", "CC0 (bible-corpus)"),
    "PERSIAN_SHAHNAMEH_ABJAD": ("d15", "persian_shahnameh", "persian_shahnameh", "abjad", "c. 1010",
                                "public-domain text (repo has no licence file)"),
    # Eastern Mediterranean & Caucasus alphabets
    "GREEK_NT": ("d15", "greek_nt", "greek_nt", "alphabet", "1st c. (church text in use c. 1400)",
                 "CC BY-NC-SA 3.0 (PROIEL)"),
    "GREEK_DIOSCORIDES": ("new", "dioscorides", "greek_dioscorides", "alphabet", "1st c. CE", "CC BY-SA 4.0 (First1KGreek)"),
    "COPTIC_BOHAIRIC": ("d15", "coptic_bohairic", "coptic_bohairic", "alphabet", "Bohairic NT, c. 4th-9th c.",
                        "CC0 (bible-corpus)"),
    "COPTIC_SAHIDIC": ("d15", "coptic_sahidic", "coptic_sahidic", "alphabet", "4th-5th c.", "CC BY 4.0 (UD Scriptorium)"),
    "ARMENIAN_CLASSICAL": ("d15", "armenian_classical", "armenian_classical", "alphabet", "5th c.",
                           "CC BY-SA 4.0 (UD CAVaL)"),
    "OLD_GEORGIAN": ("d15", "old_georgian", "old_georgian", "alphabet", "5th-11th c.", "CC BY-SA 4.0 (UD Old Georgian GLC)"),
    "OCS": ("d15", "ocs", "ocs", "alphabet", "10th-11th c.", "CC BY-NC-SA 3.0 (PROIEL)"),
    # abugida / syllable-segmented / logographic
    "GEEZ_PHON": ("d15", "geez", "geez", "abugida phonemic", "4th c. onward", "Apache-2.0 repo (ethiopic-bible-data)"),
    "GEEZ_FIDEL": ("d15", "geez__fidel", "geez", "abugida syllable sign", "4th c. onward",
                   "Apache-2.0 repo (ethiopic-bible-data)"),
    "SANSKRIT_VEDIC_PHON": ("d15", "sanskrit_vedic", "sanskrit_vedic", "abugida phonemic (IAST)", "antiquity",
                            "CC BY-SA 4.0 (UD Vedic)"),
    "SANSKRIT_VEDIC_AKSHARA": ("d15", "sanskrit_vedic__akshara", "sanskrit_vedic", "akshara", "antiquity",
                               "CC BY-SA 4.0 (UD Vedic)"),
    "SANSKRIT_CARAKA_PHON": ("new", "caraka_phon", "sanskrit_caraka", "abugida phonemic (IAST)",
                             "before c. 4th c. CE (redaction)", "CC BY-SA 3.0 (SARIT)"),
    "SANSKRIT_CARAKA_AKSHARA": ("new", "caraka_akshara", "sanskrit_caraka", "akshara", "before c. 4th c. CE (redaction)",
                                "CC BY-SA 3.0 (SARIT)"),
    "TIBETAN_CLASSICAL": ("d15", "tibetan_classical", "tibetan_classical", "abugida (orthographic letters)", "9th c.",
                          "no licence file; statistics only"),
    "CHINESE_PINYIN": ("d15", "chinese_classical", "chinese_classical", "logographic -> pinyin + tone", "antiquity",
                       "CC BY-SA 4.0 (UD Kyoto)"),
    "CHINESE_HANZI": ("d15", "chinese_classical__hanzi", "chinese_classical", "logographic (character units)", "antiquity",
                      "CC BY-SA 4.0 (UD Kyoto)"),
    "AKKADIAN": ("d15", "akkadian", "akkadian", "cuneiform (normalized transcription)", "antiquity",
                 "CC BY-SA 4.0 (UD RIAO)"),
}
PRIMARY = {  # one primary representation per source text (family) -> NC-SHUF, own-half PC, family identification
    "arabic_quran": "ARABIC_QURAN_VOC", "arabic_qanun": "ARABIC_QANUN_ABJAD", "hebrew_biblical": "HEBREW_BIB_VOC",
    "syriac_peshitta": "SYRIAC_PESHITTA_ABJAD", "persian_shahnameh": "PERSIAN_SHAHNAMEH_ABJAD", "greek_nt": "GREEK_NT",
    "greek_dioscorides": "GREEK_DIOSCORIDES", "coptic_bohairic": "COPTIC_BOHAIRIC", "coptic_sahidic": "COPTIC_SAHIDIC",
    "armenian_classical": "ARMENIAN_CLASSICAL", "old_georgian": "OLD_GEORGIAN", "ocs": "OCS", "geez": "GEEZ_PHON",
    "sanskrit_vedic": "SANSKRIT_VEDIC_PHON", "sanskrit_caraka": "SANSKRIT_CARAKA_PHON",
    "tibetan_classical": "TIBETAN_CLASSICAL", "chinese_classical": "CHINESE_PINYIN", "akkadian": "AKKADIAN"}
SCRIPT_PAIRS = [("ARABIC_QURAN_ABJAD", "ARABIC_QURAN_VOC"), ("HEBREW_BIB_ABJAD", "HEBREW_BIB_VOC"),
                ("SANSKRIT_VEDIC_AKSHARA", "SANSKRIT_VEDIC_PHON"), ("SANSKRIT_CARAKA_AKSHARA", "SANSKRIT_CARAKA_PHON")]
REPORTED_PAIRS = [("GEEZ_FIDEL", "GEEZ_PHON"), ("CHINESE_HANZI", "CHINESE_PINYIN")]


# ------------------------------------------------------------------ new texts
def build_qanun():
    """OpenITI mARkdown: header dropped; heading lines (### ...) dropped; page markers (PageV..P..), milestones (ms####),
    line-continuation marks (~~) and leading '#' removed.  Units: arabic_abjad (consonant text as written; any
    harakat present in the edition are dropped)."""
    txt = (RAW / "qanun/0428IbnSina.QanunFiTibb.Shamela0010706-ara1.completed").read_text(encoding="utf-8")
    txt = txt.split("#META#Header#End#", 1)[1]
    words = []
    for line in txt.splitlines():
        if line.startswith("###") or line.startswith("# Page") or not line.strip():
            continue
        line = re.sub(r"PageV\d+P\d+|ms\d+", " ", line).replace("~~", " ").lstrip("#")
        for w in line.split():
            u = RZ.arabic_abjad(w)
            if u:
                words.append(u)
    return words


def _itertext_skip(el, skip):
    if el.tag.split("}")[-1] in skip:
        if el.tail:
            yield el.tail
        return
    if el.text:
        yield el.text
    for c in el:
        yield from _itertext_skip(c, skip)
    if el.tail:
        yield el.tail


def build_dioscorides():
    """First1KGreek TEI: text of <p> inside the edition div; <note>, <head>, <del>, <gap> skipped.  Units: `greek`
    (base letters; accents and breathings stripped; final sigma folded).  Words with digits are dropped."""
    root = ET.parse(RAW / "dioscorides/tlg0656.tlg001.1st1K-grc1.xml").getroot()
    ns = "{http://www.tei-c.org/ns/1.0}"
    body = root.find(f".//{ns}body")
    words = []
    for p in body.iter(f"{ns}p"):
        s = "".join(_itertext_skip(p, {"note", "head", "del", "gap"}))
        s = s.replace("\u1fbd", " ").replace("\u2019", " ").replace("'", " ")
        for w in re.split(r"[\s,.;:·\u0387\u037e()\[\]—–\-]+", s):
            u = RZ.greek(w) if w else []
            if u:
                words.append(u)
    return words


def build_caraka(scheme):
    """SARIT TEI (IAST): text of <l>, <p>, <trailer> in the body; <label>, <note>, <rdg> skipped (lemma kept).
    Dandas and punctuation are separators.  Units: iast_phonemic or iast_syllabic (akshara)."""
    root = ET.parse(RAW / "caraka/carakasamhita.xml").getroot()
    ns = "{http://www.tei-c.org/ns/1.0}"
    body = root.find(f".//{ns}body")
    fn = RZ.iast_phonemic if scheme == "phon" else RZ.iast_syllabic
    words = []
    for el in body.iter():
        if el.tag.split("}")[-1] not in ("l", "p", "trailer", "head"):
            continue
        s = "".join(_itertext_skip(el, {"label", "note", "rdg"}))
        # avoid double counting nested containers: only leaf-level text containers
        if any(c.tag.split("}")[-1] in ("l", "p") for c in el):
            continue
        for w in re.split(r"[\s/|,.;:()\[\]'\"\-—–?!0-9]+", s):
            u = fn(w) if w else []
            if u:
                words.append(u)
    return words


NEW = {"qanun": build_qanun, "dioscorides": build_dioscorides,
       "caraka_phon": lambda: build_caraka("phon"), "caraka_akshara": lambda: build_caraka("akshara")}


def cached(key):
    CORP.mkdir(parents=True, exist_ok=True)
    p = CORP / f"{key}.json.gz"
    if p.exists():
        return json.load(gzip.open(p, "rt"))
    obj = NEW[key]()
    json.dump(obj, gzip.open(p, "wt"))
    return obj


def load(name):
    src, key = CORPORA[name][0], CORPORA[name][1]
    if src == "d15":
        return [list(w) for w in json.load(open(D15 / f"{key}.json"))]
    return [list(w) for w in cached(key)]


def meta(name):
    s, k, fam, typ, date, lic = CORPORA[name]
    return {"source": "data15/corpora/%s.json" % k if s == "d15" else "data165 (%s)" % k, "family": fam,
            "script_type": typ, "date": date, "licence": lic}
