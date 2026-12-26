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
