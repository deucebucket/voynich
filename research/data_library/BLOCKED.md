# Blocked and restricted sources, and how a human can still collect them

Rule applied: no bypass of challenges, CAPTCHAs, logins, API-key walls or robots.txt. Everything below was refused (or disallowed) for scripted access from this machine on 2026-11-28; each can be done by hand in a browser. Per-endpoint detail is in `SOURCES.md`; hosts whose robots.txt disallows scripts (checked again at catalog merge) are listed in `robots_disallowed_hosts.txt`.

## 1. What refused automated access

| Institution / endpoint | What is there | Reason recorded | Human route |
|---|---|---|---|
| Gallica (BnF) manifests, SRU, pages | Largest French MS set; Ptolemaic/astronomical MSS (BnF lat. 7329, 1378), CLaMM files carry 1149 Gallica ark+folio ids (`finding_aids/clamm_labels.csv`) | HTTP 403 challenge on manifest and SRU | Browser at gallica.bnf.fr; BnF allows free non-commercial reuse with attribution; image order form on the site |
| British Library (IIIF/api.bl.uk, viewer) | Add. 10362 (1366-67), Egerton 889, Sloane/Harley astronomical and medical MSS | host does not resolve / challenge | Browser: bl.uk/manuscripts (Digitised Manuscripts), image request via the Imaging Services form |
| Heidelberg (digi.ub.uni-heidelberg.de IIIF, OAI) | Cpg/Cpl astronomical and German MSS | empty body + Anubis challenge | Browser viewer; per-MS PDF download offered on each record |
| Bodleian image server | Digby, Ashmole, Laud, Selden, Canon, Savile astronomical MSS | manifests load; images return 504 under load (not a refusal; retry later) | Browser at digital.bodleian.ox.ac.uk, or retry the IIIF image URLs off-peak |
| Cambridge Digital Library, Trinity, St John's, Emmanuel | Ii.1.27 (1424), St John's K.26 eclipse tables, Emmanuel 70, Peterhouse 277, Pepys 2329 | CloudFront 403 / Cloudflare | Browser at cudl.lib.cam.ac.uk |
| Durham (iiif.durham.ac.uk) | MS B.III.29 Tabulae (1438), medieval seals | robots.txt `Disallow: /` | Browser viewer; seal reuse needs permission from the Durham archive |
| e-manuscripta.ch, e-rara.ch, SBB IIIF, Princeton figgy, Harvard NRS, Beaux-Arts Paris | Basel/Swiss MSS, incunabula, Berlin MSS | robots.txt disallows scripts | Browser viewers; metadata already received is in the catalog but manifests were not kept |
| HathiTrust (web, Data API, hathifiles) | Full-view Hill 1915, Homeyer, Cappelli 1929 (htids found via the Bib API) | Cloudflare challenge | Browser at babel.hathitrust.org; the same books are on archive.org (fetched) |
| ISTC / CERL Thesaurus | Incunabula short-title catalogue | bot challenge | Browser at data.cerl.org/istc |
| Library of Congress search, Folger Luna, Morgan CORSAIR, Getty, Yale catalogue/search, Stanford SearchWorks/Parker, Claremont | American MSS | challenge / WAF / robots (Yale /manifests/ disallowed) | Browser catalogues; Parker on the Web for Corpus Christi MSS |
| Laurenziana (contentdm), KBR, PARES, Internet Culturale, BNE, Estense, Corvina, Delpher, Polona, Handschriftenportal, manuscripta.at | Italian, Belgian, Spanish, Hungarian, Dutch, Polish, Austrian MSS | Cloudflare / robots / 429 / TLS reset / no JSON API | Browser catalogues |
| Arca/BVMM and Bibale (IRHT), CCFr | French MS catalogues, many with IIIF | guard page; robots disallows | Browser: bvmm.irht.cnrs.fr, calames.abes.fr |
| Monasterium.net | Huge open charter archive with seals | robots disallows AI crawlers; /api returns 401 | Site search in a browser; contact the portal for a data dump |
| Portable Antiquities Scheme (finds.org.uk), British Museum collection | Dated seal matrices, merchant marks, cloth seals with figure-4 | Cloudflare / JS-only | Browser search; PAS images are CC BY |
| The National Archives (images) | DL 25 deeds with merchant's-mark seals | `/image/` disallowed; Duchy of Lancaster permission | Request images through TNA's reproduction service; catalogue text is in the catalog |
| Digital Scriptorium search UI | US MS descriptions | (data dump used instead, CC BY 4.0) | n/a |
| Qatar Digital Library, National Library of Israel (Ktiv) | Arabic and Hebrew astronomical MSS | 403 to scripts | Browser; QDL is open licence |
| Warburg Iconographic Database | 107,318 astrological/magical images | no API/export | Browser: search "Jupiter" / "planets" under Magic and Science |
| Thorndike-Kibre (eTK/eVK) | Incipit index of scientific MSS | login form; no API | UMKC search form in a browser |
| Schoenberg Database | Provenance records | robots: no spiders | Browser |
| Vatican (digi.vatlib.it) | Pal. lat. 1116, 1368, 1376, 1446 astronomical tables | manifests open, but image files carry an "ALL RIGHTS RESERVED" overlay, so not used | Browser viewer; ask the BAV for reuse terms |
| OPenn `*.tif` masters | Penn manuscripts | robots disallows `*.tif`; web JPG derivatives are allowed | Earlier round-156 rows for LJS 174, 449, 490, 267 used master-TIFF region URLs; re-check them against the `*_web.jpg` derivatives before reuse |
| Key-required | Smithsonian API, Walters API, Google Books (quota), BHL API (401), Transkribus | keys / login | Request a key in the project's name; listed here only |
| Heritage hosts unreachable from this machine | Saint Gall database, Uppsala Alvin, Jagiellonian OAI, SBB manifests | no connection / challenge | Browser |

## 2. Folios worth a human visit (ranked)

Ranked by how much each would add to the unmet round-156 lineages (b Jupiter sign, c merchant sign of four) and the numeral/rum counts. Shelfmarks and dates come from catalogue responses in this session; "expected sign" says what the catalogue entry implies, not what was seen.

| # | Shelfmark / folio | Date basis | Expected sign | Where to view |
|---|---|---|---|---|
| 1 | Vatican, Pal. lat. 1116, f. 192v (two nativity charts for 1440 and 1441) | dated charts | planet signs inside charts; Jupiter could not be separated from zodiac labels on the screen image | digi.vatlib.it/view/MSS_Pal.lat.1116 |
| 2 | Vatican, Pal. lat. 1446 (almanac 1340, tables 1372), Pal. lat. 1368 (1426), Pal. lat. 1376 (1447): the planetary/ephemeris tables | PAL catalogue | Jupiter sign in planet columns | digi.vatlib.it/view/MSS_Pal.lat.NNNN |
| 3 | BnF lat. 7329 (1378); BL Add. 10362 (1366-67); BL Egerton 889 (before 1426); ONB Cod. 5266 (1434/37); Erfurt CA 2 395 (1373) | PAL catalogue | planetary tables with sign columns | gallica.bnf.fr; bl.uk Digitised Manuscripts; onb.ac.at; Erfurt Universitaetsbibliothek |
| 4 | Houghton MS Fr 151, astrological calendar | Houghton record "1359" | planet signs in calendar | Harvard HOLLIS via the NRS link in the catalog row |
| 5 | Bodleian: Digby 48 and 93, Digby 67/97/114, Ashmole 191/361/369/370/1796, Laud Misc. 662, Selden Supra 90, Canon. Misc. 248/554/559, Savile 39, Bodley 464/472/491/790 | PAL/Jordanus | astronomical and astrological tables | digital.bodleian.ox.ac.uk (retry image URLs when the server is not under load) |
| 6 | CUL Ii.1.27 (1424); St John's K.26 (eclipse tables 1387-1462); Emmanuel MS 70; Peterhouse 277; Pepys 2329; Trinity O.1.31 | catalogue | planet signs / numerals in tables | cudl.lib.cam.ac.uk |
| 7 | Munich BSB Clm 6748 (1423), Clm 14504 (1412), Clm 5964 (1439); Cgm 595, 739; further sheets of Clm 276 ff. 148-156 (ephemeris 1433; 20 Jupiter signs already extracted from images (0313)-(0322); more were cut off) | catalogue | Jupiter signs in ephemerides | digitale-sammlungen.de (open, slow) |
| 8 | Kraków BJ 551, 593, 618, 805, 1859, 1864; ONB 5311, 5239, 3105, 2378, 5414, 5418 | PAL | planetary tables | jbc.bj.uj.edu.pl; onb.ac.at |
| 9 | Durham MS B.III.29 (Tabulae, 1438); Heidelberg Cpg/Cpl astronomical MSS | catalogue | tables | Durham viewer; digi.ub.uni-heidelberg.de |
| 10 | Merchant marks (lineage c): TNA DL 25 deeds with "merchant's mark" seal descriptions 1350-1450 (6 catalogue records, none 4-shaped on the descriptions); Bristol deed of 14 March 1350 (Seyer MSS no. 35, Bristol Museum) and the 1348 Stephen le Spicer will (Hudd/Maclean); Bury St Edmunds deed 1408; Lubeck archive seals behind the Commons plates (c. 1411/1412 councillor seals); PAS FindIDs 103403 and 35605 (cloth seals with a figure 4; undated in Commons copies); Datini bale marks, Archivio di Stato di Prato (fondo Datini, 1383-1410) | catalogue/PAS | a '4'-shaped sign or ligature in a merchant's mark | discovery.nationalarchives.gov.uk; finds.org.uk; Lubeck city archive; Prato State Archive reading room |
| 11 | Yale Marston MS 210 and 189, Beinecke MS 325 (1446) | round-156 leads | numeral 4 in dated MSS | collections.library.yale.edu (catalogue pages challenged for scripts) |
| 12 | Rosenbach MS 1004/29 (York almanac, 1364; open on archive.org but lunar tables not countable at crop scale) | colophon-dated | numeral 4 in lunar tables | archive.org/details/ms_1004_029 |
| 13 | BnF Nouv. acq. lat. 1351, ff. 104v-129r (Marseille apothecary inventory, 1404) | leads file | inventory text (Tier 2) | gallica.bnf.fr |
| 14 | Warburg Iconographic Database: search "Jupiter" / "planets" (MAGIC AND SCIENCE) | database | Jupiter signs in astrological images | iconographic.warburg.sas.ac.uk |
