# Gaskell & Bowern: human gibberish resembles Voynichese

**Year:** 2022
**Status:** supported in general; one specific claim (word-length autocorrelation) weakened by the retest here

## Citation
D. E. Gaskell and C. L. Bowern, "Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text", *Proc. International Conference on the Voynich Manuscript 2022*, CEUR-WS Vol-3313, paper 4. https://ceur-ws.org/Vol-3313/paper4.pdf (local copy in `ledger/sources/ceur_voynich2022/`). Data and code: Zenodo (linked from the paper); a full copy ships inside Greshko's repository at `ledger/sources/naibbe_2025_github/.../figure_utils/gaskell_bowern_2022/`.
Related: A. Boxer, "Fingerprinting Gibberish: A Quantitative Comparison of the Voynich and Sloane MS 3188", same volume, paper 1 (Dee and Kelley's Enochian shares the triple repeats but not the hapax profile).

## Exact claim
Text that people invent with no meaning is far from random and shares many of the manuscript's oddities: low information content, repeated and tripled words, position biases in lines, and positive autocorrelation of word lengths. "The VMS plausibly resembles meaningful text for 38 out of 42 metrics, while it plausibly resembles gibberish for 41 out of 42." A random forest classed all five Voynich files as closer to gibberish, "albeit with low confidence". Conclusion: the results "refute the idea that the low-level linguistic structure of the VMS text is too non-random to be meaningless". The authors add that their samples are too short to test page-level and quire-level structure.

## Method
42 volunteers wrote 1 to 3 pages of invented text. 42 metrics were computed on randomized 200-word excerpts of each document and of a corpus of meaningful texts; ranges compared; a random forest trained to separate gibberish from meaningful text and then applied to Voynich files.

## Data and transcription
Five Voynich files: v101, Takahashi EVA full and basic, Currier A and B. 38 gibberish transcriptions (about 80 to 480 words each; the retest uses the 37 with at least 100 words). About 70 meaningful texts, historical and modern.

## Controls run
- Meaningful texts in many languages: yes.
- Several transliterations: yes.
- A contamination check (participants who knew the manuscript against those who did not): yes.
- Own-shuffle nulls for the metrics: **no**. Every metric is compared between classes of text, never with the same text shuffled.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | no | The classifier is trained on known gibberish and known language |
| 2 | No own-shuffle baseline | yes | "Positive autocorrelation" and the bias metrics are judged against other texts only |
| 3 | Single run, no variance | no | Distributions over excerpts and samples |
| 4 | Mismatched controls | yes | 200-to-480-word samples by modern English-speaking students against a 38,000-word fifteenth-century book |
| 5 | Train/test leakage | unclear | Some participants knew the manuscript; the authors checked and found small effects |
| 6 | Saturating / ill-posed metric | unclear | Several of the 42 metrics are length-sensitive, hence the 200-word windows |
| 7 | Narrow operationalization | no | The conclusion is limited to low-level structure |
| 8 | Transcription dependence | no | Five files |
| 9 | Overclaiming | unclear | "Refute" is strong for a result the classifier holds "with low confidence" |
| 10 | Multiple comparisons | yes | 42 metrics, no correction; the summary counts metrics that fall inside a 5-95% range |

## Later work
- Bowern & Gaskell (2022) ran ciphers through the same metrics (`verbose-cipher-proposals.md`).
- Greshko (2025) reused the pipeline for the Naibbe cipher.

## Retested here
`ledger/retests/wordlen-autocorrelation/`. The paper says positive autocorrelation of word lengths "is only observed in a limited number of natural languages, but is common in gibberish".

- Their own published metric file agrees with a weaker reading: median `wordlen_autocorr` is 0.00 for the 38 gibberish samples (half positive, range -0.24 to +0.23), about -0.10 for meaningful texts, and +0.11 for the Voynich files (all five positive, +0.08 to +0.19).
- Against each sample's own shuffle (30 seeds), 19% of gibberish samples are significantly positive (z > 2), 14% significantly negative, and the combined z is +1.3. Gibberish as a class is not positively autocorrelated; it is unsigned, with wide spread between writers.
- Voynich is strongly positive against every null: +0.120 against +0.043 for the within-page shuffle (z = +18.9), and still z = +13 against the within-line shuffle. It holds on v101 (+0.209), Takahashi (+0.100) and the space-merged view (+0.107).
- Latin is at zero (Bede +0.007, Caesar -0.001). Italian is strongly negative (-0.154, -0.156).

So the feature separates Voynich from language more sharply than the paper says, and it does not put Voynich inside typical gibberish. It puts Voynich at the upper edge of what individual gibberish writers produce.

## Retestable?
Yes. The whole dataset and `stats.py` are in `ledger/sources/`. Any of the 42 metrics can be given an own-shuffle null with `lib10.null_dist`.

## Retest priority
**High** (done for one metric). This paper is the main published support for the direction the README calls "least-dead", and round 4 reported the same autocorrelation as a new finding.

## Source check
Paper downloaded today; quotations checked against the local text. Class medians computed today from `results/metrics_paperv1.csv` in the bundled data.
