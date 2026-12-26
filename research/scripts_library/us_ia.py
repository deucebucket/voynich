"""us group: Internet Archive advancedsearch (official public API) for pre-1450 manuscripts and early printed
astronomical/almanac/calendar/medical books. Raw docs cached in data_library/_cache/us_ia.jsonl."""
import json, sys, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
OUT = liblib.BASE / "data_library/_cache/us_ia.jsonl"
FL = ["identifier", "title", "date", "creator", "publisher", "collection", "subject", "description", "language", "licenseurl", "contributor", "sponsor", "year"]
NOCN = " AND -identifier:nlc* AND -identifier:cbm*"
KEY = "(astrology OR astronomy OR calendar OR almanac OR almanack OR computus OR medicine OR herbal OR herbarium OR recipes OR receipts OR accounts OR notarial OR notary OR cartulary OR zodiac OR bloodletting OR phlebotomy OR horoscope OR ephemeris OR tables OR arithmetic OR algorism OR merchant)"
Q = {
 "ms1300_1450_subj": "mediatype:texts AND date:[1300-01-01 TO 1450-12-31] AND subject:(manuscript OR manuscripts OR codex OR \"manuscripts, medieval\")" + NOCN,
 "ms1300_1450_key": "mediatype:texts AND date:[1300-01-01 TO 1450-12-31] AND (subject:" + KEY + " OR title:" + KEY + ")" + NOCN,
 "ms1300_1450_med": "mediatype:texts AND date:[1300-01-01 TO 1450-12-31] AND collection:(medicalheritagelibrary OR americana OR bostonpubliclibrary OR yalemedicalibrary OR mcgill)" + NOCN,
 "print1451_1550_astro": "mediatype:texts AND date:[1451-01-01 TO 1550-12-31] AND (subject:(astrology OR astronomy OR almanac OR almanack OR calendar OR calendars OR kalendarium OR ephemerides OR sphere OR zodiac OR computus OR bloodletting OR prognostication) OR title:(kalendarium OR almanach OR almanac OR ephemerides OR sphaera OR sphera OR calendarium OR computus OR judicium OR prognosticon OR practica))" + NOCN,
}
seen = {}
if OUT.exists():
    for l in open(OUT):
        r = json.loads(l); seen[r["identifier"]] = r
with open(OUT, "a") as f:
    for name, q in Q.items():
        page = 1
        while True:
            u = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode([("q", q), ("rows", 500), ("page", page), ("output", "json"), ("sort[]", "date asc")] + [("fl[]", x) for x in FL])
            r = liblib.get_json(u, timeout=120)["response"]
            for d in r["docs"]:
                if d["identifier"] in seen:
                    seen[d["identifier"]]["queries"].append(name); continue
                d["queries"] = [name]; seen[d["identifier"]] = d
                f.write(json.dumps(d) + "\n")
            print(name, page, r["numFound"], len(seen), flush=True)
            if page * 500 >= min(r["numFound"], 2500): break
            page += 1
