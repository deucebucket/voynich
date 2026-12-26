# Round 71: does the zodiac text step where the drawing convention steps? (issues #295, #109, #293)

Preregistration: `scripts71/PREREG71_ZODIAC_STEP.md` (merged first, PR #306). Scripts are in `scripts71/` (`lib71.py`, `710_tests.py`, `711_controls.py`, `712_fig.py`), numbers in `results71/tests.json` and `results71/controls.json`, figure `results71/step.png`. No meaning is assigned to any word, label, glyph or figure.

## Verdict

**Not shown, and the test is weak. No text measure steps at Taurus | Gemini, or anywhere else, at the preregistered level. The controls show that this design reliably sees only a change as large as a change of language. So "the text does not step" is not established either.**

1. **Taurus | Gemini (cut 5, family A, 17 tests): nothing passes Holm.**
   - The strongest result is the label vocabulary:
     - word-type distribution (M7): cut 5 ranks 1st of 11, panel-exchangeable p 0.0051 (Holm 0.086), leaf-side block p 0.0071 (the smallest p the block null can give);
     - word-type set (M8): rank 2, p 0.0051 (Holm 0.086), block p 0.017.
   - At sign level (10 signs, exact over 120 splits) both give p 0.025.
   - This is **not certified**. Its change curve is flat over cuts 4 to 6 (F 1.15, 1.16, 1.15), so it is a broad early-against-late contrast in the labels, not a sharp step. Drifting control text gives p values of the same size at cut 5 (see controls).
   - The ring texts show nothing at cut 5. Their smallest p is 0.13 (-y share).
   - The preregistered prediction in the review (o-initial share, `ot`/`ok` share, label length) is plainly absent:
     - labels o-initial: p 0.72 (rank 9 of 11);
     - labels `ot`/`ok`: p 0.23;
     - word length: p 0.76;
     - rings o-initial: p 0.42.
2. **A step anywhere (scan, family B): nothing passes Holm.** The closest are:
   - label glyph profile (M6), argmax cut 7, scan p 0.0035 (Holm 0.059);
   - labels -dy (M4), argmax cut 8, p 0.0045 (Holm 0.072);
   - labels -y (M3), argmax cut 7, p 0.012.

   Cut 7 is the leaf-side boundary f72r | f72v (Cancer | Leo). Cut 8 lies inside f72v. These are raw values only.
3. **Hand and bifolium.**
   - Hand cannot be tested: the ZL headers give hand 4 and no Currier language on all 12 panels.
   - The drawing step itself falls on a leaf boundary, not at Taurus | Gemini. Run through the same machinery, tubs and nudes both peak at **cut 4** (light Taurus f71v | dark Taurus f72r1). That is the boundary between leaf f71 and the f72 foldout (tub F 392 at cut 4 against 49 at cut 5; tub T2 p 0.0013 and 0.002, block p 0.007 and 0.029 at cuts 5 and 4).
   - No text measure has its largest change at cut 4. The ring-opener share comes closest (argmax 4, T2 at cut 4 p 0.030, block 0.10, not Holm).
   - The near-misses in the labels sit at or near the f72r | f72v leaf-side boundary (cut 7), not at the drawing step.
4. **Controls.**
   - The machinery is calibrated:
     - shuffled panel order: false-positive rate at most 0.07;
     - words shuffled across panels: T4 at most 0.06; T2 at most 0.08 except rings -dy 0.09, labels -y 0.11 and labels glyph profile 0.105, slightly above the preregistered 0.08 bar (none of these is a headline result).
   - It locates a spliced Bede | Dante change at cut 5 for word length, glyph profile and vocabulary in both streams (T2 p 0.0013, block 0.007, scan 0.0022).
   - It fails the preregistered positive controls for realistic shifts:
     - The issue's planted 0.15 o-initial shift is located by the scan in 0% of label replicates and 16.5% of ring replicates. Planted at cut 5, it reaches T2 p < 0.05 in 65% and 90% of replicates, but the Holm level in 0% and 1%.
     - Replacing 30% of the words with other Voynich label or ring words is located in at most 35% of replicates (label glyph profile). It is detected at cut 5 at the Holm level in 29-30% (label vocabulary) and 0-1% (rings).
   - By the preregistered rule, the null is therefore **uninformative for every measure**.

So the review's production-phase prediction (the text steps with the tubs and the clothing) gets no support. Its content reading (the drawing changes, the text does not) is not confirmed either, because the test cannot see a step of the predicted size (0.10 to 0.20 in o-initial share). The one suggestive signal, early labels against late labels, is broad and is the size that drift produces in controls.

## Material and method

- **Corpus 10b,** `voynich_all`, panels f70v2 (Pisces) to f73v (Sagittarius) in book order. Two streams per panel:
  - star labels (`lt == label`): 350 words, 17 to 41 per panel;
  - ring texts (`lt == circle`): 964 words, 61 to 123 per panel, 36 ring lines with at least 5 words.
- **Measures:**
  - M1 o-initial share;
  - M2 `ot`/`ok` share;
  - M3 -y share;
  - M4 -dy share;
  - M5 mean word length in units;
  - M6 glyph unigram+bigram profile (Jensen-Shannon distance);
  - M7 word-type distribution (JS distance);
  - M8 word-type set (Jaccard distance);
  - M9 ring opener `ot`/`ok` (round 43).
- **Statistic.** The two-group PERMANOVA pseudo-F of the panels before and after a cut, from the 12 x 12 panel distance matrix. Panels are unweighted.
- **Tests:**
  - T1: rank of cut 5 among the 11 cuts;
  - T2: exact null over all 792 five-panel left sets (panel-exchangeable);
  - T3: exact null over the 5,040 orders of the 7 leaf sides as blocks (f70v, f71r, f71v, f72r, f72v, f73r, f73v), the #293 block null;
  - T4: maximum over cuts against 10,000 random panel orders.
- **Physical cuts:** quire J | K = cut 2, K | L = cut 10; leaf-side boundaries at cuts 2, 3, 4, 7, 10 and 11. Cut 5 is inside f72r.

## Results

### Per panel (`results71/tests.json` → `values`)

| panel | sign | tub | labels o- | labels ot/ok | labels -y | labels -dy | rings o- | rings ot/ok | ring opener ot/ok |
|---|---|---|---|---|---|---|---|---|---|
| f70v2 | Pis | .97 | .74 | .69 | .34 | .14 | .37 | .32 | 2/3 |
| f70v1 | Ari | 1 | .68 | .60 | .40 | .12 | .38 | .30 | 0/2 |
| f71r | Ari | 1 | .82 | .82 | .47 | .12 | .53 | .45 | 2/3 |
| f71v | Tau | 1 | .50 | .36 | .27 | .14 | .44 | .40 | 1/3 |
| f72r1 | Tau | .27 | .57 | .39 | .39 | .13 | .40 | .37 | 3/3 |
| f72r2 | Gem | 0 | .84 | .77 | .45 | .13 | .38 | .32 | 3/3 |
| f72r3 | Can | 0 | .63 | .10 | .27 | .05 | .41 | .29 | 4/4 |
| f72v3 | Leo | 0 | .71 | .47 | .62 | .09 | .48 | .42 | 2/3 |
| f72v2 | Vir | .03 | .68 | .29 | .48 | .23 | .38 | .34 | 3/3 |
| f72v1 | Lib | 0 | .80 | .40 | .63 | .20 | .46 | .37 | 3/3 |
| f73r | Sco | 0 | .63 | .57 | .67 | .27 | .30 | .18 | 1/3 |
| f73v | Sgr | 0 | .52 | .35 | .52 | .26 | .34 | .26 | 3/3 |

Before | after cut 5 (unweighted panel means): labels o-initial .66 | .69, labels `ot`/`ok` .57 | .42, rings o-initial .42 | .39, ring opener .53 | .86.

### Tests at cut 5 and the scan (17 tests)

| test | F at cut 5 | rank of 11 | T2 p (Holm) | T3 block p | cut 4: T2 / T3 | scan p (Holm) | argmax cut | word-shuffle z at cut 5 |
|---|---|---|---|---|---|---|---|---|
| labels M1 o- | 0.12 | 9 | 0.72 (1) | 0.67 | 0.83 / 0.77 | 0.75 (1) | 11 | -0.64 |
| labels M2 ot/ok | 1.55 | 4 | 0.23 (1) | 0.21 | 0.12 / 0.086 | 0.18 (1) | 3 | +0.15 |
| labels M3 -y | 4.50 | 5 | 0.063 (0.88) | 0.21 | 0.11 / 0.28 | 0.012 (0.18) | 7 | +0.89 |
| labels M4 -dy | 1.29 | 7 | 0.27 (1) | 0.35 | 0.37 / 0.42 | 0.0045 (0.072) | 8 | +0.03 |
| labels M5 length | 0.11 | 8 | 0.76 (1) | 0.72 | 0.84 / 0.71 | 0.94 (1) | 9 | -0.35 |
| labels M6 glyph profile | 2.86 | 5 | 0.0088 (0.13) | 0.045 | 0.038 / 0.20 | 0.0035 (0.059) | 7 | +10.3* |
| **labels M7 word types** | 1.16 | **1** | **0.0051 (0.086)** | **0.0071** | 0.0081 / 0.029 | 0.014 (0.18) | 5 | +2.83 |
| **labels M8 type set** | 1.14 | **2** | **0.0051 (0.086)** | 0.017 | 0.010 / 0.029 | 0.018 (0.21) | 6 | +2.58 |
| rings M1 o- | 0.70 | 6 | 0.42 (1) | 0.44 | 0.39 / 0.48 | 0.31 (1) | 10 | -0.23 |
| rings M2 ot/ok | 1.91 | 4 | 0.20 (1) | 0.22 | 0.28 / 0.33 | 0.074 (0.77) | 10 | +0.49 |
| rings M3 -y | 2.87 | 5 | 0.13 (1) | 0.32 | 0.50 / 0.60 | 0.20 (1) | 11 | +0.84 |
| rings M4 -dy | 0.42 | 4 | 0.54 (1) | 0.65 | 0.93 / 0.95 | 0.33 (1) | 11 | -0.38 |
| rings M5 length | 0.54 | 5 | 0.48 (1) | 0.71 | 0.75 / 0.91 | 0.36 (1) | 7 | -0.36 |
| rings M6 glyph profile | 1.06 | 7 | 0.33 (1) | 0.38 | 0.46 / 0.58 | 0.013 (0.18) | 9 | +0.36 |
| rings M7 word types | 1.03 | 7 | 0.30 (1) | 0.39 | 0.62 / 0.76 | 0.25 (1) | 11 | +0.71 |
| rings M8 type set | 1.01 | 8 | 0.42 (1) | 0.44 | 0.77 / 0.87 | 0.070 (0.77) | 9 | +0.39 |
| rings M9 opener | 3.09 | 4 | 0.16 (1) | 0.30 | 0.030 / 0.10 | 0.28 (1) | 4 | +0.97 |
| *drawing: tub* | 49.0 | 2 | 0.0013 | 0.0071 | 0.0020 / 0.029 | 0.0037 | **4** | |
| *drawing: nude* | 6.8 | 2 | 0.019 | 0.071 | 0.0040 / 0.029 | 0.047 | **4** | |

Own-shuffle (words shuffled across panels, 200 seeds) of F at cut 5, summarised as mean, sd, z and ratio:
- Labels M7: 1.005, 0.053, +2.83, ratio 1.15.
- Labels M8: 1.007, 0.053, +2.58, ratio 1.14.
- \*Labels M6 is z +10.3 only because a word shuffle removes all between-panel differences, so F at every cut sits far above it (F at cut 7 is 4.31). The panel-level nulls T2 and T3 are the right comparison.

Sign level (10 signs, cut after Taurus, exact over 120 splits): labels M7 p 0.025, M8 0.025, M6 0.050, M3 0.125; every ring measure p ≥ 0.18.

## Controls (`results71/controls.json`)

**Negatives:**

| control | false-positive rate at p < 0.05 |
|---|---|
| shuffled panel order, 200 replicates | T2 0.02-0.07, T4 0.015-0.06 (all 17 within 0.08) |
| words shuffled across panels, 200 seeds | T2 0.03-0.08 except rings M4 0.09, labels M3 0.11 and labels M6 0.105 (above the 0.08 bar; none is a headline result); T4 0.015-0.06 |

**Positive A (issue #295): 0.15 o-initial shift planted at a random cut (200 replicates per stream).**
- Located by the scan (scan p < 0.05 with the argmax at the planted cut): labels 0%, rings 16.5% (23% within one cut).
- Planted at cut 5:
  - T2 p < 0.05 in 65% (labels) and 90% (rings) of replicates;
  - Holm level (0.0029) in 0% and 1%;
  - block p < 0.05 in 75% and 40%.
- **Fails the 80% bar.** Between-panel spread in o-initial share (labels .50 to .84) is as large as the planted shift.

**Positive B: vocabulary replacement from non-zodiac Voynich labels (849 words) or ring words (1,431 words).**

| plant | best located rate (scan) | cut 5: T2 at Holm level / T2 < 0.05 / block < 0.05 |
|---|---|---|
| 15%, labels | M6 10%, M8 9% | M7 26% / 99% / 84%; M8 25% / 98% / 91%; M6 12% / 100% / 86% |
| 30%, labels | M7 16%, M8 16%, M6 12% | M7 29% / 98% / 85%; M8 30% / 98% / 89%; M6 35% / 100% / 91% |
| 15%, rings | M6 11% | all ≤ 0.08 / ≤ 0.17 |
| 30%, rings | M6 13.5% | M2 1% / 46% / 51%; M7 0% / 25% / 20% |

None reaches 80%. A 30% change of label vocabulary at cut 5 gives T2 p < 0.05 and a block p < 0.05 in most replicates, as the real labels do, but reaches the 17-test Holm level in under a third.

**Positive C: spliced texts at cut 5 (consecutive words, real counts).**
- Bede | Dante: word length, glyph profile and vocabulary (M5-M8) all pass in both streams, with T2 p 0.0013, block 0.0071, rank 1 and scan 0.0022 located at cut 5. Rate measures M2-M4 and M9 do not apply to Latin and Italian spelling.
- Bede | Caesar (same language): rings M6-M8 pass in the same way; labels only M7 and M8 at T2 p 0.013 and 0.004, rank 2, located at cut 4.

**Language controls dealt as consecutive text into the panel skeleton: the drift baseline.**

| control | measures with T2 p < 0.05 at cut 5 (of 17) | pass Holm, T2 | pass Holm, scan |
|---|---|---|---|
| Bede | 3 | 0 | 0 |
| Bede, offset 20,000 | 4 | 0 | 0 |
| Dante | 1 | 0 | 0 |
| Dante, offset 20,000 | 1 | 0 | 0 |
| encrypted Bede | 3 | 0 | 0 |
| Timm-style generator | 14 | 5 | 2 |
| Voynich, words shuffled | 0.03-0.11 per measure (above) | | |

Continuous natural text gives a nominal p < 0.05 at cut 5 on 1 to 4 measures out of 17. The self-copying Timm generator drifts and "steps" at cut 5 on 14 of them (5 pass Holm). The Voynich label vocabulary (2 measures at p 0.005, nothing passing Holm) sits between the natural texts and the generator. On its own it cannot tell a production step from slow drift along the writing order.

## Figure

`results71/step.png`:
- Top: per-panel shares (o-initial, `ot`/`ok`, ring opener) with the round-64 tub and nude shares in grey.
- Middle: -y and -dy shares and word length.
- Bottom: pseudo-F by cut for all 17 tests and the two drawing attributes, each scaled to its own maximum. Cut 5 is solid red, cut 4 dashed red, leaf-side boundaries dotted.

The drawing curves peak sharply at cut 4. The label vocabulary curves are flat plateaus over cuts 3 to 8.

## Deviations

- **D1. Language controls added.** The splice control Bede | Caesar and two offset versions of the language controls (Bede and Dante from word 20,000) were added to show drift at a second position. They were not in the preregistration.
- **D2. M9 missing values.** No panel lacked a qualifying ring, so the rule that fills a missing panel with the mean was never used.

## Limits

- Only 12 panels.
  - The panel null has 792 left sets.
  - The block null has a minimum p of 0.007, so it can never pass a 17-test Holm on its own. It was used as a gate.
- Label samples are small (17-41 words per panel). The between-panel spread of every rate measure is as large as the shifts the review expected, so even a real 0.15 change would usually be missed.
- Hand and Currier language do not vary over the zodiac, so "aligns with hand" cannot be asked. Only leaf side and quire are available, and with 7 leaf sides and 3 quires they are coarse.
- Book order, sign order, gathering and painter remain confounded. The drawing step at cut 4 coincides with the f71 | f72 leaf boundary.
- K39 near-copy rate (in the review's list) was not measured.
- Panels are unweighted. f71r (17 labels) counts as much as f72r3 (41).
