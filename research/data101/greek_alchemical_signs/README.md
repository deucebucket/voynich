# Greek alchemical signs, Marcianus gr. 299 sign list (set `greek_alchemical_signs`)

Round 101 (#183). Data only. Nothing here is compared with the Voynich manuscript. The `meaning` of each sign is the Greek label written beside it in the manuscript list (as Berthelot prints it) plus Berthelot's French. The English gloss is the builder's translation of Berthelot's French and is marked as such.

## Source used, and what was not available

- **Used:** Marcellin Berthelot and Ch.-Em. Ruelle, *Collection des anciens alchimistes grecs*, vol. 1, Introduction (Paris, 1887). Internet Archive item [`collectiondesanc01bert`](https://archive.org/details/collectiondesanc01bert), PDF page 138 = printed p. 104 = Figure 3 = **Planche I**, "Photogravure d'après le manuscrit de Saint-Marc, fol. 6". Glosses on printed pp. 105-106 (PDF 139-140). Public domain (Berthelot d. 1907, Ruelle d. 1912; published 1887).
- **The manuscript:** Venice, Biblioteca Marciana, Marcianus graecus Z. 299 (coll. 584). The outlines are the 1887 plate's, not the 10th/11th-c. ink. The plate is a photogravure; how faithful it is to the manuscript was not checked.
- **No open manuscript images were used.** Gallica (BnF) answered the IIIF manifest for gr. 2327 (`https://gallica.bnf.fr/iiif/ark:/12148/btv1b10723905w/manifest.json`) with HTTP 403 and a bot-check page to scripted access; that was not bypassed. No open image of Marcianus gr. 299 f. 6 was found. BnF gr. 2327 was copied in 1478 (after 1450 in any case), and gr. 2325 is 13th c.; neither was traced.
- **Overlap with round 99:** `data32/symbollab_sets.json` already has `alchemical_dated_pre1450` (89 signs, Berthelot Planches I-III, date window 950-1100) and `alchemical_dated_later` (24 signs, Planches V-VI, 1478). This set covers only Planche I but every row of it (57 signs; round 99 has 40 from Planche I), with the Greek gloss per sign, the second-sign hand notes, and a narrower date window from three cited scholars. Planches II and III (about 45 more Marcianus signs, in the round 99 set) are not re-traced here.

## Dates

- Codex: "according to its handwriting, probably dates from the end of the tenth or the beginning of the eleventh century" (Mertens, *Graeco-Egyptian Alchemy in Byzantium*, orbi.uliege.be/handle/2268/14188). Berthelot 1887 p. 93: "fin du Xe ou commencement du XIe siècle". Martelli 2021 (*Asiatische Studien* 75.2): "late tenth century". Recorded as `date_start` 975, `date_end` 1025, confidence **medium** (palaeographic, scholarly, not a colophon). `pre1450` yes.
- Pinakes (pinakes.irht.cnrs.fr) could not be reached from this machine (connection refused), so the catalogue date was not checked there.
- **Second signs.** Berthelot says some signs written to the right of a row are later or of another script. L03x ("d'une écriture plus récente"), L05x ("2e signe plus récent") and L12x ("second signe récent") get no date (`date_start` null, confidence none, `pre1450` unknown). L14x is "d'une ancienne écriture", also undated (unknown). L21x and R14x ("autre signe") get the codex date at confidence **low**, because Berthelot does not say which hand wrote them.

## Folio

Berthelot labels the whole plate fol. 6. His p. 106 says the planet names are at the right of the recto of f. 6, and that lines 10-27 of the right column are the beginning of the verso of f. 6 (added to the plate by the engraver). The left column's side is not stated by Berthelot; Martelli 2021 places the planet-metal list on f. 6r. Each sign carries the folio as Berthelot gives it.

## Contents (57 signs)

Ids are `marc299.pl1.<col><line>`; `L` = left column lines 1-26, `R` = right column lines 1-7 (the planet list) and 10-27, and an `x` suffix is a second sign at the right end of that row.

- **Planet/metal signs (R01-R07):** Sun/gold, Moon/silver, Kronos/lead, Zeus/electrum, Ares/iron, Aphrodite/copper, Hermes/tin. In this list Jupiter is electrum and Mercury is tin; quicksilver (R19, ὑδράργυρος) has its own sign.
- **Metal forms (L01-L26, R10-R18):** gold, silver, copper, iron, lead, tin, each with filings, leaf, calcined, earth, rust or solder as the list gives them.
- **Substances (R19-R27):** quicksilver, cloud, white and yellow concretion, litharge, three sulphur signs, selenite.
- **Second signs (L03x, L05x, L12x, L14x, L21x, R14x).**

Files: `symbollab_set.json` (Symbol Lab format with the round 101 provenance fields), `index.json`, `svg/` (one even-odd polygon path per sign), `crops/` (the black-on-white crop each outline came from), `contact.png`.

## Method and verification

`scripts101/1019_greek_alchemical_signs.py PDF WORKDIR` renders PDF page 138 at 400 dpi (grey), thresholds at 165, finds the row centres from the ink profile of the text column, takes the connected components (5 px dilation) in the sign zone of each row, and drops neighbour-row tails and distant specks. Second signs and a few band widths are hand-set in the script. potrace is not installed here, so the outlines are OpenCV contours simplified with `approxPolyDP` (epsilon 0.3 px), as in `1018_build_cipher_set.py`; the SVG is those polygons, not a smoothed trace.

`verified` is true: the contact sheet was compared with the plate render row by row, and three defects were fixed (a lost epsilon above R20, stray specks next to R02 and R12, and a bad row index). Each SVG refilled against its crop gives IoU min 0.847, median 0.925; this is below the 1.000 of the cipher set because the polygons run through pixel centres and lose about half a pixel on small signs.

## Caveats

- The Greek is Berthelot's typeset text read from the page image (his OCR text is not reliable for Greek). A few accents may be off. The sign-to-row pairing was checked against the plate.
- Not traced: three small sulphur variant marks printed to the right of line 25, and the `ἄλλως` word beside L21x.
