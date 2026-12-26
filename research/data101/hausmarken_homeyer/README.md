# hausmarken_homeyer: house marks of the Lübeck collection (Homeyer 1870)

Round 101 part C (#183, #181). Data only: no Voynich matching, no meanings.

## Source

C. G. Homeyer, *Die Haus- und Hofmarken* (Berlin: R. v. Decker, 1870), plates XIII-XVI "Lübsche Sammlung"
(marks nos. 1-364) and the explanation of those plates in "Erläuterungen der Anlagen", Tafeln XIII-XVI,
pp. 384-390.

- Scan: archive.org item `diehausundhofma00homegoog` (Oxford copy digitised by Google, 600 dpi bitonal page
  images inside the PDF). Plates at PDF pages 482 (XIII), 483 (XIV), 486 (XV), 487 (XVI); text at PDF pages
  416-422. Links in `url` use `/page/n<PDF page - 1>`; that offset was checked against the page images.
- Homeyer (p. 384): the collection was made by the painter Milde in Lübeck from seal marks on charters
  ("Siegelmarken aus Urkunden") that passed through his hands up to 1858. Homeyer's notes give the owner's name,
  origin (Lübeck unless stated), status, and "das Jahr der Urkunde" (the year of the charter). The borders of the
  marks (shield and other frames) were left out of the plates.

## Licence

Public domain: published 1870, Carl Gustav Homeyer died 1874. archive.org marks the item NOT_IN_COPYRIGHT.
The SVGs are tracings of the plates (no new creative content).

## Selection rule

All 364 numbered marks of plates XIII-XVI. No selection by date.

## Dates

`luebeck_text.tsv` is an eye transcription of every entry on pp. 384-390, read from the page images (tesseract
OCR used only as a draft). A year is given to a mark only when Homeyer prints it in that number's entry, in a
grouped entry ("5, 6. Merten und Hinrich Balhorn, 1416."), or extends it explicitly with "beide" (both). Where a
year follows a neighbouring entry joined only by a full stop, a comma or "Brüder" (nos. 7, 121, 166, 182, 245,
246, 256, 293, 303, 305, 319) it is **not** carried over; those marks are undated here with flag
`neighbouring_year_not_assigned`. No. 110 has no entry in Homeyer's text. "1341 ff." (no. 177) and "1414 sq."
(no. 351) have an open end (`date_end` null). Nos. 322/323 share an entry with a separate year for each name.

| | count |
|---|---|
| marks | 364 |
| verified (tracing + year checked by eye) | 364 |
| pre1450 yes | 285 |
| pre1450 no (year 1450 or later) | 60 |
| pre1450 unknown (no year for the number) | 19 |
| year range | 1341-1538 |

`date_basis`: year of the charter whose seal carries the mark, as listed by Homeyer. `date_confidence` high
for every dated mark (a dated document, though known to us only through Homeyer's list).

## How the SVGs were made

`scripts101/1012a_homeyer_cut.py` with `homeyer_seg.py` and `plate101.py`: label rows found as lines of small
components on one baseline; marks assigned to the nearest number in their row; ink above the number baseline
cut off (two numbers touch their marks); isolated specks dropped; OpenCV contours + approxPolyDP, one evenodd
path, black on transparent, viewBox in source pixels (600 dpi). Each plate's label count had to equal its
expected count (89, 95, 90, 90).

Verification: contact sheets (scan crop with the printed number beside the SVG rasterised back) for all 364
marks were checked by eye; letters, stars and dotted circles printed beside a mark are part of it and are kept.

## Caveats

- The plates are 19th-century drawings of seal marks, not the seals; the frames were omitted by Milde/Homeyer.
- Owner names are as printed (Homeyer's normalised spellings); places and statuses as printed.
- `index.json` adds the entry text, Homeyer's note, PDF pages, bounding box and tracing parameters per mark.
