# htr group: sources tried (HTR/palaeography datasets + finding aids)

Run date 2026-11-28. Scripts: `scripts_library/htr_*.py` (all polite, >= 1 s per host, generic UA, resumable via `data_library/_cache/htr`). Per-dataset stats: `data_library/htr_dataset_stats.csv` and `texts/htr/<dataset>/stats.json`. Hits: `data_library/htr_hits_index.csv`. Dataset catalogue: `data_library/htr_datasets.csv`.

Feature definitions used in the scans: rum marks = U+A75D (small rum rotunda), U+A75C, U+A775 (small rum), U+A776; r rotunda = U+A75B/A75A; digit-4 = any token with ASCII "4" (includes folio/verse numbers, so it is an over-count of true numeral 4); planet/zodiac = U+2609-260D, U+263D-2647, U+2648-2653, U+1F700-1F77F. Private-use (MUFI) code points are counted only in the "abbreviation marker characters" column (combining marks U+0300-036F, U+A720-A7FF, U+E000-F8FF, U+1DC0-1DFF, a few others). No dataset in this group contains a real planet or zodiac sign code point (0 lines everywhere), so a Jupiter-sign search through these transcriptions has to go via the images or via MUFI/PUA codes that the datasets do not use.

IIIF: only SCTA (img_url is a IIIF Image URL, region derivable), the Gallica file names of CLaMM, and `ManuscriptsIIIF.csv` (manifest per manuscript) give page-level IIIF. CREMMA/HTRomance/Gallicorpora ALTO `fileName` values are local image names (no IIIF link) so `iiif_region` is empty for them. e-NDP/HIMANIS/Koenigsfelden PAGE `imageFilename` values are local names.

## A. HTR / palaeography datasets

| source | URL / endpoint | status | items found | catalogued | fetched | licence | blocker / how a human could get it |
|---|---|---|---|---|---|---|---|
| HTR-United catalogue | https://raw.githubusercontent.com/HTR-United/htr-united/master/htr-united.yml | ok | 138 entries (52 overlap 1200-1500) | 138 (`htr_datasets.csv`) + copy in `texts/htr/_catalogue/` | yml saved | catalogue yml: see repo; each entry has its own licence | none |
| CATMuS Medieval (HF) | https://huggingface.co/api/datasets/CATMuS/medieval ; parquet shards read by HTTP range, text+metadata columns only | ok | 346 shards, ~170k lines | per shelfmark rows in `htr.csv` | `texts/htr/catmus_medieval/catmus_medieval_lines.jsonl.gz` | CC-BY-4.0 | none. Rows have shelfmark+century but no page/IIIF id. Transcription is graphematic (abbreviations NOT expanded, per Zenodo model card) |
| CATMuS Medieval (Zenodo 21488839) | https://zenodo.org/api/records/21488839 | ok (model card) | 1 | 1 | record + card | CC-BY-4.0 | none |
| CREMMA Medieval-LAT | https://github.com/HTR-United/CREMMA-Medieval-LAT | ok | 121 files | y | ALTO xml | see repo (htr-united: Latin 1100-1599) | uses U+A775 for rum (426 lines in clean scan) |
| CREMMA Medieval (fro) | https://github.com/HTR-United/cremma-medieval | ok | 279 files | y | ALTO xml | see repo | |
| HTRomance (French, Italian, Latin, Spain) | https://github.com/HTRomance-Project/* | ok | 4 repos | y | ALTO xml | CC-BY-4.0 (Zenodo records) | Latin set uses U+A775 for rum (411 lines) |
| CIHAM Fabliaux, Liber | https://github.com/CIHAM-HTR/* | ok | 2 | y | ALTO xml | see repo | |
| Gallicorpora MSS 15e, incunables 15e | https://github.com/Gallicorpora/* | ok | 2 | y | ALTO xml | see repo | |
| iForal, Boccace genealogie, DecameronFR, Verard, Paris Bible Project | github (Arch-W, PSL-Chartes-HTR-Students, LaurieHoeben, parisbible) | ok | 5 | y | ALTO/PAGE | see repos | Paris Bible: 98 lines with U+A75D, 390 with U+A75B |
| HPGTR (Greek) | https://github.com/vivianpl/hpgtr | partial | 1 file under xml/txt filter | y | readme only | | transcriptions in a non-xml layout; Greek, not priority |
| e-NDP (Notre-Dame registers 1326-1504) | https://zenodo.org/api/records/7575693 | ok | 512 pages | y | PAGE xml (zip read by range; images skipped) | CC-BY-4.0 | no abbreviation marks (expanded text) |
| HIMANIS Guerin (French chancery registers) | https://zenodo.org/api/records/5535306 | ok | 1217 images / 30015 lines | y | ALTO/PAGE (archived tar.xz) | CC-BY-4.0 | expanded text |
| HIMANIS-Scribes, HIMANIS-ActSegmentation | zenodo 10881911, 23468027 | partial | images / models | y | README + annotation files only | CC-BY-4.0 / AGPL | no transcription; images 10.9 GB not fetched |
| HOME-Alcar (HOME project cartularies) | https://zenodo.org/api/records/5600884 | ok (300 MB xml budget) | 12 GB zip | y | xml (tar.xz) | CC-BY-4.0 | |
| HOME Bohemian charters | Zenodo search 'HOME Bohemian charters' | empty | 0 dataset found | n | n | | no open HOME-Bohemian ground-truth dataset surfaced; the National Archives of the Czech Republic is a HOME partner (see HOME-Alcar record). Contact route: HOME project / Transkribus model pages |
| TRIDIS dataset | https://zenodo.org/api/records/7401833 | ok | 34795 lines | y | PAGE/ALTO (tar.xz) | CC-BY-4.0 | |
| Koenigsfelden Abbey charters 1292-1570 | https://zenodo.org/api/records/5179361 | ok | 65.6k lines | y | PAGE xml + TEI (tar.xz) | CC-BY-4.0 | 997 lines with U+A75D; 21 GB image zip skipped |
| StABS Ratsbuecher | zenodo 5153263 | ok | 8371 lines | y | PAGE (tar.xz) | CC-BY-NC-SA-4.0 | text names 1563-1569 (post-1450) |
| TranscriboQuest 2024 literary, 2025 vernacular religious, 2025 Latin | zenodo 13757440, 17062963, 17062009 | ok | 3 | y | ALTO | CC-BY-4.0 / CC-BY-NC-SA-4.0 | CC-BY-NC-SA for the 2025 Latin set |
| Augustinian canonesses (Inzigkofen) | zenodo 17978574 | ok | 8297 lines | y | PAGE | CC-BY-4.0 | |
| Winter School sets (ONB 3891, Late Medieval Latin 2025, ONB 2160) | zenodo 10589479, 17911438, 7537204 | ok | 3 | y | PAGE | CC-BY-4.0 | ONB 2160 is 9th century |
| ONB Cod. 3891 GT, Klosterneuburg Cod. 48, Padeřov Bible, ENHG diplomatic 1480-85 and water-damaged | zenodo 7467249, 7466928 (7466927 redirects), 7467034, 21257167, 21438740 | ok | 5 | y | PAGE/ALTO | CC-BY-4.0 | U+A75B (r rotunda) heavily used in the ENHG sets |
| Stavronikita 53 / 114 (Greek) | zenodo 5595669, 5578251 | ok | 2 | y | PAGE | CC-BY-4.0 | Greek |
| Syriac MS Jerusalem St Mark 36 | zenodo 18157525 | ok | 17836 lines | y | PAGE/ALTO | CC-BY-4.0 | |
| Castilian late medieval (data_v2) | zenodo 8406222 (7386489 redirects) | ok | 30926 lines | y | ALTO/PAGE | CC-BY-NC-SA-4.0 | U+A75B used 8214 lines |
| AMSMB | https://dataverse.bsc.es/api/datasets/:persistentId/?persistentId=perma:BSC/0VB0MC | ok | 100 pages | y | PAGE xml | CC-BY-SA-4.0 | jpg not fetched |
| DISTINGUO (8 distinction collections) | https://api.nakala.fr/datas/10.34847/nkl.48ad8b8d ; zip entries read by range | ok | 8 manuscripts, 15187 lines | y | PAGE xml | CC-BY-4.0 | |
| Anglicana legal texts (HF digital-history-bielefeld) | https://huggingface.co/api/datasets/digital-history-bielefeld/image-text_anglicana-legal-texts | ok | 21579 lines | y | text+line coords jsonl.gz | CC-BY-4.0 | expanded text (no marks); filename only |
| SCTA HTR training data (HF) | https://huggingface.co/api/datasets/scta/scta-htr-training-data | ok | 4520 pages, 316k lines | y | jsonl.gz with IIIF `img_url` + boxes | not stated | IIIF region derivable (loris2.scta.info) |
| Zenodo Old French/Latin GT-free evaluation | zenodo 7234399 | partial | ManuscriptsIIIF.csv 5614 MSS | 2035 rows (centuries 14-15) | csv | CC-BY-4.0 | HTR predictions (not GT) dropped |
| CLaMM 2016 / 2017 | zenodo 5526880, 5527690 | partial | label CSVs (11.5k labels) | `finding_aids/clamm_labels.csv` | csv only | CC-BY-4.0 | images (8 and 12 GB) not fetched; 1149 labels carry a Gallica ark+folio in the file name |
| DIVA-HisDB | zenodo 19127869 | partial | 3 MSS, 150 pages | y | none | CC-BY-4.0 | layout-only ground truth; no transcription |
| YALTAi, Manicule 2026, Regg.F.III, Bifrost, OICEN, AM 56 4to, Hybrid Inzigkofen | zenodo records | partial | models/layout | y | record json only | CC-BY-4.0 / CC0 | models, no text |
| Saint Gall database | https://fki.tic.heia-fr.ch/databases/saint-gall-database | blocked (no connection) | | | | | host unreachable from this machine (curl code 000); 9th-century Latin so out of period anyway. Human: try the page in a browser |
| Incunabula Reichenau, Sevilla incunabula, IRHAS, Jerusalem etc. | zenodo 11046061, 3643393, 21824878 | not fetched | | listed in `htr_datasets.csv` | no | CC-BY-SA / CC-BY-NC | post-1450 or Arabic-script; 0.2-5.6 GB zips |
| Monasterium.net | https://www.monasterium.net/robots.txt ; /api | blocked | | | | | robots.txt: `Content-Signal ai-train=no, use=reference` and explicit Disallow for ClaudeBot/anthropic-ai; /api returns 401. Not scraped. Human: use the site search in a browser, or contact the portal for a data dump |
| Transkribus public datasets / models | https://www.transkribus.org | key-required | | | | | needs account login; the open ground truth is mirrored on Zenodo (covered above) |
| Lautenbach / Passau sets | Zenodo + HTR-United searches | empty | 0 | | | | nothing found under those names |

## B. Finding aids

| source | URL / endpoint | status | items found | rows in htr.csv | fetched | licence | notes |
|---|---|---|---|---|---|---|---|
| Ptolemaeus Arabus et Latinus (PAL) catalogue | https://ptolemaeus.badw.de/api/db/export (official JSON dump linked from /licenses) | ok | 1140 manuscripts (Ptolemaica-containing) | pre-1450 rows (see counts) | `finding_aids/pal_db_export.json` (12 MB) | CC BY | dates parsed from `f_date_string` / numeric fields |
| Jordanus (Folkerts) | https://ptolemaeus.badw.de/jordanus/filter (public search form GET) | ok | 13,400 MSS in database; 2445 distinct reached by 121 exact-year queries (1340-1460) + century 14/15 x 31 content keywords | see counts | `finding_aids/jordanus_hits.jsonl` | CC BY-SA 4.0 | century-only rows are labelled as such; 'Precise date' / 'Date & place' rows are exact |
| eTK / eVK2 (Thorndike-Kibre electronic) | https://cctr1.umkc.edu/search (Voigts-Kurtz Search Program), https://www.nlm.nih.gov/hmd/indexcat | key-required / not machine-accessible | | 0 | no | | UMKC search form asks for a password/e-mail; NLM IndexCat has `/cgi/` disallowed and no documented API. Jordanus carries a 'T & K' field instead. Human: use the UMKC form in a browser |
| Warburg Iconographic Database | https://iconographic.warburg.sas.ac.uk/ | partial | 107,318 images (home page figure) | 0 | home page only | | CollectionsIndex+ web UI, no documented API/export; robots.txt is empty. Not harvested. Human: search 'Jupiter' / 'planets' under MAGIC AND SCIENCE |
| Hill 1915 'Development of the Arabic Numerals in Europe' | archive.org djvu text | ok | Tables VI-XIII | see counts | `texts/finding_aids/hill1915_djvu.txt` | 1915 original; archive.org copy labelled CC BY-ND 4.0 | OCR-derived shelfmarks (noisy); every row flagged |
| Schoenberg Database (SDBM) | https://sdbm.library.upenn.edu | blocked | | 0 | no | | robots.txt: `Disallow: /` for all spiders. Human: use the web search / download links in a browser |
| Wikidata SPARQL (manuscripts 1350-1450, with manifest P6108) | https://query.wikidata.org/sparql | ok | 6916 items (3607 with IIIF manifest) | astro/calendar subset | `finding_aids/wikidata_mss_1350_1450.csv` | CC0 | inception dates are mostly century/decade approximations |
| Catalogue des manuscrits datés / Bibale / Jonas (IRHT) | https://bibale.irht.cnrs.fr, https://jonas.irht.cnrs.fr | blocked | | 0 | no | | 'Service temporairement indisponible' sentinel/guard page for scripts. Human: browser |
| Katalog der datierten Handschriften (Switzerland) | e-codices | not tried here | | 0 | no | | belongs to the DACH group (e-codices OAI/IIIF responds) |
| manuscripta.at, Mirabile, Handschriftencensus | robots.txt checked | partial | | 0 | no | | manuscripta.at disallows /kataloge and /images; handschriftencensus robots.txt lists AI crawlers; not harvested |
| Dated and Datable MSS (Oxford/Cambridge) | no machine-readable edition found | empty | | 0 | no | | Digital Bodleian entries partly covered through Wikidata rows |
| AstroBibl (PAL site) | https://ptolemaeus.badw.de/astrobibl | ok (page only) | bibliography 5500 titles | 0 | no | CC BY-SA | bibliography, not manuscripts |

## C. Specific folios / items worth a human visit

None certain from these sources: no dataset line contained a planet or zodiac sign code point. Leads based on catalogue text (not guesses of signs): Jordanus/PAL rows with `needs=b_jupiter` list astrology and planetary-table manuscripts with exact dates (see `htr.csv`, id prefixes `htr-jordanus-*`, `htr-pal-ms*`).
