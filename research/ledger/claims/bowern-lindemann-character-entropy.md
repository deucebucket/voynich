# Bowern & Lindemann: character entropy and the linguistics review

**Year:** 2020 (preprint), 2021 (review)
**Status:** supported (the entropy gap is robust); the review's lean toward natural language is contested

## Citation
- L. Lindemann and C. Bowern, "Character Entropy in Modern and Historical Texts: Comparison Metrics for an Undeciphered Manuscript", arXiv:2010.14697, 2020. https://arxiv.org/abs/2010.14697 (local: `ledger/sources/lindemann_bowern_2020_arxiv/paper.pdf`)
- C. L. Bowern and L. Lindemann, "The Linguistics of the Voynich Manuscript", *Annual Review of Linguistics* 7, 2021, 285-308. https://doi.org/10.1146/annurev-linguistics-011619-030613
- Related: L. Lindemann, "Crux of the MATTR: Voynichese Morphological Complexity", CEUR-WS Vol-3313, paper 9, 2022. https://ceur-ws.org/Vol-3313/paper9.pdf

## Exact claim
1. Voynich conditional character entropy (h2) is about 2 bits, below every one of 311 language samples and 18 historical texts. From the preprint's abstract: "substantial manipulations of glyph composition are not sufficient to align conditional entropy levels with natural languages. The unusually predictable nature of the Voynichese script is not attributable to a particular script or transcription system, underlying language, or substitution cipher."
2. The cause is that "character placement is highly constrained within the word", which "may indicate the loss of phonemic distinctions from the underlying language".
3. (Review) Character-level behaviour is abnormal, while word-level and higher-level behaviour (word frequency, type-token ratios, topic structure) is language-like. The authors judge a natural-language origin with an unusual encoding more likely than a hoax.
4. (Lindemann 2022) Word-level statistics (MATTR, most-common-word share) place Voynichese nearest medieval Germanic samples and exclude heavily agglutinating families.

## Method
Plug-in h1 and h2 over characters on matched-size samples; Voynich under three transliteration schemes (maximal, simplified maximal, minimal); controls for script type, abbreviation, sample size.

## Data and transcription
Voynich text split by Currier language, scribe and transliteration scheme. 311 Wikipedia samples; 18 historical texts in 8 languages.

## Controls run
Many languages and scripts; sample-size study (h2 of random English samples by length, with standard deviation); three transliterations. No own-shuffle of the Voynich text. No generated or enciphered text in the 2020 paper (added in the 2022 conference papers).

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | For claim 3: the word-level "language-like" measures were not shown to reject meaningless text. Gaskell & Bowern (2022) later showed gibberish passes them |
| 2 | No own-shuffle baseline | yes | h2 was not compared with glyph-shuffled Voynich, which separates "small skewed alphabet" from "ordering constraint" |
| 3 | Single run, no variance | no | Sample-size variance was studied |
| 4 | Mismatched controls | yes | Modern Wikipedia prose against a 15th-century illustrated text; partly offset by the historical set |
| 5 | Train/test leakage | no | Nothing fitted |
| 6 | Saturating / ill-posed metric | no | h2 is well defined; size effects were checked |
| 7 | Narrow operationalization | yes | "Not attributable to ... substitution cipher" covers one-to-one substitution only; verbose and homophonic ciphers were not tried until 2022 |
| 8 | Transcription dependence | no | Three schemes, same result |
| 9 | Overclaiming | unclear | The preprint is careful; the review's summary that higher levels are "language-like" leans on tests without nulls |
| 10 | Multiple comparisons | no | One main statistic |

## Later work
- Bowern & Gaskell (2022) showed bigraph ciphers bring Latin down to Voynich h2 (`verbose-cipher-proposals.md`).
- Gaskell & Bowern (2022) showed human gibberish matches Voynich on most of the same metrics (`gaskell-bowern-gibberish.md`).
- Greshko (2025): in his repository's `entropy_results_*.csv`, conditional character entropy is about 2.33 for Naibbe ciphertexts against 2.25 for Voynich B in the same glyph-group alphabet (1.95 for Voynich B in plain EVA).

## Overlap with this project
Round 1's headline ("conditional entropy 2.62 bits/glyph vs Latin 3.48; that gap is the whole ballgame") is claim 1, published in 1976 by Bennett and redone at scale here. Round 8's re-carving is the paper's transliteration-scheme control. The round-10 foundation adds what the paper lacks: the within-page word-shuffle null (2.590 against 2.659, z = -115).

## Retestable?
Yes, with repo data; mostly done in the foundation report. Missing piece: h2 against the `glyph_within_word` null, to split the gap into inventory and ordering parts, and h2 on a bigraph-enciphered Latin as the positive control.

## Retest priority
**Low** for the entropy gap (settled three times over). **Medium** for claim 3, since the project's own README leans the other way on the same evidence.

## Source check
Preprint downloaded today; abstract quoted from the local text. Review DOI checked on Crossref; its content summarized from memory.
