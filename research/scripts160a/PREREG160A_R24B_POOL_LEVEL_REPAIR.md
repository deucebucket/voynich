> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration: Round 160a, Proposal Q arm 1 (Wave 5c, corrected)

**Repair of Round 24b: is bath water greener or darker downstream when the unit is the pool?**

Locked 2026-11-26. No pool-level colour statistic, mask, or control had been computed for this round when this file was written. Source: Gemini's corrected Proposal Q (Wave 5c), target 1: "Replace fragment-level sampling with pool-level segmentation of the bath pages (measuring upstream-to-downstream RGB/HSV/luminance gradient along each contiguous water channel/pool)." Arms 2 and 3 (R28, R102) are separate sub-rounds.

No meanings are assigned. Pools, figures and colours are measured, not read.

## The project owner's words (verbatim, from `scripts24/PREREG24b_BATH_WATER_GRADIENT.md`, issue #125)

> [project hypothesis, see Research Questions in the ledger]

Prediction tested: water further downstream is **greener** (lower hue on the round-24 relative-hue scale, where green is about 100-205 degrees and blue 205-300) and/or **darker**.

## What is already known (disclosed; this round is not blind to it)

- R24b (`scripts24/REPORT24b_BATH_WATER.md`): blind. A "region" was a paint fragment; the planted gradient was found in 0-3% of runs.
- R66 (`scripts66/REPORT66_BATH_FLOW.md`): figure windows, not pools. Figures further downstream sat in bluer and lighter water (exploratory opposite-direction p 0.0001). The SCOREBOARD notes that with the pool as the unit the null sd is 0.205, not 0.082, and that p becomes about 0.04. The preregistered direction was blind (plants detected 19% / 55%) because the plant was laid on top of the real data.
- R132 (`scripts132/REPORT132_BATH_PAINT_BIFOLIUM.md`): it averaged figure windows into 69 "pools" (pools without figures were left out) and reported page-demeaned pool hue vs height rho -0.383. It also found that hue clusters by bifolium.
- This round is the first that uses a **pixel mask for every drawn pool and tub, including pools without figures**. It also uses a positive control whose baseline has the real gradient removed, which fixes R66's design error.

## Pages, flow order, colour measures (reused, not reimplemented)

- **Pages:** the 19 bath pages `lib66.PAGES` (f75r-f84v without f76r). Images come from `library/manuscripts/voynich/source/` and are read from the main checkout.
- **Network and flow order:** the R66 pass-1 networks `data66/network_<page>.json`, drawn by eye with pool outlines, vessel boxes and directed edges. Hop distance from a root is `lib66.hops`; the direction rules are cue > source > gravity > none, as in R66.
- **Height:** the project owner's rule, [project hypothesis, see Research Questions in the ledger], which R24b used. A unit's height is the mean row of its water pixels, normalised over the page-mask row extent (0 = top, 1 = bottom), the same normalisation as R24b `extract`.
- **Pixel classes and colour:** `paintlib24.classify` unchanged (half resolution; relative Lab; water = classes GREEN or BLUE). Per unit, the R66 `663_measure.colour()` function, imported, gives `hue` (mean relative hue, degrees), `darkness` (= -mean dL, Lab L units), `chroma` and `blue_share`. Units with fewer than 150 water pixels have no colour (R66 `MIN_WATER`).

## Segmentation (the repair)

The unit of analysis is the **water unit**: one R66 pass-1 node of type `pool` or `vessel`.

1. Each pool's `outline` polygon (normalised image coordinates) is rasterised at the classifier's half resolution. Each vessel is rasterised as its `box`.
2. Nested or overlapping nodes: every pixel goes to the smallest-area node that contains it, the same rule as `lib66.containing_water`.
3. The unit's water mask is its node region intersected with the water pixels (GREEN or BLUE). Pipes, sources (canopies) and outlets are not units.
4. There is no fragment filter, area threshold or page-edge rejection. A pool split by figures or ink is still one unit.

### Segmentation validation gate (must pass before any gradient number is read)

- **V1, coverage:** at least 70% of the 76 pool and vessel nodes reach 150 or more water pixels, and the T1 and T3 tests below each have at least 10 eligible pages.
- **V2, independent re-segmentation:** R66 has a blind second reader's networks for 4 seeded pages (`data66/network_blind_{f77r,f79v,f80v,f82v}.json`). Water masks are built from those networks by the same rules. Each measured pass-1 unit is matched to the blind unit whose water mask has the largest IoU with it. The gate is two conditions: at least 75% of measured pass-1 units on those pages have a match with IoU >= 0.5, and the median matched IoU is >= 0.6. For the matched units, the absolute hue and darkness differences are reported as a description.
- **V3, eye check:** for all 19 pages, `1601_segment.py` writes an overlay PNG of the masks (each unit in its own false colour, labelled with its id, polygon outline drawn). The overlay shows no colour statistic. The analyst views every overlay with an image viewer and records each measured unit in `results160a/eyecheck_160a.json` as **OK** or **FAIL**, with a reason code:
  - `pipe_or_other`: the mask sits mainly on a pipe, canopy or other non-pool paint;
  - `merged`: one mask covers two drawn pools;
  - `misses`: the mask covers less than about half of the drawn pool's visible water;
  - `misplaced`: the outline is off the drawn pool.

  A unit is OK only if none of these apply. The gate needs at least 80% of measured units OK. Units scored FAIL are dropped from the evaluation; this rule is fixed now. Eye-scoring is done before `1603_eval.py` is run. The eval script refuses to run without the eye-check file.

If V1, V2 or V3 fails, the round verdict is **UNTESTABLE_INSTRUMENT** (segmentation), and Voynich numbers are reported without interpretation.

## Statistic and family

For each test, per page: the Spearman correlation between the order predictor and the colour outcome across the page's measured, eye-OK units. A page is eligible if it has at least 2 such units with at least 2 distinct predictor values and at least 2 distinct outcome values. The pooled statistic is the unit-weighted mean of per-page rhos. This is R66's `stat_sp` formula, imported; only the page minimum is changed from 4 to 2, because pools are few per page.

| test | outcome | predictor | The project owner's direction |
|---|---|---|---|
| T1 | hue | hops | rho < 0 (greener downstream) |
| T2 | darkness | hops | rho > 0 (darker downstream) |
| T3 | hue | height | rho < 0 (greener lower) |
| T4 | darkness | height | rho > 0 (darker lower) |

- **Null:** within each page, the colour values are permuted among that page's units (equivalent to permuting pool order within the page). B = 20,000 permutations, seed 160010. The p-value is **two-sided**: p = (1 + #{|null| >= |obs|}) / (1 + B). Holm correction is over T1-T4.
- **Own-shuffle summary (>= 30 seeds):** 30 seeded within-page colour shuffles per test (seeds 160100-160129). Reported: mean, sd, z = (obs - mean)/sd, and ratio obs/mean.
- **Effect floor:** |pooled rho| >= 0.20.

## Verdicts

Per test (only for tests whose controls pass):
- **SIGNAL:** p_holm < 0.05 and |rho| >= 0.20. The direction is the sign: "the project owner's direction" (greener/darker downstream) or "opposite" (bluer/lighter downstream).
- **NULL:** otherwise.

Round:
- **CERTIFIED_SIGNAL:** segmentation gates pass, and at least one control-passing test is SIGNAL. Direction(s) are reported per test. If tests disagree in sign, the result is reported as mixed.
- **CERTIFIED_NULL:** segmentation gates pass, the controls pass for every test that is interpreted, and none of them is SIGNAL. A null rules out only gradients of the gate size or larger (below).
- **UNTESTABLE_INSTRUMENT:** a segmentation gate fails, the render-fidelity gate fails, a negative control fails, or every test fails its positive control. A test that fails its own positive control is UNTESTABLE individually and is not interpreted.

The project owner's reading, stated separately:
- **supported** only if T1 or T3 is SIGNAL in the greener direction. Darkness alone is never read as "worse water", the R24b rule: copper green darkens with age.
- **contradicted** if a SIGNAL runs opposite and none runs in his direction.
- **not shown** if the result is a NULL.

## Positive controls (planted into the real pool segmentations)

**Baseline:** the real masks and real order structure (hops, heights, ties) are kept. Each unit's real water-pixel arrays (class, relative hue, dL, C) are **permuted among the units of the same page**, a new permutation per seed. This removes any real gradient, which avoids R66's design error (planting on top of a real opposite gradient). The baseline still has the real between-pool colour variance.

**Plant:** q = the predictor rescaled to [0, 1] within the page (0 = most upstream / highest, 1 = most downstream / lowest).

- **Greening (hue):** each water pixel's relative hue angle is moved a fraction w * q of the way toward 165 degrees (verdigris), with chroma and dL unchanged. Grid w in {0.25, 0.5, 0.75, 1.0}. **Gate size w = 0.75.**
- **Reverse (bluing):** the same, toward 235 degrees.
- **Darkening:** dL becomes dL - D * q. Grid D in {3, 6, 9, 12} L units. **Gate size D = 9.** R66's within-page figure SD is 3.4, so 9 is about 2.6 SD across the page's full order range. **Reverse (lightening):** dL + D * q.
- After the shift, pixels are re-thresholded with the classifier's chroma, ink and hue rules (R66 `sim_colour` logic). Pixels leaving the water class are dropped, and units falling below 150 pixels lose their colour.

Each plant is laid along hops (scored on T1/T2) and along height (scored on T3/T4), in both directions. Each condition uses 100 seeds (seed base 161000), with a 2,000-permutation null per run. All four tests and Holm are computed on every run. **Detection** means that the planted test has p_holm < 0.05 with the planted sign.

**Gate:** for each test, detection is at least 80% at the gate size in **both** directions. The rest of the grid is a reported power curve. No rescue by larger plants without an addendum.

**Real medieval water-channel images** (Gemini's suggestion) are **not used**. No dated, licensed, painted-water reference set with known pool order is available offline in this repo. This is a stated limit.

## Negative controls (200 seeds each, seed base 162000, 2,000-permutation null per run)

- **NC-FLATWASH:** each unit's pixels are replaced by a bootstrap sample of the same size drawn from the pooled water pixels of all units on its page (an ungraded wash). Masks and order are kept.
- **NC-SHUFCOORD:** real colours are kept; (hops, height) pairs are permuted among units within each page (shuffled pool coordinates).

**Gate:** for each of T1-T4, the rate of p_holm < 0.05 is <= 0.10, and the rate of "any of T1-T4 with p_holm < 0.05" is <= 0.10, in both controls.

## Render-fidelity gate

The shortcut (shifting already-classified pixels) has to match a full re-render. For 3 runs (seed 163000):
1. Plant greening w = 0.75 and darkening D = 9 together along hops on the real image (unpermuted) by recolouring the unit water pixels in Lab.
2. Convert back to RGB, rerun `paintlib24.classify`, rebuild the masks and remeasure.
3. Compare the per-unit hue and darkness with the shortcut values.

The gate is Spearman >= 0.9 for both hue and darkness in every run, the same bar as R66.

## Secondary (reported, not in the family or the verdict)

- chroma and blue_share vs hops and vs height;
- the partial hops | height effect (R66 `stat_partial`, Freedman-Lane, pages with >= 3 units);
- pools only (vessels excluded);
- **chain pairs:** for each pair of water units joined by a directed path whose intermediate nodes are not water units, the mean (downstream - upstream) hue and darkness, with a sign-flip null (20,000). This is the "along each channel" view.

## Files

- `scripts160a/lib160a.py`: segmentation and measurement helpers, built on `paintlib24`, `lib66`, R66 `663_measure` and `664_tests`.
- `scripts160a/1601_segment.py`: masks, V1/V2, overlays, and the unit table without colour → `results160a/segmentation_160a.json`, `results160a/overlays/`.
- `results160a/eyecheck_160a.json`: the analyst's V3 scores.
- `scripts160a/1602_controls.py` → `results160a/controls_160a.json`.
- `scripts160a/1603_eval.py`: refuses to run unless V1-V3, render fidelity and the negative controls pass → `results160a/eval_160a.json`.
- Unit pixel caches go in `results160a/work/` (gitignored; rebuilt by `1601_segment.py`).
- Report: `scripts160a/REPORT160A_R24B_POOL_LEVEL_REPAIR.md`.

## Limits known in advance

- The pools are R66's eye-drawn outlines, not a learned segmenter. V2 tests reader dependence on 4 pages only.
- The classifier's 60 px page-edge erosion removes water near the leaf edge.
- Hops and height are partly the same variable, because 47% of R66 edges were directed by gravity.
- There are few pools per page (1-8), so the test has power only for large, consistent gradients.
- Paint ageing (verdigris browning), painting campaigns (bifolium hue clustering, R132) and painting order fit any colour trend with height. A SIGNAL describes paint on the scan, not intent.
