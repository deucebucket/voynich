> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 91 addendum (part 7), preregistered 2026-11-21: does the opener predict which word is doubled?

Written and merged after the main round-91 prereg (`scripts91/PREREG91_OPENER_KEY.md`, PR #356) and **before any round-91 Voynich statistic is computed**. Part 7 is a separate family with its own Holm correction; it does not change the 12-test family or the verdict rules of the main prereg. Deviations go in the report's "Deviations" section.

No decipherment is claimed and no meanings are assigned.

## The question (the project owner, verbatim)

> [project hypothesis, see Research Questions in the ledger]

- **H-double (the project owner):** the paragraph opener tells the reader which word is doubled (or tripled) in that paragraph.
- **H-none:** which word is doubled does not depend on the opener beyond section, Currier language, hand and page.

## Known before this file (disclosure)

- From the coordinator's brief, not computed in this round: adjacent identical words within a line are about 10 per 1,000 pairs in Voynich; top doubled words chol 24, qokeedy 18, qokedy 16, qokeey 12, daiin 10. Doubles track each hand's common words (hand 1 chol, hands 2 and 3 qokedy/qokeedy). This is the hand confound that the strata below hold fixed.
- Control texts (computed for this file): adjacent identical words are 6 per 70,991 pairs in the full Bede text and 48 per 87,369 in the full Dante text.
- Main-prereg **control** results already seen (no Voynich number): the Timm-style generated text fires on most opener tests (T1a, T1b, T1c, T2a, T3a, T3b, ISO, T4, T5a), plain Latin and substitution Latin fire on T4, within-page shuffled Voynich fires on T5a, plain Italian and shuffled openers are clean. Part 7 was designed with this known; its rules below do not depend on it.

## Data and definitions

- Corpora, skeleton, analysed paragraphs (664), opener, body, strata S (section x Currier x hand x page-first paragraph), page labels: as in the main prereg.
- **Double:** two adjacent body tokens on the same line (`ln`), no `brk` flag on the second, identical word strings. A triple counts as two doubles of the same word. D_i = the set of doubled word types in paragraph i. Paragraphs with D_i empty are not scored.
- **Opener remainder:** the opener's units after the first unit.

## Tests (family of 2, Holm alpha 0.05)

- **T7a** mean, over paragraphs with a double, of the maximum over w in D_i of the cosine between the unit-count vectors of the opener remainder and of w. One-sided (higher = the doubled word shares glyphs with the opener).
- **T7b** number of paragraphs with a double in which some w in D_i equals the opener, or equals the opener remainder (remainder at least 2 units), or w without its first unit equals the remainder (at least 2 units). One-sided.
- Null: **N1** openers permuted within S (holds hand, section, Currier, page-first fixed), 1999 permutations; reported also under **N3** (within page). A Voynich positive needs Holm significance under N1 and p < 0.05 under N3.

## Controls

- **Positive control PC-DBL** on Latin (Bede) and Italian (Dante) laid on the skeleton: in every analysed paragraph, W = a random body word of at least 3 letters; a copy of W is inserted right after one of its occurrences in the body (so the body shows "W W" on that line; the paragraph's last body token is dropped to keep the skeleton); the head word becomes an indicator letter (one of 6) + W. Pass: T7a and T7b Holm-significant in both languages.
- **PC-DBL50** (sensitivity, not a gate): the same rule in a random 50% of analysed paragraphs; the others get the doubling without the head-word link (head word left as is).
- **Negatives:** plain Latin, plain Italian, substitution Latin, Timm, within-page shuffled Voynich, shuffled openers (main-prereg definitions). A part-7 test that fires on a negative is flagged biased and cannot support H-double. Plain texts with too few doubles (fewer than 20 scored paragraphs) report n/a.

## Verdict

- **DOUBLE-KEYED:** a part-7 test is Holm-significant on Voynich (N1), p < 0.05 under N3, PC-DBL passed and the test is not biased.
- Otherwise **no opener-to-double link** (worded as narrowly as the test).

## Descriptive only (no test, no verdict)

For the two related questions in [project hypothesis, see Research Questions in the ledger]: per hand, the number of doubles and the top doubled words; and, among word types with at least 10 tokens in `voynich_running`, the share found in every hand with at least 1,000 tokens, against the same share when hand labels are permuted among pages (30 seeds) so that hand sizes match. Reported as numbers against that permutation, not as a test of authorship.

## Deviation 1 to the main prereg (2026-11-21, before any Voynich number)

The main prereg fixed the token null (T3b, ISO) at 200 seeds, while also saying "Holm thresholds use the permutation p (minimum 1/2000)". With 200 seeds the smallest p is 1/201 = 0.005, above the first Holm threshold 0.05/12 = 0.0042, so T3b and ISO could only be rejected after another test. The first control run showed this: K-SUB-L (latin) had T3b z +194 and ISO z -59 but neither was Holm-significant. The token null is raised to **1999 seeds** for every corpus, so that every test has the stated minimum p of 1/2000. All controls are rerun with this setting; nothing else changes.
