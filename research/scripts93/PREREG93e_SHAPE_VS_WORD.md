> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 93 addendum 4 (2026-11-22): number signatures in two versions, gallows shape (A) and opener word (B)

Addendum to PREREG93 (#361), 93b (#362), 93c (#363), 93d (#364). Written and merged **before any opener has been labelled**. Version B uses only the transcription; opener-word facts are already known from rounds 29 and 91, so B is preregistered as to method but not blind to the text.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

(Clarification: opener **words** are about half book-hapax, but the opener **gallows** come from a small set.)

## Version A: the gallows shape carries the number

As in 93b/93c/93d, with one addition: the step-5 parts vector also carries **roof length binned** (0; under 3; 3 to 6; over 6 x-heights) as a slot. All A tests (93b, 93c, 93d, step 5) are run as preregistered.

## Version B: the whole opener word is the number token

| Code | Signature | Statistic | Null / comparison |
|---|---|---|---|
| B-S5a | repetition: hapax share of opener word types | share of openers whose word occurs once among openers | (i) first words drawn at random from the same page's paragraph text (1,999 draws); (ii) amount strings of `tariff_1550` and `tcp_tables` (data63) per entry, subsampled to the same n (200 draws), reported as reference |
| B-S5b | repetition: share of openers in the 5 commonest opener words | same | same |
| B-S4 | number + unit: the opener word's ending (last unit) concentrates on a few signs | share of the 3 commonest last units | body words with the same initial gallows, matched by letter (1,999 draws) |
| B-S3 | digit-like positions: low dependence between glyph positions | mean mutual information between adjacent unit positions 1-4 in opener words | body words with the same initial gallows and length, same n (1,999 draws) |
| B-K | property match: identical opener words (B-Kw) or identical stripped remainders (B-Ks) come with equal properties K1-K12 (93c list) | over pairs sharing the token: minus mean absolute rank difference of the property | tokens permuted among paragraphs within section (1,999) |

Family B: 2 + 1 + 1 + 24 = **28 comparisons**, Holm over the 28. Roundness and leading-digit tests are not defined for B (no digit mapping of words) and are not run.

Controls for B: the same statistics on Bede, Dante, substitution Latin, Timm and within-page shuffled Voynich laid on the 10b skeleton (paragraph first words). Required for an interpretable B-S5/B-S4/B-S3 difference: the shuffled Voynich control is not significant.

## Verdict

Reported separately for A and B, each with its comparison count. "Amount-like (not certified)" only for a Holm-significant signature whose controls pass. No word or shape is given a value or meaning.
