# PREREG 121r: R121 leaf-turn coupling with an order-independent permutation null (issue #738)

Sub-round id `121r`. Files: `rounds_rerun/R121r/` (this prereg, scripts, report); results `results121r/` (round key
`121r`). Written 2026-11-29 before any 121r evaluation. Rounds 121, 150, 154, 157, 170 and the AAr files are not
edited.

## 1. What is rerun and why

- Defect (issue #738, found by rerun AAr's INV-R121 gate): `scripts150/1501_proposal_l_markov_barcode.eval_r121_leaf_turn`
  appends a page to its page list once for every leading token until the page's first word of >= 2 glyphs
  (`if pg not in pg_words`, a defaultdict filled only by such words). Pages that open with one-glyph words are
  therefore repeated in the per-stratum page lists that the permutation null shuffles, so the null depends on the
  word order inside a page and the "permutation" is not a bijection. The observed turn and facing rates are not
  affected. The same page loop is copied into `scripts170/1702_leafturn.py` (`page_data`, also used by its
  `permute_within` control builder) and `rounds_rerun/RAAr/r121draws.py`; rounds 154, 157, 161, Wave 6 Z and AA
  call the scripts150 function.
- Round 121's own code (`scripts121/1211_controls_pilot.py`) builds its page list from `OrderedDict` keys and
  permutes unique page indices, so it does not have this defect; it also uses a different, line-based whole-page
  statistic (8 sampled lines per page), which is not invariant to within-page word order by design. 121r checks
  the first point by assertion and does not rerun round 121's statistic.
- Corrected function: `lib_r10/leafturn.py::eval_r121_leaf_turn`, the scripts150 function with one change (a page
  enters the page list once, at its first token). Pair statistic imported from scripts150 (`_page_pair_c11_rate`);
  strata, filters, RNG stream, ratio / z / p and rounding unchanged. On a text without duplicated pages it returns
  the same summary as the original (unit test `lib_r10/tests/test_leafturn.py`, run on control texts only).
- Disclosure: the AAr post-hoc file (`results_aar/posthoc_r121_dedup.json`) already reports the per-hand ZL / IT /
  RF values of the fixed function (seed 150, 1,000 permutations): Hands 1 / 2 / 3 `1.0793 / 1.0372 / 1.1308`.
  The design below was fixed by the uses listed in issue #738, not by those numbers.

## 2. Uses restated (old vs new per use; each computed with the original and the fixed function on the same input,
same seed and permutation count as the original call, then at the rule-10 count)

| Use | Original call | 121r |
|---|---|---|
| U1 R150 / R154 `voynich_full_r121` | lib10 10b `L107.voynich()`, 300 perms, seed 1500 | same; and 5,000 perms |
| U2 R121 own statistic | scripts121, unique pages | assertion that every stratum list is duplicate-free; value stands as published |
| U3 R150 Gate 3 (PC / NC synthetic) and M3 full-codex check | R150 generator outputs | regenerated with R150's own code; reported only if the regenerated old value equals the published value (otherwise listed as not reproducible) |
| U4 R154 / R157 / R157a gate-3 and simulator R121 values | salted-hash simulators | restated in reruns 154r / 157ar (issue #684), which call both functions |
| U5 R170 Arm B (real, NC-LT, PC-LT-ONE, PC-LT-ALL, PC-POOLED-MIX, dose ladder) | `scripts170/1702_leafturn.py` | same script, same seeds and permutation counts, with `page_data` replaced by the deduplicated page table (also feeds `permute_within`) |
| U6 AAr R121 arm (per hand, ZL / IT / RF) and AA `eval_aa_hands` | hand-subset tokens, 1,000 perms, seed 150 | the primary per-hand cells below |
| U7 convergence.md C11 leaf-turn statements | quotes of U1, U5, U6 | dated notes |
| U8 R161 Proposal T and Wave 6 Z | simulator / control runs, 300 perms | listed as affected; not rerun (no convergence or ledger claim rests on their R121 values) |

## 3. Primary cells (Holm family, fixed now)

- Transcription ZL (`lib_r10.transcriptions.load("zl", "running", "glyph", "split")`), glyph carving.
- P1: full book, `turn_whole`, fixed function, 5,000 permutations, seed 150.
- P2-P4: Hands 1, 2, 3 (hand-subset tokens as AAr), `turn_whole`, 2,000 permutations, seed 150.
- Holm over these 4 p-values at 0.05 (floor 1/2001 < 0.05/4).
- Robustness (not in the family): IT and RF, same cells (2,000 permutations). Replication criterion: ratio > 1 and
  p < 0.05 in both IT and RF. lib10 10b (R150's corpus) reported for old-vs-new continuity.
- Descriptive (reported, no verdict weight): `facing_whole` in every cell; the original function's value in every
  cell; heterogeneity Q over hands (Cochran, df 2, parametric, as AAr).
- A hand cell whose power gate (P-R121-HAND below) fails is descriptive: a non-significant result there is not
  evidence of absence. AAr's power run (old function) suggests Hands 2 and 3 may fail it; that is stated now.

## 4. Controls (ZL, all seven, 30 seeds each, built as AAr: `rounds_rerun/RAAr/aar_run.control_tokens`, tokens in
folio order; 1,000 permutations per control run; full book and each hand)

| Gate | Control | Expected | Pass rule |
|---|---|---|---|
| INV | within-page shuffled Voynich (seeds 20261117 + s) | the statistic reads page vocabularies only, so equal to the Voynich value | fixed function: turn_whole and facing_whole identical (1e-12) to the Voynich cell in 30/30, full book and every hand |
| NC-LANG | Bede, Caesar, Dante, Decameron, encrypted Latin (each its own gate) | unrelated text chunks on consecutive pages | full book: turn_p < 0.05 in <= 5/30 |
| TIMM-REF | Timm generator (seed 8 + s) | copies from the preceding words, so consecutive pages are coupled on turns and facings alike (AAr: mean turn ratio 1.5-2.2) | full book: turn_p < 0.05 and facing_p < 0.05 each in >= 27/30 |
| PC-R121 | planted coupling (`aar_run.r121_plant`: page contents permuted within strata, then a fraction q of each turn's v-page words copied from its r page), q = 0, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16, 30 seeds each | detection rises with q; none at q = 0 | false positives at q = 0 <= 5/30 (full book and every hand); full book: detection (turn_p < 0.05) >= 27/30 at the smallest q whose median planted turn_whole >= 1.0754 (R121's effect) |
| P-R121-HAND | same plant per hand | | per hand: >= 27/30 at the smallest q whose median turn_whole >= 1.0754; a hand that fails is descriptive |

The original function is run on the INV control too (reported, expected to fail; it documents the defect).
Per-hand language / Timm control rates are reported, not gated (each hand has 13-53 turns).

## 5. Outcome wording

- All gates pass, P1 p_holm < 0.05 and replicated in IT and RF: **REPLICATES** (full-book leaf-turn coupling with a
  valid null); per hand: present where the hand passes its power gate and p_holm < 0.05, otherwise descriptive.
- A control gate fails: **BLIND** for the cells it controls (reported, not a rejection).
- P1 not significant with gates passing: **DOES_NOT_REPLICATE**.
- Only some hands / transcriptions: **NARROWER** (say which).
- For U5 (R170) the R170 prereg's own gates and verdict rule are re-evaluated with the fixed page table and reported
  next to R170's published values.

## 6. Runtime

About 15 s per full-book call (pair cache) on the loaded machine; controls 7 x 30 x 4 cells and plants
7 x 30 x 4 cells, 4 workers, nice 10: about 1-2 h. R170 rerun: about 1 h.

## 7. Deviations

None at registration. Later changes go in `ADDENDUM121R_A.md`.
