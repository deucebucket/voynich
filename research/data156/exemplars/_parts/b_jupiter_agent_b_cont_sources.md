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
