# Round 87: is the m/g room gradient an ink-extent artefact? (issue #328, refs #290)

Preregistration: `scripts87/PREREG87_INK_EXTENT.md` (PR #349, merged before any round-87 gradient or tail number was computed). Code: `scripts87/` (`870_build.py`, `871_extent.py`, `872_gradient.py`, `873_controls.py`, `874_verdict.py`, `common87.py`). Outputs: `results87/` (`extent.json`, `gradient.json`, `controls.json`, `verdict.json`, `tables.md`, `extent.png`, run logs, `final_glyphs_summary.json`). Statistics are round 73's `common73` unchanged. Refs #328 (review 2 proposal 5), #290.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

**No ink-extent artefact found. The preregistered label is "undecided (power on the measured set)"; controls pass, so the label is not "not certified".** The question was whether final m and g have a longer exit stroke that shrinks the measured right-margin gap with no room effect. They do not, and the image gradient does not move when the gap is measured to the glyph body.

1. **Final m/g do not have longer tails than other final glyphs.** Tail beyond the glyph body (ink columns thinner than 1.5 stroke widths), line-final: m median 0.048 x-height, g 0.051, n 0.045, y 0.043, r 0.077, l 0.075 (`results87/tables.md`). m/g against all other final glyphs: AUC 0.472 (page-bootstrap 95% CI 0.418 to 0.536), m alone 0.475 (0.412 to 0.552), g alone 0.463 (0.347 to 0.608). Mid-line: 0.526 (0.431 to 0.611). A tail would have shown as AUC well above 0.5. Line-final m is not longer-tailed than mid-line m (0.424, 0.326 to 0.524). Tails are about 0.05 x-heights (0.07 glyph widths) for every class, against a gap spread of several glyph widths.
2. **Gap to the body leaves the gradient unchanged.** On the 504 measurable lines (83 pages, 74 G), G vs all: raw ink gap OR 1.34 per third (CI 0.92 to 2.00, z +1.53, p 0.074); gap to the glyph body OR 1.34 (0.94 to 2.01, z +1.51, p 0.082). Retention rho = 1.00; only 3.1% of lines change tightness third. Threshold sensitivity: 1.25 stroke widths identical; 2.0 stroke widths OR 1.30 (rho 0.89, CI 0.10 to 1.30). Round 73's own manifest-edge gap on the same lines gives OR 1.26 (0.87 to 1.83), so this subset carries a weaker version of round 73's effect (OR 1.51 on all 798 lines).
3. **On all 798 round-73 lines, with a class-level tail correction, the gradient stays.** Adding the median final-glyph tail of the line's last unit class (0.03 to 0.07 glyph widths) to the round-73 gap: OR 1.51 (1.16 to 2.02), z +2.84, p 0.0028, Holm 0.0084 over the three primary tests; the uncorrected round-73 gap on the same lines gives OR 1.51, z +2.89, p 0.0038; rho 1.00.
4. **Why the label is "undecided".** The preregistered rule asks for a Holm-significant body-gap result on the measured set. That set is 504 of 798 lines (aligned glyph ink for the final glyph exists for 567 of 802 lines; 515 pass the box-width filter), and the body-gap test on it reaches Holm 0.16. The planted-room control says this set detects OR 1.5 in 77% of seeds, so a non-significant OR 1.34 is expected from sampling alone. The reading that the data support is: the artefact route is closed (tails equal, thirds unchanged, controls would have caught a planted tail), and the gradient survives at its round-73 size where all lines can be used (point 3). What is not shown is that it is a room effect rather than something else.
5. **The left-edge measure does not reproduce the gradient** (room before the final glyph, `R_left`): OR 0.97 (0.67 to 1.39), z -0.14, Holm 0.59. The paired drop from the raw gap is not noise-free (change in log OR, CI -0.53 to -0.14). R_left adds the final glyph's own box width, which is noisy and differs by class (median total width 1.12 x-heights for y, 1.37 m, 1.26 g, 1.47 n), so it is not a clean control; but it is also not support. It stays an open discrepancy: the gradient is carried by where the last glyph's right end sits, not by where its left end sits.
6. **By glyph and hand (body gap).** g alone OR 2.37 (1.36 to 4.74, z +2.03, p 0.031; 15 lines); m alone OR 1.24 (0.85 to 1.84, z +0.98). The g effect cannot be a tail effect (g tail 0.051, AUC 0.46). Hand 1 (335 lines, 40 G): OR 1.72 (1.03 to 3.18, z +1.95, p 0.034, uncorrected); hand 2 (131 lines, 25 G): OR 0.87 (0.45 to 1.68); hands 3 and 5 (24 and 14 lines) not tested. The crops are mostly herbal A hand 1 and this cannot speak for the other hands.
7. **n-final leans the same way, y-final the other way.** On the same lines: n-final OR 1.39 (1.02 to 1.98, z +1.96); y-final OR 0.66 (0.48 to 0.89, z -2.87); l 0.81, r 0.92. The issue's artefact prediction (n-final stops leaning like m/g) is not met. This points to a tightness dependence of the whole final-class mix (y-final lines sit where there is room), which is what round 73's G-vs-O contrast (OR 1.46) already hinted at. It does not separate m/g from n.

Fair statement for the README: *"The line-final m/g image room gradient is not an ink-extent artefact: final m/g tails are no longer than other final glyphs' (AUC 0.47, 0.42 to 0.54), the gradient is unchanged with the gap measured to the glyph body (OR 1.34 on 504 measurable lines, retention 1.00) and with a class tail correction on all 798 lines (OR 1.51, Holm 0.0084). The measured subset has too little power to be significant on its own (Holm 0.16), the room-before-the-glyph measure is flat (OR 0.97), and n-final lines lean the same way."*

## Controls

100 seeds each, 1,000 within-page permutations. Tails are planted into the real ink masks (a horizontal stroke of stroke-width thickness appended at the glyph's right edge) and then measured with the same code. Pseudo-labels are the real G labels permuted within page.

| control | measure | result | pass mark | pass |
|---|---|---|---|---|
| C1 tail recovery, T = 0.5 and 1.0 x-heights on every record | measured tail increase / T | median 1.00 (IQR 0.98 to 1.02 at 0.5; 1.00 at 1.0) | within +-20% | yes |
| C1 | body right edge shift | median 0.0 x-height; 1.4% of records move > 0.1 | <= 0.1 median | yes |
| C2 tail on pseudo-G lines, T = 0.5 / 1.0 / 1.5 | raw gap detects (p < 0.05) | 0.78 / 1.00 / 1.00 (OR 1.74 / 2.33 / 2.89) | >= 80% at some T (smallest: 1.0) | yes |
| C2 | body gap at T 1.0 | 0.08, mean z +0.14, OR 1.05 | <= 10%, mean z within +-1 | yes |
| C2 | left-edge gap at T 1.0 | 0.03, z +0.01 | | yes |
| C3 random labels, no tail | raw / body / left | 0.01 / 0.01 / 0.02 (z -0.05) | <= 10% | yes |
| C3 random labels, tail on a random 25% of lines | raw / body / left | 0.04 / 0.00 / 0.02 | <= 10% | yes |
| C4 planted room OR 1.5, tails on a random 25% | body: detect, mean OR | 0.77, 1.67 (raw 0.69 and 1.59; left 0.69 and 1.53) | mean within 1.5 +-0.25 | yes |
| C4 planted room OR 3.4 | body: detect, mean OR | 1.00, 4.99 (raw 3.75; left 3.43) | >= 2.5 | yes |

A tail of 0.5 x-height planted on the G lines alone induces OR 1.74 on the raw gap, larger than the gradient under test, and the body gap removes it completely (OR 1.05, same value at every T since the planted stroke is thin). The real tail difference between m/g and other finals is about 0.00 x-heights. Deviation from the preregistration text: none beyond the one it states (the issue's Bede-with-abbreviation positive control cannot carry ink masks, so a room effect is planted into labels on real geometry in C4). C4's body estimator overshoots at OR 3.4 (4.99): labels were generated from the body thirds, which the body test then reuses; the raw and left estimates (3.75 and 3.43) are closer. This does not affect the pass marks.

## Tables

Full tables in `results87/tables.md`.

### Final-glyph ink extent (x-heights; body threshold 1.5 stroke widths; box width filter 0.4 to 3.0 x-heights; 6,978 records, 6,551 kept)

| unit | position | n | total | body | tail median | tail mean | share tail >= 0.2 |
|---|---|---|---|---|---|---|---|
| m | line end | 91 | 1.37 | 1.26 | 0.048 | 0.097 | 0.099 |
| g | line end | 20 | 1.26 | 1.14 | 0.051 | 0.080 | 0.100 |
| n | line end | 166 | 1.47 | 1.36 | 0.045 | 0.157 | 0.205 |
| y | line end | 302 | 1.12 | 1.04 | 0.043 | 0.083 | 0.086 |
| r | line end | 64 | 1.38 | 1.26 | 0.077 | 0.137 | 0.172 |
| l | line end | 82 | 1.26 | 1.12 | 0.075 | 0.149 | 0.134 |
| m | mid-line | 43 | 1.33 | 1.27 | 0.051 | 0.105 | 0.116 |
| n | mid-line | 796 | 1.33 | 1.24 | 0.059 | 0.109 | 0.099 |
| y | mid-line | 2,302 | 1.04 | 1.00 | 0.042 | 0.067 | 0.052 |

### Room gradient (G = last unit m or g, vs all other lines; 5,000 permutations, 1,000 page bootstraps)

| measure | lines | pages | P(G) most / mid / least room | z | p one-sided | OR per third (95% CI) |
|---|---|---|---|---|---|---|
| S raw (ink x1) | 504 | 83 | 0.117 / 0.163 / 0.169 | +1.53 | 0.074 | 1.34 (0.92-2.00) |
| S body gap (primary) | 504 | 83 | 0.117 / 0.163 / 0.169 | +1.51 | 0.082 | 1.34 (0.94-2.01) |
| S left-edge gap | 504 | 83 | 0.128 / 0.199 / 0.113 | -0.14 | 0.588 | 0.97 (0.67-1.39) |
| round-73 manifest gap, same lines | 504 | 83 | 0.117 / 0.175 / 0.155 | +1.17 | 0.134 | 1.26 (0.87-1.83) |
| R_class, all 798 round-73 lines | 798 | 88 | 0.119 / 0.180 / 0.203 | +2.84 | 0.0028 | 1.51 (1.16-2.02) |

Holm over the three primary tests (body, left, class): 0.164, 0.588, 0.0084. Retention of the raw OR on S: body rho 1.00 (CI 0.99 to 1.01, trivially, because the thirds are the same for 97% of lines), left rho -0.09 (CI -4.8 to 0.58; change in log OR -0.53 to -0.14).

![extent](../results87/extent.png)

`results87/extent.png`: (a) exit-stroke length by final unit, line end against mid-line; (b) odds ratios per room third for round 73, the class-corrected gradient on all lines, and the ink measures on the measured set (with m, g, hand 1, n and y alone); (c) planted tails on random labels: the raw gap is detected, the body gap is not.

## Limits

- **Coverage and selection.** The ink record needs the round-22 piece boxes to be aligned to the unit (round 81's aligner). 567 of the 802 round-73 lines have a line-final record; 515 pass the box-width filter; 504 enter the thirds. m or g merged into the previous glyph (80 m and 14 g of the word-final units) cannot be isolated and are lost, so any tail that merges the glyph with its neighbour is invisible. g has 15 measured lines (20 line-final records), so every g statement is small-sample.
- **The glyph pieces are crude.** Round 22's classes are unstable (adjusted Rand 0.43 to 0.47) and many boxes are wrong (about 6% of records fail the width filter; a look at 36 masks shows fragments). Tail measurement on them has noise; control C1 shows the planted tail is recovered exactly, so the method measures what it is shown, but it cannot see a tail that the segmentation cut off or one drawn as thick as the body.
- **What a "tail" is.** Defined as ink to the right of the last column thicker than 1.5 stroke widths. A tail drawn as a thick curve (a swash that is part of the glyph body) counts as body. Thresholds 1.25 and 2.0 stroke widths give the same answer, so a swash that thick would be a different glyph shape, not an exit stroke.
- **Power.** On 504 lines the CI half-width is about 0.5 and body-gap detection at OR 1.5 is 77%. The measured set does not by itself exclude OR 1.0; the all-lines correction does the work for the "survives" reading, and it assumes tails are constant within a class.
- **R_left is not understood.** It is flat on the real data and still detects planted room (69% at OR 1.5), so it is not blind. The gradient depends on the position of the right end of the last glyph, not of its left end. Whether this means a margin effect at the right end (a squeezed last glyph) or a rank artefact at small gaps was not tested.
- Mostly herbal A, hand 1 (345 of 515 lines). Hand 2 shows no gradient (OR 0.87, 131 lines). No claim about other hands or sections.
- E (the page right edge) is the 90th percentile of last-ink x1 over the round-73 lines; the sensitivity with E over the measured set only gives the same ORs (1.34, 1.34).

## What this changes

- Round 73's caveat that "the image gradient rests on ~25 g-final lines and may be a tail effect" is half answered: g's effect is not a tail effect (g tail 0.051, AUC 0.46), and the m/g class correction changes nothing. It stays a weak, unreplicated image gradient on herbal A hand 1, with OR near 1.5 on all lines and 1.3 to 1.7 on the subsets, not significant by itself on the ink subset.
- K45 and the C4 wording ("a weak image gradient is unresolved") stand; the ink-extent route to an artefact is closed. Whether the gradient is a room effect is as open as after round 73, with the added result that n-final leans the same way and y-final the other way.
