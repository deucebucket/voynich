# Dated alchemical signs (shapes only)

Reference shapes of alchemical signs with a dated source, split into pre-1450 and later. Built by `scripts99/990_build_alchemical_dated.py`
(`index.json` has id, sign, category, label as written and Berthelot's translation, source, folio/plate/page, date, `pre1450`, image URL, page URL, licence, box, note).
Data only: no comparison with any other manuscript. Meanings are the source's own labels (Berthelot's French translation of the Greek words next to each sign); nothing is guessed.
Run the script with `python3 -P` (needs numpy and OpenCV from the user site; `-I` hides them). Downloaded images are cached in `_raw/` and only read as data.

## Sources actually used
| Source | Object | Date | pre1450 | Licence | URL | Items |
|---|---|---|---|---|---|---|
| Berthelot, *Collection des anciens alchimistes grecs*, Introduction (Paris 1887), Planches I-III (figs 3-5, printed pp. 104, 108, 110) | Venice, Marc. gr. 299, ff. 6-7 | end 10th / start 11th c. (Berthelot) | yes | public domain, Internet Archive `collectiondesanc01bert` | https://archive.org/details/collectiondesanc01bert | 85 signs |
| same, fig. 15, 16, 19 (printed pp. 139-142) | Marc. gr. 299 apparatus drawings (ff. 194v, 106v) | same | yes | same | same | 3 (alembic x2, distillation apparatus x1) |
| same, fig. 17 (p. 141) | BnF gr. 2325, f. 84, tribikos | 13th c. | yes | same | same | 1 |
| same, Planches V-VI (figs 7-8, pp. 114, 116) | BnF gr. 2327, ff. 17r, 17v (copied 1478) | 1478 | no | same | same | 22 signs |
| same, fig. 37 (p. 161) | BnF gr. 2327 alembic drawings | 1478 | no | same | same | 2 |

Counts: 113 items (85 + 3 apparatus Marc. + 1 apparatus 2325 pre-1450; 22 signs + 2 apparatus 1478 later); pre1450 yes 89, partly 0, no 24. Marc. gr. 299 plates I-III give signs for each row of Berthelot's facing translation (pp. 105-106, 109, 111). The plates are
legible photoengravings; the plate rows are numbered, which lets the label be matched row by row. For BnF gr. 2327 the signs are inline in running text, so each crop is the sign next
to its Greek word, with the translation taken from Berthelot's line-by-line gloss (pp. 115, 117).

## How cut
Page image (IA `n<leaf>_w1600.jpg`, 2166 px wide) cached once; hand-chosen box per sign (defined in the 1624-px viewing scale and converted, native boxes in `index.json`);
background flattening, Otsu, 3x3 close, keep the components centred in the box and larger than 25% of the largest (10% for apparatus drawings, which have thin connected lines);
then `png/` (ink black on white), `svg/` (`scripts45/lib45.py`), `sheet.png` (contact sheet with id, sign, date). Symbol Lab files: `symbollab_set_pre1450.json`,
`symbollab_set_later.json` (svg_path relative to `data32/`; `data32/symbollab_sets.json` not edited).

## Caveats
- The Berthelot plates are 1887 reproductions ("photogravure", retraced facsimiles of lists written in the manuscripts), not the manuscripts. Hand-redrawing may have regularised shapes.
  Berthelot says some signs on the Marc. plates were added later (13th and 15th c.); the first sign of each row is the original one, his "second/more recent sign" entries were not cut. The pre1450 flag follows the manuscript date.
- The apparatus figures (fig. 15, 16, 17, 19) are Berthelot's own tracings (some reduced to 2/3), not photographs. fig. 19 is a later red-ink sketch in the Marc. manuscript. The fig. 37 crops (1478) may contain label text fragments and pieces of the neighbouring drawing.
- Identification depends on Berthelot's labels. In these Greek lists Jupiter (Zeus) is glossed electrum and the Hermes (mercury-like) sign is glossed tin ("Hermes stilbon kassiteros"); `sign` follows the gloss, not the later convention. The mercury sign (hydrargyros) is a crescent.
- Marc. Planche I row numbering and Planche III rows follow Berthelot's printed line numbers; the crop for each row is by position and was checked by eye on `sheet.png`.
- The Unicode alchemical block derives from 17th-18th c. tables; this set is meant to differ from it.
- Not all crops are equally clean: `p5_*` / `p6_*` crops come from running handwriting and may carry a stroke of a neighbouring letter.
- **Not covered**: distill (sign), precipitate, dissolve (solution), retort, and GUM have no sign in these Greek lists. Only apparatus drawings (alembic, distillation apparatus) are present. GUM: no gum sign found in any source used (Berthelot has "gomme" only inside recipes and a Ladanum entry on Pl. VII, no sign cut).
- Tin: the Marc. list has tin (and tin ore, filings, leaves, calcined) but its tin sign is the Mercury-looking one. No printed 17th-18th c. table was cut (see below), so the "later" tin/Jupiter forms are missing.

## Sources searched that gave nothing usable
- Wikimedia Commons file search "Alchemical signs table 1700s", "Valentini Museum Museorum alchemy signs": no results; "Chymie caracteres Encyclopedie planche": only whole-volume PDFs/DjVu.
- Wellcome catalogue API "alchemical symbols table", "chemical characters table of signs", "alchemical signs": found Ashby/Jackson 1799 (V0048137, new Lavoisier-style nomenclature, not alchemical signs) and the Goussier plate "Chymie, Laboratoire et Table des rapports" (L0002911, Diderot's Encyclopedie, 1762 approx): its table of signs has no labels on the plate, so no per-sign meaning could be assigned without the plate text; not used.
- Berthelot's Marc/2325/2327 lists contain no signs for distillation, sublimation (other than "aithalai" sublimed vapours), precipitation, dissolution or gum. No 14th-15th c. Latin sign table was located within the effort available (Wellcome/Gallica/e-codices not searched beyond the above).
