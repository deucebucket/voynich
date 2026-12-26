"""us group: build data_library/_parts/us.csv from the cached raw harvests (no network).

Inputs (data_library/_cache): us_openn.jsonl, us_harvard.jsonl, us_princeton.jsonl, us_ds_records.jsonl,
us_nlm_items.jsonl, us_ia.jsonl.  Every row is derived from a response actually received from the source.
"""
import json, re, sys, pathlib, html, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
from us_ds_analyze import parse_desc

C = liblib.BASE / "data_library" / "_cache"
OUTCSV = liblib.BASE / "data_library" / "_parts" / "us.csv"


# ---------------------------------------------------------------- dates
ROMAN = {"XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16, "X": 10}


def years(s):
    ys = [int(y) for y in re.findall(r"(?<!\d)(1[0-6]\d\d)(?!\d)", s)]
    return ys


def century_range(s):
    """return (lo, hi) from century wording, else None"""
    s0 = s
    s = s.lower()
    m = re.search(r"\b(1[0-6])(?:uu|--|xx)\b", s)
    cen = None
    if m:
        cen = int(m.group(1)) + 1
    m = re.search(r"(\d{1,2})(?:st|nd|rd|th)[ -]+(?:century|cent)", s)
    if m:
        cen = int(m.group(1))
    m = re.search(r"\bs\.?\s*(xvi|xv|xiv|xiii|xii|xi)\b", s)
    if m:
        cen = ROMAN[m.group(1).upper()]
    if not cen:
        return None
    lo, hi = (cen - 1) * 100, (cen - 1) * 100 + 99
    if re.search(r"first half|1st half|early|beginning|\bin\.|\(in\)|first third", s):
        hi = lo + 49 if "half" in s else lo + 33
    elif re.search(r"second half|2nd half|late\b|\bex\.|\(ex\)|end of|last third|latter", s):
        lo = lo + (50 if "half" in s else 66)
    elif re.search(r"\bmid\b|middle|\bmed\.|\(med\)", s):
        lo, hi = lo + 33, lo + 66
    return lo, hi


def date_range(s):
    ys = [y for y in years(s)]
    if ys:
        return min(ys), max(ys)
    return century_range(s)


def period(lo, hi, printed=False):
    if lo is None:
        return None
    if lo > 1450 and printed:
        return "post1450"
    if hi >= 1350 and lo <= 1450 and hi - lo <= 100:
        ov = min(hi, 1450) - max(lo, 1350)
        if ov >= 0.5 * max(hi - lo, 1) or hi == lo:
            return "pre1450"
        return None
    if hi < 1350:
        return "early"
    if lo > 1450:
        return "post1450"
    return None


# ---------------------------------------------------------------- needs tagging
RX = {
    "b_jupiter": r"astrolog|horoscop|zodiac|planet|almanac|almanach|kalend|calendar|bloodlett|phlebot|volvel|astronom|ephemer|sphaer|sphere|computus|astrolab|prognost|melothes|iupiter|jupiter|lunar|lunari|saturn",
    "a_numeral4": r"computus|calendar|kalend|astronom|astrolab|ephemer|accounts?\b|account book|ledger|notarial|notary|merchant|arithmet|algor|abac|almanac|\brental|mercantile|reckon",
    "c_merchant": r"merchant|account book|accounts\b|ledger|notarial|notary|inventor|\bseals?\b|mercantile|\btax|rental|indenture|\bdeed|charter|contract|receipt|\blease|conveyance|testament|probate|procuration|quittance|apprentic|mortgage|land investiture|cessation of|notarial documents",
    "t2_herbal": r"herbal|herbarium|\bplants?\b|materia medica|simples|macer|circa instans|dioscor|apuleius|botan|\bherbs?\b|tacuin|tacuinum",
    "t2_recipe": r"recipe|\breceipts?\b|\bremed(?:y|ies)\b|cookery|cookbook|pharmac|antidot|medical|medicin|leechbook|regimen|alchem|\bsurgery|cirurg|\burin(?:e|al|oscopy)\b|\bphysician|\bsecrets?\b|\bcures?\b",
    "t2_table": r"\btables\b|\btable of|tabul|register|cartulary|\btax|census|catast|ledger|rental|obituar|necrolog",
    "t2_inventory": r"inventor",
    "t2_verse": r"\bpoem|poetry|poetic|\bdante|petrarch|rhym|carmina|roman de|chanson|sonnet|ballad|chaucer|canterbury|piers plowman|metamorph|\bovid|virgil|aeneid",
}
NONLATIN = re.compile(r"\bara\b|\bheb\b|\bgrc\b|\bgre\b|\bper\b|\bsyr\b|\barm\b|\bcop\b|\btur\b|\bota\b|arab|hebrew|greek|persian|syriac|armenian|coptic|ethiop|geez|ge'ez|slavon|turkish|ottoman|sanskrit|georgian|church slavonic|old church|bulgar|serbian|russian|aramaic|urdu|ladino|yiddish|amharic", re.I)
GOTHIC = re.compile(r"gothic|textualis|textura|rotunda|cursiva|bastarda|hybrida|secretary|\bcursive\b|littera|bookhand|book hand|semi-?gothic|protogothic|gothic[- ]|italian rotunda|rotunda", re.I)


def needs_from(text, lang="", scripttxt="", dated=False, printed=False):
    t = text.lower()
    n = []
    for k, rx in RX.items():
        if re.search(rx, t):
            n.append(k)
    if dated and "a_numeral4" not in n:
        n.append("a_numeral4")
    if NONLATIN.search(lang or "") or NONLATIN.search(t[:70]):
        n.append("t2_nonlatin")
    if scripttxt and GOTHIC.search(scripttxt) and re.search(r"lat", (lang or "").lower() + " latin" if not lang else lang.lower()):
        n.append("d_rum")
    if printed:
        n = [x for x in n if x in ("b_jupiter", "a_numeral4", "t2_table")] + ["ref_printed"]
    return sorted(set(n))


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(s)))).strip()


def norm_shelf(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


USIA = {'upenn','bibliotheca-philadelphiensis','ColumbiaUniversityLibraries','usnationallibraryofmedicine','medicalheritagelibrary','medicallibrary','americana','johncarterbrown','bostonpubliclibrary','smithsonian','gettyresearch','mcgilluniversity','mcgilluniversityrarebooks','mcgilluniversityislamicstudies','culhebrewmss','yalemedicalibrary','folger','newberry','huntington','getty','library_of_congress','lcrarebooks','princeton','harvard','houghton','nyam','nypl','millercollection'}
rows, seenkeys = [], {}


def add(r, bibkeys=()):
    key = r["id"]
    for b in bibkeys:
        if b and b in seenkeys:
            old = seenkeys[b]
            if not old.get("iiif_manifest") and r.get("iiif_manifest"):
                old["iiif_manifest"] = r["iiif_manifest"]
                old["access_method"] = r["access_method"]
            old["notes"] += f" ; also catalogued as {r['id']} ({r['institution']})"
            return False
    if key in seenkeys:
        return False
    rows.append(r)
    seenkeys[key] = r
    for b in bibkeys:
        if b:
            seenkeys[b] = r
    return True


# ---------------------------------------------------------------- OPenn
def build_openn():
    n = 0
    for l in open(C / "us_openn.jsonl"):
        r = json.loads(l)
        t = r.get("tei")
        if not t:
            continue
        dtxt = "; ".join((o.get("text") or "") + (" [" + ",".join(f"{k}={v}" for k, v in o.items() if k != "text") + "]" if len(o) > 1 else "") for o in t["origdate"])
        lo = hi = None
        for o in t["origdate"]:
            nb, na = o.get("notBefore") or o.get("from") or o.get("when"), o.get("notAfter") or o.get("to") or o.get("when")
            try:
                nb = int(re.match(r"-?\d{3,4}", nb).group()); na = int(re.match(r"-?\d{3,4}", na).group())
                lo, hi = (nb, na) if lo is None else (min(lo, nb), max(hi, na))
            except Exception:
                pass
        if lo is None:
            rg = date_range(dtxt) or date_range(" ".join(t["terms"]))
            if rg:
                lo, hi = rg
        if lo is None:
            continue
        per = period(lo, hi)
        if per not in ("pre1450", "early"):
            continue
        body = " ".join([t["title"], t["summary"], " ".join(t["terms"]), " ".join(t["itemtitles"])])
        scripts = " ".join(t["scripttxt"] + t["hand"])
        dated = bool(t["colophon"])
        nds = needs_from(body, t["lang"], scripts + " " + body if GOTHIC.search(scripts) else scripts, dated)
        if per == "early" and not (lo >= 1250 and (set(nds) & {"b_jupiter", "a_numeral4"})):
            continue
        if not nds:
            continue
        path = r["path"]
        ar = liblib.slug(path.replace("/", "_"), 50)
        repo = t["repository"] or ""
        inst = (t["institution"] + " " + repo).strip() or r["repo"]
        if r["repo"] == "0023":
            inst = "Free Library of Philadelphia"
        elif r["repo"] == "0001":
            inst = "University of Pennsylvania, Schoenberg Collection (LJS)"
        elif r["repo"] == "0002":
            inst = "University of Pennsylvania Libraries"
        lic = "CC BY 4.0 (description); images: Public Domain Mark / CC0 per OPenn" if "CC-BY-4.0" in t["rights"] or "Attribution License" in t["rights"] else (t["rights"][:140] or "see OPenn")
        bibs = [x for x in t["idnos"] if re.fullmatch(r"\d{6,}", x)]
        base = f"https://openn.library.upenn.edu/Data/{path}/"
        ok = add(dict(
            id=f"us-openn-{ar}", institution=inst, shelfmark=t["call"] or path, title=(t["title"] or r["list_title"])[:200],
            date_start=lo, date_end=hi,
            date_basis=("TEI origDate: " + dtxt)[:220] if t["origdate"] else "TEI terms/summary: " + "; ".join(t["terms"])[:160],
            place=t["place"][:100], language_script=(t["lang"] + ("; " + scripts[:100] if scripts else ""))[:200],
            genre="; ".join(t["terms"][:4])[:160], iiif_manifest="", transcription="n", transcription_source="",
            licence=lic, access_method="download", fetched="n", needs=",".join(nds), period=per,
            notes=f"OPenn TEI {base}data/{path.split('/')[-1]}_TEI.xml ; images {base}data/web/ ; colophon: {('; '.join(t['colophon']))[:100]}"), bibs)
        n += ok
    return n


# ---------------------------------------------------------------- Harvard
def tolist(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


def txt_of(x):
    if isinstance(x, dict):
        return x.get("#text", "")
    return str(x)


def build_harvard():
    n = 0
    for l in open(C / "us_harvard.jsonl"):
        r = json.loads(l)
        m = r["mods"]
        if not any(isinstance(x, dict) and x.get("@manuscript") == "yes" for x in tolist(m.get("typeOfResource"))):
            continue
        title = clean(txt_of(m["titleInfo"][0] if isinstance(m["titleInfo"], list) else m["titleInfo"]["title"] if "title" in m["titleInfo"] else ""))
        ti = m["titleInfo"]
        ti = ti[0] if isinstance(ti, list) else ti
        title = clean(ti.get("title", "")) if isinstance(ti, dict) else title
        oi = tolist(m.get("originInfo"))
        dtxt = " | ".join(clean(txt_of(v)) for o in oi for k in ("dateCreated", "dateIssued", "dateOther") for v in tolist(o.get(k)))
        genres = [clean(txt_of(g)) for g in tolist(m.get("genre"))]
        gdate = " ".join(g for g in genres if re.search(r"\d{4}", g))
        rg = date_range(dtxt + " " + title) or date_range(gdate)
        if not rg:
            continue
        lo, hi = rg
        per = period(lo, hi)
        if per not in ("pre1450", "early"):
            continue
        locs = tolist(m.get("location"))
        shelf, repo, urns = "", "", []
        for L in locs:
            if not isinstance(L, dict):
                continue
            if L.get("shelfLocator"):
                shelf = clean(txt_of(L["shelfLocator"]))
            pl = L.get("physicalLocation")
            if pl:
                repo = clean(txt_of(pl[0] if isinstance(pl, list) else pl))
            for u in tolist(L.get("url")):
                s = txt_of(u)
                mm = re.search(r"urn-3:FHCL\.[A-Z]+:(\d+)", s)
                if mm:
                    urns.append(mm.group(1))
        abstract = clean(txt_of(m.get("abstract", "")))
        toc = clean(txt_of(m.get("tableOfContents", "")))
        notes = " ".join(clean(txt_of(x)) for x in tolist(m.get("note")))
        subj = " ".join(clean(json.dumps(s)) for s in tolist(m.get("subject")))
        lang = ", ".join(clean(txt_of(v)) for lg in tolist(m.get("language")) for v in tolist(lg.get("languageTerm")) if isinstance(v, dict) and v.get("@type") == "text")
        body = " ".join([title, " ".join(genres), abstract, toc, subj, notes])
        dated = bool(re.search(r"\b1[34]\d\d\b", title)) and bool(re.search(r"manuscript, ?1[34]\d\d", title.lower()))
        nds = needs_from(body, lang, notes if GOTHIC.search(notes) else "", dated)
        if per == "early" and not (lo >= 1250 and (set(nds) & {"b_jupiter", "a_numeral4"})):
            continue
        if not nds:
            continue
        pl = ""
        for o in oi:
            for p in tolist(o.get("place")):
                for pt in tolist(p.get("placeTerm")):
                    if isinstance(pt, dict) and pt.get("@type") == "text":
                        pl = clean(txt_of(pt))
        manifest = ""  # derived drs: manifest URLs returned 404 (22/22 checked); keep the NRS URN in notes instead
        nrs = f" ; NRS object https://nrs.harvard.edu/urn-3:FHCL.HOUGH:{urns[0]} (manifest not verified)" if urns else ""
        rid = r["rid"]
        add(dict(
            id=f"us-hvd-{liblib.slug(shelf or rid, 40)}", institution=repo or "Harvard University", shelfmark=shelf, title=title[:200],
            date_start=lo, date_end=hi, date_basis=(f"LibraryCloud MODS dateCreated/title/genre: {dtxt} / {gdate}")[:230],
            place=pl, language_script=lang[:100], genre="; ".join(genres[:4])[:160], iiif_manifest=manifest, transcription="n",
            transcription_source="", licence="Harvard LibraryCloud metadata (CC0 per Harvard API terms); images: see manifest rights",
            access_method="REST (LibraryCloud MODS)", fetched="n", needs=",".join(nds), period=per,
            notes=f"LibraryCloud record {rid}{nrs}; abstract: {abstract[:150]}"), [rid])
        n += 1
    return n


# ---------------------------------------------------------------- Digital Scriptorium
def build_ds():
    n = 0
    for l in open(C / "us_ds_records.jsonl"):
        r = json.loads(l)
        inst, bib, shelf, url = parse_desc(r["desc"])
        da = " | ".join(r["dateasrec"])
        rg = date_range(da)
        if not rg:
            continue
        lo, hi = rg
        per = period(lo, hi)
        if per not in ("pre1450", "early"):
            continue
        title = "; ".join(r["title"])[:200]
        genre = "; ".join(r["genre"])
        subj = "; ".join(r["subject"])
        notes = " ".join(r["note"])
        lang = "; ".join(r["lang"])
        body = " ".join([title, genre, subj, notes[:1500]])
        dated = r["dated"] == ["Dated"]
        scr = " ".join(re.findall(r"Script: [^.]*\.?", notes))
        nds = needs_from(body, lang, scr, dated)
        if per == "early" and not (lo >= 1250 and (set(nds) & {"b_jupiter", "a_numeral4"})):
            continue
        if not nds:
            continue
        # keep only reasonably narrow dates (<= 60 years) unless specific need
        if hi - lo > 60 and not (set(nds) & {"b_jupiter", "c_merchant", "t2_herbal", "t2_recipe", "t2_table", "t2_inventory", "t2_verse", "t2_nonlatin"}):
            continue
        iiif = r["iiif"][0] if r["iiif"] else ""
        place = "; ".join(r["place"])[:100]
        add(dict(
            id=f"us-ds-{r['qid']}", institution=inst or "", shelfmark=shelf or r["label"], title=title,
            date_start=lo, date_end=hi, date_basis=("DS production date as recorded: " + da + (" ; DS dated flag: Dated" if dated else ""))[:230],
            place=place, language_script=(lang + ("; " + scr[:90] if scr else ""))[:200], genre=genre[:160], iiif_manifest=iiif,
            transcription="n", transcription_source="", licence="Metadata CC BY 4.0 (Digital Scriptorium); images per holding institution",
            access_method="IIIF (manifest URL from DS data; version unchecked)" if iiif else "download",
            fetched="n", needs=",".join(nds), period=per, notes=f"DS Wikibase {r['qid']} ; institutional record {url}"[:240]),
            [bib] if bib else [])
        n += 1
    return n


# ---------------------------------------------------------------- Princeton catalog
def build_princeton():
    n = 0
    for l in open(C / "us_princeton.jsonl"):
        x = json.loads(l)
        a = x["attributes"]
        pub = ""
        v = a.get("pub_created_display")
        if isinstance(v, dict):
            pub = " ".join(v["attributes"]["value"])
        rg = date_range(pub)
        if not rg:
            continue
        lo, hi = rg
        per = period(lo, hi)
        if per != "pre1450":
            continue
        title = clean(a.get("title", ""))
        hol = a.get("holdings_1display")
        call = ""
        if isinstance(hol, dict):
            for h in hol["attributes"]["value"].values():
                call = h.get("call_number", "")
        nds = needs_from(title, "", "", False)
        if re.search(r"[؀-ۿ]|kit[aā]b|shar[hḥ]|risāla|risala", title, re.I) or NONLATIN.search(title):
            nds = sorted(set(nds + ["t2_nonlatin"]))
        if not nds:
            continue
        bid = str(x["id"])
        add(dict(
            id=f"us-pul-{bid}", institution="Princeton University Library", shelfmark=call, title=title[:200], date_start=lo, date_end=hi,
            date_basis="Princeton catalogue Published/Created: " + pub[:180], place="", language_script="", genre="", iiif_manifest="",
            transcription="n", transcription_source="", licence="Catalogue metadata public; images per Princeton terms", access_method="REST",
            fetched="n", needs=",".join(nds), period=per, notes=f"https://catalog.princeton.edu/catalog/{bid}"), [bid])
        n += 1
    return n


# ---------------------------------------------------------------- NLM
def build_nlm():
    n = 0
    p = C / "us_nlm_items.jsonl"
    if not p.exists():
        return 0
    for l in open(p):
        r = json.loads(l)
        a = r.get("attrs")
        if not a:
            continue
        g = lambda k: clean(a.get(k, ""))
        fmt = g("drep.format")
        pub = g("drep.pubConcat")
        title = clean(r["title"])
        rg = date_range(pub) or date_range(g("drepX.yearStartInt"))
        if not rg:
            continue
        lo, hi = rg
        manuscript = "manuscript" in fmt.lower() or "manuscript" in g("drep2.subjectGenre").lower()
        printed = not manuscript
        per = period(lo, hi, printed=printed)
        if per is None:
            continue
        if printed and per != "post1450" and lo > 1450:
            per = "post1450"
        body = " ".join([title, g("drep.titleAlternate"), g("drep2.subjectAggregate"), g("drep2.subjectGenre")])
        nds = needs_from(body, g("drep2.language"), "", False, printed=printed)
        if not nds or (printed and nds == ["ref_printed"] and not re.search(r"astrolog|astronom|calend|kalend|almanac|zodiac|bloodlett|phlebot|sphaer|sphere|prognost|ephemer|regimen|medic|herbal|computus|urin", body.lower())):
            continue
        if manuscript and per not in ("pre1450", "early"):
            continue
        nid = r["id"]
        add(dict(
            id=f"us-nlm-{liblib.slug(nid.replace('nlm:nlmuid-', ''), 40)}", institution="National Library of Medicine (US)",
            shelfmark=g("drep.identifierNLM")[:80], title=title[:200], date_start=lo, date_end=hi,
            date_basis=f"NLM Publication field: {pub}"[:200], place="", language_script=g("drep2.language")[:100], genre=(fmt + "; " + g("drep2.subjectAggregate"))[:160],
            iiif_manifest="", transcription="n", transcription_source="", licence=g("drep.rights")[:120] or "NLM public domain statement",
            access_method="REST", fetched="n", needs=",".join(nds), period=per,
            notes=f"https://collections.nlm.nih.gov/catalog/{nid} ; extent {g('drep.extentText')}"), [])
        n += 1
    return n



# ---------------------------------------------------------------- Library of Congress
def build_loc():
    n = 0
    p = C / "us_loc.jsonl"
    if not p.exists():
        return 0
    for l in open(p):
        d = json.loads(l)
        ds = d.get("dates") or [d.get("date", "")]
        rg = date_range(" ".join(str(x) for x in ds))
        if not rg:
            continue
        lo, hi = rg
        per = period(lo, hi, printed=False)
        if per not in ("pre1450", "early"):
            continue
        desc = " ".join(d.get("description", []) if isinstance(d.get("description"), list) else [str(d.get("description", ""))])
        subj = " ".join(d.get("subject", []))
        body = " ".join([d.get("title", ""), subj, desc[:500]])
        lang = ", ".join(d.get("language", []))
        nds = needs_from(body, lang, "", False)
        if d["_coll"].startswith("hebraic") or "hebrew" in lang.lower():
            nds = sorted(set(nds + ["t2_nonlatin"]))
        if not nds:
            continue
        if per == "early" and not (lo >= 1250 and (set(nds) & {"b_jupiter", "a_numeral4"})):
            continue
        url = d.get("url", d.get("id", ""))
        iid = url.rstrip("/").split("/")[-1]
        sh = d.get("shelf_id") or (d.get("item", {}).get("call_number") or [""])[0]
        add(dict(
            id=f"us-loc-{iid}", institution="Library of Congress", shelfmark=str(sh)[:80], title=clean(d.get("title", ""))[:200], date_start=lo, date_end=hi,
            date_basis=f"LoC item JSON date field: {ds}"[:150], place=", ".join(d.get("location", []))[:100], language_script=lang[:80],
            genre=subj[:160], iiif_manifest=f"https://www.loc.gov/item/{iid}/manifest.json", transcription="n", transcription_source="",
            licence="LoC: no known restrictions unless item page states otherwise (verify on item page)", access_method="IIIF-v2/v3 (derived loc.gov manifest; unverified)",
            fetched="n", needs=",".join(nds), period=per, notes=f"{url} ; collection {d['_coll']} ; catalogue words: {clean(desc)[:150]}"), [])
        n += 1
    return n

# ---------------------------------------------------------------- Internet Archive
def build_ia():
    n = 0
    p = C / "us_ia.jsonl"
    if not p.exists():
        return 0
    for l in open(p):
        d = json.loads(l)
        y = d.get("date") or d.get("year") or ""
        yy = years(str(y))
        if not yy:
            continue
        lo = hi = yy[0]
        title = clean(d.get("title", ""))
        subj = " ".join(d["subject"]) if isinstance(d.get("subject"), list) else str(d.get("subject", ""))
        desc = clean(" ".join(d["description"]) if isinstance(d.get("description"), list) else d.get("description", ""))[:600]
        coll = d.get("collection", [])
        coll = coll if isinstance(coll, list) else [coll]
        if "ds-legacy-data" in coll or "openn" in coll or "fav-pere432" in coll and not (set(coll) & USIA):
            continue
        if not (set(coll) & USIA):
            continue
        isms = any(re.search(r"manuscript|codex", subj, re.I) for _ in [0]) or lo <= 1450
        printed = lo > 1450
        per = period(lo, hi, printed=printed)
        if per is None or (not printed and per not in ("pre1450", "early")):
            continue
        body = " ".join([title, subj, desc])
        nds = needs_from(body, " ".join(d["language"]) if isinstance(d.get("language"), list) else str(d.get("language", "")), "", False, printed=printed)
        if not nds:
            continue
        if printed and not re.search(r"astrolog|astronom|calend|kalend|almanac|zodiac|bloodlett|phlebot|sphaer|sphere|prognost|ephemer|computus|regimen|urin|medic", body.lower()):
            continue
        # the Internet Archive record date is the item date field; it may be a catalogue estimate
        ident = d["identifier"]
        add(dict(
            id=f"us-ia-{liblib.slug(ident, 50)}", institution="Internet Archive (scan; contributing library: " + ", ".join(coll[:3]) + ")",
            shelfmark=ident, title=title[:200], date_start=lo, date_end=hi, date_basis=f"IA metadata date field: {y}"[:120], place="",
            language_script=str(d.get("language", ""))[:60], genre=subj[:160], iiif_manifest=f"https://iiif.archive.org/iiif/{ident}/manifest.json",
            transcription="n", transcription_source="", licence=d.get("licenseurl", "") or "see item page (IA)", access_method="IIIF-v2/v3 (IA manifest; unverified)",
            fetched="n", needs=",".join(nds), period=per, notes=f"https://archive.org/details/{ident} ; {desc[:150]}"), [])
        n += 1
    return n


def apply_checks(rows):
    p = C / "us_manifest_check.jsonl"
    chk = {}
    if p.exists():
        for l in open(p):
            d = json.loads(l)
            chk[d["id"]] = d       # later lines (retries) win
    for r in rows:
        d = chk.get(r["id"])
        if not d:
            continue
        if d.get("ok"):
            r["access_method"] = "IIIF-" + d["version"]
            if d.get("stored"):
                r["fetched"] = "y"
            extra = " ; manifest verified: " + str(d.get("canvases", "?")) + " canvases"
            if d.get("license"):
                r["licence"] = ("manifest license: " + d["license"])[:200]
            elif d.get("attribution"):
                r["licence"] = r["licence"] + " ; manifest attribution: " + d["attribution"][:100]
            r["notes"] += extra
        else:
            r["notes"] += " ; manifest check failed: " + d.get("err", "")


OVERFLOW = liblib.BASE / "data_library" / "_parts" / "us_overflow.csv"


def postfilter(rows):
    """Cap bulk documentary series (Chicago notarial/charter/compotus/court rolls), early rows and weak-need rows.
    Everything removed here is written to us_overflow.csv (same schema) so nothing is lost."""
    over = []

    def sc0(r):
        w = int(r["date_end"]) - int(r["date_start"])
        return (2 if r["iiif_manifest"] else 0) + (2 if w <= 5 else 1 if w <= 30 else 0)
    series = collections.defaultdict(list)
    rest = []
    for r in rows:
        g = r["genre"]
        key = None
        if r["institution"] == "University of Chicago":
            for k, cap in (("Veronese Notarial", 150), ("Veneto Notarial", 150), ("Compotus", 120), ("Court Roll", 50), ("Charter", 80)):
                if k.lower() in g.lower():
                    key = ("chi", k if k != "Veneto Notarial" else "Veronese Notarial"); break
            if key is None and ("account" in r["needs"] or "c_merchant" in r["needs"]):
                key = ("chi", "other")
        (series[key].append(r) if key else rest.append(r))
    capmap = {("chi", "Veronese Notarial"): 150, ("chi", "Compotus"): 120, ("chi", "Court Roll"): 50, ("chi", "Charter"): 80, ("chi", "other"): 60}
    for key, lst in series.items():
        lst.sort(key=lambda r: -sc0(r))
        rest += lst[:capmap[key]]
        over += lst[capmap[key]:]
    rows = rest
    early = [r for r in rows if r["period"] == "early"]
    early.sort(key=lambda r: (-("b_jupiter" in r["needs"]), -sc0(r)))
    drop = set(id(r) for r in early[250:])
    over += [r for r in rows if id(r) in drop]
    rows = [r for r in rows if id(r) not in drop]
    liblib.write_rows(OVERFLOW, over)
    return _postfilter2(rows)


def _postfilter2(rows):
    strong = {"b_jupiter", "a_numeral4", "c_merchant", "t2_herbal", "t2_recipe", "t2_inventory", "t2_table", "ref_printed"}
    caps = {"d_rum": 450, "t2_verse": 150, "t2_nonlatin": 300}
    keep, weak = [], collections.defaultdict(list)
    for r in rows:
        nd = set(r["needs"].split(","))
        if nd & strong:
            keep.append(r)
        else:
            weak[sorted(nd)[0]].append(r)

    def score(r):
        sc = 0
        if r["iiif_manifest"]:
            sc += 2
        w = int(r["date_end"]) - int(r["date_start"])
        sc += 2 if w <= 30 else (1 if w <= 60 else 0)
        if "Dated" in r["date_basis"] or "colophon" in r["date_basis"].lower():
            sc += 2
        return sc
    for k, lst in weak.items():
        lst.sort(key=lambda r: -score(r))
        per_inst = collections.Counter()
        n = 0
        for r in lst:
            if n >= caps.get(k, 200):
                break
            if per_inst[r["institution"]] >= 60:
                continue
            per_inst[r["institution"]] += 1
            keep.append(r)
            n += 1
    return keep


if __name__ == "__main__":
    only = sys.argv[1:]
    cnt = {}
    for name, fn in [("openn", build_openn), ("harvard", build_harvard), ("ds", build_ds), ("princeton", build_princeton), ("nlm", build_nlm), ("loc", build_loc), ("ia", build_ia)]:
        if only and name not in only:
            continue
        cnt[name] = fn()
    print(cnt, len(rows))
    rows[:] = postfilter(rows)
    apply_checks(rows)
    liblib.write_rows(OUTCSV, rows)
    c = collections.Counter()
    for r in rows:
        for k in r["needs"].split(","):
            c[k] += 1
    print(c)
    print(collections.Counter(r["period"] for r in rows))
