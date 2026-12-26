# Zandbergen: transliterations and baseline statistics

**Year:** 1998 onward; reference files 2017-2024; keynote 2022
**Status:** supported; this is the field's reference data, and its caveats are the field's transcription holes

## Citation
- R. Zandbergen, *The Voynich Manuscript* (web site), https://www.voynich.nu/ . Transliteration page: https://www.voynich.nu/transcr.html . Entropy pages: https://www.voynich.nu/extra/sol_ent.html .
- R. Zandbergen, "Transliteration of the Voynich MS Text", keynote, CEUR-WS Vol-3313, 2022. https://ceur-ws.org/Vol-3313/keynote1.pdf (local: `ledger/sources/ceur_voynich2022/keynote1.pdf`)
- G. Landini and R. Zandbergen, EVA (the Extensible Voynich Alphabet), 1998.
- Reference files downloaded today to `ledger/sources/voynich_nu_transliterations/`: `ZL3b-n.txt` (Zandbergen-Landini, IVTFF format) and `RF1b-e.txt` (Zandbergen's reference transliteration in the v101-derived alphabet).

## Exact claim
Not one claim but a set of documented facts that later work depends on:
1. Every transliteration is an interpretation. The main ones (FSG, Currier, Takahashi, Glen Claston's v101, ZL, RF) differ in which strokes count as one character and in where words end.
2. A share of word spaces is uncertain; ZL marks them (comma) separately from clear spaces (period). In this repo's running text that is 2,446 of about 30,700 spaces.
3. The low second-order character entropy is concentrated in the predictable first and last characters of words; at the word level, entropy is ordinary (about 10 bits). He summarizes this as the anomaly being inside the word.
4. Rare characters, ligatures and alternate readings exist and are encoded in IVTFF.
5. Currier A and B look like the ends of a continuum when pages are plotted individually.

## Method
Building and comparing transliterations; entropy and frequency tables under several alphabets; page-level scatter plots.

## Data and transcription
All of them; that is the subject.

## Controls run
Comparison across transliteration alphabets (a real control for hole 8). Natural-language comparisons for entropy (Latin, Italian, German and others). No shuffle nulls; no error bars.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | unclear | Descriptive work |
| 2 | No own-shuffle baseline | yes | Entropy tables compare with languages, not with glyph-shuffled Voynich |
| 3 | Single run, no variance | yes | Point values |
| 4 | Mismatched controls | unclear | Comparison texts vary in size and period |
| 5 | Train/test leakage | no | Nothing fitted |
| 6 | Saturating / ill-posed metric | no | Standard entropies; small-sample bias of higher orders is acknowledged |
| 7 | Narrow operationalization | no | Claims are descriptive |
| 8 | Transcription dependence | no | This work is what exposes it |
| 9 | Overclaiming | no | Consistently cautious |
| 10 | Multiple comparisons | unclear | Not applicable to most of it |

## Later work
- Lindemann & Bowern (2020) and Bowern & Lindemann (2021) redid the entropy comparison on 311 language samples (`bowern-lindemann-character-entropy.md`).
- The round-10 foundation in this repo confirms point 3 with nulls (H2 2.59 against 2.66 for the within-page word shuffle, 30 seeds) and shows point 2 matters: joining the uncertain spaces moved the old neighbor-diversity figure from 0.970 to 1.000.

## Retestable?
Yes, and it is the cheapest robustness check available. Three independent transliterations are now in `ledger/sources/` (ZL from voynich.nu, plus Takahashi EVA and v101 from the Gaskell-Bowern data). The retest loaders in `ledger/retests/common/retest_common.py` already read two of them into the `lib10` token format. Any round's headline number can be rerun on all three.

## Retest priority
**High as a habit, not as a single test.** Rounds 1 to 9 used one transliteration and treated all spaces as certain until round 10. The three retests here ran on ZL, Takahashi and v101 and on the space-merged view; the direction of every Voynich result held on all four.

## Source check
Keynote and transliteration files downloaded today. voynich.nu refused connections for part of the session, so the entropy page was taken from the Internet Archive; points 3 and 5 are stated from memory of those pages.
