# Bax: partial readings from plant and star names

**Year:** 2014
**Status:** contested; untestable as published

## Citation
S. Bax, "A proposed partial decoding of the Voynich script", self-published, January 2014. Original: stephenbax.net (site no longer maintained). Archived PDF saved at `ledger/sources/bax_2014/paper.pdf` (62 pages). No DOI; not peer reviewed.

## Exact claim
By matching the first word of some herbal pages to the name of the plant drawn, and one label to a star group, about ten words can be read and about fourteen signs given provisional sound values. Examples: a word by the Pleiades read as "Taurus"; f2r read as *kntairon*, centaury; f3v as *kaur*, hellebore; f15v/f16r as *oror*/*arar*, juniper; f31r as cotton; a coriander reading. Conclusion: the script is phonetic, the language is natural and probably Near Eastern or Caucasian, and the manuscript is not a hoax.

## Method
The Champollion approach: find proper names, read them, extend sound values. Plant identifications come from the drawings; candidate names from Arabic, Hebrew, Greek, Latin, Persian and other herbal traditions.

## Data and transcription
EVA readings of selected first words and labels, chosen by the author. A dozen items from 38,000 tokens.

## Controls run
None. No estimate of how often a search over many languages, loose phonetic matching and uncertain plant identifications yields this many hits by chance.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | The procedure was not tried on a herbal in a known script with the text masked |
| 2 | No own-shuffle baseline | yes | No test with page-shuffled first words: would the wrong word on each page match some plant name just as well? |
| 3 | Single run, no variance | yes | One analyst |
| 4 | Mismatched controls | unclear | No controls |
| 5 | Train/test leakage | yes | Sound values were derived from the same words they are then said to explain |
| 6 | Saturating / ill-posed metric | yes | "Resembles a plant name in some language" has no fixed threshold |
| 7 | Narrow operationalization | yes | Ten words carry a conclusion about the whole text |
| 8 | Transcription dependence | yes | EVA carving decides what counts as one letter |
| 9 | Overclaiming | unclear | Bax called it provisional and partial, but concluded "not a hoax" |
| 10 | Multiple comparisons | yes | About 130 plant pages, half a dozen languages, variant names, flexible vowels: a very large search space, with the hits reported |

## Later work
- The sound values were never extended to running text; applying them gives unpronounceable strings with the wrong letter balance.
- Bowern & Lindemann (2021) note that first words of herbal pages are unusual as a class (many are unique, most begin with a gallows), which is a line-position and paragraph-position effect, not obviously naming.
- Stafford (2022) documents the gallows-initial habit of paragraphs.
- Bax died in 2017 and the project stopped.

## Retestable?
The readings, no. The chance rate, yes: (a) with repo data, test whether page-initial words are more page-specific than words at other paragraph starts (the labels claim) against a within-page shuffle; (b) with a public multilingual plant-name list, run Bax's matching rules on first words permuted across pages, 30 or more seeds, and count hits. If permuted pages give ten hits too, the method has no power.

## Retest priority
**Low.** The chance-rate test is worth doing only if someone wants to revive name-matching.

## Source check
Archived PDF downloaded today and skimmed; the list of readings is from it and from memory.
