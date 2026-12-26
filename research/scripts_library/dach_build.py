"""Build data_library/_parts/dach.csv from the caches written by dach_ecodices / dach_slub / dach_oai / dach_manuscriptorium.
Only rows whose catalogue date overlaps 1350-1450 (>= half of the stated range) are kept as pre1450;
post1450 rows are kept only as ref_printed (incunabula with astronomical/calendar/medical/almanac subject).
Every value comes from a stored API response. Re-runnable."""
import sys, json, pathlib, re, glob, html
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
B = liblib.BASE; CA = B / "data_library/_cache/dach"
MAN = B / "data_library/manifests"
GATE = (1350, 1450)

ROMAN = {"I":1,"V":5,"X":10,"L":50}
def rom(s):
    t = 0; s = s.upper()
    for i, c in enumerate(s):
        v = ROMAN[c]; t += -v if i + 1 < len(s) and ROMAN[s[i+1]] > v else v
    return t
def parse_date(s):
    """Return (start, end) from a catalogue date string, or None."""
    if not s: return None
    s0 = s.strip(); low = s0.lower()
    ys = [int(y) for y in re.findall(r"(?<!\d)(1[0-6]\d\d)(?!\d)", s0)]
    if ys: return min(ys), max(ys)
    cs = [int(x) for x in re.findall(r"(?<!\d)(\d{1,2})(?:st|nd|rd|th|\.)?\s*(?:century|jahrhundert|jh\b|jhd|stol|století|stoleti|saec)", low)]
    cs += [rom(x) for x in re.findall(r"\b([ivxl]{1,5})\.?\s*(?:století|stol|jh|jahrhundert|century|saec)", low)]
    cs += [rom(x) for x in re.findall(r"saec\.?\s*([ivxl]{1,5})\b", low)]
    cs = [c for c in cs if 5 <= c <= 17]
    if not cs: return None
    lo, hi = 0, 100
    def has(*p): return any(re.search(x, low) for x in p)
    if has(r"first half", r"1st half", r"1\. h[aä]lfte", r"erste h[aä]lfte", r"1\. pol", r"první polovina", r"1st half"): lo, hi = 0, 50
    elif has(r"second half", r"2nd half", r"2\. h[aä]lfte", r"zweite h[aä]lfte", r"2\. pol", r"druhá polovina"): lo, hi = 50, 100
    elif has(r"first quarter", r"1st quarter", r"1\. viertel", r"1\. čtvrt", r"erstes viertel"): lo, hi = 0, 25
    elif has(r"second quarter", r"2nd quarter", r"2\. viertel", r"2\. čtvrt"): lo, hi = 25, 50
    elif has(r"third quarter", r"3rd quarter", r"3\. viertel", r"3\. čtvrt"): lo, hi = 50, 75
    elif has(r"fourth quarter", r"last quarter", r"4th quarter", r"4\. viertel", r"4\. čtvrt"): lo, hi = 75, 100
    elif has(r"\bbeginning\b", r"\bearly\b", r"\banfang\b", r"začátek"): lo, hi = 0, 33
    elif has(r"\bmiddle\b", r"\bmid\b", r"\bmitte\b", r"\bmid-"): lo, hi = 33, 67
    elif has(r"\bend\b", r"\blate\b", r"\bende\b", r"konec"): lo, hi = 67, 100
    a = (min(cs) - 1) * 100 + lo + 1; b = (max(cs) - 1) * 100 + hi
    return a, b
def overlap_frac(a, b):
    o = max(0, min(b, GATE[1]) - max(a, GATE[0]) + 1)
    return o / (b - a + 1)

# ---- classification --------------------------------------------------------------------
KW = [
 ("astronomical/astrological/calendar", ["astronom", "astrolog", "computus", "komputus", "kalend", "calendar", "almanach", "almanac", "ephemer", "planet", "horoscop", "horoskop", "zodiac", "sphaera", "sphere", "sacrobosco", "alfons", "astrolab", "volvelle", "kalendář", "kalendar", "tabulae", "tabulæ", "sternkund", "gestirn", "komput", "cisiojan", "cisio", "prognostic", "prognost", "praktik", "mondwahrsag", "lunar", "sonnen", "eclipse", "finsternis", "regiomontan", "peuerbach", "johannes de sacrobosco", "tractatus de sphaera", "theorica planetarum", "judicia", "iatromath", "mondbuch", "losbuch", "wetter", "temporum ratione", "computist", "somnior", "traumbuch", "physiognom", "geomanti", "sortes", "losbuch"], ["b_jupiter"]),
 ("medical/bloodletting", ["aderla", "phlebotom", "bloodlet", "blutlass", "lasstafel", "lassbuch", "lassmann", "aderlaß"], ["b_jupiter"]),
 ("mathematics/arithmetic/algorism", ["algorism", "algorithm", "arithmet", "mathemat", "abacus", "rechenbuch", "rechnen", "geometr", "proportion"], ["a_numeral4"]),
 ("herbal", ["herbal", "kräuter", "kraeuter", "macer", "circa instans", "herbarium", "pflanz", "bylinář", "herbář", "herbář", "plantarum", "simplicia", "arzneipflanz"], ["t2_herbal"]),
 ("recipe/medical receipts", ["rezept", "recipe", "receipt", "kochbuch", "arzneibuch", "arznei", "receptar", "rezeptar", "kunstbuch", "medicin", "medizin", "medic", "heilkunde", "lekař", "antidotar", "arzenei", "ordo coquin"], ["t2_recipe"]),
 ("account/merchant", ["rechnung", "account", "handlungsbuch", "kaufmann", "kaufleute", "merchant", "urbar", "handelsbuch", "kassabuch", "zinsbuch", "zollbuch", "geschäftsbuch", "geschaeftsbuch", "ledger", "účet", "raitbuch", "raitung", "kaufmanns"], ["c_merchant", "t2_table"]),
 ("charter/notarial/legal-register", ["urkunde", "notar", "charter", "kopialbuch", "cartular", "testament", "stadtbuch", "formelbuch", "gerichts", "statut", "privileg", "urbarium", "protokoll", "salbuch", "lehenbuch", "lehnbuch", "ratsbuch", "stadtrecht", "rechtsbuch", "sachsenspiegel", "schwabenspiegel", "kanzlei", "siegel"], ["c_merchant"]),
 ("inventory", ["inventar", "inventory", "güterverzeichnis", "gueterverzeichnis", "bibliothekskatalog", "bücherverzeichnis", "nachlass"], ["t2_inventory"]),
 ("verse/vernacular poetry", ["gedicht", "poem", "poetry", "reimpaar", "minne", "spruch", "sprüche", "lied", "fabel", "reimpaar", "reimchronik", "gereimt", "walther", "parzival", "tristan", "nibelung", "epos", "dichtung", "versus", "carmina", "hymn", "rhythm", "leich", "fastnachtsspiel", "schwank", "meistersang", "rosenroman", "roman de", "versifi"], ["t2_verse"]),
 ("table/computus table", ["tabulae", "tafeln", "tabellen", "tables", "tabelle"], ["t2_table"]),
]
KWC = [(g, re.compile(r"(?<![a-zà-ÿ])(" + "|".join(re.escape(k) for k in sorted(set(kws), key=len, reverse=True)) + ")"), nd) for g, kws, nd in KW]
NONLATIN = {"hebrew", "arabic", "greek", "church slavonic", "syriac", "armenian", "persian", "ethiopic", "coptic", "georgian", "old church slavonic", "turkish", "ottoman", "aramaic", "slavonic"}
def classify(text, langs, dated_exact, a, b, period):
    low = re.sub(r"(vetus|novum|alte[sn]?|neue[sn]?|old|new|ancien|nouveau)\s+testament\w*", " ", text.lower()); genres = []; needs = []
    global LASTHITS; LASTHITS = []
    for g, rx, nd in KWC:
        h = list(dict.fromkeys(m.group(1) for m in rx.finditer(low)))
        if h:
            LASTHITS += h
            genres.append(g)
            for n in nd:
                if n not in needs: needs.append(n)
    L = {x.lower() for x in langs}
    if L & NONLATIN:
        if "t2_nonlatin" not in needs: needs.append("t2_nonlatin")
    if period == "pre1450":
        if dated_exact and a >= GATE[0] and b <= GATE[1] and any(g.startswith(("astronom", "account", "charter", "table")) for g in genres):
            needs.append("a_numeral4")
        if "latin" in L or "lat" in L or "la" in L:
            needs.append("d_rum")
    return "; ".join(genres) or "unclassified", needs
def row(**k): return k

rows = []
LASTHITS = []
def add(r):
    if LASTHITS: r["notes"] = (r.get("notes", "") + "; genre/needs by catalogue keywords: " + ",".join(LASTHITS[:6])).strip("; ")
    rows.append(r)

# ---- e-codices ---------------------------------------------------------------------------
def ecod():
    n = 0
    for f in sorted(glob.glob(str(CA / "ecodices/*.json"))):
        if "/col_" in f: continue
        d = json.load(open(f)); md = {}
        for m in d["metadata"] or []:
            md.setdefault(m["label"], []).append(str(m["value"]))
        g = lambda k: "; ".join(md.get(k, []))
        dateo = g("Date of Origin (English)"); dated = g("Dated"); cent = g("Century")
        src = dated or dateo or cent
        pd = parse_date(dated) or parse_date(dateo) or parse_date(cent)
        if not pd: continue
        a, b = pd
        title = g("Title (English)"); summ = g("Summary (English)")
        desc = d.get("description")
        dtext = " ".join((x.get("@value", "") if isinstance(x, dict) else str(x)) for x in (desc if isinstance(desc, list) else [desc or ""]))
        langs = md.get("Text Language", [])
        if overlap_frac(a, b) >= 0.5 and b >= GATE[0]: period = "pre1450"
        else: continue
        exact = bool(dated) and parse_date(dated) is not None
        genre, needs = classify(" ".join([title, summ, dtext, g("Liturgica christiana"), g("Tags")]), langs, exact, a, b, period)
        if not needs: continue
        basis = (f"catalogue field Dated='{dated}'" if dated else f"catalogue Date of Origin='{dateo}'" if dateo else f"catalogue Century='{cent}'")
        key = d["id"]
        add(dict(id=f"dach-ecod-{key}", institution=f"{g('Location')}, {g('Collection Name')} (e-codices)", shelfmark=g("Shelfmark"),
            title=title, date_start=a, date_end=b, date_basis=basis, place=g("Place of Origin (English)") or g("Location"),
            language_script="; ".join(langs), genre=genre, iiif_manifest=d["manifest"].replace("e-codices.ch", "www.e-codices.unifr.ch"),
            transcription="n", transcription_source="", licence=(d.get("license") or ""), access_method="IIIF-v2", fetched="n",
            needs=",".join(needs), period=period,
            notes=f"e-codices; {d.get('nimg')} images; DOI {g('DOI')}; TEI via manifest seeAlso" + ("; date range broad (>=100y)" if b - a >= 99 else "")))
        n += 1
    return n

# ---- SLUB --------------------------------------------------------------------------------
def slub():
    n = 0
    for f in sorted(glob.glob(str(CA / "slub/[0-9]*.json"))):
        d = json.load(open(f)); md = {}
        for m in d["metadata"] or []: md.setdefault(m["label"], []).append(re.sub("<[^>]+>", " ", str(m["value"])).strip())
        g = lambda k: "; ".join(md.get(k, []))
        ds = g("Erscheinungsdatum"); pd = parse_date(ds)
        if not pd: continue
        a, b = pd
        typ = g("Strukturtyp"); sets = d["sets"]
        title = g("Titel"); text = " ".join([title, g("Untertitel"), g("Sammlungen"), g("Bemerkung")])
        langs = [x.strip() for x in g("Sprache").replace("Deutsch", "German").replace("Latein", "Latin").split(";") if x.strip()]
        incun = "15th-century-prints" in sets and "manuscripts" not in sets
        if overlap_frac(a, b) >= 0.5 and not incun: period = "pre1450"
        elif incun and b >= 1451:
            period = "post1450"
        elif incun: period = "pre1450" if overlap_frac(a, b) >= 0.5 else "post1450"
        else: continue
        exact = (a == b)
        genre, needs = classify(text, langs, exact, a, b, period)
        if period == "post1450":
            if not any(g_.startswith(("astronom", "medical", "table")) for g_ in genre.split("; ")): continue
            needs = ["ref_printed"]
        if not needs: continue
        lic = re.findall(r'href="([^"]+)"', str(d.get("attribution") or "")) 
        licn = next((l for l in lic if "creativecommons" in l), "") 
        i = d["id"]
        add(dict(id=f"dach-slub-{i}", institution="SLUB Dresden (sachsen.digital)", shelfmark=g("Signatur"), title=title,
            date_start=a, date_end=b, date_basis=f"catalogue Erscheinungsdatum='{ds}'", place=g("Erscheinungsort"),
            language_script="; ".join(langs), genre=genre, iiif_manifest=d["manifest"], transcription="n", transcription_source="",
            licence=licn or g("Rechteinformationen"), access_method="IIIF-v2 + OAI-PMH", fetched="n", needs=",".join(needs), period=period,
            notes=f"{typ}; sets {','.join(sets)}; {d.get('nimg')} images; PURL http://digital.slub-dresden.de/id{i}" + ("; date range broad (>=100y)" if b - a >= 99 else "")))
        n += 1
    return n

# ---- OAI-DC (e-rara, e-manuscripta, SBB) ------------------------------------------------
def oaidc():
    cnt = {}
    seen = set()
    for f in sorted(glob.glob(str(CA / "oai/*.jsonl"))):
        key = pathlib.Path(f).stem
        for line in open(f):
            if not line.strip(): continue
            r = json.loads(line)
            if r["oai_id"] in seen: continue
            dates = r.get("date", [])
            pds = [parse_date(x) for x in dates if x]
            pds = [p for p in pds if p]
            if not pds: continue
            a, b = min(p[0] for p in pds), max(p[1] for p in pds)
            title = "; ".join(r.get("title", [])[:2]); desc = " ".join(r.get("description", [])); subj = " ".join(r.get("subject", []))
            text = " ".join([title, desc, subj, " ".join(r.get("type", []))])
            langs = r.get("language", [])
            lmap = {"lat": "Latin", "ger": "German", "deu": "German", "fre": "French", "ita": "Italian", "heb": "Hebrew", "grc": "Greek", "gre": "Greek"}
            langs = [lmap.get(x, x) for x in langs]
            host = "e-rara" if key.startswith("erara") else "e-manuscripta" if key.startswith("emanus") else "SBB"
            num = r["oai_id"].split(":")[-1]
            if host == "SBB": 
                if overlap_frac(a, b) < 0.5: continue
                period = "pre1450"
            else:
                if overlap_frac(a, b) >= 0.5 and a >= 1000: period = "pre1450"
                elif host == "e-rara" and b <= 1500 and a >= 1450: period = "post1450"
                else: continue
            exact = (a == b)
            genre, needs = classify(text, langs, exact, a, b, period)
            if period == "post1450":
                if not any(g_.startswith(("astronom", "medical", "table", "herbal", "recipe")) for g_ in genre.split("; ")): continue
                needs = ["ref_printed"]
            if not needs: continue
            seen.add(r["oai_id"])
            ids = r.get("identifier", [])
            doi = next((x for x in ids if x.startswith("doi:")), ""); 
            lic = "; ".join(r.get("rights", []))
            if host == "SBB":
                ppn = num; manifest = ""; am = "OAI-PMH (METS via OAI)"
                inst = "Staatsbibliothek zu Berlin"; shelf = next((x for x in ids if x.startswith("PPN")), ppn)
                place = "; ".join(r.get("coverage", []))
                note = f"SBB OAI set {key}; IIIF manifests at content.staatsbibliothek-berlin.de/dc/ are disallowed by that host's robots.txt for generic agents, so no manifest URL is recorded (METS via OAI GetRecord, id oai:digital.staatsbibliothek-berlin.de:{ppn}); catalogue date may be a round estimate"
                lic = lic or "UNKNOWN"
            else:
                ap = "e-rara" if host == "e-rara" else "e-manuscripta"
                manifest = f"https://www.{ap}.ch/i3f/v20/{num}/manifest"; am = "OAI-PMH + IIIF-v2"
                inst = "e-rara (Swiss libraries)" if host == "e-rara" else "e-manuscripta (Swiss libraries)"
                shelf = next((x for x in ids if x.startswith("system:")), doi).replace("system:", "system no. ")
                place = "; ".join(r.get("coverage", [])[:2]) or "; ".join(r.get("publisher", [])[:1])
                note = f"OAI set(s) {','.join(r['sets'])}; {doi}; shelfmark not in oai_dc (library system no. given)"
            add(dict(id=f"dach-{host.lower().replace('-','')}-{num}", institution=inst, shelfmark=shelf, title=title, date_start=a, date_end=b,
                date_basis=f"catalogue dc:date={dates}", place=place, language_script="; ".join(langs), genre=genre, iiif_manifest=manifest,
                transcription="n", transcription_source="", licence=lic, access_method=am, fetched="n", needs=",".join(needs), period=period,
                notes=note + ("; date range broad (>=100y)" if b - a >= 99 else "")))
            cnt[key] = cnt.get(key, 0) + 1
    return cnt

# ---- Manuscriptorium (EDM) ---------------------------------------------------------------
def manuscriptorium():
    n = 0; p = CA / "manuscriptorium/records.jsonl"
    if not p.exists(): return 0
    seen = set()
    for line in open(p):
        try: r = json.loads(line)
        except Exception: continue
        if r["pid"] in seen: continue
        pds = [parse_date(x) for x in r.get("created", [])]; pds = [x for x in pds if x]
        if not pds: continue
        a, b = min(x[0] for x in pds), max(x[1] for x in pds)
        if overlap_frac(a, b) < 0.5: continue
        title = "; ".join(r.get("title", [])[:2]); text = " ".join([title] + r.get("description", []) + r.get("subject", []))
        lm = {"la": "Latin", "cs": "Czech", "cze": "Czech", "de": "German", "ger": "German", "und": "", "lat": "Latin", "pl": "Polish", "cz": "Czech"}
        langs = [lm.get(x, x) for x in r.get("language", [])]; langs = [x for x in langs if x]
        genre, needs = classify(text, langs, a == b, a, b, "pre1450")
        if not needs: continue
        seen.add(r["pid"])
        pid = r["pid"]
        add(dict(id="dach-mr-" + liblib.slug(pid, 70), institution=f"{r.get('provider')} (via Manuscriptorium)", shelfmark="; ".join(r.get("identifier", [])),
            title=title, date_start=a, date_end=b, date_basis=f"catalogue dcterms:created={r.get('created')}", place="Czech lands (provider: %s)" % r.get("provider"),
            language_script="; ".join(langs), genre=genre, iiif_manifest="", transcription="n", transcription_source="",
            licence=r.get("rights") or "", access_method="OAI-PMH", fetched="n", needs=",".join(needs), period="pre1450",
            notes=f"Manuscriptorium pid {pid}; record page {r.get('ref') or ''}; sets {','.join(r.get('sets', [])[:6])}" + ("; date range broad (>=100y)" if b - a >= 99 else "")))
        n += 1
    return n

def heidelberg():
    n = 0
    for f in sorted(glob.glob(str(CA / "heidelberg/*.json"))):
        d = json.load(open(f))
        if d.get("status") != 200: continue
        ds = [x for x in d.get("dates", []) + d.get("dateCreated", []) if x.strip()]
        pds = [parse_date(x) for x in ds]; pds = [p for p in pds if p]
        if not pds: continue
        # use the iso start/end years when given, else the broadest parsed
        a, b = min(p[0] for p in pds), max(p[1] for p in pds)
        if overlap_frac(a, b) < 0.5: continue
        ts = [t.strip() for t in d.get("titles", []) if t.strip() and t.strip() != "Bibliotheca Palatina"]
        title = ts[0] if ts else ""
        lm = {"ger": "German", "lat": "Latin", "fre": "French", "ita": "Italian", "dut": "Dutch", "gre": "Greek", "heb": "Hebrew"}
        langs = [lm.get(x, x) for x in d.get("lang", []) if len(x) == 3]
        text = " ".join(ts + d.get("topic", []) + d.get("genre", []))
        genre, needs = classify(text, langs, a == b, a, b, "pre1450")
        if not needs: continue
        i = d["id"]
        add(dict(id=f"dach-hd-{i}", institution="Universitaetsbibliothek Heidelberg (Bibliotheca Palatina)", shelfmark="; ".join(d.get("shelf", [])),
            title=title, date_start=a, date_end=b, date_basis=f"catalogue MODS dateIssued={ds}", place="; ".join(d.get("place", [])),
            language_script="; ".join(langs), genre=genre, iiif_manifest="", transcription="n", transcription_source="",
            licence="; ".join(d.get("licence", [])), access_method="download (METS/MODS public file)", fetched="n", needs=",".join(needs), period="pre1450",
            notes=f"METS https://digi.ub.uni-heidelberg.de/diglitData/mets/{i}.xml; viewer https://digi.ub.uni-heidelberg.de/diglit/{i}; DOI {''.join(d.get('doi', []))}; IIIF manifest and OAI sit behind a bot challenge (not used)" + ("; date range broad (>=100y)" if b - a >= 99 else "")))
        n += 1
    return n

if __name__ == "__main__":
    print("ecodices", ecod()); print("slub", slub()); print("oai", oaidc()); print("manuscriptorium", manuscriptorium()); print("heidelberg", heidelberg())
    for r in rows:
        mf = MAN / (r["id"] + ".json")
        if mf.exists(): r["fetched"] = "y"
    # de-dup ids
    out = {}
    for r in rows: out.setdefault(r["id"], r)
    rows = list(out.values())
    liblib.write_rows(B / "data_library/_parts/dach.csv", rows)
    import collections
    print(len(rows), "rows")
    print(collections.Counter(n for r in rows for n in r["needs"].split(",")))
    print(collections.Counter(r["id"].split("-")[1] for r in rows))
