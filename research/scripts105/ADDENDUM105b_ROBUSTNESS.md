# Round 105b: post-results robustness addendum (dated 2026-11-22, POST-RESULTS)

**Labelled post-results.** Written after round 105's results were merged (PR #434). It answers Gemini's third-pass attack on the preregistration (Section 3, items 1-6, which arrived after the results). Nothing here changes round 105's preregistered labels. Every number below is a robustness check chosen after the results were known.

- Code: `scripts105/1056_addendum105b.py`, plus small additions:
  - `1050_controls.py`: `build_jitter`;
  - `1052_align.py`: `--voy-start uniform`, `--only-voynich`.
- Results: `results105b/` (`t1_robust.json`, `t2_robust.json`, `t3_robust.json`, `g1_jitter.json`, `em_uniform_start.json`, logs).
- Work files: `results105b/work/`, git-ignored.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Which verdicts change

| Test | Round 105 label | After 105b | What changes |
|---|---|---|---|
| T1 | inconclusive (instrument) | **unchanged** | The mapping variants leave everything in place (B23 0.723-0.728). The claim "B separates spaces as well as herbal A hand 1" does **not** survive a uniform width start: B23 0.578 vs A1 0.605, both below the hand-written controls (0.618-0.623). That reading depends on the font v3 start and is withdrawn as a general statement. G1 is not an artefact of clean stacking: overlap, jitter and skew give 0.63, and the mapping still agrees at 0.94. |
| T2 | closure survives | **unchanged on G; not confirmed on W** | Without any cross-section or cross-Currier fallback: D_rl G z +3.7, p 0.005, on 731 of 748 gaps. Page-only matching keeps 190 pairs and has no power (matched G z +1.85 < 3). On W, the prose controls' metric, the Voynich gap is not significantly weaker than its matched reference (p 0.14; 0.050 in round 105). |
| T3 | undecided | **unchanged** | The secondary narrowing of line-final glyphs on tight lines survives mid-line normalisation (all 0.94) and within-page terciles (0.92 / 0.95). m stays at 0.83-0.85 and y at 0.91-0.92. The group MGN drops to non-significant within page (0.93, p 0.13), because n goes the other way (1.07). Still no m/g/n vs y difference (p 0.41-0.98). Merged finals are about 4 points more frequent on tight lines (p 0.03). |

## (1) Mapping: excluded and re-mapped pages (T1)

Round 105 already excluded the four round-46 pages. Further variants:
- the 22 round-105 shift candidates excluded;
- round 106's 19 `t4_mapping_check` flagged pages excluded;
- the same 19 pages re-mapped by round 106's best offset and re-aligned with round 105's EM widths;
- both lists excluded.

| Variant | B23 pages | B23 AUC S vs N | B23 anchored | A1 pages | A1 AUC | A1 anchored | hand 1 all |
|---|---|---|---|---|---|---|---|
| base (4 round-46 pages out) | 59 | 0.727 | 0.919 | 64 | 0.715 | 0.757 | 0.676 |
| + 22 round-105 candidates out | 54 | 0.728 | 0.918 | 48 | 0.732 | 0.781 | 0.678 |
| + round-106 flagged out | 53 | 0.726 | 0.917 | 52 | 0.707 | 0.746 | 0.665 |
| round-106 offsets applied | 59 | 0.723 | 0.916 | 65 | 0.691 | 0.728 | 0.660 |
| both lists out | 50 | 0.727 | 0.916 | 38 | 0.724 | 0.779 | 0.667 |

- B23 does not move. Hand 3 (all tracked pages) is unaffected by design.
- Applying round 106's offsets *lowers* A1 (0.715 to 0.691). For these ink-gap data, the offsets do not look like corrections. That is not proof either way.

## (2) Uniform width start on the Voynich (T1), and mid-line normalisation (T3)

### T1 with a uniform start

The run uses the same EM as the CATMuS controls.

| Set | AUC S vs N | AUC (S or U) vs N | anchored S junctions |
|---|---|---|---|
| B23 | **0.578** | 0.575 | 1 |
| B hand 2 | 0.587 | 0.583 | 1 |
| B hand 3 | 0.573 | 0.570 | 0 |
| A1 | **0.605** | 0.596 | 2 |
| hand 1, all pages | 0.580 | 0.574 | 5 |
| CATMuS hand-written, uniform start (round 105) | 0.623 | | |
| CATMuS on harder pseudo-pages, uniform start | 0.618 | | |

- With matched starts, the Voynich is a little *below* real medieval handwriting.
- B is not above A1.
- Round 105's "B at least as well as A1" holds only with font v3 widths, which come from Voynich crops. It is withdrawn as a general reading.
- The instrument's AUC depends heavily on the width prior. This confirms that the absolute numbers are not interpretable.

### T3 normalised by mid-line widths

Each final glyph's width (piece / scale) is divided by the median mid-line width of the same glyph in the same hand and section. If fewer than 5 tokens exist, the reference falls back to the hand, then to the glyph.

- **Coverage at threshold 0.7:** hand × section 701, hand 16, glyph 69, dropped 16.
- **Coverage at 0.9:** 37 of 125 dropped. m, g and n have almost no mid-line tokens (they are line-final glyphs).

| Threshold 0.7 | m | n | y | MGN | all | MGN vs y |
|---|---|---|---|---|---|---|
| mid-line norm, pooled terciles | 0.84 (0.77-0.91), p < 0.001 | 0.96 | 0.92 (0.87-1.00), p 0.003 | 0.89 (0.84-0.95), p 0.012 | 0.94 (0.90-0.98), p 0.002 | p 0.93 |
| mid-line norm, within-page terciles | 0.85 (0.75-0.95), p 0.001 | 1.08 | 0.91 (0.87-0.97), p 0.002 | 0.95 (0.87-1.02), p 0.25 | 0.95 (0.91-0.98), p 0.012 | p 0.41 |

## (3) Graded spacing: (S or U) vs N, and the U share

| Set | AUC S vs N | AUC (S or U) vs N | U share of boundaries |
|---|---|---|---|
| B23 | 0.727 | 0.718 | 7.8% (1,184 / 15,091) |
| B hand 2 / hand 3 | 0.722 / 0.731 | 0.713 / 0.723 | 7.7% / 7.9% |
| A1 | 0.715 | 0.702 | 9.7% (322 / 3,308) |
| hand 1, all pages | 0.676 | 0.666 | 8.9% |

- Counting comma spaces as boundaries lowers every AUC by about 0.01.
- A1 has somewhat more comma spaces than B (9.7% vs 7.8%).
- No conclusion in round 105 rested on dropping U.

## (4) G1 is not an upper bound from clean stacking

The five CATMuS manuscripts were rebuilt as 34 harder pseudo-pages: 64 px line crops at a 52 px pitch (the darker pixel wins where lines overlap), vertical jitter sd 4 px, horizontal jitter ±25 px, and the page rotated 0.6° while the pipeline is told 0.

| | clean stacking (round 105) | overlap + jitter + skew |
|---|---|---|
| row mapping agreement | 0.98 | 0.94 (526 / 560) |
| AUC, serif start | 0.637 | 0.631 |
| AUC, uniform start | 0.623 | 0.618 |

Per manuscript (serif start): Ff.1.28 0.666, lat. 14650 0.645, Germ. Oct. 511 0.742, Canon. Ital. 160 0.634, Ms.1.808 0.633.

- Row mapping costs a little, but the AUC is limited by the alignment, not by row finding.
- G1 still fails.

## (5) T2 without cross-section or cross-Currier fallback; W reported for the Voynich

All gap junctions (page null): G z +1.10, P +1.41, W +1.29.

| Matching | pairs (page / same cell / dropped) | matched gaps G / W z | RL-matched G / P / W z (median of 30; sd) | D_rl G z, p | D_rl W z, p |
|---|---|---|---|---|---|
| round 105 (page, then cell, then anywhere) | 184 / 546 / (18 anywhere) | 1.03 / 1.30 | 8.13 / 2.59 / 4.49 | +4.75, 0.005 | +1.89, 0.050 |
| page, then same section × Currier only | 180 / 551 / 17 | 0.41 / 1.35 | 7.76 (1.23) / 2.77 / 5.03 (0.94) | **+3.71, 0.005** | +1.05, 0.14 |
| page only | 190 / 0 / 558 | 1.67 / 0.44 | 1.85 (0.60) / 1.99 / 2.08 | +0.56, 0.27 | +1.06, 0.13 |

Matched pairs by cell (no fallback): herbal A 491 / 494, herbal B 150 / 157, biological B 58 / 58, pharmaceutical A 25 / 25.

- Gemini's worry was herbal A gaps matched to stars or biological lines. Under no fallback every match stays in its own section × Currier cell, and the G closure stands.
- Page-only matching keeps a quarter of the gaps, and its reference coupling is too weak to test (G z +1.85; the preregistered power rule needs 3).
- **On W**, the metric that carries the prose controls, the Voynich gap (W z +1.3) is lower than its matched within-line reference (+5.0), but the difference is not significant (p 0.14). The closure finding rests on G, as in round 86. W points the same way but does not confirm it on its own.

## (6) T3: within-page terciles, drop-out of merged finals, final-word width

- **Within-page terciles, font v3 normalisation (threshold 0.7, 726 finals):** m 0.83 (0.76-0.98), y 0.92 (0.87-0.96), n 1.07, MGN 0.93 (0.83-0.99, p 0.13), all 0.92 (0.89-0.95, p 0.001). MGN vs y p 0.98. At 0.9, 65 finals: all 0.88, y 0.88, MGN 1.06 (17 lines).
- **Drop-out of the final glyph** (not alone in the last piece) by within-page thirds of the room after the last ink (R_right; independent of merging):
  - all finals: tight / mid / loose 0.748 / 0.679 / 0.705; tight minus loose +0.043, p 0.031;
  - MGN: +0.041, p 0.19;
  - y: +0.046, p 0.12.

  By the left end of the last piece there is no difference (all +0.002). Merged or touching finals are slightly more common on tight lines, which is what compression would do. The censoring is small: about 4 points against a 70% baseline.
- **Whole final-word width** (from the anchored space junction to the last ink, normalised by the word's font v3 width, within-page thirds by room before the word; 379 words at threshold 0.7):
  - all 0.90 (0.85-0.96), p 0.001;
  - y 0.90 (0.83-1.01);
  - n 0.81 (0.69-0.89);
  - m 1.05 (0.93-1.10);
  - MGN 0.92 (0.83-1.03);
  - MGN vs y p 0.81.

  At threshold 0.9 only 8 words are measured.

**Reading.**
- Line-final material is about 5-10% narrower on tight lines. This holds under every normalisation and tercile choice, and for whole final words too.
- Merged finals are slightly over-represented on tight lines.
- No variant separates m/g/n from y, so Gemini's expected effect remains unmet. The preregistered label stays "undecided": the 0.9 positive control failed.

## Limits

- Every check here is post hoc and was chosen after the results.
- The shift lists (round 105, round 106) come from weak length or OCR-signature detectors.
- Page-only T2 matching is underpowered.
- Mid-line references for m and g barely exist, so their mid-line normalisation falls back to the glyph level.
