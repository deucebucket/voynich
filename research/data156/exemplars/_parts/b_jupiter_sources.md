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
