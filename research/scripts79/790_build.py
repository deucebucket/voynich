#!/usr/bin/env python3
"""Round 79 corpus build (prereg scripts79/PREREG79_ISOLATING_PROFILE.md).

Romanized corpora -> data79/corpora/<name>.json (list of words, each a list of units; not in git)
and data79/manifest79.json (sources, licences, counts, samples).

Raw inputs (data15/raw/round79/, not in git; fetched 2026-11-21):
  christos-c/bible-corpus bibles/{Chinese,Japanese,Thai,Burmese,Finnish,Ewe-NT}.xml (CC0)
  Unihan.zip (Unicode Character Database, Unihan_Readings.txt: kMandarin, kCantonese)
  yor_readaloud.zip (eBible.org 'yor', Biblica 2017, CC BY-SA 4.0)
  tang_{1,2,3}.json (chinese-poetry/chinese-poetry 全唐诗 poet.tang.{1000,2000,3000}.json)
  kieu_raw.txt (vi.wikisource 'Truyện Kiều', wikitext)
  data15/raw/bible_vietnamese/Vietnamese.xml (round 15 raw, CC0)

Thai and Japanese need PyThaiNLP and pykakasi: run with var/venv79/bin/python (see prereg).
Line-broken texts (Tang poems, Kieu) are built as line lists -> data79/lines/*.json.
"""
import sys, re, json, zipfile, pathlib, unicodedata, collections

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
RAW = BASE / "data15" / "raw" / "round79"
OUT = BASE / "data79"
COR = OUT / "corpora"
LIN = OUT / "lines"
COR.mkdir(parents=True, exist_ok=True)
LIN.mkdir(parents=True, exist_ok=True)
CAP = 30000          # words kept per corpus (the measures use the first 11,000)
NFC = lambda s: unicodedata.normalize("NFC", s)
NFD = lambda s: unicodedata.normalize("NFD", s)
WORD = re.compile(r"[^\W\d_]+", re.UNICODE)
MANIFEST = {}


def verses(xml_path):
    txt = open(xml_path, encoding="utf-8").read()
    for m in re.finditer(r"<seg\s[^>]*>(.*?)</seg>", txt, re.S):
        s = re.sub(r"<[^>]+>", " ", m.group(1)).strip()
        if s:
            yield s


def save(name, words, meta):
    words = [w for w in words if w][:CAP]
    json.dump(words, open(COR / f"{name}.json", "w"), ensure_ascii=False)
    nu = collections.Counter(u for w in words for u in w)
    meta.update({"n_words": len(words), "n_units_types": len(nu),
                 "mean_len": round(sum(len(w) for w in words) / max(1, len(words)), 3),
                 "sample": " ".join("".join(w) for w in words[:14])})
    MANIFEST[name] = meta
    print(name, len(words), meta["mean_len"], meta["sample"][:90], flush=True)


# ------------------------------------------------------------------ Unihan
def unihan():
    z = zipfile.ZipFile(RAW / "Unihan.zip")
    rd = z.read("Unihan_Readings.txt").decode("utf-8")
    man, can = {}, {}
    for line in rd.split("\n"):
        if not line.startswith("U+"):
            continue
        cp, field, val = line.split("\t", 2)
        ch = chr(int(cp[2:], 16))
        if field == "kMandarin":
            man[ch] = val.split()[0]
        elif field == "kCantonese":
            can[ch] = val.split()[0]
    return man, can


TONE_PY = {"̄": "T1", "́": "T2", "̌": "T3", "̀": "T4"}


def pinyin_forms(r):
    """kMandarin reading -> (num units, marks units, plain units)."""
    d = NFD(r.lower())
    tone = None
    base = []
    for c in d:
        if c in TONE_PY:
            tone = TONE_PY[c]
        else:
            base.append(c)
    plain = list(NFC("".join(base)))
    num = plain + ([tone] if tone else [])
    marks = list(NFC(r.lower()))
    return num, marks, plain


def build_chinese(man, can):
    num, marks, plain, jy = [], [], [], []
    miss = collections.Counter()
    for v in verses(RAW / "Chinese.xml"):
        for ch in v:
            if not ("㐀" <= ch <= "鿿" or "豈" <= ch <= "﫿"):
                continue
            if ch in man:
                a, b, c = pinyin_forms(man[ch])
                num.append(a); marks.append(b); plain.append(c)
            else:
                miss["man"] += 1
            if ch in can:
                m = re.fullmatch(r"([a-z]+)([1-6])", can[ch])
                if m:
                    jy.append(list(m.group(1)) + ["T" + m.group(2)])
                else:
                    miss["can_bad"] += 1
            else:
                miss["can"] += 1
        if len(num) >= CAP and len(jy) >= CAP:
            break
    src = "christos-c/bible-corpus Chinese.xml (Chinese Union Version, CC0) + Unihan"
    save("pinyin_bible_num", num, {"group": "ISO", "source": src + " kMandarin (first reading)",
         "form": "letters + final tone unit T1-T4", "missing": dict(miss)})
    save("pinyin_bible_marks", marks, {"group": "ISO", "source": src + " kMandarin", "form": "tone-marked vowel as one letter"})
    save("pinyin_bible_plain", plain, {"group": "ISO", "source": src + " kMandarin", "form": "no tone"})
    save("jyutping_bible", jy, {"group": "ISO", "source": src + " kCantonese (Jyutping, first reading)",
         "form": "letters + final tone unit T1-T6", "note": "Cantonese readings of a Mandarin-register written text"})


def build_classical():
    words = [list(w) for w in json.load(open(BASE / "data15" / "corpora" / "chinese_classical.json"))]
    save("pinyin_classical_num", words, {"group": "ISO", "source": "round 15 corpus chinese_classical (UD_Classical_Chinese-Kyoto, CC BY-SA 4.0)",
         "form": "letters + final tone unit"})


# ------------------------------------------------------------------ Vietnamese
TONE_VI = {"́": "T'", "̀": "T`", "̉": "T?", "̃": "T~", "̣": "T."}


def build_viet():
    tone, marks, plain = [], [], []
    for v in verses(BASE / "data15" / "raw" / "bible_vietnamese" / "Vietnamese.xml"):
        for w in WORD.findall(NFC(v.lower().replace("ð", "đ"))):
            marks.append(list(w))
            d = NFD(w)
            t = None
            base = []
            for c in d:
                if c in TONE_VI:
                    t = TONE_VI[c]
                else:
                    base.append(c)
            tone.append(list(NFC("".join(base))) + ([t] if t else []))
            p = "".join(c for c in d if not unicodedata.combining(c)).replace("đ", "d")
            plain.append(list(p))
        if len(tone) >= CAP:
            break
    src = "data15/raw/bible_vietnamese/Vietnamese.xml (christos-c/bible-corpus, CC0), from Genesis"
    save("viet_tone", tone, {"group": "ISO", "source": src, "form": "vowel-quality letters kept, tone as final unit"})
    save("viet_marks", marks, {"group": "ISO", "source": src, "form": "orthography, precomposed letters"})
    save("viet_plain", plain, {"group": "ISO", "source": src, "form": "all diacritics removed, đ->d"})


# ------------------------------------------------------------------ Thai
def build_thai():
    from pythainlp.tokenize import syllable_tokenize
    from pythainlp.transliterate import romanize
    import pythainlp
    words, n_empty = [], 0
    for v in verses(RAW / "Thai.xml"):
        for chunk in v.split():
            for syl in syllable_tokenize(chunk):
                r = re.sub(r"[^a-z]", "", romanize(syl, engine="royin").lower())
                if r:
                    words.append(list(r))
                else:
                    n_empty += 1
        if len(words) >= CAP:
            break
    save("thai_rtgs", words, {"group": "ISO", "source": "christos-c/bible-corpus Thai.xml (CC0)",
         "form": f"PyThaiNLP {pythainlp.__version__} syllable_tokenize + romanize(royin) (RTGS, no tones)",
         "dropped_empty_syllables": n_empty})


# ------------------------------------------------------------------ Burmese
MY_CONS = "က-အ"
SYL = re.compile(r"((?<!္)[" + MY_CONS + r"](?![်္])|[a-zA-Z0-9ဣဤဥဦဧဩဪဿ၌၍၏၀-၉၊။!-/:-@\[-`{-~\s])")
MY_TAB = {
    "က": "k", "ခ": "hk", "ဂ": "g", "ဃ": "gh", "င": "ng", "စ": "c", "ဆ": "hc", "ဇ": "j", "ဈ": "jh", "ည": "ny",
    "ဉ": "ny", "ဋ": "t", "ဌ": "ht", "ဍ": "d", "ဎ": "dh", "ဏ": "n", "တ": "t", "ထ": "ht", "ဒ": "d", "ဓ": "dh",
    "န": "n", "ပ": "p", "ဖ": "hp", "ဗ": "b", "ဘ": "bh", "မ": "m", "ယ": "y", "ရ": "r", "လ": "l", "ဝ": "w",
    "သ": "s", "ဟ": "h", "ဠ": "l", "အ": "", "ဿ": "ss",
    "ျ": "y", "ြ": "r", "ွ": "w", "ှ": "h",
    "ါ": "a", "ာ": "a", "ိ": "i", "ီ": "i", "ု": "u", "ူ": "u", "ေ": "e", "ဲ": "ai", "ံ": "m",
    "့": ".", "း": ":", "်": "", "္": "",
    "ဣ": "i", "ဤ": "i", "ဥ": "u", "ဦ": "u", "ဧ": "e", "ဩ": "au", "ဪ": "au",
}
MY_VOW = set("ါာိီုူေဲံဣဤဥဦဧဩဪ")


def burmese_syllable(s):
    s = s.replace("ော", "\x01").replace("ေါ", "\x01").replace("ို", "\x02")
    has_vowel = any(c in MY_VOW for c in s) or "\x01" in s or "\x02" in s
    has_asat = "်" in s
    out, tones = [], []
    chars = list(s)
    fin = None
    if has_asat and not has_vowel:
        # inherent vowel before the final consonant (the consonant carrying the asat)
        for i in range(len(chars) - 1, -1, -1):
            if chars[i] == "\u103a" and i > 0 and "\u1000" <= chars[i - 1] <= "\u1021":
                fin = i - 1
                break
    for i, c in enumerate(chars):
        if i == fin:
            out.append("a")
        if c == "\x01":
            out.append("au")
        elif c == "\x02":
            out.append("ui")
        elif c in ".:" or c in "့း":
            tones.append(MY_TAB.get(c, c))
        elif c in MY_TAB:
            out.append(MY_TAB[c])
        else:
            return None
    r = "".join(out)
    if not has_vowel and not has_asat:
        r += "a"
    elif not has_vowel and fin is None:
        r += "a"
    if not r:
        return None
    return list(r) + tones


def build_burmese():
    words, bad = [], 0
    for v in verses(RAW / "Burmese.xml"):
        for syl in SYL.sub(r" \1", v).split():
            if re.fullmatch(r"[၀-၉၊။!-/:-@\[-`{-~a-zA-Z0-9]+", syl):
                continue
            r = burmese_syllable(syl)
            if r:
                words.append(r)
            else:
                bad += 1
        if len(words) >= CAP:
            break
    save("burmese_rom", words, {"group": "ISO", "source": "christos-c/bible-corpus Burmese.xml (CC0)",
         "form": "sylbreak regex (Ye Kyaw Thu) + round-79 MLC-like character table; tone units . and :",
         "dropped_syllables": bad})


# ------------------------------------------------------------------ Yoruba, Ewe, Finnish
def build_yoruba():
    z = zipfile.ZipFile(RAW / "yor_readaloud.zip")
    names = sorted(n for n in z.namelist() if re.match(r"yor_\d{3}_[A-Z0-9]{3}_\d+_read\.txt", n) and not n.startswith("yor_000"))
    tone, plain = [], []
    for n in names:
        for line in z.read(n).decode("utf-8-sig").split("\n"):
            line = line.strip()
            if not line or re.fullmatch(r"[\d.\s]+", line):
                continue
            d = NFD(line.lower())
            for w in re.findall(r"[a-z][a-z̀-ͯ]*", d):
                t_u, p_u = [], []
                for c in w:
                    if c == "̣":
                        if t_u:
                            t_u[-1] = NFC(t_u[-1] + c)
                            p_u[-1] = NFC(p_u[-1] + c)
                    elif c == "́":
                        t_u.append("H")
                    elif c == "̀":
                        t_u.append("L")
                    elif unicodedata.combining(c):
                        continue
                    else:
                        t_u.append(c)
                        p_u.append(c)
                if p_u:
                    tone.append(t_u)
                    plain.append(p_u)
        if len(tone) >= CAP:
            break
    src = "eBible.org yor (Biblica 2017, CC BY-SA 4.0), plain-text chapters from Genesis"
    save("yoruba_tone", tone, {"group": "TON", "source": src, "form": "underdot letters kept, acute/grave as unit H/L after the vowel"})
    save("yoruba_plain", plain, {"group": "TON", "source": src, "form": "tone marks removed"})


def ortho(xml, name, group, src):
    words = []
    for v in verses(RAW / xml):
        for w in WORD.findall(NFC(v.lower())):
            w = "".join(c for c in w if not unicodedata.combining(c))
            if w:
                words.append(list(w))
        if len(words) >= CAP:
            break
    save(name, words, {"group": group, "source": src, "form": "orthographic words, NFC letters"})


# ------------------------------------------------------------------ Japanese morae
SMALL_Y = set("ゃゅょぁぃぅぇぉゎ")


def build_japanese():
    import pykakasi
    kk = pykakasi.kakasi()
    cache = {}

    def rom(m):
        if m not in cache:
            cache[m] = re.sub(r"[^a-z]", "", "".join(x["hepburn"] for x in kk.convert(m)))
        return cache[m]

    words = []
    for v in verses(RAW / "Japanese.xml"):
        hira = "".join(x["hira"] for x in kk.convert(v))
        hira = "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in hira)
        morae = []
        for c in hira:
            if c in SMALL_Y and morae:
                morae[-1] += c
            elif "ぁ" <= c <= "ゖ" or c == "ー":
                morae.append(c)
            else:
                morae.append(None)
        prev = None
        for m in morae:
            if m is None:
                prev = None
                continue
            if m == "っ":
                r = "q"
            elif m == "ん":
                r = "n"
            elif m == "ー":
                r = prev[-1] if prev else ""
            else:
                r = rom(m)
            if r:
                words.append(list(r))
                prev = r
        if len(words) >= CAP:
            break
    save("japanese_mora", words, {"group": "SYL", "source": "christos-c/bible-corpus Japanese.xml (CC0)",
         "form": "pykakasi kana readings, split by mora, each mora romanized (Hepburn) as one word"})


def build_pool(name, src_name, group, src):
    words = [list(w) for w in json.load(open(BASE / "data15" / "corpora" / f"{src_name}.json"))]
    save(name, words, {"group": group, "source": src})


def build_bede():
    sys.path.insert(0, str(BASE / "scripts44"))
    sys.path.insert(0, str(BASE / "scripts10"))
    import lm44
    save("latin_bede", lm44._load_words("full:latin_bede"), {"group": "INF", "source": "round 44 latin_bede (data10, Bede HE)"})


# ------------------------------------------------------------------ line-broken texts
def build_lines(man):
    lines = []      # list of {"par": id, "words": [[units]]}
    for i in (1, 2, 3):
        for k, poem in enumerate(json.load(open(RAW / f"tang_{i}.json"))):
            for para in poem.get("paragraphs", []):
                for seg in re.split(r"[，。！？；、：]", para):
                    ws = []
                    for ch in seg:
                        if ch in man:
                            ws.append(pinyin_forms(man[ch])[0])
                    if ws:
                        lines.append({"par": f"t{i}.{k}", "words": ws})
    json.dump(lines, open(LIN / "tang_pinyin.json", "w"), ensure_ascii=False)
    MANIFEST["lines:tang_pinyin"] = {"source": "chinese-poetry/chinese-poetry 全唐诗 poet.tang.1000-3999.json (MIT repo; Tang texts public domain) + Unihan kMandarin",
                                     "form": "pinyin num; each poem a paragraph; a line = text between ，。！？；", "n_lines": len(lines)}
    raw = open(RAW / "kieu_raw.txt", encoding="utf-8").read()
    body = raw[raw.find("<poem>") + 6: raw.find("</poem>") if "</poem>" in raw else None]
    kl = []
    for line in body.split("\n"):
        line = re.sub(r"\{\{[^}]*\}\}", "", line).strip()
        if not line or line.startswith("<") or line.startswith("["):
            continue
        ws = []
        for w in WORD.findall(NFC(line.lower())):
            d = NFD(w)
            t = None
            base = []
            for c in d:
                if c in TONE_VI:
                    t = TONE_VI[c]
                else:
                    base.append(c)
            ws.append(list(NFC("".join(base))) + ([t] if t else []))
        if ws:
            kl.append({"par": "kieu", "words": ws})
    json.dump(kl, open(LIN / "kieu_viet_tone.json", "w"), ensure_ascii=False)
    MANIFEST["lines:kieu_viet_tone"] = {"source": "Nguyễn Du, Truyện Kiều, vi.wikisource (public domain text)",
                                        "form": "viet_tone; each verse line a line; one paragraph per page", "n_lines": len(kl)}
    print("lines", len(lines), len(kl))


if __name__ == "__main__":
    only = set(sys.argv[1:])
    man, can = unihan()
    steps = [("chinese", lambda: build_chinese(man, can)), ("classical", build_classical), ("viet", build_viet),
             ("thai", build_thai), ("burmese", build_burmese), ("yoruba", build_yoruba),
             ("ewe", lambda: ortho("Ewe-NT.xml", "ewe", "TON", "christos-c/bible-corpus Ewe-NT.xml (CC0)")),
             ("finnish", lambda: ortho("Finnish.xml", "finnish", "AGG", "christos-c/bible-corpus Finnish.xml (CC0)")),
             ("turkish", lambda: build_pool("turkish", "turkish_bible", "AGG", "round 15 corpus turkish_bible (christos-c, CC0)")),
             ("bede", build_bede), ("japanese", build_japanese), ("lines", lambda: build_lines(man))]
    mf = OUT / "manifest79.json"
    if mf.exists():
        MANIFEST.update(json.load(open(mf)))
    for name, fn in steps:
        if only and name not in only:
            continue
        fn()
        json.dump(MANIFEST, open(mf, "w"), ensure_ascii=False, indent=1)
