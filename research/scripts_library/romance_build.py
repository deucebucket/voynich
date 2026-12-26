"""G=romance stage 3: build data_library/_parts/romance.csv from Biblissima candidates + detail pages,
plus Datini finding-aid rows. Optionally fetch small manifests (non-challenged hosts) into data_library/manifests/.
Resumable. Run after romance_biblissima.py and romance_detail.py."""
import sys, re, json, pathlib, html, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
from romance_detail import parse

ROOT = liblib.BASE
CACHE = ROOT / "data_library/_cache/romance"
MAN = ROOT / "data_library/manifests"
MAN.mkdir(parents=True, exist_ok=True)
FETCH = "--no-fetch" not in sys.argv
cand = json.load(open(CACHE / "cand.json"))["cand"]
ROMAN = {"X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16}

GENRES = [  # (genre, regex, needs)
    ("astronomical tables/treatise", r"astronom|astrolab|alphons|zij|zīj|ephem[eé]rid|éphémérid|tabulae|tabula |tables? (?:de|des|astro)|theorica planet|sphaera|sphère|almag|canon|eclips|éclips|calcul des|computus|comput\b|abaque|algorism|arithm[eé]tique", "a_numeral4,b_jupiter,t2_table"),
    ("astrology/horoscope", r"astrolog|horoscop|nativit|zodiac|zodiaque|planet|oroscop|geomanc|géomanc|pronostic|prognostic", "b_jupiter,t2_table"),
    ("calendar/almanac", r"almanach|almanac|calendrier|calendarium|calendario|kalend|lunaire|lunarium|perpetuum", "a_numeral4,b_jupiter,t2_table"),
    ("medicine/bloodletting", r"saign[eé]e|phl[eé]botom|minutio|flebotom|m[eé]decin|medicin|urin|tacuin|regimen|régime de santé|pharmac|antidot", "b_jupiter"),
    ("herbal", r"herbier|herbari|erbari|herbal|plantes? m[eé]dic|simples|circa instans|dioscor", "t2_herbal"),
    ("recipe", r"recette|ricett|receptari|recipe|secrets?\b|segreti", "t2_recipe"),
    ("account book/register", r"livre de comptes?|comptes? de|comptabilit|libro di conti|libro de cuentas|ricordanz|registre|libri? contabil|ledger|quittance|compte rendu financier|censier|terrier", "a_numeral4,c_merchant,t2_table"),
    ("notarial/charter", r"notari|notaire|notaio|cartulaire|cartolari|chartrier|acte |actes |charte", "a_numeral4,c_merchant,t2_inventory"),
    ("inventory", r"inventair|inventari", "t2_inventory"),
    ("merchant/commerce", r"marchand|mercat|merchant|commerc|mercanzia|pratica della|change|monnai|moneta|monete", "c_merchant,a_numeral4"),
    ("verse", r"po[eè]me|po[eé]sie|poesia|rime|chanson|roman de|romans?\b|dante|canzonier|petrarc|boccac|fabliau|ballades?|lai\b|trouv[eè]re|divina commedia|inferno|canti", "t2_verse"),
]
NONLAT = re.compile(r"arab|hébr|hebr|syr|pers|turc|grec|grc|copt|éthiop|ethiop|arm[eé]n|slav", re.I)
COLL_SHORT = {"Gallica (Bibliothèque nationale de France)": "gal", "Arca": "arca", "Europeana Regia": "er",
              "Teca digitale - Biblioteca Medicea Laurenziana": "bml"}


def years(s):
    y = [int(x) for x in re.findall(r"\b(1[0-6]\d\d)\b", s or "")]
    return y


def cent(s):
    m = re.search(r"\b(XVI|XV|XIV|XIII|XII|XI|X)\s*(?:e|ème|th)?\s*(?:siècle|s\b|s\.|century)", s or "")
    if m:
        c = ROMAN[m.group(1)]
        return (c - 1) * 100 + 1, c * 100
    return None


def dates(dstr):
    y = years(dstr)
    if y:
        return min(y), max(y)
    c = cent(dstr)
    return c if c else (None, None)


def classify(txt):
    hits = []
    for g, rx, needs in GENRES:
        if re.search(rx, txt, re.I):
            hits.append((g, needs))
    return hits


def clean(s, n=400):
    return re.sub(r"\s+", " ", s or "").strip()[:n]


rows, seen = [], {}
for pid, c in cand.items():
    f = CACHE / f"d_{pid}.html"
    if not f.exists():
        continue
    d, raw = parse(f.read_text(encoding="utf-8"))
    title = d.get("Title", "")
    desc = d.get("Description", "")
    lang = d.get("Language", c.get("Language", ""))
    lib, shelf = d.get("Library", c.get("Library", "")), d.get("Shelfmark", "")
    ds, de = dates(d.get("Date", c.get("Date", "")))
    if ds is None or de < 1300 or ds > 1450:
        continue
    txt = f"{title} {desc[:1500]}"
    hits = classify(txt)
    LIT = re.compile(r"heures|horae|missel|missale|bréviaire|breviar|psautier|psalter|pontifical|rituel|graduel|antiphon|bible|évangél|livre d'heures|office|légendier|sacramentaire|collectaire|processionnal", re.I)
    if LIT.search(title):
        hits = []
    if re.search(r"1[0-9]{3}", d.get("Date", c.get("Date", ""))) is None and ds > 1425 and de - ds >= 99:
        continue
    if not hits:
        continue
    needs = []
    for g, n in hits:
        for x in n.split(","):
            if x not in needs:
                needs.append(x)
    if NONLAT.search(lang or ""):
        needs.append("t2_nonlatin")
    if re.search(r"gothi|textualis|rotunda|bâtarde|bastarda|littera", raw, re.I) and re.search(r"lat", lang or "", re.I):
        needs.append("d_rum")
    if de - ds >= 99:
        row_note = " ; DATE IS CENTURY-ONLY (no year-level evidence)"
    else:
        row_note = ""
    period = "pre1450" if (de >= 1350 and ds <= 1450) else "early"
    if period == "early":
        # mostly outside the gate; keep only when range straddles 1300-1349 (reference)
        pass
    key = (lib, shelf)
    mf = d.get("Manifest URL", c.get("manifest", ""))
    src = c.get("Collection", "")
    row = {
        "id": f"romance-{COLL_SHORT.get(src, liblib.slug(src, 12).lower())}-{liblib.slug(shelf, 40).lower()}",
        "institution": lib, "shelfmark": shelf, "title": clean(title, 250),
        "date_start": ds, "date_end": de,
        "date_basis": "catalogue (Biblissima portal Date field): " + clean(d.get("Date", c.get("Date", "")), 120),
        "place": clean(re.sub(r"Preferred form ", "", d.get("Place", "")), 120),
        "language_script": clean(lang, 80), "genre": hits[0][0] + (" ; " + hits[1][0] if len(hits) > 1 else ""),
        "iiif_manifest": mf, "transcription": "n", "transcription_source": "",
        "licence": clean(d.get("License", "") or d.get("Rights", ""), 200),
        "access_method": "IIIF-v2/v3 (manifest URL via Biblissima portal; manifest itself not confirmed)",
        "fetched": "n", "needs": ",".join(needs), "period": period,
        "notes": "Biblissima portal https://iiif.biblissima.fr/collections/manifest/" + pid + " ; source collection: " + src + row_note + "; digitisation: " + d.get("Digitisation", ""),
        "_coll": src, "_desc": clean(desc, 200),
    }
    if key in seen:
        # keep the Gallica/native record, add the other as note
        o = seen[key]
        o["notes"] += " ; also in " + src
        continue
    seen[key] = row
    rows.append(row)

# Datini finding-aid rows (Archivio di Stato di Prato; http://datini.archiviodistato.prato.it/l-archivio/descrizione/)
DAT = [
    ("Avignone", "libri contabili", 1363, 1416, "284 unità"), ("Avignone", "carteggio ricevuto", 1368, 1414, "1506 unità"),
    ("Prato", "libri contabili", 1348, 1430, "285 unità"), ("Prato", "carteggio ricevuto", 1367, 1427, "10.262 unità"),
    ("Pisa", "libri contabili", 1382, 1407, "154 unità"), ("Pisa", "carteggio ricevuto", 1378, 1410, "38.502 unità"),
    ("Firenze", "libri contabili", 1381, 1420, "188 unità"), ("Firenze", "carteggio ricevuto", 1365, 1420, "31.655 unità"),
    ("Genova", "libri contabili", 1384, 1409, "46 unità"), ("Genova", "carteggio ricevuto", 1373, 1409, "15.031 unità"),
    ("Barcellona", "libri contabili", 1363, 1411, "65 unità"), ("Barcellona", "carteggio ricevuto", 1382, 1412, "24.354 unità"),
    ("Valenza", "libri contabili", 1393, 1412, "51 unità"), ("Valenza", "carteggio ricevuto", 1386, 1419, "11.393 unità"),
    ("Majorca", "libri contabili", 1395, 1411, "54 unità"), ("Majorca", "carteggio ricevuto", 1391, 1412, "10.580 unità"),
]
for fond, kind, a, b, units in DAT:
    acc = kind == "libri contabili"
    rows.append({
        "id": f"romance-datini-{fond.lower()}-{'libri' if acc else 'carteggio'}",
        "institution": "Archivio di Stato di Prato, Fondo Datini", "shelfmark": f"Fondaco di {fond}, {kind}",
        "title": f"Datini archive, fondaco di {fond}: {kind} ({units})", "date_start": a, "date_end": b,
        "date_basis": f"finding aid (Datini site, 'Descrizione'): '{fond} : {'Libri contabili' if acc else 'Carteggio ricevuto dal fondaco'}, {a}-{b} ({units})'",
        "place": fond, "language_script": "Italian/Tuscan merchant hand (also Catalan, Latin)", "genre": "merchant account books" if acc else "merchant letters",
        "iiif_manifest": "", "transcription": "n" if acc else "y",
        "transcription_source": "" if acc else "Datini lemmatised corpus of ~2,511 published letters (CNR-OVI/TLIO, web search at Datini site; not bulk-downloaded)",
        "licence": "not stated on page", "access_method": "catalogue/finding aid only (no IIIF found)", "fetched": "n",
        "needs": "c_merchant,a_numeral4,t2_table,finding_aid" if acc else "c_merchant,finding_aid",
        "period": "pre1450", "notes": "Archive-level row (many units); inventories: Fondaco di Avignone PDF at archivi.beniculturali.it (Cecchi Aste 2004). Images not online as IIIF; human visit via Archivio di Stato di Prato.",
    })

# optional small manifest fetch for non-challenged hosts
if FETCH:
    for r in rows:
        mf = r.get("iiif_manifest")
        host = urllib.parse.urlparse(mf).netloc if mf else ""
        if not mf or any(h in host for h in ("gallica.bnf.fr", "contentdm.oclc.org", "irht.cnrs.fr")):
            continue
        out = MAN / (r["id"] + ".json")
        if out.exists():
            r["fetched"] = "y"; continue
        try:
            t = liblib.get(mf, accept="application/json")
            if len(t) < 300_000:
                out.write_text(t, encoding="utf-8"); r["fetched"] = "y"
            else:
                r["notes"] += " ; manifest >300KB not stored"
        except Exception as e:
            r["notes"] += f" ; manifest fetch failed: {str(e)[:60]}"

liblib.write_rows(ROOT / "data_library/_parts/romance.csv", rows)
print(len(rows))
