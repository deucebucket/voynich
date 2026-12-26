# Stolfi's "Chinese theory": a monosyllabic, tonal language

**Year:** 1997-2002
**Status:** contested; never tested against an own-shuffle or a competing generator

## Citation
J. Stolfi, "Chinese Theory Redux: Comparing the VMS and East Asian word length distributions", web page, 18 January 2002 (archived copy: `ledger/sources/stolfi_pages/chinese-theory.html`), and "On the VMS Word Length Distribution", 23 December 2000 (`ledger/sources/stolfi_pages/word-length.html`). Original site: https://www.ic.unicamp.br/~stolfi/voynich/ (these pages now return 404). No DOI.

## Exact claim
1. (2000) The length distribution of distinct Voynich words matches a binomial "almost perfectly": 1 plus nine coin tosses, mean 5.5, with labels and running text giving the same curve.
2. (2002) Monosyllabic East Asian languages written phonetically (Vietnamese, Chinese pinyin, Tibetan) also have compact, near-binomial word-length distributions, so the binomial shape "considerably strengthens" the idea that each Voynich word is one syllable of such a language, with tone marks written as letters.

Stolfi first read the binomial as evidence for a codebook with Roman-numeral-like codes, then reversed after the East Asian samples.

## Method
Histograms of word-type length, compared by eye with binomial curves and with four or five other texts.

## Data and transcription
Majority-vote reading of the interlinear file, 35,027 tokens, unreadable words dropped. Length was counted in two different alphabets (one merging `a o y e i` into the preceding letter). Comparison texts: Pentateuch in Vietnamese and Latin, *War of the Worlds*, Chinese and Tibetan samples.

## Controls run
Other languages, truncated to the same token count. No goodness-of-fit statistic, no shuffle, no generated text.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | Never shown that the test separates monosyllabic languages from, say, a codebook or a table-and-grille text, which he himself said give the same curve |
| 2 | No own-shuffle baseline | yes | No null for how binomial a length histogram looks by chance given the glyph inventory |
| 3 | Single run, no variance | yes | One sample per language, fit judged by eye |
| 4 | Mismatched controls | yes | Vietnamese length was counted in bytes of an ASCII encoding with separate diacritic bytes; pinyin was re-encoded after the fact to improve the fit |
| 5 | Train/test leakage | unclear | The alphabet used to count Voynich length was chosen with the result in view |
| 6 | Saturating / ill-posed metric | yes | "Looks binomial" on 8-10 bins fits many unimodal distributions |
| 7 | Narrow operationalization | yes | One statistic (word-length shape) carries a claim about language family |
| 8 | Transcription dependence | yes | The match appears in one alphabet and is weaker in the other, by his own account |
| 9 | Overclaiming | no | He calls it a theory and reports his own reversals |
| 10 | Multiple comparisons | yes | Several alphabets, encodings and languages tried; the best-looking pairing is shown |

## Later work
- The binomial length distribution is accepted as a real feature. Hermes (2022) lists it as one of three key anomalies. Timm & Schinner's generator and the Naibbe cipher both reproduce it.
- Bowern & Lindemann (2021) found no East Asian language sample matching Voynich character entropy.
- Lindemann (2022, CEUR-WS Vol-3313 paper 9) ranked language families by word-level type-token statistics; isolating languages were not the best match.
- Reddy & Knight (2011) note that if words were syllables, word-level statistics should look like syllable statistics of the control; not followed up.

## Retestable?
Yes. Claim 1 with repo data: fit binomial and alternatives (Poisson, shifted negative binomial) to type-length counts in `voynich_running`, with a chi-square or KL statistic, under three length definitions (`lib10.tokenize` units, raw EVA characters, v101 glyphs from `ledger/sources/.../voynichese/`), and with the glyph-inventory null. Claim 2 needs syllable-segmented Vietnamese or Chinese text, which is freely downloadable.

## Retest priority
**Low-medium.** Cheap, but word-length shape cannot decide between a tonal language, a codebook and a generator. Round 1 already used word length ("4.29 in a tight bell") as an argument, and only against Latin.

## Source check
Both archived pages read today.
