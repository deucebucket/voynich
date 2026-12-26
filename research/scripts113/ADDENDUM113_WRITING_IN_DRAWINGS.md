> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 113 addendum A (exploratory, dated 2026-11-22): glyph-like marks inside drawn objects

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger].

**Status.** Exploratory addendum to round 113, written and merged before any candidate is detected, any null is run and any flagged spot is looked at. It uses round 113's page accounting and drawn-object catalogue as they stand at the final run. It is labelled exploratory: its result can suggest a test, not settle one. Geometry only: no reading, no meaning, no identification of any mark as a letter of any language. A "matched glyph type" is the nearest font v3 shape, nothing more.

**Known before this file (disclosure).** The author has seen round-113 object outlines on f3v and the unpainted f11v (development checks), and the stroke statistics fields of the accounting files. No mark inside any drawing has been examined for writing.

## History (to be verified from open sources in the report)

- W. R. Newbold (1921) claimed that the visible characters hide a microscopic shorthand in their pen strokes.
- J. M. Manly (1931, Speculum 6) showed that these "microscopic" marks are cracks in the dried ink.

Each is marked in the report as *verified* (primary or full text read, URL given) or *reported* (secondary source only). This addendum looks at whole marks at the size of the text (about one x-height), not at sub-stroke texture, so it does not reopen Newbold's claim.

## Detector (fixed here)

Working frame 0.5x, as in round 113. p = the page's line pitch, w = its text stroke width (round 113 accounting).

- **Where.** Inside every object, part and small object of `data113/objects.json`, on its mask, eroded by 3 px so that the outline itself is excluded.
- **Which ink.** Dark ink pixels (round 113 pass-2 class `label_text`, `drawing_ink` or `unaccounted` with a dark mark). Pixels of class `text` (owned by a ZL paragraph line) are excluded and reported separately as "known text crossing the drawing".
- **Candidate component.** A connected ink component (8-connected) inside that region that:
  - is not connected to the object's largest ink component (the outline/vein network);
  - has a bounding-box height between 0.25 p and 1.6 p, and a width of at most 2.0 p;
  - has a median stroke width between 0.6 w and 1.6 w;
  - has a skeleton length of at most 3 p and at least 0.3 p.
- **Glyph match.** Every glyph of font v3 (`results95/font_v3/fonts/VoynichWorkshop`, unified family) is rendered at the page's x-height and binarised. The component and each glyph are scaled to the same height, centred on a 48 x 48 canvas, and compared by symmetric chamfer distance d (mean distance between skeleton points, in canvas pixels). The match is the glyph with the least d.
- **Calibration (the flag rule).** On the same page, 200 components of class `text` (seeded) give the distribution of d for real writing. A candidate is **flagged** if its d is at most the 80th percentile of that distribution. Its confidence is 1 minus its percentile in the text distribution, so 1 means it matches as well as the best-matching real text. Pages with fewer than 50 text components use the book-wide distribution.

## Nulls and positive control

- **Null (a), medieval herbals.** Three illustrated herbals dated before 1500 with openly licensed images (shelfmarks, dates and licences recorded in `ledger/sources/herbals113/manifest.json`), 6 pages each. On each page, drawing-only boxes and one text box are set by eye **before** the detector runs, and recorded. p and w come from the text box: p is the median component-row spacing and w the median stroke width there. The same detector and the same Voynich font are applied. Expected: few or no flags per unit drawing area.
- **Null (b), shuffled Voynich drawings.** In every Voynich object, text and label pixels are removed. Then 1-p-square windows are placed at random on the remaining drawing ink (seed 113; as many windows as the object has candidates, at least 5). The cut-out fragments are run through the same component rules and glyph match. The flag rate per window estimates how often vein, hatching and outline fragments pass as glyphs.
- **Positive control.** On 40 leaf-type or plant-type objects (seeded), 5 font v3 glyphs are rendered at the page's x-height. Each uses the page's ink colour, the page's text stroke width and a 0.7 px blur, and is planted fully inside the mask, at least 2 w from any ink. The page crop is reclassified (round 113 classifier) and the detector rerun. Target: recall of planted glyphs (flagged) >= 0.8. If it fails, the Voynich counts are reported as not certified.

## Outputs

- `data113/writing_in_drawings.json`, with per object:
  - candidate count and flagged count;
  - for each flag: its box, its crop (`var/r113/writing_crops/`), the matched glyph, d, the confidence, and the object type.
- Book rates: flags per object type, and flags per 10^5 px of object area, against nulls (a) and (b).
- Dashboard:
  - a Groups set `r113-writing-in-drawings`, one group per object type, with the highest-confidence flags (up to 120 each, with crops);
  - an Explore check task "Is this writing?" over the flagged spots, answered yes / no / unclear.

## By-eye precision

At least 80 flagged spots (seed 113; stratified by object type, and when there are more than 80, the 80 are drawn uniformly) get two blind passes. Each pass sees a crop with the spot ringed and is asked: "Is the ringed mark a written character (a letter-like mark) rather than part of the drawing (outline, vein, hatching, root hair) or a stain?" The answers are yes / no / unclear. The report gives precision = yes / (yes + no) of the adjudicated answers, with a Wilson interval, and Cohen's kappa between the passes.

No threshold is tuned after any flagged spot is seen.
