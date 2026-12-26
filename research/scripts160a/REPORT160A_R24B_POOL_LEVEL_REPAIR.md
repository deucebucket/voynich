> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 160a Report: repair of R24b with the pool as the unit (Proposal Q arm 1)

**Preregistration:** `PREREG160A_R24B_POOL_LEVEL_REPAIR.md` (#582) and `PREREG160A_ADDENDUM_A.md` (#583), both locked before any gradient number.
**Scripts:** `scripts160a/lib160a.py`, `1601_segment.py`, `1602_controls.py`, `1603_eval.py`.
**Outputs:** `results160a/segmentation_160a.json`, `results160a/eyecheck_160a.json`, `results160a/controls_160a.json`, `results160a/eval_160a.json`, overlays in `results160a/overlays/`. The v0 (pre-addendum) segmentation is kept in `segmentation_160a_v0.json`, `eyecheck_160a_v0.json` and `overlays_v0/`.

No meanings are assigned. Pools and colours are measured, not read.

## Verdict: `CERTIFIED_NULL` (darkness only); hue `UNTESTABLE`

| test | outcome ~ predictor | The project owner's sign | pooled rho | p (two-sided) | p_holm | pages / units | positive control | verdict |
|---|---|---|---:|---:|---:|---|---|---|
| T1 | hue ~ hops | − | +0.034 | 0.83 | 0.96 | 15 / 58 | **FAIL** (42% / 3%) | **UNTESTABLE** |
| T2 | darkness ~ hops | + | −0.184 | 0.24 | 0.96 | 15 / 58 | pass (92% / 98%) | **NULL** |
| T3 | hue ~ height | − | −0.143 | 0.36 | 0.96 | 16 / 60 | **FAIL** (54% / 4%) | **UNTESTABLE** |
| T4 | darkness ~ height | + | −0.172 | 0.27 | 0.96 | 16 / 60 | pass (84% / 98%) | **NULL** |

Within-page permutation null, B = 20,000, seed 160010. The null sd is 0.155 for every test. Effect floor |rho| >= 0.20. No test meets p_holm < 0.05, so the null holds whether or not T1/T3 were testable.

**The project owner's reading** ([project hypothesis, see Research Questions in the ledger]): **not testable here.** Only T1 or T3 (greener) could support it, and both failed their own positive control. Darkness alone is never read as worse water (R24b rule). For the record, the darkness tests point the other way (lighter downstream and lower, rho about −0.18), but they are not significant. That matches the sign of R66's exploratory "bluer and lighter downstream" result, but it is not evidence for it.

### Own-shuffle summary (30 seeds, 160100-160129, within-page colour shuffles)

| test | obs | shuffle mean | shuffle sd | z | ratio obs/mean |
|---|---:|---:|---:|---:|---:|
| T1 | +0.034 | +0.020 | 0.131 | +0.11 | 1.7 |
| T2 | −0.184 | −0.021 | 0.148 | −1.10 | 8.8 |
| T3 | −0.143 | +0.019 | 0.130 | −1.25 | −7.4 |
| T4 | −0.172 | −0.003 | 0.150 | −1.13 | 65 |

The ratios are large only because the shuffle means are near zero. All |z| are 1.25 or less.

## Controls

| control | gate | result |
|---|---|---|
| Render fidelity (3 runs, seed 163000; greening w = 0.75 + darkening D = 9 along hops, recoloured in Lab, reclassified) | Spearman >= 0.9, hue and darkness, every run | hue 0.999 / 0.999 / 0.999; darkness 0.995 / 0.996 / 0.995 (63 units each). **PASS** |
| NC-FLATWASH (200 seeds) | FPR <= 0.10 per test and any | T1-T4: 0.005 / 0 / 0.005 / 0.005; any 0.015. **PASS** |
| NC-SHUFCOORD (200 seeds) | same | T1-T4: 0.02 / 0.005 / 0.02 / 0.01; any 0.04. **PASS** |
| Positive, T1 (hue along hops), w = 0.75 | >= 80% both directions | greening 42%, bluing 3%. **FAIL** |
| Positive, T2 (darkness along hops), D = 9 | same | darkening 92%, lightening 98%. **PASS** |
| Positive, T3 (hue along height), w = 0.75 | same | greening 54%, bluing 4%. **FAIL** |
| Positive, T4 (darkness along height), D = 9 | same | darkening 84%, lightening 98%. **PASS** |

The baseline is unit pixel arrays permuted within page, so the real gradient is removed. 100 seeds per condition, 2,000 permutations per run, full Holm family on every run.

Power curve (detection rate):

| plant | 0.25 / 3 | 0.5 / 6 | 0.75 / 9 (gate) | 1.0 / 12 |
|---|---:|---:|---:|---:|
| T1 greening | 0.22 | 0.42 | 0.42 | 0.80 |
| T1 bluing | 0.06 | 0.04 | 0.03 | 0.22 |
| T3 greening | 0.31 | 0.47 | 0.54 | 0.83 |
| T3 bluing | 0.04 | 0.05 | 0.04 | 0.15 |
| T2 darkening | 0.10 | 0.44 | 0.92 | 0.97 |
| T2 lightening | 0.32 | 0.70 | 0.98 | 1.00 |
| T4 darkening | 0.07 | 0.37 | 0.84 | 0.94 |
| T4 lightening | 0.19 | 0.69 | 0.98 | 1.00 |

**Why the hue plants are weak.** The preregistered hue plant moves each pixel a fraction w·q of the way toward a reference hue (165° for greening, 235° for bluing). On these pages the water is already close to one of the two references. Green pools sit around 150-170° and most vessels around 225-250°. So greening barely moves a green pool and bluing barely moves a blue vessel. Whatever lands at the downstream end after the baseline permutation often changes little. Ties in hops (many units at hop 0, which gives q = 0) add to this. The per-unit values were checked by hand on f80r, f82r and f84r, and the code does what the prereg says. This is a property of the plant design, not a bug. The prereg forbids rescue by larger plants without an addendum, and none was written, because the Voynich numbers had already been computed when the cause was understood. The step from 0.42 to 0.42 at w = 0.5 → 0.75 is seed noise (n = 100, SE about 0.05).

The Bede / Dante / encrypted-Latin / Timm / token-shuffle text controls do not apply to an image-colour test, as in R24b and R66. The image-level controls above take their place.

## Segmentation validation

| gate | threshold | v0 (prereg instrument) | after Addendum A |
|---|---|---|---|
| V1 coverage | >= 70% of 76 nodes measured; >= 10 eligible pages for hops and for height | 65/76 = 85.5%; 15 / 17. pass | **71/76 = 93.4%; 15 / 17. pass** |
| V2 blind re-segmentation (4 pages) | >= 75% of units IoU >= 0.5; median IoU >= 0.6 | 85% of 20; 0.97. pass | **82.6% of 23; 0.911. pass** (matched median abs dhue 0.53°, ddark 0.20 L) |
| V3 eye check | >= 80% of measured units OK | **47/65 = 72.3%. FAIL** | **63/71 = 88.7%. pass** |

Addendum A was written after the v0 V3 failure and before any gradient number. It lowered the water chroma to C >= 5 for pale washes (A1), stopped vessel boxes from taking pool water (A2), and applied the same rule in the plant re-threshold (A3). It allowed no second fix (A4).

V3 after Addendum A. Every measured unit was viewed in a crop of the original next to its mask overlay; no colour statistic was shown. The 8 FAIL units were dropped:
- **pipe_or_other (6):** f75r N5 (about half the mask is pipe strokes crossing the box), f77r N11 (yellow pipe stream), f77v N19 (pouring scaled spout), f83r N6 (blue outflow cascade), f83v N13 (neighbouring pool corner and pipe), f83v N6 (tiny mask, about half on the outflow tube).
- **misplaced (1):** f77r N8 (streaks on the barrel exterior below the rim).
- **misses (1):** f83r N1 (tall outline over a figure stack, only faint specks).

Eleven of the v0 "misses" (pale washes) are now OK. f75r N5 and f80r N9 are no longer "merged": N9 is now unmeasured, and N5 fails as pipe instead. Borderline OK calls are noted in the file (f82r N1, f82v N5, f83v N16, f77r N15). If all four were FAIL, V3 would still be 59/71 = 83%.

## Secondary (not in the family; uncorrected two-sided p, B = 20,000)

| analysis | rho / mean | p | pages / units |
|---|---:|---:|---|
| chroma ~ hops | −0.035 | 0.83 | 15 / 58 |
| chroma ~ height | −0.214 | 0.17 | 16 / 60 |
| blue_share ~ hops | +0.009 | 0.95 | 15 / 58 |
| blue_share ~ height | −0.255 | 0.10 | 16 / 60 |
| partial hue ~ hops given height (Freedman-Lane, >= 3 units) | −0.068 | 0.73 | 7 / 39 |
| partial darkness ~ hops given height | −0.137 | 0.50 | 8 / 42 |
| pools only, T1 / T2 / T3 / T4 | +0.50 / −0.26 / +0.20 / −0.34 | p_holm 0.38 / 0.85 / 0.85 / 0.67 | 9-11 pages / 21-25 units |
| chain pairs (17 directed up→down pairs), hue down − up | +0.73° (12 bluer, 5 greener) | 0.92 (sign-flip) | |
| chain pairs, darkness down − up | −2.1 L (11 lighter, 6 darker) | 0.40 (sign-flip) | |

None of these reaches p < 0.05. The chain-pair view (the literal "along each channel" reading) leans bluer and lighter downstream, the opposite of the project owner's direction, and is not significant.

A zero-variance-residual guard was added to the partial-correlation secondary after the first eval run, which gave NaN on one page. The family numbers were identical before and after.

## What this does and does not show

- **Ruled out, narrowly:** with each drawn pool and tub as one unit (63 eye-checked units, 19 pages), there is no within-page darkness gradient of about 9 L units or more across the page's order range, by hops or by height. This holds in either direction at the 80% power level the controls show.
- **Not ruled out:** a hue (greener / bluer) gradient of any size the plant could make. The hue tests could not detect the gate-size plant, so their null says nothing. A future round would need a hue plant that does not saturate at the reference, for example an additive shift in degrees with a preregistered size. That would need a new prereg.
- **Not shown:** the project owner's hypothesis of worse water at the bottom. Darkness, the only testable axis, does not show it, and darkness alone would not be read as worse water anyway.
- **Compared with earlier rounds:** R66's figure-window result (bluer and lighter downstream) and R132's pool hue vs height rho −0.383 are not reproduced at significance with pools as units and every pool counted. The darkness signs here agree with R66's direction (lighter downstream); the hue signs are mixed.

## Limits

- The pools are R66's eye-drawn outlines, not a learned segmenter. V2 checked reader dependence on 4 pages only. V3 is one analyst's eye.
- The V3 re-score was done from scratch on the Addendum-A masks. Where a unit's object and the v0 reason were unchanged, the v0 call was kept (f77v N19, f83r N6, f83v N13).
- Few units per page (1-8): the test has power only for large, consistent gradients. 15-16 pages contribute.
- Hops and height overlap, because 47% of R66 edges were directed by gravity.
- The 60 px page-edge erosion removes water near the leaf edge.
- Render fidelity: the preregistered plant is deterministic. The 3 runs differ only by stochastic rounding of the recoloured Lab→RGB values (seed 163000 + run). That is an implementation choice, stated here.
- Real medieval water-channel images were not used (no licensed, dated reference set offline).
- Paint ageing, painting campaigns (R132 bifolium clustering) and painting order would all fit any colour trend with height. A signal would have described paint on the scan, not intent.
