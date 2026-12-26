# Round 105: ink-level replication of rounds 81, 86 and 87 outside herbal A hand 1

Tests from Gemini's second-look review (`var/review_in/gemini_second_look_2026-11-22.pdf`, Section 5 tests #1, #2, #9; Section 8 open question 1), taken as written. Preregistered in `scripts105/PREREG105_INK_REPLICATION.md` (PR #431, merged before any round-105 statistic on labelled junctions). Code `scripts105/` (`lib105.py`, `1050_controls.py`, `1051_pages.py`, `1052_align.py`, `1053_t1_stats.py`, `1054_t3_compression.py`, `1055_t2_closure.py`); results `results105/` (`t1.json`, `t2.json`, `t3.json`, `em.json`, `em_d2.json`, `pages_used.json`, run logs); per-page work files in `results105/work/` (git-ignored, rebuilt by the scripts in order). CPU only, at most 2 processes, `nice -n 10`.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

| Test | Preregistered label | What the numbers say |
|---|---|---|
| **T1** R81 ink gaps on Currier B (hands 2, 3) | **Inconclusive (instrument)**: gates G1 (hand-written control), G2 (degraded print) and G4 (row mapping) fail | B pages separate S from N exactly as well as herbal A hand 1 under the same instrument (AUC 0.727 vs 0.715 all junctions; anchored 0.919 vs 0.757). The instrument only reaches 0.62-0.75 on real hand-written Latin/Italian with known word breaks, so Gemini's absolute thresholds (AUC 0.75, F1 0.55) are out of reach for any script here; Gemini's rule reads "falsified" (0.727 < 0.75) but is not interpretable. |
| **T2** R86 drawing-gap closure, run-length matched (R86b) | **Closure survives** (all gates pass) | Gap G z +1.0 vs within-line junctions with identical run lengths and line position +8.1 (sd 1.1, 30 draws); D_rl z +4.7, p 0.005. Prose wrapped around the same holes stays open in 90/90 seeds. |
| **T3** final-glyph compression (R87 R_left vs R_right) | **Undecided**: at the preregistered anchoring threshold (0.9) the planted 15% compression is detected in only 3% of seeds | At threshold 0.7 (deviation D3; planted control detected 100%, mid-line negative control flat) final glyphs on tight lines are narrower: all finals ratio 0.93 (0.89-0.97), m 0.80, y 0.94, MGN 0.89; **m/g/n do not differ from y** (p 0.75). Carried by hand 3 (stars). |

What carries forward:

1. **R81 is not a herbal-A-hand-1 artefact.** On one instrument (stroke tracer, font v3 widths, space-blind alignment), Currier B pages in hands 2 and 3 separate transcribed spaces from word-internal junctions at least as well as herbal A hand 1: all junctions AUC 0.727 vs 0.715, anchored 0.919 vs 0.757; on the 39 pages not in round 81, 0.722 (anchored 0.914); on round 81's own 20 B pages, 0.750 (0.937); hand 2 0.722, hand 3 0.731. The absolute level is set by alignment noise: the same pipeline gives 0.62-0.75 on five real medieval hands and 0.91 on degraded incunable print (D2). Voynich B (0.727) sits inside the hand-written range.
2. **Drawing-gap closure is not a run-length artefact.** Matching every gap junction to an uninterrupted-line junction with the same number of words to the left and to the right keeps within-line coupling at G z +8.1 against +1.0 across the gap (difference 7.1 z units; Gemini's expected effect >= 5).
3. **Tight-line final glyphs are slightly narrower (secondary threshold), but not class-specific.** About 7% over all finals, concentrated in hand 3; m (0.80) and y (0.94) do not differ significantly. It therefore does not explain why R87's m/g gradient follows the right end of the last glyph. On these lines the m/g frequency gradient is small on both edges (OR per third toward tight: R_left 1.06, R_right 1.17).

## Data and instrument (as preregistered, deviations below)

- Ink: round-96 stroketrace book run (centrelines with widths; learned fusion, unchanged). Controls traced with the same tool and settings.
- Rows: manifest pages (90): round-17/22 line geometry in the stroketrace frame. Other pages: rows rebuilt from the trace (strip peaks of glyph-sized components, deskewed frame), mapped to `voynich_running` 10b paragraph lines by a monotone DP on ink width vs expected width (font v3, no spaces) plus a vertical-spacing term.
- Pieces: maximal ink runs in the x-height core band; gaps = blanks between them.
- Alignment: units (spaces removed) to pieces by forward-backward over (units, pieces) groupings scored by piece width only; two EM rounds of unit widths and move priors (one EM group per hand). **G** = expected blank at the junction / (line scale x median unit width). **Anchored** = most probable state posterior >= 0.9.
- Pages: 155 Voynich pages pass (`results105/pages_used.json`); excluded the 4 round-46 off-by-one pages (f31r, f35r, f49r, f57r) and 12 tracked pages under the 60% line gate. 2,782 Voynich lines and 953 control lines used (|log ink ratio| < 0.30).
- **B23** (primary): 59 Currier B pages in hands 2 and 3: 39 new tracked pages (20 stars, 13 biological, f76r, 4 herbal, f94r) + 20 round-81 manifest pages. 13,907 S, 61,501 N, 1,184 U junctions.

## T1: Currier B ink-gap replication (Gemini #1)

### Gates

| Gate | Rule | Result | Pass |
|---|---|---|---|
| G1 hand-written control (CATMuS: Cambridge UL Ff.1.28, BnF lat. 14650, Berlin Germ. Oct. 511, Bodl. Canon. Ital. 160, Strasbourg Ms.1.808; 34 pseudo-pages, 593 lines) | pooled AUC >= 0.80 | 0.623 (D2 serif start: 0.637) | **no** |
| G2 degraded print (Mazarine Inc. 59, 300 lines, blur/fade/noise/dropout) | AUC >= 0.85 | 0.704 (D2: **0.913**; clean print 0.709 / D2 0.925) | **no** (yes under D2) |
| G3 labels permuted within line, 30 seeds | 0.50 +- 0.03 | B23 0.501 (sd 0.003), real z +72.9; hand-written 0.503; A1 0.507; degraded print 0.502 | yes |
| G3 fake word-internal boundaries, 30 seeds | 0.50 +- 0.03 | B23 0.500; hand-written 0.505 (D2 0.503) | yes |
| G4 tracked mapping vs manifest geometry, B manifest pages | agreement >= 0.80 | 0.716 (292/408) | **no** |

G4 fails on the herbal B pages (11 of 16 have 0% agreement: drawings break the text rows). On the five stars/biological manifest pages agreement is 0.95 (197/207); on the control pseudo-pages 0.98. All 34 non-herbal tracked B pages are stars, biological or text-only.

G1/G2: the space-blind width-only alignment places few junctions confidently (anchored share: Voynich 1%, hand-written controls 0%, print 2%; D2 print 50%), so G is an expectation spread over neighbouring blanks. D2 (post hoc, declared): re-starting the controls from a printed serif font's widths fixes print (0.91-0.93) but not handwriting (0.62-0.75): joined cursive letters and narrow medieval word spaces are hard for this instrument. That is a property of the instrument, not of the Voynich.

### Main table (all junctions, no anchoring filter; [anchored subset])

| Set | pages | S / N | AUC S vs N | AUC not-anchored | ink F1 | one-glyph rule vs ink F1 | one-glyph vs transcription F1 | Ashman D (blanks) | median G N / U / S |
|---|---|---|---|---|---|---|---|---|---|
| **B23** | 59 | 13,907 / 61,501 | **0.727** [0.919, 192 S] | 0.724 | 0.448 [0.788] | **0.409** [0.685] | 0.833 | 1.69 | 0.46 / 0.59 / 0.77 |
| B23 new pages | 39 | 11,293 / 50,388 | 0.722 [0.914] | 0.719 | 0.443 | 0.402 | 0.835 | 1.66 | 0.46 / 0.58 / 0.76 |
| B23 round-81 pages | 20 | 2,614 / 11,113 | 0.750 [0.937] | 0.747 | 0.471 | 0.429 | 0.834 | 1.90 | 0.49 / 0.65 / 0.82 |
| B hand 2 | 36 | 5,849 / 24,959 | 0.722 [0.926] | 0.720 | 0.448 | 0.400 | 0.840 | 1.75 | |
| B hand 3 | 23 | 8,058 / 36,542 | 0.731 [0.914] | 0.727 | 0.448 | 0.422 | 0.827 | 1.67 | |
| A1 (hand 1 manifest, herbal A) | 64 | 2,986 / 12,548 | 0.715 [0.757] | 0.714 | 0.449 [0.653] | 0.333 [0.521] | 0.836 | 1.85 | 0.47 / 0.58 / 0.78 |
| hand 1 all pages | 86 | 4,535 / 18,900 | 0.676 [0.690] | | 0.418 | 0.368 | 0.835 | 1.57 | |
| hand 5 | 5 | 518 / 2,334 | 0.638 | | 0.349 | 0.619 | 0.807 | 1.65 | |
| CATMuS hand-written pooled | 34 | 3,430 / 16,052 | 0.623 (D2 0.637) | | 0.342 | 0.527 | | 1.68 | |
| CATMuS per manuscript (D2) | | | Ff.1.28 0.681, lat.14650 0.649, Germ.Oct.511 0.745, Canon.Ital.160 0.618, Ms.1.808 0.671 | | | | | | |
| Inc. 59 print clean (D2) | 15 | 709 / 4,604 | 0.709 (0.925) [D2 anchored 0.989] | | | | | 1.74 | |
| Inc. 59 print degraded (D2) | 15 | 727 / 4,696 | 0.704 (0.913) [D2 anchored 0.983] | | | | | 1.76 | |

Gemini's rule on B23: AUC 0.727 < 0.75 and one-glyph-vs-ink F1 0.409 < 0.55, so it reads "falsified" (`verdict_rule_outcome` in `t1.json`). Hand-written Latin/Italian give 0.62-0.75 through the same pipeline (their one-glyph F1 is not comparable: Latin letters are not boundary-predictive), so the rule cannot tell a word-spaced script from this instrument's noise. That is what the gates are for, and the preregistered label is "inconclusive (instrument)".

Gemini's expected effect: Ashman D > 1.5 holds for B23 (1.69) but equally for every control (1.68-1.85), so label-free blank bimodality does not discriminate here. Gemini's anchored prediction (AUC >= 0.95 and F1 >= 0.77): B23 anchored AUC 0.919 and anchored one-glyph-vs-ink F1 0.685 (192 anchored S); not met, though closer than A1 (0.757 / 0.521).

### By section (all junctions [anchored])

| Section | pages | AUC | anchored |
|---|---|---|---|
| stars | 25 | 0.739 | 0.919 |
| biological | 16 | 0.713 | 0.899 |
| text-only | 3 | 0.765 | 0.758 |
| herbal | 106 | 0.688 | 0.765 |
| pharmaceutical | 4 | 0.603 | 0.646 |

On this instrument the ink spacing is at least as informative on Currier B stars and biological pages as on herbal A; the herbal pages are the weakest (drawings interrupt rows).

### Round-46 shift check (coordinator request)

The four pages reported by round 46 (f31r, f35r, f49r, f57r) are excluded. All other manifest pages were checked by a length signature (ink width of manifest line L against the expected width of ZL line L+k, k = -2..+2; `shift_check` in `t1.json`). The detector is weak: it flags 2 of the 4 known pages (f49r ratio 0.29, f57r 0.16) and misses f31r (0.80) and f35r (0.82); on stars/biological manifest pages it flags nothing. Unconfirmed candidates (best k != 0, ratio < 0.5, >= 8 lines), all herbal: hand 1 f13v, f19v, f23v, f29v, f30r, f3v, f45v, f51r, f52r, f52v, f56r, f56v, f6r, f6v, f7v, f87r; hand 2 f34r, f34v, f40r, f50r, f50v; hand 5 f48v. They are candidates for an eye check, not findings. Dropping all of them: B23 0.728 (54 pages), A1 0.732 (48 pages).

## T2: run-length-matched drawing-gap closure (Gemini #2, R86b)

748 gap junctions on 111 pages (round 86 `gap_map`). Each gap junction is matched to an ordinary junction from a line without any drawing gap with identical (a, b) = words from the last interruption / to the next interruption (capped 8+; in a gap-free line this is also the same line position): same page 184, same section x Currier cell 546, anywhere 18 (first draw).

| Set | G z | P z | W z |
|---|---|---|---|
| gap junctions (page null, 1,000 perms) | **+1.03** | +1.47 | +1.30 |
| RL-matched within-line, median of 30 draws (sd) | **+8.13** (1.05) | +2.59 | +4.49 |
| D_rl (matched minus gap), z / p | **+4.75 / 0.005** | +0.07 / 0.51 | +1.89 / 0.050 |
| gap, bifolium null | +0.63 | +1.60 | +1.43 |
| RL-matched, bifolium null (10 draws) | +7.86 | +2.92 | +4.76 |
| D_rl, bifolium null | +3.51 / 0.005 | | +2.06 / 0.035 |

Cells (single matched draw): herbal A (494 gaps) gap G +0.97 vs RL-matched +3.46, D_rl z +1.40, p 0.095; herbal B (157) +2.43 vs +5.22, D +1.50, p 0.060. Both point the same way; neither is significant alone.

Controls (30 seeds each; round 86 generators on the Voynich layout and gap positions; medians):

| Control | gap W z | RL-matched W z | gap G z | rule | met |
|---|---|---|---|---|---|
| NAT Herbarium (prose wrapped around the holes) | +48.4 | +40.6 | +2.9 | gap W >= 3 and D_rl W p > 0.05 | 30/30, 30/30 |
| NAT Bede | +12.3 | +11.4 | +0.9 | same | 30/30, 30/30 |
| NAT Pittura | +46.9 | +40.6 | +3.1 | same | 30/30, 30/30 |
| "prose drops to 0" (gap W < 2) | | | | falsifier | 0/90 |
| SEG Herbarium / Bede / Pittura (entry-per-segment) | -0.3 / -0.1 / +0.1 | +41.8 / +37.9 / +40.2 | | gap W < 2 and D_rl W p < 0.05 | 29, 26, 30 of 30 |
| VSHUF (Voynich shuffled within page) | -0.2 | -0.6 | RL-matched G -0.1 | \|RL G\| < 2 | 27/30 |

All gates pass. G of the RL-matched reference is +8.1 (>= 3, powered). Gemini's falsifier ("cross-gap G matches short-run within-line G (p > 0.05)") is not met (p 0.005), nor is "prose-around-holes drops to 0" (0/90). Gemini's expected effect (>= 5 z units) is met (7.1).

## T3: final-glyph horizontal compression (Gemini #9)

**Primary (preregistered, anchoring >= 0.9).** Only 125 lines have an anchored final glyph (36 mid-line tokens). The positive control (15% compression planted on two thirds of the 42 tight-third finals) re-measures only 23 of them (median measured width ratio 0.852), and the paired ratio change is detected in 1 of 30 seeds (0.03; gate 80%). Label: **undecided**. For the record: all finals ratio 0.86 (0.78-0.95), p 0.004; MGN 0.84 (0.65-1.06); y 0.89 (0.77-0.98); MGN vs y p 0.45.

**Secondary (deviation D3: anchoring >= 0.7).** 802 finals; 2,270 mid-line tokens with a third. Positive control: planted on 268 tight finals, 200 re-measured (median measured width ratio 0.855); **detected in 30/30 seeds**, median planted-over-real ratio 0.913. Negative control (mid-line tokens assigned their line's third): all 0.99 (0.97-1.02), n 1.01 (0.92-1.08), y 0.97 (0.92-1.04), MGN 1.01; every CI contains 1 and every value is within 1 +- 0.05: pass.

| Final class | n tight / mid / loose | width ratio tight / loose | 95% CI (page bootstrap) | p (perm within page) |
|---|---|---|---|---|
| m | 44 / 52 / 39 | **0.80** | 0.75-0.98 | 0.005 |
| g | 5 / 4 / 5 | 0.97 | 0.68-1.09 | 0.57 |
| n | 34 / 12 / 33 | 0.96 | 0.90-1.07 | 0.82 |
| y | 92 / 106 / 109 | **0.94** | 0.86-0.98 | 0.007 |
| MGN | 83 / 68 / 77 | **0.89** | 0.82-0.96 | 0.030 |
| all finals | 268 / 267 / 267 | **0.93** | 0.89-0.97 | 0.001 |
| MGN vs y (difference of log ratios) | | -0.05 | | 0.75 |

By hand and section (ratio, CI): hand 1 (197) all 0.97 (0.89-1.05), MGN 0.93, y 0.98; hand 2 (212) all 0.96 (0.91-1.04), MGN 0.88 (0.82-1.00), y 0.94; **hand 3 (352) all 0.89 (0.83-0.94), MGN 0.84 (0.77-0.97), y 0.85 (0.76-0.95)**; herbal (263) 0.98 / 0.91 / 0.96; biological (131) 0.92 / **0.82 (0.66-0.90)** / 0.95; stars (368) **0.89 / 0.83 / 0.86**.

R87's frequency gradient on these lines: P(final m or g) tight / mid / loose third by R_left 0.183 / 0.210 / 0.165 (OR per third toward tight 1.06); by R_right 0.201 / 0.202 / 0.154 (OR 1.17).

Reading: at the secondary threshold Gemini's falsifier ("width ratio is 1.00 across all classes") is not met: finals on tight lines are about 7% narrower. Gemini's expected effect ("differs for m/g/n vs y") is not met: it is a property of line-final glyphs in general, mostly in hand 3 (stars), not seen in hand 1. Because all classes narrow alike, compression cannot make the m/g class frequency follow the right edge rather than the left. It does not resolve R87's R_left/R_right discrepancy, beyond showing that R_right is slightly enlarged on tight lines by compressed final glyphs. The R87 gradient itself is weak on these lines (OR 1.06 / 1.17).

## Deviations

- **D1** (coordinator, round 46, PR #430): f31r, f35r, f49r, f57r excluded (round-17 mapping off by one line); a shift check on all manifest pages is reported above with its weak sensitivity.
- **D2** (post hoc, after G1/G2 failed): controls re-aligned from a printed serif font's advance widths (Noto Serif) instead of a uniform start, the analogue of font v3 for the Voynich. Reported in `t1.json` (`d2_controls`, `gates_d2`); G2 passes under D2, G1 still fails. The preregistered label is unchanged.
- **D3** (post hoc): T3 also reported at anchoring >= 0.7, because at 0.9 the positive control fails for lack of anchored finals. The preregistered label stays "undecided".
- EM grouping: the prereg said "pooled over the analysis set"; EM was run per hand family (hands 1, 2, 3, 5, other) so each hand keeps its own font v3 start; controls one group per manuscript.
- G4 was computed over all B manifest pages as preregistered (fails, 0.716); the non-herbal subset (0.95) is reported, not substituted.

## Limits

- **The instrument is the main limit.** A width-only alignment with no glyph recognition places only about 1% of Voynich junctions with posterior >= 0.9. Gaps at all junctions are posterior-averaged, which compresses every AUC toward 0.5. That is why absolute thresholds borrowed from round 81 (whose aligner used round-22 glyph classes) do not transfer. Relative comparisons on one instrument (B vs A1, sections, hands) are the usable output.
- Row mapping on tracked pages is length-based. It agrees with the manifest geometry on stars/biological pages (0.95) but not on herbal pages with drawings. Tracked herbal B pages (f31v, f33v, f40v, f46v, f94r) are in B23; without them B23 is 0.727 (`B23_new_nonherbal`).
- The hand-written controls are pseudo-pages of stacked CATMuS line crops (polygon masks filled with the line's own background). Their transcriptions are graphemic with abbreviation signs; spaces are the editors'. The print control is one incunable. No Voynich-like hand with known word breaks exists.
- T3 measures one piece per glyph. A final glyph merged with its neighbour or split into two pieces is not measured, so at threshold 0.7 the measured set is 29% of lines. Font v3 widths normalise glyph classes; the scale s is line-specific.
- The shift detector is weak (2 of 4 known pages). Herbal-page line mappings remain the least certain part of every image round.
