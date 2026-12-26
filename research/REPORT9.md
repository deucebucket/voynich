> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Voynich Round 9 — The Two-Stream Test (the project owner's overwrite hypothesis, statistical form)

**The project owner's idea:** [project hypothesis, see Research Questions in the ledger] If something like that produced this text, the token stream might interleave a cover stream and a real stream, and splitting the stream the right way should make one substream suddenly behave like a language while its complement stays anomalous.

**Physical version, one line:** multispectral imaging of the vellum has found no erased or overwritten undertext, so the literal pen-and-pencil version is excluded; this round tests only the statistical version, interleaving inside the single visible stream.

Script: `scripts9/90_two_stream.py`. Results: `results9/two_stream.json`.

## Pre-registered reading (stated before the numbers were examined)

- Halves of a real language both still look like that language. A split Dante or Bede should stay Dante/Bede-like on both sides, apart from mechanical thinning effects.
- If Voynich is ONE system, every substream stays Voynich-like (H2 ≈ 2.6, neighbor diversity ≈ 0.97).
- If some split produces one Voynich substream that moves materially toward Latin whole-text values (H2 up toward 3.4, diversity down toward 0.90 or below) while its complement does not, **and** the same split does not do that to the generated fake, that is a live two-stream signal and would be reported as such.
- Splitting mechanically changes adjacency counts, so Voynich's split deltas are judged against the controls' split deltas under the same split, never against zero.

## Method

Corpora: Voynich (38,765 tokens), Bede Latin, Dante Italian, the round-1 generated fake, and word-shuffled Voynich. Blocks and metrics are round 3's, unchanged: adjacency means consecutive retained tokens within the same block (page for Voynich/fake/shuffle, stanza for Dante, fixed 10-sentence runs for Bede); metrics are glyph H2, neighbor-diversity median, repeated-bigram rate, adjacent one-edit rate, mean word length. One documented adaptation: neighbor-diversity type counts are taken from the substream itself, i.e. each substream is read as a standalone text; for the unsplit baseline this coincides with round 3, and **all five baselines reproduce the published round-3 ROW values exactly** (asserted in code). Split sides sum to the baseline token counts in every case (asserted).

Splits: (a) token parity within each line; (b) line parity within each block; (c) word-initial class (starts with glyph q) and, separately, gallows class (word contains a unit built on k/t/p/f, including the bench units ckh/cth/pch/fch/tch); (d) first half vs second half of each line by token index; (e) exploratory only: each word's glyphs split into even-position and odd-position subsequences, H1/H2 only.

## Baseline (unsplit, reproduces rounds 1–3)

| corpus | tokens | H2 | diversity | rep-bigram | one-edit % | mean len |
|---|---|---|---|---|---|---|
| Voynich | 38,765 | 2.622 | 0.972 | 0.223 | 4.57 | 4.29 |
| Latin (Bede) | 38,769 | 3.485 | 0.900 | 0.202 | 0.20 | 6.07 |
| Italian (Dante) | 38,769 | 3.392 | 0.807 | 0.405 | 2.41 | 3.86 |
| generated fake | 38,765 | 3.890 | 1.000 | 0.055 | 6.61 | 5.02 |
| shuffled Voynich | 38,765 | 2.687 | 1.000 | 0.180 | 3.36 | 4.29 |

## (a) PARITY — every other token in each line

| corpus | side | n | H2 | diversity | rep-bigram | one-edit % | mean len |
|---|---|---|---|---|---|---|---|
| Voynich | pos even | 20,913 | 2.714 | 1.000 | 0.123 | 4.21 | 4.36 |
| Voynich | pos odd | 17,852 | 2.630 | 1.000 | 0.159 | 4.48 | 4.21 |
| Latin | pos even | 19,681 | 3.495 | 1.000 | 0.093 | 0.36 | 6.02 |
| Latin | pos odd | 19,088 | 3.500 | 0.983 | 0.086 | 0.27 | 6.11 |
| Italian | pos even | 20,727 | 3.426 | 0.917 | 0.273 | 3.73 | 3.81 |
| Italian | pos odd | 18,042 | 3.426 | 0.946 | 0.222 | 3.38 | 3.92 |
| fake | pos even | 20,913 | 3.889 | 1.000 | 0.043 | 6.67 | 5.03 |
| fake | pos odd | 17,852 | 3.889 | 1.000 | 0.041 | 7.08 | 5.02 |
| shuffled | pos even | 20,913 | 2.689 | 1.000 | 0.131 | 3.48 | 4.30 |
| shuffled | pos odd | 17,852 | 2.678 | 1.000 | 0.122 | 3.52 | 4.29 |

**Verdict: FAIL.** Latin's two halves stay Latin (H2 3.495 / 3.500 against a 3.485 baseline), exactly as a real language should. Voynich's two halves stay Voynich (2.714 / 2.630 against 2.622); neither moves toward 3.4. Diversity rises to the 1.000 ceiling on both Voynich sides, but it rises the same way in Latin (0.900 → 1.000 / 0.983) and Italian: thinning adjacency mechanically saturates diversity in every corpus, so the upward move is an artifact of the split, not information. Judged against the controls' deltas, as pre-registered, there is no asymmetry to explain. There is no every-other-word stream hiding in the lines.

## (b) LINE PARITY — every other line in each block

| corpus | side | n | H2 | diversity | rep-bigram | one-edit % | mean len |
|---|---|---|---|---|---|---|---|
| Voynich | line even | 19,937 | 2.636 | 0.992 | 0.161 | 4.70 | 4.30 |
| Voynich | line odd | 18,828 | 2.600 | 0.977 | 0.174 | 4.42 | 4.28 |
| Latin | line even | 18,875 | 3.483 | 0.917 | 0.144 | 0.18 | 6.09 |
| Latin | line odd | 19,894 | 3.485 | 0.909 | 0.154 | 0.19 | 6.04 |
| Italian | line even | 26,052 | 3.394 | 0.824 | 0.369 | 2.47 | 3.85 |
| Italian | line odd | 12,717 | 3.382 | 0.819 | 0.323 | 2.68 | 3.89 |
| fake | line even | 19,937 | 3.889 | 1.000 | 0.041 | 6.57 | 5.02 |
| fake | line odd | 18,828 | 3.889 | 1.000 | 0.042 | 6.64 | 5.03 |
| shuffled | line even | 19,937 | 2.691 | 1.000 | 0.127 | 3.35 | 4.30 |
| shuffled | line odd | 18,828 | 2.678 | 1.000 | 0.127 | 3.39 | 4.28 |

**Verdict: FAIL.** The flattest split of the round. Both Voynich line-parities sit within ±0.04 H2 of baseline with diversity at or above baseline; Latin's two halves are indistinguishable from whole Latin. (The Italian sides are token-unbalanced, 26,052 vs 12,717, an artifact of short stanza blocks putting most tokens in "even" lines; both sides are nonetheless Dante-like, so the imbalance does not affect the verdict.) No alternate-line stream exists.

## (c1) INITIAL CLASS — words starting with glyph q vs all others

| corpus | side | n | H2 | diversity | rep-bigram | one-edit % | mean len |
|---|---|---|---|---|---|---|---|
| Voynich | q-initial | 5,381 | 1.697 | 0.900 | 0.458 | 12.69 | 4.76 |
| Voynich | non-q | 33,384 | 2.640 | 0.969 | 0.222 | 5.05 | 4.22 |
| Latin | q-initial | 2,171 | 1.543 | 0.665 | 0.767 | 14.19 | 4.47 |
| Latin | non-q | 36,598 | 3.490 | 0.906 | 0.185 | 0.21 | 6.16 |
| Italian | q-initial | 1,086 | 1.232 | 0.882 | 0.439 | 11.46 | 5.07 |
| Italian | non-q | 37,683 | 3.398 | 0.807 | 0.401 | 2.57 | 3.83 |
| fake | q-initial | 2,489 | 3.517 | 0.800 | 0.183 | 26.26 | 5.07 |
| fake | non-q | 36,276 | 3.884 | 1.000 | 0.057 | 6.76 | 5.02 |
| shuffled | q-initial | 5,381 | 1.697 | 0.900 | 0.454 | 11.14 | 4.76 |
| shuffled | non-q | 33,384 | 2.694 | 1.000 | 0.185 | 3.78 | 4.22 |

**Verdict: FAIL, and the movement is in the wrong direction.** The q-initial slice is the most formulaic slice of every corpus, not a hidden language: its H2 collapses (Voynich 1.697, Latin 1.543, Italian 1.232) because an initial-letter class is a closed, self-similar word family. Latin's own q-words (the quod/qui/quam function-word clan) are far more closed than Voynich's qo- words (diversity 0.665 vs 0.900, rep-bigram 0.767 vs 0.458), so if anything Voynich's q class is *looser* than a real language's equivalent class. The complement (non-q) is just the whole text minus a garnish, at baseline everywhere. Decisive control: shuffled Voynich's q-initial H2 is **identical** to real Voynich's (1.6966 in both). Class membership is a property of the word forms, which shuffling preserves, so this split is blind to stream order; an interleaving is a claim about order, and a split that cannot tell real order from shuffled order cannot test it. What the q split measures is the word stock, and the word stock was already measured in rounds 2 and 7.

## (c2) GALLOWS CLASS — words containing a gallows glyph vs words without

| corpus | side | n | H2 | diversity | rep-bigram | one-edit % | mean len |
|---|---|---|---|---|---|---|---|
| Voynich | gallows | 19,732 | 2.582 | 1.000 | 0.146 | 5.17 | 4.93 |
| Voynich | non-gallows | 19,033 | 2.354 | 0.918 | 0.415 | 8.34 | 3.63 |
| Latin | gallows* | 20,566 | 3.353 | 0.944 | 0.114 | 0.33 | 7.17 |
| Latin | non-gallows* | 18,203 | 3.339 | 0.900 | 0.283 | 0.59 | 4.83 |
| Italian | gallows* | 11,629 | 3.227 | 1.000 | 0.109 | 0.72 | 5.41 |
| Italian | non-gallows* | 27,140 | 3.202 | 0.757 | 0.542 | 5.42 | 3.20 |
| fake | gallows | 18,615 | 3.821 | 1.000 | 0.036 | 6.52 | 6.20 |
| fake | non-gallows | 20,150 | 3.684 | 0.971 | 0.128 | 12.87 | 3.94 |
| shuffled | gallows | 19,732 | 2.594 | 1.000 | 0.125 | 3.57 | 4.93 |
| shuffled | non-gallows | 19,033 | 2.394 | 0.923 | 0.391 | 7.29 | 3.63 |

*For Latin and Italian the same mechanical rule (word contains a letter from {k, t, p, f}) is applied; there it is an arbitrary letter class, included as a placebo split.

**Verdict: FAIL.** This is the only split where a Voynich side moves at all on diversity (non-gallows 0.972 → 0.918), and it fails on three independent grounds. First, its H2 moves the *wrong* way (2.622 → 2.354, away from Latin's 3.485): the non-gallows half is more predictable, not more language-like. Second, the shuffled control reproduces the move almost exactly (H2 2.394, diversity 0.923, rep-bigram 0.391 against real 2.354 / 0.918 / 0.415), so the effect lives in the word forms (the short daiin/ol/ar stock carries no gallows), not in any stream order. Third, the placebo splits show class restriction alone manufactures this kind of shift in real languages too (Latin's two arbitrary halves both sit ~0.14 below whole-Latin H2). The gallows split separates long words from short words. It does not separate two streams.

## (d) LINE POSITION — first half of each line vs second half

| corpus | side | n | H2 | diversity | rep-bigram | one-edit % | mean len |
|---|---|---|---|---|---|---|---|
| Voynich | first half | 20,913 | 2.625 | 1.000 | 0.164 | 4.63 | 4.35 |
| Voynich | second half | 17,852 | 2.615 | 1.000 | 0.163 | 4.27 | 4.22 |
| Latin | first half | 19,681 | 3.492 | 0.900 | 0.174 | 0.24 | 5.93 |
| Latin | second half | 19,088 | 3.474 | 0.929 | 0.128 | 0.16 | 6.21 |
| Italian | first half | 20,727 | 3.366 | 0.795 | 0.414 | 3.18 | 3.60 |
| Italian | second half | 18,042 | 3.405 | 0.889 | 0.229 | 2.01 | 4.17 |
| fake | first half | 20,913 | 3.888 | 1.000 | 0.042 | 6.69 | 5.02 |
| fake | second half | 17,852 | 3.889 | 1.000 | 0.042 | 6.80 | 5.02 |
| shuffled | first half | 20,913 | 2.689 | 1.000 | 0.130 | 3.28 | 4.30 |
| shuffled | second half | 17,852 | 2.679 | 1.000 | 0.121 | 3.48 | 4.29 |

**Verdict: FAIL.** Voynich's line-heads and line-tails are statistically the same text (H2 2.625 vs 2.615, a 0.010 gap, smaller than the corresponding Latin gap). Whatever is written at the start of a Voynich line is made of the same stuff as what is written at the end of it. No positional stream exists.

## (e) GLYPH PARITY inside words — EXPLORATORY, H1/H2 only

Each word's glyphs are split into the subsequence at even positions (1st, 3rd, 5th glyph) and the subsequence at odd positions, each concatenated in reading order into one glyph stream per corpus.

| corpus | even-pos glyphs | H1 | H2 | odd-pos glyphs | H1 | H2 | whole-text H2 |
|---|---|---|---|---|---|---|---|
| Voynich | 92,905 | 3.938 | 3.413 | 73,483 | 3.824 | 3.402 | 2.622 |
| Latin | 127,029 | 4.038 | 3.841 | 108,207 | 3.775 | 3.641 | 3.485 |
| Italian | 85,511 | 4.011 | 3.811 | 64,191 | 3.670 | 3.575 | 3.392 |
| fake | 107,208 | 3.908 | 3.893 | 87,504 | 3.905 | 3.891 | 3.890 |
| shuffled | 92,905 | 3.938 | 3.463 | 73,483 | 3.824 | 3.435 | 2.687 |

**Verdict: no signal, and the one tempting number is an artifact.** Voynich's two glyph subsequences are nearly identical to each other (H2 3.413 vs 3.402), so there is no hidden asymmetry between the "even layer" and the "odd layer" of its words. Both sit higher than whole-text Voynich H2 (2.622), and it would be easy to misread 3.41 as "close to Latin's 3.485." It is not evidence: splitting destroys within-word positional structure, and the same operation raises Latin's subsequences to 3.641–3.841, *above* whole-Latin, and Dante's to 3.575–3.811. Every structured text does this. The fake, whose words carry no positional glyph structure to destroy, stays flat (3.893 / 3.891 against 3.890), the same flatness signature it showed under glyph reversal in round 5. A subsequence H2 is not a text's H2 and cannot be compared to one; reported for completeness, labeled exploratory, and it separates nothing.

## Mechanical effects flagged (apply to every split above)

1. **Thinning saturates diversity.** Any split that keeps roughly every other token (a, b, d) pushes neighbor diversity toward the 1.000 ceiling in *all* corpora, Latin included (0.900 → 1.000). Upward diversity moves in thinned substreams are uninformative; only a downward move against that pressure could have counted, and the only downward moves observed (c1, c2) are word-form effects reproduced by the shuffled control.
2. **Thinning deflates repeated bigrams; class restriction inflates them.** Both happen in the controls in the same directions and rough magnitudes as in Voynich.
3. **Class splits read the word stock, not the order.** For split (c), the shuffled control matches real Voynich nearly digit for digit (q-initial H2 identical at 1.6966). Any conclusion drawn from a class split alone would be a conclusion about vocabulary composition, which rounds 2, 7, and 8 already covered.

## Bottom line

The two-stream hypothesis fails in all five split forms. Under the order-based splits (parity, line parity, line position) every Voynich substream stays within 0.09 H2 of the whole text and at or above its diversity; the largest H2 excursion in the entire round is +0.092, in the direction the mechanical thinning of Latin also produces. Under the class splits, the only movements are word-stock effects that Voynich's own shuffle reproduces, and the q class is *less* closed than Latin's equivalent class. Under glyph parity, the two layers of each word are statistically indistinguishable from each other.

That distribution is itself the finding: the anomaly is not concentrated anywhere. It is in every other word, every other line, the heads and the tails of lines, the gallows words and the plain words, in equal measure. An interleaved cover stream would have to be interleaved at a granularity finer than the word, the line, the line-half, and the word class simultaneously, which stops being an interleaving and becomes a property of the writing system itself. Whatever Voynich is, it is one system, uniformly, all the way through. There is no second text in the stream to erase down to.

No meanings assigned, no decipherment claimed, nothing translated.
