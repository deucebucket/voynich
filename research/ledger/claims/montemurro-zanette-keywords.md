# Montemurro & Zanette: keywords and section information

**Year:** 2013
**Status:** measurement supported; the inference "genuine linguistic structure" is refuted by the retest in this ledger

## Citation
M. A. Montemurro and D. H. Zanette, "Keywords and Co-Occurrence Patterns in the Voynich Manuscript: An Information-Theoretic Analysis", *PLoS ONE* 8(6): e66344, 2013. https://doi.org/10.1371/journal.pone.0066344 (local: `ledger/sources/montemurro_zanette_2013/paper.pdf`)

## Exact claim
Words are distributed unevenly over the manuscript. The information this carries about which part of the text a word is in, measured against a shuffled text, is comparable to that of real languages (the abstract's wording: the text "presents a complex organization in the distribution of words that is compatible with those found in real language sequences"). The most informative words cluster by illustrated section, and sections with related drawings (herbal and pharmaceutical) share more of them. The paper concludes that this "limits severely the scope of the hoax hypothesis and suggests the presence of a genuine linguistic structure"; the abstract says the results "give support to the presence of a genuine message inside the book".

## Method
Cut the text into P equal parts. For each word compute the entropy of its distribution over parts, minus the expected entropy for a shuffled text. Sum over words to get bits per word; scan P. Build a word-word network from similarity of distributions, with p-values from repeated shuffles.

## Data and transcription
EVA transliteration from Stolfi's interlinear file, whole text in folio order. Comparison texts include Augustine's *Confessions* (Latin), *On the Origin of Species* (English) and a Chinese text, plus yeast DNA and Fortran code.

## Controls run
- Own global shuffle, analytic expectation and repeated realizations: **yes**, this is the paper's strength.
- Other languages and two non-language sequences: yes.
- A meaningless text with drifting vocabulary (hoax-type generator, glossolalia, copy process): **no**.
- Any separation of topic from Currier language or scribe: **no**.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | The method was never shown to return a low value on meaningless text that drifts. It does not: see the retest |
| 2 | No own-shuffle baseline | no | Done properly |
| 3 | Single run, no variance | no | Shuffle expectation and p-values given |
| 4 | Mismatched controls | yes | Controls differ in length, script and genre; none is a 15th-century herbal or a text in two scribal dialects |
| 5 | Train/test leakage | no | Nothing fitted |
| 6 | Saturating / ill-posed metric | no | Well defined, bias handled by the shuffle term |
| 7 | Narrow operationalization | yes | The statistic sees only how words are spread over parts. It ignores word order entirely, yet the conclusion is about language |
| 8 | Transcription dependence | yes | One transliteration |
| 9 | Overclaiming | yes | "Genuine linguistic structure" from a statistic that any non-stationary token source satisfies |
| 10 | Multiple comparisons | unclear | The scale P is scanned and the maximum reported, for all texts alike |

## Later work
- Timm & Schinner (2020) replied that their generator has long-range structure too. They did not publish the M&Z statistic on it.
- Reddy & Knight (2011) had found weaker page topicality than English.
- Sterneck et al. (2021) showed topic clusters track scribe as well as subject (`sterneck-topic-modeling.md`).
- The round-10 foundation found Voynich's word MI excess beyond distance 5 is page-level vocabulary clustering.

## Retested here
`ledger/retests/keyword-section-information/`, 30 shuffles per text, every text cut to the same length. Excess information in bits per word (maximum over P):

| Text, 10,832 tokens | Excess | z at P=16 |
|---|---|---|
| Voynich running text (first 10,832) | 0.168 | +29 |
| Voynich, Currier A only | 0.169 | +34 |
| Voynich, Currier B only | 0.202 | +44 |
| Latin, Bede | 0.184 | +45 |
| Latin, Caesar | 0.128 | +24 |
| Italian, Decameron | 0.139 | +22 |
| Italian, Dante | 0.065 | +12 |
| **Timm & Schinner generator text (meaningless)** | **0.456** | +85 |
| **Recency-copy control, 10% copies (meaningless)** | **0.111** | +22 |
| Recency-copy control, 50% copies | 0.700 | +122 |
| IID words (negative control) | 0.003 | 0 |
| **Naibbe ciphertext of Pliny (meaningful plaintext)** | **0.003** | +1 |

What this shows:
1. The measurement replicates. Voynich is in the range of the language controls, and it stays there inside Currier A alone and B alone, so the A/B split is not what drives it.
2. The inference fails. Two meaningless texts score like languages or higher. A process where one token in ten copies a random word from the last 300 already reaches Latin's value.
3. The statistic is not necessary for meaning either: a real Latin text under the Naibbe cipher scores zero, because each cipher word stands for one or two letters.
So the M&Z value is evidence against stationary random generation and against letter-level verbose ciphers of the Naibbe type. It is not evidence for language.

## Retestable?
Yes, done. The full-length figures (34,764 tokens) are in the results JSON: Voynich 0.311, Latin 0.13 to 0.16, Italian 0.05 to 0.18.

## Retest priority
**High** (done). It is the most cited "it is language" result, and the missing control was free.

## Source check
Paper downloaded and read today; quotations checked against the local text.
