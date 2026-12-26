> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 64 preregistration: zodiac wheel figures, attributes against position (issues #109, #124)

Written and merged before any figure attribute is tagged and before any statistic is computed. No meaning is assigned to any figure, star, colour, label or glyph. "Structured" below means only that an attribute's placement differs from the stated nulls.

Disclosure: before writing this, the author looked at downscaled views of f70v2 (Pisces) and f70v1 (dark Aries), at the round-56 object counts by page (tubs are listed on 70v-part, 70v-part-2, f71r and 71v-and-72r, none on 72v and f73), and at the issue #109 comment that tubs come first in book order. The seasonal-trend test (T6) is therefore not blind to the direction of the effect; it is reported with that caveat and is outside the primary family.

## Owner's words (verbatim, issue #109)

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

## Material

- Page images: `library/manuscripts/voynich/source/0127-70v-part.jpg` to `0134-f73v.jpg` (the images the workshop serves). Panels and signs (month names from `data24/later_writings.json`): f70v2 Pisces (0127), f70v1 dark Aries (0128), f71r light Aries (0129), f71v light Taurus, f72r1 dark Taurus, f72r2 Gemini, f72r3 Cancer (all 0130), f72v3 Leo, f72v2 Virgo, f72v1 Libra (0131 and 0132; which panel sits on which image is read from the month names and the ZL label counts before tagging), f73r Scorpio (0133), f73v Sagittarius (0134). Book order is the order just given (Pisces first). Wheel centres: round 39 (`results39/wheels.json`), refitted where the round-39 entry has no rings (centre of the ring circles fitted by eye on the image). Note: round 39 named the 0127 wheel `f70v1` and the 0128 wheel `f70v2`; the images show Pisces on 0127 and Aries on 0128, and this round uses the image content.
- Objects: `data56/objects/index.json`, zodiac section (264 held stars with `subtype` star, 67 containers, 23 worn items; holder boxes).
- Labels: ZL transliteration `ledger/sources/voynich_nu_transliterations/ZL3b-n.txt`, loci of type `Lz` on the 12 panels (299 labels, each with a clock position `<!hh:mm>`); ring membership of labels from the ZL locus groups (a new group starts at each `@Lz` locus).
- Paint: the round-24 pigment classifier (`scripts24/paintlib24.py`, `classify`).

## 1. Figure records

**Inventory.** A figure is a drawn human (or human-like) figure in a ring of one of the 12 panels. The central medallions (animals, the central figures of f72v1-3, f73r, f73v, the paired figures of Gemini) are excluded. Candidate figure positions are the round-56 holder boxes of held stars, plus round-56 container and worn-item boxes, merged when their centres are within 0.04 page heights. Each panel gets an overlay sheet with numbered candidates; missing figures are added by eye (box drawn on the image) and duplicates removed, and every addition and removal is listed in `results64/inventory_edits.json`. This is done before any attribute is tagged.

**Geometry (automatic).** Figure centre = centre of the figure box. Angle = clockwise from 12 o'clock about the wheel centre, degrees. Radius / outer ring radius. Ring = 1-D clustering of figure radii within the panel (gaps), named inner / middle / outer by radius; the number of rings is checked against the ZL label groups. Position index = rank by angle within the ring (circular sequence).

**Attributes (by eye, from per-figure crops, one pass by the author).** Each figure crop is rotated so that the figure's head is up and shown at full resolution with a margin. Vocabulary, fixed now:

| attribute | values | binary used in tests |
|---|---|---|
| clothing | `nude`, `clothed` (a garment covers the torso), `unclear` | nude vs clothed (unclear dropped) |
| container | `none`, `tub` (a barrel, tub, bucket or jar the figure stands or rises in), `other` | tub vs none |
| headwear | `none`, `cap` (cap, hat, hood, head-cloth), `crown`, `band` (beaded or plain band), `unclear` | any headwear vs none |
| star link | `hand` (star held in the hand), `line` (star on a line or string from the hand), `free` (star near the figure, not connected), `none` | hand vs line |
| hand | `viewer-left`, `viewer-right`, `both`, `none`, `unclear` (side of the figure's own image, as seen by the viewer, that holds or connects to the star) | left vs right |
| posture | `upright` (head points away from the wheel centre), `inverted` (head points to the centre), `sideways` | upright vs inverted |

Expression (e.g. [project hypothesis, see Research Questions in the ledger]) is not tagged: at these resolutions a face is a few strokes, and a blind second pass would not be meaningful. It is reported as a limit.

**Star colour (automatic).** Each figure's star box (round-56 box, or drawn by eye where round 56 has no star) is classified pixel by pixel with `paintlib24.classify`. Fill classes: `yellow` if yellow_ochre pixels are at least 15% of the non-vellum pixels in the box, `green` if green pixels are at least 15% (and more than yellow), `other` if another pigment is, else `none`. The 15% cut is fixed now; the share distribution is reported, and a sensitivity run uses 5% and 30%. Binary: yellow vs not yellow.

**Label.** Each figure is linked to one ZL `Lz` label of its ring: labels and figures are both ordered by clock angle; the assignment is the cyclic shift of the label sequence onto the figure sequence that minimises the summed absolute angle difference (labels at clock positions, 1 hour = 30 degrees). Rings whose label and figure counts differ get a minimum-cost matching that keeps order (dynamic programming over the circular sequence); unmatched figures or labels are listed. A link with an angle difference above 25 degrees is flagged and dropped from the label tests.

**Blind second pass.** A fresh agent session, not told the hypothesis, the page, the ring or the position, tags a random 20% of the figures (seed 6401) from the same rotated crops, shown in random order with random 4-letter codes on neutral tiles, using the vocabulary table above in neutral wording. Cohen's kappa per attribute (on the binary forms and on the full values) is reported. An attribute with kappa below 0.4 is flagged unreliable, and a positive test result that depends on it is not claimed; 0.4 to 0.6 is reported as moderate. The pass-1 tags are the ones the tests use. No tag is changed after a statistic has been seen.

## 2. Tests

Binary attributes (section 1): nude, tub, headwear, star yellow, star hand-vs-line, hand left-vs-right, posture. An attribute enters a test only if it has at least 10 figures in each of its two values over the panels used.

**T1 runs (clustering around the ring).** For each ring, the circular number of runs of the attribute (figures with the attribute missing are skipped, the sequence closes up). Statistic: total runs over all rings with both values present. Null: permute the attribute within each ring, 10,000 draws. One-sided lower p (fewer runs = clustered).

**T2 autocorrelation at lag 3 and lag 10 (decan step).** For each ring with at least 2k+1 figures, the circular lag-k agreement: mean over i of [x_i = x_(i+k)]. Statistic: figure-weighted mean over rings. Lag 3 uses all rings with 7 or more figures; lag 10 uses rings with 21 or more figures and, separately, the panel sequence (section T3). Null: within-ring permutation (10,000). One-sided upper p (more agreement than chance). A decan period would show as high lag-10 agreement with low lag-3 runs.

**T3 decan blocks.** Panel sequence: the panel's rings concatenated from outer to inner, each ring read clockwise starting from the figure linked to the ring's first ZL label (the transcriber's start), giving one sequence per panel. The two 15-figure Aries panels (f70v1 + f71r) and the two Taurus panels (f71v + f72r1) are each concatenated into one 30-figure sign sequence (dark first, as in book order). For each sign sequence of length n >= 24, cut into three consecutive blocks of floor(n/3) (remainder in the last block). Statistic: sum over signs of the chi-square of attribute counts across the three blocks. Two nulls, 10,000 draws each: (a) within-sign permutation; (b) ring rotation: each ring is rotated by a uniform random number of positions before concatenation (keeps every ring's own sequence, moves where the blocks fall). A start-free variant takes, for each sign, the maximum chi-square over all n cut points of the circular sign sequence, with null (a) recomputing the same maximum.

**T4 attribute vs ring.** For panels with two or more rings: chi-square of attribute by ring, summed over panels. Null: ring labels permuted within panel (10,000). Upper p. Also reported: the pooled inner vs outer proportions.

**T5 attribute vs sign property.** Unit: the 10 signs (Aries and Taurus each pooling their two panels). For each sign, the proportion with the attribute. Properties, as assigned in medieval astrology:
- element by triplicity: fire (Aries, Leo, Sagittarius), earth (Taurus, Virgo), air (Gemini, Libra), water (Cancer, Scorpio, Pisces);
- masculine (Aries, Gemini, Leo, Libra, Sagittarius) vs feminine (Taurus, Cancer, Virgo, Scorpio, Pisces);
- day/night house: the diurnal houses of the planets are the masculine signs and the nocturnal houses the feminine ones (Leo the Sun's, Cancer the Moon's), so this property is identical to masculine/feminine on these 10 signs and is not tested twice; instead the third property is Ptolemy's solar half (Leo to Capricorn: Leo, Virgo, Libra, Scorpio, Sagittarius) vs lunar half (Aquarius to Cancer: Pisces, Aries, Taurus, Gemini, Cancer).
Sources: Ptolemy, Tetrabiblos I.12 (masculine and feminine signs), I.17 (houses; solar and lunar semicircles), I.18 (triangles), trans. F. E. Robbins, Loeb 1940; Alcabitius (al-Qabisi), Introduction to Astrology (Introductorius), Differentia I (signs: masculine/feminine, diurnal/nocturnal, triplicities with their elements), ed. and trans. C. Burnett, K. Yamamoto, M. Yano, London: Warburg Institute 2004. These assignments agree across the two sources for these signs.
Statistics: for the two-valued properties, the difference in mean sign proportion between the groups; for element, the between-group variance of sign proportions (4 groups). Null: permute the property labels over the 10 signs, exact (all distinct assignments). Two-sided.

**T6 seasonal trend (the project owner's comment; not blind, outside the family).** Spearman correlation between book order (1 to 10 signs) and the sign proportion, for each attribute; null: exact permutation of sign order.

**T7 labels vs attributes.**
- (a) o-prefix (round 36/43: zodiac labels starting with `o`, mostly `ot`/`ok`): 2 x 2 of label starts with `o` vs attribute, pooled; statistic: the log odds ratio summed as a Mantel-Haenszel estimate over panels. Null: labels permuted among linked figures within the panel (10,000).
- (b) shared prefix: over all pairs of linked figures on the same panel, the rate at which two labels share their first two glyphs (round-10 EVA tokenisation, `ch`, `sh`, gallows clusters as one glyph) among same-attribute pairs minus among different-attribute pairs. Same null.
- (c) issue #109 test 3, exploratory: for the label word types that occur on two or more panels, the circular spread of their normalised ring positions (index / ring size), against labels rotated per ring (10,000).

**Family and decision.** Primary family: T1, T2 (lag 3, lag 10 rings), T3 (null b) and T4 for each attribute with enough figures, and T5 (3 properties) for nude, tub, headwear and star yellow, and T7a, T7b for the same four attributes. Holm at 0.05 over the family. An attribute is called **position-structured** if a T1, T2 or T3 test passes Holm with kappa >= 0.4 for that attribute and its positive control (section 3) was detected. **Ring-structured** if T4 passes. **Sign-property-linked** if T5 passes. A label link needs T7a or T7b to pass. T3 null (a), the start-free variant, the T2 panel-sequence lag 10, T6 and T7c are secondary (no Holm).

## 3. Controls

- **Positive (planted decan period).** Simulated wheels with the observed panel structure (same rings, same ring sizes, same missing values) and each attribute's observed overall rate p. In each sign sequence, one block of 10 consecutive positions (random start, cyclic) gets rate p + d/2 and the other positions p - d/2 (clipped to [0.02, 0.98]). d = 0.2, 0.4, 0.6; 200 replicates each, 2,000 null draws each. Reported: detection rate at p < 0.05 for T1, T2 lag 10, T3 (both nulls) and T3 start-free. The main requirement: T3 (null b) or T3 start-free must detect d = 0.6 in at least 80% of replicates for an attribute's null result to be called informative. A planted lag-3 alternation (every third figure) is also simulated for T2 lag 3.
- **Positive (planted ring effect).** Outer ring rate p + d/2, inner p - d/2, d = 0.4; detection rate of T4 over 200 replicates.
- **Negative.** The observed attributes shuffled within ring (100 replicates, 2,000 null draws): false-positive rate at p < 0.05 for each test; must be at most 0.10, else the test is reported as miscalibrated.
- Natural-text controls (Bede, Dante, encrypted Latin, Timm generator, shuffled Voynich) do not apply to figure attributes. For T7 the own-shuffle (labels permuted within panel) is the required null; its 30-seed summary (mean, sd, z, ratio) is reported.

## 4. Outputs

`scripts64/640_inventory.py` (candidates, geometry, overlays, crops), `641_blind.py` (blind sheets and parsing, kappa), `642_starcolour.py`, `643_labels.py` (label linking), `644_tests.py` (T1 to T7, controls), `645_figs.py` (`results64/wheels.png`). Tags: `data64/figures_pass1.json` (by-eye tags), `results64/figures.json` (merged per-figure records), `results64/kappa.json`, `results64/tests.json`, `results64/controls.json`. Report `scripts64/REPORT64_ZODIAC_FIGURES.md`, verdict first.

## Limits stated in advance

- One tagger for pass 1 (an agent reading the images), and one agent for the 20% blind pass; neither is a human expert.
- Figure boxes and the inventory edits are made by eye. The paint classifier is calibrated on whole pages, not on small stars; a star painted lightly may read as `none`.
- Only 10 signs exist (Capricorn and Aquarius are missing), so T5 has at most 10 units and limited power; with 10 signs, the smallest attainable two-sided p for a 5 vs 5 split is 2/252 = 0.008.
- Book order, sign order and gathering order are confounded: a seasonal trend, a change of painter and a change of quire cannot be told apart by T6.
- Label links depend on ZL clock positions (half-hour steps, 15 degrees), which are coarse for 20-figure rings (18 degrees per figure).
