# a_numeral4 sources, pass "cat" (data collection only; no comparison to Voynich)

Part CSV: `a_numeral4_cat.csv`; collector `a_numeral4_cat`; 40 verified rows (after the second pass below), 5 new manuscripts (none overlapping the earlier 13). Every crop was viewed after cropping; each 4 is identified by position in a counted column or a counted year row, never by shape. In these hands the 4 is a looped/cross-stemmed glyph with a tail (or an open-top cross-barred form in Harvard MS Ital 61), and the 5 is the modern-4-shaped glyph.

## Rows added (ok)
- Solothurn, Zentralbibliothek Cod. S I 167 (e-codices zbs-SI-0167; 1388-1394, medium): 8 rows. f. 147r cycle tables (4 rows), f. 94v planet table (2), f. 47r and f. 49v calendar Kalends-count columns (1 each).
- Basel UB F II 15 (e-codices; 2nd quarter 15th c., 1425-1450, medium): 3 rows, f. 67v longitude column, run of three 114s. (This MS is also used for lineage b.)
- Basel UB F V 8 Calendarium Cartusiae Basiliensis (e-codices; um 1424-1428, medium): 5 rows from red day-of-month columns on ff. 10, 14, 18.
- Houghton Library MS Ital 61 (Harvard IIIF; 1445, medium): 8 rows, year row 1445-1452 on f. 88v (seq. 176).
- Leiden University Libraries VUL 100 C (Perpetual calendar; c. 1425, medium): 3 rows, computus table f. 1v (low-resolution image, 1392 px wide).

## Sources tried, no usable rows
- OPenn (Penn): robots.txt disallows `*.tif`, so only the `web/` JPEG derivatives were used; earlier passes fetched master TIFFs (the existing rows keep their TIFF-based region URLs; flagged for the merger). Examined: Ms. Codex 827 (Latin astronomical commentary, text only), LJS 421 (Old French medical text, text only), LJS 443 (Armenian numerals), LJS 494 (Hebrew). Not examined: Ms. Codex 1246, 1268, LJS 342 (notarial/legal; years likely in Roman numerals), LJS 264.
- Bodleian (Digital Bodleian IIIF): manifests fetch fine but the image server returned HTTP 504 for every image request (tested, ~50 s each), so Digby 93, Ashmole 370, Ashmole 391(2) were not reached.
- Wellcome MS.200 (1441): catalogue API lists no digitised item/manifest.
- Cambridge CUDL: manifests for Peterhouse 277 and Magdalene Pepys 2329 (the two 1407 Algorismus copies) and Trinity O.1.31 (1419) return HTTP 500 (not in CUDL).
- Internet Archive IIIF: Rosenbach MS 1004/29 (York almanac, 1364): image fetch works but the lunar-table columns were not countable at crop scale; no rows. Plimpton MS 184/185 and HM 39465: 2-3 images only and date ranges 1440-1460 / 1450-1499, outside the gate.
- Harvard MS Typ 43 (c. 1425, constellation star lists; no countable numerals), MS Eng 920 (astrolabe treatise, text pages), MS Lat 190 (1443 colophon, Roman). Boston Public Library DS manifests: 404. Indiana Ricketts 30: 2 canvases.
- e-codices TEI scan (161 catalogue rows dated 1350-1450): only Fribourg Livre des bourgeois 2 mentions Arabic numerals, and says they were added later, so not used. Basel e-manuscripta Calendar 1396 is a 4-canvas roll, not examined further.
- HTR datasets (Koenigsfelden, TRIDIS, HIMANIS, e-NDP, StABS, Castilian): the digit hits in `htr_hits_index.csv` carry transcription coordinates but no image URL or date; the page images are inside multi-GB Zenodo zips (Koenigsfelden image zip 21 GB), so none were pulled. SCTA digit hits have IIIF regions but no dates.
- Hill 1915 citations (`print_citations.csv`): the 1350-1450 shelfmarked entries are British Library manuscripts (Royal 2 B.vii, Burney 310, Add. 37495, 38021, 30049, 22273, 14095, 18041, Harl. 937, 3161, Egerton etc.); BL images were not reached in earlier passes (blocked), so no original was opened.
- Princeton Garrett rows in range are Arabic-script manuscripts (not Hindu-Arabic European numerals).

## Leads not reached
- Solothurn S I 167 has more counted tables (ff. 49-52 calendar pages, 107r, 116r) beyond the cap of ~10 crops.
- Basel F V 8 other month pages (each has a day column 1..31 and a second red column); Basel F II 15 other numeric tables.
- Harvard MS Ital 61: later year rows (1454, 1464, 1474 ...) and Easter dates.
- Bodleian Digby 93 / Ashmole 370 when the image server recovers; BL manuscripts cited by Hill if an open IIIF route exists; Koenigsfelden/TRIDIS images via the Zenodo zips.

## Second pass (requested expansion; cap lifted to ~15 per dated manuscript)
Added 13 rows: Houghton MS Ital 61 +6 (second year row, 1453, 1454, 1457-1460; now 14), Solothurn S I 167 +4 (calendar day-count columns on ff. 47v, 48r, 48v, 49r; now 12), Basel F V 8 +3 (ff. 12, 16, 20; now 8). Final per-manuscript counts: S I 167 12, Basel F II 15 3, Basel F V 8 8, MS Ital 61 14, Leiden VUL 100 C 3 (total 40).
Dropped after viewing: MS Ital 61 1454 last digit, 1455, 1456 (crop misaligned or cut); S I 167 f. 50r (crop contaminated by the glyph above).
Retried: Bodleian image server still returns HTTP 504 (about 50 s per request); not reached.

### HTR datasets as sources of Arabic 4s (checked, none usable)
- Koenigsfelden: the 1,203 `u17_pageXML` digit-4 hits are archival docket and shelf marks on the versos ("Konigsfelden 141", "Kgsf. 46", letter + number), added by later archivists; the TEI date belongs to the charter, not to these marks, so they are not dated 1350-1450 numerals. Not collected.
- TRIDIS: the 3,737 digit hits are lines of the file-name list (`FRCHANJJ_JJ041_0056R_A.xml`), none from transcribed text lines; the real data is in a 576 MB zip and French charter numerals are Roman. Not collected.
- e-NDP: hits are page/folio numbers ("264.", "441"), modern pagination of the registers. HIMANIS-Guerin: 5 hits, editorial list numbers ("4. Item"). Castilian: the digit lines are incidental (the dataset's U+A75B/A75D text); the 16 digit4 hits are folio numbers ("240r"). StABS: 1563-1569, outside the window.
- SCTA: 3,224 digit hits with IIIF regions, text citations ("libro 4. ca. 2."), but no per-page date in the index; the manuscripts (cod-pu6y7d, svict, sorb, reims, penn, ...) would need dates from scta.info per codex. Lead only.
