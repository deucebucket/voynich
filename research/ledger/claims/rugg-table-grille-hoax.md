# Rugg's table-and-grille hoax

**Year:** 2004 (extended 2016)
**Status:** contested; shown to be possible, not shown to match

## Citation
- G. Rugg, "An elegant hoax? A possible solution to the Voynich manuscript", *Cryptologia* 28(1), 2004, 31-46. https://doi.org/10.1080/0161-110491892755
- G. Rugg and G. Taylor, "Hoaxing statistical features of the Voynich Manuscript", *Cryptologia* 41, 247-268 (published online 2016). https://doi.org/10.1080/01611194.2016.1206753

## Exact claim
A meaningless text with the manuscript's word structure can be produced quickly with sixteenth-century tools: a large table whose cells hold prefixes, middles and suffixes, and a card with three holes (a Cardan grille) slid across it. So a hoax is feasible, and the regularities of the text need not come from language. The 2016 paper adds that Zipf-like word frequencies and other "linguistic" statistics also come out of the method.

## Method
Build a table by hand from Voynich-like syllables, generate text with grilles, compare the look and a few summary statistics with the manuscript.

## Data and transcription
Small hand-made tables seeded from EVA word parts. Comparison with the manuscript is mostly qualitative in 2004.

## Controls run
The generated text is the demonstration. No natural-language control went through the same comparison, and no shuffle.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | No test shown that a hoax text passes and a language fails, or the reverse |
| 2 | No own-shuffle baseline | yes | Not used |
| 3 | Single run, no variance | yes | A few generated samples |
| 4 | Mismatched controls | yes | Generated samples are far shorter than the manuscript |
| 5 | Train/test leakage | yes | The table is filled with syllables taken from the manuscript, so word-shape agreement is built in |
| 6 | Saturating / ill-posed metric | yes | Zipf's law, which almost any token source satisfies |
| 7 | Narrow operationalization | yes | "Can be faked" is shown for word shape; the conclusion is drawn for the whole text |
| 8 | Transcription dependence | yes | EVA parts |
| 9 | Overclaiming | yes | Feasibility is presented as "a possible solution"; the date (grilles are 1550) conflicts with the 1404-1438 vellum |
| 10 | Multiple comparisons | unclear | Table design choices are not enumerated |

## Later work
- Montemurro & Zanette (2013) argued that the section-level word clustering rules out simple random generation (`montemurro-zanette-keywords.md`). The retest in this ledger shows that argument does not hold for copy-based generators, though it was never run on a grille text.
- Timm (2014) argued the table must already contain the full structure, so the method moves the question rather than answering it.
- Zandbergen and others point out that a fixed table cannot give the line-position effects, the A/B drift or the local similarity of neighbouring words.
- Radiocarbon dating (2009) put the vellum 150 years before the Cardan grille.

## Retestable?
Yes, at moderate cost. The method is simple to code: a table of prefix/middle/suffix cells and a set of grilles. Generate 35k tokens on the Voynich skeleton with `lib10.apply_skeleton` and run `lib10.metric_suite` plus the three retests in `ledger/retests/`. Predictions that would sink it: no word-length autocorrelation, no local one-edit excess, and section information only at the period of the table.

## Retest priority
**Medium.** It is the cheapest named hoax mechanism that nobody has run through a full null battery, and the project's README names the generated-text family "the least-dead direction".

## Source check
Both DOIs checked on Crossref today. Content from memory of the papers; neither is open access and neither was downloaded.
