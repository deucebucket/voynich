# Round 57 sub-test B (preregistered 2026-11-21, after the main round-57 prereg was merged and before any measurement below): curled/hooked crossbars of merchants' marks against the Voynich `lig_ch` (issues #181, #183)

Separate preregistration, added at the coordinator's request after `scripts57/PREREG57_MARK_SYMBOLISM.md` had been merged. Nothing below has been measured when this file is merged. No meaning is assigned to `lig_ch` or to any mark part; a result is a shape-distance comparison only.

## Why (the exploratory finding being retested)

PR #254 (`tools/glyphs/pair_hudd.py`, `results30/canon/pair_eyre139.json`), exploratory and not preregistered: the curled lower crossbar of Hudd 139, cropped by hand, ranks 5 of 489 (clean) and 4 of 489 (fast-hand) for the Voynich `lig_ch`; the whole of 139 ranks 6 of 488 for `lig_ckh` in both versions. That bar was picked by eye after looking, so its rank is not evidence after counting looks. The question here is whether the **family** of curled/hooked crossbars is closer to `lig_ch` than straight crossbars and than null-script letters.

## Parts

- **Curled family:** every `bh` (crossbar with hooked or turned ends) and `bc` (curved crossbar) token in the round-41 pass-1 labels (`results41/labels.json`) and the round-57 labels of the 43 remaining dated marks (`results57/labels57_extra.txt`): all 434 dated Hudd marks.
- **Straight comparison (a):** every `bs` (straight crossbar) token in the same labels.
- **Extraction (automatic, one rule for both families, fixed now).** Mark rendered from its svg at 400 px as in `pair_hudd.py`. Height band from the token's label (fraction of the ink bounding-box height from the top): T 0-0.25, U 0-0.40, M 0.30-0.70, F 0.60-1.00; no position (`-`, staff-less marks): whole mark. In the band, horizontal strokes are found by a morphological opening with a horizontal line of 20% of the ink width; each connected run is a candidate bar, ordered by length. A mark with n tokens of one type at one height takes the n longest runs of that band not already taken (fewer found: fewer parts, counted). Crop: rows = run centre ± 9% of the ink height, columns = run extent ± 5% of the ink width, all ink inside the crop kept (staff stub and turned ends included, as in the hand crop of 139). Check: the automatic crop of Hudd 139's `bh:MC` is compared with the hand crop of PR #254 (intersection over union, reported).
- Parts with fewer than 30 ink pixels at 400 px are dropped (counted).

## Distance

Round-45 metric exactly as in `tools/glyphs/pair_hudd.py`: same calibration (v1 glyphs × letter pool), combined shape + structure distance, minimum over 8 orientations (4 rotations × mirror), query `results30/v2/glyphs/lig_ch.svg`. Two versions: **clean** and **fast-hand** (fast-hand transform applied to every part, null letter and the query).

## Tests (each in clean and fast-hand: 4 tests, Holm-corrected together)

- **(a) curled vs straight.** Statistic: median D(curled parts, lig_ch) minus median D(straight parts, lig_ch). Null: 10,000 permutations of the curled/straight label over all bar parts. One-sided (curled closer), p = (1 + count)/(1 + 10,000).
- **(b) curled vs null letters.** For each curled part, its "cell" is the round-45 skeleton/hole/junction cell (`pair_hudd.py` `cell`); its score is the share of same-cell null letters (all 830 null letters if the cell has fewer than 15) whose distance to `lig_ch` is at most the part's. Statistic: mean score over curled parts (0.5 expected under no special closeness). Null: 10,000 draws replacing every part's distance by that of a random same-cell null letter. One-sided.
- Reported alongside, not tested: Hudd 139's automatic bar rank within the curled family and among all bar parts; both tests rerun without Hudd 139 (sensitivity: the exploratory pick); `bh` and `bc` separately.

## Controls

- **Positive control:** 10 warped copies of `lig_ch` (seeded random affine: scale 0.85-1.15 per axis, shear ±0.15, one of the 8 orientations, then the same rasterisation) are added to the curled family. Tests (a) and (b) must each give p < 0.01 in both versions with the plants; otherwise the test is reported as unable to detect a planted match and no conclusion is drawn from the real result.
- **Negative control:** the permutation nulls themselves; and the same pipeline with a random null letter in place of `lig_ch` as query (5 seeded letters), reported as the false-positive rate.

## Limits

One labeller decided bh/bc vs bs. Automatic crops will sometimes catch neighbouring strokes (staff, orbs, letters); the same rule is applied to both families, so this adds noise, not bias between them, except where curled bars sit at different heights from straight ones. A positive result would mean that curled crossbars as a shape class resemble the `lig_ch` outline more than straight bars and null letters under this metric; it would not show that one was drawn from the other.
