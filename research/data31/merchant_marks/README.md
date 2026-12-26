# Bristol merchants' marks (A. E. Hudd, 1911)

Issue #181. Data only: no Voynich matching, no assigned meanings.

## Source and licence

Alfred E. Hudd, "Bristol Merchant Marks", Proceedings of the Clifton Antiquarian Club vol. 7 part 2 (1910-11, vol. dated 1912), article 12, pp. 97-194 (PDF pages 133-250 of the 309-page scan), 11 plates of drawn marks plus text entries.
Scan: Google Books `kshBAQAAMAAJ` (full view), https://books.google.com/books/about/Proceedings_of_the_Clifton_Antiquarian_C.html?id=kshBAQAAMAAJ ; HathiTrust record 008568066 (vol. 7, Harvard/Chicago copies, full view), https://catalog.hathitrust.org/Record/008568066 . The Internet Archive holds only vols. I, III-VI.
The local copy is `var/sources/clifton_proceedings_vol7.pdf` (gitignored, not committed; fetched manually because both hosts block scripted downloads).

Licence: public domain. Hudd died 7 October 1920 (life + 70 years expired in the UK) and the paper was published in 1911 (before 1930, public domain in the US). The hosts label the scan public-domain full view. The tracings and PNGs here are mechanical reproductions of Hudd's drawings; this repo adds no claim.

Abbots Leigh cross-check: https://www.abbotsleighparish.gov.uk/village-features/south-down-park-gates/ uses Hudd nos. 34-123 on the South Down Park gates; its "Hudd's Identifications of the Marks" key (https://www.abbotsleigh.org.uk/media/1545/identification-of-marks.pdf) transcribes Hudd's entries for nos. 34-123 and is stored per mark in `index.json` (`abbots_leigh_key`). Its text agrees with the vol. 7 text on the years for all 90 entries.

## Contents

- `marks/<hudd_no>.png`: one mark, black on transparent, 600 dpi crop from the plate (circle outline erased where detected, number label dropped, stars/crosses above a mark kept).
- `marks/<hudd_no>.svg`: contour trace of the same (evenodd path, pixel units; no potrace on this machine, so OpenCV contours + `approxPolyDP`).
- `index.json`: manifest, 488 marks: Hudd's plate 1 marks `a`-`e` and nos. 1-483.
- `symbollab_set.json`: same format as `data32/symbollab_sets.json` (`svg_path` is relative to this directory; `meaning` is null).
- `qa_extraction.json`: per-mark plate page, grid cell, whether a ring was removed.
- `tools/`: `extract_plates.py` (plates to marks), `parse_hudd_text.py` (text layer to entries), `parse_key.py` (Abbots Leigh key), `build_index.py` (merge), `sheet.py` (contact sheets for checking).

Manifest fields per mark: `hudd_no`, `owner` (+ `owner_basis`), `inscription`, `date_text`, `year`, `pre1450`, `source` (plate PDF page, text PDF page, printed page, scan URL), `text` (Hudd's entry, OCR), `abbots_leigh_key`, `uncertain`, `files`, `licence`.

## Numbers

488 marks extracted (38 from the first plate: `a`-`e` and 1-33; 450 on ten 5x9 plates: 34-483). Plate numbering was checked against the numbers the scan's text layer finds on each plate (40-45 of 45 found per plate, all inside the expected range).
Dated: 434 of 488 marks have a year (range 1253-1750). Pre-1450: 241 (year < 1450). 54 have no year (marks a-e, entries without a date in the text, and some entries whose OCR is damaged).
Owner/name: 271 have a machine-extracted owner (text "seal/mark of X", else the seal legend); 59 have a seal inscription captured.

## What is uncertain (read before using)

- The year is the date of the deed, seal or source Hudd gives (heuristic: first year near "dated/deed" wording, else first year in the entry), not the origin of the mark. It can pick a biographical date; `date_text` shows what was matched. Entries given as "late fourteenth century" (120-123) have no year and are not counted pre-1450.
- Owner and inscription are regex extractions from Google Books OCR and are low confidence; `uncertain` lists missing or doubtful fields. Many entries name the owner only in prose; those are null here, not absent in Hudd. The full entry is in `text`.
- Entries 320 and 373 were not found in the text layer (no text). Entries 370-372 and 410-424 are group paragraphs, shared by the numbers in the group (`group_entry`). Nos. 409-424 are bale marks of 1750-51.
- 21 marks are flagged `ring_not_confirmed_removed`: the five seal-shaped marks (1, 5, 9, 13, 29) and shield-only marks (24-28) have no circle by design; 81, 169-172, 219, 259, 445, 467, 468, 478, 483 may still carry a ring arc.
- Hudd's list of mayors (PDF pages 248-250) maps mayors to mark numbers; it is not merged yet (follow-up).
- The earlier chart-based cut of nos. 34-78 from the Abbots Leigh gate image was superseded by the plate extraction.
