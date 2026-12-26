# Round 97: is closure at line breaks and drawing gaps a distance effect? (#370, #325)

Preregistered in `scripts97/PREREG97_CLOSURE_DISTANCE.md` (PR #387, merged before any round-97 Voynich dependence statistic was computed). Scripts `scripts97/common97.py`, `971_voynich.py`, `972_controls.py`, `973_verdict.py`. Results `results97/` (`voynich.json`, `controls.json`, `verdict.json`, `tables.md`, `decay.png`, run logs; the derived record cache `_cache97.json` is not committed, `build()` rebuilds it).

No decipherment is claimed and no meanings are assigned. Only glyph-pair dependence, ink distances and their relation are measured.

## Verdict

**Preregistered verdict: UNIT at line breaks (partial); drawing-gap half inconclusive (instrument).**

- **Line breaks fall below the distance curve.** In-line spaces keep a floor of dependence out to the widest in-line gaps: the far level F (mean of the two widest of five width bins, about 1.2 to 1.9 piece widths) is +0.103 bits [+0.076, +0.130], z +7.5. Line breaks are at +0.018 [-0.015, +0.052], z +1.1 (n 731): 0.085 bits below F (z -3.6, Holm p 0.0004), and below the fitted curve's prediction at their own distance (-0.073, z -2.7, p 0.004, at the facing-edge distance, median 44 piece widths; -0.086, z -3.5, at the line pitch, median 2.3 piece widths, the shortest distance between the two lines). The curve has a plateau (F = 0.60 of E2, preregistered rule 0.5). A pure distance effect predicts the in-line floor, about 0.09 bits, for a line break; breaks are at null. **Line-break closure (K42 / C1) is not a distance effect** at the distances the ink lets us measure.
- **Drawing gaps: inconclusive (instrument).** The D gate failed: the closed-line generator UNIT reads BELOW at D in only 9 of 30 seeds (need 24). Only 135 of the 242 ZL drawing gaps on the 90 imaged pages get a measurable drawing width. Voynich numbers, for the record: D +0.051 [-0.046, +0.148] (z +1.0) at median width 2.4 piece widths, against its distance-matched in-line references +0.112 [+0.000, +0.223]; D - matched -0.056 (z -0.7); D - F -0.052 (z -1.0); all 242 D (secondary 6) +0.066 (z +2.1), D - F -0.033 (z -0.8). The point estimates sit between the in-line floor and the break, with intervals covering both. C1b is neither confirmed nor refuted by width matching here.
- **The pilot's steep decay is mostly glyph composition, not distance.** The pilot reproduces exactly on its own measure (raw round-81 gap terciles, anchored: +0.309 / +0.110 / +0.027 bits, z +24.8 / +10.4 / +2.5). With the preregistered instrument (text-free width with drawing ink removed, adjusted by an additive page + left glyph + right glyph model) the decay is weak and not significant: E1 to E5 = +0.132, +0.170, +0.132, +0.115, +0.091; E1 - F = +0.029, z +1.3, Holm 0.20. With a collider-aware null on raw widths: +0.173, +0.211, +0.117, +0.083, +0.085 (a floor remains). The narrow raw gaps are enriched for glyph pairs that both sit close and pair strongly (kerning); once the pairs are accounted for, in-line dependence is nearly flat in distance and does not reach null within the line.

**Closure, unit vs distance:** at line breaks, **unit** (a run-of-writing / line boundary removes dependence that ordinary distance does not); at drawing gaps the test has no power, so the distance question for C1b stays open.

![decay curve](../results97/decay.png)

`results97/decay.png`: the five in-line bins (95% half-sampling intervals), the M1 fit (c = +0.091, lambda at its bound 1.0), drawing gaps at their median drawing-anchored width, line breaks at the facing-edge distance (filled) and at the line pitch (open).

## Controls

30 seeds each, on the Voynich skeleton (same pages, junction types, distances); `results97/controls.json`. Gates as preregistered.

| gate | rule | D | B |
|---|---|---|---|
| G1 DIST (law decays to zero, everywhere) | reads ON >= 80% | 90% pass | 90% pass |
| G2 UNIT (floor inside lines, none at B / D) | reads BELOW >= 80% | **30% fail** | 100% pass |
| G3 PROSE (Bede / Pliny / herbarium running on) | not BELOW >= 80% in 2 of 3 | 100 / 100 / 97% pass | 97 / 100 / 83% pass |
| G4 SHUF (in-line widths shuffled within page) | decay significant <= 10% | 10% pass (at the limit) | same |
| G5 DREL (ordinary spaces relabelled as D) | D BELOW <= 10% | 3% pass | n/a |

| control | D readings | B readings | median E1 / F | median D / B excess |
|---|---|---|---|---|
| DIST | ON 27, INCONCL. 3 | ON 27, INCONCL. 2, BELOW 1 | 0.087 / 0.007 | 0.025 / -0.005 |
| UNIT | INCONCL. 21, BELOW 9 | BELOW 30 | 0.162 / 0.104 | 0.009 / 0.003 |
| Bede | INCONCL. 30 | INCONCL. 29, BELOW 1 | 0.018 / 0.018 | 0.015 / 0.023 |
| Pliny | INCONCL. 30 | INCONCL. 30 | 0.017 / 0.019 | -0.010 / 0.017 |
| herbarium | INCONCL. 29, BELOW 1 | INCONCL. 25, BELOW 5 | 0.063 / 0.070 | 0.030 / 0.053 |
| SHUF | INCONCL. 27, BELOW 3 | BELOW 30 | 0.122 / 0.122 | 0.054 / 0.018 |
| DREL | INCONCL. 29, BELOW 1 | BELOW 30 | 0.131 / 0.102 | 0.068 / 0.017 |

The B instrument separates the two generators (DIST: ON 27/30; UNIT: BELOW 30/30). Prose carries over at breaks (break excess equals its in-line level, e.g. Bede 0.023 vs 0.018, herbarium 0.053 vs 0.070); prose letter-pair dependence is weak (as in round 86), so this gate guards against false BELOW readings rather than adding power. SHUF and DREL read B BELOW in every seed; that is expected, not a failure: both keep the real Voynich breaks and a flat in-line floor. SHUF shows that a flat curve plus null breaks is what BELOW detects; DREL shows ordinary spaces placed in the D slot are not read as closed (1/30).

## Voynich tables

Page null, 1,000 permutations; excess with page half-sampling 95% intervals.

| set | n | mean adj. distance | G excess [95%] | z page | z bifolium | P z |
|---|---|---|---|---|---|---|
| E1 | 989 | 0.39 | +0.132 [+0.094, +0.170] | +11.7 | +11.3 | +2.1 |
| E2 | 988 | 0.77 | +0.170 [+0.128, +0.213] | +15.9 | +15.1 | +3.9 |
| E3 | 989 | 0.99 | +0.132 [+0.094, +0.170] | +12.0 | +11.6 | +3.0 |
| E4 | 988 | 1.22 | +0.115 [+0.081, +0.148] | +10.3 | +11.1 | +2.9 |
| E5 | 989 | 1.87 | +0.091 [+0.054, +0.127] | +7.9 | +7.8 | +2.2 |
| drawing gaps D | 135 | 2.37 (median) | +0.051 [-0.046, +0.148] | +1.2 | +1.1 | -0.4 |
| D matched in-line refs | 135 | 1.94 | +0.112 [+0.000, +0.223] | +2.5 | | |
| line breaks B | 731 | 44.0 (median; pitch 2.3) | +0.018 [-0.015, +0.052] | +1.3 | +1.1 | +2.2 |
| uncertain spaces U (descriptive) | 456 | 0.71 | +0.474 | +19.1 | | |

Holm family (one-sided): decay p 0.098 (Holm 0.20); far p < 1e-13 (Holm < 1e-12); D_free p 0.24 (Holm 0.24); B_free p 0.00013 (Holm 0.0004). M1: a 0.093, c 0.091, lambda 1.0 (grid bound).

Secondary analyses (preregistered, not in the verdict):

| analysis | in-line bins E1-E5 | F (z) | B - F (z) | D | readings D / B |
|---|---|---|---|---|---|
| 1 round-81 span distance (all 242 D) | 0.162, 0.247, 0.139, 0.124, 0.044 | +0.084 (+6.8) | -0.069 (-3.3) | +0.065 | INCONCL. / BELOW |
| 2 anchored S only | 0.168, 0.177, 0.147, 0.124, 0.077 | +0.098 (+5.4) | -0.084 (-3.5) | +0.052 | INCONCL. / BELOW |
| 3 undecorated (round 86 filter; S 3,844, D 71, B 305) | 0.146, 0.193, 0.151, 0.137, 0.096 | +0.116 (+7.4) | -0.092 (-3.3) | +0.087 | INCONCL. / BELOW |
| 4 raw widths, collider-aware null | 0.173, 0.211, 0.117, 0.083, 0.085 (z +14.0 ... +6.9) | | | | |
| 6 all 242 D vs F | | | | +0.066 (z +2.1), D - F -0.033 (z -0.8) | INCONCL. |
| 8 pilot replication (raw g81 terciles, anchored) | +0.309 / +0.110 / +0.027 (z +24.8 / +10.4 / +2.5) | | | | |

On the round-81 span measure (secondary 1) decay is significant (Holm 9e-5) and the widest bin drops to +0.044 (z +4.0), but the floor is still above zero and breaks are still below it. Removing line-edge glyphs (undecorated: next word y/s/d/t, previous m/g) leaves breaks below the floor (B +0.023 vs F +0.116), so the break drop is not carried by the edge forms (agrees with rounds 70 and 86).

## Limits

- **Measured range.** In-line distances reach about 2 piece widths (bins to 1.9 mean). A break is 15 to 68 piece widths edge to edge (2.3 in line pitch). "The curve" beyond the in-line range is an extrapolation; the verdict rests on the observed plateau (the widest bins are flat at about 0.09 to 0.10 bits). A decay that resumes only beyond 2 piece widths, invisible inside lines, is not excluded by data; it would have to bring 0.09 bits to null between 2 and 44 piece widths while the line-pitch comparison (2.3) already shows the drop. M1's lambda sits at its preregistered upper bound (1.0); its asymptote c equals the plateau.
- **Drawing-gap width.** The round-81 aligner often puts D junctions on plant-stem ink, so its span is not a drawing width. The drawing-anchored text-free width finds a drawing component for 135 of 242 D; faint stems are missed and some anchors may be the wrong stroke. D power is too low (gate G2 30%). C1b's distance question needs more measured drawing gaps (or a transcription-level analysis with image-measured widths for round 86's 748 junctions).
- **Excess, not z.** The curve uses G excess in bits (comparable across sets of different n); z values depend on n. Line-final and line-initial glyph distributions differ from mid-line (m/g, y/s/d/t); the undecorated secondary and rounds 70 / 86 address this, but plug-in MI capacity still differs between sets.
- **Text-free width** is a new instrument: Spearman 0.74 with the round-81 span on S; 9.6% of S junctions have ink in the junction column and are dropped. It is fixed by the round-22 ink threshold and simple size rules for drawing components.
- **G4 at its limit.** The shuffled-width negative flagged decay in 3 of 30 seeds (10%, the gate's limit).
- 90 imaged pages (mainly herbal, as round 81); one transcription (ZL3b drawing-gap marks, corpus 10b); the aligner was trained without spaces. G is the round-70 last-unit / first-unit measure; P is weak everywhere and not used.
- **What this does not show.** It does not say what a "unit" is or why the writing restarts. It says only that the drop at the line break is larger than any distance effect visible inside the line after glyph-pair (kerning) and page effects.

## Deviations

None from the preregistered analysis. The official control run repeated the disclosed pilot with the same seeds (identical DIST / UNIT / PROSE results) and added SHUF and DREL.
