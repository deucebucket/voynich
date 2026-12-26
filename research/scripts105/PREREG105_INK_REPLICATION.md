# Round 105 preregistration: ink-level replication of rounds 81, 86 and 87 outside herbal A hand 1

Written 2026-11-22 and merged **before any round-105 gap, coupling or width statistic is computed** on labelled junctions. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls.

## Source of the tests

The three tests are taken as written from Gemini's second-look review of the dossier (`var/review_in/gemini_second_look_2026-11-22.pdf`, Section 5 "New tests", rows 1, 2 and 9; Section 8 open question 1). The review's words, verbatim:

- Open question 1 (Section 8): "Do R81 ink gaps and R87 m/g gradients replicate outside herbal A hand 1 (hands 2–3, Currier B, unanchored junctions), and why is R_left flat (OR 0.97) in R87?"
- Systematic weakness (Section 8): "one noisy image-box pipeline (R22, 65% herbal A hand 1)".
- Test #1: "Non-herbal Currier B ink-gap replication (R81b — falsifier of C2 ink universality)". Data: "Page images + R22/new line crops on 40–60 Currier B pages (Stars hand 3, Bath hand 2)". Prediction: "Anchored and unanchored junctions on B pages match R81 AUC >= 0.95 and F1 >= 0.77". Positive control: "Degraded medieval Latin/Italian print & hand-1 herbal A subset (R81)". Negative control: "Shuffled gap labels within line; continuous unspaced script". Expected effect: "AUC >= 0.90 across all junctions; Ashman D > 1.5". Falsified if: "AUC < 0.75 on unanchored B junctions or F1 < 0.55 on ink boundaries in hands 2–3".
- Test #2: "Run-length-matched gap-closure control (R86b — falsifier of R86 gap closure)". Prediction: "Gap-adjacent pairs show G z ~ 0 even when matched to within-line pairs at identical run lengths and line positions". Positive control: "Flowing Latin/Italian prose wrapped around identical synthetic drawing holes". Negative control: "Shuffled-token Voynich & entry-per-segment synthetic text". Expected effect: "Cross-gap G <= within-line matched-length G by >= 5 z-units". Falsified if: "Cross-gap G matches short-run within-line G (p > 0.05) or prose-around-holes also drops to 0".
- Test #9: "R87 R_left vs R_right discrepancy test (last-word horizontal compression)". Prediction: "Checks if scribes compress/stretch final glyphs (m/g/n vs y) horizontally near the margin". Positive control: "Planted 15% horizontal compression on tight lines". Negative control: "Uncompressed same-type mid-line tokens". Expected effect: "Final-glyph width ratio (tight vs loose third) differs for m/g/n vs y". Falsified if: "Width ratio is 1.00 across all classes".

Owner's brief adds: a hand-written Latin manuscript with known word breaks as a positive control for T1, the stroke tracer (round 96) and font v3 (round 95) as the new instrument, and per-hand and per-section reporting for T1 and T3.

## Known before this file (disclosure)

- Earlier rounds: R81 (anchored AUC 0.971 after final-class glyphs, 0.981 all glyphs; all measured 0.832; ink F1 0.895 / 0.743; one-glyph rule vs ink 0.774 / 0.612; Ashman D 1.12; hand 2 anchored 0.984, hand 3 0.985). R86 (gap G z +1.0, matched within-line +8.7, D_wl z +4.3). R87 (body gap OR 1.34, R_left OR 0.97, class-corrected OR 1.51).
- Instrument development for this round (no junction label, gap statistic, coupling or width statistic was computed):
  - The stroketrace book run (`results96/stroketrace/pages`, git-ignored) covers 203 page images. On the 111 pages without transcription-matched geometry its `auto` line bands can sit half a pitch off the text rows (seen on f104r), so rows are rebuilt from the trace (below).
  - Row rebuilding and the row-to-line mapping were developed on f104r, f105v, f75r (auto) and checked against the manifest geometry of f79r, f80v, f81r, f112v, f115v, f26r, f39r, f4r, f34r (agreement of mapped rows with the manifest line centre within half a pitch: 44/44, 43/43, 26/31, 44/44, 40/45, 9/9, 15/16, 0/12, 0/13). The method fails on herbal pages whose text is broken by large drawings (f4r, f34r); on the manifest pages the manifest geometry is used instead (below).
  - Piece counts per row (about 40 to 55 pieces on a stars row of about 45 units) were printed. The alignment code was timed on a synthetic sequence.
  - CATMuS Medieval (Clérice et al., HF `CATMuS/medieval`, CC-BY 4.0) parquet files for five hand-written manuscripts and one incunable were downloaded to `data105/raw/catmus/` (git-ignored) and their row counts and first three transcriptions printed.
  - Font v3 advance widths per hand were read from the TTF files.

## Common instrument (T1, T3)

Code `scripts105/lib105.py`. Identical for the Voynich pages and for the image controls.

1. **Ink.** Stroketrace centrelines with widths (round 96 learned fusion, unchanged parameters). Voynich: the book run. Controls: the same tool run on the control images (below). Strokes longer than 6 pitches are dropped (drawing outlines). Points are densified to 1 px steps and put in the page's deskewed frame (stroketrace `theta`, `ty`).
2. **Rows.**
   - *Manifest pages* (the 90 round-17/22 pages with transcription-matched line ids; the 2 `boxes` pages f1r, f3r are treated as tracked): the manifest line centre and pitch; points within half a pitch.
   - *All other pages* ("tracked"): rows rebuilt from the trace. Glyph-sized connected components (height <= 1.6 pitch, width <= 5 pitch) give the y-profile of the text block (x range of the stroketrace geometry +- 1 pitch). Its peaks (separation >= 0.6 pitch, height >= 8% of the maximum) are rows; each is refined per 160 px strip (median y within 0.3 pitch of the running prediction) and fitted with a robust quadratic. Pitch: autocorrelation of the y-profile, searched within 0.75-1.3 x the stroketrace geometry's median pitch.
   - *Row-to-line mapping* (tracked pages): monotone DP over rows (top to bottom) and paragraph lines of `voynich_running` 10b (in order) using the total ink width of the row's pieces against the expected width of the line's units (font v3 advance widths of the line's hand, word spaces not counted), page scale fitted iteratively, plus a vertical spacing term (matched lines t' < t should be t - t' pitches apart; cost capped at 2.5). No gap and no space enters the mapping.
3. **Pieces.** In a row: local centre (median y per 150 px window), x-height core = rows of the width-weighted row profile holding >= 40% of its peak, contiguous around the peak. Horizontal projection of the core ink (each centreline point covers x +- width/2). Pieces = maximal ink runs (runs closer than 1 px merged; runs < 2 px with < 4 points dropped). Gaps = blank runs between pieces.
4. **Alignment (space-blind).** Units = 10b units of the line with word spaces removed, multi-glyph units split as round 81 (`qo`, `pch`, `tch`, `fch`, `dch`, `sch`). Monotone grouping of units to pieces with moves (units, pieces) in {(1,1), (2,1), (3,1), (4,1), (5,1), (1,2), (1,3), (0,1), (1,0)}; group score = -(log(piece width sum / (s x expected unit width sum)))^2 / (2 x 0.30^2) + move log-prior; s = sum of piece widths / sum of expected unit widths of the line. Forward-backward gives, for each junction between units j and j+1, P(at the blank after piece k). Gap widths never enter the alignment.
   - Unit widths start at the font v3 advance widths of the line's hand (unified family for hand 4 and unknown), and move priors at fixed values; then **two EM rounds** re-estimate the unit widths (posterior-weighted 1:1 groups, shrunk to the start value with weight 5) and the move priors (expected move counts), pooled over the analysis set. Controls get their own EM from a uniform width start. EM uses piece widths only.
5. **Junction values.** E[gap] = sum over k of P(k) x gap_k (0 inside a piece). **G = E[gap] / (s x median expected unit width of the line)** (glyph widths). **Anchored** junction: the most probable state (a specific blank, or inside a piece) has posterior >= 0.9.
6. **Labels** (attached after the alignment): S = word space certain in ZL (10b `sa`), U = uncertain (comma) space, N = inside a word; drawing-gap junctions (round 86 `gap_map`) are D and excluded from every number. Lines with a dropped token inside (`brk`) are skipped.
7. **Quality gates (space-blind).** A line is used if |log(ink / (page scale x expected width))| < 0.30 and its alignment exists. A tracked page is used if at least 60% of its paragraph lines pass.

## T1: Currier B ink-gap replication (Gemini #1)

**Sets.** B23 = Currier B pages in hands 2 and 3 (`hd` of the page's last token). B23-new = those without manifest geometry (tracked: 20 stars, 16 biological, 4 herbal, 1 herbal hand 3, 1 text-only page in the stroketrace run, before the page gate); B23-r81 = the 21 manifest B pages of hands 2 and 3 (round 81's pages, re-measured with the new instrument). Comparison sets: A1 = hand 1 manifest pages (herbal A, round 81's majority), H5 = hand 5 pages (B).

**Statistics** (all with round-81 definitions, `lib105`):
- AUC S vs N on G, (i) all junctions (no anchoring; Gemini's "unanchored"), (ii) anchored junctions, (iii) the not-anchored complement.
- Ink F1: G > θ against transcribed boundary (S or U), θ fitted on half the pages, 10 splits x 2 directions.
- One-glyph rule (K43) against ink boundaries ("F1 on ink boundaries"): boundary if P(ink boundary | previous unit) > 0.5, fitted on the training half, scored against G > θ on the test half. Also against transcribed boundaries.
- Ashman's D and ΔBIC of a 2-component GMM on all label-free blank widths (gap / (s x median unit width)) of the set.
- Medians of G for N, U, S.

**Decision (B23, all junctions).**
- **Falsified** (Gemini's rule): AUC < 0.75 on all B23 junctions, **or** one-glyph-vs-ink F1 < 0.55 in B23. If only one hand (2 or 3) alone fails either condition, the label is **partly falsified (hand k)**.
- **Replicates (Gemini's expected effect)**: AUC >= 0.90 on all junctions and Ashman D > 1.5.
- **Replicates (graded)**: not falsified and not the above (AUC 0.75-0.90 or D <= 1.5).
- Gemini's prediction (anchored AUC >= 0.95 and F1 >= 0.77) is reported against the anchored subset; it is not a verdict rule.

**Gates (instrument; if a gate fails, the verdict is "inconclusive (instrument)").**
- G1 positive control, hand-written: CATMuS lines of five manuscripts (Latin 14th c. cursive Cambridge UL Ff.1.28; Latin 15th c. cursive Paris BnF lat. 14650; Latin 15th c. hybrida Berlin SBB Germ. Oct. 511; Italian 15th c. cursive Oxford Bodl. Canon. Ital. 160; Italian 15th c. humanistica Strasbourg BNU Ms.1.808), all their lines. Lines are scaled to 64 px height and stacked in their dataset order into pseudo-pages of up to 20 lines; the pseudo-pages are traced by stroketrace and go through the **tracked** pipeline (rows rebuilt, mapped by length, aligned). Units: letters after Unicode NFD with combining marks removed; punctuation and abbreviation signs are units; word breaks = spaces of the CATMuS transcription. Gate: pooled AUC S vs N (all junctions) >= 0.80.
- G2 positive control, degraded medieval print: CATMuS Paris Mazarine Inc. 59 (Latin incunable), the first 300 lines, same processing after a planted degradation (Gaussian blur sigma 1.2 px, contrast to 60%, Gaussian noise sd 8 grey levels, 3% of ink pixels dropped in 2x2 blocks; seed fixed). Gate: AUC >= 0.85. The clean print is reported.
- G3 negative control, labels permuted within line (30 seeds): mean AUC 0.50 +- 0.03 for B23 (all junctions) and for G1; fake word boundaries at random word-internal junctions (30 seeds): 0.50 +- 0.03.
- G4 mapping check: the tracked pipeline run on the B manifest pages (f79r, f80v, f81r, f112v, f115v and the herbal B manifest pages), mapped rows compared with the manifest line centres. Gate: agreement >= 0.80 over those pages. Reported per page.
- The "continuous unspaced script" negative control of Gemini's table is met by the fake-boundary control (an unspaced line has no space junctions to find).

**By hand and section** (no verdict): every statistic for hands 1, 2, 3, 5 and for herbal / biological / stars / text-only, all junctions and anchored.

## T2: run-length-matched drawing-gap closure (Gemini #2, R86b)

Text-only, corpus 10b, round 86 code (`scripts86/common86.py`: records, Engine, dtest) unchanged.

- **Runs.** For each within-line junction at word position k of a paragraph line of n words, with drawing gaps at positions g_1 < ... (round 86 `gap_map`): a = k minus the last interruption before k (a gap position, or 0), b = the next interruption after k (a gap, or n) minus k. A gap junction's (a, b) are the lengths of the two runs it separates (capped side lengths: exact up to 8, 8+ pooled).
- **RL-matched within-line reference.** For each gap junction, one ordinary within-line junction from a line **without** any drawing gap, with the same (a, b) (identical run lengths; in a gap-free line this is also the identical line position k = a, n - k = b), from the same page, else the same section x Currier cell, else anywhere; without replacement. 30 draws (seeds).
- **Measures** G, P, W, page null (within-page permutation of partners), 1,000 permutations for the gap set and 200 per matched draw. Difference test D_rl = excess(matched) - excess(gap), matched-pair label swap, 200 swaps (round 86 `dtest`).
- Also: the same with the bifolium null, and the cell herbal A / herbal B alone.

**Decision (Voynich, G).**
- **Closure survives**: gap G z < 2 and D_rl G one-sided p < 0.05 (gap weaker than run-length-matched within-line).
- **Falsified** (Gemini's rule): D_rl G p > 0.05 (cross-gap G matches short-run within-line G), **or** the prose positive control drops to 0 (below).
- **Inconclusive (power)**: the RL-matched within-line G z itself < 3 (median over draws), so there is nothing to lose.
- Gemini's expected effect (matched within-line G z minus gap G z >= 5) is reported.

**Controls** (30 seeds each, round 86 generators on the Voynich layout and gap positions).
- Positive (open): NAT, running prose across lines and gaps (Bede, Herbarium 1485, Pittura; round 86 streams). Expected: gap W z >= 3 and D_rl W p > 0.05. **Prose-around-holes drops to 0** = gap W z < 2 in more than half of a text's seeds for at least 2 of 3 texts; that falsifies (layout-driven closure). Prose G is reported (round 86: weak in prose).
- Positive (closed): SEG, each segment an independent run with edge rules (round 86). Expected: gap W z < 2 and D_rl W p < 0.05 in >= 80% of seeds for 2 of 3 texts.
- Negative: VSHUF, Voynich shuffled within page: RL-matched within-line G |z| < 2 in >= 80% of seeds. Entry-per-segment synthetic text = SEG above.
- Gate: NAT open and SEG closed each in >= 2 of 3 texts, VSHUF as stated; otherwise "inconclusive (instrument)".

## T3: final-glyph horizontal compression (Gemini #9)

Uses T1's rows and alignments on all Voynich pages that pass the gates (manifest and tracked).

- **Final glyph.** The line's last unit is measured when the junction before it is anchored at the blank before the last piece (posterior >= 0.9), i.e. the last unit is alone in the last piece. Its width w = last piece width / s / font v3 advance width of that unit for the line's hand (1.00 = as wide as the font says at the line's own scale).
- **Mid-line reference.** Units not first or last in the line, alone in a piece (both flanking junctions anchored at consecutive blanks), same width definition.
- **Tightness.** E = 90th percentile of the right end of the last piece over the page's measured rows. R_left = (E - left end of the final glyph) / s, in font units; terciles over all measured lines of the set: tight / mid / loose. Secondary: R_right = (E - right end) / s (contains the glyph's own width, so a wider glyph is tighter by construction; reported only).
- **Statistic.** Ratio_c = median w (tight third) / median w (loose third), for c in {m, g, n, y}, the group MGN = m, g or n, and all finals. Page bootstrap 95% CI (1,000); permutation p of |log ratio| with third labels permuted within page (2,000). Difference test MGN vs y: log Ratio_MGN - log Ratio_y, same permutation.
- **Decision.** **Compression found**: Ratio_MGN CI excludes 1.00 below 1 (or Ratio_y; per class reported), and the class difference is reported as Gemini's "differs for m/g/n vs y" (p < 0.05). **Falsified** (Gemini): every class ratio has a CI containing 1.00 and |ratio - 1| < 0.05, with the gates passing. Otherwise **undecided**.
- **Gates.** Positive: planted 15% horizontal compression of the final glyph's ink (x of its stroke points scaled by 0.85 about the piece's left end, before pieces are recomputed and the line re-aligned) on a random two thirds of the tight-third lines, 30 seeds: the planted-over-real ratio Ratio_MGN(planted) / Ratio_MGN(real) has a paired page-bootstrap 95% CI below 1 in >= 80% of seeds (its median value is reported; about 0.90 is expected). Negative: mid-line same-type tokens assigned their line's third: Ratio within 1.00 +- 0.05 and CI containing 1, for each class with >= 30 tokens per third.
- Also reported: P(final in m/g) by thirds of R_left and R_right (R87's OR per third), to look at why R_left was flat in round 87; by hand and section.

## Seeds, compute, outputs

- Seed base 20261122. CPU only, at most 2 processes, `nice -n 10`, OMP/MKL/OPENBLAS = 2. Long jobs checkpoint per page to `results105/work/` (git-ignored) with logs that advance.
- Scripts `scripts105/1050_*`-`1059_*`; results `results105/`; report `scripts105/REPORT105_INK_REPLICATION.md`.
- README status row and CHANGELOG entry on origin/main's versions; tag `round-105`.
