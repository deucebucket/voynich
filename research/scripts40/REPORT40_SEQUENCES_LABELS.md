> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 40: key-like margin sequences (#170) and label reuse across sections (#165, #106)

Preregistered in `scripts40/PREREG40_SEQUENCES_LABELS.md` (PR #218, merged first). Scripts `scripts40/400_sequences.py`, `scripts40/401_labels.py`, helpers `common40.py`; results `results40/sequences.json`, `results40/labels.json`. ZL transliteration. No meanings assigned to any glyph or word.

## Verdict

**A. Key-like sequences: null.** No pair of the five margin sequences (f57v ring 3, f66r column, f49v, f76r, f75v) shares an ordered subsequence beyond what same-composition shuffles give. Best pair f66r/f76r: LCS 6 vs null mean 4.35, p = 0.044 uncorrected (bar 0.005); family-wise max-z p = 0.107. No sequence is a subsequence of the f57v ring order (every one contains glyphs outside the ring: s, q, p, a, e, sh, @140, @164, @192, @195), and the ring-order LCS is at null level (p 0.09 to 0.92). The project owner's f76r/f75v "s...o...r s" is real as a subsequence (LCS 4) but the null mean is 3.48 (p = 0.47): short sequences over a small shared alphabet produce it by chance. Line marking: marker glyphs do not match the first glyph of the line they stand beside (f49v 1/26, null 0.84; f76r 0/9, null 0.88; f75v 1/6, null 0.60). One structural signal: the f76r marked lines are much more evenly spaced than random lines (gaps 3,3,4,4,4,5,4,6; gap sd 0.93 vs null 2.42, p = 0.007), which is what a column laid out at fixed intervals looks like and says nothing about the glyph content.

**B. Label reuse: null, and the test is weak.** Pharmaceutical labels share *fewer* types with zodiac plus biological labels than a panel-shuffled null (Jaccard 0.062 vs 0.080, p_ge = 0.94; with one-glyph variants 0.505 vs 0.570, p_ge = 0.96). The differential "more with Z/B than with other-section labels" is not significant (0.041 vs 0.019, p = 0.12). The 37 exact shared pharma/zodiac words (including okeos, okody, otaly, okor-family forms) are what chance and the common o-shape give. Power caveat: the planted-vocabulary control did not reach the preregistered criterion (see Controls).

## The project owner's words (verbatim)

- #170: [project hypothesis, see Research Questions in the ledger]
- #165: [project hypothesis, see Research Questions in the ledger] (f102v: root = `sachy`, box = `okeos`).
- #106: [project hypothesis, see Research Questions in the ledger]

## Part A tables

Sequences (ZL): R3 = f57v ring 3, one 18-symbol repeat (the four repeats agree at 16 to 18 of 18 positions; slot 9 is f twice, p twice); F66 = f66r column lines 16-49 (34); F49 = f49v (26); F76 = f76r (9); F75 = f75v (6). F1r: ZL describes the margin key as Roman letters, not Voynich glyphs, no transcription, not tested.

Pairwise shared order (20,000 same-composition shuffles of both sequences):

| Pair | Lengths | LCS | Null mean | z | p (LCS) | Shared symbols | Kendall tau (first occurrences) | p (tau) | Example LCS |
|---|---|---|---|---|---|---|---|---|---|
| R3-F66 | 18,34 | 7 | 6.52 | 0.51 | 0.49 | 11 | 0.09 | 0.35 | o d x f y c @172 |
| R3-F49 | 18,26 | 4 | 4.13 | -0.18 | 0.82 | 6 | -0.07 | 0.60 | o d k y |
| R3-F76 | 18,9 | 4 | 2.97 | 1.45 | 0.20 | 5 | 0.40 | 0.24 | o l k r |
| R3-F75 | 18,6 | 2 | 2.33 | -0.60 | 0.96 | 3 | 0.33 | 0.47 | o r |
| F66-F49 | 34,26 | 7 | 8.14 | -1.18 | 0.97 | 7 | 0.14 | 0.45 | y o y o d y y |
| F66-F76 | 34,9 | 6 | 4.35 | 2.29 | 0.044 | 5 | 0.60 | 0.11 | s d s o l r |
| F66-F75 | 34,6 | 3 | 3.60 | -0.91 | 0.97 | 4 | 0.33 | 0.34 | s o s |
| F49-F76 | 26,9 | 3 | 3.49 | -0.71 | 0.95 | 5 | -0.40 | 0.86 | o r s |
| F49-F75 | 26,6 | 3 | 2.40 | 1.11 | 0.43 | 3 | -0.33 | 0.82 | o r s |
| F76-F75 | 9,6 | 4 | 3.48 | 0.77 | 0.47 | 4 | 0.67 | 0.20 | s o r s |

Family max-z over the 10 pairs: 2.29, family p = 0.107. Sensitivities: ring p-variant family p 0.070; f66r with gallows shape classes (results28) in place of ZL letters: F66-F76 LCS 6, p 0.043, family p 0.096. The shared subsequences found are all short, built from the high-frequency symbols o, r, s, d, y.

Alphabet-order (A2): none of F66, F49, F76, F75 is a subsequence of the doubled ring order (strict, collapsed repeats; symbols outside the ring listed above). LCS with the doubled ring: F66 11 (null 10.2, p 0.37), F49 8 (6.5, p 0.093), F76 5 (4.2, p 0.32), F75 3 (3.2, p 0.92). Reverse ring order not tested.

Which lines are marked (A3; marker beside the next text line, ZL order; previous-line version gave the same null):

| Page | Markers | First-glyph matches (null mean, p) | Glyph in first word (null mean, p) | Paragraph-initial marked lines (null mean) | Shuffled-marker first-glyph p |
|---|---|---|---|---|---|
| f49v | 26 (every line) | 1 (0.84, 0.61) | 7 (6.2, 0.42) | 3 (3.0) | 0.62 |
| f76r | 9 (lines 5,8,11,15,19,23,28,32,38) | 0 (0.88, 1.0) | 0 (2.2, 1.0) | 0 (0.77) | 1.0 |
| f75v | 6 | 1 (0.60, 0.49) | 2 (1.6, 0.50) | 0 (0.81) | 0.33 |

Gap regularity: f76r p = 0.007 (more regular than random), f75v and f49v not informative (f49v is every second line by construction; two f75v markers sit beside one line).

## Part B tables

56 label panels, 1,023 label tokens, 747 types (zodiac 20 panels, biological 12, pharmaceutical 15, other 9). Panel-level section shuffle, 20,000 permutations.

| Statistic | Observed | Null mean | z | p (upper) |
|---|---|---|---|---|
| Jaccard P vs Z+B (primary) | 0.062 | 0.080 | -1.68 | 0.94 |
| Variant overlap (dist <= 1) P vs Z+B (primary) | 0.505 | 0.570 | -1.97 | 0.96 |
| Differential J(P,Z+B) - J(P,O) (primary) | 0.041 | 0.019 | +1.18 | 0.12 |
| Jaccard P vs Z | 0.059 | 0.078 | -1.69 | 0.95 |
| Jaccard P vs B | 0.059 | 0.069 | -0.70 | 0.76 |
| Jaccard P vs other | 0.022 | 0.061 | -2.61 | 0.996 |
| Shared types P-Z / P-B / P-O | 37 / 19 / 6 | 38.9 / 27.4 / 21.8 | | |
| P types with variant-only match in Z+B / in O | 92 / 22 | 104 / 85 | -0.68 / -3.96 | |
| Token re-split (round-18 style) J(P,Z+B) | 0.062 | 0.077 | | 0.99 |

The "other" labels (mostly 1-3 glyph items without the o-shape) are the odd section: a non-primary variant differential is nominally significant (0.269 vs 0.074, p = 0.0055), but it comes from P sharing less with "other" than the null, not more with Z/B; it restates the round-18 shape finding.

Shared words. P and Z (37): am, arom, ches, chol, dan, dar, dy, okaiin, okain, okam, okar, okary, okeeos, okeody, okeoly, **okeos**, **okody**, okol, okos, oky, olaiin, os, otair, otal, otalam, otaldy, **otaly**, otar, otear, otol, otoly, otor, sary, sheol, y, ykchdy, ytal. P and B (19): dar, darary, dary, dchdy, okaiin, okain, okar, okary, okol, okolo, okor, olaiin, olky, otal, otaly, otol, otoly, r, y. In all three of P, Z and B: dar, okaiin, okain, okar, okary, okol, olaiin, otal, otaly, otol, otoly, y. P and other (6): dam, dary, doly, oror, r, y.

Specific words: `okeos` is a label on f102v2 (pharma box), f73r and f73v (zodiac) and a running-text word on f31v, f40v, f68v, f89v. `okody`: labels f102v2 and f70v2; running text on f6v, f39v, f101v, f102r, f102v. `otaly`: labels on f70v1, f70v2, f72v3, f73r (zodiac), f84r (biological), f88r, f99v (pharma); 9 running-text tokens. `otory`: pharma labels f102v2 and f89v2 only; one running-text token (f79r). `okor`: labels f82r (women) and f99r (pharma), 29 running-text tokens. `sachy` (the carrot-like root): once in the book, f102v2 only, no running-text occurrence. `darary`: f82r and f99v labels only.

## Controls

- **A, planted alphabet (positive).** An 18-symbol ordered alphabet, sequences of the real lengths drawn as noisy ordered subsequences (keep 0.6, 10 percent substituted, random start), 200 replicates, 2,000 null shuffles. Pair-level detection at p < 0.005 was only 16 percent (by pair: R3-F66 39, R3-F49 34, F66-F49 68 percent, pairs involving F75 near 0), so the preregistered criterion (80 percent of pairs) is NOT met: short sequences have little power per pair. At family level (max-z, p < 0.05) the planted alphabet is detected in 94.5 percent of replicates; with a stronger plant (keep 0.9, 5 percent noise, common start) pair-level detection is 57 percent and family-level 100 percent. So the family test could have seen a shared alphabet order; the individual pair tests for short sequences (F76, F75) could not.
- **A, negative.** Independent sequences from the pooled glyph frequencies: pairs below 0.05: 1.1 percent, below 0.005: 0 percent, family p < 0.05: 1 percent. The test is conservative (discrete statistic), outside the preregistered band [0.02, 0.09] on the low side, i.e. not anti-conservative.
- **A, margin vs main text (negative B).** LCS of each margin sequence with the first 100 glyphs of the same page: f49v 14 (null 12.8, p 0.20), f76r 6 (6.3, p 0.89), f75v 5 (4.7, p 0.58).
- **B, planted vocabulary (positive).** Replacing 15 percent of pharma label tokens with draws from zodiac labels (200 replicates, 1,000 permutations): the exact Jaccard and the variant test never rejected (0 percent at p < 0.01), the differential rejected 76.5 percent (0.5 percent at a 5 percent plant). The preregistered power criterion is NOT met for the two Jaccard primaries: the panel-shuffle null for P vs Z+B is wide (many shared types are already expected from the o-shape and short words), so a modest reuse is invisible to them.
- **B, negative.** Random section assignment treated as observed: rejection 1.0 percent (J), 1.0 percent (variant), 0.5 percent (differential); nominal.

## Limits

- Margin glyphs are tiny and their ZL transcription uncertain; f49v numerals 1-5 are not in ZL; f1r's key is Roman letters and not tested; f66r has no row pairing, so it is excluded from the line-marking test.
- "Beside which line" is inferred from ZL line order (marker beside the next text line), not measured on the page images.
- Sequences are 6 to 34 symbols long: per-pair power is low (controls above), so "null" means "no shared order stronger than the planted alphabet at family level", not proof that no key exists.
- The p = 0.007 f76r regularity is one of several gap tests (three pages); it is reported as descriptive and is consistent with a column laid out at roughly fixed spacing.
- Part B has only 56 label panels; section means are dominated by the zodiac (444 types). Exact reuse tests on Jaccard cannot detect modest planted reuse (15 percent of tokens); only the differential vs "other" had power, and that comparison is confounded by label shape. A reuse that links a few individual words (okeos, okody, otaly) is a word-level claim these set-level tests do not address; those words are all common o-shaped label forms and also occur in running text, so no specific link is certified.
- Variant-overlap statistic (symmetric fraction of types matched exactly or at one glyph edit) was defined at coding time as the direct analogue of the Jaccard.
