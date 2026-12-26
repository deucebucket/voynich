"""Romanization schemes.  A scheme is fn(raw_word) -> list of units (strings); a unit
is one glyph for every statistic.  An empty list drops the word.

Principles (the same for every language)
  * lowercase; anything that is not a letter (punctuation, digits, editorial signs) is
    dropped; a word containing a digit is dropped whole;
  * ALPHABETS are taken letter for letter (a 1:1 relabelling of a romanization: the
    statistics do not depend on the labels).  Diacritics that mark a different phoneme
    stay part of the letter (`latin`); accents, breathings, titla and other editorial
    marks are stripped (`letters_bare`);
  * ABJADS have two schemes where the source is pointed: `*_vocalized` writes the short
    vowels as units (phonemic-ish, the primary), `*_abjad` is the consonant text as
    normally written.  Unpointed sources (Syriac, Persian) only have the abjad scheme;
  * ABUGIDAS (Ethiopic, Brahmic, IAST Sanskrit) are split into consonant and vowel units
    (primary); the alternate keeps one unit per written syllable sign (`*_syllabic`);
  * Hangul is split into jamo (primary) or kept as syllable blocks (alternate);
  * Classical Chinese is written in pinyin letters plus a tone unit from the Unihan
    kMandarin reading (primary; anachronistic, see report) or kept as one unit per
    character (alternate).
The scheme used for each corpus is recorded in data15/manifest15.json."""
import re
import unicodedata as ud

_DIGIT = re.compile(r"\d")


def _clean(word):
    return "" if _DIGIT.search(word) else word.replace("‌", "").replace("‍", "").replace("ـ", "")


def letters_bare(word):
    """One unit per base letter; all combining marks stripped."""
    w = ud.normalize("NFD", _clean(word).lower())
    return [c for c in w if ud.category(c)[0] == "L" and ud.category(c) != "Lm"]


def latin(word):
    """One unit per letter together with its diacritics (NFC cluster): phonemic
    distinctions written with diacritics are kept (š, ö, þ, ā ...)."""
    w = ud.normalize("NFD", _clean(word).lower())
    out = []
    for c in w:
        cat = ud.category(c)
        if cat[0] == "L" and cat != "Lm":
            out.append(c)
        elif cat == "Mn" and out:
            out[-1] += c
    return [ud.normalize("NFC", u) for u in out]


def turkish(word):
    return latin(word.replace("İ", "i").replace("I", "ı"))


def greek(word):
    return ["σ" if c == "ς" else c for c in letters_bare(word) if "Ͱ" <= c <= "Ͽ"]


_GREEK_DIGRAPH = {"θ": ["t", "h"], "φ": ["p", "h"], "χ": ["c", "h"], "ψ": ["p", "s"], "ξ": ["k", "s"]}


def greek_digraph(word):
    """Alternate: Latin-style transliteration in which θ φ χ ψ ξ become two units."""
    out = []
    for c in greek(word):
        out += _GREEK_DIGRAPH.get(c, [c])
    return out


def cyrillic_old(word):
    """OCS / Old East Slavic: marks (titla, accents) stripped, the digraph оу -> ѹ."""
    u = [c for c in letters_bare(word)]
    out = []
    for c in u:
        if c == "у" and out and out[-1] == "о":
            out[-1] = "ѹ"
        else:
            out.append(c)
    return out


def cyrillic_modern(word):
    """Modern Cyrillic (Mongolian): NFC letters; a word with any non-Cyrillic letter is
    dropped (foreign-script insertions in encyclopedia text)."""
    w = ud.normalize("NFC", _clean(word).lower())
    u = [c for c in w if c.isalpha()]
    return u if u and all("\u0400" <= c <= "\u04ff" for c in u) else []


# ------------------------------------------------------------------ Arabic script
_AR_VOW = {"َ": ["a"], "ُ": ["u"], "ِ": ["i"], "ً": ["a", "n"],
           "ٌ": ["u", "n"], "ٍ": ["i", "n"], "ٰ": ["ا"]}
_AR_NORM = {"أ": "ء", "إ": "ء", "ؤ": "ء", "ئ": "ء", "ٱ": "ا", "ى": "ا"}


def arabic_vocalized(word):
    out, last_c = [], None
    for c in _clean(word):
        if c in _AR_VOW:
            out += _AR_VOW[c]
        elif c == "ّ":                      # shadda: double the last consonant
            if last_c is not None:
                out.insert(last_c, out[last_c])
        elif c == "آ":
            out += ["ء", "ا"]
            last_c = len(out) - 1
        elif ud.category(c) == "Lo":
            out.append(_AR_NORM.get(c, c))
            last_c = len(out) - 1
    return out


def arabic_abjad(word):
    return [_AR_NORM.get(c, c) for c in _clean(word) if ud.category(c) == "Lo"]


def uyghur(word):
    """Uyghur Arabic script is a full alphabet; the hamza carrier ئ is not a sound."""
    return [c for c in _clean(word) if ud.category(c) == "Lo" and c != "ئ"]


# ------------------------------------------------------------------ Hebrew
_HE_FINAL = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}
_HE_VOW = {"ְ": "ə", "ֱ": "e", "ֲ": "a", "ֳ": "o", "ִ": "i", "ֵ": "ē",
           "ֶ": "e", "ַ": "a", "ָ": "ā", "ֹ": "o", "ֺ": "o", "ֻ": "u"}


def hebrew_abjad(word):
    return [_HE_FINAL.get(c, c) for c in _clean(word) if "א" <= c <= "ת"]


def hebrew_vocalized(word):
    out = []
    for c in _clean(word):
        if "א" <= c <= "ת":
            out.append(_HE_FINAL.get(c, c))
        elif c in _HE_VOW:
            out.append(_HE_VOW[c])
        elif c == "ּ" and out and out[-1] == "ו":   # shuruk
            out[-1] = "u"
        elif c == "ׁ" and out:                       # shin dot
            out[-1] = "š"
        elif c == "ׂ" and out:                       # sin dot
            out[-1] = "ś"
    return out


# ------------------------------------------------------------------ Ethiopic
_ETH_V = ["ä", "u", "i", "a", "e", None, "o", "wa"]


def ethiopic_phonemic(word):
    """Fidel sign -> consonant unit (labelled by its first-order sign) + vowel unit by
    order.  The sixth order (consonant alone or with ə) is written as the bare consonant."""
    out = []
    for c in _clean(word):
        cp = ord(c)
        if 0x1200 <= cp <= 0x135A and ud.category(c) == "Lo":
            k, o = divmod(cp - 0x1200, 8)
            out.append(chr(0x1200 + 8 * k))
            if _ETH_V[o]:
                out.append(_ETH_V[o])
    return out


def ethiopic_syllabic(word):
    return [c for c in _clean(word) if 0x1200 <= ord(c) <= 0x135A and ud.category(c) == "Lo"]


# ------------------------------------------------------------------ Brahmic scripts
def brahmic_phonemic(word):
    """Generic abugida reader driven by Unicode character names: consonant letters carry
    an inherent 'a' unless a vowel sign or virama follows.  (Hindi schwa deletion is not
    modelled.)"""
    out, pending = [], False            # pending: last consonant still has its inherent a
    for c in _clean(word):
        name = ud.name(c, "")
        if " VOWEL SIGN " in name:
            v = name.rsplit(" ", 1)[1].lower()
            if pending:
                pending = False
            out.append("v_" + v)
        elif "VIRAMA" in name or name.endswith("SIGN PULLI"):
            pending = False
        elif " LETTER " in name:
            if pending:
                out.append("v_a")
            x = name.rsplit(" ", 1)[1].lower()
            if x[0] in "aeiou" or x.startswith("vocalic"):
                out.append("v_" + x)
                pending = False
            else:
                out.append(x[:-1] if x.endswith("a") and len(x) > 1 else x)
                pending = True
        elif "ANUSVARA" in name or "VISARGA" in name or "CANDRABINDU" in name:
            if pending:
                out.append("v_a")
                pending = False
            out.append(name.rsplit(" ", 1)[1].lower())
    if pending:
        out.append("v_a")
    return out


_IAST = re.compile(r"kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|ai|au|.", re.S)
_IAST_V = set("aāiīuūṛṝḷeo") | {"ai", "au"}


def iast_phonemic(word):
    w = ud.normalize("NFC", _clean(word).lower())
    return [m for m in _IAST.findall(w) if ud.category(m[0])[0] == "L"]


def iast_syllabic(word):
    """Alternate: one unit per akshara (consonant cluster + vowel + anusvara/visarga), the
    unit of the native script."""
    out, cur, has_v = [], "", False
    for p in iast_phonemic(word):
        if p in _IAST_V:
            if has_v:
                out.append(cur)
                cur = ""
            cur += p
            has_v = True
        elif p in ("ṃ", "ḥ", "ṁ") and has_v:
            cur += p
        else:
            if has_v:
                out.append(cur)
                cur, has_v = "", False
            cur += p
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ Tibetan
def tibetan(word):
    """Orthographic letters: base and subjoined consonants one unit each, vowel signs one
    unit each; the inherent a is not written (as in the script).  Tsheg is dropped."""
    out = []
    for c in _clean(word):
        cp = ord(c)
        if 0x0F40 <= cp <= 0x0F6C:
            out.append(c)
        elif 0x0F90 <= cp <= 0x0FBC:
            out.append(chr(cp - 0x50))
        elif 0x0F71 <= cp <= 0x0F7D:
            out.append(c)
    return out


def tibetan_syllables(word):
    """Alternate spacing: each tsheg-delimited syllable is its own word."""
    return [u for u in (tibetan(s) for s in word.split("་")) if u]


# ------------------------------------------------------------------ Hangul
_L = "g kk n d tt r m b pp s ss _ j jj ch k t p h".split()
_V = "a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i".split()
_T = "_ g kk gs n nj nh d l lg lm lb ls lt lp lh m b bs s ss ng j ch k t p h".split()


def hangul_jamo(word):
    out = []
    for c in _clean(word):
        s = ord(c) - 0xAC00
        if 0 <= s < 11172:
            l, v, t = s // 588, (s % 588) // 28, s % 28
            if _L[l] != "_":
                out.append(_L[l])
            out.append("v_" + _V[v])
            if t:
                out.append("f_" + _T[t])
    return out


def hangul_syllabic(word):
    return [c for c in _clean(word) if 0 <= ord(c) - 0xAC00 < 11172]


# ------------------------------------------------------------------ Chinese
_TONE = {"̄": "T1", "́": "T2", "̌": "T3", "̀": "T4"}


def make_pinyin(table):
    def pinyin(word):
        out = []
        for ch in word:
            r = table.get(ch)
            if r is None:
                return []                      # a character with no reading drops the word
            tone = "T5"
            for c in ud.normalize("NFD", r.lower()):
                if c in _TONE:
                    tone = _TONE[c]
                elif c == "̈" and out:
                    out[-1] = "ü"
                elif c.isalpha():
                    out.append(c)
            out.append(tone)
        return out
    return pinyin


def hanzi(word):
    return [c for c in word if ud.category(c) == "Lo"]


# ------------------------------------------------------------------ Vietnamese
_VI_TONE = {"̀": "T`", "́": "T'", "̃": "T~", "̉": "T?", "̣": "T."}


def vietnamese(word):
    """Letters keep their quality marks (â ă ê ô ơ ư đ); the tone is one unit at the end
    of the syllable."""
    out, tone = [], None
    for c in ud.normalize("NFD", _clean(word).lower()):
        if c in _VI_TONE:
            tone = _VI_TONE[c]
        elif ud.category(c)[0] == "L":
            out.append(c)
        elif ud.category(c) == "Mn" and out:
            out[-1] = ud.normalize("NFC", out[-1] + c)
    return out + ([tone] if tone and out else [])


# ------------------------------------------------------------------ vowels (for abjad transform)
_VOWEL_BASE = set("aeiouyəæøœıɛɔ" "αεηιουω" "аеиоуыэюяѣѫѧѩѭѹъьꙑіѵєꙗ" "աեէըիոօ" "აეიოუ" "ⲁⲉⲏⲓⲟⲩⲱ" "ийөүё")


def is_vowel(unit):
    if unit.startswith("v_") or unit in ("wa",):
        return True
    if unit.startswith(("T", "f_")):
        return False
    b = ud.normalize("NFD", unit)[0]
    return b in _VOWEL_BASE or 0x0F71 <= ord(b) <= 0x0F7D
