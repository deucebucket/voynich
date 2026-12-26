#!/usr/bin/env python3
"""Open-licence text corpora of indigenous languages of the Americas (mostly South America)
for the round-15 language battery.

Sits beside scripts15/world/ and reuses its conventions without changing it:
  * raw downloads go to data15/raw/americas/<key>/ (gitignored with the rest of data15/raw);
  * built corpora go to data15/corpora/<name>.json, in the SAME format the round-15 builder
    writes: a flat JSON list of words, each word a list of units (one unit per letter);
  * romanization is world.romanize.latin plus a glottal-mark variant defined here;
  * data15/manifest15.json is NOT touched (world.build.build_all rewrites it from its own
    catalogue); the Americas manifest is data15/manifest15_americas.json, same field names;
  * data15/AMERICAS_SOURCES.md (URL, licence, date of the text for every corpus) is generated
    from the catalogue and the licence strings parsed from the downloaded files.

Commands
    python3 scripts15/world_americas.py fetch [key ...]    polite sequential download
    python3 scripts15/world_americas.py build              raw -> corpora + manifest + sources doc
    python3 scripts15/world_americas.py all

Rules kept: generic User-Agent, 1 s between requests, a host is dropped after 2 errors of
403/429, nothing is executed, no video or audio is downloaded, no GPU.
Wikipedia parquet is converted to plain text once, at fetch time (needs pyarrow for that step
only); the build step uses the standard library only.
"""
import csv
import io
import json
import pathlib
import re
import sys
import time
import unicodedata as ucd
import urllib.error
import urllib.request
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from world import readers as R  # noqa: E402
from world import romanize as Z  # noqa: E402
from world.paths import BASE, DATA, RAW, USER_AGENT  # noqa: E402

AM = RAW / "americas"
CORP = DATA / "corpora"
MAX_WORDS = 80000
MIN_TOKENS_OK = 20000
SLEEP = 1.0
EBIBLE = "https://ebible.org/Scriptures/{id}_vpl.zip"
UD_RAW = "https://raw.githubusercontent.com/UniversalDependencies/{repo}/master/{file}"
HF_WIKI = "https://huggingface.co/datasets/wikimedia/wikipedia/resolve/main/20231101.{lang}/train-00000-of-00001.parquet"
GASKELL = (BASE / "ledger/sources/naibbe_2025_github/greshko-naibbe-cipher-5145f52/figure_utils/"
           "gaskell_bowern_2022/data/meaningful/texts")
NT_BOOKS = ("MAT", "MRK", "LUK", "JHN", "ACT")      # same passage as world.readers.bible
APOS = set("'’ʼʻʽ‘ꞌˀ`´")


# ------------------------------------------------------------------ romanization
def latin_glottal(word):
    """world.romanize.latin, but an apostrophe-like mark (ejective, glottal stop, aspiration
    in Quechua/Aymara/Maya spellings) is kept: it is attached to the preceding letter as part
    of that letter's unit (k' q' ch' tz' are single glyphs), or is a unit of its own when it
    starts a word.  Digit-bearing words are dropped as in every round-15 scheme."""
    if re.search(r"\d", word):
        return []
    out, pend = [], False
    for c in ucd.normalize("NFD", word.replace("‌", "").replace("‍", "").lower()):
        if c in APOS:
            if out:
                out[-1] += "ʼ"
            else:
                pend = True
            continue
        cat = ucd.category(c)
        if cat[0] == "L" and cat != "Lm":
            out.append(("ʼ" if pend else "") + c)
            pend = False
        elif cat == "Mn" and out:
            out[-1] += c
    return [ucd.normalize("NFC", u) for u in out]


def annals_scheme(word):
    """Gaskell & Bowern's transcription of the Annals of the Cakchiquels writes the hooked
    letters as digits (4 = q-hook, 9 = c-cedilla variant, per the file).  Pure numbers are
    paragraph markers (dropped); inside a word 4 and 9 become two distinct letters."""
    if word.strip(".,;:").isdigit():
        return []
    w = word.replace("4", "ƙ").replace("9", "ʒ")
    return latin_glottal(w)


def latin_strict(word):
    """latin_glottal, and the word is dropped whole if any letter is not Latin script
    (Wikipedia pages carry Chinese, Cyrillic, Arabic names)."""
    if any(c.isalpha() and not ucd.name(c, "").startswith("LATIN") for c in word):
        return []
    return latin_glottal(word)


SCHEMES = {"latin_strict": latin_strict, "latin_glottal": latin_glottal, "annals": annals_scheme, "latin": Z.latin}


# ------------------------------------------------------------------ catalogue
def eb(id_, name, lang, family, region, part="nt", period="modern (translation 1975-2022)"):
    return dict(name=name, kind="ebible", id=id_, lang=lang, family=family, region=region,
                part=part, period=period, scheme="latin_glottal",
                key=f"ebible_{id_}", old=False)


def ud(repo, prefix, name, lang, family, region, period, old=False, text=""):
    return dict(name=name, kind="ud", repo=repo, prefix=prefix, lang=lang, family=family,
                region=region, period=period, scheme="latin_glottal", key=repo, old=old, text=text)


CAT = [
    # ---- UD treebanks (CC BY-SA / CC BY; licence parsed from each README)
    ud("UD_Guarani-OldTuDeT", "gn_oldtudet", "guarani_old_ud", "Old Guarani", "Tupi-Guarani", "S. America",
       "17th c. (Ruiz de Montoya, Tesoro de la lengua guarani, 1639-40)", True, "Old Guarani sentences (TuDeT)"),
    ud("UD_Tupinamba-TuDeT", "tpn_tudet", "tupinamba_ud", "Tupinamba", "Tupi-Guarani", "S. America",
       "16th-17th c. (colonial Jesuit sources, TuDeT)", True, "Tupinamba sentences (TuDeT)"),
    ud("UD_Mbya_Guarani-Thomas", "gun_thomas", "mbya_guarani_thomas_ud", "Mbya Guarani", "Tupi-Guarani",
       "S. America", "modern (Thomas)", False, "Mbya Guarani texts (Thomas)"),
    ud("UD_Guajajara-TuDeT", "gub_tudet", "guajajara_ud", "Guajajara", "Tupi-Guarani", "S. America",
       "modern (TuDeT)", False, "Guajajara sentences (TuDeT)"),
    ud("UD_Karo-TuDeT", "arr_tudet", "karo_ud", "Karo (Arara)", "Ramarama", "S. America", "modern (TuDeT)"),
    ud("UD_Apurina-UFPA", "apu_ufpa", "apurina_ud", "Apurina", "Arawakan", "S. America", "modern (UFPA)"),
    ud("UD_Munduruku-TuDeT", "myu_tudet", "munduruku_ud", "Munduruku", "Munduruku", "S. America", "modern (TuDeT)"),
    ud("UD_Akuntsu-TuDeT", "aqz_tudet", "akuntsu_ud", "Akuntsu", "Tupian", "S. America", "modern (TuDeT)"),
    ud("UD_Kaapor-TuDeT", "urb_tudet", "kaapor_ud", "Ka'apor", "Tupi-Guarani", "S. America", "modern (TuDeT)"),
    ud("UD_Western_Sierra_Puebla_Nahuatl-MesoTree", "nhi_mesotree", "nahuatl_wsp_ud", "Western Sierra Puebla Nahuatl",
       "Uto-Aztecan", "Mesoamerica", "modern (MesoTree)"),
    ud("UD_Highland_Puebla_Nahuatl-ITML", "azz_itml", "nahuatl_highland_puebla_ud", "Highland Puebla Nahuatl",
       "Uto-Aztecan", "Mesoamerica", "modern (ITML)"),
    ud("UD_Kiche-IU", "quc_iu", "kiche_ud", "K'iche'", "Mayan", "Mesoamerica", "modern (Indiana Univ.)"),
    ud("UD_Yupik-SLI", "ess_sli", "yupik_ud", "Central Siberian Yupik", "Eskimo-Aleut", "Arctic (Siberia/Alaska)",
       "modern (SLI)"),
    # ---- Bible translations from eBible.org (Redistributable=True in its catalogue)
    # Quechua
    eb("qub", "quechua_huallaga_nt", "Quechua, Huallaga", "Quechuan", "S. America"),
    eb("qub", "quechua_huallaga_ot", "Quechua, Huallaga", "Quechuan", "S. America", "ot"),
    eb("qveNT", "quechua_apurimac_nt", "Quechua, Eastern Apurimac", "Quechuan", "S. America"),
    eb("quhNT", "quechua_south_bolivian_nt", "Quechua, South Bolivian", "Quechuan", "S. America"),
    eb("qwhNT", "quechua_ancash_huaylas_nt", "Quechua, Huaylas Ancash", "Quechuan", "S. America"),
    eb("qvcNT", "quechua_cajamarca_nt", "Quechua, Cajamarca", "Quechuan", "S. America"),
    eb("qulNT", "quechua_north_bolivian_nt", "Quechua, North Bolivian", "Quechuan", "S. America"),
    eb("qxnNT", "quechua_conchucos_nt", "Quechua, N. Conchucos Ancash", "Quechuan", "S. America"),
    eb("qvwNT", "quechua_huaylla_wanca_nt", "Quechua, Huaylla Wanca", "Quechuan", "S. America"),
    eb("qupNT", "quichua_pastaza_s_nt", "Quichua, Southern Pastaza", "Quechuan", "S. America"),
    eb("qvzNT", "quichua_pastaza_n_nt", "Quichua, Northern Pastaza", "Quechuan", "S. America"),
    # Guarani and Tupi-Guarani
    eb("gun", "guarani_mbya_nt", "Guarani, Mbya", "Tupi-Guarani", "S. America"),
    eb("gun", "guarani_mbya_ot", "Guarani, Mbya", "Tupi-Guarani", "S. America", "ot"),
    eb("gnwNT", "guarani_w_bolivian_nt", "Guarani, Western Bolivian", "Tupi-Guarani", "S. America"),
    eb("guiNT", "guarani_e_bolivian_nt", "Guarani, Eastern Bolivian", "Tupi-Guarani", "S. America"),
    eb("gubBl", "guajajara_nt", "Guajajara", "Tupi-Guarani", "S. America"),
    eb("gubBl", "guajajara_ot", "Guajajara", "Tupi-Guarani", "S. America", "ot"),
    # others, South America
    eb("arnNT", "mapudungun_nt", "Mapudungun", "Mapudungun", "S. America"),
    eb("shpNTpo", "shipibo_conibo_nt", "Shipibo-Konibo", "Panoan", "S. America"),
    eb("jivNT", "shuar_nt", "Shuar", "Jivaroan", "S. America"),
    eb("agr", "aguaruna_nt", "Aguaruna (Awajun)", "Jivaroan", "S. America"),
    eb("agr", "aguaruna_ot", "Aguaruna (Awajun)", "Jivaroan", "S. America", "ot"),
    eb("acuNT", "achuar_nt", "Achuar-Shiwiar", "Jivaroan", "S. America"),
    eb("acuNT", "achuar_ot", "Achuar-Shiwiar", "Jivaroan", "S. America", "ot"),
    eb("cniNT", "ashaninka_nt", "Asháninka", "Arawakan", "S. America"),
    eb("pibNT", "yine_nt", "Yine (Piro)", "Arawakan", "S. America"),
    eb("ameNT", "yanesha_nt", "Yanesha'", "Arawakan", "S. America"),
    eb("tcaNT", "ticuna_nt", "Ticuna", "isolate", "S. America"),
    eb("caxNT", "chiquitano_nt", "Chiquitano", "Chiquitano", "S. America"),
    eb("eseNT", "ese_ejja_nt", "Ese Ejja", "Tacanan", "S. America"),
    eb("boaNT", "bora_nt", "Bora", "Boran", "S. America"),
    eb("cbuNT", "candoshi_nt", "Candoshi-Shapra", "Kandoshi", "S. America"),
    eb("tue", "tuyuca_nt", "Tuyuca", "Tucanoan", "S. America"),
    eb("seyNT", "secoya_nt", "Secoya", "Tucanoan", "S. America"),
    eb("padNT", "paumari_nt", "Paumari", "Arawan", "S. America"),
    eb("yadNT", "yagua_nt", "Yagua", "Peba-Yaguan", "S. America"),
    eb("cofNT", "tsafiki_nt", "Colorado (Tsafiki)", "Barbacoan", "S. America"),
    eb("cubNT", "cubeo_nt", "Cubeo", "Tucanoan", "S. America"),
    eb("plu", "palikur_nt", "Palikur", "Arawakan", "S. America"),
    # Mesoamerica
    eb("azzNT", "nahuatl_highland_puebla_nt", "Nahuatl, Highland Puebla", "Uto-Aztecan", "Mesoamerica"),
    eb("nguNT", "nahuatl_guerrero_nt", "Nahuatl, Guerrero", "Uto-Aztecan", "Mesoamerica"),
    eb("nchBl", "nahuatl_huasteca_central_nt", "Nahuatl, Huasteca Central", "Uto-Aztecan", "Mesoamerica"),
    eb("nchBl", "nahuatl_huasteca_central_ot", "Nahuatl, Huasteca Central", "Uto-Aztecan", "Mesoamerica", "ot"),
    eb("nheNT", "nahuatl_huasteca_oriental_nt", "Nahuatl, Huasteca Oriental", "Uto-Aztecan", "Mesoamerica"),
    eb("nhiNT", "nahuatl_zacatlan_nt", "Nahuatl, Zacatlan-Ahuacatlan", "Uto-Aztecan", "Mesoamerica"),
    eb("nplNT", "nahuatl_se_puebla_nt", "Nahuatl, Southeastern Puebla", "Uto-Aztecan", "Mesoamerica"),
    eb("cakNT", "kaqchikel_nt", "Kaqchikel", "Mayan", "Mesoamerica"),
    eb("quctt", "kiche_nt", "K'iche'", "Mayan", "Mesoamerica"),
    eb("mamNT", "mam_nt", "Mam", "Mayan", "Mesoamerica"),
    eb("kekNT", "qeqchi_nt", "Q'eqchi'", "Mayan", "Mesoamerica"),
    eb("ctu76", "chol_nt", "Chol", "Mayan", "Mesoamerica"),
    eb("tzoNT", "tzotzil_nt", "Tzotzil", "Mayan", "Mesoamerica"),
    eb("mopNT", "mopan_maya_nt", "Mopan Maya", "Mayan", "Mesoamerica"),
    eb("ixlNNT", "ixil_nt", "Ixil", "Mayan", "Mesoamerica"),
    eb("acrNNT", "achi_nt", "Achi", "Mayan", "Mesoamerica"),
    # ---- Axolotl (Nahuatl side only), via the HF mirror whose card says MPL-2.0
    dict(name="nahuatl_axolotl", kind="axolotl", lang="Nahuatl (classical and modern, mixed)", family="Uto-Aztecan",
         region="Mesoamerica", period="mixed: Axolotl compiles classical-era and modern Nahuatl; part is bible-derived",
         scheme="latin_glottal", key="axolotl_hf", old=False),
    # ---- Gaskell & Bowern bundle, already in ledger/sources (read in place)
    dict(name="nahuatl_nican_mopohua", kind="gaskell", file="Historical - Nahuatl - Literary - Nican Mopohua.txt",
         lang="Classical Nahuatl", family="Uto-Aztecan", region="Mesoamerica", period="1649 (Nican Mopohua)",
         scheme="latin_glottal", key="gaskell_nican", old=True),
    dict(name="nahuatl_florentine", kind="gaskell", file="Historical - Nahuatl - Technical - Florentine Codex.txt",
         lang="Classical Nahuatl", family="Uto-Aztecan", region="Mesoamerica", period="c. 1577 (Florentine Codex, extract)",
         scheme="latin_glottal", key="gaskell_florentine", old=True),
    dict(name="yucatec_chilam_balam", kind="gaskell", file="Historical - Mayan (Yucatec) - Technical - Chilam Balam.txt",
         lang="Colonial Yucatec Maya", family="Mayan", region="Mesoamerica", period="17th-18th c. copies (Chilam Balam, extract)",
         scheme="latin_glottal", key="gaskell_chilam", old=True),
    dict(name="kaqchikel_annals", kind="gaskell", file="Historical - Mayan (Kaqchikel) - Literary - Annals of the Cakchiquels.txt",
         lang="Colonial Kaqchikel", family="Mayan", region="Mesoamerica", period="c. 1571-1605 (Annals of the Kaqchikels)",
         scheme="annals", key="gaskell_annals", old=True),
]
WIKI = [dict(name=f"{n}_wikipedia", kind="wiki", wlang=w, lang=lang, family=fam, region=reg,
             period="modern (Wikipedia snapshot 2023-11-01; bot stubs and Spanish loans likely)",
             scheme="latin_strict", key=f"wiki_{w}", old=False)
        for n, w, lang, fam, reg in (("quechua", "qu", "Quechua", "Quechuan", "S. America"),
                                     ("aymara", "ay", "Aymara", "Aymaran", "S. America"),
                                     ("guarani", "gn", "Guarani (Paraguayan)", "Tupi-Guarani", "S. America"),
                                     ("nahuatl", "nah", "Nahuatl", "Uto-Aztecan", "Mesoamerica"))]
CAT += WIKI
BY_KEY = {}
for _e in CAT:
    BY_KEY.setdefault(_e["key"], []).append(_e)


# ------------------------------------------------------------------ fetch
class Net:
    """Sequential polite client: stops using a host after two 403/429 answers."""

    def __init__(self):
        self.bad = {}
        self.log = {}
        self.logp = AM / "fetch_log.json"
        if self.logp.exists():
            self.log = json.loads(self.logp.read_text())

    def get(self, url, dest, timeout=180):
        host = url.split("/")[2]
        if dest.exists() and dest.stat().st_size > 0:
            return "cached"
        if self.bad.get(host, 0) >= 2:
            return "skipped (host blocked)"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                self.bad[host] = self.bad.get(host, 0) + 1
            st = f"http {e.code}"
            self.log[url] = {"status": st, "file": str(dest.relative_to(AM))}
            time.sleep(SLEEP)
            return st
        except Exception as e:
            self.log[url] = {"status": f"error {type(e).__name__}", "file": str(dest.relative_to(AM))}
            return f"error {type(e).__name__}"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        self.log[url] = {"status": "ok", "bytes": len(data), "file": str(dest.relative_to(AM)),
                         "fetched": time.strftime("%Y-%m-%d")}
        time.sleep(SLEEP)
        return "ok"

    def save(self):
        AM.mkdir(parents=True, exist_ok=True)
        self.logp.write_text(json.dumps(self.log, indent=1))


def fetch(only=None):
    net = Net()
    for key, ents in BY_KEY.items():
        if only and key not in only:
            continue
        e = ents[0]
        d = AM / key
        if e["kind"] == "ebible":
            txt = d / f"{e['id']}_vpl.txt"
            if txt.exists():
                continue
            z = d / f"{e['id']}_vpl.zip"
            st = net.get(EBIBLE.format(id=e["id"]), z)
            if z.exists():
                with zipfile.ZipFile(z) as zf:
                    for n in zf.namelist():
                        if n.endswith(("_vpl.txt", "_about.htm")):
                            (d / n).write_bytes(zf.read(n))
                z.unlink()
        elif e["kind"] == "ud":
            st = net.get(UD_RAW.format(repo=e["repo"], file=f"{e['prefix']}-ud-test.conllu"), d / f"{e['prefix']}-ud-test.conllu")
            net.get(UD_RAW.format(repo=e["repo"], file="README.md"), d / "README.md")
        elif e["kind"] == "wiki":
            txt = d / f"{e['wlang']}wiki.txt"
            if txt.exists():
                continue
            pq = d / f"{e['wlang']}wiki.parquet"
            st = net.get(HF_WIKI.format(lang=e["wlang"]), pq)
            if pq.exists():
                _parquet_to_txt(pq, txt, ["text"])
                pq.unlink()
            net.get("https://huggingface.co/datasets/wikimedia/wikipedia/raw/main/README.md", AM / "wikimedia_README.md")
        elif e["kind"] == "axolotl":
            st = net.get("https://huggingface.co/datasets/somosnlp-hackathon-2022/Axolotl-Spanish-Nahuatl/resolve/main/train.csv",
                         d / "train.csv")
            net.get("https://huggingface.co/datasets/somosnlp-hackathon-2022/Axolotl-Spanish-Nahuatl/raw/main/README.md",
                    d / "README.md")
        else:
            continue
        print(f"{st:24s} {key}", flush=True)
        net.save()
    net.save()


def _parquet_to_txt(pq, txt, cols):
    import pyarrow.parquet as pp          # fetch-time only
    t = pp.read_table(pq, columns=cols).to_pydict()
    with open(txt, "w", encoding="utf-8") as f:
        for v in t[cols[0]]:
            f.write(v.replace("\n", " \n") + "\n")


# ------------------------------------------------------------------ readers
_VPL = re.compile(r"^([A-Z0-9]{3}) (\d+):(\d+)\s+(.*)$")


def read_vpl(path, part):
    """eBible verse-per-line file.  nt = Matthew 2 .. Acts (the passage every bible-derived
    round-15 corpus uses); ot = the Old Testament in file order (Genesis first)."""
    words = []
    for line in open(path, encoding="utf-8"):
        m = _VPL.match(line.rstrip("\n"))
        if not m:
            continue
        b, ch, text = m.group(1), int(m.group(2)), m.group(4)
        if part == "nt":
            ok = b in NT_BOOKS and not (b == "MAT" and ch == 1)
        else:
            ok = b not in NT_BOOKS and b not in ("ROM", "1CO", "2CO", "GAL", "EPH", "PHP", "COL", "1TH", "2TH",
                                                "1TI", "2TI", "TIT", "PHM", "HEB", "JAS", "1PE", "2PE", "1JN",
                                                "2JN", "3JN", "JUD", "REV")
        if ok:
            words += text.split()
        if len(words) > MAX_WORDS * 2:
            break
    label = {"nt": "NT, Matthew 2 - Acts", "ot": "Old Testament, in file order"}[part]
    return words, label


ES = set("de la el los las del que por con una para como más pero sus fue también entre sobre desde "
         "este esta son está años año según donde cuando además durante".split())


def read_text(path, drop_spanish=False):
    """Plain text; short and repeated lines are dropped.  With drop_spanish, lines where at
    least 12% of the words are Spanish function words are dropped too (the small-language
    Wikipedias contain many Spanish passages)."""
    out, seen, nes = [], set(), 0
    for line in open(path, encoding="utf-8", errors="replace"):
        s = line.strip()
        ws = s.split()
        if len(ws) < 4 or s in seen:       # headings, one-word stubs, repeated boilerplate lines
            continue
        seen.add(s)
        if drop_spanish and sum(w.lower().strip(".,;:()") in ES for w in ws) >= 0.12 * len(ws):
            nes += 1
            continue
        out += [w for w in ws if "http" not in w and "www." not in w]
    return out, "plain text, repeated lines removed" + (f", {nes} Spanish-looking lines removed" if drop_spanish else "")


def read_axolotl(path):
    csv.field_size_limit(10 ** 9)
    out, seen = [], set()
    with open(path, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        col = next(c for c in rd.fieldnames if c.lower() in ("nah", "nahuatl", "náhuatl", "nah_text", "nah_txt")) \
            if any(c.lower() in ("nah", "nahuatl", "náhuatl", "nah_text", "nah_txt") for c in rd.fieldnames) \
            else rd.fieldnames[-1]
        for row in rd:
            s = row[col].strip()
            if s and s not in seen:
                seen.add(s)
                out += s.split()
    return out, f"train.csv column '{col}', duplicate sentences removed"


def read_entry(e):
    d = AM / e["key"]
    k = e["kind"]
    if k == "ebible":
        return read_vpl(d / f"{e['id']}_vpl.txt", e["part"])
    if k == "ud":
        p = d / f"{e['prefix']}-ud-test.conllu"
        return R.conllu([p], None, True), "UD test file (the whole treebank)"
    if k == "wiki":
        return read_text(d / f"{e['wlang']}wiki.txt", True)
    if k == "axolotl":
        return read_axolotl(d / "train.csv")
    if k == "gaskell":
        return read_text(GASKELL / e["file"])
    raise ValueError(k)


# ------------------------------------------------------------------ licences
def licence_of(e):
    d = AM / e["key"]
    k = e["kind"]
    if k == "ebible":
        p = d / f"{e['id']}_about.htm"
        if not p.exists():
            return "see eBible.org (file missing)", "", ""
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", p.read_text(encoding="utf-8", errors="replace")))
        url = re.search(r"creativecommons\.org/(licenses|publicdomain)/([a-z\-]+)/?([\d.]*)", t)
        if url:
            lic = f"CC {url.group(2).upper()} {url.group(3)}".strip() + f" (https://creativecommons.org/{url.group(1)}/{url.group(2)}/{url.group(3)})"
        elif re.search(r"Creative Commons Attribution licen[cs]e\s*([\d.]+)", t, re.I):
            lic = "CC BY " + re.search(r"Creative Commons Attribution licen[cs]e\s*([\d.]+?)\.?\s", t, re.I).group(1)
        elif re.search(r"public domain", t, re.I):
            lic = "public domain"
        else:
            lic = "see about file"
        yr = re.search(r"(?:©|copyright)\s*(\d{4})", t, re.I)
        return lic, (yr.group(1) if yr else ""), t[:0]
    if k == "ud":
        p = d / "README.md"
        t = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
        m = re.search(r"^License:\s*(.+)$", t, re.M)
        return (m.group(1).strip() if m else "see repo LICENSE.txt"), "", ""
    if k == "wiki":
        return "CC BY-SA 3.0 and GFDL (Wikimedia text; HF wikimedia/wikipedia card)", "2023-11-01", ""
    if k == "axolotl":
        return ("MPL-2.0 as stated on the HF mirror card; the original Axolotl corpus (UNAM GIL) does not state a "
                "licence there, so treat as uncertain"), "", ""
    if k == "gaskell":
        return ("historical text (pre-1900 sources); redistributed in the Naibbe cipher repository "
                "(its LICENSE covers the code; the bundled texts keep their own status)"), "", ""
    return "unknown", "", ""


def source_url(e):
    k = e["kind"]
    if k == "ebible":
        return f"https://ebible.org/Scriptures/{e['id']}_vpl.zip (details https://ebible.org/find/details.php?id={e['id']})"
    if k == "ud":
        return f"https://github.com/UniversalDependencies/{e['repo']}"
    if k == "wiki":
        return f"https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.{e['wlang']}"
    if k == "axolotl":
        return "https://huggingface.co/datasets/somosnlp-hackathon-2022/Axolotl-Spanish-Nahuatl (original: http://www.corpus.unam.mx/axolotl)"
    if k == "gaskell":
        return ("ledger/sources/naibbe_2025_github/.../gaskell_bowern_2022/data/meaningful/texts/" + e["file"] +
                " (Gaskell & Bowern 2022)")
    return ""


# ------------------------------------------------------------------ build
def build():
    CORP.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for e in CAT:
        try:
            raw, note = read_entry(e)
        except (FileNotFoundError, StopIteration, UnicodeDecodeError):
            print(f"missing raw: {e['name']}")
            continue
        fn = SCHEMES[e["scheme"]]
        words, dropped = [], 0
        for w in raw:
            u = fn(w)
            if u:
                words.append(u)
            else:
                dropped += 1
            if len(words) >= MAX_WORDS:
                break
        if not words:
            print(f"empty: {e['name']}")
            continue
        with open(CORP / f"{e['name']}.json", "w", encoding="utf-8") as f:
            json.dump(words, f, ensure_ascii=False)
        lic, year, _ = licence_of(e)
        units = sorted({x for w in words for x in w})
        n = len(words)
        manifest[e["name"]] = {
            "tokens_available": n, "capped_at": MAX_WORDS, "types": len({tuple(w) for w in words}),
            "n_units": len(units), "mean_len": round(sum(map(len, words)) / n, 3),
            "dropped_nonword_tokens": dropped, "scheme": e["scheme"],
            "text": f"{e['lang']}: " + (e.get("text") or e["kind"]), "part": note, "period": "americas",
            "period_note": e["period"], "attested": e["period"], "traveller": False, "family": e["family"],
            "region": e["region"], "variant_of": None, "source": e["key"], "source_url": source_url(e),
            "licence": lic, "licence_year": year, "oldest_attested": bool(e["old"]),
            "usable": n >= MIN_TOKENS_OK, "sample": " ".join("".join(w) for w in words[200:212]),
        }
        print(f"{e['name']:36s} {n:6d} tok {manifest[e['name']]['types']:6d} typ {len(units):4d} units  "
              f"{manifest[e['name']]['sample'][:60]}", flush=True)
    with open(DATA / "manifest15_americas.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    write_sources_doc(manifest)
    return manifest


NOTES = """
## Not obtained, and why

- **Huarochiri Manuscript (Quechua, 1608):** no public-domain transcription was found online. Wikisource (es, en)
  has none and qu.wikisource does not respond; the archive.org items are the Arguedas / Taylor editions (20th c.
  copyright). Not used.
- **Ollantay (Quechua, 18th c.):** archive.org holds an 1886 edition, but the OCR text is Spanish front matter and
  translation interleaved with the Quechua verse and cannot be separated reliably. Not used.
- **Doctrina Christiana y catecismo (Lima 1584, Spanish/Quechua/Aymara):** public domain scan on archive.org, but the OCR
  mixes three languages in parallel columns. Would be the oldest Quechua and Aymara, but needs manual column
  separation. Not used.
- **Popol Vuh (K'iche', c. 1550s/1701):** no machine-readable K'iche' transcription with a clear open licence was found.
  Not used. There is no old K'iche' text here; modern K'iche' is in `kiche_nt` and `kiche_ud`.
- **Aymara:** eBible.org has no Aymara Bible. Only Wikipedia (`aymara_wikipedia`) is used. AmericasNLP Aymara data is
  GlobalVoices/OPUS plus others and comes with no licence statement.
- **AmericasNLP 2021 shared-task data** (github.com/AmericasNLP/americasnlp2021): the repository states no licence and
  asks users to cite each original source. The Quechua side comes from JW300 (not open). Not used.
- **Llamacha/monolingual-quechua-iic (HF):** Apache-2.0 on the card, but it aggregates web, government and JW-type texts of
  mixed provenance. Not used.
- **Cusco / Ayacucho Quechua and Paraguayan Guarani** are the largest varieties but have no redistributable
  eBible translation; Wikipedia is the only open text used for them.
- **UD_Classical_Nahuatl-FloCo and UD_Puno_Quechua-UIBK** exist as repositories but hold no data files yet
  (README template only). Not usable.
- **UD_Mbya_Guarani-Dooley:** the word forms are withheld in the released file (every token is `_`), so it
  yields no text. Dropped from the catalogue.
- **Mixtec, Zapotec, Otomi, Cherokee, Ojibwe, Navajo:** not requested; eBible has redistributable NTs for the first three
  (Mesoamerica) and bible-corpus for the others. Not built.

## YouTube captions

Not used. Every targeted language that has any open text has a text source, so the brief's condition (only if no text
source exists) was not met. Aymara has only Wikipedia, which is modern and encyclopedic, but a video caption would be
modern transcribed speech of unknown reliability and has no clear licence for reuse. If a YouTube source is ever added,
record the video ID, channel and licence here, use creator-uploaded subtitles only
(`yt-dlp --skip-download --write-subs --sub-langs <lang>`), never auto-captions, and mark it low quality.

## Caveats that apply to the whole set

- Nearly everything is modern (Bible translations 1975-2022, Wikipedia 2023, UD fieldwork texts). The only pre-1700 material
  is the four Gaskell & Bowern extracts (Nican Mopohua 1649, Florentine Codex c. 1577, Chilam Balam, Annals of the
  Kaqchikels c. 1571-1605), the Old Guarani and Tupinamba UD treebanks (colonial grammar-book sentences) and each is short
  or spelled in a Spanish-based colonial orthography.
- eBible.org translations carry a Wycliffe copyright and a Creative Commons licence stated in the `_about.htm` of each
  download (typically BY-NC-ND 3.0 or BY-SA); the downloads are used here only to compute statistics, the raw files stay
  gitignored.
- Bible translations from Spanish or Greek are translationese; the New Testament extract is the same passage in every
  language, so comparisons between them are like for like.
- Wikipedia in these languages contains many bot-written stubs and Spanish proper names and loans.
- Orthographies differ (ejectives, saltillo, tone marks). `latin_glottal` keeps an apostrophe-like mark as part of the
  preceding letter's unit; it does not normalise one orthography to another.
- Corpora are capped at 80,000 words like the rest of round 15. Usable means at least 20,000 tokens.
"""


def write_sources_doc(m):
    rows = []
    for name, v in sorted(m.items(), key=lambda kv: (kv[1]["region"], kv[1]["family"], kv[0])):
        rows.append(f"| {name} | {v['text'].split(': ')[0]} | {v['family']} | {v['source_url']} | {v['licence']} | "
                    f"{v['period_note']} | {v['tokens_available']} | {'yes' if v['usable'] else 'no (under 20,000)'} |")
    head = ("# Americas corpora: sources, licences, dates\n\n"
            "Generated by `scripts15/world_americas.py build` from `data15/manifest15_americas.json`. "
            "Built corpora are in `data15/corpora/<name>.json`; raw files in `data15/raw/americas/` "
            "(gitignored). Token counts are after romanization and the 80,000-word cap.\n\n"
            "| corpus | language | family | source URL | licence | date of the text | tokens | usable |\n"
            "|---|---|---|---|---|---|---|---|\n")
    (DATA / "AMERICAS_SOURCES.md").write_text(head + "\n".join(rows) + "\n" + NOTES, encoding="utf-8")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("fetch", "all"):
        fetch(set(sys.argv[2:]) or None)
    if cmd in ("build", "all"):
        build()
