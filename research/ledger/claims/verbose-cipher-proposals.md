# Verbose-cipher proposals

**Year:** 1976 onward (Bennett's entropy result), 2006 (Pelling), 2010s (Zandbergen's experiments), 2022 (Bowern & Gaskell; Hermes)
**Status:** contested; shown capable of matching character entropy, not shown to match word-order and page-level structure

## Citation
- W. R. Bennett, *Scientific and Engineering Problem-Solving with the Computer*, Prentice-Hall, 1976 (first report of the low second-order entropy).
- N. Pelling, *The Curse of the Voynich*, Compelling Press, 2006 (verbose pairs such as `qo`, `ol`, `or`, `aiin` as single cipher units).
- R. Zandbergen, "From digraph entropy to word entropy" and related pages, https://www.voynich.nu/extra/sol_ent.html (archived copy: `ledger/sources/voynich_nu_pages/sol_ent.html`).
- C. L. Bowern and D. E. Gaskell, "Enciphered after all? Word-level text metrics are compatible with some types of encipherment", CEUR-WS Vol-3313, paper 6, 2022. https://ceur-ws.org/Vol-3313/paper6.pdf (local copy in `ledger/sources/ceur_voynich2022/`).
- J. Hermes, "Polygraphia III: The cipher that pretends to be an artificial language", CEUR-WS Vol-3313, paper 7, 2022. https://ceur-ws.org/Vol-3313/paper7.pdf

## Exact claim
The unusually low conditional character entropy (about 2 bits against 3 to 4 for languages) arises because one plaintext letter is written as several glyphs. Under that reading the true alphabet is a set of glyph groups, and the text may be an ordinary language underneath.
- Bowern & Gaskell: of 22 text manipulations, "the encoding of multiple phonemes (or orthographic characters) as bigraphs ... lowers character entropy to the levels seen in Voynichese, for Latin-encoded texts"; added nulls also help. Their conclusion is limited: low predictability "is not conclusive evidence that the Voynich manuscript is gibberish".
- Hermes: Trithemius's *Polygraphia* III, used as a random-choice code, gives text close to Voynich on joint entropy, word length and repetitiveness.

## Method
Apply transformations (bigraph substitution, nulls, affix insertion, the Crema cipher and others) to known texts; measure the Gaskell-Bowern metric set on 200-word excerpts; rank by Euclidean distance to the Voynich samples.

## Data and transcription
Five Voynich files (v101, Takahashi EVA full and basic, Currier A and B). Source texts: Latin-alphabet Wikipedia samples and historical texts.

## Controls run
Untransformed texts; gibberish samples; several transcriptions. No own-shuffle nulls. No held-out metric: the same metrics define "close".

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | no | Known plaintexts are enciphered |
| 2 | No own-shuffle baseline | yes | Distances between texts only; nothing is compared with its own shuffle |
| 3 | Single run, no variance | no | Randomized 200-word excerpts give spread |
| 4 | Mismatched controls | yes | 200-word windows cannot see page or section structure; modern Wikipedia text as plaintext |
| 5 | Train/test leakage | unclear | Bigraph tables were designed to look like Voynich glyph pairs |
| 6 | Saturating / ill-posed metric | yes | Euclidean distance over 42 correlated metrics; character entropy is the property every verbose scheme is built to match |
| 7 | Narrow operationalization | no | Conclusion is "not ruled out" |
| 8 | Transcription dependence | no | Five transcriptions used |
| 9 | Overclaiming | no | Explicitly limited |
| 10 | Multiple comparisons | yes | 22 manipulations, best ones highlighted |

## Later work
- The Naibbe cipher (2025) is the fullest worked example (`naibbe-cipher.md`).
- Round 7 of this project stripped affixes and found 1.7-glyph cores, concluding the affixes "are constitutive of the word forms, not an encoding layer". That is a test of one verbose reading (affix = null), on one seed.
- Round 8 re-carved the alphabet three ways (benches, `iin` groups, `qo`/`eey`) and found the anomalies unchanged. Re-carving is exactly the inverse of a verbose cipher, so this round answered part of the question without naming it.

## Retested here
Indirectly, through the Naibbe ciphertext, which is a verbose homophonic cipher. It matches character-level structure and fails every word-order and page-level statistic tried (`naibbe-cipher.md`). The general point: a verbose cipher works below the word, so it inherits the plaintext's word-order statistics if cipher words are plaintext words, and destroys them if cipher words are letters. Neither gives Voynich's pattern (positive word-length autocorrelation, adjacent near-copies above chance, strong page vocabulary).

## Retestable?
Yes, with repo data. `lib10.ludling` applies any per-word transform; write a bigraph table, encipher the four language corpora, and run `metric_suite` plus the three retests. Predictions to check: H2 falls to about 2.6 (expected), while word-length autocorrelation and one-edit adjacency keep the sign of the plaintext (negative).

## Retest priority
**High.** It is the main surviving cipher family, the README's "not a cipher" position was reached by testing only simple substitution and per-word ludlings of Latin and Italian, and the test costs one short script.

## Source check
Both CEUR papers downloaded today and their abstracts and method tables read. Pelling and Bennett from memory.
