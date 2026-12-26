# Currier's languages A and B, and the two hands

**Year:** 1976
**Status:** supported (as two statistical populations); the word "languages" is contested

## Citation
P. H. Currier, "Papers on the Voynich Manuscript", in M. E. D'Imperio (ed.), *New Research on the Voynich Manuscript: Proceedings of a Seminar*, Washington DC, 30 November 1976. Text online: https://voynich.nu/extra/curr_main.html (local copy `ledger/sources/currier_1976/curr_main.html`). No DOI.

## Exact claim
1. The herbal pages fall into two groups with different symbol and word statistics, "Language A" and "Language B". Examples he gave: the ending written EVA `-dy` is very common in B and rare in A; `chol` and `chor` are common in A; the `-edy` group is almost absent from A.
2. The two groups are written by two different hands, and there may be several more hands in the rest of the book (he guessed five to eight).
3. "The line is a functional entity": the choice of symbols depends on where a word stands in the line (see `line-position-effects.md`).
4. In B, the last symbol of a word influences the first symbol of the next.

## Method
Frequency counts by hand and computer on his own transcription, page by page. Hands judged by eye.

## Data and transcription
Currier's own alphabet and transcription, covering the herbal section and parts of others, not the full manuscript.

## Controls run
None. No natural-language comparison, no shuffle, no blind second rater for the hands. He said himself he was not fully certain of the hands outside the herbal section.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | Never shown that the counts separate two known languages, or fail to separate two scribes of one language |
| 2 | No own-shuffle baseline | yes | Page-to-page variation under one process was never estimated |
| 3 | Single run, no variance | yes | Raw counts, no error bars |
| 4 | Mismatched controls | unclear | No controls |
| 5 | Train/test leakage | yes | The same features defined the groups and then demonstrated the difference |
| 6 | Saturating / ill-posed metric | no | Simple frequencies |
| 7 | Narrow operationalization | yes | "Language" claimed from a few dozen frequency contrasts; dialect, topic, scribe habit and drift over time all predict the same counts |
| 8 | Transcription dependence | yes | One partial transcription; depends on his glyph carving |
| 9 | Overclaiming | no | Currier hedged heavily and called the labels provisional |
| 10 | Multiple comparisons | yes | Contrasts were picked after looking |

## Later work
- **Confirmed as a statistical split:** Reddy & Knight (2011) recovered A/B with an unsupervised 2-state HMM (`reddy-knight-2011.md`). Every later clustering study finds it. The repo's `cu` field carries the labels.
- **Hands:** Davis (2020) confirmed hands 1 and 2 and added three (`davis-five-scribes.md`).
- **Contested reading:** Zandbergen's page-level plots show a continuum with intermediate pages rather than two clean clusters. Timm & Schinner read it as gradual drift of one generating process (`timm-schinner-self-citation.md`). Zattera (2022) argues there are more than two "languages", differing in word-internal structure (`zattera-slot-grammar.md`).
- Claim 4 was tested properly by Smith & Ponzi, "Glyph combinations across word breaks in the Voynich manuscript", *Cryptologia* 43(6), 2019, 466-485, https://doi.org/10.1080/01611194.2019.1596998.

## Retestable?
Yes, fully, with repo data. `cu`, `hd` and `se` are in `data10/corpora10.json`. The fix for hole 5 is cheap: choose discriminating features on a random half of the pages, classify the other half, and compare with a null where A/B labels are permuted across pages. The open question worth money is whether A and B are two clusters or one drift: fit page order against a one-dimensional gradient and test bimodality against a page-shuffled null.

## Retest priority
**Medium.** The split itself is not in doubt. What is undecided, and matters for every later round, is two-populations versus drift. Round 2 ("A and B share the same behavioral class system with mostly different words") touched this without a null.

## Source check
Local copy of the paper downloaded today; details above checked against it and against Davis's 2022 keynote (`ledger/sources/ceur_voynich2022/keynote2.txt`).
