> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 64: zodiac wheel figures, attributes against position (issues #109, #124)

Preregistration: `scripts64/PREREG64_ZODIAC_FIGURES.md` (merged first, PR #270). Scripts are in `scripts64/`, tags and inventories in `data64/`, numbers in `results64/`. No meaning is assigned to any figure, star, colour, label or glyph.

## Verdict

**Within a wheel, the figure attributes show no decan, degree or lag-3 structure that these tests can see. The variation that exists runs between panels, not around the ring.**

1. **Position around the ring: no structure found.** No runs, lag-3 or decan-block test (ring-rotation null) passes for nude/clothed, tub, headwear or star colour (raw p 0.08 to 1.0; Holm 1.0).
   - **The runs test (T1) is informative for tub, headwear and star colour.** A planted 10-figure decan block with a 0.6 rate difference is detected in 83-90% of simulations, and the observed rings are not more clustered than within-ring shuffles: headwear 90 runs against 91.6 ± 5.3, star yellow 98 against 102.8 ± 5.8.
   - **The decan-block test is underpowered.** Under the calibrated ring-rotation null (T3b) it detects only 24-62% of planted d = 0.6 decans, below the preregistered 80% bar. Its null result is therefore not informative on its own.
   - **Two decan variants are invalid.** The within-sign permutation versions (T3a and the start-free T3) fire on 95-100% of shuffled controls. They are miscalibrated, because the rings of one panel differ in composition. Their small p values (for example tub start-free p 0.0005) say nothing about decans.
2. **Ring (inner vs outer): one pass, from a single panel.** Tub vs ring passes Holm (chi-square 14.4 against 3.2 ± 1.6, p 0.0005, Holm 0.025). The whole effect is f72r1 (dark Taurus), where 4 of 5 inner figures stand in tubs and 0 of 10 outer figures do; every other panel is all-tub or no-tub. Headwear vs ring is p 0.076, and star colour and nude are null. Hand side vs ring (p 0.0013, Holm 0.064) comes from Pisces' inner ring, and the hand tag is unreliable (see below).
3. **Sign properties: no link.** Nothing passes for element, masculine/feminine (equal to day/night house here) or Ptolemy's solar/lunar half. The best raw p is nude vs solar half, 0.048 (Holm 1.0).
4. **Labels: no link.** The star labels (ZL `Lz`) do not go with the figure attributes. For o-prefix (T7a), p 0.23-0.66. For shared first-two-glyph prefixes (T7b), p 0.26-1.0. The 24 label types that recur on two or more panels do not sit at the same ring position (spread 0.451 against 0.412 ± 0.058, p 0.75).
5. **Between panels, the convention changes along the book (the project owner's comment; secondary, not blind).** The share of figures in tubs falls with book order, and the share of nudes rises:
   - Tubs: Pisces 97%, Aries 100%, Taurus 63%, then 0-3% from Gemini to Sagittarius (Spearman -0.73, exact p 0.022).
   - Nudes: 91%, 31%, 62%, then 86-100% (Spearman +0.81, p 0.0075).

   It is a step, not a gradient. Book order, season, quire and painter cannot be told apart.

So the answer to "do attributes vary with position in the wheel in a structured way?" is **no evidence found** for decans, degrees or a period of 3. Where the runs test has power, the result is a real negative. For decan blocks it is a weak negative, because the valid test detects only about half of strong planted blocks. The one ring effect is a single panel. The large differences are between panels and along the book.

## Owner's words (verbatim, issue #109)

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

the project owner: [project hypothesis, see Research Questions in the ledger]

Against his observations:
- **Crown on 72v.** There is a crown on f72v1 (Libra, image `72v-part-2`), 12 o'clock outer ring. The blind tagger also found crowns on f72r3, f72v3 and f73v, and beaded bands on 18 figures, mostly f72v1, f72v2, f73r and f73v.
- **Star colours.** By the round-24 pigment classifier, 136 stars are yellow, 133 unpainted, 14 green and 5 another pigment. Green is concentrated on f71v (5 of 15) and f72v1 (3).
- **Unpainted panels.** f72v2 (Virgo) has no painted star at all (28 of 28 none), and f71r has 1 yellow of 15. Both pages are faded, so part of this may be the classifier.
- **[project hypothesis, see Research Questions in the ledger]** Not tagged (preregistered limit).

## Material and method

- **Panels.** 12 wheels on 8 images. The month names (data24) fix the signs. Round 39 had swapped the Pisces and dark-Aries image names, and this round uses the image content.
- **Inventory.** Three fresh agent sessions recorded every ring figure's head, body, box, star and ring band on gridded full-resolution crops (`data64/INVENTORY_BRIEF.md`, `data64/inventory_<panel>.json`), and checked them on overlays (`results64/overlay/`).
  - **Counts.** 301 figures: 299 ZL labels, plus one inferred figure under the hole on f72v1, one extra on f72v3 (two inferred under the fold) and one extra on f72r2.
  - **Ring split.** f73r and f73v were split at 1,000 px into the 4 top figures outside the text circle and the 16 between the circles. This matches f72r2 and the ZL groups 4/16/10 (`results64/inventory_edits.json`). The split was done before tagging.
- **Label links (independent check of the inventory).** ZL label groups map onto the inventory rings with the exact counts on 9 of 12 panels (off by one on 3). 297 of 298 linked labels lie within 25 degrees of their figure, and the mean ring offset is 2.9 to 11.6 degrees (`results64/labels.json`).
- **Tags.** Each figure was cut out, rotated head-up, given a red ring at the head and a cyan cross at its star, and placed on random-coded sheets (seed 6400). A fresh agent session tagged clothing, container, headwear, star link and hand from the sheets alone (`data64/TAG_BRIEF.md`, neutral wording, no page, position or hypothesis). A different fresh session tagged a random 20% (60 figures, seed 6401) with new codes.
- **Star colour.** The round-24 classifier over the star box, with the 15% cut. The 5% cut gives identical classes, and 30% moves one star.

### Agreement (pass 1 vs blind pass 2, 60 figures; `results64/kappa.json`)

| attribute | pass 1 (all 301) | kappa, binary | kappa, full | status |
|---|---|---|---|---|
| clothing (nude vs clothed) | nude 242, clothed 37, unclear 22 | 1.00 (n 51) | 0.84 | ok |
| container (tub vs none) | tub 78, none 222, other 1 | 1.00 (n 57) | 0.87 | ok |
| headwear (any vs none) | none 183, cap 82, band 18, crown 4, unclear 14 | 0.55 (n 53) | 0.47 | moderate |
| star link (hand vs line) | free 149, hand 129, line 11, none 12 | -0.05 (n 23) | 0.31 | **unreliable** |
| hand side (left vs right) | none 160, right 126, left 12, unclear 3 | undefined (pass 2 had no left; 100% agreement on 23) | 0.19 | **unreliable** |

Posture was computed from the inventory geometry: 292 upright, 0 inverted, 9 sideways. It has no variation, so it was not tested.

## Results

### Position around the ring (within-ring permutation unless stated; 10,000 draws)

| attribute | T1 runs (obs / null ± sd, p lower) | T2 lag 3 agreement (p upper) | T3b decan blocks, ring-rotation null (p) | T4 attribute × ring (p) | Holm (best of these) |
|---|---|---|---|---|---|
| nude | 20 / 24.4 ± 2.4, p 0.076 | 0.910 / 0.924, p 0.98 | 28.3 / 26.3 ± 3.4, p 0.56 | 4.87 / 5.30, p 0.52 | 1.0 |
| tub | 6 / 6.0 (only 3 mixed rings), p 1.0 | p 1.0 | p 1.0 | **14.4 / 3.16 ± 1.6, p 0.0005** | **0.025 (T4)** |
| headwear | 90 / 91.6 ± 5.3, p 0.45 | 0.656 / 0.663, p 0.70 | 24.9 / 24.6 ± 4.1, p 0.45 | 23.6 / 15.7 ± 5.2, p 0.076 | 1.0 |
| star yellow | 98 / 102.8 ± 5.8, p 0.26 | 0.624 / 0.632, p 0.71 | 34.6 / 39.8 ± 5.5, p 0.83 | 17.1 / 15.7 ± 5.2, p 0.36 | 1.0 |
| star hand (unreliable) | 12 / 13.0, p 0.50 | p 1.0 | p 0.89 | 9.96 / 4.25, p 0.023 | 1.0 |
| hand left (unreliable) | 8 / 9.0, p 0.49 | p 1.0 | p 0.99 | 16.7 / 4.29, p 0.0013 | 0.064 |

T2 lag 10: no ring has 21 or more figures, so the family uses the sign-sequence version (T2l10s, deviation D3). All p values are 0.45 or higher, and it has no power (see controls). The Holm family has 50 tests; only tub:T4 passes.

Tub by ring, per panel: f70v2 19/19 outer, 9/10 inner; f70v1, f71r, f71v all 100%; **f72r1 0/10 outer, 4/5 inner**; f72v2 inner 1/12; all other panels 0.

### Sign proportions (10 signs; T5 exact permutation, two-sided; T6 exact Spearman, two-sided)

| attribute | Pis | Ari | Tau | Gem | Can | Leo | Vir | Lib | Sco | Sgr | masc. p | solar half p | element p | trend rho (p) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nude | .91 | .31 | .62 | .86 | 1 | 1 | 1 | 1 | 1 | 1 | 0.72 | 0.048 | 0.90 | +0.81 (0.0075) |
| tub | .97 | 1 | .63 | 0 | 0 | 0 | .03 | 0 | 0 | 0 | 0.84 | 0.17 | 0.97 | -0.73 (0.022) |
| headwear | .64 | .90 | .62 | .28 | .11 | .08 | .29 | .30 | .23 | .13 | 0.87 | 0.095 | 0.98 | -0.60 (0.073) |
| star yellow | .69 | .40 | .47 | .31 | .64 | .65 | 0 | .17 | .67 | .75 | 0.85 | 0.75 | 0.086 | +0.10 (0.79) |

Sign-property sources: Ptolemy, *Tetrabiblos* I.12, I.17, I.18 (trans. F. E. Robbins, Loeb 1940); Alcabitius (al-Qabisi), *Introduction to Astrology*, Differentia I (ed. and trans. C. Burnett, K. Yamamoto, M. Yano, Warburg Institute 2004). On these 10 signs the diurnal/nocturnal house equals masculine/feminine, so it was tested once.

### Labels (`results64/tests.json` → `labels`)

| attribute | linked figures | o-initial rate (attr / not) | T7a MH log OR (obs / null ± sd, p) | T7b shared-prefix diff (p) |
|---|---|---|---|---|
| nude | 277 | 0.74 / 0.83 | 0.84 / -0.04 ± 0.67, p 0.23 | p 0.45 |
| tub | 296 | 0.87 / 0.73 | 0.87 / 0.05 ± 0.72, p 0.42 | p 0.39 |
| headwear | 285 | 0.81 / 0.74 | -0.12 / 0.01 ± 0.34, p 0.66 | p 0.26 |
| star yellow | 286 | 0.73 / 0.80 | -0.36 / -0.00 ± 0.33, p 0.24 | p 1.0 |

Own-shuffle summary for T7a (nude, 30 seeds × 1,000): mean -0.032, sd 0.020. Recurring labels (T7c, 24 types on two or more panels): circular spread 0.451 against 0.412 ± 0.058 for per-ring rotations (z +0.68, p 0.75). They do not share degree positions. The o-prefix background is from rounds 36 and 43: zodiac labels mostly begin `ot`/`ok`/`o`.

## Controls (`results64/controls.json`, `results64/t3free_negative.json`)

Positive, planted decan block (one 10-figure block per sign at rate p + d/2, the rest at p - d/2; 200 replicates, 2,000 null draws), detection rate at p < 0.05:

| attribute (rate) | T1 d 0.4 / 0.6 | T3b d 0.4 / 0.6 | T3 start-free d 0.6 | T2l10s d 0.6 | lag-3 plant, T2l3 | ring plant d 0.4, T4 |
|---|---|---|---|---|---|---|
| nude (0.87) | 0.18 / 0.40 | 0.24 / 0.24 | 0.985 | 0.00 | 0.71 | 1.00 |
| tub (0.26) | 0.49 / 0.89 | 0.36 / 0.54 | 1.00 | 0.00 | 1.00 | 1.00 |
| headwear (0.36) | 0.35 / 0.90 | 0.25 / 0.62 | 1.00 | 0.00 | 1.00 | 1.00 |
| star yellow (0.47) | 0.29 / 0.83 | 0.18 / 0.48 | 1.00 | 0.00 | 0.97 | 1.00 |
| star hand (0.92) | 0.05 / 0.06 | 0.06 / 0.11 | 0.50 | 0.01 | 0.06 | 0.65 |
| hand left (0.09) | 0.04 / 0.11 | 0.14 / 0.20 | 0.80 | 0.01 | 0.09 | 0.59 |

Negative: observed tags shuffled within ring (T4: within panel), 100 replicates. False-positive rate at p < 0.05:
- **Calibrated (at most 0.08):** T1, T2l3, T2l10s, T3b and T4, for all attributes.
- **Miscalibrated:** T3a (within-sign permutation) gives 1.00, 1.00, 0.00, 0.95, 0.08 and 1.00 for nude, tub, headwear, star yellow, star hand and hand left. T3 start-free gives 0.99, 1.00, 0.38, 0.52, 0.32 and 0.99. These two are not valid tests of decan position here.

Reading of the controls:
- T1 and T2 lag 3 are informative for tub, headwear and star yellow.
- T3b is weak.
- The T3 start-free version meets the preregistered 80% bar, but it fails its negative control, so the bar does not rescue the decan test.
- T4 is strong.
- Nude, star hand and hand left are too unbalanced for the position tests to have power.
- Natural-text controls do not apply to drawing attributes. The own-shuffles are the round-10 null (10,000 draws, 30-seed summary for T7).

## Figure

`results64/wheels.png` shows all 12 panels schematically: each figure at its clock angle on its ring.
- Fill colour: star colour.
- Square: in a tub.
- Black edge: clothed.
- Red tick: headwear.

## Deviations

- **D1. Pass-1 tags.** The preregistration said one pass "by the author". The pass-1 tags were made by a fresh agent session from the same blind coded sheets as pass 2, which is more blind. The tiles carry a red ring at the head and a cyan cross at the star, so the tagger knows which figure and star are meant.
- **D2. Posture.** Computed from the inventory head and body points (deviation from 45 degrees off the radial direction), not tagged by eye. No figure is inverted.
- **D3. T2 lag 10.** No ring has 21 figures (the largest is 20), so the family used the lag-10 agreement on the sign sequences. It has no power.
- **D4. Extra negative control.** The negative control for the start-free T3 was missing from the preregistered list. It was added after the main run (`646_t3free_negative.py`).
- **D5. Ring relabel.** f73r and f73v were relabelled from 2 to 3 rings by radius before tagging (`inventory_edits.json`).

## Limits

- Taggers and inventory makers are agent sessions, not human experts.
- Three attributes are weak or excluded:
  - Star link and hand are unreliable (kappa below 0.4).
  - Headwear is moderate (0.55).
  - Expression ([project hypothesis, see Research Questions in the ledger]) was not tagged.
- The red head marker sits at about 115 px around the head centre and may hide a cap brim.
- Faded pages (f72v2, f71r, parts of f72v3) and folds lower star-colour and tag quality. Seven figures are inferred from gaps and labels.
- The decan tests have limited power at these sizes: 15- and 30-figure signs, attributes that are constant over whole panels, and nude and tub rates near 0 or 1 within most panels.
- Only 10 signs exist. Sign tests have at most 252 or 25,200 distinct permutations.
- The book-order trend (T6) was not blind (see the prereg disclosure). Order, season, quire and painter are confounded.
- ZL clock positions are half-hour steps. The label links agree well with the figures, but each one is an alignment, not a reading.
