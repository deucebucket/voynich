# Landini: spectral analysis

**Year:** 2001
**Status:** supported as measurement; superseded by tests with nulls

## Citation
G. Landini, "Evidence of linguistic structure in the Voynich manuscript using spectral analysis", *Cryptologia* 25(4), 2001, 275-295. https://doi.org/10.1080/0161-110191889932

## Exact claim
Treating the transliterated text as a numeric signal, its power spectrum shows long-range correlations and peaks at word and line scale similar to natural-language texts and unlike random sequences. This is read as "evidence of linguistic structure".

## Method
Map characters to numbers; Fourier power spectrum; compare slopes and peaks with a few known texts and with randomized sequences.

## Data and transcription
EVA transliteration from the interlinear file.

## Controls run
A few language texts; randomized (shuffled) sequences.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | No structured non-language text shown to fail |
| 2 | No own-shuffle baseline | unclear | Randomized sequences were used; whether they were shuffles of the Voynich text at word and page level is not something I could check today |
| 3 | Single run, no variance | yes | Single spectra |
| 4 | Mismatched controls | yes | A handful of texts |
| 5 | Train/test leakage | no | Nothing fitted |
| 6 | Saturating / ill-posed metric | yes | The character-to-number mapping is arbitrary and affects the spectrum |
| 7 | Narrow operationalization | yes | "Not random" presented as "linguistic" |
| 8 | Transcription dependence | yes | One transliteration |
| 9 | Overclaiming | yes | Title claims linguistic structure |
| 10 | Multiple comparisons | unclear | Not reported |

## Later work
Same logic and same gap as Schinner (2007), who read similar correlations as evidence of a hoax, and as Montemurro & Zanette (2013). The M&Z retest in this ledger applies: long-range structure of this kind appears in meaningless copy-process text.

## Retestable?
Yes, with repo data, but the word-MI-by-distance profile in `REPORT10_FOUNDATION.md` already answers the same question with nulls.

## Retest priority
**Low.**

## Source check
DOI checked on Crossref today. Content from memory; the article was not downloaded.
