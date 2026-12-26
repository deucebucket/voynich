# Cheshire: "proto-Romance"

**Year:** 2019
**Status:** refuted

## Citation
G. Cheshire, "The Language and Writing System of MS408 (Voynich) Explained", *Romance Studies* 37(1), 2019, 30-67. https://doi.org/10.1080/02639904.2019.1599566

## Exact claim
The manuscript is written in an extinct "proto-Romance" language, in a proto-Italic alphabet with ligatures and abbreviation signs, by Dominican nuns for Maria of Castile, Queen of Aragon. The paper gives a full sign-to-letter table and translated passages.

## Method
Assign Latin-letter values to glyphs, read off strings, then look for words in any Romance language (Portuguese, Catalan, Galician, French, Italian, Romanian, Latin) that resemble the result. Unmatched material is explained as abbreviation or lost vocabulary.

## Data and transcription
Selected words and short phrases next to illustrations. No running text, no stated transliteration.

## Controls run
None. No statistics of any kind.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | The method was not shown to recover a known Romance text from a masked script |
| 2 | No own-shuffle baseline | yes | No check that shuffled or random glyph strings fail to "translate" under the same freedom |
| 3 | Single run, no variance | yes | One analyst |
| 4 | Mismatched controls | unclear | No controls |
| 5 | Train/test leakage | yes | Letter values were fitted on the words then offered as proof |
| 6 | Saturating / ill-posed metric | yes | A match in any of seven languages across several centuries, with free abbreviation, nearly always exists |
| 7 | Narrow operationalization | yes | A handful of labels stand for the whole text |
| 8 | Transcription dependence | yes | Own glyph segmentation, undocumented |
| 9 | Overclaiming | yes | "Explained" in the title; a language unknown to historical linguistics is asserted |
| 10 | Multiple comparisons | yes | Seven-plus target languages and selected passages |

## Later work
- Lisa Fagin Davis (Medieval Academy of America) rejected it publicly within a day: "proto-Romance" is not a language recognized by Romance linguistics, and the method is circular.
- The University of Bristol withdrew its press release within days of publishing it (15 May 2019) and stated the work was the author's own.
- Coverage of the rebuttals: Ars Technica, Gizmodo, and Language Log ("Yet again the Voynich manuscript", https://languagelog.ldc.upenn.edu/nll/?p=65930). Greg Kondrak noted the letter mapping agrees with no earlier proposal.
- The mapping, applied to running text, does not produce Romance words. No researcher has adopted it.

## Retestable?
Yes, and cheaply, with repo data. Apply the published sign table to `voynich_running`, then score the output with a Latin or Italian character model trained on `data10/full_texts10.json` (after `fold_latin_uv`). Run the same on a glyph-shuffled copy, 30 seeds. Round 1's solver already bounds this from above: the best possible substitution into Latin or Italian scores far below real text, so a fixed mapping cannot do better.

## Retest priority
**Low.** Already refuted by experts, and round 1's substitution test (once rerun on the corrected Latin model, as the foundation report requires) covers every mapping of this kind at once.

## Source check
DOI checked on Crossref today. Rebuttal details from a web search today (Language Log, Gizmodo, Klausis Krypto Kolumne); the article text itself was not retrieved.
