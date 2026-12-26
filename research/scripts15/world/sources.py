"""Catalogue of sources.  Each entry: key -> dict(kind, urls, licence, note).

kind  'ud'     Universal Dependencies treebank (repo, file prefix); files train/dev/test
      'bible'  christos-c/bible-corpus XML (CC0 per the corpus README)
      'url'    explicit list of (filename, url)
Licences are as stated by the source at download time (UD README metadata, corpus
README).  Downloads are data only; nothing downloaded is executed."""

UD_RAW = "https://raw.githubusercontent.com/UniversalDependencies/{repo}/master/{file}"
BIBLE_RAW = "https://raw.githubusercontent.com/christos-c/bible-corpus/master/bibles/{file}"


def ud(repo, prefix, licence, parts=("train", "dev", "test")):
    return {"kind": "ud", "repo": repo, "prefix": prefix, "parts": parts, "licence": licence}


def bible(file):
    return {"kind": "bible", "file": file,
            "licence": "CC0-1.0 (christos-c/bible-corpus, Christodoulopoulos & Steedman 2015)"}


from urllib.parse import quote  # noqa: E402

MN_TITLES = [quote(t) for t in (
    "Монгол Улс", "Чингис хаан", "Монголын түүх", "Улаанбаатар", "Монголын эзэнт гүрэн", "Хүннү",
    "Монгол хэл", "Буддын шашин", "Дэлхийн хоёрдугаар дайн", "Орос", "Хятад", "Монголчууд",
    "Юань улс", "Хубилай хаан", "Богд хаант Монгол Улс", "Бүгд Найрамдах Монгол Ард Улс",
    "Говь", "Нар", "Дэлхий", "Ислам", "Христийн шашин", "Түүх", "Шинжлэх ухаан", "Япон", "Энэтхэг",
    "Монголын нууц товчоо", "Алтан Орд", "Өгэдэй хаан", "Манж Чин улс", "Түрэг")]

SOURCES = {
    # ---- UD ancient / historical treebanks
    "UD_Classical_Chinese-Kyoto": ud("UD_Classical_Chinese-Kyoto", "lzh_kyoto", "CC BY-SA 4.0", ("test", "dev")),
    "UD_Ancient_Greek-PROIEL": ud("UD_Ancient_Greek-PROIEL", "grc_proiel", "CC BY-NC-SA 3.0"),
    "UD_Gothic-PROIEL": ud("UD_Gothic-PROIEL", "got_proiel", "CC BY-NC-SA 3.0"),
    "UD_Old_Church_Slavonic-PROIEL": ud("UD_Old_Church_Slavonic-PROIEL", "cu_proiel", "CC BY-NC-SA 3.0"),
    "UD_Old_East_Slavic-TOROT": ud("UD_Old_East_Slavic-TOROT", "orv_torot", "CC BY-NC-SA 3.0", ("test", "dev")),
    "UD_Coptic-Scriptorium": ud("UD_Coptic-Scriptorium", "cop_scriptorium", "CC BY 4.0"),
    "UD_Ancient_Hebrew-PTNK": ud("UD_Ancient_Hebrew-PTNK", "hbo_ptnk", "CC BY-SA 4.0"),
    "UD_Sanskrit-Vedic": ud("UD_Sanskrit-Vedic", "sa_vedic", "CC BY-SA 4.0", ("test", "dev")),
    "UD_Old_French-PROFITEROLE": ud("UD_Old_French-PROFITEROLE", "fro_profiterole", "CC BY-NC-SA 3.0", ("test", "dev")),
    "UD_Akkadian-RIAO": ud("UD_Akkadian-RIAO", "akk_riao", "CC BY-SA 4.0", ("test",)),
    "UD_Old_Irish-DipSGG": ud("UD_Old_Irish-DipSGG", "sga_dipsgg", "CC BY-SA 4.0", ("test",)),
    "UD_Old_Irish-DipWBG": ud("UD_Old_Irish-DipWBG", "sga_dipwbg", "CC BY-SA 4.0", ("test",)),
    "UD_Classical_Armenian-CAVaL": ud("UD_Classical_Armenian-CAVaL", "xcl_caval", "CC BY-SA 4.0"),
    "UD_Old_Turkish-Clausal": ud("UD_Old_Turkish-Clausal", "otk_clausal", "CC BY-SA 4.0", ("test",)),
    "UD_Ottoman_Turkish-BOUN": ud("UD_Ottoman_Turkish-BOUN", "ota_boun", "CC BY-NC-SA 4.0"),
    "UD_Uyghur-UDT": ud("UD_Uyghur-UDT", "ug_udt", "CC BY-SA 4.0"),
    "UD_Georgian-GLC": ud("UD_Georgian-GLC", "ka_glc", "CC BY-SA 4.0"),
    "UD_Old_Georgian-GLC": ud("UD_Old_Georgian-GLC", "oge_glc", "unknown (probe)"),
    "UD_Buryat-BDT": ud("UD_Buryat-BDT", "bxr_bdt", "CC BY-SA 4.0", ("test", "train")),
    "UD_Icelandic-IcePaHC": ud("UD_Icelandic-IcePaHC", "is_icepahc", "CC BY-SA 4.0", ("dev", "test")),
    "UD_Old_English-Cairo": ud("UD_Old_English-Cairo", "ang_cairo", "CC BY-SA 4.0", ("test",)),
    "UD_Hittite-HitTB": ud("UD_Hittite-HitTB", "hit_hittb", "CC BY-SA 4.0", ("test",)),
    "UD_Middle_High_German-ReM": ud("UD_Middle_High_German-ReM", "gmh_rem", "unknown (probe)", ("test",)),
    "UD_Old_Provencal-CorAG": ud("UD_Old_Provencal-CorAG", "pro_corag", "unknown (probe)", ("test",)),
    "UD_Tamil-TTB": ud("UD_Tamil-TTB", "ta_ttb", "CC BY-NC-SA 3.0"),
    "UD_Amharic-ATT": ud("UD_Amharic-ATT", "am_att", "CC BY-SA 4.0", ("test",)),
    "UD_Geez-TDT": ud("UD_Geez-TDT", "gez_tdt", "unknown (probe)", ("test",)),
    "UD_Mongolian-MUST": ud("UD_Mongolian-MUST", "mn_must", "unknown (probe)", ("test",)),
    "UD_Tibetan-TDT": ud("UD_Tibetan-TDT", "bo_tdt", "unknown (probe)", ("test",)),
    "UD_Hungarian-Szeged": ud("UD_Hungarian-Szeged", "hu_szeged", "CC BY-NC-SA 3.0"),
    "UD_Basque-BDT": ud("UD_Basque-BDT", "eu_bdt", "CC BY-NC-SA 3.0", ("test", "dev")),
    # ---- bible-corpus (CC0)
    **{f"bible_{k}": bible(f) for k, f in {
        "romani": "Romani-NT.xml", "syriac": "Syriac-NT.xml", "armenian": "Armenian-PART.xml",
        "coptic": "Coptic-NT.xml", "farsi": "Farsi.xml", "turkish": "Turkish.xml",
        "hungarian": "Hungarian.xml", "basque": "Basque-NT.xml", "czech": "Czech.xml",
        "nahuatl": "Nahuatl-NT.xml", "amharic": "Amharic.xml", "kannada": "Kannada.xml",
        "korean": "Korean.xml", "vietnamese": "Vietnamese.xml", "german": "German.xml",
        "icelandic": "Icelandic.xml", "indonesian": "Indonesian.xml", "greek": "Greek.xml",
        "hebrew": "Hebrew.xml", "arabic": "Arabic.xml", "albanian": "Albanian.xml",
        "kabyle": "Kabyle-NT.xml", "somali": "Somali.xml", "hindi": "Hindi.xml",
    }.items()},
    # ---- explicit URLs
    "tanzil_quran": {"kind": "url", "licence": "Tanzil Quran Text, CC BY 3.0 (verbatim copy, attribution to tanzil.net)",
                     "files": [("quran-simple.txt", "https://tanzil.net/pub/download/index.php?quranType=simple&outType=txt-2&agree=true")]},
    "unihan": {"kind": "url", "licence": "Unicode Licence v3 (Unihan database)",
               "files": [("Unihan.zip", "https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip")]},
    "iswoc": {"kind": "url", "licence": "CC BY-NC-SA 3.0 (ISWOC treebank)",
              "files": [(f, f"https://raw.githubusercontent.com/iswoc/iswoc-treebank/master/{f}") for f in (
                  "README.md", "aels.conll", "apt.conll", "chrona.conll", "or.conll", "wscp.conll",
                  "cdc.conll", "eluc.conll", "pcm.conll")]},
    # ---- found by repository search (see REPORT15 for the licence notes)
    "geez_ethiopian_bible": {"kind": "url", "licence": "see LICENSE in source repo cpradmin/ethiopian-bible (text itself is ancient, public domain)",
                             "files": [(f.split("/")[-1], "https://raw.githubusercontent.com/cpradmin/ethiopian-bible/HEAD/" + f)
                                       for f in ("data/geez-complete.md", "LICENSE", "README.md")]},
    "tibetan_classical": {"kind": "url", "licence": "no licence file in tibetan-nlp/classical-tibetan-corpus; used for statistics only, not redistributed",
                          "files": [(f.split("/")[-1], "https://raw.githubusercontent.com/tibetan-nlp/classical-tibetan-corpus/HEAD/" + f)
                                    for f in ("conllu/mdzangs_blun.conllu", "README.md")]},
    "persian_shahnameh": {"kind": "url", "licence": "Ferdowsi, Shahnameh (c. 1010), public-domain text; repo AliNajafi1998/ShahnamehTextGenerating has no licence file",
                          "files": [("shahnameh.txt", "https://raw.githubusercontent.com/AliNajafi1998/ShahnamehTextGenerating/HEAD/shahnameh.txt")]},
    "mongolian_wikipedia": {"kind": "url", "licence": "CC BY-SA 4.0 (mn.wikipedia.org article text via the MediaWiki API)",
                            "files": [(f"mn_{i:02d}.json", "https://mn.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&redirects=1&titles=" + t)
                                      for i, t in enumerate(MN_TITLES)]},
    "geez_ethiopic_bible_data": {"kind": "url", "licence": "repo biniama/ethiopic-bible-data is Apache-2.0; text from ethiopicbible.com (ancient text)",
                                 "files": [(f.split("/")[-1], "https://raw.githubusercontent.com/biniama/ethiopic-bible-data/HEAD/" + f)
                                           for f in ("data/old-testament/01-genesis.json", "data/old-testament/19-psalms.json", "README.md")]},
    "proiel": {"kind": "url", "licence": "CC BY-NC-SA 3.0 (PROIEL treebank)",
               "files": [(f, "https://raw.githubusercontent.com/proiel/proiel-treebank/master/" + f) for f in ("chron.conll", "README.md")]},
}
