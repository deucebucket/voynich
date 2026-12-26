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
