# watermarks_briquet_1350_1450: paper watermarks dated 1350-1450 (Briquet 1907)

Round 101 part C (#183, #181). Data only: no Voynich matching, no meanings.

## Source

C.-M. Briquet, *Les filigranes. Dictionnaire historique des marques du papier dès leur apparition vers 1282
jusqu'en 1600* (Geneva: A. Jullien, 1907), 4 vols. Each volume holds the dictionary text for its letters
followed by the facsimile plates.

- Scans: archive.org `BriquetLesFiligranes1` (A-Ch), `BriquetLesFiligranes2` (Ci-K), `BriquetLesFiligranes3`
  (L-O), `BriquetLesFiligranes4` (P-Z): Google scans uploaded by ARLIMA, licence Public Domain Mark 1.0. Plate
  pages are 600 dpi bitonal images inside the PDFs; `url` links use `/page/n<PDF page - 1>` (checked against
  the page images).
- Each dictionary entry gives the facsimile number, sheet size, the place and year of the dated archive
  document in which Briquet found the paper, the archive reference, and usually a "Var. ident." list (identical
  marks in other dated documents), "Var. simil." (similar marks) and "Voy." (other repertories).

## Licence

Public domain: published 1907, Charles-Moïse Briquet died 1918. Scan marked Public Domain Mark 1.0 on
archive.org. The SVGs are tracings of the facsimiles.

## Selection rule

1. All 14,539 entries the OCR text layer yields (1010b) were parsed; years were split into main attestation,
   "Var. ident.", "Var. simil." and "Voy." (archive call numbers such as "B. 1394" are not years).
2. Eligible: at least one year in the main attestation, and **every** year of the main attestation and of
   "Var. ident." in 1350-1450; next entry also parsed, text < 600 chars, no damaged year token (2,288 eligible in
   the 42 motif classes listed in `scripts101/1010d_briquet_select.py`).
3. Second OCR: each eligible entry was re-read with tesseract from the page image; only entries whose main +
   "Var. ident." year set is identical in both OCRs were used (1,526).
4. Per running-head motif class up to 8 entries spread evenly over the class (numpy linspace), replaced by the
   nearest agreeing entry when the plate cut failed.
5. Eye check of every kept tracing; 6 rejected (see `eye_check.json`).

`date_start`/`date_end` = earliest/latest year of main + "Var. ident."; `date_basis` "paper dated in archive
documents (Briquet no. N)"; `date_confidence` high. "Var. simil." and "Voy." years are kept in `index.json`
(not used). An eye check of 8 entries on the page images (nos. 405, 3362, 5636, 7470, 9024, 10505, 12180,
13302) matched the recorded years in every case.

## Counts

| | count |
|---|---|
| marks | 251 |
| verified | 251 |
| pre1450 yes | 249 |
| pre1450 no (dated 1450 only: nos. 5636, 13302) | 2 |
| pre1450 unknown | 0 |
| date range | 1350-1450 |
| running-head classes | 37 |

## How the SVGs were made

`scripts101/1010f_briquet_cut.py` with `briquet_seg.py` and `plate101.py`: plate page found from its running
head range (1010c); the printed numbers under the facsimiles OCR'd with tesseract (digits) and checked against
the page range; free-standing chain lines, Briquet's laid-line scale (a vertical stroke with short ticks) and
vertical stacks of small dashes removed; the rest grouped by dilation and given to the number below it;
OpenCV contours + approxPolyDP, one evenodd path, viewBox in source pixels.

Verification: contact sheets with the plate crop (including the printed number) beside the SVG rasterised
back, all 257 cut marks viewed. Rejected: 2730 and 5136 (neighbouring facsimile in the tracing), 6809 (digits
of the neighbouring number), 10639 (mark lost), 11873 and 11874 (plate page out of number order; 11874 is
printed 11374 on its plate, so head and label OCR misread 3 as 8).

## Caveats

- Chain lines that touch or cross a mark are kept as Briquet drew them. For 28 marks the laid-line scale stayed
  attached (flag `laid_line_scale_in_tracing`), for 6 a small dash residue (flag
  `small_scale_or_dash_residue_in_tracing`).
- Motif: Briquet's text pages give the motif only in the running head, and the OCR does not reliably catch the
  section headings inside a page, so a mark near a section boundary can sit under the neighbouring motif's
  running head (e.g. 13850 is under "Serpent" but the text heading above it reads "Singe"). The item name
  therefore gives no motif; the tag `running head: X` is the page-level motif used for selection, not a
  classification of the drawing.
- Classes with no usable entries: Cheval, Chien, Raisin, Tête de Cheval, Tête humaine (plates not found or
  the IA vol. 4 scan ends at plate no. ~14186; later numbers have no plates in this scan). Several classes have
  fewer than 8 because the plate cut failed for most candidates.
- Entry text in `index.json` is OCR (both versions kept), not a transcription.
