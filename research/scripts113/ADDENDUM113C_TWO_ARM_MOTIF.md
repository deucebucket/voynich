> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 113 addendum C (exploratory, dated 2026-11-22): census of the "two-armed curl on a base" motif

the project owner (verbatim): [project hypothesis, see Research Questions in the ledger]

**The motif.** A base, with two arms rising from it that spread apart and curl at their tips (V / π / Y), as the project owner sees it in:
- the f1r red paragraph marks (round 35 G6, @252/@253; round 26 templates A_top_V and B_low_V);
- Lavinde 1379 key 13 "π" turned over (round 100, pair Pi2);
- the f2r root centre turned upside down (addendum B, amendment B-1);
- a plant top / Y-shaped sprig drawn beside text, in his crop `images/31.webp` (folio not known; it is found here by matching);
- the X/Y merchant-mark motif (round 100).

**Status.** Exploratory addendum, written and merged before any shape has been scored against the motif and before the sprig has been located. Shape and placement only: no meanings, no claim of a shared origin. Every count is set against the dated-herbal null.

**Known before this file (disclosure).** The author has seen the coordinator's comparison sheet (five examples) and the project owner's crop (an inverted view of a Y/V sprig with text beneath, and a lower V-like mark). No census has been run.

## Template family (fixed here)

Synthetic skeletons, drawn as polylines and then placed like every other shape on a 48-px-high canvas (addendum B):
- **Base:** a straight stem of length b times the arm length, with b in {0, 0.5, 1}.
- **Arms:** two arms leave the top of the base at ±α from the base's axis, with α in {15, 30, 45, 60}°. Arm lengths are 1 and r, with r in {1, 0.7}.
- **Curls:** each arm ends in a curl turning by φ in {0, 90, 180, 270}°. φ = 0 is a plain V or Y.
- **Curl direction:** outward (away from the other arm) or inward. These are two sub-families, counted separately.
- **Size:** 3 x 4 x 2 x 4 x 2 = 192 templates.

**Transforms.** The 8 rotations and mirrorings of addendum B are applied to the candidate. The best transform gives the motif's orientation: `rot0` means the arms point up, as a Y; `rot180` means the arms point down, as an upside-down V.

**Score.** s is the least symmetric chamfer distance over templates and transforms. Both shapes are placed on the same canvas width, the wider of the two.

**Threshold (positive control).** 500 jittered synthetic motifs are drawn:
- parameters uniform within the family's ranges (continuous, not only the grid);
- smooth random displacement up to 6 % of the height;
- stroke width varied;
- a random transform.

T is set at the 90th percentile of their scores. As a false-alarm check, 500 synthetic non-motif shapes (random smooth curves with 1, 3 or 4 branches) are scored, and their share at or below T is reported. A shape is a **hit** if s ≤ T.

## Sources searched

- **V (Voynich drawn objects).**
  - Every object, part and small object of `data113/objects.json`, whole.
  - The top and bottom zones (25 % of the height) of every plant object, giving its roots and its tops.
  - The shape is drawing ink plus paint, closed 5 px, with text removed (B-1).
- **R (Voynich red marks).** The data56 `red_mark` and `coloured_mark` entries (their boxes) and the round 26 f1r red-mark templates and their book-wide matches with score ≥ 0.5. The shape is the round 113 marked pixels in the box.
- **G (glyph inventory).** Every font v3 glyph (130).
- **D (dated period sets).**
  - Cipher alphabets 1379-1450, including Lavinde 1379 (data101);
  - Briquet watermarks 1350-1450 (data101);
  - Homeyer house marks (data101);
  - Bristol merchant marks (data31).
  - Each is rasterised from its repository SVG or PNG.
- **H (null, dated herbals).** The root and top zones of plants in the three pre-1500 herbals of addendum A (`ledger/sources/herbals113/manifest.json`). Their boxes are set by eye before any scoring and recorded in `data113/herbal_boxes.json`. The shape uses the marked-pixel rule.

## Reported

- Hits and hit share per source and sub-family.
- For V: hits by object type and zone (root / top / whole), by section and by page, and the orientation distribution of the hits per zone (for example: do root hits come out mostly as `rot180`?).
- **Over-representation.** Voynich plant root and top zones against herbal root and top zones:
  - the share of zones with a hit, by Fisher's exact test (one-sided, Voynich greater);
  - the hit rate per 1,000 px of skeleton length, as a Poisson rate ratio with a 95 % CI. This is "matched drawing density".
  - Exploratory. Called "over-represented" only if p < 0.01 and the rate-ratio CI excludes 1.
- **The named examples.** The f1r red V marks, Lavinde π, the f2r root centre and the project owner's sprig: their s, their best template and transform, and whether each is a hit.
- **The project owner's sprig.** Located by normalised cross-correlation of his crop, negated back from the inverted view, against every page at several scales. The top match is checked by eye.
- **Dashboard.** A contact sheet as the Groups set `r113-two-arm-motif`: one group per source (V roots, V tops, V other, R, G, D, H), up to 120 members each, the lowest s first.

Nothing is tuned after any census result is seen.
