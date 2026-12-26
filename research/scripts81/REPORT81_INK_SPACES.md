# Round 81: are the word-end spaces in the ink? (issue #326)

Preregistered in `scripts81/PREREG81_INK_SPACES.md` (PR #336, merged before any gap number was computed). Script `scripts81/811_ink_gaps.py`, results `results81/ink_gaps.json`, log `results81/run811_log.txt`, figure `results81/gaps.png`. CPU only, at most 3 processes, `nice -n 10`.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Verdict

**Preregistered verdict: mixed.** The instrument gate passes (every control). Criterion B (within-glyph test) says **in the ink**. Criterion A (the issue's wording) is mixed: its AUC and its "uncertain between the modes" condition pass, but **one number misses**. The label-free gap distribution is not cleanly bimodal: Ashman's D is 1.12, and the rule needs more than 2. The print control gives 3.04.

What the numbers say, short of the verdict:

- **The transcribed spaces after final-class glyphs are in the ink.** Take the junctions where both flanking glyphs are anchored to the image. After a final-class glyph (n, m, g, y, r, l, b, u and rare codes), the ink gap separates a transcribed space from a word-internal junction at AUC 0.971. After any other glyph it is 0.958. Spaces after final-class glyphs are not narrower than other spaces, they are slightly wider (AUC_FS 0.566; median 0.97 vs 0.85 piece widths). The transcriber-habit reading predicts AUC_FS well below 0.5, and this result is the opposite.
- **Each common glyph shows it on its own** (anchored AUC S vs N): final-class y 0.965, r 0.977, l 0.979; other glyphs o 0.965, d 0.978. Where y, r and l sit inside a word their gap is narrow (median 0.06 to 0.21). Where they end a word it is wide (0.84 to 1.02).
- **K43 holds on ink boundaries, a little weaker.** The rule "boundary if P(boundary | previous glyph) > 0.5" was fitted on half the pages and scored on the other half. Against ink boundaries it gives F1 0.774. On the same junctions against transcribed boundaries it gives 0.837. Across glyphs, P(ink boundary | glyph) ranks like P(transcribed boundary | glyph), Spearman 0.91 over 14 glyphs.
- **The page does not carry a clean two-mode gap without the transcription.** Many word gaps are only 0.4 to 0.7 piece widths, and uncertain spaces sit there. So the ink marks words by a graded gap, not a fixed space width. This is why criterion A misses.

C2 keeps its "robust" grade on this test with one qualification. The boundaries it predicts are boundaries in the ink, on 90 pages where 65% of the lines are herbal A hand 1. The ink's own two-mode cut is fuzzier than print. An image-only space definition (threshold 0.46 to 0.57 piece widths) agrees with the transcription at F1 0.87 to 0.89 on anchored junctions and 0.72 to 0.74 on all of them.

## Data and method (as preregistered)

- Image: round 22's 35,175 glyph pieces on 90 pages / 1,241 lines (`results22/transcription_auto.json`). Gap = x0(next) − x1(previous) in pixels. G = gap / median piece width of the line.
- Transcription: corpus 10b running text of the same lines. Junction labels S (certain space), U (comma space), N (inside a word), D (ZL `<->` drawing gap, kept out of every primary number).
- Alignment: the round-22 many-to-many aligner, trained with **word spaces removed on both sides**, so no space and no gap enters it.
- 37,280 reference junctions. 27,036 measured (both units have an image piece): N 20,321, S 5,904, U 541, D 270. **Anchored** (both flanking units in 1:1 operations with an image class whose majority label is that unit): 10,859 junctions (N 8,397, S 2,213, U 237, D 12). The verdict uses the anchored subset.
- Final class F (defined from the transcription before any gap was seen; written units with P(space after) > 0.5): b g l m n r u y plus 11 rare `@` codes.

## Controls

| Control | Value | Gate | Pass |
|---|---|---|---|
| Print (Ollanta 1875, 159 lines, 496 S / 3,350 N): AUC S vs N | 0.908 (anchored 1.000; raw px 0.905) | >= 0.90 | yes |
| Print ink F1, threshold fitted on half the pages (20 fits) | 0.874 (sd 0.031) | >= 0.85 | yes |
| Print image-only GMM: ΔBIC per 1,000 / Ashman's D | +1,928 / 3.04 | ΔBIC > 0 | yes |
| Print label-free threshold (GMM crossing) F1 | 0.819 | (reported) | |
| Planted habit spaces on print (after word-internal a, n; 657): AUC real S vs planted | 0.919 (planted median 0.06 vs real 1.23) | >= 0.80 | yes |
| Print, labels permuted within line (30 seeds) | 0.517 (sd 0.013); real z +30.2 | 0.50 ± 0.03 | yes |
| Print, fake boundaries at random word-internal positions (30 seeds) | 0.512 (sd 0.012) | 0.50 ± 0.03 | yes |
| Voynich anchored, labels permuted within line | 0.525 (sd 0.007); real z +68.3 | 0.50 ± 0.03 | yes |
| Voynich anchored, fake word-internal boundaries | 0.488 (sd 0.007) | 0.50 ± 0.03 | yes |
| Degraded print (class labels replaced at rate 0.35, held-out error 0.60 vs Voynich 0.567; 10 seeds) | AUC 0.716 (sd 0.017), ink F1 0.621 (sd 0.024) | reference only | |

The method finds known print spaces. It also detects spaces that were inserted by a habit rule regardless of the ink. Alignment noise at Voynich's level lowers the print AUC from 0.91 to 0.72. Voynich on all measured junctions (0.832) is above that reference.

## Q1: is the gap distribution bimodal without the transcription?

| | Voynich (33,934 gaps) | Print (3,876) |
|---|---|---|
| ΔBIC per 1,000 gaps (2 vs 1 components) | +668 | +1,928 |
| Means of the two components | 0.07 / 0.85 | 0.10 / 1.16 |
| SDs | 0.22 / 0.96 | 0.09 / 0.49 |
| Weights | 0.73 / 0.27 | 0.84 / 0.16 |
| **Ashman's D** | **1.12** | 3.04 |
| Label-free threshold θ_gmm | 0.57 | 0.37 |

Two components fit better than one, but the wide component is broad and overlaps the narrow one (figure, top left). The page has a narrow intra-word mode and a long shoulder of wider gaps, not two separated peaks.

**Uncertain spaces sit between the modes** (anchored): median G N 0.088 < U 0.429 < S 0.966. Share above θ_gmm: N 0.7% < U 21.1% < S 86.1%. AUC U vs N 0.866, S vs U 0.906. On all measured junctions: medians 0.063 / 0.371 / 0.848.

## Q2: gaps after final-class glyphs

| Measure | Anchored | All measured |
|---|---|---|
| n: S after F / N after F / S after other / N after other | 2,062 / 638 / 151 / 7,759 | 5,337 / 1,450 / 567 / 18,871 |
| AUC S vs N (all glyphs) | **0.981** | 0.832 |
| (a) AUC S vs N, left glyph in F | **0.971** | 0.820 |
| (a) AUC S vs N, left glyph not in F | 0.958 | 0.785 |
| (b) AUC_FS: P(space after F wider than space after other) | **0.566** | 0.574 |
| median G: S after F / S after other | 0.97 / 0.85 | 0.86 / 0.70 |
| median G: N after F / N after other | 0.17 / 0.08 | 0.13 / 0.06 |
| (d) issue #326: AUC gap -> left glyph in F (S, U, N) | **0.889** | 0.773 |
| (d) ceiling: same AUC with the transcription's own space as the score | 0.874 | 0.879 |
| (e) issue #326: N junctions only, AUC gap -> F vs other | 0.627 | 0.578 |
| Raw pixels: AUC S vs N / after F / after other | 0.983 / 0.975 / 0.960 | 0.849 / 0.832 / 0.805 |

(c) Per glyph (S and N each >= 30; anchored):

| Left glyph | n S | n N | median G at S | median G at N | AUC |
|---|---|---|---|---|---|
| y | 893 | 253 | 1.02 | 0.21 | 0.965 |
| r | 438 | 113 | 0.84 | 0.06 | 0.977 |
| l | 400 | 270 | 0.90 | 0.19 | 0.979 |
| o | 90 | 1,922 | 0.85 | 0.16 | 0.965 |
| d | 33 | 1,263 | 0.92 | 0.00 | 0.978 |

On all measured junctions s also qualifies (235 S / 203 N, AUC 0.692; s is the glyph round 22 cannot separate from r).

Reading. The ink sets the boundary for a final-class glyph just as it does for other glyphs (0.971 vs 0.958). A y, r or l that the transcription puts inside a word is followed by a narrow gap. The same glyph at a transcribed word end is followed by a wide one. A transcriber who spaced after these glyphs by habit would produce wide-labelled junctions with narrow ink. The planted-habit control shows the method sees that pattern (AUC 0.919 on print). On Voynich it does not occur. Issue AUC (d) is 0.889 on anchored junctions, above its own transcription ceiling of 0.874. That is possible because the gap is graded, while the ceiling uses a 0/1 score. N junctions after F are a little wider than after other glyphs (e: 0.627). This fits some ink boundaries after F that the transcription does not mark, but the effect is small.

## Q3: transcriber disagreement

RF1b and v101 spaces were projected onto ZL junctions by alignment of space-free strings. θ = 0.478, the median fitted threshold (anchored; all measured 0.462).

| Junction class | n (anchored) | median G | share above θ | n (all) | median G | share above θ |
|---|---|---|---|---|---|---|
| all three transcribers: space | 2,170 | 0.97 | 0.917 | 5,782 | 0.85 | 0.736 |
| all three: no space | 6,979 | 0.09 | 0.018 | 16,400 | 0.06 | 0.058 |
| ZL uncertain (comma) | 237 | 0.43 | 0.409 | 541 | 0.37 | 0.373 |
| ZL space, RF1b none | 136 | 0.38 | 0.331 | 273 | 0.35 | 0.311 |
| ZL none, RF1b space | 18 | 0.41 | 0.444 | 63 | 0.28 | 0.238 |
| ZL space, v101 none | 80 | 0.35 | 0.288 | 162 | 0.28 | 0.265 |
| ZL none, v101 space | 86 | 0.37 | 0.221 | 246 | 0.25 | 0.211 |

When exactly one of the three differs from the other two (227 anchored junctions), the ink sides with the majority in 63% (144). By the transcriber who is in the minority:

| Minority | ink with majority | ink with minority |
|---|---|---|
| ZL | 61 | 30 |
| v101 | 58 | 15 |
| RF1b | 25 | 38 |

Reading. Disagreements fall on intermediate gaps (median 0.35 to 0.43 piece widths), the same zone as ZL's commas. Transcribers disagree where the ink is ambiguous, not where it is clear. RF1b, which drops most of ZL's comma spaces, is the one minority reading the ink tends to support (38 of 63). These are the narrower of the disputed gaps.

## Q4: ink-based F1 and K43 on ink

Threshold fitted on half the pages, scored on the other half (10 splits x 2 directions).

| | Anchored | All measured |
|---|---|---|
| Ink F1 (G > θ vs transcribed boundary S or U) | **0.895** (sd 0.007) | 0.743 (sd 0.013) |
| θ fitted (median, range) | 0.478 (0.453 to 0.494) | 0.462 (0.391 to 0.485) |
| Label-free θ_gmm (0.57) F1 | 0.876 | 0.724 |
| One-glyph rule vs transcribed boundaries | 0.837 (sd 0.010) | 0.848 (sd 0.005) |
| **One-glyph rule vs ink boundaries** | **0.774** (sd 0.011) | 0.612 (sd 0.019) |
| Spearman across glyphs, P(ink boundary) vs P(transcribed boundary) | 0.91 (14 glyphs, p 8e-6) | 0.59 (23, p 0.003) |
| Print ink F1 (for scale) | 0.874 | |

The previous glyph predicts ink boundaries well. On anchored junctions the gap between the ink-target F1 and the transcription-target F1 (0.77 vs 0.84) is about the same as the disagreement between ink and transcription (ink F1 0.895). So the glyph rule does not lose more than the ink-vs-transcription mismatch costs. On all measured junctions every number falls together, as the degraded-print control predicts from alignment noise.

## Per hand

No verdict per hand (prereg). Anchored subset (all-measured values in brackets).

| Hand | lines | S after F / S after other | AUC S vs N | after F | after other | AUC_FS | ink F1 at global θ |
|---|---|---|---|---|---|---|---|
| 1 (herbal A) | 757 | 1,153 / 110 | 0.981 (0.826) | 0.967 (0.810) | 0.958 (0.802) | 0.550 | 0.884 (0.738) |
| 2 (B herbal + biological) | 300 | 649 / 25 | 0.984 (0.841) | 0.976 (0.830) | 0.959 (0.750) | 0.606 | 0.918 (0.759) |
| 3 (stars) | 87 | 212 / 12 | 0.985 (0.850) | 0.972 (0.825) | 0.990 (0.802) | 0.500 | 0.914 (0.779) |
| 5 (herbal B) | 25 | 48 / 4 | 0.958 (0.806) | 0.967 (0.848) | 0.815 (0.638) | 0.693 | 0.865 (0.647) |

The pattern is the same in all four hands. Hands 3 and 5 are small (5 has 4 anchored spaces after non-final glyphs).

## Drawing gaps

ZL `<->` junctions (270 measured, 12 anchored) have median G 0.50 (all) and 1.69 (anchored). They were kept out of every number above.

## Limits

- **Base**: 90 pages, 1,241 lines; 810 lines (65%) are herbal Currier A hand 1, and the anchored subset keeps 757 of them. Hands and Currier languages are confounded (A = hand 1).
- **Alignment noise**: round 22's purity is 0.79 and its held-out error 0.567. Only 10,859 of 37,280 junctions are anchored. Anchoring does not use gaps, but it keeps glyphs the clustering recognises, which may favour cleaner writing. The all-measured numbers are the lower bound, and they sit above the degraded-print reference (0.83 vs 0.72).
- **Gap measure**: horizontal box distance between connected-ink pieces. Overlapping strokes give negative gaps. Joined pieces (ink touching across a junction) are their own lowest rank. They are 7.5% of measured S junctions and 9.9% of N junctions, and almost none in the anchored subset. Round 22 grouped pieces into image words by gaps in the x-height band, which leaves visible edges in the histograms near 0.4. That grouping is an ink threshold, not a transcription, and it was not used here.
- **Bimodality** is judged on all consecutive pieces, including pieces that are parts of one glyph and pieces the aligner leaves unassigned. A cleaner segmentation may separate the modes more. As preregistered, D = 1.12 is a miss.
- The print control is a 19th-century type page. It does not show that a 15th-century hand spaces as clearly as type. It shows the method recovers spacing when the spacing is there.
- Nothing here says what a word is or means.

## Deviations

- 2026-11-21: Python 3.14 uses the forkserver start method, so the first run lost a module-level table inside the worker processes (KeyError). The table is now passed to the workers explicitly. Method and numbers are unaffected; the failed run produced no results file.
- The final class as defined in the prereg also contains b, u and 11 rare `@` codes (P(space after) > 0.5 on small counts). It was used as defined.
- ZL word counts did not match corpus 10b on 8 lines. Drawing gaps there are not marked D. They stay in the S class (8 lines of 1,241).
