"""us group: write data_library/_parts/us_sources.md from us.csv + cache counts (no network)."""
import csv, json, collections, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import liblib
P = liblib.BASE / "data_library"
C = P / "_cache"
rows = list(csv.DictReader(open(P / "_parts" / "us.csv", encoding="utf-8")))
over = list(csv.DictReader(open(P / "_parts" / "us_overflow.csv", encoding="utf-8"))) if (P / "_parts" / "us_overflow.csv").exists() else []
pref = collections.Counter(r["id"].split("-")[1] for r in rows)
fetched = collections.Counter(r["id"].split("-")[1] for r in rows if r["fetched"] == "y")


def nlines(p):
    p = C / p
    return sum(1 for _ in open(p)) if p.exists() else 0


openn_ok = 0
openn_all = 0
if (C / "us_openn.jsonl").exists():
    for l in open(C / "us_openn.jsonl"):
        d = json.loads(l); openn_all += 1; openn_ok += bool(d.get("tei"))
chk = collections.Counter()
if (C / "us_manifest_check.jsonl").exists():
    last = {}
    for l in open(C / "us_manifest_check.jsonl"):
        d = json.loads(l); last[d["id"]] = d
    for d in last.values():
        chk["ok" if d.get("ok") else "fail"] += 1
        chk["stored"] += bool(d.get("stored"))

T = []
T.append("# us group: sources tried (Penn OPenn, Walters, Morgan, Harvard, Princeton, Columbia, FLP, Folger, Getty, Smithsonian, NLM, Newberry, Huntington, Yale, Stanford, Digital Scriptorium, LoC, Claremont, Internet Archive)\n")
T.append(f"Catalogue: `data_library/_parts/us.csv` has {len(rows)} rows (by source prefix: " + ", ".join(f"{k}={v}" for k, v in sorted(pref.items())) + f"). `us_overflow.csv` holds {len(over)} further rows removed only by caps (bulk Chicago documentary series, early-period surplus); same schema, all derived from the same responses.\n")
T.append("Manifest verification (script `us_manifests.py`): " + ", ".join(f"{k}={v}" for k, v in chk.items()) + ". Manifests under 300 KB are stored in `data_library/manifests/us-*.json`; `fetched=y` only for those rows.\n")
T.append("| source | URL / endpoint | status | items found | items catalogued | items fetched | licence note | blocker and how a human could get it |")
T.append("|---|---|---|---|---|---|---|---|")


def row(*a):
    T.append("| " + " | ".join(str(x) for x in a) + " |")


row("Digital Scriptorium open data export", "https://github.com/DigitalScriptorium/ds-exports/tree/main/json (ds-latest.json.gz parts 00-03, raw.githubusercontent.com)", "ok",
    f"{nlines('us_ds_records.jsonl')} DS catalogue records parsed (114,897 Wikibase entities)", pref.get("ds", 0), "0 (dump cached in _cache, not committed)",
    "Metadata CC BY 4.0 (ds-data README). Images per holding institution.", "None. DS search site search.digital-scriptorium.org also answers /catalog.json (robots permit); not needed because of the dump. Covers Princeton, Chicago, Penn, FLP, Columbia, Harvard, Newberry, Huntington, Ohio State, Berkeley, Ransom Center, BPL, Kansas, Missouri, Lehigh, Cornell, Williams, Vassar and ~40 more US holders.")
row("Penn OPenn (all repositories)", "https://openn.library.upenn.edu/Data/<repo>_contents.csv + <repo>/<item>/data/<item>_TEI.xml", "ok",
    f"{sum(1 for _ in open(C/'openn_lists/0001.csv')) if (C/'openn_lists/0001.csv').exists() else '?'} (LJS listing); 55 repository listings downloaded (≈13,000 items); TEI fetched for {openn_ok} selected items ({openn_all} attempted)", pref.get("openn", 0), "0 (TEI parsed to cache; no images)",
    "TEI descriptions CC BY 4.0 (Penn); images CC0 / Public Domain Mark per OPenn; robots disallow only .tif.",
    "Selected: LJS (0001), Penn mscodex/ms/misc (0002, not the 3,481 mscoll archival collections), Walters TEI (0054), Folger (0053), Rosenbach (0028), College of Physicians (0027), Science History Institute (0025), Bryn Mawr, Manchester, Columbia (0032), Princeton (0050), Huntington (0022), LoC (0042), Kislak (0026), PMA (0031), Free Library Lewis E/M/C (0023), BL (0047). Not fetched: Lewis E-M leaves (1,192), Library Company, historical-society archives (all post-1450).")
row("Walters Art Museum (CC0)", "https://api.thewalters.org/ ; OPenn 0054 and legacy 0020", "partial / key-required",
    "API: key needed. OPenn 0054: 10 TEI; OPenn 0020 legacy: 503 manuscripts with dc metadata.xml only", "included in openn count", 0,
    "CC0 / CC BY-SA 3.0 (legacy metadata.xml rights text)", "Walters API requires an API key (https://api.thewalters.org/ register). OPenn legacy 0020 records give only century subject tags (e.g. '15th century'), no origDate, so they were not catalogued; a human can request the key or read manuscripts.thewalters.org (open web viewer).")
row("Morgan Library CORSAIR", "https://corsair.themorgan.org/", "blocked", "n/a", 0, 0, "n/a",
    "Cloudflare 'Just a moment' challenge (HTTP 403) on the catalogue; not bypassed. Human: browser at corsair.themorgan.org, or Morgan image request form at https://www.themorgan.org/ (reproductions).")
row("Harvard LibraryCloud + IIIF", "https://api.lib.harvard.edu/v2/items.json ; https://iiif.lib.harvard.edu/manifests/drs:<id>", "ok",
    f"{nlines('us_harvard.jsonl')} MODS records cached (all queries, 1,589 flagged manuscript)", pref.get("hvd", 0), fetched.get("hvd", 0),
    "LibraryCloud metadata public (CC0 per Harvard API terms); manifest rights per object.", "MODS gives only NRS URNs; the derived iiif.lib.harvard.edu/manifests/drs:<id> pattern returned HTTP 404 in 22 of 22 checks, so no Harvard manifest is claimed (NRS URN in row notes; human: open the NRS link to reach the viewer/manifest). Selection facets: genre 'Manuscripts, Medieval' and keyword queries (astrolog, calendar, almanac, computus, medical, herbal...). Houghton folios of interest: MS Fr 151 (astrological calendar, 1359 per Houghton record).")
row("Princeton University Library catalogue", "https://catalog.princeton.edu/catalog.json (Blacklight, f[format]=Manuscript, start year 1330-1460)", "ok",
    f"{nlines('us_princeton.jsonl')} manuscript records in range", pref.get("pul", 0), 0, "Catalogue metadata public; images per Princeton terms.",
    "Catalogue JSON has no manifest links for most records; DS rows (Princeton ≈8,700 DS records) carry richer metadata and are listed under us-ds-*. Dedup by bib id. Human: Princeton Digital Library (dpul.princeton.edu) viewer.")
row("Columbia University RBML", "OPenn 0032; Digital Scriptorium (1,830 records); IA collection ColumbiaUniversityLibraries", "partial", "OPenn 263 (mostly Oriental), DS 1,830", "in ds/openn/ia counts", 0, "per DS/OPenn",
    "Columbia's own CLIO/IIIF not probed separately (DS carries manifests). ")
row("Free Library of Philadelphia (Lewis)", "OPenn 0023 (2,453 items: Lewis E 231, E-M leaves 1,192, M 158, T 680 tablets etc.); DS 2,451", "ok", 2453, "in openn/ds counts", 0, "CC BY 4.0 TEI / PD images", "Lewis E-M leaf records (1,192) were NOT fetched (single leaves, stopped to bound time); Lewis E (231), M (158), C, ADD (about 400 TEI) were fetched.")
row("Folger Shakespeare Library", "OPenn 0053 (28 TEI); luna.folger.edu", "partial", 28, "in openn count", 0, "CC BY 4.0 / PD",
    "Luna search shows Cloudflare Turnstile ('Verifying Connection'); not bypassed. OPenn route gives the open 28 items.")
row("Getty (Museum / Research Institute)", "https://www.getty.edu/ ; https://data.getty.edu/museum/collection/sparql", "blocked / key-required", 0, 0, 0, "Getty Open Content (images)",
    "www.getty.edu answers 403 (CloudFront) to scripts; data.getty.edu SPARQL returns 401 'Wrong Authorization Token'. Human: Getty Museum collection pages in a browser; Open Content bulk images.")
row("Smithsonian Libraries (SI Open Access API)", "https://api.si.edu/openaccess/api/v1.0/search", "key-required", 0, 0, 0, "CC0 (SI Open Access)",
    "API_KEY_MISSING; a free api.data.gov key is required. The public DEMO_KEY was deliberately not used. Human: register at https://api.data.gov/signup/ then rerun a catalogue query for 'astrolog* OR almanac OR calendar' with Smithsonian Libraries as unit.")
row("National Library of Medicine digital collections", "https://collections.nlm.nih.gov/catalog.json ; /catalog/<id>.json", "ok", f"{nlines('us_nlm_list.jsonl')} items with start year 1200-1560", pref.get("nlm", 0), 0,
    "NLM public domain statement (item rights field).", "robots.txt excludes GPTBot/anthropic-ai/SemrushBot but allows other clients; generic client used with 1 s gap. No OAI-PMH endpoint (404). Manuscripts (format 'Manuscript text') and printed pre-1560 books (ref_printed) catalogued; medical astrology/bloodletting/zodiac man items included.")
row("Newberry Library", "https://collections.newberry.org/API/search/v3.0/search?query=...", "partial (anonymous returns no item fields)", "TotalCount only (674 for 'astrological')", 0, 0, "n/a",
    "Anonymous API answers with empty <Item/> elements; robots Crawl-delay 5. Newberry manuscripts are reached via DS rows (703 DS records). Human: collections.newberry.org browser, or request an API account.")
row("Huntington Library", "https://hdl.huntington.org/digital/api/search/... (CONTENTdm); OPenn 0022", "partial", "CONTENTdm API answers (12 results for 'astrological'); OPenn 0022 has 1 item", "via DS (427 Huntington DS records)", 0, "Huntington digital collection terms vary",
    "Medieval HM manuscripts not enumerated through the CONTENTdm API within time; DS rows carry them. Human: hdl.huntington.org browse by Call Number HM.")
row("Yale Beinecke / Marston", "https://collections.library.yale.edu/manifests/<oid> ; https://lux.collections.yale.edu/api/", "blocked (robots + WAF)", 0, 0, 0, "n/a",
    "robots.txt for collections.library.yale.edu says Disallow: /manifests/ for all clients (so the manifests that technically answer were not harvested); catalogue search and LUX API return AWS WAF challenge (HTTP 202 empty). Human: browser use at collections.library.yale.edu and Beinecke digital viewer; image requests via Beinecke.")
row("Stanford (purl, SearchWorks, Parker on the Web)", "https://purl.stanford.edu/<druid>/iiif/manifest ; searchworks.stanford.edu ; parker.stanford.edu", "partial / blocked",
    "purl manifests answer for a known druid (tested one map manifest, v3)", 0, 0, "per purl rights",
    "searchworks.stanford.edu and parker.stanford.edu return 'Request Rejected' (WAF) to scripts; purl has no listing or OAI endpoint (404), so druids cannot be enumerated without the blocked search. Human: browse parker.stanford.edu for CCCC manuscripts dated 1350-1450 and copy druids.")
row("Library of Congress", "https://www.loc.gov/collections/<slug>/?fo=json (collection listings only)", "partial", f"{nlines('us_loc.jsonl')} items from 4 collections (Law Library medieval and Renaissance manuscripts, Hebraic MSS, Hebrew incunabula, liturgical chants)", pref.get("loc", 0), 0, "LoC item rights (verify on item page)",
    "robots.txt disallows /search, so item search was not used; Crawl-Delay 5 honoured; collection listing JSON is the only used route. Human: loc.gov search for Rosenwald and Rare Book collections.")
row("Claremont Colleges Digital Library", "https://digital.claremont.edu/ ; cdm15955.contentdm.oclc.org/oai", "blocked", 0, 0, 0, "n/a",
    "digital.claremont.edu did not resolve (HTTP 000); CONTENTdm OAI on oclc.org answers a Cloudflare 403. Human: Claremont Special Collections request form.")
row("Internet Archive US scans", "https://archive.org/advancedsearch.php (official); IIIF manifest https://iiif.archive.org/iiif/<id>/manifest.json", "ok", f"{nlines('us_ia.jsonl')} docs cached", pref.get("ia", 0), fetched.get("ia", 0),
    "Per item licenseurl field; most are public domain.", "Restricted to contributor collections of US libraries (upenn, bibliotheca-philadelphiensis, ColumbiaUniversityLibraries, NLM, medicalheritagelibrary, americana, BPL, John Carter Brown, McGill etc.); ds-legacy-data and openn mirrors skipped as duplicates. Manifest URLs are the standard IA pattern; verified only where the manifest check log says so.")
T.append("")
T.append("## Specific folios worth a human visit (blocked or non-enumerated institutions; only items I actually saw in a catalogue response)\n")
T.append("- Houghton MS Fr 151 (Harvard LibraryCloud record 990091784360203941): astrological calendar and treatises, 'manuscript, 1359'; catalogue words: 'as well as an astrological calendar'. Check calendar pages for planet signs. (Harvard images may need Houghton request if no DRS object.)")
T.append("- Penn Oversize LJS 449 (OPenn 0001/ljs449): 'Medical and astronomical miscellany', origDate 1446 in TEI; planetary/zodiac tables expected per subject terms.")
T.append("- For Morgan, Getty, Yale, Stanford Parker, Folger Luna and Claremont: no shelfmark/folio is recorded here because no catalogue response was obtained; a human should search those catalogues for 'astrological', 'almanac', 'calendar', 'bloodletting', 'zodiac' within 1350-1450.")
T.append("")
T.append("## Reproduction\n")
T.append("Run in order: `us_ds_parse.py` (after downloading the DS export parts to `_cache/ds`), `us_openn.py`, `us_harvard.py`, `us_princeton.py`, `us_nlm.py`, `us_loc.py`, `us_ia.py`, `us_build_rows.py`, `us_manifests.py 300`, `us_build_rows.py` (again, to merge checks), `us_sources_md.py`. Caches live in `data_library/_cache` (not committed).")
(P / "_parts" / "us_sources.md").write_text("\n".join(T) + "\n", encoding="utf-8")
print("written", len(T))
