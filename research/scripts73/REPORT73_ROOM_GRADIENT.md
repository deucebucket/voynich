# Round 73: room gradient for line-final m/g, with a reflowing scribe (issue #290)

Preregistration: `scripts73/PREREG73_ROOM_GRADIENT.md` (PR #308, merged before any round-73 number was computed). Code: `scripts73/` (`common73.py`, `731_gradient.py`, `732_controls.py`, `733_reflow.py`, `734_verdict.py`, `735_supplement.py`). Outputs: `results73/` (`gradient.json`, `controls.json`, `controls_supp.json`, `reflow.json`, `verdict.json`, `tables.md`, `gradient.png`, run logs). Refs #290 (review proposal 3, `review/REVIEW_37_68.md` section 5 test 3).

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

**Weak room component; the m/g class is not space-driven. Round 47's headline is qualified, not falsified.** Preregistered category: "weak room component, class not space-driven". Label: **not certified**, because one preregistered control (the fixed-marker negative control on the text measure) missed its pass mark at 26 of 30 seeds. A 200-seed rerun (deviation D2) puts its false-positive rate at the nominal level (4.0%, z sd 0.97), so the miss looks like a seed-count accident, but the preregistered label stands.

1. **Image measure (H1): a room gradient is present.** On the 90 boxed pages, lines with the least room after the last word end in m/g more often: 0.119, 0.180, 0.203 from most to least room, monotone. Within-page z +2.93, Holm p 0.0044, odds ratio per third 1.51 (95% CI 1.14 to 2.02). This is the review's G-vs-all contrast, and it confirms the review's reading of round 47's A1. Round 47's own contrast (G vs O, -y lines left out) is also positive here (z +2.32, secondary Holm 0.028).
2. **Text measure (H2): flat.** On all 207 pages (3,337 lines), the length of the line before its last word does not predict m/g: 0.185, 0.199, 0.198, z +0.66, Holm p 0.26, OR 1.04 (95% CI 0.92 to 1.18). The planted control detects OR 1.3 in 100% of plants on this measure, so a gradient of the size seen in the images would have been found if it held across the manuscript.
3. **The two measures disagree because of pages, not only because of the measure** (exploratory, D3). Restricted to the 90 boxed pages, the text measure leans the same way as the image (OR 1.22, CI 0.92 to 1.58, z +1.39 on the same 798 lines; 1.15 on all lines of those pages). On the 117 unboxed pages it is exactly flat (OR 1.00, CI 0.88 to 1.16). The boxed pages are mostly herbal; per cell, herbal A has OR 1.27 (z +1.81), herbal B goes the other way (0.66, z -2.21) and the other cells are flat. In the images the effect is strongest for g (OR 2.45, z +2.92; g is 2.5% of lines) and weaker for m (1.27, z +1.57). A room effect, if real, is local to some herbal pages and small.
4. **A scribe who abbreviates for room does not reproduce where m/g lines fall.** The Voynich text, with its line-final m/g written back as full forms, was re-wrapped onto each page's own measured widths. The S+ scribe abbreviates only when the next word does not fit, with p 0.65 calibrated to the overall share. It reproduces the overall share (0.202 vs 0.194) but not the quire-half split: FIT 0.204 vs EVAL 0.200, a difference of 0.004, against Voynich 0.242 vs 0.144, a difference of 0.098 (sd 0.021). It also misses the page clustering: dispersion 1.05 vs 2.15. And it produces a far steeper gradient than Voynich (text OR 3.72 vs 1.04). The weak-space scribe S~ (OR 1.5 per third, the review's expected effect) also gives no half split (-0.002) and no clustering (1.02). Neither space model reproduces O2 or O3.
5. **What does reproduce the distribution is a marker whose rate depends on section x Currier.** That model is PMc, a reference only, which reproduces the cell rates by construction. It reproduces the half split (0.095 vs 0.098) and most of the page clustering (1.68 vs 2.15), and it gives a flat text gradient (OR 1.01). One global marker rate (PM) is flat but gives no half split. So the 0.24 vs 0.14 split between halves is section x Currier rate variation, not page width or line tightness.

Fair statement for the README: *"Line-final m/g has a small room gradient in the line-box images (OR 1.5 per third, Holm 0.004, 90 mostly herbal pages) and none in text fullness across all pages (OR 1.04, CI 0.92 to 1.18). A reflowing scribe who abbreviates for room reproduces neither the quire-half split (0.004 vs 0.098) nor the page clustering. The class is a positional end class whose rate is set by section x Currier, with at most a weak local room effect on top."*

## Controls

| control | measure | result | preregistered pass | pass |
|---|---|---|---|---|
| PC-Latin: Bede + margin abbreviation at Voynich widths (30 seeds, p 0.43) | text / image | z +20.3 / +14.8; p < 0.05 in 100% / 100%; OR 3.40 / 6.73 | p < 0.05 in >= 90% | yes / yes |
| NC-marker: Bede, plain wrap, room-independent marker (30 seeds) | text | z +0.13 (sd 1.24); abs(z) < 2 in 26/30 (0.867) | >= 90% and mean within +-1 | **no** |
| NC-marker | image | z -0.14 (sd 0.86); 30/30 | same | yes |
| PC-plant, real Voynich room thirds, OR 1.5 (200 plants) | text / image | detected 100% / 97.5% | >= 80% on text | yes |
| PC-plant, OR 1.3 | text / image | detected 100% / 74.5% | reported | |
| Voynich reflow S+ must itself show a gradient | text | p < 0.05 in 100% of seeds (z +19.0) | >= 90% | yes |
| Bede on the skeleton (class 's') | text | z +0.56 | abs(z) < 2 | yes |
| Dante on the skeleton (class 'a') | text | z +0.40 | abs(z) < 2 | yes |
| Encrypted Bede (class 'p') | text | z +0.56 | abs(z) < 2 | yes |
| Shuffled Voynich within page (30 seeds) | text | z -0.20 (sd 1.16); 27/30 | >= 90% | yes |
| Timm fake (30 seeds) | text | no m or g unit at all: the class is empty, so the test is undefined | >= 90% | **no (not applicable)** |
| D1: Timm, letter class instead (deviation) | text | z +0.27 (sd 1.36); 26/30 | >= 90% | no |
| D2: NC-marker, 200 more seeds (deviation) | text / image | false-positive rate 4.0% / 6.5%; z sd 0.97 / 1.02 | | (diagnostic) |

The positive controls are far stronger than anything Voynich shows. A scribe who abbreviates for room gives P(class) about 0.05 with the most room and 0.37 to 0.43 with the least, on both measures. The fixed marker is flat. The skeleton controls, the shuffled Voynich and the larger NC-marker rerun behave like nulls. The z spreads of 1.2 to 1.4 seen with 30 seeds (NC-marker text, Timm-letter) are within sampling noise of 1: the 200-seed rerun gives 0.97. The image measure is underpowered for OR 1.3 (74.5%). That is why the "flat" conclusion rests on the text measure, and why the image gradient is the only positive evidence.

## Tables

### Voynich gradient (5,000 within-page permutations; OR from page fixed-effect logistic, 1,000 page bootstraps)

| test | lines | pages | P(G) most / mid / least room | z | p one-sided | Holm | OR per third (95% CI) | monotone |
|---|---|---|---|---|---|---|---|---|
| **H1** image gap, G vs all | 798 | 88 | 0.119 / 0.180 / 0.203 | +2.93 | 0.0022 | **0.0044** | 1.51 (1.14-2.02) | yes |
| **H2** text fullness, G vs all | 3,337 | 207 | 0.185 / 0.199 / 0.198 | +0.66 | 0.265 | 0.265 | 1.04 (0.92-1.18) | no |
| S1 image, G vs O (round 47 contrast) | 508 | | 0.191 / 0.301 / 0.297 | +2.32 | 0.014 | 0.028 | 1.46 (1.08-2.08) | no |
| S2 text, G vs O | 2,071 | | 0.295 / 0.309 / 0.331 | +1.22 | 0.120 | 0.120 | 1.09 (0.95-1.25) | yes |
| S3 image, local edge | 798 | | 0.132 / 0.161 / 0.208 | +2.55 | 0.008 | 0.025 | 1.43 (1.08-1.91) | yes |
| S4 image, room before last word | 798 | | 0.119 / 0.184 / 0.199 | +2.81 | 0.004 | 0.014 | 1.48 (1.18-1.92) | yes |

Descriptive, text measure: -y lines are flat (OR 0.99). m-final alone is flat (1.00). g-final alone has OR 1.29 (z +1.68).

### Cells (text measure, descriptive)

| cell | lines | pages | G share | P(G) by third | z | OR |
|---|---|---|---|---|---|---|
| herbal A | 1,032 | 95 | 0.130 | 0.104 / 0.137 / 0.153 | +1.81 | 1.27 |
| stars B | 795 | 23 | 0.303 | 0.295 / 0.311 / 0.305 | +0.28 | 1.03 |
| biological B | 639 | 19 | 0.094 | 0.086 / 0.099 / 0.097 | +0.44 | 1.07 |
| herbal B | 310 | 32 | 0.277 | 0.333 / 0.291 / 0.198 | -2.21 | 0.66 |
| pharmaceutical A | 179 | 16 | 0.173 | 0.169 / 0.150 / 0.204 | +0.48 | 1.13 |
| text-only B | 170 | 5 | 0.218 | 0.169 / 0.250 / 0.236 | +1.02 | 1.27 |

The G share varies more than threefold across cells (0.09 to 0.30). The gradient within cells is small and has no consistent sign.

### Reflow simulation (30 seeds per model; Voynich sd from 1,000 page bootstraps; "yes" = within 2 combined sd)

| outcome | Voynich (sd) | S+ strict space | S~ weak space | PM one marker rate | PMc cell marker (reference) |
|---|---|---|---|---|---|
| O1 G share | 0.194 (0.012) | 0.202 yes | 0.192 yes | 0.192 yes | 0.194 yes |
| O2 FIT share | 0.242 (0.015) | 0.204 no | 0.191 no | 0.191 no | 0.239 yes |
| O2 EVAL share | 0.144 (0.013) | 0.200 no | 0.193 no | 0.193 no | 0.144 yes |
| **O2 FIT - EVAL** | **0.098 (0.021)** | 0.004 no | -0.002 no | -0.002 no | 0.095 yes |
| **O3 page dispersion** | **2.15 (0.30)** | 1.05 no | 1.02 no | 1.05 no | 1.68 yes |
| O4 RMS cell share | 0.031 (0.015) | 0.076 no | 0.080 no | 0.080 no | 0.021 yes |
| O5 OR per third, text | 1.04 (0.06) | 3.72 no | 1.53 no | 1.02 yes | 1.01 yes |
| O6 fullness gap pre(G) - pre(rest) | 0.023 (0.007) | 0.048 no | 0.018 yes | 0.001 no | 0.006 no |

S+ calibration: p 0.651; plain reflow alone puts mid-line m/g words at 1.1% of line ends. PM q 0.185. Full per-seed values: `results73/reflow.json`. All tables: `results73/tables.md`.

![gradient](../results73/gradient.png)

`results73/gradient.png`: (a) image measure and (b) text measure, P(class) by within-page room third for Voynich (95% page-bootstrap CI) against the margin-abbreviation and fixed-marker controls and the reflow models; (c) G share on the FIT and EVAL quire halves for Voynich and each reflow model.

## How this changes round 47

- Round 47's "not tied to space" was too strong. In the line-box images there is a room gradient of about OR 1.5 per third, significant after Holm. The review was right that the G-vs-all contrast shows it.
- Round 47's broader point holds. A room rule cannot be what produces the class. It predicts a gradient about 2.5 times steeper than Voynich's (OR 3.7 vs at most 1.5). It predicts none of the threefold section x Currier rate differences, none of the quire-half split and none of the page clustering. The text measure over all pages is flat with a CI that excludes 1.3. A section-dependent end class, possibly with a weak local room effect on some herbal pages, fits everything measured here.

## Limits

- Only 90 pages (mostly herbal) have line boxes. The positive image result is confined to them, and the image measure has 74.5% power at OR 1.3. The text measure assumes a constant glyph width per page and uses the page median line length as the width. It cannot see drawings that shorten lines, so it may dilute a real room effect where plants cut into the text. The D3 split shows dilution plus page selection, not one of them alone.
- The image gap is measured after the line was written. If final m and g are drawn with a longer exit stroke than other final glyphs, x1 moves right and the gap shrinks for m/g lines with no room effect at all. The effect being strongest for g (OR 2.45) is compatible with this. The glyph-shape explanation was not tested here. A check would compare ink extents of final glyphs in the page images.
- The capacities on boxed pages use (page edge - line start) / median glyph width. They do not model lines that stop early at a drawing. The reflow scribe is one simple rule (suspension + m at the wrap point, at most 3 units dropped, jitter 1 unit). Other room rules (squeezing glyphs, running into the margin) were not simulated.
- The de-abbreviation of observed line-final m/g (tail = last 2 units of a random mid-line word) is a convenience. Round 47 A3/A4 already found that line-final m words are not shortened forms of mid-line words.
- The cells and D3 are exploratory and were chosen after H1 and H2 were seen (D3 explicitly).

## Deviations (dated 2026-11-21)

- **D1 Timm.** The Timm fake (`C36.timm_tokens`) contains no m or g unit, so the preregistered m/g class is empty and its test is undefined. It is listed as failing and not applicable. As a substitute it was rerun with the letter rule used for the language controls. The result (26/30 within +-2) is in `controls_supp.json` and is not part of the verdict.
- **D2 NC-marker rerun.** After the preregistered 30 seeds gave 26/30 on the text measure, 200 more seeds (7700-7899) were run to check whether the instrument is biased. It is not (4.0% p < 0.05, z sd 0.97). The preregistered "not certified" label is kept.
- **D3 exploratory page split** (boxed vs unboxed pages, per final glyph), added after H1 and H2 disagreed.
- **O4 for Voynich.** The prereg did not say how Voynich's own O4 value is set, since its RMS against itself is 0. It was taken as the mean page-bootstrap RMS of the cell shares around the full-corpus values (0.031, sd 0.015), which is the level reached by sampling noise alone.
- 2 of the 90 boxed pages have fewer than 3 eligible boxed lines and drop out of the within-page thirds (H1 n 798 of 802).
