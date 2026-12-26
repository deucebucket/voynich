# Sterneck, Polish & Bowern: topic modeling

**Year:** 2021
**Status:** supported as clustering; topic and scribe are not separated

## Citation
R. Sterneck, A. Polish and C. Bowern, "Topic Modeling in the Voynich Manuscript", arXiv:2107.02858, 2021. https://arxiv.org/abs/2107.02858 (local: `ledger/sources/sterneck_2021_arxiv/paper.pdf`). Code: https://github.com/rachelsterneck/voynich-topic-modeling

## Exact claim
Unsupervised topic models (LDA, LSA, NMF on tf-idf or bag-of-words page vectors) sort pages into clusters that "match closely to a conjunction of scribe and subject-matter". The authors take this as some support for the text carrying subject-related content, and say scribal hand and subject "appear to jointly determine" the clusters.

## Method
Pages (and 40-word chunks) as documents; three topic-model algorithms; comparison of clusters with Davis's scribes, Currier language and illustration type.

## Data and transcription
EVA-based transliteration of the Yale Voynich working group, whole text.

## Controls run
Comparison of clusters with external labels. No shuffled-text control, no generated-text control, no natural-language manuscript with several scribes.

## Hole checklist
| # | Hole | Present? | Why |
|---|---|---|---|
| 1 | No positive control | yes | Not shown that the pipeline separates topic from scribe in a text where both are known |
| 2 | No own-shuffle baseline | yes | No test with words shuffled across pages inside a scribe-by-section cell |
| 3 | Single run, no variance | unclear | Topic models are seed-dependent; stability is discussed, not quantified with intervals |
| 4 | Mismatched controls | unclear | No control texts |
| 5 | Train/test leakage | no | Unsupervised |
| 6 | Saturating / ill-posed metric | unclear | Number of topics is a free choice |
| 7 | Narrow operationalization | yes | Page-vocabulary clusters are read as "topics"; a drifting generator gives page-vocabulary clusters too |
| 8 | Transcription dependence | yes | One transliteration |
| 9 | Overclaiming | no | The joint dependence on scribe is stated openly |
| 10 | Multiple comparisons | yes | Three algorithms, two vectorizations, several topic counts |

## Later work
- Farrugia et al. (2022) predicted scribe from character n-grams (`davis-five-scribes.md`).
- The retest in `ledger/retests/keyword-section-information/` shows page-vocabulary structure at language-like strength in a meaningless generated text, which is the control this paper lacks. It also shows the structure survives inside Currier A alone and B alone.

## Retestable?
Yes, with repo data. Cluster pages on word counts; score agreement with `se` (section) holding `hd` (scribe) fixed and the reverse; null by permuting the label within the other label's groups. Run the Timm & Schinner text through the same pipeline as the meaningless control.

## Retest priority
**Medium.** It is the natural follow-up to the M&Z retest: is there any page structure that section explains and scribe does not?

## Source check
Preprint downloaded today; abstract and introduction read.
