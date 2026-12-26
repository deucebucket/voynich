> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 60 preregistration: do neighbouring figures' objects add up to a merchant's mark? (issues #181, #109)

Written and merged before any blind label is made and before any pairing statistic is computed. No meaning is assigned to any object, mark or glyph. A "match" means that two part sets or two traced shapes agree under the rules below. It does not mean that a mark was intended.

## Owner's words (verbatim)

the project owner: [project hypothesis, see Research Questions in the ledger]

Context: on f76v one woman holds a sprig (`data56` entry `f76v_05`) and the woman below her holds a red two-lobed, lyre-like object (`f76v_06`). The project owner read Hudd merchant mark 93 (`data31/merchant_marks/marks/93.png`, a B with a feathered arrow), turned sideways, as a lyre plus wheat.

## Why a new round

The round-56 catalogue (`data56/objects/`, PR #259) tags 1,058 drawn objects with round-41 mark parts. Two problems stop those tags from being used for a test. The labellers knew the hypothesis, and the "neighbour" relation was decided differently on different pages (eye lists from the cataloguers, plus a holder-gap rule). This round fixes both before any test is run.

## Material

- Objects: `data56/objects/index.json` entries with `type` in {`held_object`, `worn_item`, `container`}, excluding `subtype == "star"` (the zodiac stars; README count 265 held stars, 264 carry the subtype `star`, and those are excluded; the stars get a separate analysis). That leaves 357 objects: 195 containers, 130 worn items, 32 held objects. Their crops are `data56/objects/crops/<id>.png`.
- Marks: the Hudd marks labelled in round 41 (`results41/labels.json`, pass 1; 241 pre-1450 and 150 later, 391 marks). The shape variant uses all 488 Hudd traces (`data31/merchant_marks/marks/<n>.svg`).

## 1. Neighbour rule (one rule for every page)

- Object position = centre of the object's box in full-resolution pixels (`bbox_px`). Distances are divided by the width of the page image, so the unit is "page widths" (for foldout spreads the unit is the spread image's width; reported as a limit).
- Two objects have the **same holder** if both have a `holder_bbox` and the two holder boxes overlap with IoU > 0.5. Same-holder objects are never neighbours, because the idea is about two figures.
- For each object a, its neighbour candidate is the nearest other analysed object on the same page that does not have the same holder. The pair {a, b} is a **neighbour pair** if that distance is at most **0.20 page widths**. Pairs are unordered and counted once. One rule for all pages, bath, zodiac wheels, rosettes and pharmaceutical jars alike. There is no separate ring rule, because wheel neighbours are already nearest neighbours.
- Disclosure: the threshold was chosen after looking only at the geometry (the distribution of nearest-neighbour distances: median 0.11, 73% of objects within 0.20). The f76v sprig and red object are 0.19 page widths apart, so 0.20 includes them. To keep the pair that suggested the hypothesis from counting as evidence for it, **the f76v_05/f76v_06 pair is removed from every test statistic** and reported on its own (section 5).
- Sensitivity, secondary and not Holm-corrected: the thresholds 0.10 and 0.30.

## 2. Blind relabelling

- Labeller: a fresh agent session that is not told the hypothesis. It gets only the anonymised sheets and the vocabulary below, with neutral wording. Merchant marks, the project owner, the pairing idea, pages, holders and neighbours are never mentioned. The brief describes the task as "a stroke-shape inventory of small drawn objects". This blinds better than the round-41 practice, where the person who labelled the marks also knew the hypothesis. It is still not a human labeller, and that limit is reported.
- Sheets: the 357 crops in one random order (seed 6001). Each crop gets a random 4-letter code and is drawn on a neutral grey tile with no file name, page or id, 16 tiles per sheet (4 x 4). The code-to-id key is written to `results60/blind_key.json` and is not given to the labeller.
- Vocabulary (round 41, `scripts41/PREREG41_MARK_PARTS.md`, long names as in round 56): `staff` (one main straight stem or rod), `bar_s` (a straight crossing bar), `bar_c` (a curved crossing bar, an arc or a bow), `bar_h` (a crossing bar with hooked or turned-down ends), `bar_d` (a diagonal bar or stroke), `four` (a 4-shaped head: stem plus angled stroke plus bar), `streamer` (a pennant, flag, chevron, V or zigzag attached to something), `orb_p` (a plain circle), `orb_s` (a circle with a stem through it), `orb_x` (a circle with a cross in it), `orb_d` (a circle with a dot), `orb_o` (another circle or ring), `cross_top` (a cross ending a stem at the top), `free_cross` (a cross that does not end a stem), `shield`, `initial` (a letter shape), `loop` (a closed loop that is not a circle), `base2` (a stem that splits into two legs at the foot), `foot_hook` (a hook at the foot of a stem), `star`, `heart`, `tri` (a triangle), `crescent`, `none`. A part is labelled if the drawn object's own strokes have that shape in some rotation. Body parts of the figure, water and the background are ignored. If nothing fits, the label is `none`. Each crop gets a set of distinct parts with no positions.
- Second pass: a **different** fresh agent session labels a random 20% (72 crops, seed 6002) in a new order with new codes, without seeing pass 1. Reported: Cohen's kappa per part with at least 3 positives in either pass, the mean over those parts, and exact set agreement. A part with kappa below 0.4 is flagged as unreliable, and a positive test result that depends on it is not claimed. The pass-1 labels are the ones the tests use.
- The labels are parsed by a script before any test statistic is computed. No label is changed after a statistic has been seen.

## 3. Statistics

Mark part sets: round-41 pass-1 tokens mapped to the long names. A staff code S1 or S2 adds `staff`. Dropped: `pict` (a drawn object is always pictorial), the `P_*`/`Z_*` gestalt flags, and the `init` letters' identities (only `initial` is kept). Marks whose set is empty after this are excluded from the targets. Object sets drop `none`.

For a neighbour pair (A, B), with part sets a and b and union u = a ∪ b (u must be non-empty):
- **T1 exact**: u equals the part set of at least one mark.
- **T2 within one**: |u △ m| ≤ 1 for at least one mark m.
- **T3 position-aware**: the pair reproduces a mark split in two halves. For each mark with a staff and positioned tokens, take two splits. Vertical: H1 = parts at T/U, H2 = parts at M/F. Horizontal: H1 = parts at L, H2 = parts at R. Parts at C, unpositioned parts and `staff` go into both halves. A match needs both halves non-empty, a and b non-empty, and |a △ H1| + |b △ H2| ≤ 1 for the halves in either order.

Each test statistic is the **number of neighbour pairs that match** (f76v pair excluded).

Nulls (10,000 draws each, one-sided upper p = (1 + #null ≥ obs) / (1 + 10,000)):
- **(a) same section**: every observed pair is replaced by a random pair of distinct analysed objects from the same section (bath, zodiac, pharma, rosettes, text), so the per-section pair counts are kept.
- **(b) any section**: the same, drawn from all 357 objects.
- **(c) shuffled marks**: the observed pairs are matched against mark sets whose tokens (part:position) are permuted across marks, so that each mark keeps its token count and the token pool is unchanged.

Reported for each: observed, null mean ± sd, z, p.

**Shape variant (T4).** Object masks come from the crop: pixels whose colour differs from the crop's border-median vellum colour (RGB distance > 60), small specks under 0.1% of the box removed. Mark masks come from the round-45 rasteriser (`scripts45/lib45.py`, SVG at 300 px). A pair composite is drawn on a 200-px canvas in five geometries: overlaid (each scaled to the same longest side, centres aligned), A above B, B above A (each scaled to half the height, centred horizontally), A left of B, B left of A (each scaled to half the width). Distance = the round-45 combined metric (round-27 shape: Hu moments plus symmetric skeleton chamfer, plus the six-feature stroke-structure descriptor, with the calibration constants stored in `results45/set_tests.json` `params`). Each composite is compared with all 488 marks in 8 orientations. A pair's score is its minimum distance over geometry, mark and orientation. The statistic is the **mean score over neighbour pairs** (lower means closer). Nulls (a) and (b) as above. Null (c) uses chimera marks: the top half of one mark joined to the bottom half of another (or the left half to a right half, split at the mask's centre of mass). A pool of 2,000 chimeras is built once (seed 6003), and each null draw takes 488 of them. The p value is one-sided lower.

Family: T1, T2, T3 x (a, b, c) and T4 x (a, b, c), so 12 tests, Holm at 0.05. A result "supports pairing" only if a test passes Holm under **all three** nulls, because a section effect or a mark-set effect alone does not show pairing.

Secondary (no Holm, descriptive): a coarse vocabulary (orbs merged into `orb`, bars merged into `bar`), the 0.10 and 0.30 thresholds, a by-section breakdown, and the same tests restricted to pairs where at least one item is a held object.

## 4. Controls

- **Positive (planted pairs).** In a copy of the data, the part sets of both members of a random fraction f of the observed neighbour pairs are replaced by the two halves of a random positioned round-41 mark (random split, vertical or horizontal), with jitter: each planted object independently has, with probability 0.3, one random part dropped (if it has two or more) or one random part added (drawn from the object part frequencies). For T4, the objects are replaced by the two halves of a random mark mask, each half jittered (rotation ±15 degrees, scale 0.85 to 1.15, stroke dilated or eroded by 1 px, 0.5% salt noise). Planted objects stay in the null pools. The main run uses f = 0.25 and must be detected (p < 0.01) under nulls (a) and (b) for T2, T3 and T4. If it is not detected, a null result for that test is reported as uninformative. Sweep, reported: f = 0.05, 0.10, 0.25, 0.50 (parts tests, 20 replicates each, detection rate at p < 0.01 with 2,000 null draws).
- **Negative (shuffled pairings).** Neighbour pairs are re-formed by pairing the same objects at random within each page (100 replicates, 2,000 null draws each). The false-positive rate at p < 0.05 under null (a) must be at most 0.10. If it is higher, null (a) is reported as miscalibrated.
- Natural-text style controls (Bede, Dante and so on) do not apply to a drawing test. The section-matched random pairs are the own-shuffle null required by the round-10 rules, with 10,000 draws, at least 30 seeds.

## 5. The f76v pair

For f76v_05 + f76v_06: the blind part sets, whether T1, T2 or T3 matches and which marks it matches; its T4 score with the five nearest marks (mark, orientation, geometry) and the rank of Hudd 93 among all 488 marks; and its rank among the neighbour pairs and among all 63,546 possible object pairs, with a percentile.

## 6. Outputs

`scripts60/600_sheets.py` (blind sheets), `601_parse_labels.py`, `602_pairs.py` (neighbour rule), `603_parts_test.py`, `604_shape_test.py`, `605_report_figs.py`. Results go in `results60/` (`labels.json`, `kappa.json`, `pairs.json`, `parts_test.json`, `shape_test.json`, `controls.json`, `f76v.json`, `top20_pairs.png`). Report `scripts60/REPORT60_HELD_PAIRS.md`, verdict first.

## Limits stated in advance

- The labeller is an agent, not a human. Crops show some of the holder's hand and body. One labeller does pass 1.
- The mark part sets come from round 41, labelled by someone who knew that round's hypotheses, and only 391 of 488 marks are labelled.
- Object masks include clutter (hands, water lines) that the clean mark traces lack. The planted control is cleaner than real objects, so it is an optimistic power estimate.
- Simple part sets (one or two parts) match many marks by chance. The nulls carry this, but a modest excess would mean that common simple shapes co-occur, not that marks are being split.
- A null result says that neighbouring objects do not add up to Hudd marks more often than random object pairs do, under these rules. It does not say that no artist ever meant it.
