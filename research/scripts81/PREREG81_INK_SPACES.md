> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 81 preregistration: are the word-end spaces in the ink? (issue #326)

Written 2026-11-21 and merged before any round-81 gap number is computed. Refs #326 (review 2 proposal 3, `review/REVIEW_69_79.md` section 5 test 3). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Why

C2 / K43: the previous glyph alone predicts a transcribed word break at F1 0.855, the same under four independent transcribers (round 74). All four are people reading spaces off the same ink. They may all put a space after n, y, m, r by habit. This round asks whether the ink gaps themselves follow the transcribed spaces, and in particular whether the gaps after final-class glyphs are wide where the transcription has a space and narrow where it has none.

## Data

- **Image side.** Round 22's glyph boxes (`results22/transcription_auto.json`): 90 pages, 1,241 lines, 35,175 image glyph pieces, ordered left to right as stored. The pieces come from connected ink and column-profile cuts; no transcription was used to cut them. The image word grouping of round 22 is ignored here.
- **Gap.** For two consecutive image pieces a, b on a line: `gap = x0(b) - x1(a)` in pixels (negative when boxes overlap). Normalised gap `G = gap / median piece width of that line`. Raw pixels are a robustness check.
- **Transcription side.** Corpus 10b running text of the same lines (`results22/reference.json`, written units: qo, pch, tch, fch, dch, sch as two symbols). Junction label from corpus 10b `sa`: **S** certain space, **U** uncertain (comma) space, **N** no space (inside a word). Junctions at ZL drawing gaps `<->` are labelled **D** and kept out of every primary number (they are gaps for a drawing, reported separately).
- **Other transcribers.** RF1b (`RF1b-e.txt`, EVA) and v101 (`GC2a-n.txt`) for the same loci (`f2v:1` = IVTFF `<f2v.1>`). Their spaces are projected onto the ZL junctions by alignment of the space-free unit strings: Levenshtein for RF1b (same alphabet), the round-22 many-to-many aligner for v101 (different alphabet). A projected junction is S if the other transcription has `.` (or `<->`) there, U for `,`, N otherwise; junctions inside a substitution chunk are "unaligned".

## Alignment (image pieces to transcription units)

The round-22 aligner (`tools/glyphs/align.py`, `M2M`, 5 EM rounds) trained on all 1,241 lines **with word spaces removed from both sides**, so no space label and no image gap enters the alignment. Each reference unit gets the image pieces it was aligned to (none for a 0:1 operation). For the junction between units j and j+1: left piece = last piece of j, right piece = first piece of j+1.
- right = left (both units inside one connected piece): **joined**, ranked below every measured gap (G = -1 sentinel for rank statistics).
- right > left + 1 (an unassigned image piece between): G = widest consecutive gap from left to right.
- either unit has no piece: unmeasured, dropped.

**Anchored subset**: both flanking units are in 1:1 operations with an image class whose majority label (from the aligner's class table) is that unit. Primary numbers are reported for all measured junctions and for the anchored subset; the verdict uses the anchored subset.

## Final class F

The units u (written units, corpus 10b running text, all pages) with P(space after u | u not line-final) > 0.5, counting S and U as spaces (as the one-glyph rule does, since uncertain-space words are separate tokens in corpus 10b). Defined from the transcription before any gap is seen; reported with its counts.

## Questions and metrics

**Q1 bimodality (image only, no transcription).** All consecutive-piece G on the 1,241 lines: Gaussian mixture 1 vs 2 components (scikit-learn, 10 inits, seed 20261121) on G clipped to [-1, 6]: ΔBIC per 1,000 gaps and Ashman's D of the 2-component fit (D > 2 = clean separation). The crossing point of the two weighted components is the label-free ink threshold θ_gmm. "Uncertain between the modes": median G of U lies strictly between the medians of N and S, and the share of U above θ_gmm lies between those of N and S.

**Q2 final-class glyphs (anchored, D excluded).**
- (a) AUC of G for S vs N, separately for left unit in F and left unit not in F.
- (b) spaces after F narrower than spaces after non-F: AUC_FS = P(G of an S after F > G of an S after non-F). Habit predicts AUC_FS well below 0.5.
- (c) per unit with at least 30 S and 30 N junctions: median G at S and at N, AUC.
- (d) issue #326 primary: AUC of G (all labels S, U, N) for predicting left unit in F. Its ceiling is the same AUC with G replaced by the transcription's own space indicator (the value if ink equalled transcription exactly); both are reported.
- (e) issue #326: among N junctions only, AUC of G for left in F vs not.

**Q3 transcriber disagreement.** Junction classes: ZL U; ZL vs RF1b differ; ZL vs v101 differ; all three agree S; all three agree N. Per class: n, median G, share above θ (θ from Q4). Where exactly one of the three transcribers differs from the other two: share of junctions where the ink (G > θ) sides with the majority.

**Q4 ink-based F1.** Boundary = S or U (D excluded). Pages split into two halves (10 seeded splits, both directions = 20 fits): θ fitted to maximise F1 against transcribed boundaries on the training half, F1 of `G > θ` scored on the test half; mean and sd. Also the label-free θ_gmm scored on all pages. **K43 on ink:** on the test half, the one-glyph rule fitted on the training half (boundary if P(boundary | left unit) > 0.5) scored against (i) transcribed boundaries and (ii) ink boundaries (`G > θ`); plus the rank correlation (Spearman) across units with n >= 30 between P(ink boundary | u) and P(transcribed boundary | u).

## Controls

**Positive (print with known spacing).** Round 22's control run: four pages of Tschudi's Ollanta (1875, round-15 QC scans `data15/raw/americas_scans/ollanta_1875/qc/`), 159 lines, image pieces in `results22/work/control_print/transcription_auto.json`, reference = round-15 OCR with its word spaces, lines matched as in `scripts22/221_control_print.py`. The same alignment (spaces removed) and the same metrics Q1, Q2(a), Q4. Gate: AUC S vs N >= 0.90 and ink F1 >= 0.85 and ΔBIC > 0.
- **Degraded print**: the print run with image class labels replaced at random (rate chosen so the held-out decoding error reaches about Voynich's 0.57; 10 seeds), to show how much the alignment noise alone lowers AUC and F1. Reported as the attenuation reference, not a gate.
- **Planted habit spaces on print** (positive for the "convention" direction): in the print reference, a space is inserted after every word-internal occurrence of the two letters with the most word-final occurrences in the reference (a habit rule that ignores the ink). Gate: AUC (real S vs planted S) >= 0.80, i.e. the method sees that habit spaces have narrow ink.

**Negative.**
- Junction labels permuted within each line (30 seeds): AUC S vs N must be 0.50 ± 0.03 (z reported).
- Fake boundaries at random word-internal positions ([project hypothesis, see Research Questions in the ledger]): per line, as many N junctions as the line has S, drawn at random (30 seeds), scored as if they were spaces: AUC fake vs remaining N must be 0.50 ± 0.03.

Every Voynich number is quoted only after the controls are checked.

## Verdict rules (anchored subset; D excluded)

Instrument gate: print gate passes, planted-habit gate passes, both negatives pass. If any fails: **inconclusive (instrument)**.

- **A (issue #326 wording).** In the ink: ΔBIC > 0 and Ashman's D > 2, AUC Q2(d) >= 0.85, U between the modes. Convention: AUC Q2(d) <= 0.70 and (Q2(a) for F <= 0.70 or AUC_FS <= 0.35). Otherwise mixed.
- **B (within-glyph test).** In the ink: Q2(a) AUC for F >= 0.80 and AUC_FS >= 0.40 and K43-on-ink F1 >= 0.75. Partly convention: Q2(a) AUC for F <= 0.70 while Q2(a) AUC for non-F >= 0.80, or AUC_FS <= 0.35. Otherwise mixed.
- **Overall.** "The word-end spaces are in the ink" only if A and B both say in the ink. "Partly transcriber convention" if either says convention. Otherwise "mixed" (the number that misses is named).

If the Voynich AUCs fall below the gates but at or above the degraded-print reference, the report says the result is limited by alignment noise, not that the spaces are absent from the ink.

## Scope and limits stated in advance

- 90 pages; 810 of 1,241 lines are herbal Currier A hand 1. Hands 2 (310 lines), 3 (91) and 5 (30) are reported separately with their n, even if small; no verdict per hand.
- Round 22's alignment purity is 0.79 and held-out error 0.567; junction placement is noisy, which pulls every AUC toward 0.5 (bias toward "convention"). The anchored subset and the degraded-print reference exist to bound this.
- The gap measure is horizontal box distance; slanted strokes and flourishes can overlap boxes. Joined pieces are a separate rank class.
- Nothing here says what a word is or means.

## Outputs

`scripts81/811_ink_gaps.py` (all of the above), `results81/ink_gaps.json`, `results81/gaps.png` (G distributions by label; S vs N after F and after non-F; print control), report `scripts81/REPORT81_INK_SPACES.md`. CPU only, at most 3 threads, `nice -n 10`.
