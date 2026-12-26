"""Catalogue of corpora and the builder: raw files -> data15/corpora/<name>.json (a flat
list of words, each a list of units) and data15/manifest15.json.

Catalogue fields
    src      key in world.sources.SOURCES (licence is looked up there) or 'lib10'
    read     callable -> list of raw words (or (words, note))
    scheme   name of the romanization function in world.romanize
    text     what the text is and when it was composed
    period   'period' = the text itself was composed before c. 1450;
             'later'  = a later text of a language that is attested before 1438 (proxy)
    attested when the language is first attested in writing (rough)
    traveller True for the languages of travellers and foreign communities in Europe
              around 1400-1440 (priority list in the brief)
    variant_of  set for an alternate scheme of another corpus (sensitivity analysis; not
                part of the base ranking pool)
"""
import glob
import json

from . import readers as R
from . import romanize as Z
from .paths import DATA, RAW, L
from .sources import SOURCES

CORP = DATA / "corpora"
MAX_WORDS = 80000


def _ud(key, parts=None, sent_ok=None, join=True):
    s = SOURCES[key]
    files = [RAW / key / f"{s['prefix']}-ud-{p}.conllu" for p in (parts or ("train", "dev", "test"))]
    return lambda: R.conllu([f for f in files if f.exists()], sent_ok, join)


def _bible(key):
    return lambda: R.bible(RAW / f"bible_{key}" / SOURCES[f"bible_{key}"]["file"])


def _year_le(limit):
    def ok(sid, src):
        try:
            return int(sid.split(".")[0]) <= limit
        except ValueError:
            return False
    return ok


def _src_has(s):
    return lambda sid, src: s in src


def E(src, read, scheme, text, period, attested, traveller=False, variant_of=None, family=""):
    return dict(src=src, read=read, scheme=scheme, text=text, period=period, attested=attested,
                traveller=traveller, variant_of=variant_of, family=family)


def catalogue():
    C = {}
    # ---- Europe, local
    C["old_french"] = E("UD_Old_French-PROFITEROLE", _ud("UD_Old_French-PROFITEROLE", ("dev", "test")), "latin",
                        "Old French texts, 9th-13th c. (PROFITEROLE)", "period", "9th c.", family="Romance")
    C["old_english"] = E("iswoc", lambda: R.proiel_conll([RAW / "iswoc" / f for f in ("wscp.conll", "apt.conll", "chrona.conll", "or.conll")]),
                         "latin", "West Saxon Gospels, Apollonius, Chronicle A, Orosius (ISWOC)", "period", "7th c.", family="Germanic")
    C["old_norse"] = E("UD_Icelandic-IcePaHC", _ud("UD_Icelandic-IcePaHC", ("test", "dev"), _year_le(1450)), "latin",
                       "Icelandic texts dated 1150-1450 in IcePaHC (normalized spelling)", "period", "12th c.", family="Germanic")
    C["gothic"] = E("UD_Gothic-PROIEL", _ud("UD_Gothic-PROIEL"), "latin", "Wulfila's Bible, 4th c.", "period", "4th c.", family="Germanic")
    C["german_luther"] = E("bible_german", _bible("german"), "latin", "German Bible (Luther tradition), NT", "later", "8th c.", family="Germanic")
    C["ocs"] = E("UD_Old_Church_Slavonic-PROIEL", _ud("UD_Old_Church_Slavonic-PROIEL", ("test", "dev", "train")), "cyrillic_old",
                 "Codex Marianus and other OCS, 10th-11th c.", "period", "9th c.", family="Slavic")
    C["old_east_slavic"] = E("UD_Old_East_Slavic-TOROT", _ud("UD_Old_East_Slavic-TOROT", ("dev", "test")), "cyrillic_old",
                             "Old East Slavic chronicles and texts, 11th-15th c. (TOROT)", "period", "11th c.", family="Slavic")
    C["czech_kralice"] = E("bible_czech", _bible("czech"), "latin", "Czech Bible (Kralice tradition), NT", "later", "13th c.", family="Slavic")
    C["hungarian_bible"] = E("bible_hungarian", _bible("hungarian"), "latin", "Hungarian Bible (Karoli tradition), NT", "later", "12th c.", family="Uralic")
    C["basque_1571"] = E("bible_basque", _bible("basque"), "latin", "Leizarraga's New Testament, 1571", "later", "glosses 10th c.", family="Basque")
    # ---- travellers and foreign communities in Europe c. 1400-1440
    C["romani_nt"] = E("bible_romani", _bible("romani"), "latin", "Romani (Vlax) New Testament, modern", "later",
                       "word lists 16th c.; in Europe by 14th c.", True, family="Indo-Aryan")
    C["hindi_bible"] = E("bible_hindi", _bible("hindi"), "brahmic_phonemic", "Hindi Bible, NT, modern (nearest large Indo-Aryan text to early Romani)",
                         "later", "12th c. (early Hindi)", True, family="Indo-Aryan")
    C["armenian_classical"] = E("UD_Classical_Armenian-CAVaL", _ud("UD_Classical_Armenian-CAVaL", None, lambda sid, src: not sid.startswith("MATT_1.")), "letters_bare",
                                "Classical Armenian, 5th c. texts (CAVaL)", "period", "5th c.", True, family="Armenian")
    C["greek_nt"] = E("UD_Ancient_Greek-PROIEL", _ud("UD_Ancient_Greek-PROIEL", None, lambda sid, src: "New Testament" in src and not src.endswith("Matthew 1")), "greek",
                      "Greek New Testament (koine; the church text in use in 1400)", "period", "antiquity", True, family="Greek")
    C["greek_byzantine"] = E("proiel", lambda: R.proiel_conll([RAW / "proiel" / "chron.conll"]), "greek",
                             "Sphrantzes, Chronicle (Byzantine Greek, events 1401-1477)", "period", "antiquity", True, family="Greek")
    C["greek_herodotus"] = E("UD_Ancient_Greek-PROIEL", _ud("UD_Ancient_Greek-PROIEL", None, _src_has("Histories")), "greek",
                             "Herodotus, Histories (Ionic, 5th c. BC)", "period", "antiquity", family="Greek")
    C["hebrew_biblical"] = E("UD_Ancient_Hebrew-PTNK", _ud("UD_Ancient_Hebrew-PTNK", ("test", "dev", "train")), "hebrew_vocalized",
                             "Masoretic Pentateuch portions (PTNK), pointed", "period", "antiquity", True, family="Semitic")
    C["arabic_quran"] = E("tanzil_quran", lambda: R.quran(RAW / "tanzil_quran" / "quran-simple.txt"), "arabic_vocalized",
                          "Qur'an (Tanzil simple text), vocalized", "period", "7th c.", True, family="Semitic")
    C["syriac_peshitta"] = E("bible_syriac", _bible("syriac"), "arabic_abjad", "Peshitta New Testament, unpointed", "period", "2nd c.", True, family="Semitic")
    C["geez"] = E("geez_ethiopic_bible_data", lambda: R.geez_json([RAW / "geez_ethiopic_bible_data" / f for f in ("01-genesis.json", "19-psalms.json")]),
                  "ethiopic_phonemic", "Ge'ez Genesis and Psalms", "period", "4th c.", True, family="Semitic")
    C["persian_shahnameh"] = E("persian_shahnameh", lambda: R.shahnameh(RAW / "persian_shahnameh" / "shahnameh.txt"), "arabic_abjad",
                               "Ferdowsi, Shahnameh, c. 1010 (verse), Arabic script without short vowels", "period", "9th c. (New Persian)", True, family="Iranian")
    C["turkish_bible"] = E("bible_turkish", _bible("turkish"), "turkish", "Turkish Bible, NT, modern (proxy for Ottoman)", "later", "8th c. (Old Turkic)", True, family="Turkic")
    C["uyghur_ud"] = E("UD_Uyghur-UDT", _ud("UD_Uyghur-UDT"), "uyghur", "Modern Uyghur prose (closest living relative of Chagatai)", "later",
                       "8th c. (Old Turkic)", True, family="Turkic")
    C["mongolian_wiki"] = E("mongolian_wikipedia", lambda: R.wiki_extracts(sorted(glob.glob(str(RAW / "mongolian_wikipedia" / "*.json")))),
                            "cyrillic_modern", "Modern Khalkha Mongolian, encyclopedia articles, Cyrillic", "later", "13th c.", True, family="Mongolic")
    C["coptic_sahidic"] = E("UD_Coptic-Scriptorium", _ud("UD_Coptic-Scriptorium"), "letters_bare",
                            "Sahidic Coptic (Shenoute, Gospels, Apophthegmata), 4th-5th c.; words are bound groups", "period", "2nd c.", True, family="Egyptian")
    C["coptic_bohairic"] = E("bible_coptic", _bible("coptic"), "letters_bare", "Bohairic Coptic New Testament", "period", "2nd c.", True, family="Egyptian")
    C["old_georgian"] = E("UD_Old_Georgian-GLC", _ud("UD_Old_Georgian-GLC"), "letters_bare", "Old Georgian hagiography (GLC), 5th-11th c.", "period", "5th c.", True, family="Kartvelian")
    # ---- further afield
    C["chinese_classical"] = E("UD_Classical_Chinese-Kyoto", _ud("UD_Classical_Chinese-Kyoto", ("test", "dev"), None, False), "pinyin",
                               "Classical Chinese (Analects, Mencius etc.), Mandarin pinyin readings + tone", "period", "antiquity", family="Sinitic")
    C["sanskrit_vedic"] = E("UD_Sanskrit-Vedic", _ud("UD_Sanskrit-Vedic", ("test", "dev")), "iast_phonemic", "Vedic Sanskrit prose and verse", "period", "antiquity", family="Indo-Aryan")
    C["tibetan_classical"] = E("tibetan_classical", lambda: R.conllu([RAW / "tibetan_classical" / "mdzangs_blun.conllu"], None, False), "tibetan",
                               "mDzangs blun (Sutra of the Wise and the Foolish), 9th c. translation; word-segmented", "period", "7th c.", family="Tibeto-Burman")
    C["akkadian"] = E("UD_Akkadian-RIAO", _ud("UD_Akkadian-RIAO", ("test",)), "latin", "Assyrian royal inscriptions, normalized transcription", "period", "antiquity", family="Semitic")
    C["korean_bible"] = E("bible_korean", _bible("korean"), "hangul_jamo", "Korean Bible, modern; jamo", "later", "idu/hyangchal before 1438; Hangul 1443", family="Koreanic")
    C["kannada_bible"] = E("bible_kannada", _bible("kannada"), "brahmic_phonemic", "Kannada Bible, NT, modern", "later", "5th c.", family="Dravidian")
    C["vietnamese_bible"] = E("bible_vietnamese", _bible("vietnamese"), "vietnamese", "Vietnamese Bible, NT, modern Latin script (period script was Chu Nom)", "later", "13th c.", family="Austroasiatic")
    C["malay_indonesian"] = E("bible_indonesian", _bible("indonesian"), "latin", "Indonesian Bible, NT, modern (proxy for Old Malay)", "later", "7th c.", family="Austronesian")
    C["nahuatl_nt"] = E("bible_nahuatl", _bible("nahuatl"), "latin", "Nahuatl New Testament, modern", "later", "alphabetic writing only after 1521", family="Uto-Aztecan")
    C["kabyle_nt"] = E("bible_kabyle", _bible("kabyle"), "latin", "Kabyle (Berber) New Testament, modern", "later", "medieval Berber in Arabic script, 12th c.", family="Berber")
    # ---- alternate schemes (sensitivity)
    alt = lambda base, scheme, note: E(C[base]["src"], C[base]["read"], scheme, C[base]["text"] + " [" + note + "]",
                                       C[base]["period"], C[base]["attested"], C[base]["traveller"], base, C[base]["family"])
    C["arabic_quran__abjad"] = alt("arabic_quran", "arabic_abjad", "consonant text, short vowels unwritten")
    C["hebrew_biblical__abjad"] = alt("hebrew_biblical", "hebrew_abjad", "unpointed consonant text")
    C["geez__fidel"] = alt("geez", "ethiopic_syllabic", "one unit per fidel syllable sign")
    C["sanskrit_vedic__akshara"] = alt("sanskrit_vedic", "iast_syllabic", "one unit per akshara")
    C["chinese_classical__hanzi"] = alt("chinese_classical", "hanzi", "one unit per character")
    C["korean_bible__syllable"] = alt("korean_bible", "hangul_syllabic", "one unit per syllable block")
    C["tibetan_classical__syllable_words"] = alt("tibetan_classical", "tibetan_syllables", "every syllable its own word")
    C["greek_nt__digraph"] = alt("greek_nt", "greek_digraph", "theta phi chi psi xi as two units")
    C["hungarian_bible__folded"] = alt("hungarian_bible", "letters_bare", "diacritics stripped")
    C["czech_kralice__folded"] = alt("czech_kralice", "letters_bare", "diacritics stripped")
    return C


def _scheme(name):
    if name == "pinyin":
        return Z.make_pinyin(R.unihan_mandarin())
    return getattr(Z, name)


def build_all():
    CORP.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, e in catalogue().items():
        raw = e["read"]()
        note = ""
        if isinstance(raw, tuple):
            raw, note = raw
        fn = _scheme(e["scheme"])
        words, dropped = [], 0
        for w in raw:
            u = fn(w)
            if e["scheme"] == "tibetan_syllables":
                words.extend(u)
                continue
            if name == "akkadian" and "x" in w.lower():
                u = []
            if u:
                words.append(u)
            else:
                dropped += 1
            if len(words) >= MAX_WORDS:
                break
        with open(CORP / f"{name}.json", "w", encoding="utf-8") as f:
            json.dump(words, f, ensure_ascii=False)
        units = sorted({x for w in words for x in w})
        manifest[name] = {
            "tokens_available": len(words), "capped_at": MAX_WORDS, "types": len({tuple(w) for w in words}),
            "n_units": len(units), "mean_len": round(sum(map(len, words)) / max(1, len(words)), 3),
            "dropped_nonword_tokens": dropped, "scheme": e["scheme"], "text": e["text"], "part": note,
            "period": e["period"], "attested": e["attested"], "traveller": e["traveller"], "family": e["family"],
            "variant_of": e["variant_of"], "source": e["src"], "licence": SOURCES.get(e["src"], {}).get("licence", "see report"),
            "sample": " ".join("".join(w) for w in words[200:212]),
        }
        print(f"{name:36s} {len(words):6d} tok  {manifest[name]['types']:6d} typ  {len(units):5d} units  len {manifest[name]['mean_len']:.2f}  {manifest[name]['sample'][:70]}", flush=True)
    for name in L.LANGUAGE_CORPORA:               # the four round-10 controls, as they are
        toks = L.load_corpus(name)
        words = [list(t["u"]) for t in toks]
        with open(CORP / f"{name}.json", "w", encoding="utf-8") as f:
            json.dump(words, f, ensure_ascii=False)
        manifest[name] = {"tokens_available": len(words), "types": len({tuple(w) for w in words}),
                          "n_units": len({x for w in words for x in w}), "scheme": "lib10 (a-z, accents folded)",
                          "text": {"latin_bede": "Bede, Historia ecclesiastica (8th c.)", "latin_caesar": "Caesar, De bello Gallico",
                                   "italian_dante": "Dante, Inferno (verse, c. 1320)", "italian_prose": "Boccaccio, Decameron (c. 1350)"}[name],
                          "period": "period", "attested": "antiquity / 10th c.", "traveller": False, "variant_of": None,
                          "family": "Italic/Romance", "source": "lib10 (data10)", "licence": "see REPORT10_FOUNDATION.md",
                          "mean_len": round(sum(map(len, words)) / len(words), 3)}
    with open(DATA / "manifest15.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    return manifest


def load_words(name):
    with open(CORP / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def load_manifest():
    with open(DATA / "manifest15.json", encoding="utf-8") as f:
        return json.load(f)
