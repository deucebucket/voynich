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
