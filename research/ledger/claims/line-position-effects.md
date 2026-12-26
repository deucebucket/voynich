# Line-position and paragraph-position effects

**Year:** 1976 (Currier), 2012 (Vogt), 2019 (Smith & Ponzi), 2022 (Feaster; Stafford), ongoing on voynich.ninja
**Status:** supported; the strongest constraint on any theory, and the one most often left out of tests

## Citation
- P. Currier, 1976 (see `currier-languages-hands.md`): "the line is a functional entity".
- E. Vogt, "The Line as a Functional Unit in the Voynich Manuscript: Some Statistical Observations", self-published, 2012 (voynichthoughts.wordpress.com). No DOI.
- E. M. Smith and M. Ponzi, "Glyph combinations across word breaks in the Voynich manuscript", *Cryptologia* 43(6), 2019, 466-485. https://doi.org/10.1080/01611194.2019.1596998
- P. Feaster, "Rightward and Downward Grapheme Distributions in the Voynich Manuscript", CEUR-WS Vol-3313, paper 12, 2022. https://ceur-ws.org/Vol-3313/paper12.pdf
- T. Stafford, "Seven Habits of Highly Eccentric Paragraphs", CEUR-WS Vol-3313, paper 13, 2022. https://ceur-ws.org/Vol-3313/paper13.pdf
- R. Zandbergen, paragraph and line pages, https://www.voynich.nu/a3_para.html (archived copy in `ledger/sources/voynich_nu_pages/`).
- Voynich Ninja forum, https://www.voynich.ninja/ (threads by Feaster, Smith, Ponzi, Zandbergen and others; where the "LAAFU" shorthand is used).

## Exact claim
The glyphs and word shapes that occur depend on physical position:
1. First word of a line: different initial glyphs and longer words than mid-line. Last word of a line: `m` and `g` are almost confined to it.
2. First line of a paragraph: `p`, `f` and their bench forms are concentrated there. Paragraphs nearly always begin with a gallows.
3. (Feaster) The effects are gradients, not edge effects: many glyphs become steadily more or less common from left to right across the line and from top to bottom of the paragraph. A word's makeup is "significantly constrained by that word's position rightward and downward".
4. (Smith & Ponzi) The last glyph of a word and the first glyph of the next are not independent.
Zandbergen calls the first-line preference of `p`/`f` "a prohibitive feature for a large number of proposed solutions".

## Method
Counts of glyphs and words by position index in the line and line index in the paragraph; heat maps of relative position.

## Data and transcription
Feaster: the ZL transliteration, paragraph text only. Stafford: by scribe. Currier: his own partial transcription.

## Controls run
Mostly none beyond the counts. Feaster argues by effect size. Smith & Ponzi compared observed word-break pairs with the product of marginals. Published work does not show the same counts on a natural-language text laid out in the same line lengths, and does not use a within-line shuffle with seeds.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | No known text with planted position effects (verse with rhyme, a table, justified text with abbreviation at line ends) run through the same counts |
| 2 | No own-shuffle baseline | yes | The natural null (shuffle words within the line, or across lines of the page) is rarely reported with a spread |
| 3 | Single run, no variance | yes | Counts without intervals |
| 4 | Mismatched controls | unclear | Few controls of any kind |
| 5 | Train/test leakage | no | Nothing fitted |
| 6 | Saturating / ill-posed metric | no | Simple proportions |
| 7 | Narrow operationalization | no | Descriptive |
| 8 | Transcription dependence | yes | Line breaks are certain, but line-initial and line-final glyph readings and paragraph boundaries are transcriber decisions; one transliteration per study |
| 9 | Overclaiming | no | Presented as constraints, not solutions |
| 10 | Multiple comparisons | yes | Dozens of glyphs times positions; the striking ones are shown. Feaster says he "prioritized cases" |

## Later work
- Reddy & Knight (2011) confirmed the line-edge glyph preferences.
- Gaskell & Bowern (2022) found character-position bias in lines is the single most important feature separating gibberish from meaningful text, and that Voynich resembles gibberish on it.
- Greshko (2025) lists failure to reproduce word placement in lines and paragraphs among the Naibbe cipher's shortcomings.
- The round 1-9 audit of this project found line-initial Voynich words are longer (`docs/ideas/2026-11-18-paragraph-role-consensus.md` mentions it).

## Retested here (as a side result)
`ledger/retests/wordlen-autocorrelation/` includes a null that permutes words only among tokens at the same line position on the same page. It keeps the entire positional profile of word length. Voynich's lag-1 word-length autocorrelation is +0.120; this null gives +0.048 (z = +14.6). So the positional profile explains part of the autocorrelation (about +0.005 beyond page composition) and most of it is real word-to-word dependence.

## Retestable?
Yes, fully, with repo data: `li`, `lf`, `pi`, `par` and line indices are in `data10/`. Controls are ready: the four language corpora on the Voynich line skeleton are negative controls (no real line structure), and Dante in its natural verse lines is a positive control (rhyme makes line-final words special). Nulls: `within_line` and the same-position shuffle in `ledger/retests/common/retest_common.py`.

## Retest priority
**High.** Not done here as a full retest (the budget was three). It is the best-attested structural fact, it has never had a proper null, the controls already exist in `data10/`, and rounds 3, 4 and 5 (reading order, frames, boustrophedon) all depend on what a line is.

## Source check
Feaster and Stafford papers downloaded today, abstracts and method read. Smith & Ponzi DOI checked on Crossref. Vogt from memory.
