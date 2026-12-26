# Timm & Schinner's self-citation generator

**Year:** 2014 (Timm, preprint), 2019/2020 (Timm & Schinner, journal)
**Status:** contested; partly supported and partly refuted by the retests in this ledger

## Citation
- T. Timm, "How the Voynich Manuscript was created", arXiv:1407.6639, 2014. https://arxiv.org/abs/1407.6639 (local: `ledger/sources/timm_2014_arxiv/paper.pdf`)
- T. Timm and A. Schinner, "A possible generating algorithm of the Voynich manuscript", *Cryptologia* 44(1), 2020, 1-19 (online 2019). https://doi.org/10.1080/01611194.2019.1596999
- Code and a generated sample: https://github.com/TorstenTimm/SelfCitationTextgenerator , Zenodo https://doi.org/10.5281/zenodo.2531632 (local: `ledger/sources/timm_schinner_generator_github/`)

## Exact claim
The scribe wrote the text by copying words already on the page, usually from nearby or from the line above, and changing them a little each time (swap a similar-looking glyph, add or drop a prefix, join or split). This "self-citation" explains at once: the dense network of words one glyph apart, the fact that frequent words have the most near-copies, the local repetition, the binomial word lengths, Zipf's law, the long-range correlations and the gradual shift from Currier A to B. The text therefore carries no message.

## Method
(2014) Counts on the manuscript: for frequent words, how many one-edit relatives exist and how they co-occur on pages. (2020) A Java program implementing copy-and-modify rules, seeded with one line of the manuscript; its 10,832-token output is compared with the manuscript on Zipf, word length, random-walk correlations and a similarity network.

## Data and transcription
Takahashi's EVA transliteration. Generator seeded with line f103v.P.9.

## Controls run
The generator output is the main evidence. A few natural-language texts (the repository has graphs for Greek, Arabic and Vietnamese samples) are shown for the similarity network. No own-shuffle null by distance, and the language texts were not run through the full comparison.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | no | The generator is a text with the mechanism present by construction |
| 2 | No own-shuffle baseline | yes | "Similar words occur near each other" was never compared with a page-preserving shuffle, so locality inside the page and shared page vocabulary are not separated |
| 3 | Single run, no variance | yes | One generated text, one seed (`method.random.pseudo.seed=19`) |
| 4 | Mismatched controls | yes | Generated text is 10.8k tokens against 38k; lines and pages are synthetic |
| 5 | Train/test leakage | yes | The seed line and the modification rules are taken from the manuscript. The output's own header reports that 70% of its tokens (7,678) are existing Voynich words |
| 6 | Saturating / ill-posed metric | yes | Zipf's law and binomial length are matched by many processes |
| 7 | Narrow operationalization | yes | "One algorithm reproduces a chosen list of statistics" is taken to show the text is meaningless |
| 8 | Transcription dependence | yes | One transliteration; one-glyph distance depends on the carving |
| 9 | Overclaiming | yes | A sufficient mechanism is presented as the explanation; ciphers that could also produce the statistics were not excluded |
| 10 | Multiple comparisons | yes | The generator has about a dozen tuned probabilities (see `PROPERTIES.md` in the repository) |

## Later work
- Gaskell & Bowern (2022) found human gibberish shares many Voynich properties, which supports a meaningless origin in general but not this mechanism.
- Matlach, Janečková & Dostál (2022) included the generator text in a symbol-periodicity study (`matlach-symbol-roles.md`).
- Greshko (2025) compared it with the Naibbe cipher (`naibbe-cipher.md`).
- Bowern & Lindemann (2021) treat it as the leading hoax-type account while preferring a linguistic reading.

## Retested here
`ledger/retests/self-citation-local-similarity/` and the two other retests, on the published generator text and the manuscript, 30 seeds per null.

**Supported:**
- Adjacent words one glyph apart: Voynich 4.34% against 3.43% under a within-page shuffle (z = +9.9). The generator text shows the same thing, 6.57% against 4.78% (z = +10.2). All four language controls and the Naibbe ciphertext are *below* their nulls (z from -5 to -21). This sign is the one feature here that separates Voynich and the generator from every language-derived text.
- The excess holds on two other transliterations (v101, Takahashi) and with uncertain spaces merged (z from +6 to +10).

**Qualified:**
- Most of "similar words are nearby" is page vocabulary, not locality. Share of tokens with a one-edit relative in the previous 20 words: real 41.3%, within-page shuffle 39.1%, global shuffle 31.0%. Four fifths of the effect survives shuffling the page.
- Shape differs. In the manuscript the excess decays smoothly from distance 1 to about 12. In the generator text it is a spike at distance 1 and a second one at distances 10 to 12 (its line length), with nothing between.

**Refuted for the published sample:**
- Word-length autocorrelation: Voynich +0.120 (z = +18.9 against the within-page shuffle); generator -0.001 (z = -2.0). The generator does not produce it.
- Section information (Montemurro-Zanette statistic, 10,832 tokens): Voynich 0.17 bits/word, generator 0.46. It overshoots by a factor of nearly three.

## Retestable?
Yes. Done for three signatures. Still open: the "copied from the line above" claim needs a position-aligned test (is the one-edit relative more often at the same horizontal position in the previous line than a within-line shuffle predicts?). `eva_lines.jsonl` and `lib10` are enough. The generator can also be rerun with other seeds from the jar in the repository to get variance.

## Retest priority
**High** (done in part). It is the best-specified mechanism in the field, it has public code, and rounds 3, 4 and 7 of this project argued against it using a home-made "Timm-style" generator rather than the published one.

## Source check
Repository, generated text and its header read today. DOI checked on Crossref. The 2014 preprint was downloaded; the 2020 article text was not (paywalled), so its description is from the repository README and memory.
