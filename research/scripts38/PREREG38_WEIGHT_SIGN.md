> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 38 preregistration: is the bench gallows `ckh` acting like an apothecary weight sign?

Written 2026-11-21, before any round-38 measurement of `ckh` neighbourhoods, label links or section contrasts beyond the descriptive rates already posted in issue #183. Feasibility counts looked at before writing (no ckh relations): pharmaceutical paragraph text is 2,339 tokens on 16 pages, 224 lines (mean 10.4 words per line), all Currier A and all hand 1; there are 250 pharmaceutical label tokens (235 types). Deviations go in a dated "Deviations" section of the report, never silently.

## The project owner's words (verbatim, issue #183)

> [project hypothesis, see Research Questions in the ledger]

Context he gave with it: the libra sign ℔ flipped vertically looks like EVA `ckh`, and `ckh` per 1,000 paragraph words is 45.7 in the pharmaceutical section against 26.2 herbal, 28.4 biological and 17-19 in the other sections.

## Question

Does `ckh` behave in the text the way a weight sign behaves in a recipe text: concentrated in the recipe section once Currier language and scribe are held fixed (T1), sitting next to number-like tokens and ingredient-like words (T2), and near the labels of the pharmaceutical pages (T3)? A pass shows recipe-sign-like distribution only. It would not show that `ckh` means "pound" or any other weight, and no meaning is assigned to any glyph or word either way.

## Data

- Voynich: `lib10.load_corpus("voynich_running", version="10b")` (paragraph text). Labels: `voynich_all` 10b, `lt == "label"`.
- A **ckh-word** is a word whose units contain `ckh`. The **ckh rate** of a set of tokens is (number of `ckh` units) / (tokens) x 1000, the quantity in issue #183.
- **Other bench gallows:** `cth`, `cph`, `cfh` (10b units). An **other-bench word** contains one of them and no `ckh`; words with both are dropped from T2/T3 comparisons.
- Lines: transcription line `ln`. Adjacency: same line, no `brk` flag between the two tokens (lib10 rule).

## T1: enrichment with confounds held fixed

- **Cells:** (a) Currier A pages only (all sections that have Currier A paragraph text: herbal, pharmaceutical, stars, text_only); (b) hand 1 pages only (herbal A, pharmaceutical, text_only A); (c) the narrowest contrast, pharmaceutical vs herbal A hand 1.
- **Statistic:** D = ckh rate (pharmaceutical pages, pooled) − ckh rate (the other pages of the cell, pooled).
- **Null:** page-level permutation: the "pharmaceutical" label is moved to a random set of 16 pages of the cell (the same number of pages), 10,000 permutations, seed 38. One-sided p = (1 + #{null D ≥ obs D}) / 10,001; z and ratio of rates reported.
- **Pass:** p < 0.01 in all three cells.
- **Secondary (reported, not in the gate):** (i) ckh share of all gallows-family units (k, t, p, f, ckh, cth, cph, cfh) in pharmaceutical vs other pages of cell (b), same permutation, to see whether the excess is ckh-specific or a general gallows excess; (ii) the same T1 with paragraph-first lines removed (the gallows-initial paragraph effect); (iii) the ckh rate in pharmaceutical labels vs pharmaceutical paragraph text; (iv) the same T1 for `cth` and for the **frequency-matched non-gallows unit** (the unit outside the gallows family, outside ch/sh, whose overall rate per 1,000 words in voynich_running is closest to that of ckh), as comparators.

## T2: recipe slot (pharmaceutical pages)

- **Number-like tokens (fixed now):** a word is number-like if any of: (N1) it has at most 2 units; (N2) it contains a run of two or more `i` units; (N3) it matches `^(d|s|o|y|qo|ch|sh)?a?i{1,3}n$` (the round-27 H6 "daiin etc." family, written as a closed pattern; round 34 defined no number word list, so nothing is taken from it).
- **Ingredient-like words (fixed now):** the word types that occur as a label on a pharmaceutical page (voynich_all 10b), excluding types of at most 2 units (so the two classes do not overlap through N1).
- **Features** for a target word (ckh-word, or other-bench word): F_num = it has at least one immediate same-line neighbour (previous or next) that is number-like; F_ing = at least one immediate same-line neighbour that is ingredient-like. The statistic is the share of target tokens with the feature. Directional splits (previous only, next only) are reported, not gated. Both directions are gated because in real recipes the weight sign usually follows the ingredient and precedes the number ("resinae P. ✕ III").
- **Comparison (i) vs shuffle:** within-line word-order shuffle of the pharmaceutical lines, 1,000 permutations (seed 38); one-sided p.
- **Comparison (ii) vs other bench gallows:** D = F(ckh-words) − F(other-bench words); null = random relabelling of ckh vs other-bench among the target tokens (counts kept), 1,000 permutations; one-sided p.
- **Pass:** for at least one feature, both (i) and (ii) have p < 0.01 after Holm across the 2 features.
- **Contrast (reported):** the same features for ckh-words in herbal A hand 1 paragraph text (if the same adjacency holds in herbal text, it is not a recipe-section behaviour).

## T3: label link (pharmaceutical pages)

- **Statistic:** among paragraph-text occurrences of ingredient-like words (as defined in T2) on pharmaceutical pages, the share that have a ckh-word within ±2 positions on the same line (the occurrence itself excluded).
- **Null:** within-line word-order shuffle, 1,000 permutations; one-sided p.
- **Pass:** p < 0.01.
- **Reported, not gated:** the same with own-page labels only (label types of the same page); with a ±1 window; the same statistic for `cth`-words (specificity); page level: Spearman correlation between a page's number of labels and its paragraph ckh rate (page-label permutation, 10,000).

## Positive control: a real Latin recipe text with weight words turned into one marker

- **Text:** Celsus, *De medicina* books 1-8, Latin (Marx 1915 text as transcribed on LacusCurtius, public domain), fetched by `scripts38/380_fetch_celsus.py` into `data38/raw/` and tokenized by `381_build_celsus.py`. Book 5 and book 6 are the pharmacological books (compound medicines with weights, "singulorum P. ✕ XII"); books 1-4, 7 and 8 are diet, disease and surgery. None of the gaskell_bowern, Pliny or Leechbook sources named in the task are present locally (`ledger/sources` has none of them), and the Latin Library has no Pliny books 20+; Celsus 5-6 is the closest antidotarium-like Latin text reachable.
- **Pages** = chapters (book.chapter); **lines** = consecutive 10-token pseudo-lines within each chapter (Voynich pharmaceutical mean is 10.4 words per line). **Recipe section** = books 5 and 6 (fixed by book, not by content).
- **Marker:** every maximal run of weight tokens is replaced by one marker token `℔`. Weight tokens: the abbreviations `p.` (pondo) and the denarius sign (𐆖, U+10196), and words beginning `pondo`, `libra`/`libr`, `uncia`/`unci`, `semunci`, `sextan`, `drachm`, `denari` (only when followed by a Roman numeral or the denarius sign, so that money words elsewhere stay), `scripul`/`scrupul`, `obol`, and the distributive "ana" words `singulorum`, `singularum`, `ana`.
- **Number-like (control analogue of N1-N3):** Roman numerals (`^m*(cm|cd|d?c{0,4})(xc|xl|l?x{0,4})(ix|iv|v?i{0,4})$`, non-empty), the fraction tokens `s`, `=`, `—`, and the number words unus..duodecim (all case forms) and words beginning dimidi. Volume measures (sextarius, hemina, cyathus) are not weight tokens and stay ordinary words.
- **Ingredient-like (control analogue of labels, fixed list written now before tokenizing):** resinae, cerae, olei, aceti, mellis, piperis, nitri, aluminis, aeruginis, croci, myrrhae, murrae, turis, galbani, opopanacis, ammoniaci, hammoniaci, castorei, opii, papaveris, iridis, nardi, cinnamomi, casiae, costi, styracis, bituminis, sulpuris, sulphuris, cerussae, misy, chalcitidis, squamae, spumae, argenti, sandaracae, picis, terebenthinae, sebi, adipis, medullae, gummi, lacrimae, salis, vini, aquae, rosae, seminis, radicis, corticis, foliorum, sucis, suci, mali, galla, gallae.
- **Negative control:** the most frequent-matched non-recipe word: among `est non ad cum si ut quod vel aut sed etiam enim`, the one whose total count in the whole Celsus corpus is closest to the marker's, run through the identical T1-T3 pipeline in place of the marker.
- **Comparator for T2(ii)** in the control: the negative-control word plays the role of the "other bench gallows".
- **Requirements before any Voynich verdict:** the marker must pass T1 (recipe-section enrichment, page permutation p < 0.01), T2 (both comparisons on at least one feature) and T3. The negative word must fail T1. If the negative word passes T2(i) or T3, those comparisons are labeled "not specific" (word order alone produces them) and the Voynich verdict for that test then rests on T2(ii) and on the cth comparator. If the marker fails a test, that test is labeled uninformative and is not applied to Voynich.

## Standard controls (project rules)

- **T1 calibration:** Bede (latin_bede), Italian prose, the substitution-encrypted Bede (`substitution_encrypt`, seed 1) and the Timm-style fake (`sf23.nulls.timm_tokens` on voynich_running 10b, seed 38). The language controls are laid on the Voynich running skeleton; their pseudo pages are mapped back to the Voynich page they copy (reproducing `shuffled_skeleton` with the round-10 seeds), so they carry that page's section, Currier and hand. Each control's marker is its unit bigram (language) or unit (Timm) whose per-1,000-word rate is closest to the Voynich ckh rate. Expectation: no T1 pass on the languages (no reason for an arbitrary letter pair to follow the Voynich section map); a Timm pass would mean that local self-copying alone can produce section enrichment and the T1 null is too liberal for Voynich.
- **Within-page shuffled Voynich:** T1 is unchanged by construction (page counts are kept); T2 and T3 are run on one within-page shuffle (seed 20261117) and must not pass.
- **Timm** also goes through T2 and T3 with the Voynich definitions (number-like, labels) and its matched marker.
- Bede, Italian and encrypted Bede are not run through T2/T3: the number-like and label classes are defined on Voynich glyphs and labels and have no analogue there. This is stated as a limit.

## Secondary: dram / ounce / '8' (expected negative)

Issue #183 notes that EVA `d` (the '8'-like glyph that has been compared with the dram sign ʒ and the ounce sign ℥) is at its lowest in the pharmaceutical section. The T1 test is run for the `d` rate (one-sided, enrichment in pharmaceutical) in the same three cells, and T2 F_num / F_ing for d-words with the shuffle comparison. Expectation stated now: T1 fails. Reported, not part of the ckh verdict.

## Shape note (no test)

The report includes a short sourced note on the medieval (pre-1450) manuscript form of the libra abbreviation and how its shape compares with `ckh`, stated as observation only.

## Verdict rule

- **Supported (recipe-sign-like distribution):** T1 passes and at least one of T2, T3 passes, with the controls behaving as required.
- **Not supported:** T1 fails, or T1 passes but T2 and T3 both fail.
- **Section effect only:** T1 passes, T2 and T3 fail: `ckh` is more frequent on pharmaceutical pages but shows no recipe-slot behaviour.
- In every case: no weight, number or meaning is assigned to `ckh`.

## Files

`scripts38/common38.py` (corpora, tests), `380_fetch_celsus.py`, `381_build_celsus.py`, `382_controls.py` (positive/negative control), `383_voynich.py` (T1-T3 + standard controls + d secondary), `384_verdict.py`; results in `results38/`; report `scripts38/REPORT38_WEIGHT_SIGN.md`.
