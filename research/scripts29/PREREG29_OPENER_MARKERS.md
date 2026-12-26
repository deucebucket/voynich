> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 29 preregistration: are paragraph-opening gallows section markers or titles?

Written 2026-11-21, before any round-29 measurement. Deviations go in a dated "Deviations" section.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

## Data

Corpus 10b paragraph text (`scripts10/lib10.py`), EVA metadata from `data/eva_words.jsonl` (paragraph_initial, line_in_paragraph). Opener = paragraph-initial word. Mid-paragraph flourish lines: from the round-28 catalogue if available; otherwise the lines listed in issue #170 (f58v line 5 and the p/f lines on non-first lines) are reported descriptively only.

## Test A: topic shift (section-marker prediction)

- For each boundary, vocabulary distance between the 60 words before and the 60 words after (Jensen-Shannon divergence on word types, add-0.5 smoothing; same windows truncated at page edges).
- Boundary sets: (a) paragraph breaks; (b) line breaks inside paragraphs (random, matched count, matched page); (c) line breaks before lines that start with a p/f gallows but are not paragraph starts.
- Null: boundary positions permuted within page (≥ 1,000).
- **Section-marker reading holds** if (a) exceeds (b) at p < 0.01 (permutation) in both Currier A and B separately.
- Positive control: the same statistic on Latin (Bede) and Italian prose with real paragraph/chapter breaks vs within-paragraph line breaks (text re-flowed to Voynich line length); must show (a) > (b) at p < 0.01. If not, the test is reported uninformative.

## Test B: what follows the gallows (title vs capital)

- Strip the first gallows (t, k, p, f, and bench forms cth/ckh/cph/cfh → ch) from openers; for those whose remainder exists elsewhere, compare the remainder's frequency rank and its line-position profile with (i) ordinary line-initial words and (ii) label words.
- **Capital-letter reading:** remainders look like ordinary line-initial words (frequency distribution not different, KS p > 0.05) and unlike labels.
- **Title/name reading:** remainders are rarer than line-initial words (KS p < 0.01, one-sided) and recur with the same remainder on pages of the same illustration type more than a page-shuffle null.
- Positive controls: Latin with decorated-capital openers (first letter replaced by a marker) must give the capital pattern; a synthetic text where each paragraph opens with "title + name" (names drawn from a list, repeated per topic) must give the title pattern.

## Not claimed

No meanings. A pass describes how openers behave.
