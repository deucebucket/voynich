"""Finalize tier2: clean stray files, recount tokens where needed, patch line/spacing notes after inspection, and build data_library/_parts/tier2.csv + tier2_corpora.md."""
import sys, re, json, csv, shutil, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
TX = T.TEXTS
OWN = None  # set in main: list of corpus names produced by tier2 scripts

# --- corpus date map (start, end) -------------------------------------------------------------
DATES = {
 "bnf_fr24432_digital_edition": (1340, 1360), "dunhuang_chan_texts_tei": (700, 1000), "first1kgreek_dioscorides_ptolemy": (50, 160), "first1kgreek_galen": (150, 200),
 "first1kgreek_hippocratic": (-450, 200), "floire_floris_raw_text_editions": (1250, 1450), "hiscat_llibre_dels_fets": (1270, 1290), "htrd_15c_german_prose": (1400, 1500),
 "ia_accounts_inventories_wills_editions": (1278, 1537), "ia_astronomy_tables_editions": (1391, 1392), "ia_charters_codex_diplomatici": (1100, 1450), "ia_medical_herbal_editions": (900, 1440),
 "ia_mercantile_tariff_editions": (1300, 1450), "ia_merchant_account_books_editions": (1340, 1428), "ia_recipe_cookery_editions": (1390, 1450), "ia_verse_editions": (800, 1500),
 "icepahc_old_icelandic_to1450": (1150, 1450), "kapitularien_manuscripts_tei": (780, 1000), "lambach_charters_gold": (1200, 1500), "matenagirk_hayots_armenian": (400, 500),
 "mcvf_ppchf_old_french_parsed": (800, 1600), "medlatin_authorship": (1100, 1400), "mhg_miscellany_rubrics": (1100, 1600), "middle_dutch_miscellanies": (1380, 1500),
 "openiti_sciences_to850AH": (790, 1446), "openmedfr_old_french": (1100, 1300), "osta_manuscripts_1451_1500": (1451, 1500), "osta_manuscripts_to1450": (1223, 1450),
 "oxford_byu_syriac_corpus": (150, 1400), "reginsmal_codex_regius": (1250, 1300), "rem_v21_tei": (1050, 1350), "sarit_ayurveda_rasashastra": (-100, 1400),
 "scripta_norman_charters": (900, 1300), "sefaria_mishneh_torah_he": (1170, 1180), "sefaria_rishonim_halakhah_he": (1000, 1500), "sefaria_rishonim_musar_he": (1000, 1500),
 "sefaria_rishonim_responsa_he": (1000, 1500), "sefaria_rishonim_thought_he": (1000, 1500), "sefaria_zohar_he": (1280, 1300), "tcp_eebo_incunabula_to1500": (1473, 1500),
 "tcp_eebo_technical_1501_1550": (1501, 1550), "tuscan_charters_llct_base": (714, 869), "wikisource_la_macer_floridus": (1070, 1112), "wikisource_la_carmina_burana": (1200, 1250), "wikisource_it_cennini_libro_dellarte": (1390, 1410), "dalme_inventories": (1250, 1460),
}
UDD = {"old_church_slavonic_proiel": (800, 1100), "old_east_slavic_torot": (1000, 1700), "old_east_slavic_birchbark": (1025, 1500), "old_east_slavic_ruthenian": (1350, 1700), "gothic_proiel": (350, 600),
 "latin_ittb": (1250, 1274), "latin_udante": (1300, 1321), "latin_llct": (700, 900), "latin_circse": (-100, 1500), "latin_proiel": (-100, 400), "old_french_profiterole": (850, 1300), "old_french_altm": (1100, 1300),
 "middle_french_profiterole": (1300, 1550), "middle_french_altm": (1300, 1500), "old_occitan_corag": (1100, 1500), "old_occitan_cronoc": (1250, 1500), "italian_old": (1250, 1400),
 "old_english_cairo": (850, 1100), "swedish_old": (1250, 1550), "old_irish_dipsgg": (750, 900), "old_irish_dipwbg": (750, 900), "classical_armenian_caval": (400, 1300), "middle_armenian_armtdp": (1100, 1600),
 "old_georgian_glc": (400, 1100), "old_georgian_oglauro": (400, 1100), "old_georgian_midglauro": (1100, 1800), "coptic_scriptorium": (300, 1200), "ancient_hebrew_ptnk": (-900, -200),
 "hebrew_postrab": (500, 1500), "old_turkish_clausal": (700, 1300), "classical_chinese_kyoto": (-500, 1300), "ancient_greek_perseus": (-800, 300), "ancient_greek_proiel": (-500, 900), "latin_perseus": (-100, 200)}
for k, v in UDD.items(): DATES["ud_" + k] = v

# --- patches after inspection ----------------------------------------------------------------------
PATCH = {
 "tcp_eebo_incunabula_to1500": dict(line_status="Print page breaks (<pb/>) encoded; printed-line breaks (<lb/>) only sparsely encoded (262 tags in 118 texts): effectively NOT line-bounded; printed incunabula, not manuscripts"),
 "tcp_eebo_technical_1501_1550": dict(line_status="Print page breaks (<pb/>) encoded; printed-line breaks largely not encoded: NOT line-bounded; printed books"),
 "rem_v21_tei": dict(line_status="PRESERVED: diplomatic TEI with <pb/> and <lb/> (manuscript lines; several lineation layers 'ed=1/2'), words as <w> with norm/lemma; verified in sample", word_spacing="diplomatic: manuscript word-division with normalised (norm) and lemma layers on <w>; long s and abbreviation resolution kept as <supplied>/<unclear>"),
 "middle_dutch_miscellanies": dict(line_status="PRESERVED: diplomatic TEI with <lb n=.. xml:id=..> per manuscript line (7,050 <lb> in one codex alone) and <pb/> per folio side; verse lines <l> also encoded", word_spacing="diplomatic: manuscript spelling, abbreviations as <choice><abbr>/<expan>"),
 "bnf_fr24432_digital_edition": dict(line_status="PRESERVED: TEI with <pb/>, <cb/> and <lb/> (10,474 <lb>, 25,800 <l> across 87 text files); manuscript lines and columns", word_spacing="edition of a single manuscript with TEI markup (check each text file's encoding)"),
 "kapitularien_manuscripts_tei": dict(line_status="PRESERVED: TEI transcription with <lb/> (9,979) and <cb/> (504) in 346 files", word_spacing="diplomatic transcription following project guidelines"),
 "dunhuang_chan_texts_tei": dict(line_status="PRESERVED: TEI with <lb/> (3,872) per manuscript witness; Chinese characters (no word spacing)", word_spacing="no word spacing (Chinese script)"),
 "scripta_norman_charters": dict(line_status="Partly: single XML with <lb/> (9,760) inside edited charter texts; mostly edition lines", word_spacing="edited charter texts (not strictly diplomatic)"),
 "reginsmal_codex_regius": dict(line_status="PRESERVED: <lb/> (122) and <pb/> (4) plus word-level <w> (1,123): diplomatic layer retains Codex Regius lineation", word_spacing="diplomatic + normalised + lemmatised layers"),
 "tuscan_charters_llct_base": dict(line_status="NOT preserved: TEI edition text of printed charter editions (no <lb/>)", word_spacing="edition"),
 "floire_floris_raw_text_editions": dict(line_status="PRESERVED: one verse line per text line as in the manuscript; no punctuation; long-s and tironian-et (U+204A) kept", word_spacing="manuscript word-division and letterforms kept (diplomatic-style raw text)"),
 "first1kgreek_galen": dict(line_status="NOT manuscript lines: edition page/line markers of the 1821-33 Kuhn edition encoded as <pb/>/<lb/> (101k <lb>)", word_spacing="critical-edition Greek, normalised"),
 "oxford_byu_syriac_corpus": dict(line_status="NOT manuscript lines: <l> verse lines (7,707) and <pb/> from the base edition; no <lb/>", word_spacing="edition (vocalised/unvocalised per text)"),
 "mcvf_ppchf_old_french_parsed": dict(notes="Only MCVF_2.0_2021 and PPCHF_1.0_2021 kept (MCVF_1.0_2009, 49 MB, omitted to stay under 100 MB). Token count = terminal nodes excluding traces/empty categories (approximate)."),
 "wikisource_it_cennini_libro_dellarte": dict(notes="WARNING: the main-namespace chapter pages are mostly short transclusion stubs (about 6.6k tokens in total); the full text lives in the Page: namespace of the index and was not fetched. Treat as incomplete."),
 "matenagirk_hayots_armenian": dict(notes="Zenodo archive holds three layers per text (_ocr, _text, .vert); token count here is from *_text.txt only. Edition/OCR-corrected text (5th c. Classical Armenian) from printed volumes; not manuscript lines."),
}

def recount(name, pred, strip_tags=True):
    d = TX / name; toks = n = 0
    for f in d.rglob("*"):
        if f.is_file() and f.name not in ("LICENCE.md", "README.md", "STATS.json", "ROWS.json") and "__MACOSX" not in f.parts and not f.name.startswith("._") and pred(f):
            t = f.read_text(errors="replace")
            if strip_tags and f.suffix.lower() == ".xml": t = re.sub(r"<[^>]+>", " ", t)
            toks += T.count_tokens(t); n += 1
    return toks, n

def rewrite_readme(s):
    d = TX / s["name"]
    (d / "README.md").write_text(
        f"# {s['title']}\n\n- source: {s['source_url']}\n- licence: {s['licence']} (see LICENCE.md)\n- language: {s['language']}\n- date range: {s['date_range']}\n- documents: {s['documents']}\n"
        f"- tokens (whitespace-split): {s['tokens']}\n- line breaks: {s['line_status']}\n- word spacing: {s['word_spacing']}\n- formats: {s['formats']}\n- size on disk: {s['size_bytes']} bytes\n\n{s['notes']}\n")

def finalize_corpora():
    for sj in sorted(TX.glob("*/STATS.json")):
        s = json.loads(sj.read_text()); name = s["name"]
        for m in (TX / name).rglob("__MACOSX"): shutil.rmtree(m, ignore_errors=True)
        if name in ("bnf_fr24432_digital_edition",): s["tokens"], s["documents"] = recount(name, lambda f: f.suffix == ".xml")
        elif name in ("kapitularien_manuscripts_tei", "dunhuang_chan_texts_tei", "tuscan_charters_llct_base"): s["tokens"], s["documents"] = recount(name, lambda f: f.suffix == ".xml")
        elif name == "medlatin_authorship": s["tokens"], s["documents"] = recount(name, lambda f: f.suffix == ".txt")
        elif name == "matenagirk_hayots_armenian": s["tokens"], s["documents"] = recount(name, lambda f: f.name.endswith("_text.txt"))
        s.update(PATCH.get(name, {})); s["size_bytes"] = T.dir_size(TX / name)
        sj.write_text(json.dumps(s, indent=1, ensure_ascii=False)); rewrite_readme(s)

def period(a, b):
    if a is None: return ""
    b = b if b is not None else a
    if b < 1350: return "early"
    if a > 1450: return "post1450"
    return "pre1450"

def build_rows():
    rows = []
    # corpus-level rows
    for sj in sorted(TX.glob("*/STATS.json")):
        s = json.loads(sj.read_text()); name = s["name"]
        if name not in DATES: print("NO DATES", name); continue
        a, b = DATES[name]
        rows.append(dict(id=f"tier2-corpus-{name}", institution=s["source_url"].split(" ")[0][:120], shelfmark=f"data_library/texts/{name}", title=s["title"][:200], date_start=a, date_end=b,
                         date_basis=f"corpus-level range from source description: {s['date_range']}", place="", language_script=s["language"], genre=s["genre"],
                         iiif_manifest="", transcription="y", transcription_source=s["transcription_source"], licence=s["licence"][:200], access_method=s["access_method"], fetched="y",
                         needs=s["needs"], period=period(a, b),
                         notes=f"CORPUS: {s['tokens']} tokens, {s['documents']} docs, {s['size_bytes']//1000000} MB. Lines: {s['line_status'][:160]}. Spacing: {s['word_spacing'][:120]}. See LICENCE.md/README.md/STATS.json"))
    # item-level rows
    def item(sl, prefix, fn):
        p = TX / sl / "ROWS.json"
        if p.exists():
            for r in json.loads(p.read_text()):
                x = fn(r)
                if x: rows.append(x)
    ob = T.read_xlsx(T.CACHE / "osta_obras.xlsx"); oh = ob[0]; oi = {k: i for i, k in enumerate(oh)}
    works = collections.defaultdict(lambda: dict(titles=[], tipo=set(), mat=set(), lang=set()))
    for x in ob[1:]:
        x = x + [""] * (len(oh) - len(x)); w = works[x[oi["HSMS ID"]]]
        w["titles"].append(x[oi["Título"]]); w["tipo"].add(x[oi["tipo textual"]]); w["lang"].add(x[oi["lengua 1"]])
        for k in ("materia 1", "materia 2", "materia 3", "materia 4"):
            if x[oi[k]]: w["mat"].add(x[oi[k]])
    def osta(r):
        a, b = r.get("date_start"), r.get("date_end")
        if a is None: return None
        a = int(a); b = int(b) if b else a
        w = works.get(r["id"], None)
        tags = ["t2_nonlatin"]; genre = "mixed vernacular"
        if w:
            if "verso" in w["tipo"]: tags.append("t2_verse")
            if "medicina" in w["mat"]: tags.append("t2_herbal")
            if "astronomía" in w["mat"]: tags.append("t2_table")
            if "gastronomía" in w["mat"]: tags.append("t2_recipe")
            if w["mat"] & {"jurídica", "código", "carta", "ejecutoria", "testamento"}: tags.append("t2_inventory") if False else None
            genre = (", ".join(sorted(w["mat"]))[:100] or "n/a") + " | " + "/".join(sorted(t for t in w["tipo"] if t))
        ttl = "; ".join(t for t in (w["titles"][:3] if w else []) if t) or f"OSTA transcription {r['abbr']}"
        return dict(id=f"tier2-osta-{liblib.slug(r['abbr'],20)}-{r['id']}", institution=r["library"], shelfmark=r["shelfmark"] or "(none)", title=f"{ttl} [{r['abbr']}]"[:200], date_start=a, date_end=b,
                    date_basis=f"OSTA SPDT production date (codex): '{r['date_raw']}'", place=r["place"], language_script="Old Spanish (Latin script)" + (" / " + ",".join(sorted(x for x in w["lang"] if x)) if w else ""), genre=genre, iiif_manifest="",
                    transcription="y", transcription_source="OSTA/HSMS semi-paleographic transcription (line, column, folio marked)", licence="CC BY-NC-SA 4.0", access_method="download",
                    fetched="y", needs=",".join(tags), period=period(a, b), notes=f"{r['tokens']} tokens; {r['folios']} folios; facsimile: {r['facsimile'] or 'n/a'}; PhiloBiblon {r['philobiblon']}; file {r['file']}; vernacular (Latin script), tagged t2_nonlatin as non-Latin-language corpus")
    for sl in ("osta_manuscripts_to1450", "osta_manuscripts_1451_1500"): item(sl, "osta", osta)
    def ia(sl):
        def f(r):
            return dict(id=f"tier2-{r['id']}", institution="Internet Archive (edition: " + str(r.get("creator"))[:60] + ")", shelfmark=r["id"], title=r["title"], date_start=r["date_start"], date_end=r["date_end"], date_basis=r["date_basis"],
                        place="", language_script=str(r.get("language") or ""), genre=json.loads((TX / sl / "STATS.json").read_text())["genre"], iiif_manifest="", transcription="y",
                        transcription_source="IA OCR of printed edition (" + str(r.get("edition_date")) + ")", licence=str(r["licence"])[:200], access_method="download", fetched="y",
                        needs=json.loads((TX / sl / "STATS.json").read_text())["needs"], period=period(r["date_start"], r["date_end"]), notes=f"{r['tokens']} tokens OCR; {r['url']}; printed-edition lines, uncorrected OCR")
        return f
    for sl in [p.parent.name for p in TX.glob("ia_*/ROWS.json")]: item(sl, "ia", ia(sl))
    def tcp(r):
        m = re.search(r"\d{4}", r["print_date"]); a = int(m.group()) if m else None
        if a is None: return None
        return dict(id=f"tier2-tcp-{r['id']}", institution="EEBO-TCP / Early English Books Online", shelfmark=r["stc"], title=r["title"][:180], date_start=a, date_end=a, date_basis=f"EEBO-TCP print date '{r['print_date']}' (composition of many incunabula texts is 14th-15th c.)",
                    place="", language_script="English (Latin script)", genre="printed early vernacular book", iiif_manifest="", transcription="y", transcription_source="EEBO-TCP", licence="CC0 1.0", access_method="download",
                    fetched="y", needs="t2_verse,t2_herbal,t2_recipe,ref_printed" if a > 1500 else "t2_verse,ref_printed", period=period(a, a), notes=f"{r['author'][:80]}; {r['tokens']} tokens; {r['lb_tags']} <lb/> tags; {r['url']}")
    for sl in ("tcp_eebo_incunabula_to1500", "tcp_eebo_technical_1501_1550"): item(sl, "tcp", tcp)
    # DALME
    def dalme(r):
        y = r.get("year")
        if not y: return None
        nm = r["name"]; tar = "Tariffs" in r["collections"] or re.search(r"price|tariff|tavola|table", nm, re.I)
        needs = "t2_inventory" + (",t2_table" if tar else "") + (",c_merchant" if re.search(r"Insolven|Sale|Estimate|Seizure", r["record_type"] or "") else "")
        return dict(id=f"tier2-dalme-{r['id'][:8]}", institution=(r.get("parent") or "")[:140], shelfmark=r.get("short_name") or "", title=nm[:180], date_start=y, date_end=y, date_basis=f"DALME record date '{r.get('full_date') or r.get('date')}'",
                    place=r.get("locale") or "", language_script=(r.get("language") or "") + " (Latin script)", genre=r.get("record_type") or "", iiif_manifest="",
                    transcription="y" if r.get("file") else "n", transcription_source="DALME editors: " + str(r.get("credit"))[:100], licence="ODC-By 1.0 (DALME open data)", access_method="REST (public API)",
                    fetched="y" if r.get("file") else "n", needs=needs, period=period(y, y),
                    notes=f"collections: {', '.join(r['collections'])}; {r.get('no_folios')} folios, {r.get('no_transcriptions')} transcribed; {r['tokens']} tokens fetched; {r['url']}")
    p = TX / "dalme_inventories" / "records.json"
    if p.exists():
        for r in json.loads(p.read_text()):
            x = dalme(r)
            if x: rows.append(x)
    seen = set(); out = []
    for r in rows:
        if r["id"] in seen: r["id"] += "-" + str(len(seen))
        seen.add(r["id"]); out.append(r)
    return out

def main():
    finalize_corpora()
    rows = build_rows()
    liblib.write_rows(liblib.BASE / "data_library/_parts/tier2.csv", rows)
    print("rows", len(rows), collections.Counter(r["period"] for r in rows), collections.Counter(r["fetched"] for r in rows))
    # corpora table
    lines = ["| corpus | language | date range | tokens | docs | MB | line breaks | spacing | licence |", "|---|---|---|---|---|---|---|---|---|"]
    for sj in sorted(TX.glob("*/STATS.json")):
        s = json.loads(sj.read_text())
        if s["name"] not in DATES: continue
        lines.append(f"| {s['name']} | {s['language']} | {s['date_range']} | {s['tokens']} | {s['documents']} | {s['size_bytes']//1000000} | {s['line_status'][:110]} | {s['word_spacing'][:70]} | {s['licence'][:60]} |")
    (liblib.BASE / "data_library/_parts/tier2_corpora.md").write_text("# Tier 2 fetched corpora (statistics)\n\n" + "\n".join(lines) + "\n")
if __name__ == "__main__": main()
