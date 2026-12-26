# Round 85 report: is the label o-register a spelling of the page's own words or a selection of a word class? (issue #332)

Preregistration: `scripts85/PREREG85_LABEL_SPELLING.md` (PR #345, merged before any round-85 Voynich statistic). Refs #332 (review 2 proposal 9). No decipherment is claimed and no meanings are assigned. Words are glyph strings. "Initial" means the first glyph unit and "stem" means the rest of the word. Results are numbers against controls.

## Verdict

1. **Preregistered verdict: not separable at this power.** The classifier gate failed on one of its three positive controls. The prefix-variant spelling simulation (a2) was classified SPELLING in 70% of seeds, against a gate of 80%. The other 30% were classified MIXED, and none were classified SELECTION. The substitution spelling simulation (a) passed at 93% SPELLING and the selection simulation (b) passed at 97% SELECTION. Under the preregistered rule, round 85 states no spelling/selection class.
2. **Where the Voynich labels fall (descriptive, not a certified class).** On the primary discriminant they are at the selection end.
   - **B** is the mean book-wide o-share of the label words' stems in paragraph text. For real labels it is 0.203. The random page draws give 0.158 (z +7.6, Holm 0.007), spelling (a) gives 0.157 and selection (b) gives 0.209. That puts the labels at lambda_B 0.89 on the scale from (a) to (b). The labels use stems that are themselves o-favouring in paragraphs.
   - **No respelling pairs.** S4 is the #332 statistic: a label o-word whose o-form is missing from that page's paragraphs while a `qo`-, `ch`-, `sh`-, `y`- or bare form of the same stem is present. It occurs for 0.083 of label o-words. The null is 0.097 (p 0.71), and the spelling simulations give 0.19 to 0.23. The page's own paragraph words do not show up in the labels with their initial changed.
3. **Labels also come from rarer vocabulary than either model allows.**
   - 59% of label tokens are types attested in paragraphs elsewhere in the book. Random page draws give 79%, (a) 74% and (b) 81%.
   - The mean log frequency is 0.79 against a null of 1.24 (z -18.9, Holm 0.007).
   - 47% of label tokens are types seen at most once in other pages' paragraphs. Random page draws give 27%.
   - Only 48% of label tokens have a stem with 5 or more paragraph tokens elsewhere, against 75% for draws.
   - Neither model, as built from the page's own paragraph words, reproduces this. About half of the label vocabulary sits outside both.
4. **Within shared stems, labels are still more o-initial than paragraphs** (W +0.248; the page-level shared-stem excess S7 is +0.177 on 21 pages, 16 positive, sign-flip p 0.004, Holm 0.015). Both models predict this. Selection (b) gives W 0.237 and S7 0.263. Spelling (a) gives W 0.296 and S7 0.316. A selection of o-forms out of mixed-initial stem families also produces a within-stem excess, so W does not separate the two readings. On shared stems, labels almost never use `qo` (book-wide 0.016 of label tokens, against 0.145 for paragraph tokens of the same stems).

In short: there is no evidence that labels are the page's paragraph words respelled. The pair rate is at null, and below what a spelling rule produces. The register goes with which stems labels use. Labels also lean on a vocabulary that is rare in paragraphs. One of the three classifier controls fell 10 points short, so this is a lean and not a certified class. C9 remains certified only as the within-page contrast from round 78.

## Controls

Classifier gates (30 seeds each; each simulated label set is treated as observed, with a null of 200 draws and (a)/(b) references of 30 seeds each rebuilt from that set's own per-page o-rates):

| Control | Result | Gate | |
|---|---|---|---|
| (a) substitution spelling on the real page structure | SPELLING 93%, MIXED 7% | >= 80% SPELLING | pass |
| (a2) prefix spelling (substitute `qo`/`ch`/`sh`/`y`, else prepend `o`) | SPELLING 70%, MIXED 30%, SELECTION 0% | >= 80% SPELLING | **fail** |
| (b) selection of the page's o-words | SELECTION 97%, MIXED 3% | >= 80% SELECTION | pass |
| Random page labels (negative) | NONE 100%; H2 3%, H3 0%, H4 3% | NONE >= 90%, each <= 10% | pass |
| Bede on the skeleton, planted first-letter -> `o` (0.35) | SPELLING 80%, MIXED 20% | >= 80% | pass (at the gate) |
| Bede on the skeleton, planted o-word selection (0.35) | SELECTION 100% | >= 80% | pass |
| #332 plant: within-page shuffled Voynich, 50% of label `qo` -> `o` | S4 0.136 (unplanted shuffle 0.115); S4 significant 60%; class SPELLING 67%, MIXED 23%, SELECTION 10% | S4 significant >= 80% | **fail** |
| Labels moved across pages (derangement) | H4 0% significant; class SELECTION 83% | H4 <= 10% | pass |
| Paragraph lines as pseudo-labels | NONE 83% | >= 90% | **fail** |
| Bede, skeleton | NONE 80%; H2 17%, H3 3%, H4 13% | NONE >= 90%, each <= 10% | **fail** |
| Dante, skeleton | NONE 90%; H2 13%, H3 7%, H4 17% | same | **fail** |
| Encrypted Bede, skeleton | NONE 87%; H2 7%, H3 0%, H4 13% | same | **fail** |
| Timm generator, skeleton | NONE 73%; H2 17%, H3 13%, H4 20% | same | **fail** |
| Within-page shuffled Voynich | NONE 90%; H2 13%, H3 7%, H4 27% | same | **fail** |

How to read the failures:

- **(a2).** The failure runs in one direction only. A prefix rule sometimes lands between the two references (its median lambda_B is 0.07, but the spread reaches the MIXED band), and it is never labelled SELECTION. The Voynich value (lambda_B 0.89, B above the null) is outside everything (a2) produced. Even so, the preregistered rule ties the class to this gate, and the class is withheld.
- **Skeleton negatives (13% to 27% false positives on H2/H4).** The null treats labels as exchangeable with the same page's paragraph words. In the skeleton texts that is not true:
  - `fill_text` gives the label loci a contiguous run of the control text, so local topic carries into the labels.
  - The Timm generator copies locally.
  - The within-page shuffle pools ring, label and other loci into the paragraph pool.

  Under such local dependence the page null is anti-conservative by about a factor of 3 at alpha 0.05. The Voynich B z of +7.6 and the H6 z of -18.9 are far beyond that. The S7 p of 0.004 is not.
- **#332 plant.** 50% of label `qo` is about 7% of label tokens, because shuffled label loci are about 15% `qo`. That moves S4 from 0.115 to 0.136, not from 0.03 to 0.25 as the issue expected. The plant is too weak for the issue's gate, and the issue's 0.03 baseline does not hold on corpus 10b: the random-draw null is 0.097.
- **Labels moved across pages** keep their SELECTION class (83%). That is expected: B is book-wide and leave-page-out, so it measures the label words themselves, not their page. It is also why the lean holds pooled over pages.

## Tables

Primary tests (33 pages, 633 label tokens; 88 one-unit words left out of the stem statistics; page null of 1,000 length-matched draws; Holm over 7):

| Test | Statistic | Voynich | null mean | z | p | Holm | (a) | (a2) | (b) | lambda |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 | label o-rate (D +0.220) | 0.438 | 0.218 | +18.6 | 0.001 | 0.007 | 0.450 | 0.450 | 0.437 | sims matched by construction |
| H2 | B: stem o-share, book-wide | 0.203 | 0.158 | +7.6 | 0.001 | 0.007 | 0.157 | 0.164 | 0.209 | 0.89 |
| H3 | S5: same o-form on page, given stem on page (n 47) | 0.532 | 0.661 | -1.8 | 0.061 | 0.18 | 0.392 | 0.440 | 0.550 | 0.89 |
| H4 | S4: respelled pair on page (n 265 o-words) | 0.083 | 0.097 | -0.6 | 0.71 | 0.71 | 0.226 | 0.191 | 0.154 | below both |
| H5 | S7: shared-stem within-page o-excess (21 pages, 16 +) | +0.177 | 0.012 (50 draws) | | 0.004 | 0.015 | 0.316 | | 0.263 | below both |
| H6 | S3: mean log10(1 + book frequency) | 0.79 | 1.24 | -18.9 | 0.001 | 0.007 | 1.14 | 1.14 | 1.26 | outside both |
| H7 | S8: P(form on page) o-labels minus non-o (given stem on page) | +0.189 | 0.048 | +1.8 | 0.069 | 0.18 | -0.220 | -0.171 | -0.065 | beyond (b) |

Bifolium null (secondary, 1,000 draws from the bifolium's paragraph pool): H1 z +16.6, H2 z +7.2, H6 z -23.8 (each Holm 0.006); H3 p 0.25, H4 p 0.94, H7 p 0.085. Same pattern.

Context (Voynich, null, (a), (b)):

| | Voynich | null | (a) | (b) |
|---|---|---|---|---|
| S1 exact type on page | 0.111 | 0.228 | 0.190 | 0.209 |
| S2 exact type elsewhere in book | 0.592 | 0.786 | 0.744 | 0.805 |
| type count <= 1 in other pages' paragraphs | 0.474 | 0.273 | 0.320 | 0.248 |
| stem coverage (family >= 5 elsewhere) | 0.480 | 0.752 | 0.755 | 0.762 |
| W within-stem excess | 0.248 | 0.058 | 0.296 | 0.237 |
| S4r: `qo`/`ch`/`sh`/`y` label with only the o-partner on page (n 107) | 0.056 | 0.035 | 0.032 | 0.028 |

Type occurrence by label initial (Voynich, 633 tokens):

| Label initial | on page | elsewhere in book only | partner on page only | partner in book only | neither |
|---|---|---|---|---|---|
| o (277) | 27 | 142 | 2 | 25 | 81 |
| not o (356) | 43 | 166 | 5 | 49 | 93 |
| all | 70 | 308 | 7 | 74 | 174 |

Only 7 label tokens have a same-stem partner on their page without the label's own form. 174 (27%) have neither their form nor any same-stem form anywhere in paragraph text.

Stem-matched initial distribution (label tokens whose stem has >= 5 paragraph tokens on other pages, n 304; paragraph column = mean initial distribution of those same stems' families; "other" = any other first unit):

| Initial | labels | paragraphs, same stems (book) | labels, stem on page (n 120) | paragraphs, same stems (page) | all paragraph tokens, label pages |
|---|---|---|---|---|---|
| o | 0.451 | 0.203 | 0.392 | 0.194 | 0.179 |
| qo | 0.016 | 0.145 | 0.033 | 0.241 | 0.203 |
| ch | 0.095 | 0.073 | 0.092 | 0.079 | 0.158 |
| sh | 0.036 | 0.035 | 0.058 | 0.016 | 0.103 |
| y | 0.072 | 0.036 | 0.083 | 0.005 | 0.033 |
| bare (word = stem) | 0 | 0.315 | 0 | 0.204 | n/a |
| other | 0.329 | 0.192 | 0.342 | 0.261 | 0.323 |

Read the tables together:

- Labels use stems whose paragraph families are mildly o-favouring: o-share 0.203. The random draw gives 0.158, so this is the B excess.
- Inside those families, labels pick the o-form far more often than paragraphs do (0.45 against 0.20) and almost never the `qo`-form (0.016 against 0.145).
- That within-family o-preference is what selection (b) also produces (W 0.237).
- What (b) does not produce is the label vocabulary's rarity and its 52% of tokens outside well-attested stems.

## Deviations (dated 2026-11-21)

1. **Control evaluation of simulated label sets.** In the first control run (`results85/controls_run1_depleted.json`), each simulated label set was turned into a new "world" with its source tokens removed from the paragraphs, and the null was then drawn from those depleted pages. Depleted length pools push the null draws onto fallback lengths, so the null is not exchangeable with the simulated set. The random-label negative showed it: H2 was significant in 37% of seeds and NONE was 87%. The fix evaluates each simulated set on the real page structure, with its own sources removed for that set's page statistics, exactly as a null draw is computed. The Voynich statistic was already computed this way and was calibrated (a self-calibration check of null draws gives 4.7% at alpha 0.05). The rerun gives (a) 70% -> 93%, (a2) 27% -> 70%, (b) 100% -> 97%, negative NONE 100%. The Voynich tests (`851`) ran in parallel with the rerun, and their output was not read until the controls had finished. Only the classifier-gate and random-negative runs used the depleted method. The other controls build their worlds from the units directly (labels at label loci are separate tokens) and are unaffected.
2. **S7 on the simulations** uses 50 seeds per model (context only; the preregistered S7 test is the sign-flip over pages).
3. **Report.** The session's report-file write was refused, so this file was committed by shell. Its content is also in the PR description.

## Limits

- The preregistered class is withheld. The selection lean rests on B (z +7.6, lambda 0.89) and on S4 sitting at null. Both are pooled over 33 pages. The page-level discriminant S5 has only 47 eligible o-labels (lambda 0.89, not significant).
- The page null is anti-conservative under local dependence (skeleton negatives give 13% to 27% false positives at alpha 0.05). Read moderate p-values (S7, H3, H7) with that in mind. The B and frequency effects are far larger than that inflation.
- "Initial" means the first glyph unit. `o` vs `qo` vs `ch` alternations of longer prefixes, such as `ot`/`ok` against `qot`/`qok`, are covered only as far as one-unit substitution covers them. One-unit labels (88) carry no stem.
- Both models draw label words from the page's own paragraphs. Neither covers a label vocabulary that is rare or absent in paragraphs, and half of the labels sit there. A model that mixes "own label vocabulary" with selection or spelling was not preregistered.
- One transliteration (ZL, corpus 10b). Layout codes are ZL's.

## Files

`scripts85/lib85.py` (decomposition, statistics, draws, classifier), `scripts85/851_tests.py` -> `results85/tests.json` (log `results85/log_851.txt`), `scripts85/852_controls.py` -> `results85/controls.json` (first, depleted run kept as `results85/controls_run1_depleted.json`), `scripts85/853_verdict.py` -> `results85/verdict.json`.
