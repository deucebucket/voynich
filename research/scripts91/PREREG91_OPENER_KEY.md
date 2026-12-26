> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 91 preregistration: is the paragraph opener a key for the paragraph that follows?

Written 2026-11-21 and merged before any round-91 Voynich statistic is computed. Refs #99 (gallows as operator), #74 (round 14 test 5, first word as key) and the round-29 opener-marker work. Deviations go in a dated "Deviations" section of the report, never silently.

No decipherment is claimed and no meanings are assigned. Results are numbers against controls. A key-like signal, if one is found, would mean only that the opener and its body depend on each other in a way that a keyed control also shows.

## The question (the project owner, verbatim)

> [project hypothesis, see Research Questions in the ledger]

> [project hypothesis, see Research Questions in the ledger]

and, added before this file was merged:

> [project hypothesis, see Research Questions in the ledger]

- **H-key (the project owner):** the paragraph opener is a key or indicator that sets how the following paragraph is encoded: which substitution alphabet, which glyphs are nulls to remove (or glyphs to add), or which reading order.
- **H-heading:** the opener is a heading, name or marker. The body is written the same way whatever the opener is.

## Known before this file (disclosure)

- A quick descriptive count on corpus 10b (`voynich_running`), done for the project owner's first question and not part of any round: the 713 paragraph-first words are 49% book-hapax and 62% never seen mid-line (mid-line words are about 10-12% hapax). They start with gallows (p 208, pch 123, t 114, k 77, tch 55, f 19). Stripping the first glyph gives an attested non-initial word 61% of the time (mid-line words 82%).
- While writing this file: 741 paragraphs in `voynich_running` 10b (by `par`), 740 start with a `pi` token, 664 have at least 21 tokens. Opener first units: p 208, pch 125, t 116, k 78, tch 56, o 31, qo 24, f 20. The language texts in `corpora10b` have 34,873 tokens, fewer than the 35,070 of the skeleton, so the controls take their words from `full_texts10` (below).
- Round 14 test 5 (`scripts14/REPORT14_RARE_WORDS.md`, registry `paragraph-initial-key-indicator`): none of 10 statistics linked the first word to its body (largest z +1.6), and 86.7% of body tokens are types that recur in other paragraphs (unkeyed language 79-91%, keyed 16-50%). That test was round-1 era data and did not test null deletion, insertion or reading order. Round 29: openers are not section markers and not titles. Round 62: two-loop gallows open 48% of paragraphs. Round 88: ordinary line starts are a small selected set.
- No round-91 code has been run on any corpus before this file.

## Data

- **Voynich:** `lib10.load_corpus("voynich_running", version="10b")`. A paragraph is the run of tokens sharing `par`. Analysed paragraphs: the first token has `pi` True and the paragraph has at least 21 tokens (664). **Opener** = the first token. **Body** = the other tokens, with their line (`ln`) structure.
- **Common skeleton:** every control is laid on the same Voynich skeleton with `scripts37/sim37.lay` (all metadata kept, only `w` and `u` replaced). So every corpus has the same 664 analysed paragraphs, the same body sizes, the same pages, bifolia, sections, hands and Currier labels. Strata and nulls are therefore identical for Voynich and controls.
- **Language text:** `lib10.load_full_text("latin_bede")` and `lib10.load_full_text("italian_dante")`, words in natural order, letters as units, the first 35,070 words laid on the skeleton (the text continues across the Voynich paragraph breaks; the opener of a control paragraph is whatever word falls there unless a control below replaces it).

## Opener and body features

- **O-class:** the opener's first unit. Classes are the first units that open at least 15 analysed paragraphs in that corpus, at most 8 (largest first); the rest form `other`. For the keyed controls this is the indicator letter.
- **O-rem:** the set of units of the opener after the first unit (stripped remainder).
- **G (body glyph profile):** body unit counts over the corpus's 30 most frequent body units plus one `other` bin; as proportions, Hellinger (square root) for distances.
- **E (body edge profile):** distribution of body words' first unit (top 12 + other) and last unit (top 12 + other), concatenated, Hellinger.

## Strata and nulls

- **S (stratum):** section x Currier x hand x (paragraph is the first paragraph on its page). Labels from the skeleton.
- **Bifolium:** `common42.zl_headers()` quire + bifolium (as round 77).
- **Opener-permutation nulls** (bodies fixed, openers moved as whole words with their O-class and O-rem): **N1 (primary)** permute openers among analysed paragraphs within S; **N2** within bifolium; **N3** within page. 1999 permutations each, seeded. Reported: observed, null mean, sd, z, ratio observed/mean, p = (1 + #{null >= observed}) / 2000 (one-sided, or two-sided on |z| where stated).
- **Token null** (for ISO and T3b, which do not use the opener): body tokens permuted among the analysed paragraphs of the same page, pages with at least 2 analysed paragraphs only; 200 seeds (>= 30 rule).

## Tests

Prediction 1, opener -> body dependence:
- **T1a** PERMANOVA pseudo-F of G (Euclidean on Hellinger vectors) grouped by O-class. One-sided, N1.
- **T1b** the same for E.
- **T1c** over pairs of analysed paragraphs in the same stratum: Pearson correlation between opener similarity (cosine of the openers' unit-count vectors) and body similarity (1 - Euclidean distance of G Hellinger vectors / sqrt 2). One-sided, N1.

Prediction 2, key consistency:
- **T2a** within-stratum pairs: mean G distance of pairs with different O-class minus pairs with the same O-class. One-sided, N1.
- **T2b** all pairs: mean G distance of pairs whose openers differ minus pairs that share the exact opener word or the exact stripped remainder (remainder at least 2 units). One-sided, N1 (N1 keeps each stratum's multiset of openers, so the number of within-stratum shared pairs is fixed).

Prediction 3, systematic transformation:
- **T3a** class level. For each O-class (not `other`) with at least 15 paragraphs, the pooled body unit distribution P_c. For every pair of classes: JSD(P_c, P_d) minus JSD after rank alignment (both distributions sorted descending, compared position by position; this is the best glyph permutation by rank, which includes every shift). T3a = mean over class pairs. A keyed text gains a lot (raw distributions differ by a permutation); an unkeyed text gains only sampling noise. One-sided, N1.
- **T3b** paragraph level. For each analysed paragraph on a page with at least 2 analysed paragraphs: JSD(G_i, pooled body distribution of the other analysed paragraphs in S) minus the same after rank alignment; mean over paragraphs. One-sided, token null. This detects a per-paragraph alphabet whether or not the opener shows it.
- **ISO** body vocabulary isolation: share of body tokens (paragraphs on pages with at least 2 analysed paragraphs) whose word type occurs in the body of at least one other analysed paragraph. Lower = more isolated. One-sided (observed below the null), token null.

Prediction 4, heading alternative:
- **T4** number of analysed paragraphs whose opener, or whose stripped remainder (at least 2 units), occurs as a word in its own body. Two-sided, N1. Positive = the opener echoes its paragraph (a title-like heading); negative = the opener avoids its own paragraph.
- Descriptive (no test): share of openers that occur anywhere in the bodies, against mid-body words.

Prediction 5, key-driven deletion or insertion (the project owner's addition):
- **T5a** for paragraph i and each unit g in O-rem that is one of the 30 profile units: log((rate of g in body i + 1e-4) / (mean rate of g over the other analysed paragraphs in S + 1e-4)); mean over g, then over paragraphs (paragraphs with no such g are skipped). Two-sided, N1. Positive = opener glyphs enriched in the body (inserted nulls to remove); negative = depleted (glyphs to add, or deleted).
- **T5b** for paragraph i and each such g: JSD(G_i, P_-i,S) minus JSD after deleting g from both and renormalising (P_-i,S = pooled other analysed paragraphs in S). Mean over g, then paragraphs. One-sided (positive = deleting the opener's glyphs makes the paragraph more like its neighbours), N1. Whether deletion also makes a paragraph "more language-like" is not scored: no paragraph-level language-likeness measure was validated at 20-100 words, so this part of the request is not run (stated here, not a later deviation).

Prediction 6, key-driven reading order (the project owner's addition; candidate orders from round 49, `scripts49/PREREG49_READ_ORDER.md`, sized to a paragraph):
- Per paragraph body, 15 candidate orders: O0 written; O1 lines in reverse order; O2 words right-to-left in each line; O3 whole body reversed; O4 boustrophedon (odd body lines reversed); O5 every-2; O6 every-3; O7 every-2 inverse; O8 every-3 inverse; O9-O14 columnar transposition of width 3 with each of the 6 column keys (round 49 `columnar_perm` convention).
- Score: log-likelihood per adjacent pair under a word bigram model with absolute discounting (d = 0.75) interpolated with an add-0.5 unigram, trained on the bodies of all other analysed paragraphs (leave-one-paragraph-out). Round 1 trains on the written order; rounds 2 and 3 retrain with every other paragraph in its currently chosen order. b_i = the best order after round 3.
- **T6** plug-in mutual information I(O-class; b). One-sided, N1. Descriptive: share of paragraphs whose best order is O0.

Holm over the 12 Voynich tests (T1a, T1b, T1c, T2a, T2b, T3a, T3b, ISO, T4, T5a, T5b, T6), alpha 0.05, primary nulls (N1 for opener tests, token null for T3b and ISO). Holm thresholds use the permutation p (minimum 1/2000).

## Controls

All on the common skeleton, one realisation each with fixed seeds (91000 + index), except the Timm and shuffle seeds named below.

**Positive controls (keyed), each built on Latin (Bede) and Italian (Dante).** The head word of every analysed paragraph is replaced by a key word: an indicator letter + 2 to 6 random letters from the text alphabet, unique per paragraph. Indicator letters: 6 letters fixed per language (seeded draw from the letters that open at least 1% of words).
- **K-SUB-S** (small key space): the indicator selects one of 6 random monoalphabetic alphabets for the body. Designated tests: T1a and T3a.
- **K-SUB-L** (large key space): alphabet = seeded shuffle with seed crc32(key word); every paragraph its own alphabet. Designated: T3b and ISO.
- **K-ALB-S** (Alberti-style polyalphabetic): one mixed alphabet; the indicator selects the starting shift (6 values), the shift advances by 1 every 10 body words. Designated: T1a.
- **K-NUL** (null insertion): key word = indicator + two null letters (drawn per paragraph) + 0 to 3 random letters; after each body letter, with probability 0.08, one of the two null letters is inserted. Designated: T5a (positive) and T5b.
- **K-TRN-S** (transposition): the indicator selects one of 6 orders (O1, O2, O4, O5, O6, O10); the body is written so that reading it in that order gives the plain text. Designated: T6.
- **K-SUB-S25** (sensitivity, not a gate): K-SUB-S applied to a random 25% of analysed paragraphs; the rest plain with plain head words.
- **HEAD** (heading control): unique random name at each paragraph head (4-8 random letters, the first from the full alphabet), body untouched. Must be classified as heading: no Holm-significant opener-dependence test (T1a-c, T2a-b, T3a, T5a-b, T6), ISO and T3b inside the plain-language range, T4 not positive.
- **ECHO** (title control): head word = a random word of at least 5 letters from its own body. Designated: T4 positive.
- A positive control **passes** if each designated test is Holm-significant (over the 12 tests) in both languages. A test whose positive control fails is **uninformative** on Voynich: it stays in the Holm count but cannot support H-key.

**Negative controls** (must be clean on the opener-dependence tests T1a-c, T2a-b, T3a, T5a-b, T6 at Holm level): plain Latin, plain Italian, substitution-encrypted Latin (one global key, `lib10.substitution_encrypt` seed 1, on the laid Latin), Timm-style generated text (`sim37.f3_timm(91001)`), within-page token-shuffled Voynich (`lib10.shuffle_tokens(..., "within_page", 91002)`; openers move too), and shuffled openers (Voynich with openers permuted within S, seed 91003). A test that fires on any negative is flagged **biased** and cannot support H-key on its own.

For ISO and T3b (no opener involved), plain text also has paragraph-level variation (topic). These two count as positive on Voynich only if Voynich is beyond the plain-language range: its ratio to its own token null is more extreme than that of plain Latin, plain Italian and substitution Latin, and it is Holm-significant.

## Verdict rules (fixed now)

- **KEY-LIKE:** at least one opener-dependence test (T1a-c, T2a-b, T3a, T5a-b, T6) is Holm-significant on Voynich, its positive control passed, it is not biased, and it also has p < 0.05 under N2 and N3. Reported per mechanism: alphabet (T1-T3), deletion/insertion (T5), reading order (T6).
- **PER-PARAGRAPH ENCODING, NOT LINKED TO THE OPENER:** ISO or T3b positive by the range rule, and no opener-dependence test positive.
- **HEADING-LIKE:** no opener-dependence test positive, ISO and T3b not positive. Narrow wording: the battery finds no opener-to-body link, which is the pattern of the HEADING control. This does not show that openers are names or headings. T4 says whether the opener echoes its own paragraph (title-like) or not.
- A Voynich positive on an uninformative or biased test is reported but not counted.

## Limits stated now

- Keys unrelated to any visible feature of the opener (a key held elsewhere, or one hashed from the whole word with no small key space) are only reachable through T3b and ISO, which do not tie the effect to the opener.
- The skeleton gives controls Voynich's paragraph sizes; control "paragraphs" are cuts of running text, so their openers are arbitrary words unless replaced.
- One transcription (ZL, corpus 10b), glyph units of the 10b tokenizer.

## Outputs

`scripts91/` (code, numbered `91x_`), `results91/` (JSON per corpus, logs, tables), `scripts91/REPORT91_OPENER_KEY.md` (verdict first, the project owner's words verbatim, controls, tables, limits). Registry contender `paragraph-opener-key` (linked to #99 and to `paragraph-initial-key-indicator`, `paragraph-initial-names-titles`), scoreboard regenerated.
