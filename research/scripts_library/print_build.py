"""print group: build data_library/_parts/print.csv from cached IA search results, IA metadata, Commons results and HathiTrust bib lookups."""
import sys, json, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib, print_select, print_scholarly
CACHE = pathlib.Path(sys.argv[1]); BASE = liblib.BASE
OUT = BASE / "data_library/_parts/print.csv"
MAN = BASE / "data_library/manifests"
def meta(i):
    p = CACHE / "meta" / (i + ".json")
    return json.loads(p.read_text()) if p.exists() else {}
def has_manifest(i): return (MAN / f"print-ia-{i}.json").exists()
def slugid(i): return "print-ia-" + liblib.slug(i, 70)
def first(v):
    if isinstance(v, list): return v[0] if v else ""
    return v or ""
GENRES = [
 (r"almanac|almanach|kalend|calend|ephemer|ephemeris", "printed calendar / almanac / ephemerides"),
 (r"tabul|tabule|alphons|alfons|tables|tabellae|zacut", "printed astronomical tables"),
 (r"sphaer|sphera|spera|theoric|peurbach|purbach|planetar|stoefl|stöff|astrolab|apian|astronomicum|epitoma|almagest|epytoma|elucidatio|introductor", "printed astronomy textbook / sphere / planetary theory"),
 (r"nativit|iudicia|judicia|prognostic|pronostic|centiloq|quadripart|flores astr|albumas|abu ma|alchabit|libellus isag|bonatt|leupold|ailly|firmicus|albubather|omar|dariot|gaurico|tractatus astrologiae|introductorium", "printed astrology (judicial / natal / prognostication)"),
 (r"mutatione aeris|medicorum astrol|fasciculus|ketham|tacuin|petrus de abano", "printed medical astrology / medicine"),
 (r"ortus|hortus|gart der", "printed herbal / natural history"),
 (r"aritmetica|algorism|arithm", "printed arithmetic / algorism (numerals)"),
]
def genre(t):
    for rx, g in GENRES:
        if re.search(rx, t, re.I): return g
    return "printed astronomical/astrological text"
LICNOTE = "licenseurl absent in IA search record; underlying work public domain by age (printed before 1600), scan terms not stated by source"
def licence(x, m):
    u = (m.get("licenseurl") if m else None) or x.get("licenseurl")
    if u: return u
    return LICNOTE
def inst(i, m):
    c = first(m.get("contributor")) if m else ""
    base = c or ("Jagiellonian Digital Library (per identifier domain jbc.bj.uj.edu.pl)" if i.startswith("jbc.") else "holding library not stated in search record")
    return f"{base}; via Internet Archive"
rows = []
pr, ms = print_select.select()
for y, i, x, q in pr:
    m = meta(i); t = f'{first(x.get("title"))} {first(x.get("creator"))}'
    rows.append({
        "id": slugid(i), "institution": inst(i, m), "shelfmark": (m.get("call_number") if m else None) or f"IA:{i}", "title": str(first(x.get("title")))[:200],
        "date_start": y, "date_end": y, "date_basis": f"Internet Archive advancedsearch date field '{x.get('date')}' (print year as catalogued by IA; not independently verified)",
        "place": "", "language_script": f"{first(x.get('language')) or 'lat'}; printed (movable type)", "genre": genre(t),
        "iiif_manifest": f"https://iiif.archive.org/iiif/{i}/manifest.json", "transcription": "y" if m.get("files_djvutxt") else "n",
        "transcription_source": "IA OCR djvu.txt (machine OCR, not diplomatic)" if m.get("files_djvutxt") else "", "licence": licence(x, m),
        "access_method": "IIIF-v3", "fetched": "y" if has_manifest(i) else "n", "needs": "ref_printed", "period": "post1450",
        "notes": "Printed reference only (post-1450; does not count toward the 1350-1450 dated-original gate). IA details https://archive.org/details/" + i + ("; manifest stored" if has_manifest(i) else "; manifest URL only (IA v3 manifest)")
                 + ("; creator: " + str(first(x.get("creator")))[:60] if x.get("creator") else "") + ("; query: " + ",".join(sorted(q)))})
for y, i, x, q in ms:
    m = meta(i)
    period = "early" if y < 1350 else ("pre1450" if y <= 1450 else "post1450")
    rows.append({
        "id": slugid(i), "institution": inst(i, m), "shelfmark": (m.get("call_number") if m else None) or str(first(x.get("title")))[:60], "title": str(first(x.get("title")))[:200],
        "date_start": y, "date_end": y, "date_basis": f"Internet Archive date field '{x.get('date')}' (catalogue date as given by IA record; manuscript; verify against holding library catalogue)",
        "place": "", "language_script": f"{first(x.get('language')) or 'lat'}; manuscript", "genre": "manuscript: astronomical/computistical/algorism text",
        "iiif_manifest": f"https://iiif.archive.org/iiif/{i}/manifest.json", "transcription": "n", "transcription_source": "", "licence": licence(x, m),
        "access_method": "IIIF-v3", "fetched": "n", "needs": "a_numeral4,b_jupiter", "period": period,
        "notes": "Manuscript digitised by a US/European library and hosted on IA; date from IA metadata only (estimated). IA details https://archive.org/details/" + i + "; query: " + ",".join(sorted(q))})
HT = json.loads((CACHE / "hathi.json").read_text()) if (CACHE / "hathi.json").exists() else {}
def ht_note(i):
    h = HT.get(i) or {}
    its = [f"{x['htid']} ({x['rights']})" for x in h.get("items", [])[:3]]
    return ("; HathiTrust Bib API (" + h["query"] + "): " + ", ".join(its) + " [web viewer challenged; record only]") if its else ""
for i, (work, ed, shown, needs) in print_scholarly.SCHOLARLY.items():
    m = meta(i)
    if m.get("error"): continue
    rows.append({
        "id": slugid(i), "institution": inst(i, m), "shelfmark": f"IA:{i}", "title": work, "date_start": (re.findall(r"\b(1[89]\d\d)\b", ed) or [""])[0], "date_end": (re.findall(r"\b(1[89]\d\d)\b", ed) or [""])[-1],
        "date_basis": f"publication date from IA record/edition note: {ed}", "place": "", "language_script": f"{first(m.get('language')) or ''}; printed scholarly reference",
        "genre": "scholarly reference work (plates/tables)", "iiif_manifest": f"https://iiif.archive.org/iiif/{i}/manifest.json", "transcription": "y" if m.get("ocr") or True else "n",
        "transcription_source": "IA OCR djvu.txt" , "licence": (m.get("licenseurl") or "no licenseurl in IA record; work published 1837-1941; US public domain by date for pre-1929 editions, later editions need rights check"),
        "access_method": "IIIF-v3", "fetched": "y" if has_manifest(i) else "n", "needs": "ref_scholarly" + ("," + "finding_aid" if "finding_aid" in needs else ""), "period": "post1450",
        "notes": f"Reference only (redrawn plates, not dated originals; do not count toward the dated-original gate). Signs/tables shown: {shown}. OCR text fetched to data_library/texts/ref/ only for Hill, Homeyer, Cappelli, Clifton proceedings." + ("; IIIF manifest stored" if has_manifest(i) else "") + ht_note(i)})
# Numerabilis rows
nf = CACHE / "numer_all.json"
if nf.exists():
    AST2 = re.compile(r"sphaer|sphær|sphera|spera|kalend|calend|almanac|almanach|ephemer|astronom|astrolog|tacuin|ortus|hortus|herbar|prognost|algorism|arithm|fasciculus|iudicia|nativit|planet|theoric|ketham|regiomont|stoefl|peurbach", re.I)
    for r in json.load(open(nf)):
        y = re.findall(r"\b(1[4-6]\d\d)\b", r.get("issued") or "")
        if not y or not (1450 <= int(y[0]) <= 1600): continue
        if not AST2.search((r.get("title") or "") + " " + (r.get("creator") or "")): continue
        rows.append({"id": "print-numerabilis-" + str(r["oid"]), "institution": "BIU Sante (Universite Paris Cite), Numerabilis / Medica", "shelfmark": r.get("ark") or "", "title": (r.get("title") or "")[:200], "date_start": y[0], "date_end": y[0],
                     "date_basis": f"Numerabilis dcterms:issued '{r.get('issued')}'", "place": (r.get("publisher") or "")[:80], "language_script": "printed; language not extracted", "genre": genre((r.get("title") or "") + " " + (r.get("creator") or "")),
                     "iiif_manifest": "", "transcription": "n", "transcription_source": "", "licence": "no rights field in Omeka S item JSON; BIU Sante reuse terms not machine-readable here (check site terms)", "access_method": "REST", "fetched": "n", "needs": "ref_printed", "period": "post1450",
                     "notes": f"Omeka S REST API {r.get('api')}; creator {str(r.get('creator'))[:50]}; Sudoc {r.get('sudoc') or 'n/a'}; /iiif/ image server disallowed by robots.txt on numerabilis.u-paris.fr (not used); reference only"})
# Commons rows
cf = CACHE / "commons_all.json"
if cf.exists():
    seen = set(); grp = {}
    for r in json.load(open(cf)):
        t = r["title"]
        if r["lic"] and "Public domain" not in r["lic"] and not r["lic"].startswith("CC0"): continue
        if t in seen: continue
        seen.add(t)
        if re.search(r"Hortus sanitatis 1491 \(\d+\)|Gart der Gesundheit 1485 \(\d+\)|DPLA", t):
            k = re.sub(r"\(.*", "", t)[:70] + ("DPLA" if "DPLA" in t else ""); grp.setdefault(k, []).append(r); continue
        if not re.search(r"Kalendarium|Almanach|Peuerbach|Peurbach|Fasciculus|Gart der|Zacuto|IA ljs64|IA A336004|BEIC", t): continue
        rows.append({"id": "print-commons-" + liblib.slug(t.replace("File:", ""), 60), "institution": "Wikimedia Commons (file; original holder not stated)", "shelfmark": t, "title": r.get("obj") or t, "date_start": (re.findall(r"\b(1[45]\d\d)\b", r.get("date", "") + t) or [""])[0], "date_end": "",
                     "date_basis": f"Commons metadata/title: '{r.get('date') or t}'", "place": "", "language_script": "", "genre": "reproduction of early printed/manuscript page", "iiif_manifest": "", "transcription": "n", "transcription_source": "", "licence": r["lic"] + " (as stated by Commons)",
                     "access_method": "REST", "fetched": "n", "needs": "ref_printed", "period": "post1450", "notes": "Commons API (action=query, generator=search) result; file URL " + str(r.get("url")) + "; reference only"})
    for k, v in grp.items():
        rows.append({"id": "print-commons-grp-" + liblib.slug(k, 50), "institution": "Wikimedia Commons (image set; source library not stated)", "shelfmark": k.strip(), "title": f"Commons image set: {k.strip()} ({len(v)} files in first result page)", "date_start": (re.findall(r"\b(1[45]\d\d)\b", k) or ["1475"])[0], "date_end": "",
                     "date_basis": "title of Commons files", "place": "", "language_script": "", "genre": "page images of early printed herbal" if "Hortus" in k or "Gart" in k else "page images of early printed book", "iiif_manifest": "", "transcription": "n", "transcription_source": "", "licence": "Public domain (as stated by Commons)",
                     "access_method": "REST", "fetched": "n", "needs": "ref_printed", "period": "post1450", "notes": "first file: " + str(v[0].get("url")) + "; reference only"})
liblib.write_rows(OUT, rows)
from collections import Counter
print(len(rows), Counter(r["genre"] for r in rows).most_common(), Counter(r["needs"] for r in rows), Counter(r["period"] for r in rows), Counter(r["fetched"] for r in rows))
