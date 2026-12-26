# Amancio et al.: network and intermittency statistics

**Year:** 2013
**Status:** supported as measurement (not a shuffled text); the "compatible with natural languages" reading has the same gap as Montemurro & Zanette

## Citation
D. R. Amancio, E. G. Altmann, D. Rybski, O. N. Oliveira Jr and L. da F. Costa, "Probing the Statistical Properties of Unknown Texts: Application to the Voynich Manuscript", *PLoS ONE* 8(7): e67310, 2013. https://doi.org/10.1371/journal.pone.0067310 (local: `ledger/sources/amancio_2013/paper.pdf`)

## Exact claim
A general framework to decide whether an unknown text is compatible with natural language. Applied to the manuscript: it "is mostly compatible with natural languages and incompatible with random texts". The paper also lists candidate keywords found by word intermittency (burstiness).

## Method
Word co-occurrence networks (degree, assortativity, clustering, shortest paths, selectivity), first-order statistics and intermittency of word recurrence. Each measurement is divided by its value on shuffled versions of the same text. Measurements are kept as "informative" if they separate real books from their shuffles. The Voynich value is then placed in the distribution over known texts.

## Data and transcription
The New Testament in 15 languages, plus novels in English and Portuguese. The Voynich transliteration used is not clearly identified in the text I read.

## Controls run
- Own shuffle, many realizations, for every measurement: **yes**. This is the best control design in the statistical literature on the manuscript.
- Other languages: yes, but one book.
- A structured meaningless text (generator, gibberish, cipher): **no**. "Random text" in this paper means word-shuffled text only.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | The framework was validated on language against shuffles; never on a non-language text with structure |
| 2 | No own-shuffle baseline | no | Central to the method |
| 3 | Single run, no variance | no | Shuffle fluctuations and across-text spread reported |
| 4 | Mismatched controls | yes | 15 translations of one book: genre, length and content are held fixed, so across-language spread is understated |
| 5 | Train/test leakage | no | Informative measures chosen on known texts, applied to Voynich |
| 6 | Saturating / ill-posed metric | unclear | Network measures depend on text length and vocabulary; normalization by shuffle addresses part of this |
| 7 | Narrow operationalization | yes | "Not a shuffle" is reported as "compatible with natural language" |
| 8 | Transcription dependence | yes | One transliteration, word level only |
| 9 | Overclaiming | yes | The abstract's two-way wording (language vs random) leaves out every other possibility |
| 10 | Multiple comparisons | yes | Dozens of measurements; the Voynich text is compatible on most, not all, and the misses are not corrected for |

## Later work
- Cited with Montemurro & Zanette as the statistical case for language.
- Gaskell & Bowern (2022) showed human gibberish is also far from random.
- The retest in `ledger/retests/keyword-section-information/` shows a meaningless copy process passes a shuffle-normalized test of this kind.

## Retestable?
Yes, with repo data plus public data. The network measures are a few dozen lines with numpy. The missing control is the point: run the framework on the Timm & Schinner text, the 38 gibberish samples and the Naibbe ciphertext (all in `ledger/sources/`), with `lib10.null_dist`.

## Retest priority
**Medium.** Same gap as M&Z, which is already retested; the specific network measures have not been.

## Source check
Paper downloaded today; abstract and method sections read.
