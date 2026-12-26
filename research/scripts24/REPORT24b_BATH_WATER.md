> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 24b: does bath water get worse downstream? (issue #125)

Script `scripts24/244_bath_water_gradient.py`, data `results24/bath_water_gradient.json`, figure `results24/bath_water_gradient.png`, annotated pages `results24/bath_examples/`. Preregistration: `scripts24/PREREG24b_BATH_WATER_GRADIENT.md` (binding; followed as written, deviations below).

## Verdict

**Uninformative.** The preregistered positive control failed: with a planted downstream gradient of 0.3 correlation on the real page geometry, the method detected it in 0% (20 degree hue shift) and 3% (60 degree shift) of 100 runs, against the required 80%. False positives with no plant were 0% and 1% (fine), so the test is safe but blind. The cause is sample size: under the preregistered region rule (area >= 0.2% of the page, not touching the page edge, pages with >= 4 regions) only 5 of the 19 biological pages qualify (f78r, f81r, f81v, f83v, f84r), with 4 to 5 regions each, so the permutation null is very wide (sd 0.22 on the pooled mean). For the record, the observed numbers: pooled mean Spearman for "greener downstream" is -0.043 (null mean -0.001, sd 0.224, z -0.19, one-sided p = 0.58), so the preregistered pass rule is not met; but because the control failed this is not evidence against the project owner's reading, only that this test cannot see it. Darkness downstream: +0.52 (z 2.1, p = 0.018, 5 pages), which by the preregistration is never read as "worse water" (copper green darkens with age, and see painting order below). Nothing is claimed about meaning.

## The project owner's words (verbatim, from the preregistration)

> [project hypothesis, see Research Questions in the ledger]

Rule taken from him: downstream rank = vertical position on the page (lower = further downstream).

## Method (as preregistered)

Pages: the 19 pages with section `biological` in `data/eva_words.jsonl` (f75r, f75v, f76v, f77r, f77v, f78r-f84v). All are single-leaf images (`library/manuscripts/voynich/source/*-fNNx.jpg`); the foldout and split images (f85/f86, 70v-72v parts) are not in this section, so no splitting was needed. Paint classes and thresholds are `paintlib24.classify` unchanged (green = hue 100-205, blue 205-300, chroma >= 9, half resolution, page mask eroded 60 px). Water regions: 8-connected regions of green or blue pixels (1 px closing), area >= 0.2% of the page mask, rejecting regions touching the eroded page mask (so anything within about 60 px of the leaf edge is out). Per region: vertical centroid (0 top, 1 bottom, over the page-mask row extent), green share minus blue share (hue < 205 = green), mean hue, mean lightness (darkness = 1 - L/100). Per page Spearman of centroid vs greener and vs darkness; pages with < 4 regions skipped; pooled statistic is the mean of per-page rhos. Null: permute colour values among a page's regions, 10,000 permutations, pooled mean recomputed; one-sided p. Seed 24020.

## Positive control (run first, pipeline otherwise untouched)

Real page region geometry and real pixel hues; each region's pixel hues are shifted by `shift * t` degrees with t = 0.3 * z(height) + sqrt(1 - 0.09) * noise (lower hue = greener), then green/blue shares are recomputed from the shifted pixels and the whole test (including the 10,000-permutation null) is run. 100 runs planted, 100 runs with 0 planted. Two shift scales were run (20 and 60 degrees; real regions here are almost all green at hue 135-175, so only a large shift crosses the 205 degree green/blue boundary).

| region rule | shift | detect rate, planted 0.3 (need >= 80%) | false-positive rate, none planted (need < 5%) | pass |
|---|---|---|---|---|
| preregistered (0.2%), 5 pages | 20 deg | 0% | 0% | no |
| preregistered (0.2%), 5 pages | 60 deg | 3% | 1% | no |
| exploratory (0.05%), 12 pages | 20 deg | 24% | 0% | no |
| exploratory (0.05%), 12 pages | 60 deg | 50% | 1% | no |

Even with the looser rule the control fails, so no variant of this test is informative.

## Per-page table (preregistered rule; regions counted after the filters)

| page | regions | rho greener | rho darkness | rho hue-greener |
|---|---|---|---|---|
| f78r | 5 | -0.11 | +0.50 | -0.90 |
| f81r | 4 | -0.40 | +0.40 | -0.60 |
| f81v | 4 | +0.40 | +0.40 | -0.60 |
| f83v | 4 | -0.11 | +0.40 | +0.20 |
| f84r | 5 | 0.00 | +0.90 | -0.20 |
| f75r, f75v, f78v, f79r, f79v, f80r, f80v, f82r, f82v, f84v | 1-3 | skipped (< 4) | | |
| f76v, f77r, f77v, f83r | 0 | skipped | | |

Within-class hue drift (preregistered side report): blue-only regions never reach 4 on any page; green-only regions pooled over the 5 pages give mean rho of hue-greener -0.42 (p = 0.96, one-sided for "greener downstream"), i.e. if anything the hue runs the other way, not interpretable given the control. Exploratory 12-page run (0.05% area): greener downstream +0.015 (z 0.16, p = 0.43), darkness +0.16 (z 1.4, p = 0.079); per-page values are in the JSON under `sensitivity_area_0_05pct`. The exploratory run is not a replacement for the preregistered one.

## Limits

- Region definition: the tubs are painted as one pool with nymphs standing in it, and the nymphs, outlines and text cut the green into fragments (see `bath_examples/f81r.png`: regions 1, 2 and 3 are one tub). A "region" here is a fragment, not a pool, so the unit of analysis does not match the project owner's pools; the page-edge rule also removes pools near the leaf edge and the 0.2% area rule removes most fragments. A pool-level segmentation (hand or model drawn) would be needed and is not done.
- The primary metric (green minus blue) is nearly saturated: almost all water pixels classify as green, so the metric has little variance. Hue drift and darkness are the only continuous signals.
- Copper green ageing: verdigris darkens and browns with age and with oxidation (McCrone; `data/results24/browned_green.json`), so darkness alone does not mean "worse water" and the darkness result (+0.52) must not be read that way.
- Painting-order alternative: darker or different green lower on the page fits an artist working top to bottom and re-loading the brush, thinner or thicker pigment, a new batch, or local vellum/ink conditions. A colour change with height would fit the project owner's reading but also this habit; this test cannot separate them, and any pass would not have either.
- Page-level confounds not controlled: ink outlines and text over paint, vellum staining and page curl at the bottom of leaves, figure-body edge halos classed as green, copper-green bleed through from the other side of the leaf.
- 19 pages, 5 usable: too few for a per-page claim.

## Not claimed

No meaning for the water, figures or text. No claim that the water is or is not "dirtier" downstream.

## Deviations (2026-11-21)

1. Positive control: the preregistration does not fix the hue-shift scale for planting; two scales (20 and 60 degrees) were run and both reported, and the pass criterion was applied to each.
2. Control planted at the pixel-hue level on the already classified page arrays (real regions, real pixel hues), not by recolouring the JPEGs and re-running the Lab classification. It tests region logic, statistics and the permutation null, but not the Lab step.
3. Exploratory sensitivity run with a 0.05% area threshold, labelled as such, added because the preregistered rule left 5 pages; it does not change the verdict.
4. Within-class hue drift is defined as hue-greener = lower hue in both classes (the preregistration did not define a within-class direction).
5. README status row and CHANGELOG entry not added in this PR (those files are being edited by other work in the tree); to be added with the next docs merge.
