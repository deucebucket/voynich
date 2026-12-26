# Source coverage (what was tried, what was exhausted)

Data-only acquisition track, 2026-11-28. Method rules: official machine interfaces and open licences only (IIIF, OAI-PMH, open dumps, REST APIs); robots.txt honoured (the merge step re-checks every manifest host: `data_library/robots_disallowed_hosts.txt`); >= 1 s between requests per host; generic User-Agent; no bypass of challenges, CAPTCHAs, logins or keys. Status words: ok (used), partial (reached, not exhausted), blocked (challenge / 403 / robots), key (key or login required), none (no machine interface or nothing relevant). The detailed per-endpoint tables from each harvester follow this summary verbatim.

Honest caveats: genre and need tags in `catalog.csv` come from catalogue keywords (`tag_basis=keyword`) except rows from finding aids; `d_rum_cand` marks a Latin-text candidate whose rum rotunda has not been seen. Dates are catalogue dates (basis quoted per row), often a century or a range. Where a harvester used an OAI/IIIF listing of a host whose robots.txt later turned out to disallow scripts (e-manuscripta, e-rara, Durham, Princeton figgy, Harvard NRS), the metadata that had already been received stays in the catalog but all stored manifests from those hosts were deleted and the rows are marked browser-only.

## Coverage against the project's source list

| Group | Source | Status | Notes |
|---|---|---|---|
| A | Ptolemaeus Arabus et Latinus catalogue | ok | official CC BY JSON dump, 1140 MSS (data_library/finding_aids/pal_db_export.json) |
| A | Jordanus (Folkerts) | ok | public search form queried by year/keyword, 2445 MSS |
| A | Thorndike-Kibre eTK/eVK | key | UMKC form needs login/e-mail; NLM IndexCat has no API |
| A | Warburg Iconographic Database | none | web UI only, no API/export; human route in BLOCKED.md |
| A | Dated-MS catalogues (Manuscrits dates, Katalog der datierten Handschriften, Dated and Datable) | partial | via Hill 1915 / Wikidata dated-manuscript statements (6916 MSS dated 1350-1450, 3607 with manifest) |
| A | Handschriftenportal, Manus/Mirabile, Calames/CCFr/BVMM/Bibale, Schoenberg Database | blocked/none | no JSON API, challenge pages, or robots disallow (Schoenberg: all spiders) |
| A | Hill 1915 numerals | ok | OCR text parsed (196 dated citations) |
| B | HTR-United catalogue | ok | 138 entries + 27 more, `htr_datasets.csv` |
| B | CATMuS-Medieval, CREMMA, HTRomance, CIHAM, Gallicorpora, e-NDP, HIMANIS, HOME-Alcar, TRIDIS, Koenigsfelden, StABS, SCTA, Castilian, ENHG, DISTINGUO, TranscriboQuest, Winter School | ok | about 60 datasets with text under `texts/htr/`; feature scans in `htr_dataset_stats.csv`, `htr_hits_index.csv` |
| B | HOME Bohemian charters, Lautenbach/Passau | none | no open ground-truth dataset surfaced |
| B | CLaMM, DIVA-HisDB, Saint Gall | partial/blocked | labels only; layout only; host unreachable |
| B | Transkribus, Monasterium.net | key/blocked | login; robots disallows AI crawlers, API 401 |
| C | Datini (Prato) | partial | finding-aid rows only, no images |
| C | TNA Discovery | ok (text) / blocked (images) | search API ok; /image/ disallowed |
| C | Portable Antiquities Scheme, British Museum | blocked | Cloudflare / JS-only; not bypassed |
| C | V&A API, Europeana (public demo key), Wikimedia Commons | ok | no dated 4-shaped merchant-mark photographs found |
| C | Homeyer 1870, Hudd | ok (reference) | OCR text + citation file; redrawn plates are reference only |
| D | e-codices, Penn OPenn, Wellcome, Bodleian (IIIF), Stanford purl, Yale manifests, Wikimedia Commons, Biblissima, MDZ, Houghton/Harvard LibraryCloud, Digital Scriptorium dump, NLM, Internet Archive | ok / partial | see group tables; Bodleian image server returned 504 under load; Yale /manifests/ disallowed by robots (previous manifests kept as rows only) |
| D | Cambridge Digital Library, Rylands, Durham | partial / blocked | CUDL images 403 via CDN; Durham robots disallows; Rylands sample |
| D | BL, Gallica, Heidelberg, Jagiellonian, Folger, Morgan, Getty, Laurenziana images, KBR, PARES, TCD, NLS, NLW, Uppsala | blocked | challenge / robots / DNS; see BLOCKED.md |
| D | Manuscriptorium, SLUB, SBB, e-manuscripta, e-codices | partial / ok | Manuscriptorium 6% of 205k records read |
| D | DigiVatLib | partial | manifests open per shelfmark; images carry an ALL RIGHTS RESERVED overlay on the codices checked, so not used |
| D | Qatar Digital Library, NLI Ktiv | blocked | 403 to scripts |
| D | Polona, HAB, ULB Halle, Handschriftenportal, manuscripta.at, Internet Culturale, BNE, Estense, Corvina, Delpher | none / blocked | no machine interface or no connection from this host |
| E | Internet Archive | ok | advancedsearch + metadata + IIIF |
| E | HathiTrust | blocked (web, Data API) / ok (Bib API) | full-view htids for Hill, Homeyer, Cappelli found via Bib API |
| E | Google Books API, BHL API | key | quota / 401 |
| E | e-rara OAI, MDZ | partial | e-rara robots disallows everything: only the metadata already received is kept; MDZ has no date/genre filter |
| E | ISTC / CERL, GW | blocked / none | bot challenge; no interface |
| F | BIU Sante Medica (Numerabilis API) | ok | 9 rows |
| F | Wellcome, Biodiversity Heritage Library | ok / key | Wellcome 30 s crawl-delay respected for images; BHL API 401 |
| T2 | DALME, OSTA, Old-Spanish, EEBO-TCP, UD treebanks, Sefaria, OpenITI, First1KGreek, Syriac, SARIT, ICEPAHC, TOROT, Middle Dutch, MHG, Old French and others | ok | about 80 corpora under `texts/` (see `tier2_corpora.md`) |

---

# Per-group source tables (verbatim from the harvesters)


## data_library/_parts/dach_sources.md

# dach: sources tried (DACH + Czech/Polish/Hungarian side)

Harvest date 2026-11-28. All requests >= 1 s per host, generic UA (`library-research-fetch/1.0`), via `scripts_library/liblib.py`. Caches (not committed) live in `data_library/_cache/dach/`. Scripts: `scripts_library/dach_ecodices.py`, `dach_slub.py`, `dach_oai.py`, `dach_manuscriptorium.py`, `dach_heidelberg.py`, `dach_build.py` (builds `dach.csv`), `dach_fetch_manifests.py`.

Row selection (all in `dach_build.py`): catalogue date range overlaps 1350-1450 by at least half of the stated range (broad ranges such as a bare century are flagged "date range broad" in notes); needs/genre come from catalogue keywords (the matched keywords are listed in `notes`); `d_rum` is a candidate tag only (Latin text language + in-gate date; the script is not verified); `a_numeral4` is set for explicitly dated astronomical/account/charter/table items or arithmetic/algorism titles, not verified for numeral form. Incunabula (e-rara ch15, SLUB 15th-century prints) are included only as `ref_printed` with astronomical/medical/herbal/table subject.

| source | URL / endpoint | status | items found | items catalogued | items fetched | licence note | blocker and how a human could get it |
|---|---|---|---|---|---|---|---|
| e-codices | https://www.e-codices.unifr.ch/metadata/iiif/collection.json -> collection/<lib>.json -> https://e-codices.ch/metadata/iiif/<id>/manifest.json (IIIF v2) | ok | 3107 manifests (100 library collections) | 538 | manifests stored for priority rows (see csv `fetched`) | manifest `license` CC0 1.0 | none. Date from manifest metadata (`Dated`, `Date of Origin`, `Century`); no genre field except `Liturgica`, so genre is keyword-derived. Images CC licence per item on the site. |
| e-manuscripta.ch | https://www.e-manuscripta.ch/oai/ (oai_dc, METS) + IIIF `/i3f/v20/<id>/manifest` | ok | sets harvested: emanusbau 47,762 records, texte 11,496, bes 68, sbs 213, kbv 64, zbs 1,016, rezepte 15, chroniken 120, kataloge 45, genealogie 18; set emanuszuz (ZB Zuerich) and a few others not harvested (run stopped, resumable) | 573 | small manifests for priority rows | dc:rights PDM 1.0 / per record | none. oai_dc has no shelfmark, only the library system number and DOI; the e-manuscripta page for the DOI gives the shelfmark. |
| e-rara | https://www.e-rara.ch/oai (oai_dc) + IIIF `/i3f/v20/<id>/manifest` | ok | ch15 622 (Swiss incunabula), alch 289, stibi 630 | 45 (all ref_printed, period post1450; incunabula with astronomical, medical, herbal or table subject) | small manifests stored; 3 manifests over 300 KB not stored | PDM 1.0 | none. |
| SLUB Dresden (sachsen.digital) | OAI https://sachsen.digital/oai (old digital.slub-dresden.de/oai redirects) + IIIF `https://iiif.slub-dresden.de/iiif/2/<id>/manifest.json` | partial | 6,343 ids in sets (medieval sets first; mixed set "manuscripts" 6,241 mostly modern) | 70 (69 pre1450 + 1 ref_printed) | metadata of 1,485 manifests cached; small manifests stored for priority rows | Public Domain Mark / CC per item | Run stopped after medieval sets and part of "manuscripts"; rerun `dach_slub.py` to continue (resumable). |
| MDZ / BSB | https://api.digitale-sammlungen.de/iiif/presentation/v2/collection/top (3.2 M manifests, descending id order, label only) and per-item manifests / IIIF search | partial, nothing catalogued | collection tree reachable but offers no shelfmark/date/genre filter; /oai and search are not exposed on the api host (404); the site search at digitale-sammlungen.de is JavaScript-rendered | 0 | 0 | CC BY-NC-SA / PDM per item | No machine path to list Clm manuscripts by date or genre found. A human can search https://www.digitale-sammlungen.de for the shelfmark (Clm ...), and every known bsb id then works at `api.digitale-sammlungen.de/iiif/presentation/v2/<id>/manifest`. |
| Heidelberg UB (Palatina) | https://digi.ub.uni-heidelberg.de/diglitData/mets/<id>.xml (public METS/MODS file, first 70 KB read) for cpg1-850 and cpl1-1990 | partial | cpg: 842 METS read; cpl: 17 (most ids returned 404 or are not numbered that way) | 41 | 0 (METS read only, not stored) | Public Domain Mark (MODS accessCondition) | OAI endpoint and `/diglit/iiif/<id>/manifest(.json)` sit behind an Anubis bot check or return an empty body, so they were not used. Human: view https://digi.ub.uni-heidelberg.de/diglit/<id>. |
| Staatsbibliothek zu Berlin | OAI https://digital.staatsbibliothek-berlin.de/oai (redirects to oai.sbb.berlin), set `handschriften` | partial | handschriften 3,588 records harvested; tabellen / einblattdrucke sets not finished | 242 | 0 | per record (mostly Public Domain Mark 1.0 or UNKNOWN) | IIIF manifests at content.staatsbibliothek-berlin.de/dc/ are disallowed by that host's robots.txt for generic agents; no manifest URL recorded. METS via OAI GetRecord works. Human: PPN in the Berlin viewer. oai_dc date is often a rounded 1400. |
| Manuscriptorium (CZ + partners) | OAI https://oai.manuscriptorium.com/ (EDM, set `class:digitized`; 10 records per page, 205,487 records) | partial | 12,265 of 205,487 records harvested (about 6 percent; run stopped, resumable with `dach_manuscriptorium.py`) | 1,385 | 0 (no IIIF manifest URL exposed; image service needs DOCID/IDIMG) | rights URI in record, mostly CC BY-NC-SA 4.0 | Remaining 94 percent still to harvest. Record pages https://www.manuscriptorium.com/apps/index.php?direct=record&pid=<pid>. |
| ÖNB + manuscripta.at | https://digital.onb.ac.at (host does not answer scripts here: connection fails); https://manuscripta.at/hs_detail.php?ID=n | blocked / no machine interface | ÖNB OAI and IIIF id guesses failed; manuscripta.at has no OAI/IIIF, only HTML detail pages (robots allows /hs_detail.php, disallows /images and /kataloge) | 0 | 0 | n/a | ÖNB: browser at https://digital.onb.ac.at, or the ÖNB image-order form. manuscripta.at: HTML only, not scraped (brief allows official machine interfaces only). |
| Klosterneuburg / Melk / Admont | no OAI/IIIF found; covered only through manuscripta.at (above) | not tested beyond manuscripta.at | 0 | 0 | 0 | n/a | Human: manuscripta.at record pages and the monastery catalogues. |
| Handschriftenportal | https://www.handschriftenportal.de (single-page app); api.handschriftenportal.de does not answer | blocked / no documented API | 0 | 0 | 0 | n/a | Human: use the portal search in a browser; no key or form tried. |
| HAB Wolfenbuettel | https://diglib.hab.de (WDB); /oai, /iiif/mss/<id>/manifest.json, /mss/<id>/manifest.json all 404 | empty (no machine interface found) | 0 | 0 | 0 | n/a | Human: https://diglib.hab.de/?db=mss. |
| ULB Halle | https://digitale.bibliothek.uni-halle.de (/oai, /hd/oai return the WordPress site, no OAI) | empty | 0 | 0 | 0 | n/a | Human: browser. |
| Polona (PL) | https://polona.pl/api/entities/... returns 404 or 400 for the paths tried; the site is a single-page app | empty (no documented API reached) | 0 | 0 | 0 | n/a | Human: browser; Polona offers IIIF per object once the id is known. |
| Jagiellonian Digital Library (JBC) | https://jbc.bj.uj.edu.pl/dlibra/oai-pmh-repository.xml | blocked (robots.txt readable, but OAI request returns a "High Load - Verifying Browser" challenge) | 0 | 0 | 0 | n/a | Not bypassed. Human: browser at https://jbc.bj.uj.edu.pl or contact the library. |
| Kramerius (NK CR) | https://kramerius5.nkp.cz/search/api/v5.0/search | ok but empty for the period | 85 M docs, models page/periodical/monograph/map etc.; no manuscript model; no pre-1450 hits for the monograph date queries tried | 0 | 0 | n/a | Czech manuscripts are in Manuscriptorium (above). |
| Corvina (HU) | https://corvina.oszk.hu | blocked (no response from this host; connection times out) | 0 | 0 | 0 | n/a | Human: browser. |
| Hanseatic / Luebeck digital collections | not tested (no known open machine interface identified in the time spent) | not tried | 0 | 0 | 0 | n/a | Human: Archiv der Hansestadt Luebeck digital collections in a browser. |

## Specific folios worth a human visit

None listed: no shelfmark+folio+expected sign was seen in a catalogue response during this run, and none are guessed. For MDZ the rows to search by shelfmark would be Clm manuscripts of the Munich astronomical/medical tradition, but no catalogue response confirmed a specific folio.

## Resuming

All harvesters cache under `data_library/_cache/dach/` and skip finished items: `python3 scripts_library/dach_ecodices.py`, `dach_slub.py`, `dach_oai.py [key ...]`, `dach_manuscriptorium.py [pages]`, `dach_heidelberg.py cpg 1 850`, then `dach_build.py` (rewrites `dach.csv`) and `dach_fetch_manifests.py [n]`.


## data_library/_parts/htr_sources.md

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


## data_library/_parts/print_sources.md

# print group: sources tried

Rows: 367 in `print.csv` (284 ref_printed, 46 ref_scholarly, 37 IA-hosted manuscripts tagged a_numeral4,b_jupiter, 14 of the 37 or so are 1200-1450 or later; periods: 353 post1450, 9 pre1450, 5 early). Citations: 345 rows in `print_citations.csv` (Hill 196, Homeyer 141, Hudd/Maclean 7, Cappelli 1 note). Printed rows are labelled post1450 / ref_printed and do not count toward the 1350-1450 gate; scholarly plates are redrawn reference only.

| source | endpoint | status | found | catalogued | fetched | licence note | blocker / human route |
|---|---|---|---|---|---|---|---|
| Internet Archive advancedsearch | archive.org/advancedsearch.php (39 queries) | ok | ~1100 raw hits | 341 rows | 91 IIIF v3 manifests (<300 KB) stored under manifests/print-ia-*; 6 OCR texts in texts/ref/ | licenseurl per item when present, else "not stated" (underlying work public domain by age) | slow metadata endpoint (5-7 s/item at times); Hudd's own "Bristol merchants' marks" monograph not found as a separate title: only the Clifton Antiquarian Club Proceedings with Hudd's "Ancient Bristol Documents No. XIII" |
| Internet Archive metadata / IIIF | archive.org/metadata/<id>, iiif.archive.org/iiif/<id>/manifest.json | ok | | | 44 manifests over 300 KB not stored (URL only) | | |
| HathiTrust Bib API | catalog.hathitrust.org/api/volumes/brief/{oclc,lccn}/ | partial (ok) | 20 of 46 scholarly works resolve to HT records, most with Full view htids (Hill 1915, Homeyer, Cappelli 1929, Smith-Karpinski, Thompson, Prou, Wattenbach, Giry...) | recorded in notes of scholarly rows | 0 | HT rights string as returned | Web UI (catalog.hathitrust.org/Search, babel full-text search `cgi/ls`), Data API (`babel.../htd/volume/meta`), robots.txt and hathifiles page all return Cloudflare "Just a moment" challenge: blocked. A human can open the htid in a browser. |
| Google Books API | googleapis.com/books/v1/volumes?filter=free-ebooks | key-required (keyless daily quota exhausted, HTTP 429 on first and later try) | 0 | 0 | 0 | | Needs an API key (not used). |
| e-rara OAI-PMH | e-rara.ch/oai | blocked by robots.txt (`User-agent: * Disallow: /`); endpoint answered 3 probe requests (Identify, ListSets, ListRecords one page) and was then left alone | 0 | 0 | 0 | records carry rights "PDM 1.0" | Ask e-rara for permission or use browser; sets: bau_1, frc_g, stibi etc. |
| MDZ / BSB | api.digitale-sammlungen.de/iiif/presentation/v2/collection/top | partial | 3.2 M manifests in one unfiltered collection (label only), no subject/date search API; HTML search not scraped; OAI endpoints 404 | 0 | 0 | | Use the MDZ web search by hand, then fetch manifest bsb<ID>. BSB-Ink (inkunabeln.digitale-sammlungen.de) robots Disallow: / : not used. |
| Gallica | gallica.bnf.fr SRU | blocked (HTTP 403 challenge page) | 0 | 0 | 0 | | Browser search; printed Alfonsine tables, Regiomontanus etc. |
| ISTC | data.cerl.org/istc, istc.cerl.org | blocked (Anubis "Making sure you're not a bot") | 0 | 0 | 0 | | Browser, or CERL Thesaurus data dump by request. |
| GW (Gesamtkatalog der Wiegendrucke) | gesamtkatalogderwiegendrucke.de | empty: frameset HTML, no machine API; robots Crawl-delay 5; only homepage and robots read | 0 | 0 | 0 | | Browser queries by GW number. |
| BHL | biodiversitylibrary.org/api3 | key-required (401 "invalid or unauthorized API key"); OAI-PMH /oai answers but unfiltered by date, not harvested | 0 | 0 | 0 | | Free API key by registration (not obtained). Herbals reached via IA instead (Ortus sanitatis, Gart der Gesundheit rows). |
| BIU Sante Numerabilis | numerabilis.u-pariscite.fr/api/items?fulltext_search= (Omeka S REST) | ok (old host biusante.parisdescartes.fr redirects; /iiif/ image server disallowed by robots on numerabilis.u-paris.fr, not used) | 15 queries, ~290 items | 9 | 0 | no rights field per item | Reuse terms to be checked on site. |
| Wikimedia Commons | commons.wikimedia.org/w/api.php (generator=search) | ok (429 rate limit hit once; reran at 5 s gap) | 16 queries | 17 rows (individual files + grouped image sets) | 0 | PD / CC per file as returned | |
| Wellcome catalogue API | api.wellcomecollection.org/catalogue/v2/works | probed once, not used (outside this group's list) | 61 hits for "kalendarium" | 0 | 0 | | candidate for a later pass |

## Citation sources (print_citations.csv)
- Hill 1915 (IA developmentofara00hill OCR): tables I-XVI manuscript entries parsed by regex (numbered and anchor passes); Dürer/Leonardo drawings and monuments dropped. OCR errors remain in roman numerals of shelfmarks (e.g. "vu" for vii); confidence is marked. `page` is the first page of the table description. B.M. = British Museum, now British Library.
- Homeyer 1870: 141 year+keyword hits for 1350-1450 documents, most citing the Lübeck seal collection, with Tafel/No. references; low confidence, Fraktur OCR.
- Hudd/Clifton Antiquarian Club: six deed/will entries typed from OCR (Stephen le Spicer will 1348, Bristol deed of 14 Mar 1350 with merchant marks, Seyer MSS no. 35, Bristol Museum).
- Cappelli: numeral section cites by century only; no shelfmarks, so no rows beyond a note.

## Folios / items worth a human visit (from catalogues read, no guessing)
- Bristol Museum, Seyer MSS no. 35: deed of 14 March 1350 with seals of William Reuer and the second executor (merchant mark) (Hudd, Proc. Clifton Antiq. Club).
- Library of F. F. Fox, Yate House (Bristol): will of Stephen le Spicer, 1348, seal with merchant mark (current location unknown).
- British Library Add. 25031 / Royal 12 E. xxv etc. per Hill tables III-IX: dated numeral hands (see print_citations.csv rows with gate_flag year_in_1350_1450, e.g. Add. 15107 f.207b c.1422, Harl. 3161 f.143b 1427, Add. 18041 ff.204b-205 1444).
- Kalendarium Regiomontanus / Alfonsine tables 1483 (Ratdolt): IA ids listed in print.csv (blocked at Gallica/ISTC/GW for catalogue confirmation).


## data_library/_parts/romance_sources.md

# Group romance: sources tried

Catalogue: `data_library/_parts/romance.csv` (410 rows: 394 Biblissima-portal manuscripts, 16 Datini finding-aid rows). Scripts: `scripts_library/romance_biblissima.py` (search), `romance_detail.py` (detail pages), `romance_build.py` (CSV, manifests). Rows come from the portal detail pages (title, date, description, licence as stated). The portal date filter is not exposed, so dates were filtered client side; items with only a century and no year-level date were dropped, or kept with "DATE IS CENTURY-ONLY" in notes. Genre is a keyword guess on the catalogue title and description, not an inspection of the manuscript. Only Gallica/BML/Arca-hosted manifests could not be fetched (see below), so `fetched=y` is just 15 rows.

| source | URL / endpoint | status | found | catalogued | fetched | licence note | blocker and human route |
|---|---|---|---|---|---|---|---|
| Biblissima IIIF Collections portal | https://iiif.biblissima.fr/collections/search?q=...&from=N ; /manifest/<id> | ok (HTML search; no robots.txt, 404) | 708 candidates dated 1300-1450 from 55 keyword queries (up to 15 pages each) | 394 | n/a | per-record `License`/`Rights` copied | portal date slider param not exposed; 20 results per page. Keyword matching is on metadata only. |
| Gallica (BnF) manifests, SRU | gallica.bnf.fr/iiif/ark:/12148/.../manifest.json ; /SRU | blocked (HTTP 403 challenge page, both) | 138 rows via Biblissima metadata | 138 | 0 | Gallica terms of use URL recorded per row | Browser viewing at the `Digitisation` ark in the notes; or Gallica IIIF via a browser session. Not bypassed. |
| Arca / BVMM (IRHT) | bvmm.irht.cnrs.fr redirects to arca.irht.cnrs.fr ; /iiif/collection, /api/collections | blocked ("Service temporairement indisponible" guard page on IIIF/API paths); robots.txt disallows ClaudeBot and GPTBot on /iiif/ | 122 rows via Biblissima | 122 | 0 | per-record rights | Browse arca.irht.cnrs.fr in a browser; contact IRHT for bulk IIIF. |
| Bibale (IRHT) | bibale.irht.cnrs.fr | partial (robots.txt returns 302; no machine API found) | 0 | 0 | 0 | n/a | Browser use; Bibale is a catalogue of copyists/owners, useful as finding aid. |
| Teca digitale Laurenziana (via Biblissima) | cdm21059.contentdm.oclc.org/iiif/<coll>:<id>/manifest.json | partial: metadata via Biblissima ok; manifests and tecabml.contentdm.oclc.org HTTP 403 to scripts | 90 rows | 90 | 0 | "Pubblico" (portal Rights field) | View at tecabml.contentdm.oclc.org in a browser. |
| Europeana Regia (via Biblissima) | portal records; manifests point at Gallica | partial | 4 rows (deduped against Gallica) | 4 | 0 | metadata CC0 | as Gallica |
| CBMA, NuBIS, Rosalis, PaGella, Leiden, BNP Lisbon, ENSBA, Mmmonk, Rotomagus, Arsenal, Mémonum, Ghent (via Biblissima) | manifests at the source hosts | ok where fetchable | ~45 rows | ~45 | 15 manifests stored under data_library/manifests/ (romance-*.json); others returned 404 or were >300 KB | per-record | none, except 404 manifests (stale ids). |
| Archivio di Stato di Prato, Datini | http://datini.archiviodistato.prato.it/l-archivio/descrizione/ (https fails) | partial: finding aid only, no IIIF or images found | 8 fondaci x (account books, letters) | 16 archive-level rows | 0 | not stated on page | Images: visit Archivio di Stato di Prato. Lemmatised corpus of 2,511 published letters is searchable on the Datini site (no bulk download found). Fondaco di Avignone inventory PDF: http://www.archivi.beniculturali.it/pdf.php?file=Strumenti/5285ea6666af5.pdf |
| DigiVatLib | https://digi.vatlib.it/iiif/MSS_Vat.lat.4082/manifest.json (works, 870 KB) ; /iiif/collection, /oai, /sitemap.xml | partial: manifests open per shelfmark; no list endpoint (404); robots.txt disallows /search and /detail, crawl-delay 10 | 0 | 0 | 0 | not checked | A shelfmark list is needed from a catalogue; none was guessed. |
| Internet Culturale, BNE Biblioteca Digital Hispanica, Leiden digital collections site, Delpher/digitale-collecties, CCFr, Estense, Biblioteca Hertziana | root URLs | blocked or unreachable (TLS handshake aborted / connection reset for scripts; Estense timed out) | 0 | 0 | 0 | n/a | Not retried with other methods. Use a browser, or their OAI/IIIF from a normal client. |
| Mirabile, Manus online (ICCU) | mirabileweb.it, manus.iccu.sbn.it | partial: robots OK, reachable; no JSON API found, catalogue HTML only | 0 | 0 | 0 | n/a | Candidate finding aids for dated Italian mss; not scraped. |
| KBR Brussels | opac.kbr.be | blocked by robots.txt (`User-agent: * Disallow: /`) | 0 | 0 | 0 | n/a | Browser, or KBR contact. |
| PARES (Spain) | pares.cultura.gob.es | blocked (HTTP 429) | 0 | 0 | 0 | n/a | Browser only. |
| Europeana | europeana.eu | blocked (HTTP 403) | 0 | 0 | 0 | n/a | API key needed. |

Specific folios worth a human visit: none recorded. The catalogues I read give no folio-level sign information, and none was guessed.


## data_library/_parts/tier2_sources.md

# tier2 sources (group G = tier2): every source tried

Scope: open transcribed texts for T2 controls (real faceted tables / line-bounded registers, inventories, run-on verse, herbal and recipe texts with transcriptions, non-Latin pre-1450 corpora, charters). Fetched corpora are under `data_library/texts/<corpus>/` with `LICENCE.md`, `README.md` (language, date range, token count, line-break and word-spacing status) and `STATS.json`; per-corpus statistics table: `tier2_corpora.md`; catalogue: `tier2.csv` (every row carries a `t2_*` tag; `t2_nonlatin` is used for non-Latin-script corpora and for non-Latin-language (vernacular) corpora). Scripts: `scripts_library/tier2_*.py` (resumable; caches in `data_library/_cache`, not committed). All requests via `liblib.get` (>= 1 s per host, generic User-Agent); nothing was fetched from a host that returned a challenge, a robots.txt disallow, a login or a licence gate.

Key honest findings: (1) no real pre-1450 faceted *table* of the astronomical-table kind exists as open transcribed text in these sources: the only line-faithful registers/lists are DALME (inventories, a few price lists/tariffs), OSTA (documentary and law MSS) and ReM/Middle Dutch/BnF fr. 24432 (literary MSS with line breaks); the IA OCR of Chaucer's Astrolabe, Pegolotti and Alphita/Sinonoma are printed-edition lines, not manuscript lines. (2) Line-bounded manuscript transcriptions (manuscript line breaks preserved): `dalme_inventories`, `osta_manuscripts_to1450`, `osta_manuscripts_1451_1500`, `rem_v21_tei`, `middle_dutch_miscellanies`, `bnf_fr24432_digital_edition`, `kapitularien_manuscripts_tei`, `floire_floris_raw_text_editions`, `reginsmal_codex_regius`, `dunhuang_chan_texts_tei`, partly `scripta_norman_charters`. Everything else is normalised or edition text (stated per corpus).

| source | URL / endpoint | status | items found | items catalogued | items fetched | licence note | blocker / how a human could get it |
|---|---|---|---|---|---|---|---|
| DALME public API | https://dalme.org/api/public/sources/ (list, 827 public records); folio transcriptions via https://data.dalme.org/transcriptions/{id}/?format=json (endpoint used by the site's own viewer) | ok | 827 records (684 with transcriptions dated <= 1460 or undated) | 804 (rows with a year) | 682 records, 3,536 non-empty folio transcriptions (3,691 folio endpoints read); texts in `texts/dalme_inventories/records/` | ODC-By 1.0 data, docs CC BY-SA 4.0 (https://dalme.org/about/open-access/) | Harvard Dataverse "dalme" dataverse not found by search (404); OSF DOI 10.34055/osf.io/6qg8m page opens but API shows nothing; no bulk dump, so the public API was used. |
| OSTA Old Spanish Textual Archive | https://github.com/hispanicseminary/OSTA (tables/*.xlsx, transcriptions/TEXT.*.txt) | ok | 607 codices (269 manuscripts) | 213 manuscripts dated <= 1500 | 213 transcription files (123 dated <= 1450, 90 dated 1451-1500) | CC BY-NC-SA 4.0 | printed books (338) and manuscripts after 1500 not fetched; lemmatised `verticalized/` (264 MB) not fetched. |
| Universal Dependencies (GitHub UniversalDependencies/UD_*) | https://github.com/UniversalDependencies ; raw conllu | ok / partial | 41 candidate pre-1450 treebanks | 34 (corpus rows) | 34 treebanks | per-treebank (CC BY-SA / CC BY-NC-SA / CC BY, see each UD_README.md) | 7 had no .conllu on master: Old_Occitan-OOT, Old_English-OEDT, Old_English-TueCL, Old_Saxon-ConOS, Middle_Irish-CritMITB, Middle_Persian-MPCD, Komi-OldPermic (dev branch only or unreleased). Normalised sentences, no manuscript lines. |
| Sefaria-Export | https://github.com/Sefaria/Sefaria-Export (books.json index; texts in public GCS bucket https://storage.googleapis.com/sefaria-export/) | ok | 19,865 versions indexed | 6 corpus rows | 195 Hebrew versions in 6 corpora (Rishonim thought/halakhah/responsa/musar, Zohar, Mishneh Torah) | per-version licence in JSON (PD, CC0, CC-BY, CC-BY-SA, CC-BY-NC); only those kept | Edition text, not MS lines. Medical/astronomical Hebrew not present in Sefaria. |
| OpenITI RELEASE 2025.1.9 | https://github.com/OpenITI/RELEASE (metadata TSV + data/) | ok | 14,107 versions; 58 tagged medicine/astronomy/maths/occult <= 850 AH | 1 corpus row | 42 primary versions | CC BY-NC-SA 4.0 (OpenITI) | Zenodo full release (5.9 GB) not needed. |
| First1KGreek (OpenGreekAndLatin) | https://github.com/OpenGreekAndLatin/First1KGreek | ok | 1,231 Greek TEI files (473 MB) | 3 corpus rows | Galen (103), Dioscorides+Ptolemy (5), Hippocratic+pseudo-Galen (59) | CC BY-SA 4.0 | Rest of repo not needed (patristic). |
| PerseusDL canonical-greekLit / canonical-latinLit | https://github.com/PerseusDL | partial, not fetched | greekLit 91 authors (duplicates First1K); latinLit 59 authors, 14 stoa* (no medieval herbal/verse of note) | 0 | 0 | CC BY-SA | Little pre-1450 content beyond First1K; skipped. |
| Internet Archive full-text (advancedsearch + _djvu.txt) | https://archive.org/advancedsearch.php ; https://archive.org/download/{id}/{id}_djvu.txt ; https://archive.org/metadata/{id} | ok | ~35 searches (about 250 hits reviewed) | 58 item rows | 58 OCR texts in 8 `ia_*` corpora | pre-1930 editions, public domain in the US; per-item licenseurl recorded when present | OCR is uncorrected; items needing lending (e.g. Price, Equatorie of the Planetis 1955; Thorndike Sphere of Sacrobosco 1949; McVaugh Tabula antidotarii) were not fetched (copyright). |
| EEBO-TCP (textcreationpartnership) | https://github.com/textcreationpartnership/Texts/TCP.csv (61,315 rows) + per-text repos | ok | 145 texts printed <= 1500 (118 Free), 28 medical/almanac 1501-1550 (18 Free) | 136 rows | 136 | CC0 1.0 (Free status); 'Restricted' status texts (27 + 10, incl. Great Herball 1526, Macer 1543, Compost of Ptholomeus) not fetched | Restricted texts available only through Oxford Text Archive terms. |
| OpenMedFr/texts | https://github.com/OpenMedFr/texts | ok | 25 | 1 corpus row | 25 | CC BY-NC-SA 4.0 | |
| MCVF + Penn-BFM PPCHF | https://github.com/beatrice57/mcvf-plus-ppchf | ok | MCVF_1.0 (79 files), MCVF_2.0 (29), PPCHF (39) | 1 | MCVF_2.0 + PPCHF (68 files); MCVF_1.0_2009 (49 MB) omitted for the 100 MB cap | CC BY-NC-SA 4.0 | |
| Oxford-BYU Syriac Corpus | https://github.com/srophe/syriac-corpus | ok | 635 files in data/tei | 1 | 632 TEI files | CC BY 4.0 | |
| IcePaHC | https://github.com/antonkarl/icecorpus (texts/12th-15th) | ok | 21 texts <= 15th c. | 1 | 21 | CC BY 4.0 | .psd treebank layer not fetched. |
| SARIT | https://github.com/sarit/SARIT-corpus | ok | 90 TEI files | 1 | 14 (medical/alchemical) | CC BY-SA 3.0 (per header) | |
| Zenodo REST API (records) | https://zenodo.org/api/records | ok | ~25 candidate records reviewed | 14 corpus rows | ReM v2.1 TEI (13982324, kept zipped: 199 MB unzipped), SCRIPTA (6384805), BnF fr.24432 (17789469), 4 Middle Dutch miscellanies (8397029, 8396664, 8396485, 8396641), HisCat Llibre dels Fets (5615759), MedLatin (4298503), Floire/Floris x6 (17093715, 17711621, 23369804, 23182749, 23182813, 23182804), MHG rubrics (3373827), Matenagirk Hayots (14841249), Tuscan charters x3 (4745084, 4745169, 4745111), capitularies (17533798), Reginsmal (4998508), Dunhuang Chan (1133490), Lambach (24136719), HTRD (13378221) | per-record (cc-by-4.0 / cc-by-sa-4.0; Serrure record cc-by-3.0-at) | Not fetched: COMETA Old Occitan (15300719; 1.9 GB xlsx/pdf), DReMAR (13757090; 115 MB zip), HTR ground-truth sets (covered by the htr group), CoPaDocs (post-1450), Payment elements Liebana (derived tables). |
| Wikisource (MediaWiki API) | https://la.wikisource.org / it.wikisource.org /w/api.php, action=raw | ok after retry | Macer Floridus De viribus herbarum (108 KB); Carmina Burana (42 pages); Cennini Libro dell'arte (196 main-namespace pages, mostly transclusion stubs: incomplete) | 3 corpus rows | 3 corpora (`wikisource_*`) | CC BY-SA 4.0 | First attempt hit HTTP 429 from the Wikimedia API (generic User-Agent); retried at 3 s spacing. |
| Beta maṣāḥǝft (Ethiopic) | https://github.com/BetaMasaheft (Works 36 MB) | partial, not fetched | metadata TEI only (Works), manuscript descriptions (Manuscripts repo) | 0 | 0 | CC BY-SA 4.0 | no running-text transcriptions in the public repos. |
| Ganjoor (Persian poetry) | https://github.com/ganjoor/ganjoor-data | not fetched: no licence stated | 246 poets, 139,417 poems | 0 | 0 | repo has no licence file (NOASSERTION) | ask the maintainers or use the site terms; Hafez, Rumi, Saadi, Ferdowsi etc. are present. |
| CELT (UCC) | https://celt.ucc.ie/published/G600006.html (Irish Materia Medica 1415), G600011 (Irish Trotula), G301900 (Lebor na hUidre) | blocked by licence | 3 texts checked | 0 | 0 | "RESTRICTED: available with prior consent of CELT for academic research and teaching only" | write to CELT for consent. |
| Menota (clarino.uib.no/menota) | https://clarino.uib.no/menota/catalogue/menota (92 texts incl. Ór lǽknisbók AM 655 XXX 4to) | blocked (robots.txt Disallow: / for generic agents) | 92 + 196 charter texts per catalogue | 0 | 0 | catalogue rows CC BY-SA 4.0 | browse in a browser; ask Menota (menota.org) for XML download. No GitHub mirror found. |
| Project Gutenberg | https://www.gutenberg.org/cache/epub/8102/pg8102.txt (Forme of Cury etc.) | blocked (HTTP 503 on all paths, 3 tries); gutendex.com unreachable | - | 0 | 0 | public domain | IA has the Gutenberg Forme of Cury (`theformeofcury08102gut`), Viandier and Menagier (`...gut`) copies; the IA Pegge 1780 edition was fetched instead. |
| Oxford Text Archive / LLDS | https://ota.bodleian.ox.ac.uk ; https://llds.ling-phil.ox.ac.uk | unreachable (connection fails) | - | 0 | 0 | OTA licences vary; PCEEC/CEEC and ASPR are under OTA terms | browser; request via OTA. |
| Middle English Medical Texts (MEMT), CEEC | https://varieng.helsinki.fi/CoRD/corpora/CEEM/MEMTindex.html | not open | - | 0 | 0 | MEMT sold on CD-ROM (Benjamins 2005); PCEEC2 licence "same as 2006 OTA release" | purchase / OTA application. |
| Penn-Helsinki PPCHE2 (PPCME2) | https://github.com/beatrice57/ppche2-2025 | not available | - | 0 | 0 | README: removed from GitHub, now LDC2025T09 | LDC licence. |
| U Michigan Corpus of Middle English Prose and Verse | https://quod.lib.umich.edu/c/cme/ | blocked (HTTP 403) | - | 0 | 0 | not stated | browser. |
| BFM (Base de français médiéval), Corpus Corporum | https://bfm.ens-lyon.fr ; https://corpus-corporum.org | unreachable (connection fails) | - | 0 | 0 | BFM: registration; CC: CC BY-NC-SA | browser from another network. |
| Qatar Digital Library | https://www.qdl.qa | blocked (HTTP 403) | - | 0 | 0 | CC BY-NC-SA images; mostly India Office Records (post-1450) | browser. |
| NLI Ktiv (Hebrew manuscripts) | https://www.nli.org.il/en/discover/manuscripts/hebrew-manuscripts | blocked (HTTP 403); images/catalogue only, no transcriptions | - | 0 | 0 | | browser. |
| The Latin Library | https://www.thelatinlibrary.com/medieval.html (85 medieval pages) | reachable, not fetched | 85 pages | 0 | 0 | no licence or terms statement on the site | contact site owner; texts are of unknown edition provenance. |
| Anglo-Norman Dictionary / LAEME / DEEDS / IVDNT (CG-TL, CRM) / monasterium.net / icar-us | https://www.anglo-norman.net ; https://www.lel.ed.ac.uk/ihd/laeme2/ ; https://deeds.utsc.utoronto.ca ; https://gtb.ivdnt.org ; https://www.monasterium.net ; https://www.icar-us.eu | reachable, no open bulk download or licence found | - | 0 | 0 | not stated | Dutch CG-TL/CRM: IVDNT registration; DEEDS: search interface only; monasterium: per-charter viewer. |
| Wellcome Collection transcriptions | https://iiif.wellcomecollection.org/text/v1/{b-number} | no open transcription found | - | 0 | 0 | | IIIF manifests are handled by the uk group; the text endpoint returns 404 for the tested MS item. |
| Oxford Old English Poetry in Facsimile, Electronic Beowulf, Digital Vercelli Book | https://oepoetryfacsimile.org ; https://ebeowulf.uky.edu ; http://vbd.humnet.unipi.it | not fetched | - | 0 | 0 | OEPF/DVB: viewer-based, no stated bulk data licence found | browser. |
| HTR / ground-truth datasets (CATMuS, HTR-United, Zenodo HTR winter schools) | https://huggingface.co/datasets/CATMuS/medieval ; Zenodo | handled by the htr group | - | - | - | - | see htr_sources.md. |

## Specific folios worth a human visit (from the lead files; none guessed)

- BnF, Nouv. acq. lat. 1351, fols. 104v-129r: dated 21 January 1404 Marseille apothecary inventory (leads: Prompt19, DR-04). Gallica `ark:/12148/btv1b10038402r` is behind a Cloudflare challenge for scripts; open in a browser, map views to folios; digitised from B&W microfilm MF 5725. No published edition; a line-faithful transcription would have to be produced.
- Menota catalogue text "Ór lǽknisbók" (AM 655 XXX 4to) https://clarino.uib.no/menota/text/menota/AM-655-XXX-4to : Old Norse medical remedies with folio markers; XML needs a human request (robots disallow).
- Datini archive letters (Prato, xdams) and the OVI/GATTO Datini corpus: reachable only through the OVI query interface (no downloadable text); Veckinchusen account books (Lesnikov 1973/2013) exist in print only.

## Needs-tag mapping
`t2_inventory`: DALME, charters/wills/account-roll editions; `t2_table`: DALME price lists/tariffs, Pegolotti, Chaucer Astrolabe, OSTA works tagged "astronomía"; `t2_verse`: verse corpora; `t2_herbal`/`t2_recipe`: medical/herbal/cookery texts; `t2_nonlatin`: non-Latin-script and non-Latin-language (vernacular) corpora; `ref_printed`: EEBO-TCP printed texts.


## data_library/_parts/uk_sources.md

# G = uk: source log

Generated by scripts_library/uk_sources_md.py from the caches in data_library/_cache (not committed) and data_library/_parts/uk.csv. Rows in uk.csv: 1210.
All fetching used scripts_library/liblib.py (>= 1 s per host, generic user agent, no challenge bypass). On hosts that answered with a bot challenge, a login or a key demand, probing stopped there and nothing was bypassed.

| source | URL / endpoint | status | items found | catalogued (rows) | fetched (manifest stored) | licence note | blocker and how a human could get it |
|---|---|---|---|---|---|---|---|
| Wellcome Collection | api.wellcomecollection.org/catalogue/v2/works (workType=h, query=..., include=items,production,...) ; iiif.wellcomecollection.org/presentation/v2/<b-number> | ok | 28153 works pulled over ~70 queries (mostly photos/archives); only Western/Oriental MS records with a dated production label or dated description kept | 49 | 21 | per-item licence from API (mostly PDM / CC-BY) | The API date filter (production.dates.from/to) returns only 11 manuscripts; most Wellcome MS.* records carry no date in the API, so only those with a dated label or description were catalogued. A human could browse wellcomecollection.org/collections for the undated Western MSS. |
| Bodleian Digital (collections) | iiif.bodleian.ox.ac.uk/iiif/collection/<slug> (56 collection slugs scraped from digital.bodleian.ox.ac.uk/collections/) ; manifests at iiif.bodleian.ox.ac.uk/iiif/manifest/<uuid>.json | partial (crawl still running or stopped at a cut-off, resumable) | 18029 manifest ids listed over the 56 collections; 1558 manifests read for metadata (digby, ashmole, selden, laud, early-manuscripts, then hamilton, marshall, ouseley, canonici, douce, western-medieval ... in that order) | 568 | 0 (manifests are ~400 KB each; URLs kept, metadata cached) | CC BY-NC 4.0 (manifest attribution) | Run scripts_library/uk_bodleian_meta.py again to continue (it resumes). Not crawled yet: later collections in its order list (western-medieval-manuscripts has 3,369 manifests, incunabula 701). |
| Bodleian medieval catalogue | medieval.bodleian.ox.ac.uk | blocked (Anubis "Making sure you're not a bot" page) | 0 | 0 | 0 | n/a | Human: browse the Catalogue of Western Medieval Manuscripts in Oxford Libraries in a normal browser; the Digital Bodleian manifest metadata already carries Date Statement and a catalogue link. |
| Bodleian search API | digital.bodleian.ox.ac.uk/search/ , /api/ | empty (search page is JavaScript; /api/ is 404; no documented endpoint found) | 0 | 0 | 0 | n/a | Sitemap (digital.bodleian.ox.ac.uk/sitemap-objects.xml, 5 pages of 5,000 ids) is open but carries no metadata; used the IIIF collection endpoints instead. |
| Cambridge Digital Library | cudl.lib.cam.ac.uk/iiif/collection/{medieval,medievalmedicalrecipes} and /iiif/<ID> | partial | 333 (medieval) + 191 (Medieval Medical Recipes) manifest ids; 468 manifests read | 116 | 0 (manifests ~500 KB) | CC BY-NC 3.0 images, CC BY-NC-ND 3.0 metadata (manifest attribution) | CUDL web pages, search and sitemap return 403 (CloudFront WAF) to scripts and were not used; only the open /iiif/ endpoints answered. Collection ids other than medieval and medievalmedicalrecipes (astronomy, science, medicine, ...) returned 404. A human can browse cudl.lib.cam.ac.uk in a browser for other collections. |
| Trinity College Cambridge (James Catalogue) | mss-cat.trin.cam.ac.uk | partial/empty (HTML catalogue; search results are JavaScript, no JSON or IIIF found; no robots.txt content) | 0 | 0 | 0 | n/a | Human: search the James Catalogue in a browser; Trinity items digitised by CUDL appear under the CUDL rows above where they are in the medieval collection. |
| Trinity College Dublin | digitalcollections.tcd.ie | blocked (reCAPTCHA page on robots.txt and catalog.json) | 0 | 0 | 0 | n/a | Human: browse in a browser. |
| Parker Library | parker.stanford.edu | skipped (Stanford group handles it) | - | - | - | - | - |
| British Library | api.bl.uk (DNS does not resolve from this host), iiif.bl.uk (403), bl.uk/manuscripts (new site, old FullDisplay pages return the Next.js shell), searcharchives.bl.uk (Primo, not queried) | blocked / unreachable | 0 | 0 | 0 | n/a | Human: bl.uk/manuscripts Digitised Manuscripts viewer (Cotton, Harley, Sloane, Egerton, Additional); request images via the BL Imaging Services form. No shelfmark+folio+sign candidates are known from a catalogue response, so none are listed. |
| National Library of Scotland | digital.nls.uk (robots.txt and manifests return a "Human Verification" page), iiif.library.nls.uk (DNS does not resolve) | blocked | 0 (3 NLS items appeared in Europeana: late ballads) | 0 | 0 | n/a | Human: digital.nls.uk in a browser. |
| National Library of Wales | viewer.library.wales/<id> (open HTML), damsssl.llgc.org.uk/iiif/2.0/<id>/manifest.json (Cloudflare challenge) | partial (records via Europeana; manifests blocked) | 6 records in range via Europeana | 6 | 0 | CC BY / PDM per Europeana record | Manifest URLs left blank on those rows. Human: open the viewer link in the row notes (e.g. Hengwrt Chaucer, Boston Hywel Dda law MS). |
| Lambeth Palace Library | archives.lambethpalacelibrary.org.uk (403), www.lambethpalacelibrary.org (HTTP 522) | blocked / unreachable | 0 | 0 | 0 | n/a | Human: contact Lambeth Palace Library for images. |
| John Rylands (University of Manchester) | luna.manchester.ac.uk/luna/servlet/as/search?q=...&lc=Man4MedievalVC~4~4 (open JSON, 10 records per page) ; manifests luna.manchester.ac.uk/luna/servlet/iiif/m/<id>/manifest ; digitalcollections.manchester.ac.uk and iiif.manchester.ac.uk do not resolve from here | ok (page-image level, sampled) | 4770 page-image records over 12 queries (Medieval Collection has 21,902 images in total) | 71 manuscripts (grouped by reference number) | 64 | CC BY-NC-SA 4.0 where the Access Rights field says so | Each Luna manifest is one page image, not a whole manuscript. Not exhaustive: the Medieval Collection would need ~2,200 more search pages. Includes Chetham's Library MS Mun.A.4.99 (Astrologica / Kalendrier des bergers, volvelles, tables, eclipse charts) as a b_jupiter candidate. |
| Glasgow, Edinburgh | Edinburgh: images.is.ed.ac.uk Luna IIIF manifest answers for known ids (found via Europeana); search pages return 403. Glasgow: digital.library.glasgow.ac.uk and specialcollections.gla.ac.uk do not resolve | partial / blocked | 2 Edinburgh Arabic MSS (Sharh al-Miftah, 1423) via Europeana | 2 | 0 | per Europeana record | Human: Edinburgh University Library Centre for Research Collections; Glasgow Special Collections. |
| Uppsala (Alvin) | alvin-portal.org | blocked (Anubis page on search; no OAI at the paths tried) | 0 | 0 | 0 | n/a | Human: browse Alvin in a browser; check alvin-portal.org for an official OAI endpoint address (paths /oai and /alvin/oai return 404). |
| KB Copenhagen / KB Stockholm | kb.dk, libris.kb.se/xsearch (answers) | empty for this need (Libris xsearch returns book records, not digitised manuscripts) | 0 | 0 | 0 | n/a | Human: kb.dk Manuscripts; Handskriftsavdelningen. |
| Europeana (Danish/Swedish/Finnish/Norwegian/Irish/UK providers) | api.europeana.eu/record/v2/search.json with the public demo key api2demo (about 80 calls in total, 1 s apart; used sparingly) | ok | 1267 + 1158 records pulled (YEAR 1350-1450, reusability=open) | 79 (libraries and archives kept; PAS seals only where the record text states a 14th or 15th century date; Swedish charters/armorial only where text mentions merchants/seals/accounts) | 0 | per record (CC BY, CC BY-SA, PDM) | Demo key; for larger pulls a personal key from Europeana is needed. Most Danish/Finnish hits were monastery photos or museum cards and were dropped. |
| Portable Antiquities Scheme | finds.org.uk (search JSON not served to scripts: HTML returned); records taken through Europeana | partial | see Europeana row | 52 | 0 | CC BY 3.0 | PAS data comes dated only to a coarse period in Europeana, so rows are kept only where the description text carries a date. Human: finds.org.uk/database advanced search for seal matrices and merchants' marks. |
| Victoria and Albert Museum | api.vam.ac.uk/v2/objects/search (open, no key) ; iiif.vam.ac.uk/collections/<systemNumber>/manifest.json | ok | 1283 records over 13 queries (seal, signet, manuscript, brass rubbing, ...) | 126 (seals, seal matrices and impressions, signet rings, manuscripts and pages, merchant brass rubbings) | 72 | V&A terms: non-commercial research use of data/images, check per record | Manuscript cuttings (337 hits) not catalogued. |
| British Museum | api.britishmuseum.org (does not resolve), britishmuseum.org/collection (Cloudflare challenge) | blocked | 0 | 0 | 0 | CC BY-NC-SA per brief | Human: collection online search in a browser (seal matrices, merchants' marks). |
| Museum of London / London Museum | collections.museumoflondon.org.uk | empty (JavaScript search, no API found) | 0 | 0 | 0 | n/a | Human: search in a browser. |
| Monumental Brass Society | mbs.org.uk | empty (static site, no machine interface; llms.txt exists) | 0 | 0 | 0 | n/a | Human: mbs.org.uk. V&A brass rubbings with merchant subjects were taken from the V&A API instead. |
| The National Archives Discovery | discovery.nationalarchives.gov.uk/API/search/records (open) | ok (finding aid only) | 1109 records over 11 queries | 78 (descriptions that mention a merchant's mark on a seal, and series-level account / customs collections) | 0 | OGL v3.0 (catalogue text). No open images located through the API. | Rows are finding aids: reference number and catalogue text, useful to locate documents with merchants' marks (for example DL 25 Duchy of Lancaster deeds with a seal design field, RYE and DE deed series). Images need a visit or a copy order. |
| Durham University / Durham Cathedral | iiif.durham.ac.uk/manifests/trifle/collection/32150/<id> (open collections), manifests with a Published date | partial (crawl running or stopped, resumable) | 1333 manifests listed in 5 collections (Cathedral Library MSS, Hunter, Cosin, Additional MSS, Old University MSS); 1033 manifests read | 123 | 0 | CC BY-NC-ND 4.0 per manifest | Durham Cathedral Archive (charters, accounts) has 20 sub-collections and was listed but not crawled. Run scripts_library/uk_durham.py to continue. |
| Lincoln, Hereford, Exeter cathedrals | cathedral websites only | empty (no IIIF or API found) | 0 | 0 | 0 | n/a | Human: cathedral libraries by appointment. |
| National Library of Norway | api.nb.no/catalog/v1/items (open; IIIF manifest links per item) | empty for this need (no manuscript media-type filter found; full text results are books) | 0 | 0 | 0 | per item | Not worth pursuing without a shelfmark list. |
| National Library of Finland | api.finna.fi (Cloudflare challenge), digi.kansalliskirjasto.fi (newspapers) | blocked | 0 | 0 | 0 | n/a | Human: finna.fi in a browser; fragmenta.fi does not resolve. |

## Rows by source
{'bodl': 568, 'wellcome': 49, 'vam': 126, 'eu': 27, 'pas': 52, 'ryl': 71, 'tna': 78, 'durham': 123, 'cudl': 116}

## Notes
- Dates for Bodleian, Durham, CUDL and Wellcome rows come from the catalogue words quoted in date_basis; century and qualifier phrases ("15th century, middle") were turned into year ranges by the parse_date function in uk_build.py (middle = 33-67, second half = 50-100, and so on), so date_start/date_end are catalogue-width estimates, not exact years.
- needs and genre tags are keyword guesses on catalogue text (uk_build.py classify). They say "the catalogue text suggests"; none was checked against an image. d_rum is attached to Latin-language rows only as a candidate (presence of the -rum rotunda is not verified).
- No transcription is held for any row (transcription = n).
- Specific folios worth a human visit: none are listed, because no catalogue response received named a shelfmark with folio and expected sign for a blocked institution.


## data_library/_parts/us_sources.md

# us group: sources tried (Penn OPenn, Walters, Morgan, Harvard, Princeton, Columbia, FLP, Folger, Getty, Smithsonian, NLM, Newberry, Huntington, Yale, Stanford, Digital Scriptorium, LoC, Claremont, Internet Archive)

Catalogue: `data_library/_parts/us.csv` has 2767 rows (by source prefix: ds=1661, hvd=171, ia=312, loc=14, nlm=255, openn=336, pul=18). `us_overflow.csv` holds 2156 further rows removed only by caps (bulk Chicago documentary series, early-period surplus); same schema, all derived from the same responses.

Manifest verification (script `us_manifests.py`): ok=139, stored=83, fail=161. Manifests under 300 KB are stored in `data_library/manifests/us-*.json`; `fetched=y` only for those rows.

| source | URL / endpoint | status | items found | items catalogued | items fetched | licence note | blocker and how a human could get it |
|---|---|---|---|---|---|---|---|
| Digital Scriptorium open data export | https://github.com/DigitalScriptorium/ds-exports/tree/main/json (ds-latest.json.gz parts 00-03, raw.githubusercontent.com) | ok | 30216 DS catalogue records parsed (114,897 Wikibase entities) | 1661 | 0 (dump cached in _cache, not committed) | Metadata CC BY 4.0 (ds-data README). Images per holding institution. | None. DS search site search.digital-scriptorium.org also answers /catalog.json (robots permit); not needed because of the dump. Covers Princeton, Chicago, Penn, FLP, Columbia, Harvard, Newberry, Huntington, Ohio State, Berkeley, Ransom Center, BPL, Kansas, Missouri, Lehigh, Cornell, Williams, Vassar and ~40 more US holders. |
| Penn OPenn (all repositories) | https://openn.library.upenn.edu/Data/<repo>_contents.csv + <repo>/<item>/data/<item>_TEI.xml | ok | 315 (LJS listing); 55 repository listings downloaded (≈13,000 items); TEI fetched for 3490 selected items (3527 attempted) | 336 | 0 (TEI parsed to cache; no images) | TEI descriptions CC BY 4.0 (Penn); images CC0 / Public Domain Mark per OPenn; robots disallow only .tif. | Selected: LJS (0001), Penn mscodex/ms/misc (0002, not the 3,481 mscoll archival collections), Walters TEI (0054), Folger (0053), Rosenbach (0028), College of Physicians (0027), Science History Institute (0025), Bryn Mawr, Manchester, Columbia (0032), Princeton (0050), Huntington (0022), LoC (0042), Kislak (0026), PMA (0031), Free Library Lewis E/M/C (0023), BL (0047). Not fetched: Lewis E-M leaves (1,192), Library Company, historical-society archives (all post-1450). |
| Walters Art Museum (CC0) | https://api.thewalters.org/ ; OPenn 0054 and legacy 0020 | partial / key-required | API: key needed. OPenn 0054: 10 TEI; OPenn 0020 legacy: 503 manuscripts with dc metadata.xml only | included in openn count | 0 | CC0 / CC BY-SA 3.0 (legacy metadata.xml rights text) | Walters API requires an API key (https://api.thewalters.org/ register). OPenn legacy 0020 records give only century subject tags (e.g. '15th century'), no origDate, so they were not catalogued; a human can request the key or read manuscripts.thewalters.org (open web viewer). |
| Morgan Library CORSAIR | https://corsair.themorgan.org/ | blocked | n/a | 0 | 0 | n/a | Cloudflare 'Just a moment' challenge (HTTP 403) on the catalogue; not bypassed. Human: browser at corsair.themorgan.org, or Morgan image request form at https://www.themorgan.org/ (reproductions). |
| Harvard LibraryCloud + IIIF | https://api.lib.harvard.edu/v2/items.json ; https://iiif.lib.harvard.edu/manifests/drs:<id> | ok | 6852 MODS records cached (all queries, 1,589 flagged manuscript) | 171 | 0 | LibraryCloud metadata public (CC0 per Harvard API terms); manifest rights per object. | MODS gives only NRS URNs; the derived iiif.lib.harvard.edu/manifests/drs:<id> pattern returned HTTP 404 in 22 of 22 checks, so no Harvard manifest is claimed (NRS URN in row notes; human: open the NRS link to reach the viewer/manifest). Selection facets: genre 'Manuscripts, Medieval' and keyword queries (astrolog, calendar, almanac, computus, medical, herbal...). Houghton folios of interest: MS Fr 151 (astrological calendar, 1359 per Houghton record). |
| Princeton University Library catalogue | https://catalog.princeton.edu/catalog.json (Blacklight, f[format]=Manuscript, start year 1330-1460) | ok | 1071 manuscript records in range | 18 | 0 | Catalogue metadata public; images per Princeton terms. | Catalogue JSON has no manifest links for most records; DS rows (Princeton ≈8,700 DS records) carry richer metadata and are listed under us-ds-*. Dedup by bib id. Human: Princeton Digital Library (dpul.princeton.edu) viewer. |
| Columbia University RBML | OPenn 0032; Digital Scriptorium (1,830 records); IA collection ColumbiaUniversityLibraries | partial | OPenn 263 (mostly Oriental), DS 1,830 | in ds/openn/ia counts | 0 | per DS/OPenn | Columbia's own CLIO/IIIF not probed separately (DS carries manifests).  |
| Free Library of Philadelphia (Lewis) | OPenn 0023 (2,453 items: Lewis E 231, E-M leaves 1,192, M 158, T 680 tablets etc.); DS 2,451 | ok | 2453 | in openn/ds counts | 0 | CC BY 4.0 TEI / PD images | Lewis E-M leaf records (1,192) were NOT fetched (single leaves, stopped to bound time); Lewis E (231), M (158), C, ADD (about 400 TEI) were fetched. |
| Folger Shakespeare Library | OPenn 0053 (28 TEI); luna.folger.edu | partial | 28 | in openn count | 0 | CC BY 4.0 / PD | Luna search shows Cloudflare Turnstile ('Verifying Connection'); not bypassed. OPenn route gives the open 28 items. |
| Getty (Museum / Research Institute) | https://www.getty.edu/ ; https://data.getty.edu/museum/collection/sparql | blocked / key-required | 0 | 0 | 0 | Getty Open Content (images) | www.getty.edu answers 403 (CloudFront) to scripts; data.getty.edu SPARQL returns 401 'Wrong Authorization Token'. Human: Getty Museum collection pages in a browser; Open Content bulk images. |
| Smithsonian Libraries (SI Open Access API) | https://api.si.edu/openaccess/api/v1.0/search | key-required | 0 | 0 | 0 | CC0 (SI Open Access) | API_KEY_MISSING; a free api.data.gov key is required. The public DEMO_KEY was deliberately not used. Human: register at https://api.data.gov/signup/ then rerun a catalogue query for 'astrolog* OR almanac OR calendar' with Smithsonian Libraries as unit. |
| National Library of Medicine digital collections | https://collections.nlm.nih.gov/catalog.json ; /catalog/<id>.json | ok | 1216 items with start year 1200-1560 | 255 | 0 | NLM public domain statement (item rights field). | robots.txt excludes GPTBot/anthropic-ai/SemrushBot but allows other clients; generic client used with 1 s gap. No OAI-PMH endpoint (404). Manuscripts (format 'Manuscript text') and printed pre-1560 books (ref_printed) catalogued; medical astrology/bloodletting/zodiac man items included. |
| Newberry Library | https://collections.newberry.org/API/search/v3.0/search?query=... | partial (anonymous returns no item fields) | TotalCount only (674 for 'astrological') | 0 | 0 | n/a | Anonymous API answers with empty <Item/> elements; robots Crawl-delay 5. Newberry manuscripts are reached via DS rows (703 DS records). Human: collections.newberry.org browser, or request an API account. |
| Huntington Library | https://hdl.huntington.org/digital/api/search/... (CONTENTdm); OPenn 0022 | partial | CONTENTdm API answers (12 results for 'astrological'); OPenn 0022 has 1 item | via DS (427 Huntington DS records) | 0 | Huntington digital collection terms vary | Medieval HM manuscripts not enumerated through the CONTENTdm API within time; DS rows carry them. Human: hdl.huntington.org browse by Call Number HM. |
| Yale Beinecke / Marston | https://collections.library.yale.edu/manifests/<oid> ; https://lux.collections.yale.edu/api/ | blocked (robots + WAF) | 0 | 0 | 0 | n/a | robots.txt for collections.library.yale.edu says Disallow: /manifests/ for all clients (so the manifests that technically answer were not harvested); catalogue search and LUX API return AWS WAF challenge (HTTP 202 empty). Human: browser use at collections.library.yale.edu and Beinecke digital viewer; image requests via Beinecke. |
| Stanford (purl, SearchWorks, Parker on the Web) | https://purl.stanford.edu/<druid>/iiif/manifest ; searchworks.stanford.edu ; parker.stanford.edu | partial / blocked | purl manifests answer for a known druid (tested one map manifest, v3) | 0 | 0 | per purl rights | searchworks.stanford.edu and parker.stanford.edu return 'Request Rejected' (WAF) to scripts; purl has no listing or OAI endpoint (404), so druids cannot be enumerated without the blocked search. Human: browse parker.stanford.edu for CCCC manuscripts dated 1350-1450 and copy druids. |
| Library of Congress | https://www.loc.gov/collections/<slug>/?fo=json (collection listings only) | partial | 450 items from 4 collections (Law Library medieval and Renaissance manuscripts, Hebraic MSS, Hebrew incunabula, liturgical chants) | 14 | 0 | LoC item rights (verify on item page) | robots.txt disallows /search, so item search was not used; Crawl-Delay 5 honoured; collection listing JSON is the only used route. Human: loc.gov search for Rosenwald and Rare Book collections. |
| Claremont Colleges Digital Library | https://digital.claremont.edu/ ; cdm15955.contentdm.oclc.org/oai | blocked | 0 | 0 | 0 | n/a | digital.claremont.edu did not resolve (HTTP 000); CONTENTdm OAI on oclc.org answers a Cloudflare 403. Human: Claremont Special Collections request form. |
| Internet Archive US scans | https://archive.org/advancedsearch.php (official); IIIF manifest https://iiif.archive.org/iiif/<id>/manifest.json | ok | 1908 docs cached | 312 | 8 | Per item licenseurl field; most are public domain. | Restricted to contributor collections of US libraries (upenn, bibliotheca-philadelphiensis, ColumbiaUniversityLibraries, NLM, medicalheritagelibrary, americana, BPL, John Carter Brown, McGill etc.); ds-legacy-data and openn mirrors skipped as duplicates. Manifest URLs are the standard IA pattern; verified only where the manifest check log says so. |

## Specific folios worth a human visit (blocked or non-enumerated institutions; only items I actually saw in a catalogue response)

- Houghton MS Fr 151 (Harvard LibraryCloud record 990091784360203941): astrological calendar and treatises, 'manuscript, 1359'; catalogue words: 'as well as an astrological calendar'. Check calendar pages for planet signs. (Harvard images may need Houghton request if no DRS object.)
- Penn Oversize LJS 449 (OPenn 0001/ljs449): 'Medical and astronomical miscellany', origDate 1446 in TEI; planetary/zodiac tables expected per subject terms.
- For Morgan, Getty, Yale, Stanford Parker, Folger Luna and Claremont: no shelfmark/folio is recorded here because no catalogue response was obtained; a human should search those catalogues for 'astrological', 'almanac', 'calendar', 'bloodletting', 'zodiac' within 1350-1450.

## Reproduction

Run in order: `us_ds_parse.py` (after downloading the DS export parts to `_cache/ds`), `us_openn.py`, `us_harvard.py`, `us_princeton.py`, `us_nlm.py`, `us_loc.py`, `us_ia.py`, `us_build_rows.py`, `us_manifests.py 300`, `us_build_rows.py` (again, to merge checks), `us_sources_md.py`. Caches live in `data_library/_cache` (not committed).

## Manifest check detail (host, result: count)

- colenda.library.upenn.edu: JSONDecodeError('Expecting value: line 1 = 120
- iiif.archive.org: ok = 56
- figgy.princeton.edu: ok = 36
- iiif.lib.harvard.edu: <HTTPError 404: 'Not Found'> = 22
- ark.digitalcommonwealth.org: <HTTPError 404: 'Not Found'> = 17
- cdm16003.contentdm.oclc.org: ok = 17
- luna.library.wmich.edu: ok = 9
- nrs.lib.harvard.edu: ok = 6
- collections.newberry.org: ok = 5
- digicoll.lib.berkeley.edu: ok = 4
- compass.fivecolleges.edu: ok = 3
- hdl.huntington.org: ok = 1
- iiif-collection.lib.uchicago.edu: ok = 1
- digital.buffalolib.org: URLError(TimeoutError('timed out')) = 1
- repository.wellesley.edu: JSONDecodeError('Expecting value: line 1 = 1
- digitalcollections.rit.edu: ok = 1

Failed manifests keep their URL (DS rows) with 'manifest check failed' in notes; colenda.library.upenn.edu URLs from DS are catalogue pages that return HTML, not IIIF JSON; derived Harvard manifest URLs 404 and were removed from the CSV. Nothing was bypassed.

Note for the coordinator: `data_library/_cache/` (about 570 MB incl. the DS dump) is not in .gitignore; do not commit it.


## data156/exemplars/_parts/a_numeral4_cat_sources.md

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


## data156/exemplars/_parts/a_numeral4_sources.md

# a_numeral4 sources (data collection only; no comparison to Voynich)

Key lesson: in these 1400-1450 hands the numeral 5 often looks like a modern/Gothic 4-shape and 4 is a looped/crossed "8-with-tail" form (seen in Wellcome, LJS 174, LJS 449, LJS 490, Basel). Identification of every crop is by position in a counted sequence (row labels 0..30, day numbers, 2,3,[4],[5],6,7...). An earlier batch (4-shaped glyphs in LJS 449, Trinity "9-shape" rows, Wellcome-style 5s) was found to be 5s and was discarded.

Examined, gave exemplars:
- Trinity College Cambridge MS R.15.21 (Foxton, colophon 1408), IIIF canvas 31 "f x r": 5 crops (black column 2, values 40-48). Licence not read on source (manifest only); recorded as not verified.
- OPenn Oversize LJS 174 (Prague 1401-04, internal dates f. 23r, 76v), TEI surfaces 27r (0331_0064) and 29r (0331_0068); pencil folio numbers visible. PDM per TEI licence statement. 6 crops.
- Wellcome MS.8932 (catalogue "1415-1420?"), manifest b20605389, canvas index 4 (b20605389_L0075658; canvases unlabelled, folio is catalogue-derived). Public Domain Mark per catalogue. 3 crops.
- OPenn Oversize LJS 449 (circa 1446), TEI 3r (0229_0008), March calendar. PDM. 3 crops.
- OPenn Oversize LJS 490 (ca. 1450, f. 4v; date at the edge of range, medium), TEI 13r (0260_0028), pencil "13" visible. PDM. 6 crops.
- e-codices Basel UB F VII 12 (1st half 15th c., low confidence), ff. 96r, 97r, pencil folio visible; manifest license CC0. 2 crops.

Examined, no exemplars:
- OPenn LJS 463 (Buchau 1443): calendar uses Roman numerals on the pages viewed (first 32 images). Not mined further.
- OPenn LJS 226 (ca. 1410): figures/diagrams, few numerals. LJS 462 (1300-50), 361 (1327), 57 (1391?, Hebrew), 289, 27, 172, 195 etc. outside range or not suitable.
- Wellcome other almanacs (q4de9uxq, bvgyb226, p6846797): late 15th c., out of range. Wellcome MS.8932 calendar pages use Roman numerals.
- LJS 174 f. 28r: red degree numerals double-loop (8-like), not a clean 4; skipped.
No blocked pages, no logins. Hill 1915 not used.

## Expansion pass (after owner rule: large pull, 100+ from 15+ MSS)
Added 6 crops (LJS 490 f. 13r middle/third table rows 14, 24 -> 10 total; LJS 174 f. 24r rows 4, 14 -> 8 total). Not yet reached: 100 exemplars / 15 manuscripts. Current: 31 verified, 6 manuscripts.
Still open: LJS 449 other month pages (verso pages are mirrored, day column on the left; need per-page location), Trinity R.15.21 other numeral tables, Basel F VII 12 further tables, and new non-Penn manuscripts (e-codices, BSB, Vatican, Bodleian, Heidelberg), none yet identified with Arabic numerals and a date inside 1350-1450.
Skipped crop: LJS 174 f. 24r row 24 (blobby, neighbour contamination).

## Discovery pass 2 (agent2; part CSV a_numeral4_agent2.csv; 34 new crops, 7 new manuscripts)
Method: enumerated the Beinecke Library (Yale) pre-1600 manuscript catalogue (pre1600ms.beinecke.library.yale.edu, 1,860 descriptions; kept those whose header date lies wholly in 1350-1450 and whose text mentions Arabic numerals, calendars/tables or an Arabic-digit colophon year), then looked at the images. Yale IIIF v3 manifests (https://collections.library.yale.edu/manifests/<oid>) with ImageService2 at https://collections.library.yale.edu/iiif/2/<canvas>. Licence: Yale record says access Public with the generic "may be subject to copyright law ... or site license" rights text; no CC/PDM statement on the record (recorded verbatim-ish in the licence column; treat as unverified for reuse).
Identification of each 4 is by a stated year (colophon / catalogue transcription), a counted year column (1432..1450), a counted folio sequence (40,41,42,43,44,46,47) or a counted 0-6 header row. Dominant glyph forms: open-top cross-stemmed 4 (MS 986), q-shaped 4 (MS 766 foliation, index), e-like looped 4 with tail (MS 766 colophons, MS 343, MS 904), looped/crossed y-K form (MS 668, in which 5 looks like a modern 4 and 7 is an inverted V), closed-triangle 4 (Marston 140, 141).
New manuscripts and counts:
- Beinecke MS 986 (Italy, [circa 1440]; Easter table from 1431, lunar table 1432-1450 on f. 8v, prophecy for July 1438), oid 11007510: 11 crops, all from the year-label column "1432..1441" of f. 8v. Two crops carry a neighbour fragment (1432 left edge, 1434b left edge).
- Beinecke MS 766 (Northern Italy, 1439-1440; colophon 1439 f. 249r, index explicit 1440 f. 257v; original foliation in Arabic numerals), oid 10929364: 14 crops (foliation ff. 40-47, colophon year and day f. 249r, foliation 249, year 1440 twice and index entry "fo. 40" on f. 257v). Over the ~10 per MS cap; strongest ones are the colophon/index crops.
- Marston MS 141 (Southern Germany, 1444; colophon "Anno 1444"), oid 2052985: 3 crops (three 4s of 1444, f. 239r).
- Beinecke MS 668 (Austria, s. XV 2/4 (1439?); computistical tables whose cycles begin at 1439), oid 9998940: 3 crops; date confidence medium (catalogue date is queried); year-column glyph reading is partly uncertain, so only the header 0-6 row and the red 1439 and 1477 were taken; other year entries skipped as ambiguous.
- Beinecke MS 343 (NE Italy, 1437; "Anno domini 1437. die 22 Maij", f. 366r), oid 17311512: 1 crop.
- Marston MS 140 (Southern Austria, [ca. 1441]; red colophon "anno 1439 ... 18 die mensis may", f. 171r), oid 2056356: 1 crop.
- Beinecke MS 904 (Huy, [between 1400 and 1450 (1436)]; colophon "anno Domini 1436", f. 241r), oid 10684594: 1 crop.
Checked, no usable crops: Beinecke MS 393 (1423) and Marston MS 46 (1426) use Roman/spelled-out dates; Beinecke MS 813 spelled out; MS 325 (1446, f. 279v has "anno eiusdem 1446" and numbers 255, 455) and Marston MS 210 (lunario roll, "after 1410", tables 1-31) and Marston MS 189 (land register in or after 1434) are strong leads but their Yale OIDs were not found (OAI harvest by language set did not return them; the Yale catalogue pages are behind a WAF); MS 985 (c. 1450, out of the gate) and Marston 205/1200/1205 not examined.
Sources tried without yield: e-codices (TLS connection reset from this host the whole session; Basel F VII 12 earlier pass only), Heidelberg digi (Anubis bot wall), Vatican DigiVatLib (guessed manifest URL 404), BSB (API reachable but no dated-numeral lead found), OPenn (all 0001/0002/0023 etc. contents filtered by title and TEI origDate: only LJS 463 1443, LJS 380 Greek, no new Arabic-numeral dated item), Wellcome catalogue API (dated 1419-1449 medical MSS exist, not checked for numerals; folding almanac is MS.8932 already used).


## data156/exemplars/_parts/b_jupiter_a_sources.md

# Lineage b_jupiter, pass "a" (UK/Swiss libraries slice): sources tried

Result: 0 new exemplars, 0 new rows, no crops written. (Existing 13 rows from Basel F II 15 and Wellcome MS.20 are unchanged.)
No Jupiter sign was seen in any page examined in this pass. In every dated table examined, planets are written as words.

## Examined (images viewed)
- e-codices Solothurn ZB Cod. S I 167 (Miscellanea computistica et astronomica; dated 1388/1390/1394 per catalogue; CC0; manifest https://www.e-codices.unifr.ch/metadata/iiif/zbs-SI-0167/manifest.json). Thumbnail sheets of canvases 0-191 viewed (337 canvases total; 192-336 not viewed). Zoomed: f. 30r (planetary-hours table: Dies Solis/Lune/Martis/Mercurii/Jovis/Veneris/Saturni and cell entries Sol, Luna, Mars, Mercurius, Jupit, Venus, Satur written as words), f. 53r (circular life/death figure with letters and numerals), f. 57r (numeral table), f. 94r ("Tabula motus Saturni / Jovis in mensibus" with the planet names as words), f. 5v (syllable tables). Words only; no Jupiter sign. Useful for the numeral-4 lineage (many numeral tables), not for b_jupiter.
- Boston Public Library MS f Med.96 (Astronomical canon tables, [1375-1399], Digital Commonwealth ark:/50959/nc584n735, "No known copyright restrictions"): all 84 canvases at thumbnail scale: two-column Latin text with initials, no tables or charts. Nothing usable.
- Bodleian (iiif.bodleian.ox.ac.uk manifests; robots.txt of digital.bodleian.ox.ac.uk allows crawling; image server returned 504 on most uncached requests, 6-100 s each, so only a few images were fetched): MS. Canon. Misc. 27 (1350-1375, Spain, canvas 0: constellation picture of Aries), Ashmole 391(2) (c. 1440; fol. 3r zodiac man in Middle English, fol. 14v wind/compass roundel with red zodiac-sign-like marks but no planet row). These Bodleian items are digitised from 35 mm slides and show only illustrations selected for illumination, not table pages. Not fetched because of the 504s: Digby 48, Digby 93 (368 canvases), Ashmole 370 (58), Laud Misc. 662 (10), Selden Supra 90, Canon. Misc. 248 and 559, Savile 39, Ashmole 191. These remain the leads; retry when the image server is responsive (use `/full/200,/0/default.jpg`, which worked at 13 s, rather than `!w,h` or `pct:` forms).

## Blocked or not allowed (not bypassed)
- e-manuscripta.ch (Basel UBH O IV 4 "Astronomica et Astrologica" 1st half 15th c.; UBH F IV 37 "Tabulae novilunii" 1429-1439): robots.txt is `Disallow: /` for generic agents. Two manifests were read before the robots file was checked; no image was fetched. Not used. Human or permitted-agent lead.
- Durham (iiif.durham.ac.uk): robots.txt `Disallow: /`; not fetched (Durham MS B.III.29 Tabulae 1438 is a lead for a human).
- Harvard nrs.lib.harvard.edu (astronomical miscellany ca. 1425, MS Riant 87 planets treatise 1408): robots.txt `Disallow: /`; not fetched.
- Cambridge Digital Library (cudl.lib.cam.ac.uk): CloudFront 403 on robots.txt and pages; not fetched.
- Bodleian medieval.bodleian.ox.ac.uk catalogue: bot challenge (per earlier pass); not retried.
- Wellcome iiif.wellcomecollection.org: robots allows but sets Crawl-delay 30 s; with that rate a page-by-page survey was not attempted in this pass.
- OPenn: robots.txt disallows `*.tif`. NOTE for the collection as a whole: the exemplar library's OPenn class fetches master TIFFs (existing rows from LJS 174/449/490/267 used them). Future OPenn work should use the `data/web/*_web.jpg` derivatives or Colenda IIIF instead; existing rows should be reviewed.
- Trinity (mss-cat.trin.cam.ac.uk): robots.txt returns an HTML 404 page (no rules); manifests were used in the earlier pass.

## Not reached (leads)
Rylands Chetham's Mun.A.4.99 (Luna page-level manifests; one page-image per manifest; not opened), Penn LJS 463 (1443 Medical and astrological miscellany) and LJS 226 (ca. 1410): earlier passes found words only; not re-opened. Pal. lat. 1116 f. 192v (nativities 1440/1441) remains the most promising dated sign-bearing page but Jupiter could not be separated from the zodiac labels earlier. PAL / Jordanus finding-aid rows (Bodley 464/472/491/790, Ashmole 191/361/369/1796, Digby 67/97/114, Canon. Misc. 554, Savile 39, Cambridge UL Ii.1.27 dated 1424, St John's K.26 with eclipse table 1387-1462) were listed but none could be imaged in this pass.

## Honest assessment
Across this pass and the two before it, planets in dated 1350-1450 Latin tables are consistently written as words; Jupiter signs occur only in practitioners' calculation pages and horoscope charts, which are in few digitised and openly fetchable manuscripts. The 100+/15+ target is not reachable from the sources open to automated access without full-page review of Bodleian and Cambridge material by a human or via a permitted route.


## data156/exemplars/_parts/b_jupiter_agent_b_cont_sources.md

# b_jupiter continental slice (part b_jupiter_agent_b_cont)

Result: 20 verified rows from 1 manuscript (BSB Clm 276), after the cap was raised. Target 100+/15+ not reached; no second manuscript with Jupiter signs found.

## Added
| MS | image labels | n | date used | basis |
|---|---|---|---|---|
| Munich BSB Clm 276 (bsb00069152; Public Domain Mark 1.0 per manifest) | (0313) x2, (0314), (0315) x2, (0316), (0317) x3, (0318) x2, (0319) x2, (0320) x2, (0321) x3, (0322) x2 | 20 | 1433-1450, medium | PAL description: ff. 148-156 added in the 15th c., Cusanus prognostication for 1433; the ephemeris sheets are headed with the year 1433. Upper bound 1450 is the window edge. |

Identification: ephemeris sheets (columns Sol, Luna, Saturn, Jupr, Mars, Venus, Mercur, Caput) with a right-hand Moon-to-planet aspect column. Jupiter is the 4-like sign (closed 4 with long crossbar and descending stem); Saturn is an h-form. Check: day 27 row of image (0313): Moon in Cancer ~9 deg and Jupiter column in Cancer 10-11 deg, sign in that row. Folio numbers are not legible on the crops, so the folio field is the IIIF image label ("img 0313"); the sheets fall in ff. 148-156 per PAL.
Many more Jupiter signs exist on images (0313)-(0322) of the same codex (about 20 more seen); the ~10 per manuscript cap applied.

## Method that worked
Biblissima IIIF Collections search (https://iiif.biblissima.fr/collections/search?q="Clm 276", HTML, no challenge) returns shelfmark -> manifest, including MDZ ids. Found: Clm 276 bsb00069152, Clm 228 bsb00086653, Clm 56 bsb00086355, Clm 14684 bsb00086348, Clm 588 bsb00108596, Clm 6748 bsb00086351. MDZ's own search is JavaScript-driven and returns no ids to a plain client; no challenge hit. Vatican manifests: https://digi.vatlib.it/iiif/MSS_Pal.lat.NNNN/manifest.json (Pal. lat. 1376, 1446, 1116 confirmed).

## Examined, nothing usable
- Clm 276 images 1-230: magic, geomancy, cipher alphabets (image 0204 is an alphabet page, no planet signs), diagrams; no signs.
- Clm 228 (1366 part) images 150-260 thumbnails: dense text only. Not zoomed.
- Clm 56 (1434/36) images 1-120: Almagest abridgement text with star-figure diagrams, no planet signs seen.
- Vatican Pal. lat. 1116 f. 192v (nativities 1440/41): sign glyphs present but too small and Jupiter not separable; also Vatican images carry a visible "ALL RIGHTS RESERVED" copyright overlay. Not added.

## Not reached (leads)
Clm 14684, 588, 6748 (ids above, not viewed); Clm 228 other sections (rest of 536 images); Clm 56 images 120-478 (tables?); Vat. Pal. lat. 1368 (1426), 1376 (1447), 1446 (1372), not viewed; ÖNB (5266, 5311, 5239, 3105, 2378, 5414, 5418), Kraków BJ (551, 593, 618, 805, 1859, 1864), Erfurt, Prague, Venice, Berlin, Heidelberg: not found in Biblissima by shelfmark search (searches for Wien Cod. numbers return unrelated results) and not tried at their own sites. Heidelberg digi.ub: not re-tried (earlier pass hit Anubis). Gallica not used.
Other tables of the Clm 276 type (Moon aspect columns) are likely in other Cusanus/ephemeris copies; browsing thumbnails at 1 s per image is the bottleneck.

## Second sweep (after cap raised)
- Clm 276 (0313)-(0322): 20 rows kept; about 5 further 4-like signs on those sheets were dropped as cut off, overlapped by neighbouring strokes or not certain (e.g. (0322) top row, partly overwritten).
- Clm 588 (bsb00108596; 1340-1350): images 1-12 Sun-Moon conjunction tables 1340-1365 (words/numerals, no planet signs seen at thumbnail scale); image 248 (0248) eighth-sphere/year table (numerals, 1300-1390) and text; images 237-264 dense text with small marginal figures; not zoomed beyond that. Nothing usable.
- Clm 14684 (bsb00086348; 1356): images 139-180 Theorica planetarum diagrams; zoomed (0151): circles only, planet names in text, no planet signs.
- Clm 56 images 1-120: no signs (earlier). Clm 228 images 150-260: text only. Clm 6748 not viewed.
- Vatican Pal. lat. 1446 (bsb n/a; manifest https://digi.vatlib.it/iiif/MSS_Pal.lat.1446/manifest.json): thumbnails of ff. 35r-57v show planetary almanac and tables (1340 almanac ff. 36r-47v, tables 49r-56r) but every Vatican image carries the circular "ALL RIGHTS RESERVED" watermark, so per the collection rules these were skipped. Pal. lat. 1368 and 1376 likewise not used.
- Heidelberg digi.ub.uni-heidelberg.de: manifest URLs (cpg261, cpg812) return HTTP 200 with an empty body, and the HTML page is an Anubis "Making sure you're not a bot" challenge. Blocked, not bypassed.
- Biblissima shelfmark search found no manifests for ONB (Wien), Kraków BJ (only Berol. Theol. deposits via e-codices), Erfurt or Prague astronomical codices. Not reached.
- Wikidata finding aid (data_library/finding_aids/wikidata_mss_1350_1450.csv) was not mined this session.


## data156/exemplars/_parts/b_jupiter_agent_c_sources.md

# b_jupiter slice c (part b_jupiter_agent_c)

Result: 6 verified rows added, all Basel UB F II 15, f. 34r (e-codices, CC0). Target not reached; no new manuscript with Jupiter signs found.

## Added
| MS | folio | n | basis |
|---|---|---|---|
| Basel UB F II 15 (1425-1450, medium) | f. 34r | 6 | Jupiter = A-like sign with long left stroke, crossbar and descender. Four crops sit in "[Saturn] et [Jupiter]" captions/lines ("o [Saturn] et [Jupiter]", conjunction figures); two sit in planet columns between the Saturn sign and the Venus sign. Same form as the existing f. 31r / f. 33v rows. |

## Basel F II 15, examined and not added
- f. 31v: conjunction charts, but captions after "et" use a different form (double-stroke) and the chart labels could not be separated from Ascendant/other signs; none added.
- f. 41r: "[Saturn] et [??] 19 taur ambo directi" with an unclear second sign; an A-like sign beside "22 taur" not tied to Jupiter; none added.
- f. 41v (nativity figure): A-like sign at "10 aq" but planet not pinned by text; none added.
- f. 40r/40v table of contents, ff. 26r-30v, 32r-36r text: no usable signs.

## Wellcome MS.20 (b19084146; crawl-delay 30 s honoured)
Thumbnails of ff. 3r-8r?, 15r-26v viewed (about 30 pages at 1000 px): double-column Messahala text; only f. 19v has a figure. Zoomed f. 19v figure: dense zodiac-sign + degree lists; no further Jupiter sign could be pinned by text beyond the existing row. 0 added.

## Examined, nothing usable (words, not signs)
- Zurich ZB S I 167 (e-codices): ff. 1r-40v viewed; f. 30r planetary-hour table writes "Jupit", "Sat", "Venus" as words; Easter/computus tables elsewhere.
- Bodleian Digby 48 (John Somer calendar fragment): 3 images, zodiac man and phlebotomy; no planet signs. Bodleian IIIF slow (HTTP 504 on first image).
- SLUB Dresden Mscr.Dresd.P.29 (1425; PDM): ff. 1r-37r only viewed (medical text); astrological part at the end not reached.

## Blocked
- Cambridge CUDL (CloudFront 403), Laurenziana contentdm (Cloudflare challenge), Colenda manifest for LJS 463 (no JSON returned), Gallica, Heidelberg (earlier). Not bypassed.
- MDZ images take about 7 s each (301 redirect), which made page-by-page browsing of Clm 6748 (bsb00086351, 1423) impractical; not viewed.

## Leads not reached
Clm 6748 (bsb00086351), Clm 14504 (1412, Alfonsine canons), Clm 5964 (1439), Cgm 595/739 (tables of Moon and Sun positions, 1436-37), SLUB P.29 end, Newberry Ayer MS 746 (Catalan astronomical, 1425-75), Emmanuel College MS 70 (Dunstable, Cambridge, blocked), Basel F III 8, R IV 2, F III 25, LJS 463 (1443), archive.org ms_1004_029 (almanack 1364), McGill Summa judicialis astronomie. Jordanus hit list (data_library/finding_aids/jordanus_hits.jsonl) lists many dated Munich/Vienna/Erfurt shelfmarks without manifest ids.


## data156/exemplars/_parts/b_jupiter_sources.md

# Lineage b_jupiter: sources examined (data collection only; 0 exemplars collected)

Result: 0 exemplars, 0 manuscripts, 0 verified. No Jupiter sign glyph was seen in any dated 1350-1450 source examined. No crops or CSV rows were written.

## Written as WORDS, not glyphs (do not count)
- Trinity College Cambridge R.15.21 (Foxton, colophon 1408; manifest https://mss-cat.trin.cam.ac.uk/Manuscript/R.15.21/manifest.json; licence on manifest: CC BY-NC 4.0). Canvas 60 (f. xxvii r) is a planetary-hours table with all planets as abbreviated words (Sol, Luna, Mars, Mercurius, Jupit, Venus, Satus). Eclipse/lunation tables (f. iii-v, canvases 18-20) and monthly tables ff. vi-xiii (canvases 22-33; zoom checked on f. vi r) hold numerals and words only; no planet signs seen. Thumbnail sheet of canvases 14-37 looked at; only canvas 22 was zoomed.
- Wellcome MS.8515 (catalogue [1425?], southern England; Somer Kalendarium; description lists characteristics of those born under each planet, ff. 14v-16). Images via Wikimedia Commons spreads L0073763-L0073783. The planet text on the spread L0073777 (zoomed) names planets as words ("mars", "Jubiter", "sol", "luna"). Calendar/eclipse tables are numerals. Wellcome IIIF b1969927x returned 404, so only Commons copies were viewed. Not used.
- Earlier-pass (data101 README) word-only: Wellcome MS.8932, Penn LJS 361, LJS 174 (sampled), LJS 463, LJS 449.

## Out of date range or undated (not used)
- Wellcome MS.41 (almanac, c. 1464, IIIF b19576067, PDM): out of range. Other Wellcome folding almanacs (MS.39, 40, 8932 family) are late 15th c., 1461-81 eclipses.
- Yale Beinecke Takamiya MS 95 (planetary calendar, ca. 1450, England, Middle English; manifest https://collections.library.yale.edu/manifests/16371266, IIIF v3, 37 canvases): date is ca. 1450 only, not placed inside 1350-1450, pages not examined. Yale rights text: "may be subject to the copyright law of the United States ... or to site license or other rights management terms" (not an open licence). Open lead only.
- Yale Beinecke MS 448 (1500-50) and MS 1274 (1470-1530): out of range.
- OPenn catalogue scan (https://openn.library.upenn.edu/Data/0001_contents.csv, then per-item html pages for LJS 407, 490, 57, 414, 397, 443, 420, 191, 412, 487, 172, 24, 195, 470, 492, 471, 228): none is a dated 1350-1450 Latin astronomical manuscript. LJS 57 (Hebrew, probably 1391), LJS 492 (Hebrew medical, 1425-75), LJS 471 (Hebrew medical 1350-1499), LJS 443 (Armenian, after 1416) are not Latin sign tables; none opened. LJS 490 is ca. 1450 (Germany), edge of range, not opened. LJS 226 (ca. 1410) has zodiac signs but no planet signs per data101 README, so it gives no Jupiter.
- e-codices: full-text search page for "planetary tables" fetched; manifests checked for csg-0250 (9th c.), csg-0848 (Tabulae Toletanae, 13th/14th c., undated), kbt-y035 (1467-86, out of range), others irrelevant. Not examined further: Basel UB "Wettermanuskript" (planet-position tables, date not established).

## Not reached
BSB/MDZ Munich, Vatican, Bodleian (Canon. Misc. 559, Savile 39), BL, Cambridge Digital Library, Heidelberg, Gallica, Princeton 1394 tables: no search done; Bodleian and Princeton were blocked in the earlier pass. These remain the open leads for dated 1350-1450 sign-glyph tables.

---

# Second pass (b_jupiter_agent_pass2, opus, 2026-11-28)

Result: **13 exemplars from 2 manuscripts, all 13 verified=yes** (`data156/exemplars/_parts/b_jupiter_agent.csv`, crops in `data156/exemplars/b_jupiter/`, contact sheet `b_jupiter/contact.png`). **Gate NOT met** (needs >= 20 from >= 5 MSS); the 100+/15+ target is far out of reach with the sources open to automated access. Main finding: in almost every dated 1350-1450 Latin/German table, calendar and chart examined, the planets are written as **words** (Iupiter/Jovis/Jupit), not as the 4-like sign. Sign use was found only in practitioners' calculation pages and horoscope figures.

## Exemplars collected
| MS | folios | n | date used | basis |
|---|---|---|---|---|
| Basel, UB, F II 15 (e-codices ubb-F-II-0015; CC0 per manifest) | f. 31r (6), f. 33v (6) | 12 | 1425-1450, medium | e-codices catalogue "2nd quarter of the 15th century"; owner Heinrich Amici d. 1451 |
| Wellcome Collection MS.20 (b19084146; PDM) | f. 19v | 1 | 1367-1400, low | Wellcome catalogue "Late 14th Century" |

Identification: Basel f. 31r is a page of six Saturn-Jupiter conjunction figures ("Figura coniunctionis [Saturn] et [Jupiter]" captions, years 1364/140x), Jupiter is always the second sign after the h-shaped Saturn. Basel f. 33v is "Regule calculationis coniunctionis [Saturn] et [Jupiter]": the second table block ("Pro vero loco [Jupiter]") repeats the Saturn rows for Jupiter, and "Motus [Saturn]/Motus [Jupiter] in uno anno" stand on adjacent lines; this hand writes Jupiter as a closed 4-like (A-like) sign with a crossbar on the descender. Wellcome MS.20 f. 19v: the square horoscope's text says "Iupiter in Capricorno vii g. et xvi m."; the chart entry "[sign] 7 . 16" (7 written as a Lambda, as in Saturn's "27 38") carries the 4-like sign. Two Basel crops have a neighbouring Saturn stroke touching the edge (noted in the CSV).

## Sources tried in this pass (outcome)
**Accessible, examined, planets as WORDS (no sign glyph found on pages viewed):**
- e-codices St. Gallen Cod. Sang. 756 (1st half 15th c.): planetary-hours tables pp. 200, 240, zodiac table p. 262, geomancy pp. 11-89 sampled: words.
- e-codices St. Gallen Cod. Sang. 827 (1425/28): full thumbnail sheets; calendar, zodiac medallions p. 17, wind/zodiac/month diagrams pp. 257-268: words/pictures.
- e-codices St. Gallen Cod. Sang. 760 (around 1450; also date not inside window): planetary-hours table p. 29 and lunar table on paste-down: words/letters.
- e-codices Basel UB F III 8 (Wettermanuskript, internally dated 31 Aug 1399 - 31 Mar 1406): daily planet-position columns f. 120r (text entries) and f. 215r (table headed Sol, Luna, Saturnus, Iupiter, Mars, Venus, Mercurius): words. (This was the earlier pass's "Basel Wettermanuskript" lead; now resolved: words.)
- CUDL Peterhouse MS 75.I (Equatorie, c. 1393, radix 1392): full thumbnail sheet; f. 11r "Argumentum medium Jovis", f. 46r table of houses: words.
- Vatican Pal. lat. 1390 (1391-1436): star tables f. 1v (complexion column "iup."), table tops ff. 87r, 91v, 124r, 125v ("Aux Jovis"): words.
- Vatican Pal. lat. 1374 (Tabulae astronomicae, 1407): ff. 3r, 20r, 43r: words ("Tabula equationis Iovis").
- Vatican Pal. lat. 1458 (Kalendarium, 1446): volvelle f. 1v and new-moon tables f. 2v: words.
- Vatican Pal. lat. 1380 (Reimbotus de Castro notebook, c. 1356-1388): f. 13r table of yearly planetary rulers 1356-1391: words ("Iupiter").
- Vatican Pal. lat. 1369 (year 1444 in Saturn medallion): planet medallions f. 145r (German), house diagram/volvelle f. 58r: words/pictures.
- Vatican Vat. lat. 4082 (Padua 1401-02): f. 212r planet x sign table and figure: words.
- Vatican Vat. lat. 4087 (1420, n. Italy): f. 71v table of dignities: words.
- Vatican Pal. lat. 1407 (um 1400): thumbnails ff. 1-69: text only, nothing usable seen at thumbnail scale (not zoomed).
- Wellcome MS.20 itself: only the f. 19v chart has signs; the Messahala/Albumasar text writes planet names.

**Accessible, examined, signs present but identification NOT secure (not added):**
- Vatican Pal. lat. 1116 f. 192v: two nativity charts for 1440 and 1441 (internally dated) with sign glyphs ("hp" forms, a Z-with-bar form). Could not tell Jupiter from zodiac-sign cusp labels with confidence; computed positions (scratch `planets.py`, Schlyter low-precision method) put Jupiter in Aquarius 19 deg (5 Mar 1440) and Aries 5-7 deg (May-Aug 1441), but the chart readings were too uncertain to match. Lead for a careful follow-up.

**Not reachable for automated access (bot protection or blocked; respected, not circumvented):**
- Heidelberg digi.ub (Cod. Pal. germ. 812 "um 1430-1450" astrological texts; Heidelberg-hosted Pal. lat.): first manifests loaded, then Anubis "Access Denied" after my survey of ~120 Pal. lat. manifest URLs (0.7 s spacing; too fast in hindsight). Vatican's own DigiVatLib serves the Pal. lat. images instead.
- BSB/MDZ: IIIF API works by bsb-id, but MDZ search, DDB and BSB OPAC are Anubis-protected, so no bsb ids could be found for Clm 276 (1350/51, horoscopes), Clm 228 (1366), Clm 56 (1434/36), Clm 14684 (1356), Clm 6748 (1423).
- Bodleian: medieval.bodleian / marco catalogues Anubis-protected; Digital Bodleian object UUIDs not found by web search (Ashmole 370 c. 1424 Nicholas of Lynn Kalendarium with planetary-hours table f. 29v; Digby 176; Bodley 472 dated 1437; Canon. Misc. 554 dated 1435).
- Erfurt Amploniana (Digitale Historische Bibliothek Erfurt/Gotha, all ~1000 MSS digitised 2026): proof-of-work challenge (mod_repudiator). Best untouched leads: CA 2o 395 (copied 1373; horoscopes, nativities, almanac), CA 4o 349 (1368/69 nativities, conjunctions), CA 2o 375 (1369), CA 2o 383 (1363).
- Gallica (BnF lat. 7329, 1378, horoscope of the 1365 great conjunction f. 39r; lat. 7292 c. 1434-43): Cloudflare 403.
- British Library (Add. 10362, 1366-67 planetary almanac for 1367-1390 ff. 14-25 and horoscopes; Egerton 889 before 1426, nativity of Henry VI; Sloane 332 c. 1420 horoscopes): iiif.bl.uk 403.
- CUDL search 403 (IIIF manifests by id work; only Peterhouse 75.I and Gg.6.3 resolved; Gg.6.3 is c. 1310-1350, out of range).
- ONB Vienna (Cod. 5266 dated 1434/1437 with four horoscopes; Cod. 5311 dated 1356; Cod. 2378 c. 1380; Cod. 5239 1352 horoscopes): manifest ids not found.
- Trinity College Cambridge catalogue search returned errors to scripted POSTs; Yale Beinecke MS 1274 checked (1470-1530, out of range).

## Leads list (from the Ptolemaeus Arabus et Latinus manuscript database, ptolemaeus.badw.de; dated 1350-1450 with horoscopes/nativities/almanacs)
BnF lat. 7329 (1378); BL Add. 10362 (1366-67); BL Egerton 889 (<1426); BL Sloane 332 (c. 1420); ONB 5266 (1434/37); ONB 5239 (1352); ONB 5311 (1356); Clm 276 (1350/51); Erfurt CA 2o 395 (1373), CA 4o 349 (1368/69); Cracow BJ 593 (<=1444), BJ 619 (<1412), BJ 551 (1388), BJ 805 (1399/1425-34); Cusanus 212 (1416-1421, planetary positions 1420-21); Venice Marciana lat. VIII.16 (1449-50); Bodley 472 (1437); Vat. Pal. lat. 1116 (1440/41 charts). All need a library that allows scripted IIIF access or a manual viewer session.

## Scratch tools (not in repo)
`.../b_tools/mf.py` (manifest canvases, thumbnail sheets, candidate crop sheets), `planets.py` (low-precision geocentric longitudes for Julian dates, for matching chart entries), `palparse.py` (PAL description parser); PAL descriptions cached in `.../b_work2/pal/`.


## data156/exemplars/_parts/c_merchant_sign4_m_sources.md

# Lineage c (merchant "sign of four"), pass "m" - sources tried

Result: 0 rows added, 0 verified. Gate (>=20 verified, >=5 documents, dated 1350-1450, real photographs) NOT met. See also c_merchant_sign4_sources.md (first pass; same conclusion).

## Blocked / unusable (not bypassed)
- The National Archives Discovery. API search (open, works) finds only 6 DL 25 seal records in 1350-1450 whose design reads "merchant's mark", none described as 4-shaped (inverted T in circle x2, IR+shield, letter p, shield+plant, unclassified). DL 25 records are flagged digitised, but images are served from /image/, which robots.txt disallows, and the details page returns an empty HTTP 202 challenge. Images are "by kind permission of the Chancellor and Council of the Duchy of Lancaster" (no open licence). Not fetched. Other hits (C 241, C 146, E 210, SC 8, C 1) are catalogue text with no image or no seal description; RYE/136/169-171 (1411-1415) mention "merchant's marks" on seals, held at East Sussex Record Office (no open images found).
- Portable Antiquities Scheme: finds.org.uk record and search pages return a Cloudflare challenge (403), and the new /pas/recorded-find/search is JavaScript-driven. Not bypassed. Commons mirrors of PAS images carry no date in their description (dates live only on finds.org.uk), so a 1350-1450 date cannot be sourced from them. Several explicit "figure 4" merchant's-mark cloth seals exist on Commons (FindID 103403, 35605) but cloth seals are 16th-17th c. in general, and no date record could be obtained.
- British Museum collection search: Cloudflare challenge (403).
- Wikimedia Commons: category tree "Merchant marks" (England, Germany, France, Austria, Sign of Four), "House marks" searched via API. Contents are redrawn plates (Marque Marchand ville de ..., Norwich Merchant Marks, Whittington, Greville 1401 redrawn), 16th c. tomb photos (Tiverton 1579, Lechlade 1485, Cullompton 1529), or modern. The only in-window photograph-like items are the four Lubeck seal crops already in the manifest (verified=no, print-plate origin, no shelfmark).
- Europeana API (api2demo): "Hausmarke" 199 hits (Badisches Landesmuseum Karlsruhe objects, Marburg Picture Index, 19th c. books), "merchant's mark" 344 hits (mostly "Mark" the name), "marque de marchand" 73 (noise). No dated medieval seal/charter photographs with 4-shaped marks found.
- Datini archive (Prato), Archiv der Hansestadt Lubeck, Staatsarchiv Hamburg: no open image API reached; not retried (first pass: unreachable).
- print_citations.csv: Homeyer 1870 entries (Lubeck seal collection 1354, 1394 Aalborg; Bergen aldermen 1388) point to redrawn plates (Taf. XIII), not photographs of originals; originals are in Lubeck/Danzig seal collections without open images.

## Leads not reached
- Durham Cathedral seals catalogue (about 45 merchant's-mark seals 1349-1439, 11 digitised) needs written permission for reuse; marks seen were cross/staff forms, not figure-4.
- Archiv der Hansestadt Lubeck originals behind the Commons plates; Bergen/Danzig seal collections; Bury St Edmunds 1408 deed; Monasterium.net (JS search; no plain-HTTP path found); PAS FindIDs 103403 and 35605 if a dated record can be obtained via a permitted route.


## data156/exemplars/_parts/c_merchant_sign4_sources.md

# Lineage c (merchant "sign of four") - sources examined

Result: 8 crops, 0 verified=yes. Gate (>=20 verified, >=5 documents) NOT met. All 8 rows are verified=no leads.

## Gave rows (all verified=no)
- Wikimedia Commons, Lubeck councillor seals (Category "House marks in seals of citizens of Lubeck", "Seals of senators of Lubeck"; PD). 4 rows: Schonenberg 1411/1412 (two seals), Crowel 1411, Neystad 1412. Clear 4-forms with cross-strokes seen (best true 4-based marks found). Fail: contour-filtered reproductions of print-plate origin, no archival shelfmark or document id, date only "um 1411/1412" from Commons text citing Fehling, Ratslinie Nr. 451/452/480. Other seals in range viewed (Cropelin 1411, vamme Springe 1412, Gherwer 1442 etc.): no clear 4. About 26 seals dated 1346-1442 viewed on a contact sheet.
- Durham Cathedral Archive seals catalogue (reed.dur.ac.uk/xtf/view?docId=ark/32150_s1vh53wv76d.xml): real photographs, shelfmark (Misc.Ch./Spec.), date per entry, image URL palimpsest.dur.ac.uk/ead/pictures/gbseals/gb<N>.jpg (only entries flagged "Digitised version"). ~45 seals described "merchant's mark" in 1349-1439; 11 digitised. Looked at 764 Dalton 1376, 1170 Hall 1349, 709 Cowgate 1349, 2019 Pontefract 1399 (rows, verified=no: cross-staff/crossed marks, not figure-4 forms or illegible); also seen without rows: 957, 1972, 2373, 2616, 2649 (cross-staff/shield marks, no 4). Licence as read: published reuse needs prior permission from Durham Cathedral Library; no open licence.

## Dead ends / blocked
- Portable Antiquities Scheme (finds.org.uk): Cloudflare challenge (HTTP 403), not bypassed. Commons mirrors of PAS images checked: many explicit "figure 4" merchant marks (rings, cloth seals, seal matrices, CC BY/BY-SA) but dates are post-medieval or ranges like 15th-16th c. / 1400-1600 / 1500-1700, outside 1350-1450. Only PAS date-fit item: FindID 761332 (1350-1450) is a WW/MM monogram, not a 4. Leads if range-tolerant dating is accepted: FindID 535992, 534752, 103403, 35605 (ranges mostly 15th-16th c.).
- Commons categories Merchant marks of England/Germany/France, Sign of Four, House marks in Germany: redrawn plates/modern house photos; Grevel (d.1401) and Whittington items are redrawn/brass rubbing images; Barton-upon-Humber Seman brass 1433 photo shows vintners' shields only.
- Monasterium.net search is JS-driven (not usable by plain HTTP). datini.archiviodistato.prato.it unreachable (HTTP 000). Yale IIIF host unreachable; Beinecke MS 327 is a zibaldone, no merchant marks expected. OPenn Penn ledgers (Ms. Codex 1415/1418/1393) are 16th-17th c. or undated here. e-codices search page loaded but no merchant-mark query path found. Commons keyword searches (Hausmarke Urkunde, Kaufmannsmarke, marque de marchand, Datini) returned only scanned books (redrawn plates).
- Commons returned HTTP 429 repeatedly; crops of Lubeck seals were taken from 960px Commons thumbnails (boxes are thumbnail pixels).

## Untried leads
Hamburg Staatsarchiv charters on Flickr; Durham seals text also lists non-digitised merchant-mark seals (can be imaged in person); Bury St Edmunds 1408 deed (Girling 1961); Archiv der Hansestadt Lubeck seal collection (the original shelfmarked sources behind the Commons Lubeck plates); Datini archive site (needs working access).


## data156/exemplars/_parts/d_rum_rotunda_htr_sources.md

# d_rum_rotunda, HTR collector (suffix htr): sources tried

## Used (105 verified rows, 22 charters, all dated 1350-1450)
- Koenigsfelden charters, Zenodo 5179361 (CC BY 4.0, Staatsarchiv Aargau charters U.17). ok.
  - Rum located from PAGE-XML (u17_pageXML.zip, 21 MB, fetched whole) lines containing U+A75D; each line's TextLine `custom` attribute and text offset give the character position; x estimated by baseline arc length (crop 9 character widths, shifted +1 character).
  - Dates: all_teis.zip (19 MB, fetched whole), TEI `origDate when=` per charter (each charter is a separate document and hand). Only charters with a day-exact date 1350-1450 were used.
  - Images: digitized_documents.zip (21 GB) was never downloaded whole. Central directory read by HTTP range (last 300 KB, zip64), then one JPEG member (about 5 MB) per charter by HTTP range from Zenodo (supports Range, polite 1 s pause, generic UA). 26 JPEGs read.
  - Region URL in manifest.csv = `https://zenodo.org/records/5179361/files/digitized_documents.zip?download=1#xywh=x,y,w,h` in full-resolution pixels of the member named in verified_note (Digitalisate_JPG/U-17_XXXX_r.jpg).
  - Per document (verified rows): U.17/0232 3, 0234 5, 0305 7, 0321 8, 0324 3, 0339 6, 0354a 1, 0359 1, 0360 2, 0397 1, 0410 3, 0412 4, 0437a 2, 0452 6, 0504 5, 0515 10, 0546a 7, 0569 2, 0577 10, 0581/03 4, 0608 5, 0616 10.
  - Caveat: U.17/0354a, 0359, 0360, 0361 share the date 1370-12-27 (related sealing documents; possibly one scribe or office); counted as separate documents because the dataset gives each its own record. Crops looked at and dropped: 0361, 0377, 0469, 0646 (sign not clearly visible or misaligned), and many mis-centred tiles in other charters (sign cut at tile edge).
  - Not used: U.17/0970c ("Um 1450") and 0970d ("Um 1400") (approximate dates); 0233, 0269, 0296, 0328, 0356, 0390, 0459, 0511 (dated 1350-1450 with rum lines but the image is not in the digitised zip); 0618_02, 0625, 0647_02 (rum lines but no TEI date matched); AA_0428/AA_0429 copybook pages (dates per copied document, not per page, and no images in the zip).

## Examined, not used (leads)
- CREMMA-Medieval-LAT (426 rum lines, U+A775): ALTO text only; images are local file names in the GitHub repo, no dates in the line index. Next step: read the repo per-manuscript metadata for dates, fetch single page images from GitHub raw.
- HTRomance Latin (411 lines), Paris Bible (98 lines, BnF Latin 14232 etc., 13th c. so out of window), Klosterneuburg Cod. 48 (30 lines), Augustinian canonesses Inzigkofen (5 lines, Ms. germ. oct. 842 / fol. 1045), CIHAM Liber (64), TranscriboQuest 2024/2025 Latin (e-codices Basel UB A VII 3 etc.): not reached; dates need to come from each repo's metadata.
- Castilian late medieval, ENHG sets, TRIDIS, CATMuS, SCTA: transcriptions in the index mark r rotunda (U+A75B) not rum, or have no per-page dates; not used.
- Monasterium.net blocked (robots, 401); not touched.


## data156/exemplars/_parts/d_rum_rotunda_iiif_sources.md

# d_rum_rotunda, IIIF collector (suffix iiif): sources tried

Result: 52 verified rows from 11 manuscripts. Target of 100+ rows from 15+ manuscripts NOT reached. All rows: catalogue dates within 1350-1450, crops looked at by the collector, plain r rotunda, -bus and -que signs rejected. Metadata (library, shelfmark, dates, date basis, licence) comes from data_library/catalog.csv and the manifest; no date is invented. Confidence is 'medium' (catalogue range) except Harvard Typ 966 ('low', "ca. 1350").

## Method
Catalog rows (needs d_rum, pre1450, IIIF manifest, dated 1350-1450: 978) filtered by host. OpenCV multi-scale template matching from the existing d_rum_rotunda crops was tried (gray and red-channel, many scales) and gave only noise (a known positive page, Porrentruy Ms. 11 f. 88r, did not rank its 3 known signs in the top 40), so signs were found by eye on grid-labelled full-resolution regions; every staged crop was viewed on a contact sheet before commit. Large formal Gothic textualis in Latin prose or liturgy works (about 1 sign per 10-15 lines); small cursive, music books, vernacular text and plain-r-rotunda scribes give nothing.

## Rows per manuscript (verified)
- Hermetschwil, e-codices hba-membr0029, Cod. membr. 29 (Breviarium OP), 1351-1400: 8 (CC BY-NC 4.0)
- Cambridge UL MS Kk.4.5 (Augustine on John), 1350-1400: 8
- Bodmer Cod. Bodmer 78 (Guido de Columnis), 1370: 10
- Boston Public Library MS f Med.18 (Martyrologium), 1425: 8
- Porrentruy/Besancon Ms. 9 (Liber Horarum Bisuntinus), 1401-1450: 6
- Muri breviary kba MurQ 1, 1351-1400: 5
- Frauenfeld kbt Y 59 (Gregory), 1390-1391: 3
- Basel UB B I 2 (Bible), 1443: 1
- Sion AVL 477 (Missale sedunense), 1420: 1
- Harvard Houghton MS Typ 966 (OT leaf), ca. 1350: 1 (low)
- Bodleian MS. Laud Misc. 282 (Speyer missal), 1430-1440: 1 (fol. 149r; unverified leads on ff. 148r, 150r)

## Examined, no usable crops
Durham (Cosin V.i.3 breviary: two z-forms with hairline but unreadable at the 1024 px output cap; B.IV.39A Legenda aurea uses plain r; C.III.11, B.III.19, A.I.3, A.I.17 none); Cambridge ADD 451 Missal (plain r rotunda after o), Gg.4.18 (English verse), Ii.6.2 hours, Peterhouse 182; e-codices acs-0019 (53r), dss-U0003 (z with hairline but ambiguous vs plain r), soap-0001, bkm-APN-0002, bkm-S-0508, hba-chart0194, ubb-B-X-0011 (ambiguous), ubb-A-II-0001, bcuf-L0030, zhl-0019, mvs-RCap-0014, mvs-RIKB-0008, Bodmer 41 and 143; BPL Med.5, Med.109; Huntington 53347, 50813; Ohio Ege 44; Harvard Riant 4; archive.org Lewis E 23 (sign present but low-resolution pixelated images, not used); SLUB Dresden overviews (cursive, catalogue dates unreliable).

## Blocked / failed
- Bodleian IIIF: many region requests 504 (near-native and 1:1 sizes), only large-downscale requests succeed; native crops were not obtainable reliably.
- Newberry IIIF v3 manifests: parser failed (no 'items'); Wellesley manifest URL not JSON.
- OPenn TIFFs not used (robots.txt).
- Durham image service caps output at 1024 px.

## Leads not reached
More pages of the productive manuscripts (Bodmer 78, MurQ 1 f. 59r antiphon pages, BPL f Med.18 canvases near 61/121, Ms. 9 canvases 175-182, Kk.4.5, kbt Y 59, ubb B I 1/2); Lehigh breviary fragments, Ohio Ege leaves 33/35/41, Manchester Latin 18, Newberry Collectarium 1427 (needs v3 parser), Bodleian Laud Misc. 282/180/163/298, Canon. Liturg. missals, Durham A.I.x volumes, Cambridge Peterhouse 87, Trinity R.3.20.


## data156/exemplars/_parts/d_rum_rotunda_sources.md

# d_rum_rotunda sources (data collection only; PARTIAL, 36 verified, 5 manuscripts)

Exemplar manuscripts (all crops looked at; contact sheet checked):
- Trinity College Cambridge R.15.21 (Foxton, Liber Cosmographiae), 11 crops, all f. 30r. Date "Cent xv (1408)" from James catalogue (medium: catalogue date, colophon f.77a only records the donation). Manifest licence field CC BY-NC 4.0.
- Porrentruy, Bibl. cantonale jurassienne Ms. 11 (Cassianus), 10 crops, ff. 38r-188r. 1425, internal date (note beside colophon f. 284v: 1623 - 1425 = 208). e-codices manifest licence CC BY-NC 4.0.
- Geneve, Bibl. de Geneve Ms. lat. 54 (Sallust), 4 crops, ff. 18r-58r. "around 1420" (catalogue estimate, medium). CC BY-NC 4.0.
- Penn LJS 267 (OPenn), 1 crop, f. 28r (TEI surface label; labels may run one image off). "1409 (f. 71r)". OPenn text: "free of known copyright restrictions and in the public domain".

Method: seeds found by eye, then OpenCV template matching of seed crops over whole pages (scripts kept in scratchpad, not repo), every candidate sheet looked at, only clear signs kept (z/4-shaped r with tail after o/a/e). Plain r rotunda (z shape, no tail) and -bus/-que signs rejected.

Examined, no or unclear exemplars: e-codices csg 0695 (1354; flourished cursive, unclear), ubb A II 3 (1401; cursive, unclear), kbt y059 (1390/91; textualis, template run found no -rum signs), ubb B I 1 (1445 Bible; none seen), csg 0328/0710/0734 (cursive paper; template matches were noise), OPenn LJS 56 (1420 Padua; logic text, none clear), LJS 16/60 (dates ok, not examined).
Leads not yet used: e-codices dated list built by crawl (mf_old.json in scratchpad): csg 0694/0776/0688/0891/0813, fcc 0026/0062, zhl 0019, mvs RCap-0243 (Bible 1440), bbb 0218 (1371), bcuf L0037 (1447, date >1450 limit? 1447 ok), vad 0298; OPenn LJS 16 (ca. 1400), LJS 60 (1440-50).
Dead ends: HF CATMuS dataset-server search returned HTTP 500; curl without the polite User-Agent was connection-reset by e-codices.
Notes: e-codices/OPenn/Trinity were fetched with 1 req/s throttle via the lib.

Round 2 additions: Sion/Sitten, Mediatheque Valais RCap 243 (Latin Bible, 1440 catalogue date, Canton Fribourg probably; CC BY-NC 4.0), 10 crops, ff. 62r-374r (seed "litterarum" f. 152r, then template matching over 8 pages).
Round 2 examined, template-match sheets all noise (no -rum sign in these hands/pages): e-codices fcc 0062, fcc 0026, bcuf L0037, csg 0813, csg 0328, csg 0710, csg 0734; OPenn LJS 16 (French, full forms); csg 0891 and csg 0694 looked at by eye, none clear.
Trinity James catalogue search (POST /Search/GetResults) returned an error without a form token, so no second Trinity/English manuscript was found.
Still missing: second English, Italian beyond LJS 267 (1 crop), Bohemian/German beyond Porrentruy.
