# Schinner's random-walk analysis

**Year:** 2007
**Status:** supported as measurements; the "hoax" conclusion is contested

## Citation
A. Schinner, "The Voynich Manuscript: Evidence of the Hoax Hypothesis", *Cryptologia* 31(2), 2007, 95-107. https://doi.org/10.1080/01611190601133539

## Exact claim
1. Mapping the text to a binary sequence and treating it as a random walk shows long-range correlations unlike those of natural-language texts.
2. The distance between repeated or similar word tokens follows a geometric distribution, as if each word were drawn with a fixed chance of repeating something recent.
3. Word lengths follow a binomial distribution.
Together these "strongly support" a stochastic generating process, which Schinner reads as a hoax.

## Method
Detrended fluctuation / random-walk analysis on the binarized transliteration; histograms of repeat distances for identical and similar tokens; comparison with a few natural-language texts.

## Data and transcription
EVA transliteration (Takahashi in the interlinear file), whole text as one stream.

## Controls run
A small number of natural-language texts. No own-shuffle of the Voynich text, no generated text with a known mechanism.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | No known stochastic text was shown to give the same signatures, and no meaningful text with a drifting topic was shown not to |
| 2 | No own-shuffle baseline | yes | Long-range correlation was not compared with page-shuffled or globally shuffled Voynich, so page-level vocabulary clustering and word-order dependence are not separated |
| 3 | Single run, no variance | yes | One curve per text |
| 4 | Mismatched controls | yes | A handful of texts of different length, script and genre |
| 5 | Train/test leakage | no | Nothing fitted |
| 6 | Saturating / ill-posed metric | unclear | The binary mapping of glyphs is arbitrary and the exponent depends on it |
| 7 | Narrow operationalization | yes | "Not like these few languages" is taken as "not language" |
| 8 | Transcription dependence | yes | One transliteration; the bit mapping is tied to EVA |
| 9 | Overclaiming | yes | Title says "evidence of the hoax hypothesis"; the data show non-language-like statistics, which a cipher or an unusual script also gives |
| 10 | Multiple comparisons | unclear | Not reported |

## Later work
- Reddy & Knight (2011) cite the geometric repeat-distance result and find word correlations vanish beyond distance 1.
- Montemurro & Zanette (2013) and Amancio et al. (2013) read the long-range structure the opposite way, as topic structure.
- Timm & Schinner (2020) turned claims 2 and 3 into a concrete generator (`timm-schinner-self-citation.md`).
- The round-10 foundation in this repo already answers the hole-2 question for word MI: the excess at distance 5 and beyond disappears against a within-page shuffle, so it is "page-level vocabulary clustering, not word order" (`REPORT10_FOUNDATION.md`).

## Retestable?
Yes, with repo data. Repeat-distance histograms for identical and one-edit-similar tokens against `within_page` and `global` nulls. The similar-token part is done in `ledger/retests/self-citation-local-similarity/`: the one-edit excess over the within-page null is largest at distance 1 and decays to nothing by about distance 13 to 20, and the published generator text has the same sign of effect.

## Retest priority
**Medium.** Mostly covered by the retest named above; the random-walk exponent itself has not been redone with nulls.

## Source check
DOI checked on Crossref today. Content from memory; the article is not open access.
