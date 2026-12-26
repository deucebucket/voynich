# The Naibbe cipher (Greshko)

**Year:** 2025
**Status:** supported as an existence proof for word shape and entropy; refuted as a model of the text's sequential structure by the retests here

## Citation
M. A. Greshko, "The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext", *Cryptologia*, published online 26 November 2025. https://doi.org/10.1080/01611194.2025.2566408
Code and data: https://github.com/greshko/naibbe-cipher , Zenodo https://doi.org/10.5281/zenodo.16415087 (local: `ledger/sources/naibbe_2025_github/`). Discussion thread: https://www.voynich.ninja/thread-4848.html

## Exact claim
A verbose homophonic substitution cipher that can be worked by hand with fifteenth-century materials turns Latin or Italian into text that is fully decipherable and reproduces many statistical properties of Voynich B at once. From the abstract in the repository: "the so-called 'ciphertext hypothesis' for the Voynich Manuscript remains viable". The author does not claim the manuscript was made this way; press coverage quotes him calling the cipher "almost certainly not the way that the manuscript was constructed" and saying it "fails in several major ways".

## Method
Plaintext is respaced into single letters and letter pairs (a die decides). Each letter is replaced by a Voynich-like glyph string taken from one of six tables (`alpha`, `beta1-3`, `gamma1-2`), chosen by drawing playing cards with fixed weights; each table has separate entries for a letter standing alone, as the first of a pair, or as the second. So one cipher word encodes one or two plaintext letters. Output is compared with Voynich B on glyph and word frequencies, word length, entropy, the Gaskell-Bowern metric set, a PCA, and long-range correlation.

## Data and transcription
Voynich B in EVA. Plaintexts: Pliny's *Natural History*, Caesar, Dante. Twenty reference ciphertexts with different card decks.

## Controls run
- Multiple encryptions (20): yes.
- Decryption check (positive control for decipherability): yes.
- Comparison with Timm & Schinner output and with the Gaskell-Bowern corpus: yes.
- Own-shuffle nulls on ciphertext and on Voynich B: partly (the long-range table in the repository has a shuffled column).

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | no | Decryption is demonstrated; known plaintexts used |
| 2 | No own-shuffle baseline | unclear | Present for long-range correlation; not for the word-order statistics tested below, as far as the repository shows |
| 3 | Single run, no variance | no | 20 ciphertexts |
| 4 | Mismatched controls | unclear | Compared with Voynich B only; ciphertext has no pages or paragraphs |
| 5 | Train/test leakage | yes | The tables were designed from Voynich word and glyph frequencies, so matching those frequencies is by construction. Only properties not used in the design count as evidence |
| 6 | Saturating / ill-posed metric | unclear | Several matched properties (word length, Zipf) are ones many processes match |
| 7 | Narrow operationalization | no | The conclusion is limited to "viable" |
| 8 | Transcription dependence | yes | EVA carving defines the table entries |
| 9 | Overclaiming | no | The paper lists its own failures |
| 10 | Multiple comparisons | yes | A parameter sweep log (`references/voynichesque_sweep_log_nathist_5000n.csv`) shows many variants were tried and one kept |

## Later work
Too recent for published replies. The author's own repository data already show two misses: Hurst exponent 0.53 for Naibbe against 0.677 for Voynich B, and word-length autocorrelation -0.03 for all 20 ciphertexts against +0.08 to +0.19 for the five Voynich files.

## Retested here
The published 34,764-token ciphertext of Pliny against the manuscript, 30 seeds per null. Everything below concerns structure the cipher design did not use.

| Statistic | Voynich running text | Naibbe ciphertext |
|---|---|---|
| Word-length autocorrelation, lag 1 | +0.120, z = +18.9 above within-page shuffle | -0.024, z = -4.1 |
| Adjacent words one glyph apart | 4.34% vs 3.43% null, z = +9.9 | 1.46% vs 1.85% null, z = -5.3 |
| One-edit relative within 20 words, against global shuffle | 41.3% vs 31.0%, z = +62 | 27.2% vs 27.2%, z = 0.0 |
| Section information (bits/word, 34,764 tokens) | 0.311, z = +98 | 0.002, z = -1 |

The ciphertext behaves like the Latin beneath it on the first two rows (languages are also negative there) and like an IID word stream on the last two. The last row is structural: when a cipher word stands for one or two letters, no word can be a topic word, so the plaintext's topics vanish. Any cipher of this class has the same problem. A Naibbe-type cipher therefore cannot be how the manuscript's page-level vocabulary clustering arose, unless the tables themselves were changed from page to page.

## Retestable?
Yes, done on the published ciphertext. The code is public, so variants (tables that drift by page, larger plaintext units) can be generated and run through `ledger/retests/`.

## Retest priority
**High** (done). It is the newest and most complete cipher proposal, and its public data made the test nearly free.

## Source check
Repository code, tables, ciphertexts and metric files read today. DOI checked on Crossref. The article text is behind a 403 for automated access and was not read; the quoted limitations are from press coverage found by web search today, so the full list of failures the author admits is not known to me.
