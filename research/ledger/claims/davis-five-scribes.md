# Lisa Fagin Davis: five scribes

**Year:** 2020
**Status:** supported by one expert method; independent confirmation is confounded

## Citation
L. F. Davis, "How Many Glyphs and How Many Scribes? Digital Paleography and the Voynich Manuscript", *Manuscript Studies* 5(1), 2020, 164-180. https://doi.org/10.1353/mns.2020.0011
Follow-up: L. F. Davis, "Voynich Paleography", keynote, *Proc. International Conference on the Voynich Manuscript 2022*, CEUR-WS Vol-3313, https://ceur-ws.org/Vol-3313/keynote2.pdf (local: `ledger/sources/ceur_voynich2022/keynote2.pdf`).

## Exact claim
Five scribes wrote the manuscript. Scribes 1 and 2 are Currier's hands 1 and 2. Scribe 1 writes Language A; the others write B. Scribes sometimes share a quire but each bifolium is by one scribe, so the bifolium is the unit of work.

## Method
Latin paleography applied to an unread script. Glyph images were annotated in the Archetype tool and compared side by side. The first discriminating glyph was `k` (225 examples), then others. Hands were assigned page by page.

## Data and transcription
Beinecke page images, not a transliteration.

## Controls run
None in the statistical sense. No blind second rater, no inter-rater agreement figure, no test on a manuscript with a known number of scribes using the same protocol. Davis states in the keynote that "neither paleography nor handwriting analysis are sciences".

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | The protocol was not validated on an unread script with known scribes |
| 2 | No own-shuffle baseline | unclear | Not a text statistic; the analogue (within-scribe variation over time) was not quantified |
| 3 | Single run, no variance | yes | One rater |
| 4 | Mismatched controls | unclear | No controls |
| 5 | Train/test leakage | unclear | The analyst knew Currier's A/B assignment, which correlates with her result |
| 6 | Saturating / ill-posed metric | no | Categorical judgment |
| 7 | Narrow operationalization | no | Claim and method match |
| 8 | Transcription dependence | no | Works from images |
| 9 | Overclaiming | no | Presented as a paleographic judgment |
| 10 | Multiple comparisons | unclear | Glyph features were chosen as the work went on |

## Later work
- Farrugia, Layfield & van der Plas (2022, CEUR-WS Vol-3313 paper 5) trained four classifiers on character n-grams to predict Davis's label for scribes 1-3 with 10-fold cross-validation. Trigram accuracy was 73-90%. Scribe 1 separated cleanly; scribes 2 and 3 were often confused with each other. **This does not confirm hands.** The features are text, and scribe 1 is Language A, so the classifier can be reading the A/B dialect. Separating 2 from 3 (both B) is the informative part, and that is where it struggled.
- Sterneck, Polish & Bowern (2021, arXiv:2107.02858) found topic-model clusters match "a conjunction of scribe and subject" (`sterneck-topic-modeling.md`).
- Scribe labels are now standard metadata (the repo's `hd` field).

## Retestable?
The paleography, no (needs images and expertise). The text consequence, yes, with repo data: do scribes 2, 3 and 5 differ in text statistics once Currier language and section are held fixed? Use `hd`, `cu`, `se` in `data10/`, with a null that permutes scribe labels among bifolia inside the same language and section.

## Retest priority
**Medium.** It decides whether "scribe" is a third variable every round must control for, or a relabeling of A/B plus section.

## Source check
DOI checked on Crossref today. Method details from the downloaded 2022 keynote; the 2020 article itself was not downloaded (paywalled).
