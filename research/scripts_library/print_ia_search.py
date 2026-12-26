"""print group: Internet Archive advancedsearch candidate harvest (resumable, cached)."""
import sys, json, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
CACHE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else liblib.BASE / "data_library/_cache/print"
CACHE.mkdir(parents=True, exist_ok=True)
FL = ["identifier","title","creator","date","year","language","publisher","licenseurl","mediatype","description","subject","collection"]
QUERIES = {
 "cappelli": 'title:(abbreviaturarum OR "abbreviature" OR "lexicon abbreviaturarum") AND creator:cappelli',
 "cappelli2": 'title:("lexicon abbreviaturarum")',
 "cappelli3": 'title:("dizionario di abbreviature")',
 "homeyer": 'title:("haus- und hofmarken" OR "hausmarken" OR "hofmarken")',
 "hudd": 'title:("merchants marks" OR "merchants\' marks" OR "merchant marks" OR "merchants marks")',
 "hill": 'title:("arabic numerals in europe") OR (creator:hill AND title:"arabic numerals")',
 "berthelot": 'creator:berthelot AND (title:alchimistes OR title:alchimie OR title:"chimie au moyen")',
 "thorndike": 'creator:thorndike AND title:"history of magic"',
 "kibre": 'title:("incipits of mediaeval scientific writings") OR (creator:thorndike AND title:incipits)',
 "paleo_thompson": 'title:("greek and latin palaeography" OR "greek and latin paleography") OR (creator:"maunde thompson")',
 "paleo_paris": 'title:("paleographie des classiques latins" OR "palaeography" OR "paleographie") AND date:[1850 TO 1930]',
 "bond": 'creator:bond AND title:(palaeographical OR "facsimiles of ancient manuscripts" OR "palaeography")',
 "wattenbach": 'creator:wattenbach AND (title:schriftwesen OR title:anleitung)',
 "chassant": 'creator:chassant AND title:(paleographie OR abreviations OR abbreviations)',
 "steffens": 'creator:steffens AND title:(lateinische OR palaeographie OR paleographie)',
 "prou": 'creator:prou AND title:(paleographie OR "manuel de")',
 "capelli": 'creator:capelli AND title:(abbreviature OR dizionario OR lexicon)',
 "giry": 'creator:giry AND title:diplomatique',
 "chassant2": 'title:("dictionnaire des abreviations" OR "dictionnaire des abbreviations")',
 "numerals": 'title:("hindu-arabic numerals" OR "arabic numerals" OR "numerals" ) AND subject:(numerals OR numeration) AND date:[1850 TO 1940]',
 "alfonsine": 'title:(alfonsine OR "tabule astronomice" OR "tabulae astronomicae") AND date:[1450 TO 1700]',
 "regio": 'creator:(regiomontanus OR "johannes de monteregio") ',
 "sacrobosco": 'creator:(sacrobosco OR "johannes de sacro bosco" OR "sacro bosco")',
 "peurbach": 'creator:(peurbach OR purbach OR "purbachius")',
 "stoeffler": 'creator:(stoeffler OR stoffler OR stoeffer)',
 "lilius": 'creator:(lilius OR giglio) AND title:(compendiosa OR calendarium OR kalendarium OR "nova ratio")',
 "pronosticatio": 'title:(pronosticatio OR prognosticatio OR "practica" ) AND creator:(lichtenberger OR lichtenbergerus)',
 "fasciculus": 'title:("fasciculus medicinae" OR "fasciculo de medicina" OR "fasciculus de medicina")',
 "hortus": 'title:("hortus sanitatis" OR "gart der gesundheit" OR "ortus sanitatis")',
 "kalendarium": 'title:(kalendarium OR calendarium OR kalendar OR almanach OR almanac OR ephemerides OR ephemeris) AND date:[1465 TO 1560] AND mediatype:texts',
 "ratdolt": 'creator:ratdolt OR publisher:ratdolt',
 "ptolemy": 'title:(almagestum OR "epitoma in almagestum" OR "theorica planetarum" OR "theoricae novae planetarum")',
 "bianchini": 'creator:(bianchini OR "johannes de blanchinis") AND date:[1450 TO 1560]',
 "tacuinum": 'title:("tacuinum sanitatis" OR "tacuini sanitatis")',
 "practica_astro": 'title:("liber de nativitatibus" OR "iudicia" OR "centiloquium" OR "introductorium in astronomiam") AND date:[1470 TO 1560]',
 "bloodlet": 'title:(aderlass OR "lasstafel" OR "laßtafel" OR "phlebotomy" OR "calendrier astrologique")  AND date:[1450 TO 1560]',
 "volvelle": 'title:(volvelle OR astronomicum OR "astronomicum caesareum")',
 "incunab_astro": 'subject:(astrology OR astronomy) AND subject:(incunabula OR "incunables") AND mediatype:texts',
 "cod_astro_inc": 'collection:(bsb OR bibliotecamarciana OR europeanlibraries) AND subject:(astronomy OR astrology OR calendars) AND date:[1465 TO 1520]',
}
def run(name, q, rows=100):
    out = CACHE / f"ia_{name}.json"
    if out.exists():
        return json.loads(out.read_text())
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode([("q", q)] + [("fl[]", f) for f in FL] + [("rows", rows), ("output", "json")])
    try:
        d = liblib.get_json(url)
        docs = d["response"]["docs"]; n = d["response"]["numFound"]
    except Exception as e:
        docs, n = [], f"ERR {e}"
    res = {"q": q, "numFound": n, "docs": docs}
    out.write_text(json.dumps(res))
    return res
if __name__ == "__main__":
    for k, q in QUERIES.items():
        r = run(k, q)
        print(k, r["numFound"], len(r["docs"]))
