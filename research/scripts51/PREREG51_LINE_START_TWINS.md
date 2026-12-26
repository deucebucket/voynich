# Round 51 preregistration: line-initial words, carry-over across the line break, and twins as a copying process

Written 2026-11-21, before any round-51 measurement. Refs #155, #188. Follows round 37 (`scripts37/REPORT37_SIMULATORS.md`) and round 47 (`scripts47/REPORT47_LINE_HYBRIDS.md`). Deviations go in a dated "Deviations" section at the end of the report, never silently.

No decipherment is claimed and no meanings are assigned. "Reproduces" keeps round 37's meaning: a simulator's mean lands within 2 combined sd of the Voynich value. It does not mean the manuscript was made that way.

## Why

Rounds 37 and 47 built 38 simulator settings. None reproduces three things: line-INITIAL enriched words (M11: Voynich 17 against at most 2.1), line-last distinctiveness (M22: 0.065 against 0.15-0.67 in every hybrid with a line-end rule), and the qo/o and ch/sh twin density (M12 0.54, M13 0.25; best 0.44 and 0.20). Round 47 showed that line-final m/g is a fixed end-marker, not space-driven, and that a line opener spread over many first units does not create enriched line-initial word types.

Questions:
- **A.** What exactly are the line-initial words? Which word types are enriched at the start of a line (paragraph-first lines excluded), and does this differ by hand, Currier language and section? Are they ordinary words with a prefix unit added (prefix + X where X is an ordinary word, possibly present elsewhere on the same line), or a separate vocabulary? Is the first glyph of a line predicted by the last word of the previous line (carry-over, hyphenation-like continuation) beyond a within-page null?
- **B.** Do the qo/o and ch/sh twins behave like the output of copying with a first-glyph mutation (distance between twins, which form comes first, dependence on line position)? Does a self-citation simulator with position-dependent edits (line-start prefix or vocabulary, line-end marker, first-glyph twin mutation) reproduce M11, M12, M13 and M22 together?

Already known before this file (not new measurements): the line-initial first-unit excess of p, pch, dch, tch, t, s, y (rounds 19, 36, 47); line-first words are longer (round 47, 1.087); M11 = 17 enriched types with the round-19 rule on all lines (round 37). No test below has been run.

## Data

- Voynich: `lib10.load_corpus("voynich_running", version="10b")`, 35,070 tokens.
- Line: `lib10.groups(tokens, "ln")`. **Eligible line for A**: paragraph text (`lt == "paragraph"`), at least 3 words, first token not paragraph-initial (`pi` False), no `@` unit in the first word. Line-middle = positions 2 to n-1 of an eligible line.
- **Break (for carry-over)**: two consecutive lines in the same paragraph (`par`), both paragraph text, the second line eligible, the previous line's last word without `@` units.
- Strata: Currier A / B; hands 1, 2, 3 (4 and 5 reported if n allows); sections herbal, stars, biological, pharmaceutical (others pooled as "other").

## Controls

- **Language controls with the Voynich line skeleton** (lib10 pseudo segmentation, so no real line behaviour; expected null): `latin_bede`, `italian_dante`, substitution-encrypted Bede (`substitution_encrypt`, seed 1), the round-23 Timm-style fake (`common36` `timm_tokens`, seed 36), within-page shuffled Voynich (`shuffle_tokens(..., "within_page", seed)`; 30 seeds where a null mean is needed, seed 5101 where a single corpus is needed).
- **Texts with real line breaks** (Gaskell and Bowern corpus, `ledger/sources/naibbe_2025_github/.../texts/`): Portuguese *Coloquios dos simples* (1563 print, 92 of 614 lines end in a hyphenated split word; hyphens removed before testing, so the two fragments look like words, which is what an unmarked continuation would look like); German *Herbarium* (1485 print, 1,838 lines, no marked hyphenation); Latin Pliny (edition line breaks, a real-line negative); Italian *Della Pittura* (edition line breaks). Units = letters (lowercased, punctuation removed, accented letters kept). Paragraph = blank-line block; page = block of 40 lines. No Latin or Italian manuscript transcription with scribal line breaks and hyphenation exists locally; this is a limit.
- **Simulated scribes (known truth)**:
  - **HYP** (hyphenating scribe, positive control for carry-over): Bede laid into 40-character lines; a word that does not fit is split with probability 0.5 when at least 3 letters fit (first part at the line end, rest at the next line start, no mark), else carried whole.
  - **SIGN** (line-start sign, positive control for the prefix test): within-page shuffled Voynich (seed 5101); the first word of each eligible line gets, with probability 0.5, one prefix unit prepended, drawn from {p, t, s, d, y} with weights {0.3, 0.2, 0.2, 0.15, 0.15}.
  - **LEX** (line-start vocabulary, positive control for the vocabulary test): within-page shuffled Voynich (seed 5101); the first word of each eligible line is, with probability 0.3, replaced by a word from a fixed 24-word lexicon (words built from the round-37 slot pools, `sim37.fresh_word`, seed 5102, Zipf 1/r weights).

## Part A: line-initial words and the line break

**A1 enriched line-initial words.** The round-19 rule (`scripts19/20_lineend.py::slot_enrich`: word n ≥ 20, observed ≥ 1.5 × page-local hypergeometric expectation, z ≥ 4.5; false flags from 2 within-page shuffles), applied (a) to all line-first tokens (= M11, check against round 37's 17) and (b) to first tokens of eligible lines only. List every enriched type: n, observed, expected, ratio, z. Repeat (b) within each stratum (Currier, hand, section) on the stratum's tokens. Also per stratum: the first-unit share ratio (line-first / line-middle) for p, pch, dch, tch, t, k, f, s, d, y, o, qo, ch, sh. Same counts on every control.

**A2 prefix vs vocabulary.** On eligible lines, for the first word w and for line-middle words:
- **VNEW**: share of line-first tokens whose type never occurs at a line-middle position anywhere in the corpus.
- **PSTRIP**: share of line-first tokens with at least 2 units whose remainder w[1:] (first unit removed) is a type occurring at least twice at line-middle positions.
- **PLINE**: share of line-first tokens (≥ 2 units) whose remainder w[1:] occurs at another position of the same line.
- Null for all three: word order permuted within each line (1,000 permutations; the first word becomes a random word of its line; the line-middle reference set is recomputed each time). z = (obs - null mean)/null sd; ratio obs/null mean.
- Length-matched reference (reported, not decisive): expected PSTRIP given the first word's unit length, from line-middle words of the same length.
- Per first unit u (table): PSTRIP among line-first words starting with u against line-middle words starting with u, and the commonest remainders.
- For each A1(b) enriched type: its remainder, whether that remainder is an attested line-middle type and how often.
- **A2 verdict** (the controls must behave first: SIGN gives PSTRIP z ≥ 3; LEX gives VNEW z ≥ 3 with PSTRIP z < 3; shuffled Voynich |z| < 2 on all three):
  - "prefix added to ordinary words" if PSTRIP z ≥ 3;
  - "distinct vocabulary" if VNEW z ≥ 3 and PSTRIP z < 3;
  - "both" if PSTRIP z ≥ 3 and VNEW z ≥ 3 and VNEW exceeds what the prefix alone produces (stated with the SIGN control's VNEW as the reference);
  - otherwise "neither shown". PLINE is reported as the "X elsewhere on the line" check, not decisive on its own.

**A3 carry-over across the break.** For each break (previous line last word a, next line first word b):
- **C1**: mutual information (bits) between the last unit of a and the first unit of b.
- **C2 join**: share of breaks where the unit concatenation a + b is a type attested at least twice in the corpus (any position).
- **C3 copy**: share of breaks where b equals a or is one edit from it (`lib10.one_edit`).
- Null: the next-line first words permuted among the breaks of the same page (2,000 permutations; preserves line-edge marginals per page). z, two-sided p; Holm over C1-C3.
- Reference (not a test): the same C1 on adjacent words inside lines with a within-line permutation null, to compare the size of any cross-break dependence with an ordinary word boundary.
- **A3 verdict**: "carry-over beyond the within-page null" if any of C1-C3 is significant after Holm (α 0.05) with z > 0, provided the HYP control is significant on C2 and the shuffled Voynich on none. Otherwise "no carry-over shown". All controls get the same tests.

## Part B: twins as a copying process

Twin pairs: `scripts36/367_substitution.py::find_pairs` with qo/o (initial) and ch/sh (any position), as in M12/M13. A token is a twin token if its type has at least one twin type; its twins are tokens of those types on the same page.

- **B1 distance.** For each twin token with an earlier twin on the same page: distance to the nearest earlier twin in tokens and in lines; summarized as median token distance and share within the same or previous line. Same for identical repeats (same type) as reference. Null: within-page shuffle, 30 seeds (mean, sd, z, ratio).
- **B2 direction.** For close pairs (nearest earlier twin within 3 lines): share where the later token is the corpus-less-frequent form (copy of a common form mutated into a rarer one); for qo/o, share where the earlier token is the o-form; for each twin pair on a page, share where the first occurrence is the more frequent form. Null: 30 within-page shuffles.
- **B3 line position.** Rate of "twin of a preceding word" (an earlier twin within 3 lines) per slot: line-first (eligible lines), line-middle, line-last; obs/null per slot with the 30 shuffles; difference first-minus-middle with its null z.
- B1-B3 are also computed on the Timm fake, Bede (matched swaps as in round 36 are not used; Bede gets no twin statistics, it is reported only through M12/M13 in round 37), and on the best round-51 simulator below (descriptive).

**B4 simulators.** Bases from round 47 code (`scripts47/sim47.py`): `gsc` (grille vocabulary + self-citation, lowest D in round 47) and `sc_k3` (round-37 self-citation). Position-dependent edits, applied in this order:
- **TM (first-glyph twin mutation):** when a word is copied (not fresh), with probability p_t its first unit is swapped qo↔o or ch↔sh (if it starts with one of them), after the usual round-36 edits. p_t = 0.2 (`TM`) or 0.4 (`TM4`).
- **Line-start rule** on the first word of each non-paragraph-initial line:
  - **LSP** (prefix on anything): with probability 0.5, prepend a unit from the top 6 units of the round-47 opener distribution (`sim47.opener_dist`), weights as there.
  - **LSX** (prefix on a common word): with probability 0.4, the first word becomes one of those 6 opener units + the most frequent word among the previous 3 lines of the page (ties broken at random; a fresh word if the page has no previous line).
  - **LSV** (separate vocabulary): with probability 0.3, the first word is drawn from a 24-word line-start lexicon per Currier language (words from `sim37.fresh_word`, Zipf 1/r weights, built once per corpus from the generator seed).
- **LE (line-end marker):** the last word of each line, with probability 0.17, gets its last unit replaced by m (0.875) or g (round-47 rule M at a fixed rate; 0.17 is set from the Voynich m/g line share 0.19, so this is built with knowledge of the target).

Settings (9; seeds 0-9, seed 10 = planted target; generator seed 51000 + 100 · index + seed):
1 `gsc_TM`, 2 `gsc_LE_TM`, 3 `gsc_LSP_LE_TM`, 4 `gsc_LSX_LE_TM`, 5 `gsc_LSV_LE_TM`, 6 `gsc_LSV_LE_TM4`, 7 `gsc_LSX_LE_TM4`, 8 `sc_k3_LSV_LE_TM`, 9 `sc_k3_LSX_LE_TM`.

**Fingerprint and scoring** exactly as round 47: `common37.fingerprint` (M1-M23, 15b distance) plus X1-X4 (`common47.xmetrics`); Voynich values and split sd from `results37/` and `results47/`; z = (V - m)/sqrt(sd_seeds² + sd_V²); reproduce if |z| ≤ 2; D = RMS |z| capped at 10 over M1-M23; rank by M1-M23 count, then D. Reported: counts on M1-M23, excluding M14/M15/M19, on the round-37 unreproduced eight, on X1-X4, and on the **focal four M11, M12, M13, M22**. Comparison rows: the 16 round-47 hybrids (their round-47 scores).

**G3-style separability:** nearest setting centroid on standardized M1-M23 + X1-X4, train seeds 0-6, test 7-9, over the 9 new settings plus the 16 round-47 hybrids. Report setting accuracy, line-start-rule accuracy (none / LSP / LSX / LSV; round-47 O counts as LSP-like "O"), TM accuracy (none / TM / TM4). Criterion: line-start-rule accuracy ≥ 0.80 over the new settings' test corpora.

**Positive control:** for each new setting, seed 10 as the target with its own 20 split halves: own setting first and own setting reproducing ≥ 19 of 23 in at least 7 of 9 targets (80%).

**B verdict.** "A variant reaches the focal four" if any setting reproduces M11, M12, M13 and M22 together. The best setting (count, then D) is named with its full count. If none reaches all four, the report states which of the four each setting reaches and how close the nearest is.

## Limits stated in advance

- The simulators are built with knowledge of the target (opener units, m:g ratio, line-end rate, the lexicon size and line-start probabilities). "Reproduces" means "can be made to reproduce"; the grid is small and the best of it is reported, which is selection.
- The carry-over test can only see dependence between the edge words; a continuation that the scribe marked and the transcription dropped would look like a join only if the fragments are transcribed as words.
- Real-line controls are prints or editions, not Latin/Italian manuscripts; the Portuguese print is the only one with hyphenation.
- A2 depends on the unit inventory (10b units); a prefix that is part of a multi-glyph unit (e.g. the q of qo) is not separable.
- Ten seeds per setting.
