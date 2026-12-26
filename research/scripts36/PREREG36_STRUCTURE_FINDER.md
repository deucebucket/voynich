> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 36 preregistration: bottom-up structure finder (bath section first, then each section)

Written 2026-11-21, before any round-36 measurement on Voynich text. Deviations go in a dated "Deviations" section at the end of the report, never silently.

## The project owner's words (verbatim)

> [project hypothesis, see Research Questions in the ledger]

(Said after round 34 found the simple "log of times and values" model not supported; issues #173, #188.)

## Question

Does the text, section by section, have the layout of a register (rows of entries in fixed slots, with names that recur and rows that repeat with one or two fields changed)? The round looks for structure from the bottom up and does not assign any meaning to any word. A pass shows a list-like layout. It would not show that the text is a brothel log or a log of any kind.

## Data

- Voynich: `lib10.load_corpus("voynich_running", version="10b")`: paragraph text only. A "line" is a transcription line (`ln`). Labels for T3 come from `voynich_all` (10b), `lt == "label"`.
- Sections in this order: **biological (bath) first**, then herbal, stars, pharmaceutical, text_only, cosmological. A section (or Currier cell) is run if it has at least 150 lines with 3 or more words. Astronomical and zodiac have almost no paragraph text and are skipped for T1, T2 and T4. They are used in T3 if they have at least 30 label tokens.
- Currier: the rule "in both A and B where applicable" applies when both cells in a section have at least 1,500 tokens (by the round-34 counts that is herbal only; biological is all B). Otherwise the single available cell decides.
- Tokens whose word holds an `@` code or `'` are kept, as in 10b.

## Slots

For every line with n ≥ 3 words:
- **Absolute slots:** P1 = word 1, P2 = word 2, P3 = word 3 (n ≥ 5), MID = words 4 to n-2 (n ≥ 6), L2 = second to last (n ≥ 4), L1 = last. Each token goes to exactly one absolute slot.
- **Relative slots:** R1..R5, bin = floor(5·i/n) for word index i = 0..n-1.

A within-line word-order shuffle leaves the number of tokens in each slot of each line unchanged, so slot sizes are fixed under the null.

## Tests

### T1 slot constraint
- **Statistic per slot:** the plug-in entropy of the slot's word-class distribution, where class = (first unit, last unit) of the word (moderate cardinality, so the measure is not saturated). Lower entropy means a more constrained slot. Secondary features, reported but not used in the gate: full word identity (collision probability Σp²), first unit alone, last unit alone.
- **Null:** within-line word-order shuffle, 1,000 permutations (seeded). One-sided p = (1 + #{null H ≤ obs H}) / 1001, plus z and ratio obs/null mean.
- **Pass:** a slot is "real" if p < 0.01 after Holm across the 11 slots (6 absolute + 5 relative) within the cell, in both A and B where applicable.
- **Sensitivity (reported, not part of the gate):** (a) paragraph-first and paragraph-last lines removed, because the known gallows-initial paragraph effect could alone produce P1; (b) word identity instead of class.
- T1 alone is NOT evidence of a register. Line-start and line-end habits are known for Voynich, and ordinary sentences have constrained first words too. The Bede natural-sentence comparator (below) shows how far a plain prose text gets on T1.

### T2 entry templates
- **Word classes** (fixed before looking): simple suffix classes. Class = the word's last unit if it is among the corpus's 7 most frequent last units, otherwise "other" (8 classes). A second run uses prefix classes (first unit, top 7 + other) and is reported.
- **Line signature:** the classes at (P1, P2, L2, L1) for lines with n ≥ 4.
- **Statistic:** the entropy of the signature distribution, and the coverage of the 20 most frequent signatures (the share of lines whose signature is in the top 20).
- **Nulls (1,000 each):** (a) within-line shuffle; (b) **slot-marginal null:** inside each page, the classes in each of the four slots are permuted independently across lines. This keeps every slot's class distribution and breaks only the joint pattern within a line.
- **Pass:** signature entropy below the slot-marginal null at p < 0.01 (both A and B where applicable). The within-line result is reported too. The report lists recurring templates, defined as signatures whose observed count exceeds the slot-marginal null at Holm-corrected p < 0.01 across signatures with at least 5 observed lines, each with its coverage and up to 3 EVA example lines.

### T3 names that recur (labels)
- For each label token on page p (section s), a **hit** is when the same word occurs in the page text of p, meaning all non-label tokens of p in `voynich_all` (paragraph, circle, radius). Secondary: a hit within one edit (Levenshtein ≤ 1, label length ≥ 4), and a hit on p±1 page in the same section.
- **Statistic:** the hit rate (hits / label tokens) per section.
- **Null:** shuffled labels: label tokens are permuted across the label-bearing pages of the same section (each page keeps its number of labels), 1,000 permutations. This keeps the label vocabulary and word frequencies and breaks only the page link. p is one-sided (more hits than the null).
- **Pass:** p < 0.01 in the section. Holm across sections is reported as well.
- **Slot of the recurrence:** for paragraph-text hits, the absolute-slot distribution of the matching occurrences on the label's own page, compared with the slot distribution of the same words' occurrences elsewhere in the section (permutation test on the total-variation distance, 1,000). Descriptive, no gate.

### T4 repeated-entry (register-like) structure
- **Signature:** the words (identity) at the 5 slots (P1, P2, P3, L2, L1) for lines with n ≥ 5.
- **Statistic:** the register repeat score S3 = Σ over the 10 three-slot subsets of the number of line pairs on the same page that agree on all three words of that subset. A pair agreeing on exactly 3 slots counts 1, on 4 counts 4, on 5 counts 10. S2 (two-slot subsets) is reported too.
- **Exact-k table (descriptive):** for every same-page pair of lines with n ≥ 5, the number of the 5 slots in which they differ (k = 0..5), with counts against the null means for k ≤ 2.
- **Nulls (1,000 each):** (a) slot-marginal (as in T2, words instead of classes, within page) is the primary null, because it keeps each slot's vocabulary and tests the repetition of rows beyond what the slots alone give; (b) within-line shuffle (secondary).
- **Pass:** S3 above the slot-marginal null at p < 0.01 (both A and B where applicable).

## Controls (all run through the same code before any Voynich number is quoted)

**Positive (T1, T2 and T4 must pass; T3 must pass where labels exist):**
1. **Simulated register** on the voynich_running line skeleton (pages, lines, words per line, sections, Currier copied). Each line is one entry: a name (from a list of 60 names with Zipf frequencies; each name has a habitual amount and item, used 70% of the time), a date piece (a day word that stays the same for runs of 2-6 consecutive lines, then a month word), an amount (1-2 numeral words), a fixed unit/item word near the line end. Any remaining words in the line are free notes drawn from a 2,000-word Zipf vocabulary. Field order: name, day, month, amount, (notes), item, last word = amount repeat or note. Words are random strings of EVA glyphs. Labels for T3: on each page with Voynich labels, the same number of label tokens drawn from the names used in that page's entries.
2. **Real list-like medieval text:** the litanies of `data20/genres20.json` (`litany_all`, natural lines = invocation lines, n ≥ 3 for T1, n ≥ 4 for T2, n ≥ 5 for T4, page = natural page). No Leechbook, recipe collection or Latin account text exists locally, so this is the only real list text. It has no labels, so T3 is not run on it.

**Negative (T1, T2 and T4 must fail; T3 must fail):**
3. Bede (`latin_bede`) and Italian prose (`italian_prose`) on the Voynich pseudo skeleton (lib10 default, seeded page order). The cell compared with the biological section is a slice of the same number of lines (the first N lines with n ≥ 3); the whole text is also run.
4. A Timm-style generated fake (`sf23.nulls.timm_tokens`, seed 36) on the voynich_running skeleton, run per section like Voynich.
5. T3 negative: on the simulated register, labels drawn at random from the whole name list (no page link). It must fail.

**Comparator (informative, not a gate):** Bede on natural segmentation (sentence = line).

**Gate:** a test is applied to Voynich only if every positive control passes it and every negative control fails it. Otherwise the test is reported as "uninformative" and its Voynich numbers appear in the report only as descriptive numbers.

## Verdict rule, per section

- **Register-like layout supported** in a section: T2 and T4 both pass, and T1 passes for at least one slot.
- **Partial:** exactly one of T2 or T4 passes.
- **Not supported:** neither passes (whatever T1 shows).
- T3 is reported per section as "labels recur on their own page beyond the shuffled-label null" or "not".
- The biological section is the headline. The other sections follow.
- None of the outcomes says what the text is about. No word is given a meaning.

## Seeds and outputs

Base seed 36; permutation seeds derived from it and printed in the results. Outputs go to `results36/*.json` and figures to `results36/*.png`. Scripts are `scripts36/36x_*.py` with shared code in `scripts36/common36.py`. The report is `scripts36/REPORT36_STRUCTURE_FINDER.md`.

## Amendment A1 (2026-11-21, before any round-36 measurement)

P1/P2 and L2/L1 are adjacent words. In a language the classes of adjacent words depend on each other (for example Latin case endings agree), so the T2 slot-marginal null can be beaten by plain word-to-word dependence with no template behind it. The primary T2 rule stays as written. A **secondary T2 signature with non-adjacent slots, (P1, P3, L1) on lines with n ≥ 5**, is run with the same statistic, nulls and pass rule. If the primary T2 is uninformative because a negative control passes it, the verdict uses this secondary signature, under the same gate (positive controls pass, negative controls fail). Nothing else changes.

## Amendment A2 (2026-11-21): the project owner's additions. Written after T1-T4 were run, before any A/B/C measurement

the project owner, verbatim:

> [project hypothesis, see Research Questions in the ledger]

Three added parts. They do not change T1-T4 or the round verdict rule. Each has its own pass rule and controls. Corpus 10b. Paragraph text is `voynich_running`. Labels are `voynich_all` with `lt == label`. Seeds are 361 to 369.

### A. Substitution families (interchanging symbols)

- **Swap pairs (units of the 10b tokenizer):** qo/o (word-initial), ch/sh, k/t, p/f, cth/ckh, e/ee, i/ii, a/o, y/o, d/s, l/r, n/r (word-final). Two words are partners under a swap X/Y if replacing one occurrence of unit X with Y in one turns it into the other.
- **Rare units:** units with book frequency < 0.1% of all units, including every @-code, plus cph, cfh, x, g, v, z, b, u, j, c (bare) when rare. A rare-unit word has a "one-unit variant" if replacing or deleting that unit gives a word that occurs in the book.
- **A1 pair rate (descriptive):** for each swap, the number of partner word-type pairs where both members occur, and the share of the swap's eligible types that have a partner.
- **A2 twins.** For each swap, the statistic is the number of partner pairs whose members both occur in the same line, paragraph or page, summed over pairs. Null: tokens permuted across pages within a section, which keeps each page's token count, 1,000 permutations. Report the ratio and p, with Holm across swaps at the page level. **Pass (twin swap):** Holm p < 0.01.
- **A3 free vs positional.** For each swap, pool the token occurrences of all partner-pair members and compare the two sides on (i) absolute-slot distribution (P1, P2, P3, MID, L2, L1) and (ii) the last unit of the preceding word. Statistic: total-variation distance. Null: the X/Y side label permuted within each partner pair's occurrences, 1,000 permutations. A swap is **positional** if (i) or (ii) gives p < 0.01 after Holm across swaps, and **free** if both p ≥ 0.05. Otherwise it is undetermined.
- **Rare-unit words:** the share with a one-unit variant in the book and on the same page, against frequency-matched common-unit words (same word length and same word frequency band, one common unit replaced). Same-page part null: the page shuffle as in A2.
- **Controls:**
  - Positive: Bede with two planted spelling variants. In 50% of the occurrences of every word containing letter X1, X1 is replaced by Y1 (a **free** variant, any position). The second variant replaces X2 by Y2 only in line-initial words (a **positional** variant). X1/Y1 and X2/Y2 are rank-matched to ch/sh and qo/o. The planted free swap must come out twin and free, and the planted positional swap twin and positional.
  - Comparators: unplanted Bede and Italian prose with the same rank-matched letter swaps, and the Timm fake. Timm's local copying makes twins by construction, so a Voynich twin result is read against Timm. It is not taken as evidence of meaning.
  - Gate: A2 and A3 count as informative only if the planted Bede variants come out as planted.

### B. Names: labels, month pages, the appendix and the marginal sequences

- **Not testable by matching:** the Latin-script month names (data24, `in_eva_transcription` False) and the f116v Latin-script line are not in the EVA transcription. In 10b, f116v has 2 label tokens (`oror`, `sheey`). This is stated, not worked around.
- **B1 labels in running text, book-wide.** For label types by section (zodiac, biological/bath, pharmaceutical, cosmological, astronomical, herbal), the share found in `voynich_running` exactly or as a one-unit variant (A swap or one edit). Null: label-shaped random strings from a unit-bigram model trained on all label tokens, the same number and length distribution, 1,000 draws. Pass: p < 0.01 per section. Positive control: the round-36 simulated register labels (names). Negative: the same with names replaced by random strings from that register's generator.
- **B2 name-like families.** Among label types, a stem is the word minus its last unit (and minus its last two units, as a variant). A family is a stem shared by at least 3 label types with different endings. Statistic: the number of label types in families. Null: the same number of types drawn at random from running-text types with the same length distribution, 1,000 draws. Pass: p < 0.01. Positive control: a planted family list (20 stems × 3-5 endings) mixed into the simulated register names. Comparator: Latin litany types (inflection makes families).
- **B3 month pages:** on the zodiac pages (one month each), do the label sets of different month pages share labels or one-unit variants more than label sets permuted across zodiac pages? (Since the labels themselves are permuted, this measures whether the variant links concentrate between pages more than the overall label set implies.) Descriptive, 1,000 permutations.
- **B4 marginal sequences:** f57v ring, f66r column, f49v margin, f76r and f75v marks. These are listed with each item's book frequency in running text. Descriptive only.

### C. Section contrast and genre cadence

- **Units:** section, Currier language, hand (`hd`), and quire where available. If quire is not in 10b it is not used.
- **Features,** per equal 2,000-token sample (consecutive blocks inside the unit; a unit needs at least 2 blocks, the cosmological section is allowed 1 block of its 703 words, flagged):
  - type/token ratio
  - book-rare share (book frequency ≤ 2)
  - top-10-word share
  - mean word length
  - word-length lag-1 autocorrelation (rhythm)
  - repeat rate (the same word within the next 5 tokens on the line or page)
  - one-edit neighbour rate (the next word is one edit from the current)
  - words-per-line coefficient of variation
  - conditional next-word entropy (lib10 `next_word_cond_entropy`, page-bounded)
- **C1 does a unit differ?** For each unit against the rest of the book, compute the Mahalanobis-type distance of block-feature means (features standardised over all Voynich blocks). Null: pages permuted across units within the same Currier language, keeping the unit's page count, 1,000 permutations. Pass: Holm p < 0.01 across units.
- **C2 list-like vs prose-like (genre axis).** Inside the Latin genre controls (data20 litany = list, hymns_core and psalms = verse/chant, charms; Bede and Caesar = prose) and the Italian ones (italian_prose = narrative prose with dialogue; italian_dante = verse), features are standardised within each language. Two genre axes are defined: list axis = mean(litany) − mean(prose); verse axis = mean(hymns, psalms) − mean(prose). Each Voynich unit's feature vector, standardised within Voynich, is projected onto both axes. The report ranks the units from most list-like to most prose-like. No separate dialogue text exists locally; Italian prose (Decameron, with dialogue) stands in, and this is stated as a limit.
- **Controls for C:**
  - Positive: a mixed Latin "book" made of Bede pages with litany pages inserted as one unit. C1 must flag the litany unit, and C2 must place it at the list end.
  - Negative: Bede split into arbitrary units of the same sizes. C1 must not flag them at Holm p < 0.01.
  - C is informative only if both behave.
- **No genre claim:** a unit's position on the list or verse axis is reported as a resemblance in these features. It does not say what the text is.
