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
