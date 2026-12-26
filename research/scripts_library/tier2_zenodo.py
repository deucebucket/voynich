"""Zenodo open text datasets (official REST API; CC-licensed records) -> one corpus dir each (or grouped)."""
import sys, re, json, zipfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tier2_common as T, liblib
# slug: (title, [record ids], file regex or None, language, date_range, line_status, spacing, genre, needs, notes)
Z = {
 "rem_v21_tei": ("Reference Corpus of Middle High German (ReM) v2.1, TEI", [13982324], r"ReM-v2\.1_tei\.zip", "Middle High German", "1050-1350 (mss to 14th c.)",
    "see README: diplomatic transcription with manuscript line/page/column markup in the corpus (checked on download)", "diplomatic (manuscript word division kept; normalised layers alongside)", "mixed (verse, prose, charters, religious, technical)", "t2_nonlatin,t2_verse,t2_inventory", "Diplomatic transcriptions of c. 400 texts, ~2M tokens."),
 "scripta_norman_charters": ("SCRIPTA: Norman charters of the 10th-13th c. (Caen)", [6384805], r"scripta_dataset\.xml|readme\.md|scripta\.xsd", "Latin and Old French (Normandy)", "10th-13th c.",
    "edited charter texts (XML); not manuscript lines", "edition", "charters", "t2_inventory,t2_nonlatin", "Charter database; includes metadata and (where edited) diplomatic text."),
 "bnf_fr24432_digital_edition": ("The Texts of BnF fr. 24432 (digital edition, v0.1.1)", [17789469], r"fr24432 v0\.1\.1\.zip", "Old/Middle French", "mid-14th c. manuscript",
    "TEI edition with manuscript structure (folio/column/line per edition guidelines; check files)", "edition of a single manuscript", "French miscellany (87 texts)", "t2_nonlatin,t2_verse", "Single-manuscript edition; 87 French texts, ~11 scribes."),
 "middle_dutch_miscellanies": ("Middle Dutch miscellany manuscripts: diplomatic edition XML (Heber-Serrure, Blauwe Schuit, Vanden Stock, Serrure)", [8397029, 8396664, 8396485, 8396641], None, "Middle Dutch", "late 14th - 15th c.",
    "diplomatic edition XML (MVN series); line breaks expected in XML (checked on download)", "diplomatic", "verse and prose miscellanies", "t2_verse,t2_nonlatin", "Four codices: Ghent UB 1374, KB Den Haag 75 H 57, KBR II 116, KBR II 144."),
 "hiscat_llibre_dels_fets": ("HisCat Annotated Corpora of Historical Catalan: Llibre dels Fets", [5615759], None, "Old Catalan", "13th c. text (Chronicle of James I)",
    "plain text, POS-tagged; not manuscript lines", "normalised edition", "chronicle", "t2_nonlatin", "60,000 corrected tokens."),
 "medlatin_authorship": ("MedLatinEpi and MedLatinLit: medieval Latin texts for authorship analysis", [4298503], None, "Medieval Latin", "mostly 12th-14th c.",
    "plain text per work, normalised", "edition", "letters (epistolary) and literary works", "t2_verse,t2_nonlatin", "294 epistolary + 30 literary texts."),
 "floire_floris_raw_text_editions": ("Raw text editions (manual/Transkribus transcription) of Floire/Floris et Blancheflor in Anglo-Norman, Middle English and Old Norse manuscripts", [17093715, 17711621, 23369804, 23182749, 23182813, 23182804], None,
    "Anglo-Norman, Middle English, Old Norse", "13th-15th c. manuscripts",
    "raw text edition from manuscript images, no punctuation; line structure to be checked per file", "transcribed from the manuscript (unpunctuated)", "verse romance", "t2_verse,t2_nonlatin", "Same romance across six manuscripts: usable as a multi-witness verse control."),
 "mhg_miscellany_rubrics": ("Collection of Middle High German rubrics in miscellany manuscripts 12th-16th c.", [3373827], None, "Middle High German", "12th-16th c.",
    "CSV of rubrics (short incipit/heading strings); not running text", "edited strings", "rubrics/headings", "t2_nonlatin", "1432 rubrics from 68 manuscripts; metadata-heavy."),
 "matenagirk_hayots_armenian": ("Digital Matenagirk Hayots: Classical Armenian texts of the 5th century", [14841249], None, "Classical Armenian", "5th c. texts",
    "digital edition (page-structured); not manuscript lines", "edition", "Armenian patristic and historical literature", "t2_nonlatin", "542,410 word forms per record description."),
 "tuscan_charters_llct_base": ("Tuscan Latin charters 714-869 (CDL, MED, CDT TEI base texts for LLCT)", [4745084, 4745169, 4745111], None, "Late Latin", "714-869",
    "TEI edition of charters; not manuscript lines", "edition", "charters", "t2_inventory,t2_nonlatin", "Source TEI for the Late Latin Charter Treebank."),
 "kapitularien_manuscripts_tei": ("Capitulary manuscripts: descriptions and transcriptions (TEI)", [17533798], None, "Latin (Carolingian capitularies)", "8th-10th c. manuscripts",
    "TEI transcriptions following project guidelines; line breaks encoded as per guidelines (check)", "transcription", "legal texts", "t2_nonlatin", "Manuscript descriptions plus available transcriptions."),
 "reginsmal_codex_regius": ("Reginsmal annotation (Codex Regius facsimile, diplomatic and normalised)", [4998508], None, "Old Norse", "Eddic poem; Codex Regius c.1270",
    "diplomatic layer retains manuscript layout of the poem (check)", "diplomatic + normalised + lemmatised", "eddic verse", "t2_verse,t2_nonlatin", "Single poem, short."),
 "dunhuang_chan_texts_tei": ("Four Early Chan Texts from Dunhuang: TEI XML of 48 manuscript witnesses", [1133490], None, "Classical Chinese", "8th-10th c. Dunhuang manuscripts",
    "TEI diplomatic edition of manuscript witnesses; line breaks encoded (check)", "diplomatic", "Buddhist texts", "t2_nonlatin", "Chinese script; characters not words."),
 "lambach_charters_gold": ("Lambach 25-charter gold sample (diplomatic-part annotation of medieval German charters)", [24136719], None, "Middle High German / Latin", "13th-15th c. charters",
    "annotation of charter text structure", "annotation of diplomatic text", "charters", "t2_inventory,t2_nonlatin", "25 charters, structural annotation."),
 "htrd_15c_german_prose": ("Evaluation set for historical text reuse detection in 15th-century German prose (TEI)", [13378221], None, "Early New High German", "15th c.",
    "TEI edition; not manuscript lines", "edition", "prose", "t2_nonlatin", "Pair of 15th-century German prose texts with reuse annotation."),
}
def fetch_rec(rid):
    f = T.CACHE / f"zen_{rid}.json"
    if f.exists(): return json.loads(f.read_text())
    d = liblib.get_json(f"https://zenodo.org/api/records/{rid}"); f.write_text(json.dumps(d)); return d
def run(only=None):
    for slug, (title, rids, rx, lang, dr, ls, sp, genre, needs, notes) in Z.items():
        if only and slug not in only: continue
        d = T.corpus_dir(slug)
        if (d / "STATS.json").exists() and not only: continue
        toks = 0; rows = []; lic = set(); n = 0; zips = []
        for rid in rids:
            rec = fetch_rec(rid); m = rec["metadata"]; lic.add(m.get("license", {}).get("id", "unknown"))
            for fl in rec["files"]:
                k = fl["key"]
                if rx and not re.fullmatch(rx, k): continue
                if fl["size"] > 100_000_000: print("TOO BIG", k); continue
                sub = d if len(rids) == 1 else d / str(rid); sub.mkdir(exist_ok=True)
                p = sub / re.sub(r"[^\w .()+-]", "_", k)
                if not p.exists(): p.write_bytes(liblib.get(fl["links"]["self"], binary=True, timeout=600))
                files = [p]
                if p.suffix == ".zip":
                    try:
                        z = zipfile.ZipFile(p); tot = sum(i.file_size for i in z.infolist())
                        if tot < 100_000_000:
                            z.extractall(sub / (p.stem + "_x")); p.unlink(); files = [q for q in (sub / (p.stem + "_x")).rglob("*") if q.is_file()]
                        else: print("keep zip (uncompressed", tot, ")", k); files = []; zips.append((p, z))
                    except Exception as e: print("ZIPERR", k, e)
                for q in files:
                    if q.suffix.lower() in (".xml", ".txt", ".csv", ".md", ".json", ".tsv", ".html"):
                        t = q.read_text(errors="replace"); t = re.sub(r"<[^>]+>", " ", t) if q.suffix.lower() == ".xml" else t
                        c = T.count_tokens(t); toks += c; n += 1
                        rows.append(dict(record=rid, record_title=m["title"][:140], doi=rec.get("doi"), licence=m.get("license", {}).get("id"), file=str(q.relative_to(d)), tokens=c))
                for p2, z in zips:
                    for i in z.infolist():
                        if i.filename.endswith((".xml", ".txt", ".json")) and not i.is_dir():
                            t = z.read(i).decode("utf8", "replace"); t = re.sub(r"<[^>]+>", " ", t) if i.filename.endswith(".xml") else t
                            toks += T.count_tokens(t); n += 1
                    rows.append(dict(record=rid, file=p2.name, note="kept zipped (uncompressed > 100 MB); tokens counted from archive members")); zips = []
        if not rows: print("EMPTY", slug); continue
        T.register(slug, title=title, source_url=" ; ".join(f"https://doi.org/10.5281/zenodo.{r}" for r in rids), licence=", ".join(sorted(lic)),
                   licence_text="Licence as stated in the Zenodo record metadata (cc-by-4.0 / cc-by-sa-4.0 etc.); per-file record, DOI and licence are in ROWS.json. Cite the Zenodo record.",
                   language=lang, date_range=dr, tokens=toks, documents=n, line_status=ls, word_spacing=sp, formats="as deposited (xml/txt/csv)", notes=notes,
                   needs=needs, genre=genre, transcription_source="Zenodo deposit (authors in record)", access_method="REST (Zenodo API)", rows=rows)
if __name__ == "__main__": run(sys.argv[1:] or None)
