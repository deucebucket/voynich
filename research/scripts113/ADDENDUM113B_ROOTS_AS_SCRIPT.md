> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 113 addendum B (exploratory, dated 2026-11-22): do drawn roots look like script once turned?

The project owner (verbatim), on his photo of a root shown in the workshop's inverted view: [project hypothesis, see Research Questions in the ledger]. Turned 180°, the root's curls look to him like a run of Voynich-like letter forms (loops and hooked stems along a baseline).

**Status.** Exploratory addendum, written and merged before any root has been compared with any word, any null has been run, and the root in the photo has been located. Geometry only. A "best-matching word" is a nearest shape under the stated freedoms, not a reading. The lesson of Newbold (1921; section on history in addendum A) is that enough freedom finds letters in any marks. The nulls below exist for that reason, and the result is read only against them.

**Known before this file (disclosure).** The author has seen the project owner's photo and the coordinator's cut-out (`root_flip.png`): an unpainted root with four arms ending in curls and hooks, a stem from above, and text on the left above it. The folio is not known. Round 113 object outlines were seen on f3v (root segments) and f11v.

## Objects

- **Voynich roots (primary).** Every round-113 part typed `root`, plus the root zone of every `plant` object, defined as the lowest 25 % of its polygon's height, clipped to the polygon.
- **Other drawn objects (secondary).** Every other object and part of the same size class (box height between 1 and 12 line pitches).
- **Ink.** Pass-2 dark ink pixels of class `drawing_ink`, `label_text` or `unaccounted`, inside the region. Pixels of class `text` are removed.

## Representation and metric

- **Representation.** The ink mask is skeletonised, cropped to its box, and scaled (aspect kept) so that its height is 48 px. If it is then wider than 192 px, it is scaled to fit 192 px wide instead. It is placed at the left of a 48 x 192 canvas.
- **Transforms.** Eight: rotation by 0, 90, 180 or 270°, each with and without mirroring. Each is applied before scaling.
- **Metric d.** The symmetric chamfer distance between skeleton points, in canvas pixels. A word reference is placed the same way.
  - A root may match any contiguous horizontal window of a reference line image (word or run of words).
  - The window must be as wide as the root, slid in 4 px steps. This is the "cut the sides off" freedom.
- **Score.** An object's score is the least d over the 8 transforms, all references and all windows. Its best match is recorded: reference, transform and window.

## Script references

1. **Font v3 words.** The 1,000 most frequent ZL word types (corpus 10b), rendered with font v3 (unified family) as single lines.
2. **Real ink.** 400 line segments of real Voynich text ink, cut from stroketrace v2 text strokes of 40 pages (seed 113). Each segment is one line, 6 pitches long, and is rendered from the strokes with their widths.

## Nulls (the same freedoms and the same metric)

- **N1, random drawn strokes.** For every Voynich root, 5 windows of the same box size are placed at random (seed 113) on non-root drawing ink of other objects: leaves, stems, figures, tubs. Text is removed first.
- **N2, herbal roots.** Root regions of plants in the three pre-1500 herbals of addendum A (open images; manuscripts, shelfmarks and licences in `ledger/sources/herbals113/manifest.json`). The root boxes are set by eye **before** any comparison is run, and recorded. Ink comes from the round 113 dark-mark rule on each herbal crop.
- **Positive control P.** 40 synthetic "script roots": real-ink text segments (6 pitches, from pages not used as references) joined to a vertical stem stroke at a random point. Each is turned by a random one of the 8 transforms. Target: the median P score is below the 10th percentile of N1.

## Questions and reading rule

1. **Do Voynich roots match script better than herbal roots (N2) and random drawn strokes (N1)?**
   - Tested by a one-sided Mann-Whitney U on scores (lower = closer to script), each against each null.
   - Reported: the effect size, as the probability that a random Voynich root scores below a random null item.
   - A "yes" needs both comparisons at p < 0.01, with an effect probability of at least 0.65, **and** P passing.
   - Otherwise: "not distinguishable from the nulls".
2. **The project owner's root.**
   - Located by matching his photo against all root regions. The photo is auto-oriented, the inverted view is undone (the photo is negated), the region of the root below the stem is cut by eye, and it is compared under the same 8 transforms with the same metric. The top match is checked by eye against the page.
   - Reported: folio, object id, its score, its best-matching reference (word, transform), its percentile among Voynich roots, and its percentile within N1 and within N2.
3. **Secondary.** The same score distribution for every other object type, against N1.

Nothing is tuned after any comparison is seen.

## Amendment B-1 (dated 2026-11-22, before any comparison was run)

**Named case.** the project owner identified the root: f2r (`0005-f2r.jpg`), the red root at the bottom of the page.
- **Whole:** box x 1130-1950, y 3220-3640 (full-size pixels, the project owner's region).
- **Centre only:** the project owner's second photo marks the two outer curls to be cut, keeping the two hooked stems that rise from the bar when the root is upside down. The box, set by eye before scoring, is x 1380-1780, y 3300-3630.
- Both are scored under all 8 transforms and under the 4 he named (0° and 180°, each plain and mirrored), against the same references and nulls.
- The photo-matching step of question 2 is not needed and is not run.

**Region mask.** Drawn roots are often painted bands with an ink outline (f2r: red paint). The "dark ink" rule above would keep only the two outlines of each band. So, for every item (Voynich roots, other objects, N1 windows, N2 herbal roots, the named case), the shape is the drawing mask: drawing ink plus paint pixels (Voynich: classes `drawing_ink` and `paint:*`; herbals: the round 113 marked-pixel rule, dark or chromatic), closed with a 5 px disc, text removed. The skeleton of that mask is the band's centreline. The script references stay ink.
