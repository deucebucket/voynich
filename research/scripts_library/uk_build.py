"""Build data_library/_parts/uk.csv from the caches written by uk_*.py harvesters (re-runnable)."""
import sys, re, json, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
C = liblib.BASE / "data_library/_cache"
rows = []

# ---------------- date parsing ----------------
QUAL = [(r"first quarter", 0, 25), (r"second quarter", 25, 50), (r"third quarter", 50, 75), (r"(fourth|last) quarter", 75, 100),
        (r"first half", 0, 50), (r"second half", 50, 100), (r"beginning|early|start", 0, 33), (r"\bmid(dle)?\b", 33, 67),
        (r"\bend\b|late|close", 67, 100)]
def parse_date(s):
    """-> (start,end) or None. Handles 'Nth century [qual]', years, 'c. YYYY', ranges."""
    if not s: return None
    s = str(s).lower()
    s = re.sub(r"(\d{1,2})(st|nd|rd|th)(\s*(?:or|and|to|-|–)\s*)(?=(?:early |late |mid |middle )?\d{1,2}(?:st|nd|rd|th)[ -]*cent)", r"\1\2 century\3", s)
    spans = []
    for m in re.finditer(r"(\d{1,2})(?:st|nd|rd|th)?[ -]*(?:cent(?:ury|\.)?|c\.)|\b(1[0-6]\d\d)\b", s):
        if m.group(2):
            y = int(m.group(2)); spans.append((y, y)); continue
        c = int(m.group(1))
        if c < 9 or c > 17: continue
        base = (c - 1) * 100
        tail = re.split(r"\d", s[m.end():m.end() + 28])[0]
        head = s[max(0, m.start() - 26):m.start()]
        lo, hi = 0, 100
        for pat, a, b in QUAL:
            if re.search(pat, tail.split(";")[0].split(",")[0] if False else tail) or re.search(pat, head):
                lo, hi = a, b; break
        spans.append((base + lo, base + hi))
    if not spans: return None
    return min(a for a, b in spans), max(b for a, b in spans)

def period(s, e):
    if e < 1350: return "early"
    if s > 1450: return "post1450"
    return "pre1450"

# ---------------- classification ----------------
def classify(text, lang="", title=None):
    t = (text or "").lower(); needs = []; genre = []
    ttl = (title if title is not None else (text or "")[:120]).lower()
    def has(*w): return any(re.search(w_, t) for w_ in w)
    astro = has(r"astrolog", r"horoscop", r"zodiac", r"planet", r"nativit", r"volvelle", r"geomanc", r"astronom", r"sacrobosco", r"astrolabe", r"equatori", r"alfonsine", r"toledan", r"nujum", r"falak", r"\bz[iī]j", r"ephemer", r"almanac", r"almanach", r"palmistry")
    comp = has(r"computus", r"compotus", r"computist", r"cisio", r"lunar", r"easter table")
    cal = has(r"calendar", r"kalend", r"calender")
    if cal or comp or has(r"almanac", r"almanach"):
        genre.append("calendar/almanac/computus")
        if comp or (cal and astro) or has(r"almanac", r"almanach"): needs.append("a_numeral4")
        if astro: needs.append("b_jupiter")
    if astro or has(r"\bsphere\b"):
        genre.append("astronomy/astrology")
        needs += ["b_jupiter", "a_numeral4"]
    if has(r"\btables?\b") and (re.search(r"tables?", ttl) or astro or comp):
        genre.append("tables"); needs.append("t2_table")
    if has(r"bloodlet", r"phlebot", r"uroscop", r"urine", r"\bvein", r"medic", r"physic", r"leech", r"surg", r"hippocrat", r"galen", r"avicenna", r"tibb", r"\bfever", r"regimen", r"antidot"):
        genre.append("medicine"); needs += ["b_jupiter"] if has(r"bloodlet", r"phlebot", r"astrolog", r"zodiac", r"planet") else []
    if has(r"recipe", r"receipt", r"receptar", r"cookery", r"remedies", r"secrets"):
        genre.append("recipes"); needs.append("t2_recipe")
    if has(r"herbal", r"herbari", r"plant", r"simples", r"materia medica", r"macer", r"circa instans", r"botanic"):
        genre.append("herbal"); needs.append("t2_herbal")
    if has(r"account", r"ledger", r"rental", r"cartulary", r"inventor", r"survey"):
        genre.append("accounts/inventory"); needs += ["a_numeral4", "c_merchant", "t2_inventory"]
    if has(r"charter", r"\bdeed", r"notar", r"testament", r"letters? patent"):
        genre.append("charter/notarial"); needs += ["c_merchant", "t2_inventory"]
    if has(r"poem", r"verse", r"romance", r"chaucer", r"piers", r"langland", r"carol", r"lyric", r"epic", r"alexander", r"legendary", r"gower", r"lydgate", r"chronicle in verse", r"canterbury", r"\brose\b"):
        genre.append("verse/literature"); needs.append("t2_verse")
    if has(r"seal", r"signet", r"merchant", r"matrix", r"brass"):
        genre.append("seal/merchant-mark object"); needs.append("c_merchant")
    l = (lang or "").lower()
    if has(r"arabic", r"hebrew", r"persian", r"syriac", r"greek", r"coptic", r"ethiopic", r"armenian", r"slavonic", r"turkish", r"sanskrit", r"tamil") or re.search(r"arabic|hebrew|persian|syriac|greek|coptic|ethiopic|armenian|slavonic|turkish|sanskrit|tamil", l):
        needs.append("t2_nonlatin")
    if "latin" in l:
        if not genre or "seal/merchant-mark object" not in genre:
            needs.append("d_rum")
    if has(r"bible", r"psalter", r"hours", r"breviar", r"missal", r"gospel", r"sermon", r"theolog", r"commentar", r"statut", r"canon law", r"decretal", r"sentences"):
        genre.append("religious/legal/scholastic")
    needs = list(dict.fromkeys(needs))
    return "; ".join(dict.fromkeys(genre)) or "other/unclassified", ",".join(needs)

def add(**k):
    rows.append(k)

# ---------------- Bodleian ----------------
BODL = C / "uk_bodleian_meta.jsonl"
nb = 0
if BODL.exists():
    for l in BODL.open():
        r = json.loads(l); md = r["md"]
        ds = md.get("Date Statement") or ""
        pd = parse_date(ds)
        if not pd and r.get("navDate"):
            m_ = re.match(r"(\d{3,4})-", r["navDate"])
            if not m_: continue
            y = int(m_.group(1)); pd = (y, y); ds = ds or f"navDate {r['navDate'][:10]}"
        if not pd: continue
        s, e = pd
        p = period(s, e)
        title = md.get("Title") or r.get("description") or ""
        if p == "post1450" and r["coll"] != "incunabula": continue
        if p == "early": continue
        if (e - s) > 160: continue
        text = " ".join([title, md.get("Description", ""), md.get("Contents", ""), md.get("Slide Roll Title", ""), r.get("label") or ""])
        genre, needs = classify(text, md.get("Language", ""))
        if p == "post1450":
            if "b_jupiter" not in needs and "calendar" not in genre: continue
            needs = "ref_printed"
        sm = md.get("Shelfmark") or r["label"]
        uid = re.search(r"manifest/([0-9a-f-]+)\.json", r["id"]).group(1)
        slide = "35mm" in (md.get("Digitization Project", "") + md.get("Collection", "")) or r["pages"] <= 2
        add(id="uk-bodl-" + uid[:8], institution="Bodleian Libraries, University of Oxford", shelfmark=sm, title=title[:200],
            date_start=s, date_end=e, date_basis=f'catalogue: "Date Statement: {ds}" (IIIF manifest metadata{"; navDate " + r["navDate"][:4] if r.get("navDate") else ""})',
            place=md.get("Place of Origin", ""), language_script=md.get("Language", ""), genre=genre, iiif_manifest=r["id"],
            transcription="n", transcription_source="", licence=(re.search(r"CC BY[- A-Z]*[0-9.]+", r.get("attribution", "")) or [r.get("attribution", "")[:80]])[0],
            access_method="IIIF-v2", fetched="n", needs=needs or "", period=p,
            notes=(f"{r['pages']} images" + ("; single-image/slide record (35mm), little text" if slide else "") + f"; collection {r['coll']}; manifest ~400 KB so not stored; metadata cached in _cache/uk_bodleian_meta.jsonl"))
        nb += 1

# ---------------- Wellcome ----------------
W = C / "uk_wellcome.json"
nw = 0
if W.exists():
    for r in json.load(open(W)):
        locs = [(i, l) for i in r.get("items", []) for l in i.get("locations", [])]
        sm = next((l.get("shelfmark") for i, l in locs if l.get("shelfmark") and re.match(r"(WMS|MS)[ .]", l["shelfmark"])), None)
        if not sm: continue
        iiif = next((l["url"] for i, l in locs if l.get("locationType", {}).get("id") == "iiif-presentation"), "")
        lab = [x["label"] for x in r.get("production", [])]
        desc = re.sub(r"<[^>]+>", " ", r.get("description") or "")
        pd = parse_date(" ".join(lab)) or None
        basis = f'catalogue production label: "{lab[0]}"' if lab and pd else ""
        if not pd:
            pd = parse_date(r.get("title", "") + " " + desc[:300])
            if pd: basis = "catalogue title/description text"
        if not pd: continue
        s, e = pd; p = period(s, e)
        if p != "pre1450" or (e - s) > 160: continue
        langs = ", ".join(x["label"] for x in r.get("languages", []))
        lic = next(((l.get("license") or {}).get("label") for i, l in locs if (l.get("license") or {}).get("label")), "")
        genre, needs = classify(r["title"] + " " + desc + " " + " ".join(g["label"] for g in r.get("genres", [])), langs or sm)
        place = "; ".join(pl for x in r.get("production", []) for pl in [p_["label"] for p_ in x.get("places", [])])
        add(id="uk-wellcome-" + r["id"], institution="Wellcome Collection", shelfmark=sm, title=(r["title"] + " - " + desc[:140]).strip(" -")[:200],
            date_start=s, date_end=e, date_basis=basis + (f" ({lab[0]})" if lab and "label" not in basis else ""), place=place, language_script=langs,
            genre=genre, iiif_manifest=iiif, transcription="n", licence=lic or "see manifest", access_method="IIIF-v2" if iiif else "REST",
            fetched="n", needs=needs, period=p, notes=f"catalogue API work id {r['id']}; " + ("" if iiif else "no digitised IIIF location in API; catalogue record only"))
        nw += 1

# ---------------- V&A ----------------
VA = C / "uk_vam.json"
nv = 0
if VA.exists():
    seen = set()
    for r in json.load(open(VA)):
        if r["systemNumber"] in seen: continue
        seen.add(r["systemNumber"])
        ot = r["objectType"]; title = r.get("_primaryTitle") or ""
        pdte = r.get("_primaryDate") or ""
        ok = ot in ("Seal", "Seal matrix", "Seal impression", "Signet ring", "Manuscript", "Manuscript page", "Seal and handle") or "seal" in ot.lower() or (ot == "Brass rubbing" and re.search(r"merchant|wool|mercer|draper|woolman|vintner", title, re.I))
        if not ok: continue
        pd = parse_date(pdte)
        if not pd: continue
        s, e = pd; p = period(s, e)
        if p != "pre1450" or (e - s) > 150: continue
        isseal = "seal" in ot.lower() or "signet" in ot.lower() or "brass" in ot.lower()
        genre, needs = ("seal/merchant-mark object", "c_merchant") if isseal else classify(title + " " + ot, "latin")
        pl = r.get("_primaryPlace", "")
        add(id="uk-vam-" + r["systemNumber"], institution="Victoria and Albert Museum", shelfmark=r["accessionNumber"], title=f"{ot}: {title}"[:200],
            date_start=s, date_end=e, date_basis=f'V&A API _primaryDate: "{pdte}"', place=pl, language_script="", genre=genre,
            iiif_manifest=(r.get("_images") or {}).get("_iiif_presentation_url", ""), transcription="n", licence="V&A: images/data per collections.vam.ac.uk terms (non-commercial research; check per record)",
            access_method="REST+IIIF-v2" if (r.get("_images") or {}).get("_iiif_presentation_url") else "REST", fetched="n", needs=needs, period=p,
            notes=f"V&A API v2 systemNumber {r['systemNumber']}; objectType {ot}; seals/rings: look for merchant's marks or monograms in the image")
        nv += 1

# ---------------- Europeana ----------------
EUR = []
for f in ("uk_europeana.json", "uk_europeana2.json"):
    if (C / f).exists(): EUR += json.load(open(C / f))
ne = 0; seen = set()
pas_n = 0; sdhk_n = 0
for i in EUR:
    if i["id"] in seen: continue
    seen.add(i["id"])
    prov = (i.get("dataProvider") or [""])[0]
    title = " | ".join(i.get("title", []))[:200]
    yrs = [int(y) for y in i.get("year", []) if str(y).isdigit() and len(str(y)) == 4]
    if not yrs: continue
    y0, y1 = min(yrs), max(yrs)
    if y1 - y0 > 200: continue
    s, e = y0, y1
    if not (1350 <= s <= 1450 or 1350 <= e <= 1450): continue
    rights = (i.get("rights") or [""])[0]
    url = i.get("edmIsShownAt") or i.get("guid", "")
    base = dict(institution=f"{prov} via Europeana", shelfmark=i["id"], title=title, date_start=s, date_end=e,
                date_basis=f'Europeana YEAR field {i.get("year")} (provider-supplied)', licence=rights, transcription="n", fetched="n", period="pre1450")
    if "Portable Antiquities" in prov:
        desc = " ".join(i.get("dcDescription", []))
        if not re.search(r"seal|signet|merchant", title, re.I) or re.search(r"post[- ]medieval", title, re.I): continue
        # Europeana YEAR is a coarse period bucket for PAS; use only dates stated in the record description
        pdd = parse_date(" ".join(re.findall(r"[^.]*\b(?:1[34]\d\d|1[345]th)[^.]*\.?", desc)[:2]))
        if not pdd or pdd[1] - pdd[0] > 120 or pdd[1] < 1350 or pdd[0] > 1450: continue
        base["date_start"], base["date_end"] = pdd
        base["date_basis"] = "PAS record description text (Europeana dcDescription) states date: " + re.sub(r"\s+", " ", " ".join(re.findall(r"[^.]*\b(?:1[34]\d\d|1[345]th)[^.]*\.?", desc)[:1]))[:160]
        pas_n += 1
        add(id="uk-pas-" + re.sub(r"[^A-Za-z0-9]", "", i["id"].split("_")[-1]), place="England/Wales (PAS find)", genre="seal/merchant-mark object", needs="c_merchant",
            access_method="REST (Europeana record API)", notes=f"PAS find record via Europeana (record page {url}); check object image for merchant mark/seal device", **base)
        ne += 1; continue
    if "National Archives of Sweden" in prov or "Härnösand" in prov:
        txt = title + " " + " ".join(i.get("dcDescription", []))
        if not re.search(r"merchant|burgher|köpman|borgare|inventor|account|räkenskap|seal|sigill|vapenbok|armorial|ledger|toll|customs", txt, re.I) and "vapenbok" not in title.lower(): continue
        if sdhk_n >= 60: continue
        sdhk_n += 1
        genre = "armorial" if "vapenbok" in title.lower() else "charter/notarial"
        add(id="uk-eu-" + re.sub(r"[^A-Za-z0-9]", "", i["id"])[-24:], place="Sweden", language_script="Latin/Old Swedish (per SDHK regest; unverified)", genre=genre, needs="c_merchant,t2_inventory,d_rum" if genre != "armorial" else "c_merchant",
            access_method="REST (Europeana record API)", notes=f"Swedish medieval charter/regest (SDHK) or armorial via Europeana; {url}", **base)
        ne += 1; continue
    if not re.search(r"Wales|Scotland|Edinburgh|Chester Beatty|Library|University|Bodleian|Cambridge|Finnish Literature", prov): continue
    # libraries / archives: keep all in-range
    genre, needs = classify(title, "")
    add(id="uk-eu-" + re.sub(r"[^A-Za-z0-9]", "", i["id"])[-24:], place=", ".join(i.get("country", [])), language_script="", genre=genre, needs=needs,
        iiif_manifest=("https://images.is.ed.ac.uk/luna/servlet/iiif/m/" + url.split("/detail/")[1] + "/manifest") if "images.is.ed.ac.uk" in url else "",
        access_method="REST (Europeana record API)" + ("+IIIF-v2" if "images.is.ed.ac.uk" in url else ""),
        notes=f"via Europeana record API; {url}" + ("; NLW manifest host damsssl.llgc.org.uk is behind a bot challenge so manifest not retrievable; viewer page is public" if "Wales" in prov else ""), **base)
    ne += 1


# ---------------- Rylands (Luna) ----------------
RY = C / "uk_rylands.json"
nr = 0
if RY.exists():
    grp = {}
    for r in json.load(open(RY)):
        f = {}
        for x in r["fieldValues"]:
            for k, v in x.items(): f[k] = " | ".join(v)
        key = f.get("Reference Number") or f.get("Parent Work Title") or r["displayName"]
        key = (f.get("Current Repository", "")[:30], key, f.get("Parent Work Title", "")[:60])
        g = grp.setdefault(key, {"f": f, "r": r, "n": 0}); g["n"] += 1
    for (repo, ref, ptitle), g in grp.items():
        f = g["f"]; r = g["r"]
        cat = f.get("Category of Material", "")
        dc = f.get("Date Created", "")
        pd = parse_date(dc)
        if not pd: continue
        s, e = pd; p = period(s, e)
        if (e - s) > 160 or p == "early": continue
        text = " ".join([ptitle, f.get("Alternative Parent Work Title", ""), f.get("Description", ""), f.get("Subject", ""), f.get("Image Title", "")])
        genre, needs = classify(text, f.get("Language", "") or {"lat": "latin"}.get((f.get("Language Code", "")[:3]), "") )
        if p == "post1450":
            if "Printed" not in cat or not re.search(r"astronom|astrolog|calendar|almanac|ephemer|tables|computus", text, re.I): continue
            needs = "ref_printed"
        elif "Manuscript" not in cat and "manuscript" not in f.get("Sub-Category", "").lower(): continue
        lic = re.search(r"licenses/([a-z-]+)/([0-9.]+)", f.get("Access Rights", ""))
        add(id="uk-ryl-" + re.sub(r"[^A-Za-z0-9]", "", ref)[:30] + "-" + re.sub(r"[^A-Za-z0-9]", "", r["id"])[-8:], institution=f.get("Current Repository", "John Rylands Library / University of Manchester")[:80],
            shelfmark=ref, title=(ptitle + " / " + f.get("Alternative Parent Work Title", ""))[:200], date_start=s, date_end=e, date_basis=f'catalogue "Date Created: {dc}" (Luna record)',
            place=f.get("Creation Site", ""), language_script=f.get("Language", f.get("Language Code", "")), genre=genre, iiif_manifest=r.get("iiifManifest", ""),
            transcription="n", licence=("CC " + lic.group(1).upper() + " " + lic.group(2)) if lic else "see record (Access Rights field)", access_method="REST (Luna JSON)+IIIF-v2", fetched="n",
            needs=needs, period=p, notes=f"{g['n']} page-image records seen in harvest; manifest given is for one page image (Luna is image-level); Luna collection {f.get('Collection Code', '')}")
        nr += 1

# ---------------- TNA Discovery ----------------
TN = C / "uk_tna.json"
nt = 0
if TN.exists():
    for r in json.load(open(TN)):
        txt = (r.get("description") or "") + " " + (r.get("title") or "") + " " + (r.get("note") or "")
        mm = re.search(r"merchant'?s?'? marks?|mark of the merchant", txt, re.I)
        ser = r["catalogueLevel"] <= 3 and re.search(r"account|ledger|customs", r.get("title") or "", re.I) and re.search(r"merchant|guild|gild|company|customs|port|mercer|staple", r.get("title") or "", re.I)
        if not (mm or ser): continue
        pd = parse_date(r.get("coveringDates") or "") or ((int(r["numStartDate"]) // 10000, int(r["numEndDate"]) // 10000) if r.get("numStartDate") else None)
        if not pd: continue
        s, e = pd
        if e < 1350 or s > 1450: continue
        if mm and (e - s) > 30: continue
        if not mm and not (1300 <= s <= 1450): continue
        add(id="uk-tna-" + re.sub(r"[^A-Za-z0-9]", "", r["id"])[:32], institution=(r.get("heldBy") or ["The National Archives"])[0], shelfmark=r.get("reference") or "",
            title=re.sub(r"\s+", " ", (r.get("title") or r.get("description") or ""))[:200], date_start=s, date_end=e,
            date_basis=f'TNA Discovery coveringDates "{r.get("coveringDates")}"' + (f'; description: "{re.sub(chr(10), " ", txt)[:180].strip()}"' if mm else ""),
            place="; ".join(r.get("places") or []), language_script="", genre="seal/merchant-mark description (finding aid)" if mm else "accounts/ledgers (collection- or series-level finding aid)",
            iiif_manifest="", transcription="n", licence="TNA Discovery catalogue data, Open Government Licence v3.0 (catalogue text only; no open images located)", access_method="REST",
            fetched="n", needs="c_merchant,finding_aid" if mm else "a_numeral4,c_merchant,finding_aid", period="pre1450",
            notes="finding aid only: catalogue record, not digitised through this API; " + ("covering dates are long; only part inside 1350-1450" if (e - s) > 100 else ""))
        nt += 1


# ---------------- Durham ----------------
DU = C / "uk_durham_meta.jsonl"
nd = 0
if DU.exists():
    for l in DU.open():
        r = json.loads(l); md = r["md"]
        ds = md.get("Published") or md.get("Date") or md.get("Date Statement") or ""
        pd = parse_date(ds)
        if not pd:
            continue
        s, e = pd; p = period(s, e)
        if p != "pre1450" or (e - s) > 160: continue
        text = " ".join([r["label"] or "", r.get("description") or "", r.get("trail") or ""] + list(md.values()))
        genre, needs = classify(text, "latin" if re.search(r"Cathedral Library|Hunter|Cosin", r.get("trail", "") + (r["label"] or "")) else "")
        uid = r["id"].split("/")[-2] if r["id"].endswith("/manifest") else r["id"][-12:]
        add(id="uk-durham-" + uid, institution="Durham University Library / Durham Cathedral Library", shelfmark=r["label"] or "", title=((r["label"] or "") + (" - " + md.get("Title", "") if md.get("Title") else ""))[:200],
            date_start=s, date_end=e, date_basis=f'manifest metadata "Published: {ds}"', place=md.get("Place of Origin", ""), language_script=md.get("Language", ""),
            genre=genre, iiif_manifest=r["id"], transcription="n", licence=(r.get("license") or "see manifest") + (" ; " + (r.get("attribution") or "")[:80] if r.get("attribution") else ""),
            access_method="IIIF-v2", fetched="n", needs=needs, period=p, notes=f"{r['pages']} canvases; collection trail: {r.get('trail')}; manifest ~400 KB so not stored; metadata cached in _cache/uk_durham_meta.jsonl; catalogue link {r.get('related') or ''}"[:400])
        nd += 1


# ---------------- Cambridge Digital Library ----------------
CU = C / "uk_cudl_meta.jsonl"
nc = 0
if CU.exists():
    for l in CU.open():
        r = json.loads(l); md = r["md"]
        ds = md.get("Date of Creation") or ""
        pd = parse_date(ds)
        if not pd and md.get("Abstract"):
            ds = "abstract: " + md["Abstract"][:160]; pd = parse_date(md["Abstract"][:160])
        if not pd: continue
        s, e = pd; p = period(s, e)
        if p != "pre1450" or (e - s) > 160: continue
        title = md.get("Title") or r["label"] or ""
        text = " ".join([title, md.get("Subject(s)", ""), md.get("Abstract", ""), md.get("Format", "")])
        genre, needs = classify(text, md.get("Language(s)", ""))
        cm = md.get("Classmark") or r["label"]
        if "medievalmedicalrecipes" in r["colls"]:
            genre = (genre + "; " if genre != "other/unclassified" else "") + "medical recipes"; needs = ",".join(dict.fromkeys((needs.split(",") if needs else []) + ["t2_recipe"]))
        add(id="uk-cudl-" + r["id"].rsplit("/", 1)[1], institution="Cambridge University Library (Cambridge Digital Library)", shelfmark=cm, title=title[:200],
            date_start=s, date_end=e, date_basis=f'manifest metadata "Date of Creation: {ds}"', place=md.get("Origin Place", ""), language_script=(md.get("Language(s)", "") + ("; " + md["Script"][:80] if md.get("Script") else "")),
            genre=genre, iiif_manifest=r["id"].replace("http://", "https://"), transcription="n", licence="CUDL: " + (r.get("attribution") or "see manifest attribution")[:160], access_method="IIIF-v2",
            fetched="n", needs=needs, period=p, notes=f"{r['pages']} canvases; CUDL IIIF collections {', '.join(r['colls'])}; manifest ~500 KB so not stored; CUDL web search/viewer pages return 403 to scripts (not used), /iiif/ endpoints open")
        nc += 1

# dedupe on id
out = {}
for r in rows: out.setdefault(r["id"], r)
rows = list(out.values())
for r in rows:
    if (liblib.BASE / "data_library/manifests" / (r["id"] + ".json")).exists():
        r["fetched"] = "y"; r["notes"] = (r.get("notes", "") + "; manifest stored in data_library/manifests/").strip("; ")
liblib.write_rows(liblib.BASE / "data_library/_parts/uk.csv", rows)
print("rows", len(rows), "cudl", nc, "durham", nd, "ryl", nr, "tna", nt, "bodl", nb, "wellcome", nw, "vam", nv, "europeana", ne)
print(collections.Counter(r["period"] for r in rows))
print(collections.Counter(n for r in rows for n in r["needs"].split(",") if n))
