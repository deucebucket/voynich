"""print group: Wikimedia Commons API search for PD files of early printed astro/calendar books and reference plates."""
import sys, json, pathlib, urllib.parse, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
liblib.MIN_GAP = 5.0
CACHE = pathlib.Path(sys.argv[1]); (CACHE / "commons").mkdir(parents=True, exist_ok=True)
QUERIES = [
 "Regiomontanus Kalendarium 1476 Ratdolt", "Ratdolt 1483 Tabulae astronomicae Alfonsi", "Sacrobosco Sphaera mundi 1488 Ratdolt",
 "Pronosticatio Lichtenberger", "Fasciculus medicinae Ketham 1493", "Hortus sanitatis 1491 Meydenbach", "Gart der Gesundheit 1485",
 "Almanach perpetuum Zacuto", "Stoeffler Ephemerides", "Peurbach Theoricae novae planetarum",
 "Lexicon abbreviaturarum Cappelli", "Homeyer Haus- und Hofmarken", "merchant's mark medieval seal", "Hill Development of Arabic numerals in Europe",
 "Berthelot alchimistes signes planètes", "incunabula astrology planets Jupiter sign woodcut",
]
rows = []
for q in QUERIES:
    p = CACHE / "commons" / (liblib.slug(q) + ".json")
    if p.exists():
        rows += json.loads(p.read_text()); continue
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 25,
        "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata", "iiextmetadatafilter": "LicenseShortName|DateTimeOriginal|ObjectName|Credit|Artist"})
    try:
        d = liblib.get_json(url)
    except Exception as e:
        print("ERR", q, e); continue
    out = []
    for pg in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]; em = ii.get("extmetadata", {})
        out.append({"q": q, "title": pg.get("title"), "pageid": pg.get("pageid"), "mime": ii.get("mime"), "size": ii.get("size"),
                    "url": ii.get("url"), "lic": (em.get("LicenseShortName") or {}).get("value"),
                    "date": re.sub("<[^>]+>", "", (em.get("DateTimeOriginal") or {}).get("value", "")),
                    "obj": re.sub("<[^>]+>", "", (em.get("ObjectName") or {}).get("value", ""))})
    p.write_text(json.dumps(out)); rows += out
    print(q, len(out), flush=True)
json.dump(rows, open(CACHE / "commons_all.json", "w"))
