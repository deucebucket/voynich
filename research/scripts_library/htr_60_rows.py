"""Build data_library/_parts/htr.csv (liblib.CATALOG_FIELDS) from: PAL catalogue export (CC BY), Jordanus hits,
Hill 1915 rows, CATMuS-Medieval shelfmarks, and HTR-United catalogue datasets (dataset-level rows are NOT
written here; see htr_datasets.csv). Every row comes from a response/file fetched by the sibling scripts."""
import re, csv, json, gzip, html, pathlib, collections, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
BASE = liblib.BASE
rows = []
ROM = {"XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16, "XI": 11}
SUP = {"¹": 1, "²": 2, "³": 3, "1": 1, "2": 2}
def clean(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
def span_from_string(ds):
    """Return (start, end, kind) from a catalogue date string like 's. XV¹ (copied in 1435)'."""
    yrs = [int(y) for y in re.findall(r"\b(1[2-5]\d\d)\b", ds)]
    m = re.search(r"s\.\s*(XVI|XV|XIV|XIII|XII|XI)(?:\s*[-–/]\s*(XVI|XV|XIV|XIII))?\s*([¹²³])?", ds)
    cent = None
    if m:
        c1 = ROM[m.group(1)]; c2 = ROM[m.group(2)] if m.group(2) else c1
        s = (c1 - 1) * 100 + 1; e = c2 * 100
        if m.group(3) and c1 == c2:
            h = SUP[m.group(3)]
            if h == 1: e = s + 49
            elif h == 2: s = s + 50
        cent = (s, e)
    if yrs:
        # explicit year(s) mentioned in the date field
        return min(yrs), max(yrs), "year"
    if cent: return cent[0], cent[1], "century"
    return None
def period(s, e):
    if e < 1350: return "early"
    if s > 1450: return "post1450"
    return "pre1450"
ASTRO = re.compile(r"astrolog|horoscop|planet|almanac|zodiac|astrolab|ephemer|sphere|sphaer|jupiter|saturn|volvel|conjunction|nativit|judici|eclips|geomanc|imagin", re.I)
TABLES = re.compile(r"tables?\b|tabul|alfons|computus|calend|kalend|algorism|abac|arithm|numer|toledan|canon", re.I)
# ---- PAL ----
pal = json.load(open(BASE / "data_library/finding_aids/pal_db_export.json")) if (BASE / "data_library/finding_aids/pal_db_export.json").exists() else None
if pal:
    db = {}
    for x in pal: db.update(x)
    for m in db["Manuscripts"]:
        if m["f_hidden"] == "T": continue
        ds = clean(m["f_date_string"])
        if m["f_date_num_start"] not in ("None", None, ""):
            try: sp = (int(m["f_date_num_start"][:4]), int(m["f_date_num_end"][:4] if m["f_date_num_end"] not in ("None", None, "") else m["f_date_num_start"][:4]), "numeric")
            except Exception: sp = span_from_string(ds)
        else: sp = span_from_string(ds)
        if not sp: continue
        s, e, kind = sp
        if period(s, e) != "pre1450": continue
        content = clean(m["f_content"])
        needs = ["finding_aid"]
        if ASTRO.search(content): needs.append("b_jupiter")
        if TABLES.search(content) or kind == "year": needs.append("a_numeral4")
        sm = m["f_fullms"]
        rows.append(dict(id=f"htr-pal-ms{m['id']}", institution=sm.split(",")[0] + (", " + sm.split(",")[1].strip() if sm.count(",") >= 2 else ""),
            shelfmark=sm, title=content[:160], date_start=s, date_end=e,
            date_basis=f"PAL catalogue date field: \"{ds[:140]}\" ({kind})", place=clean(m["f_place_compiled_string"])[:80],
            language_script="Latin (mostly)", genre="astronomy/astrology (Ptolemaica-containing MS)",
            iiif_manifest="", transcription="n", transcription_source="", licence="CC BY (PAL database export)",
            access_method="download (JSON export https://ptolemaeus.badw.de/api/db/export)", fetched="n", needs=",".join(needs), period="pre1450",
            notes=f"PAL ms id {m['id']}; https://ptolemaeus.badw.de/ms/{m['id']}; content: {content[:200]}"))
print("PAL rows", len(rows))
# ---- Jordanus ----
jh = collections.defaultdict(list)
for l in open(BASE / "data_library/finding_aids/jordanus_hits.jsonl", encoding="utf-8"):
    r = json.loads(l); jh[r["ms"]].append(r)
nj = 0
for ms, hs in jh.items():
    sm = hs[0]["shelfmark"]
    exact = [h for h in hs if h["field"].replace(" ", " ") in ("Precise date", "Date & place")]
    cent = [h for h in hs if h["field"] == "Century"]
    s = e = None; basis = ""
    if exact:
        ys = []
        for h in exact:
            ys += [int(y) for y in re.findall(r"(?<![\w.])(1[2-5]\d\d)(?!\d)", re.sub(r"TK \d+", "", h["value"]))]
        if ys:
            s, e = min(ys), max(ys)
            basis = "Jordanus field '%s': \"%s\"" % (exact[0]["field"].replace(" ", " "), "; ".join(sorted({h["value"] for h in exact}))[:120])
    if s is None and cent:
        v = cent[0]["value"]; m = re.match(r"(\d\d)(?:\^(\d))?(?:/(\d\d))?", v)
        if not m: continue
        c = int(m.group(1)); c2 = int(m.group(3)) if m.group(3) else c
        s, e = (c - 1) * 100 + 1, c2 * 100
        if m.group(2) and c == c2:
            if m.group(2) == "1": e = s + 49
            elif m.group(2) == "2": s += 50
        basis = "Jordanus field 'Century': \"%s\" (century-level only)" % v
    if s is None or period(s, e) != "pre1450": continue
    titles = hs[0]["titles"]; allt = titles + " " + " ".join(h["value"] for h in hs if h["field"] == "Contents")
    needs = ["finding_aid"]
    if ASTRO.search(allt): needs.append("b_jupiter")
    if TABLES.search(allt) or exact: needs.append("a_numeral4")
    rows.append(dict(id=f"htr-jordanus-{ms}", institution=sm.rsplit(",", 1)[0][:100], shelfmark=sm, title=titles[:180],
        date_start=s, date_end=e, date_basis=basis, place="", language_script="Latin/vernacular (per Jordanus)",
        genre="mathematical/astronomical (Jordanus)", iiif_manifest="", transcription="n", transcription_source="",
        licence="CC BY-SA 4.0 (PAL/Jordanus)", access_method="REST (public search form GET /jordanus/filter)", fetched="n",
        needs=",".join(needs), period="pre1450",
        notes=f"https://ptolemaeus.badw.de/jordanus/ms/{ms}; persons: {hs[0]['persons'][:100]}; incipit sample: {hs[0]['incipits'][:100]}"))
    nj += 1
print("Jordanus rows", nj)
# ---- Hill ----
nh = 0
for i, r in enumerate(csv.DictReader(open(BASE / "data_library/finding_aids/hill1915_rows.csv", encoding="utf-8"))):
    s, e = int(r["date_start"]), int(r["date_end"])
    if period(s, e) != "pre1450": continue
    ctx = r["context"]
    needs = ["finding_aid", "a_numeral4"] + (["b_jupiter"] if re.search(r"astrolog|astronom|kalendar|calendar|tables", ctx, re.I) else [])
    rows.append(dict(id=f"htr-hill1915-{i+1:03d}", institution=r["shelfmark"].split(",")[0], shelfmark=r["shelfmark"], title=ctx[:140],
        date_start=s, date_end=e, date_basis=f"Hill 1915 table entry date: \"{r['date_text']}\" (OCR text of Hill, Development of the Arabic Numerals in Europe, Tables VI-XIII)",
        place="", language_script="Latin/vernacular", genre="manuscript with early Hindu-Arabic numerals (Hill tables)",
        iiif_manifest="", transcription="n", transcription_source="", licence="1915 text, public domain original; archive.org copy labelled CC BY-ND 4.0",
        access_method="download (archive.org djvu text)", fetched="y", needs=",".join(needs), period="pre1450",
        notes="OCR-derived shelfmark/date; verify against the page image before use; context: " + ctx[:160]))
    nh += 1
print("Hill rows", nh)
# ---- Wikidata ----
WD = re.compile(r"astro|calend|almanac|zodiac|comput|horoscop|planet|sphere|sphaer|ephem|alfons|volvel|bloodlet|algor|abacus|astrolab|kalend|nicomach|arithm", re.I)
nw = 0
for r in csv.DictReader(open(BASE / "data_library/finding_aids/wikidata_mss_1350_1450.csv", encoding="utf-8")):
    if not WD.search(r["label"] + " " + r["genre"]): continue
    y = int(r["inception"][:4])
    needs = ["finding_aid"] + (["b_jupiter"] if ASTRO.search(r["label"]) or re.search(r"astro|calend|almanac|zodiac", r["label"], re.I) else []) + (["a_numeral4"] if re.search(r"table|calend|algor|abacus|arithm|comput", r["label"], re.I) else [])
    man = r["manifest"].split(" | ")[0] if r["manifest"] else ""
    rows.append(dict(id=f"htr-wd-{r['qid']}", institution=r["collection"][:100], shelfmark=r["inventory"] or r["qid"], title=r["label"][:180], date_start=y, date_end=y,
        date_basis=f"Wikidata P571 inception {r['inception']} (as stated in Wikidata; first-of-year values are usually century/decade approximations)", place="",
        language_script="", genre=r["genre"][:60], iiif_manifest=man, transcription="n", transcription_source="", licence="CC0 (Wikidata)",
        access_method="REST (Wikidata SPARQL)", fetched="n", needs=",".join(needs), period=period(y, y), notes=f"https://www.wikidata.org/wiki/{r['qid']}"))
    nw += 1
print("Wikidata rows", nw)
# ---- CATMuS Medieval (per shelfmark) ----
agg = {}
for fn in sorted((BASE / "data_library/_cache/htr/catmus").glob("*.jsonl.gz")):
    for l in gzip.open(fn, "rt", encoding="utf-8"):
        r = json.loads(l); t = r["text"]
        a = agg.setdefault(r["shelfmark"], dict(n=0, rum=0, d4=0, a75b=0, planet=0, cent=set(), lang=set(), script=set(), genre=set(), proj=set(), shards=set()))
        a["n"] += 1; a["cent"].add(r["century"]); a["lang"].add(r["language"]); a["script"].add(r["script_type"]); a["genre"].add(r["genre"]); a["proj"].add(r["project"]); a["shards"].add(r["shard"].split("/")[-1].split(".H-")[0])
        if any(c in t for c in "ꝝꝜꝵꝶ"): a["rum"] += 1
        if "ꝛ" in t: a["a75b"] += 1
        if re.search(r"4", t): a["d4"] += 1
        if any(0x2609 <= ord(c) <= 0x2653 for c in t): a["planet"] += 1
nc = 0
for sm, a in sorted(agg.items()):
    cs = sorted(c for c in a["cent"] if c)
    if not cs: continue
    s, e = (cs[0] - 1) * 100 + 1, cs[-1] * 100
    needs = (["d_rum"] if a["rum"] else []) + (["a_numeral4"] if a["d4"] else []) + (["b_jupiter"] if a["planet"] else [])
    if "Tab" in "".join(a["genre"]) or "Calend" in "".join(a["genre"]): needs.append("t2_table")
    rows.append(dict(id="htr-catmus-" + liblib.slug(sm, 70), institution=sm.split(",")[0] + (", " + sm.split(",")[1].strip() if sm.count(",") >= 2 else ""), shelfmark=sm,
        title=f"CATMuS Medieval lines: {a['n']} lines; genre {'/'.join(sorted(a['genre']))}", date_start=s, date_end=e,
        date_basis=f"CATMuS metadata 'century' = {','.join(map(str, cs))} (century-level only)", place="", language_script="%s / %s" % ("/".join(sorted(a["lang"])), "/".join(sorted(a["script"]))),
        genre="/".join(sorted(a["genre"])), iiif_manifest="", transcription="y", transcription_source="CATMuS Medieval (HF CATMuS/medieval; project %s)" % "/".join(sorted(a["proj"])),
        licence="CC-BY-4.0", access_method="download (HF parquet, text columns)", fetched="y", needs=",".join(needs) or ("d_rum" if any(l in ("Latin",) for l in a["lang"]) else "finding_aid"), period=period(s, e),
        notes=f"lines={a['n']}; lines with rum chars (U+A75D/A75C/A775/A776)={a['rum']}; U+A75B lines={a['a75b']}; lines containing digit 4={a['d4']}; planet/zodiac sign lines={a['planet']}; page/IIIF link not provided by dataset"))
    nc += 1
print("CATMuS shelfmark rows", nc)
# ---- Old French/Latin MS list with IIIF manifests (Zenodo 7234399 ManuscriptsIIIF.csv) ----
ni = 0
for i, r in enumerate(csv.DictReader(open(BASE / "data_library/texts/htr/gt_free_eval_oldfrench/ManuscriptsIIIF.csv", encoding="utf-8"))):
    if r["century"] not in ("14", "15"): continue
    c = int(r["century"]); s, e = (c - 1) * 100 + 1, c * 100
    nm = r["name"]; inst = nm.split(". ")[0] + ". " + (nm.split(". ")[1].split(",")[0] if ". " in nm else "")
    rows.append(dict(id=f"htr-mssiiif-{i:05d}", institution=inst[:100], shelfmark=nm.split(",")[-1].strip() if "," in nm else nm, title=nm[:180], date_start=s, date_end=e,
        date_basis=f"century={r['century']} in Zenodo 7234399 ManuscriptsIIIF.csv (century-level only)", place="", language_script=r["lang"], genre="(not stated)",
        iiif_manifest=r["manifest"], transcription="n", transcription_source="", licence="CC-BY-4.0 (Zenodo 7234399 list); image rights per holding library",
        access_method="IIIF (manifest URL listed; not re-fetched here)", fetched="n", needs="d_rum,finding_aid" if r["lang"] == "Latin" else "finding_aid", period=period(s, e),
        notes="from the evaluation-corpus manuscript list of 'Ground-truth free evaluation of HTR on Old French and Latin medieval literary manuscripts'; content/genre unknown; Gallica hosts may challenge scripts"))
    ni += 1
print("ManuscriptsIIIF rows", ni)
liblib.write_rows(BASE / "data_library/_parts/htr.csv", rows)
print("total rows", len(rows), collections.Counter(r["period"] for r in rows))
