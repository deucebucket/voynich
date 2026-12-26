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
