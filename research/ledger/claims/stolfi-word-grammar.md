# Stolfi's word grammar: crust, mantle, core

**Year:** 2000
**Status:** supported (the ordering constraint is real); the specific three-layer reading is one of several that fit

## Citation
J. Stolfi, "A Grammar for Voynichese Words", web page, 7 June 2000. Original URL (now 404): https://www.ic.unicamp.br/~stolfi/voynich/00-06-07-word-grammar/ . Archived copy saved at `ledger/sources/stolfi_pages/word-grammar.html`. No DOI.

## Exact claim
Almost every word fits one paradigm. Letters fall into three nested classes: **core** (the gallows `t p k f` and their platform forms), **mantle** (the benches `ch sh ee`) and **crust** (`d l r s n x i m g`). A word is crust, then mantle, then core, then mantle, then crust, each part optional, with `a o y` as fillers and `q` only at the front. The page states that "normal words account for over 88% of all label tokens, and over 96.5% of all the tokens" of the text.

## Method
Hand-built formal grammar, refined against word frequency lists until the exceptions were few. Coverage is the share of tokens the grammar accepts.

## Data and transcription
The Landini-Stolfi interlinear file, majority-vote reading, EVA.

## Controls run
None quantitative. The page discusses "coverage versus simplicity" in words but reports no measure of how much the grammar accepts that is *not* Voynichese, and runs no other language or random text through it.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | No demonstration that the grammar rejects text that lacks the structure |
| 2 | No own-shuffle baseline | yes | Coverage on glyph-shuffled words was not reported, so 96.5% has no reference point |
| 3 | Single run, no variance | yes | One corpus, one figure |
| 4 | Mismatched controls | unclear | No controls |
| 5 | Train/test leakage | yes | Rules were tuned on the same words used to report coverage |
| 6 | Saturating / ill-posed metric | yes | Recall alone. Zattera (2022) computed that the grammar generates over 1.4 x 10^20 strings, so its precision and F1 are effectively 0 |
| 7 | Narrow operationalization | no | The claim is about word structure and is tested on word structure |
| 8 | Transcription dependence | yes | Depends on EVA carving and on the transcription's spaces; Stolfi lists 716 "abnormal" tokens that look like two words joined |
| 9 | Overclaiming | no | Stolfi labels several rules as arbitrary |
| 10 | Multiple comparisons | yes | Many rule variants tried, one kept |

## Later work
- Zattera (2022) built a 12-slot grammar with far higher precision and scored Stolfi's against it (`zattera-slot-grammar.md`).
- Reddy & Knight (2011) and Bowern & Lindemann (2021) repeat the prefix-stem-suffix description.
- Any generator or cipher proposal now has to reproduce this structure: Timm & Schinner do it by construction, the Naibbe cipher by table design.

## Retestable?
Yes, with repo data only. Implement the grammar as a regular expression over `lib10.tokenize` units. Report recall on real words and the false-accept rate on (a) `glyph_within_word` shuffles, 30 seeds, and (b) words of the language controls mapped onto the Voynich alphabet by frequency rank. That turns "96.5%" into a lift over a null.

## Retest priority
**Medium.** Rounds 7 and 8 rediscovered this structure (boundness index 0.788, `qo` 99.4% initial, 21 affixes rebuilding 80% of tokens) without citing it and without the glyph-shuffle null for the positional claims.

## Source check
Archived page read today; the 88% and 96.5% figures are quoted from it. The 1.4 x 10^20 figure is from Zattera's Table 2 (`ledger/sources/ceur_voynich2022/paper10.txt`).
