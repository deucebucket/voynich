# Round 87 preregistration: ink extent of word-final glyphs and the m/g room gradient (issue #328, refs #290)

Written 2026-11-21 and merged before any round-87 gradient or tail number is computed. Refs #328 (review 2 proposal 5, `review/REVIEW_69_79.md` section 5; detail `review/parts69/PART_A_line_grammar_70_72_73_79.md` sections 3 and 6.2) and #290. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

Round 73's only positive result is an image room gradient: on the 90 boxed pages, lines with less right-margin room end in m/g more often (P(G) 0.119 / 0.180 / 0.203 by tightness third, odds ratio 1.51 per third, Holm 0.004). Round 73 itself lists the weakness: the gap is measured from the last ink to the page edge, and if final m and g are drawn with a longer exit stroke (tail) than other final glyphs, their gap shrinks by construction with no room effect at all. The effect is concentrated in g (about 25 g-final lines, OR 2.45) which has a long tail stroke. This round measures the ink extent of final glyphs and recomputes the gradient with the gap measured to the glyph body, tail excluded.

**Question.** Does the m/g room gradient survive once glyph-specific ink extent is controlled?

**Predictions.** Real room effect: OR on the body gap stays near 1.5 and appears for m as well as g. Ink-extent artefact: OR near 1.0, and the final-glyph tails of m/g are longer than those of n, y, r, l.

Known before this file (disclosure): all round-73 numbers (the OR 1.51, thirds, g 2.45, m 1.27, z values, 90-page herbal-A dominance); the round-22 / round-81 alignment and box machinery; the coverage numbers below (how many lines have an ink record and a plausible glyph box); the distribution of box width / x-height and of stroke width / x-height of final glyphs; a look at 36 random final-glyph masks (m, g, n, y, r, l) with a candidate body edge drawn, used only to see that stroke width is 25-35% of x-height and that a threshold of 0.35 x-height would sit at one stroke width (hence the stroke-width rule below). No gradient, no odds ratio and no tail-by-glyph table was computed on these data before this file, on the real labels.

## Data

- **Line population**: exactly round 73's H1 set: round 47 boxed eligible lines with indent <= 3 (`scripts73/common73.py::image_recs`, 802 lines, 90 pages; 798 lines on 88 pages enter the within-page thirds).
- **Final-glyph records** (`scripts87/870_build.py`): for every word-final unit of the 1,241 round-22 lines (9,148 words), round 81's builder and many-to-many aligner (`scripts81/811_ink_gaps.py`, unchanged: corpus 10b units aligned to the round-22 glyph pieces, spaces removed) give the image pieces that own the unit. A unit is **isolated** if the alignment operation holds that unit alone and 1 to 3 pieces. The glyph box is the union of its pieces. The ink mask is the round-22 line ink (`tools/glyphs/segment.line_ink`, parameters of `voynich_manifest.json`) restricted to the components inside the box columns. Built: 6,978 records (884 line-final, 99 m, 22 g among them); 863 units have no piece and 1,305 are not isolated (for example m or g merged with the previous glyph; m 80, g 14 of these). Excluded units are excluded from every analysis; this is a selection (limits).
- **Measured set S**: round-73 lines whose line-final word ends in an isolated unit whose piece is the line's last piece, and whose box width / x-height lies in [0.4, 3.0] (quality filter fixed from the width distribution: 5th to 95th percentile of final boxes is 0.62 to 3.57, the filter drops the implausible tails). Expected size 515 lines on 90 pages (83 with >= 3 lines): G 78 (m 63, g 15), Y 182, O 255; hands 1 / 2 / 3 / 5 = 345 / 132 / 24 / 14, mostly herbal A; the result cannot speak for the other hands and sections.
- **Hands and cells**: as the corpus-10b line metadata (`hd`, `se`, `cu`).

## Ink extent of a final glyph

For one glyph mask (rows x columns, box columns only): column ink count c(x). **Body columns** are those with c(x) >= 1.5 sw, sw = the line's stroke width (`segment._stroke_width`, median horizontal run length of the ink in the x-height band; sw is 25-35% of the x-height on these pages). A flat or curved exit stroke is one stroke thick (c about sw); a vertical or diagonal body stroke is thicker. The **body right edge** x_b is the right edge of the last body column; a mask with no body column counts as all body. **Tail** = box right edge - x_b (px), reported in x-heights and in glyph widths of the line (w, as round 47: manifest line width / (units + spaces)). Sensitivity: thresholds 1.25 sw and 2.0 sw.

Report: per final unit (n >= 20 per cell) and position (line-final vs mid-line word-final): n, median total width, body width and tail in x-heights, share with tail >= 0.2 x-height. Test: tail of m/g against tail of the other final glyphs, line-final and mid-line, as AUC (P(tail_mg > tail_other)) with a 1,000-resample page bootstrap CI; and m/g line-final against m/g mid-line.

## Gradient measures (all on S, identical lines, identical thirds machinery)

Round 73's statistic, unchanged code (`common73.gradient`): tightness thirds within page by rank (0 = most room), within-page trend T with y = 1 for class G (last unit m or g) vs all other lines, 5,000 within-page permutations, odds ratio per third with page fixed effects and 1,000 page bootstraps, Holm. Page edge **E** = 90th percentile over the page's round-73 lines of the x1 of the line's last round-22 piece (ink edge, all round-73 lines, not only S). Gaps in glyph widths w, as round 47.

- **R_raw**: max(0, E - last ink x1) / w. The round-73 measure re-expressed on ink; must reproduce the round-73 direction on S.
- **R_body (primary)**: max(0, E - x_b) / w. The gap to the glyph body.
- **R_left**: max(0, E - left edge of the final glyph box) / w. The room before the final glyph, independent of its ink (the issue's second form).
- **Sensitivity**: R_body with thresholds 1.25 / 2.0 sw; E fitted over S only; hand 1 only and hand 2 only (reported when >= 150 lines and >= 25 G); m-final and g-final alone.
- **R_class (secondary, all 798 round-73 lines)**: the round-73 gap plus the class median tail: for the line's last unit u, add median tail_w(u, line-final) / 1 (tail in w units from the S records; classes with < 10 records get the all-other median). Uses every round-73 line, so it is not limited to S, and removes the glyph-specific artefact by class rather than by instance. Compared with the round-73 H1 (OR 1.51) on the same 798 lines.
- **Retention** rho = ln OR(R_body) / ln OR(R_raw) on S, with a 1,000-resample page bootstrap CI (both ORs on each resample). Also the same for R_left.

**Primary family (Holm over 3, one-sided alpha 0.05, G vs all):** R_body, R_left, R_class. R_raw on S is the reference for the verdict, not a test.

## Controls (ink-level, on the real masks, real geometry; 100 seeds each, 1,000 permutations per test)

Pseudo-labels: the real G labels permuted among the lines of the same page (same page share, no relation to room). Tails are planted by appending a horizontal stroke of length T and thickness sw to the right edge of the glyph at the mean row of its rightmost ink column, in the mask itself; the measurement then runs on the modified mask exactly as on the real one.

- **C1 tail recovery (measurement)**: plant T = 0.5 and 1.0 x-height on every record of S; the measured tail must rise by T within +-20% (median) and the body right edge must move by <= 0.1 x-height (median).
- **C2 positive (artefact removal)**: pseudo-G lines get a tail of T = 0.5, 1.0, 1.5 x-height (random labels, so no real room effect). R_raw must show an induced gradient: detection (p < 0.05) at T >= the smallest T that reaches >= 80%. At that T, R_body must read flat: false-positive rate <= 10% and mean z within +-1. If no T reaches 80% raw detection the control is vacuous and the verdict is undecided.
- **C3 negative (random classes)**: pseudo-labels with no tails, and pseudo-labels with a tail planted on a random 25% of lines independent of the label: R_raw and R_body both flat (false-positive rate <= 10%, mean z within +-1).
- **C4 room retained**: labels drawn with P(G) = logistic(a + beta t) on the real body-gap thirds, OR 1.5 and OR 3.4 per third (round 73 PC-Latin range 3.4-6.7; the Bede-with-abbreviation layout of the issue cannot be given ink masks, so the room effect is planted into labels on real geometry instead: deviation from the issue text, stated here), a tail of 1.0 x-height planted on a random 25% of final glyphs independent of the label. R_body must recover the planted OR (mean estimate within +-0.25 of 1.5; >= 2.5 at 3.4); detection rate reported (power at this n).
- **C5 class negatives (real data)**: the same R_raw / R_body / R_left test on each other final class with >= 40 lines in S (y, n, l, r): reported; the issue's prediction is that n-final does not lean the same way.

If C1, C2, C3 or C4 fails, the verdict is labelled "not certified". If R_raw on S does not reproduce the round-73 direction (OR >= 1.3) the verdict is undecided (the subset does not carry the effect).

## Decision rule (on S, primary measure R_body; retention rho and the CIs decide)

- **Survives**: R_raw(S) OR >= 1.3, R_body OR >= 1.3 and Holm-significant, rho >= 0.75, and the m-only OR on R_body > 1.
- **Attenuated**: Holm-significant R_body with OR in [1.15, 1.3), or rho in (0.25, 0.75).
- **Largely ink extent**: R_body OR < 1.15 with Holm p >= 0.05, or rho <= 0.25, with R_raw(S) >= 1.3 and the m/g tail test (AUC > 0.5, CI excluding 0.5) pointing at longer m/g tails.
- **Undecided (power or instrument)**: anything else (R_raw(S) < 1.3, a failed control, or the rho CI spanning both survives and largely-ink).

State the effect as a bound: at about 500 lines the OR CI half-width is about 0.4.

## Outputs

`scripts87/870_build.py` (records), `871_extent.py` (ink-extent tables and the tail tests), `872_gradient.py` (gradients, retention, R_class, per hand), `873_controls.py` (C1-C5), `common87.py`, `874_verdict.py` (Holm, verdict, figure). Results in `results87/` (`final_glyphs_summary.json`, `extent.json`, `gradient.json`, `controls.json`, `verdict.json`, `tables.md`, `extent.png`). Report: `scripts87/REPORT87_INK_EXTENT.md`. Seeds: 8701 + offsets. Threads 1 (<= 2), CPU only, nice 10; no network.
