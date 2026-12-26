# Masons' marks and lodge grids (issues #188, #183, #181)

**Data only.** No Voynich matching, no meanings assigned. Built by `scripts32/321_masons_marks.py` (plate segmentation) and `scripts32/322_masons_build.py` (outputs, index, symbollab sets).

## Source

Franz Rziha, *Studien ueber Steinmetz-Zeichen*, published first in the *Mittheilungen der k.k. Central-Commission zur Erforschung und Erhaltung der Kunst- und historischen Denkmale*, N.F. vol. 7 (1881; plates 1-28) and vol. 9 (1883; plates 29-68), and as a book (Wien, k.k. Hof- und Staatsdruckerei, 1883). No separate scan of the book was found on archive.org, so the journal volumes are used: same text, same numbered plates. Scans: Internet Archive `mittheilungenns07kkze` and `mittheilungenns09kkze` (Getty Research Institute copies), downloaded without any access check. Licence: public domain (author died 1897, printed 1881/1883). The PDFs are not committed (`var/masons/`, gitignored); `322_masons_build.py` fetches them.

Rziha numbers the marks 1-1147 across 69 plates (Taf. 1-67 marks, Taf. 68 the 14 General-Schluessel, Taf. 69 a table of demonstrated master marks, not extracted). Plates that are not in the scans: Taf. 43 (the scan jumps 42 to 44). Taf. 69 is skipped (marks inside coats of arms).

## Layout

- `masons_marks/svg/<id>.svg` (1000x1000 em box, glyph fitted to 800x800 and centred, black fill, transparent) and `png/<id>.png` (128x128 RGBA, black on transparent), same box convention as the other data32 systems.
- `masons_marks/index.json`: `meta` (per-plate counts) and `items`. Per item: `id` (`rziha.tPP.NN` = plate, index on plate in reading order), `rziha_plate`, `rziha_printed_nr_ocr` (the printed mark number, read by tesseract, `null` if unreadable or inconsistent with the plate), `place` (building/place from the plate heading, as printed; mixed plates list every building), `date.text` (the style period Rziha gives; the plates carry no calendar dates), `pre1450`, `pre1450_basis`, `lodge_or_grid` (always `null`: Rziha assigns marks to keys only in the running text, and that assignment was not transcribed), `source_volume`, `source_page_pdf`, `source_url`, `licence`.
- `masons_grids/`: the 14 General-Schluessel of Taf. 68 (Quadratur I, Ia, Ib, Ic; Triangulatur II, IIa, IIb, IIc; Vierpass III, IIIa, IIIb, IIIc; Dreipass IV, IVa), same SVG/PNG layout (PNG 192 px), `index.json`.
- Both sets are appended to `data32/symbollab_sets.json` (`masons_marks`, `masons_grids`).

## Counts and dating

1136 marks from 66 plates, 14 grids. `pre1450`: **169 yes** (Romanesque Taf. 58-64, Byzantine Taf. 65, Roman/Pompeii/Samothrace Taf. 66-67: dated by the style period Rziha prints), **50 no** (Renaissance and late Renaissance, Taf. 52-57), **917 unverified** (the Gothic plates, Taf. 1-51). Gothic does not mean pre-1450: building campaigns for the cited churches run from the 13th to the 16th c. and the plate does not date individual marks, so no Gothic mark is claimed as pre-1450. A per-building date lookup (for example Prague St Veit begun 1344, Ulm Muenster begun 1377, the Vienna pulpit of c. 1510) would split these further; it was not done here. The grids are Rziha's own 19th-c. theory of lodge geometry; `pre1450` is `unverified` for all of them.

## Known limitations (automatic extraction)

- Marks are cut from the plate by thresholding and clustering; verify any individual mark against the plate (`source_page_pdf` in the scan). About 1136 of an estimated 1180 marks on the covered plates were recovered. Misses: marks fused to dark construction circles on the early plates (e.g. Taf. 19 first row), a few marks inside coats of arms (Taf. 1, 6), and pale thin marks. Disconnected parts (dashed marks) are merged by proximity; marks fully inside a neighbour's 90 px halo may merge.
- Plates 1-28 carry faint construction circles; a morphological opening strips them, which also thins some marks slightly.
- Fine dots (below about 12 px) are dropped.
- Taf. 52-57 hold only 5-7 marks per plate (few marks there, not missing ones).
- Mixed plates (for example Taf. 19, 20, 45) list several buildings in `place`; sub-headings inside a plate are not split per mark.
- The grids Ic, IIIb, IIIc, IV and IVa are very pale on the scan; their outlines are noisy.
- The 1147 demonstration marks in the text are Rziha's selection, not a census of any lodge.
