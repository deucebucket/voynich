# Round 85 preregistration: is the label o-register a spelling of the page's own words or a selection of a word class? (refs #332)

Written 2026-11-21 and merged before any round-85 statistic is computed on the Voynich text. Source: review 2 proposal 9 (issue #332; `review/REVIEW_69_79.md` section 5; `review/parts69/PART_C_pictures_shapes_layout_61d_69_71_78.md` sections 5 and 8; check script `review/checks69/C/chk78_lexical.py`). Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Words are glyph strings; "initial" and "stem" name positions in a glyph string, not morphemes. Results are numbers against controls.

## Question

Round 78 (`scripts78/REPORT78_LAYOUT_REGISTER.md`) certified (C9) that label words are o-initial-richer than the same page's paragraph words (+0.258, 33 pages, 29 up). The review says that a within-page contrast cannot separate two readings:

- **(a) spelling.** Labels are the page's own words written with a different initial: where a paragraph writes `qo`-X, `ch`-X, `sh`-X, `y`-X (or X), a label writes `o`-X. A layout-conditioned spelling rule.
- **(b) selection.** Labels are drawn from a word class (o-initial types) that also occurs in paragraphs at its normal spelling. The stems labels use are stems that are o-initial in paragraphs too.

Known before this file (disclosure): the review's pooled exploratory numbers (`chk78_lexical.py`, rerun on corpus 10b while writing this file to confirm the environment): 58.5% of label tokens are word types that occur somewhere in paragraph text; the label o-initial rate is 0.535 on all label tokens and 0.531 on the types shared with paragraphs, against 0.204 for paragraph tokens; of 641 label o-tokens, 268 have a type absent from paragraphs, 20 have a `qo`-form in paragraphs while the o-form is absent, and 294 have both forms in paragraphs. Round 78's page set (33 pages with >= 3 label and >= 10 paragraph tokens) and its pooled layout rates. No within-page stem statistic, frequency profile, variant-pair rate or simulation of round 85 has been computed.

## Data

- Corpus 10b, `voynich_all`, units and layouts from `scripts78/lib78.py::load_units` (PARA = ZL loci P0/P1; LABEL = L*). Tokens are unit tuples (EVA glyph units).
- **Eligible pages**: >= 3 LABEL tokens and >= 10 PARA tokens (round 78's rule).
- **Book reference for page g**: PARA tokens on all pages except g (leave-page-out), R(-g).
- **Bifolium**: `lib78.bifolium_map` (ZL $Q, $B).

## Decomposition

- A word w with >= 2 units has **initial** I = w[0] and **stem** X = w[1:]. One-unit words have no stem and are left out of every stem statistic (counted and reported).
- The **stem family** of X in a token set is every token whose stem is X (initial = its first unit) plus every token equal to X itself (initial "bare"). So `okedy`, `qokedy`, `chkedy` and `kedy` are one family.
- **Partners** of a word (I, X): any other member of its family, i.e. (J, X) with J != I, or bare X.
- **o-share of a stem** in a reference set: tokens of the family with initial `o` / all tokens of the family. Defined only when the family has >= 5 tokens.

## Statistics (each computed on a label set: the real labels or a simulated set)

All are pooled over eligible pages (token-weighted).

- **S1 exact type on page**: share of label tokens whose exact type occurs in the page's PARA tokens.
- **S2 exact type in book**: share whose type occurs in R(-g).
- **S3 frequency profile**: mean log10(1 + count of the type in R(-g)); and the share of label tokens whose type has count <= 1 in R(-g) (reported, not tested separately).
- **S4 respelled-pair rate on page (the #332 statistic)**: among label o-tokens with a stem, the share whose exact form is absent from the page's PARA tokens while a partner (J != o, or bare X) is present there. Also reported in reverse (label tokens with initial `qo`, `ch`, `sh`, `y` whose o-partner is on the page and the exact form is not).
- **S5 same form given stem on page**: among label o-tokens whose stem family is present in the page's PARA tokens, the share whose exact o-form is present.
- **B (stem selection, book-wide)**: mean over label tokens (with a stem whose family has >= 5 tokens in R(-g)) of the o-share of that stem in R(-g). Coverage (share of label tokens with such a stem) is reported.
- **W (within-stem excess)**: mean over the same tokens of ([label initial is o] - o-share of its stem in R(-g)).
- **S7 shared-stem within-page excess**: on each page, label o-rate minus paragraph o-rate, both restricted to stems present in both the page's LABEL and PARA tokens; pages with >= 2 such label tokens; weighted as round 78 (w = nL nP / (nL + nP)).
- **S8 nearby initial predicts form**: among label tokens whose stem family is present on the page, P(exact form present | label o-initial) minus P(exact form present | label not o-initial).
- **D (o-excess)**: label o-rate minus the null's mean o-rate (step 0 of the classifier).

Under (a), stems are chosen in proportion to their overall paragraph frequency, so B stays at the null while W carries the excess; S4 rises (the partner the label was respelled from is often on the page); S5 is low. Under (b), stems are chosen in proportion to their o-form frequency, so B rises above the null; S5 is high; S4 does not rise.

## Null (page level) and simulations

Every simulated label set has one pseudo-label per real label token, on the same page, **length-matched**: drawn from the page's PARA tokens of the same unit length (fallback length +-1, then any length). Drawn tokens are removed from that page's PARA set for the page statistics of that draw (a fresh token from the page's distribution, not a copy of an existing one), without replacement within a draw where possible.

- **Null / negative (N)**: pseudo-labels drawn at random as above. 1,000 draws for the Voynich tests (seeds 85000-85999). For each statistic: null mean, sd, z, ratio obs/mean, one- or two-sided empirical p (+1 correction).
- **Bifolium null (secondary)**: the same draw from the PARA tokens of all pages of the label page's bifolium. 1,000 draws (86000-86999).
- **Simulated spelling (a)**: per page g, e_g = max(0, (oL_g - oP_g) / (1 - oP_g)) where oL_g, oP_g are the real label and paragraph o-initial rates on g. Each pseudo-label is drawn as in N; if it is not o-initial it is rewritten with probability e_g by replacing its first unit with `o` (stem kept). 200 seeds (87000-87199).
- **Simulated spelling, prefix variant (a2)**: as (a), but a drawn word whose first unit is not one of `qo`, `ch`, `sh`, `y` gets `o` prepended instead of substituted. 200 seeds (87200-87399).
- **Simulated selection (b)**: with probability e_g the pseudo-label is drawn from the page's o-initial PARA tokens (length-matched, same fallback; if the page has none, from the book's o-initial PARA tokens), otherwise as in N. 200 seeds (87400-87599).
- Both simulations reproduce each page's real label o-rate in expectation, so they differ only in mechanism.

## Classifier (fixed before any Voynich number)

1. **Step 0 (excess).** D vs the null (one-sided, p < 0.05). If not significant: **NONE**.
2. **Primary discriminant** lambda_B = (B_obs - mean B over (a)) / (mean B over (b) - mean B over (a)).
   - **SPELLING** if lambda_B < 0.25 and B is not above the null (one-sided p >= 0.05);
   - **SELECTION** if lambda_B > 0.75 and B is above the null (p < 0.05);
   - **MIXED** otherwise, with lambda_B reported as the estimated selection share.
3. **Secondary discriminant** lambda_S5, same formula on S5 (page level). If its class (same cut-offs) differs from the primary, the verdict is reported as "primary class, page-level split".

For control runs, the (a) and (b) reference means are rebuilt on the control text itself (30 seeds each), and the null has 200 draws.

## Primary tests on Voynich (Holm over 7, alpha 0.05)

| # | Statistic | Side | Null |
|---|---|---|---|
| H1 | D (label o-excess) | up | page draws |
| H2 | B (stem selection) | up | page draws |
| H3 | S5 (same form given stem) | two-sided | page draws |
| H4 | S4 (respelled pairs, #332) | up | page draws |
| H5 | S7 (shared-stem within-page excess) | up | exact sign-flip over pages (20,000 random flips if > 16 pages) |
| H6 | S3 mean log frequency | two-sided | page draws |
| H7 | S8 | two-sided | page draws |

Every statistic is also reported with the (a), (a2) and (b) means, so each can be read as "where between spelling and selection". The bifolium-null versions are secondary (Holm within the secondary family).

## Controls (gates)

- **Positive, classifier on the real page structure.** Each seed of (a), (a2) and (b) is treated as an observed label set and classified with the rule above (null 200 draws, references 30 seeds each, built independently of that seed). Gate: (a) -> SPELLING >= 80% of 30 seeds, (a2) -> SPELLING >= 80%, (b) -> SELECTION >= 80%.
- **Negative, random page labels**: 30 N draws classified: NONE >= 90%; and H2, H4, H3 significant (p < 0.05) in <= 10% of draws.
- **#332 plant**: shuffled Voynich (tokens shuffled within page across all loci, seeds 85500-85529), then 50% of `qo`-initial tokens at LABEL loci become `o` (first unit replaced). Gate (as the issue states): S4 above its null (p < 0.05) in >= 80% of 30 seeds; report S4 levels against the issue's expected 0.03 -> 0.25 and the class assigned.
- **Positive plants on a language text**: Bede on the skeleton (`784_controls.fill_text`, letters as units with `qo` kept), then at LABEL loci (a) first unit -> `o` with probability 0.35 per non-o word, or (b) with probability 0.35 the word is replaced by an o-initial word drawn from the same page's PARA words (length-matched). 30 seeds each. Gate: correct class >= 80%.
- **Negatives on the skeleton (ground rule)**: Bede, Dante, substitution-encrypted Bede, Timm generator (`scripts23/sf23/nulls.py::timm_tokens`), within-page shuffled Voynich; 30 seeds each. Gate: NONE >= 90%, and H2, H3, H4 significant in <= 10%.
- **Issue #332 negatives**: (i) labels shuffled across pages: each eligible page's real label set is moved to another eligible page (random derangement, 30 seeds); gate: H4 (S4 up) significant in <= 10%. (ii) Paragraph-vs-paragraph split: on each page, whole PARA lines are taken as pseudo-labels until at least the page's label token count is reached (30 seeds); gate: NONE >= 90%.

If the (a)/(b) classifier gate fails, round 85 reports "not separable at this power" and no spelling/selection verdict.

## Report

`scripts85/REPORT85_LABEL_SPELLING.md`: verdict first, controls, tables (type occurrence by label initial: on page / elsewhere in book / partner only / neither; stem-matched initial distribution of labels vs paragraphs for shared stems, on page and book-wide), limits. Registry: K03, K30, `glossary-label-list`, and the convergence C9 line; SCOREBOARD regenerated with `hypotheses/scoreboard.py`.

## Files

`scripts85/lib85.py` (decomposition, statistics, simulations, classifier), `scripts85/851_tests.py` (Voynich tests -> `results85/tests.json`), `scripts85/852_controls.py` (controls -> `results85/controls.json`), `scripts85/853_verdict.py` (-> `results85/verdict.json`). CPU only, <= 2 threads.
