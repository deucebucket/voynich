# Reddy & Knight: "What we know about the Voynich manuscript"

**Year:** 2011
**Status:** supported as a set of measurements; the abjad suggestion is contested

## Citation
S. Reddy and K. Knight, "What We Know About The Voynich Manuscript", *Proc. 5th ACL-HLT Workshop on Language Technology for Cultural Heritage, Social Sciences, and Humanities (LaTeCH)*, 2011, 78-86. https://aclanthology.org/W11-1511/ (local: `ledger/sources/reddy_knight_2011/paper.pdf`). No DOI.

## Exact claim
A survey with new measurements. The main ones:
1. An unsupervised 2-state HMM over pages recovers Currier's A/B split.
2. Word-length distribution and within-word predictability resemble unvowelled scripts (Arabic, devowelled English), which "reinforces the hypothesis that the VMS script may be an abjad".
3. Voynich words are far more predictable inside the word, and far less predictable from the previous word, than English or Arabic (knowing the previous word improves prediction by 8.85% for Voynich B, 151% for English, 252% for Arabic).
4. "VMS words do not show significant long-distance correlations"; beyond distance 1 there is almost nothing.
5. Pages have topics, more weakly than English text, more strongly than the Quran sample.
6. Currier's line-edge effects are confirmed.

## Method
Standard NLP measures: HMM clustering, character and word n-gram models, pointwise mutual information by distance, per-page word entropy against a scrambled and repaginated copy.

## Data and transcription
A machine-readable transcription in the **Currier alphabet** (37,919 tokens, 8,114 types, 225 pages); most tests on Voynich B only (about 17,600 tokens). Controls: English (WSJ, Genesis), Arabic Quran in Buckwalter transliteration, Chinese in pinyin.

## Controls run
Other languages for most measures. An own-scramble for page topicality only. No scramble for the predictability or correlation claims.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | No demonstration that the abjad test separates a known abjad from a known verbose cipher or generator |
| 2 | No own-shuffle baseline | yes | Present for topicality; absent for claims 2, 3 and 4 |
| 3 | Single run, no variance | yes | Point values, no intervals |
| 4 | Mismatched controls | yes | Modern newswire, a Bible book and the Quran against a herbal; romanized Arabic and pinyin; different sizes |
| 5 | Train/test leakage | no | Unsupervised or held-out |
| 6 | Saturating / ill-posed metric | unclear | Relative improvement in predictability depends strongly on corpus size and vocabulary |
| 7 | Narrow operationalization | yes | "Looks like an abjad" rests on word length and one predictability curve |
| 8 | Transcription dependence | yes | One transcription, in an alphabet that merges strokes differently from EVA |
| 9 | Overclaiming | no | Carefully hedged; "more languages are required before making conclusions" |
| 10 | Multiple comparisons | unclear | Survey format |

## Later work
- Hauer & Kondrak (2016) built on the abjad idea (`hauer-kondrak-hebrew-anagram.md`).
- Bowern & Lindemann (2021) found abjads do not match Voynich character entropy.
- Claim 4 conflicts on its face with Montemurro & Zanette's long-range structure. The round-10 foundation reconciles them: word-order MI is gone by distance 5 against a within-page shuffle, while page-level vocabulary clustering persists to distance 20 against a global shuffle.
- Claim 3 matches the foundation's finding that Voynich's next-word lift over its shuffle (2.9%) is much smaller than Latin's (6-8%) or Italian's (9-10%).

## Retestable?
Yes, with repo data. Claims 3, 4 and 5 are already redone with nulls in `REPORT10_FOUNDATION.md`. Claim 2 needs an unvowelled control: strip vowels from the Latin and Italian corpora with `lib10.ludling` and run `metric_suite`.

## Retest priority
**Low** for 3-5 (answered), **medium** for the abjad test (cheap, never done with a null, and "abjad" is still a live proposal).

## Source check
Paper downloaded and read today; the percentages are from its Table 5.
