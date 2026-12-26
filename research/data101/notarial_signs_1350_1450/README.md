# notarial_signs_1350_1450: notarial signs (signa notarii) from dated instruments

Round 101 part C (#183, #181). Data only: no Voynich matching, no meanings.

## Contents (8 signs, all 1351-1445)

| id | date | notary (only if the source names him) | holding / record | image source and licence |
|---|---|---|---|---|
| notarial_heidelberg_barth25_1351 | 1351-11-13, Koblenz | not named | Heidelberg UB, Urk. Barth 25 | UB Heidelberg IIIF, Public Domain Mark 1.0 |
| notarial_heidelberg_barth42_1395 | 1395-02-13, Worms, St. Martin | not named | Heidelberg UB, Urk. Barth 42 | same |
| notarial_heidelberg_barth56_1402 | 1402-03-31, Heidelberg | not named | Heidelberg UB, Urk. Barth 56 | same |
| notarial_heidelberg_barth58_1404_wild | 1404-09-27, Tübingen | Bechthold Wild | Heidelberg UB, Urk. Barth 58 | same |
| notarial_heidelberg_barth84_1440 | 1440-10-10, Konstanz | not named | Heidelberg UB, Urk. Barth 84 | same |
| notarial_kritzelmor_1436 | 1436-09-29 | Johann Kritzelmor aus Kulmbach | monasterium.net DE-StAN/hlgeistspital/200 | Wikimedia Commons `Kriczelmoer.jpg`, public domain |
| notarial_speyer_selbach_1442 | 1442-11-26 | Johannes Selbach | Stadtarchiv Speyer (monasterium.net DE-StaASpeyer/1Uchron/106) | Commons `Speyer notariatsinstrument selbach.jpg`, public domain |
| notarial_braunschweig_gerwin_hameln_1445 | 1445-03-05, Braunschweig | Gherwinus de Hameln | Stadtarchiv Braunschweig 2 A III 7 42 | Commons `Gerwin von Hameln 2 A III 7 42 (Stadtarchiv Braunschweig) (2).JPG`, public domain |

Dates, places, notary names and shelfmarks are copied from the holding library's IIIF metadata (Heidelberg) or
the Commons file description; nothing is inferred. For Heidelberg Barth 25, 42 and 56 the metadata names an
"Author" whose role is not stated, so no notary name is given (flag `notary_not_named_in_source`). For Barth 58
the notary Bechthold Wild is named in the Commons file derived from the same Heidelberg image.

## Selection rule and search

Dated instruments 1350-1450 whose image carries an open licence, where the sign is clearly a notarial signum
next to the notary's subscription. Searched: Commons categories "Civil law notary seals" and "Notarial
instruments" plus file searches; Heidelberg UB "Urk. Barth" manifests 1-260 (front thumbnails of all 74
charters dated 1351-1450 checked by eye; 5 carry a notarial sign).

Excluded, with reason: Archivio di Stato di Parma, Palmia filza 127 (1433; register pages, no sign);
`Meister Eckhart, recantation, 1327` and `Notariatssignet zeiselmueller.jpg` (1349; before 1350); signs after
1450 (Wierstraet 1469, Bruwer 1451, Schmalkalden 1474, Widman 1471, Genoa 1483/1486, Hammerstetten 1490, etc.);
`Notaristeken.jpg` (Anselmus Fabri, 1402), `Wildsgefert notariatsinstrument.jpg` (1421) and
`Notariatszeichen baldung.jpg` (1444): these are reproductions from modern publications (figure captions
visible), so the licence of the drawing itself is uncertain; monasterium.net images were not used directly
(licences vary by archive).

## How the SVGs were made

`scripts101/1013c_notarial_cut.py`: hand-set box per sign on the downloaded image (coordinates in `index.json`),
2x upscale, darkest colour channel, local background division (closing + median), threshold (Gerwin: global
Otsu because of the large painted ground), border-touching text fragments and specks dropped, OpenCV contours +
approxPolyDP. Downloads: `scripts101/1013a_commons_meta.py`, `1013b_commons_fetch.py` (SHA-1 checked against
Commons); Heidelberg images via IIIF `full/full`.

Verification: every tracing was checked by eye against the photograph on a check tile (crop beside the SVG
rasterised back). Known defects: faint lower flourishes of Kritzelmor and Selbach only partly traced (flag
`partial_trace_faint_strokes`); two small fragments of the neighbouring initial remain at the right edge of
Selbach. Dates were not re-read from the charters themselves.

## Licence

Medieval originals; Heidelberg images Public Domain Mark 1.0; Commons files tagged public domain (PD-old /
PD-Art). Tracings add no creative content.

## Counts

8 signs, 8 verified, pre1450 yes 8 / no 0 / unknown 0, dates 1351-1445. Fewer than the 15-60 hoped for: openly
licensed, dated 1350-1450 notarial signs are sparse on Commons, and the older plate books that collect signa
(e.g. Leist 1896) were not found in a public-domain scan.
