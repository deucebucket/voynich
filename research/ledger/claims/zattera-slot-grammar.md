# Zattera: the 12-slot word structure

**Year:** 2022
**Status:** supported (best current description of word shape); the "multiple languages" extension is contested

## Citation
M. Zattera, "A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple 'Languages' in the Voynich Manuscript", *Proc. International Conference on the Voynich Manuscript 2022*, CEUR-WS Vol-3313, paper 10. https://ceur-ws.org/Vol-3313/paper10.pdf (local copy in `ledger/sources/ceur_voynich2022/`). Code and transliterations: https://github.com/mzattera/v4j

## Exact claim
1. Each word type is made of 12 ordered slots, each empty or holding one of a few specific glyphs. "86.6% of Voynich tokens exhibit this structure and only 1.5% of tokens are words not following this pattern and appearing at least twice."
2. Glyphs that fill slots are the real characters, which defines a new "Slot" alphabet.
3. A grammar derived automatically from the slots has the highest F1 of any published word grammar.
4. A decision tree using four short character sequences assigns pages to their section, so sections differ in word-internal structure, "evidence for the existence of different 'languages' ... of which Currier's A and B are only major divisions".
5. "No natural language exhibits such a slot structure", so a simple substitution cipher of a natural language is excluded.

## Method
Concordance transliteration from the interlinear file; slot assignment by inspection plus optimization; context-free grammar pruned to maximize F1, where precision is the share of generated strings that are attested words; decision-tree classification of pages.

## Data and transcription
A majority-vote "concordance" built from several transcribers in the Landini-Stolfi interlinear file (31,317 tokens kept), plus a 38,469-token version.

## Controls run
Other published grammars scored on the same data (Stolfi's and others). A random five-group assignment of pages as a baseline for the decision tree. No natural-language text was put through the slot-fitting procedure, although claim 5 depends on it.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | The slot finder was not run on Latin, Italian or an agglutinating language to show it fails there |
| 2 | No own-shuffle baseline | yes | Slot fit on glyph-shuffled words is not reported |
| 3 | Single run, no variance | yes | One fit |
| 4 | Mismatched controls | unclear | Controls are other grammars, not other texts |
| 5 | Train/test leakage | yes | Grammar optimized and scored on the same word list; precision counts attested types, so it rewards fitting the sample |
| 6 | Saturating / ill-posed metric | unclear | F1 with precision defined on a finite sample penalizes any grammar that generalizes |
| 7 | Narrow operationalization | yes | Claim 5 is asserted, not tested |
| 8 | Transcription dependence | no | The paper is about this, and merges several transcribers |
| 9 | Overclaiming | unclear | "Languages" for section-level differences in four character sequences |
| 10 | Multiple comparisons | yes | Slot inventory and grammar pruning were searched |

## Later work
- Greshko (2025) designed the Naibbe tables to respect the slot rules.
- Stolfi's earlier grammar is the baseline it beats (`stolfi-word-grammar.md`).

## Overlap with this project
Round 7 ("21 affixes rebuild 80% of tokens", "boundness index 0.788") and round 8 (the combination grid and three re-carvings) rebuilt a coarser version of this result. Round 7 did run the control this paper lacks (the same peel on Latin and Italian), on one seed.

## Retestable?
Yes, with repo data. The slot table is in the paper. Encode it, then report the share of tokens that fit for `voynich_running`, for `glyph_within_word` shuffles (30 seeds), and for the language controls after mapping their letters to Voynich glyphs by frequency rank. Claim 4 can be checked with page-level cross-validation and a section-label permutation null using the `se` field.

## Retest priority
**Medium.** Claim 5 is the kind of inference this project also made ("fits no substitution of Latin or Italian"), and the direct test is cheap.

## Source check
Paper downloaded today; quotations checked against the local text.
