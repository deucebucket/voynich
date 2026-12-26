# Round 94 addendum (deviation 1): type-level reference for the after-daiin test

Written 2026-11-22 and merged **before any round-94 Voynich statistic is computed**. Amends `scripts94/PREREG94_OPENER_SLOTS_CLOSERS.md` (PR #366). Refs #99 #188.

## What was run before this file

Smoke runs of `scripts94/common94.py` with 49 permutations on control corpora only (laid Latin, laid Italian, PC-PERIOD Latin and Italian, Timm, and the Italian PC-SLOT/COV/SEQ/CYC/LINEEND/PAIR plants). No Voynich, shuffled-Voynich, shuffled-closer or shuffled-opener corpus was run.

## Why

The token-level E1a/E1b (after-target tokens vs pooled comparator tokens, labels permuted within bifolium) fired on plain laid Italian (target `la`, z about +2.7) and plain laid Latin (E1b, target `in`, z about +4). Every word has its own following-word distribution, and with hundreds of instances any difference in mean start-likeness is "significant" against a token-label null, whether or not the word ends a sentence. Under the gates such a test cannot count, so part 3 would be untestable by design. The question in the brief is whether the word after `daiin` looks like a start **more than words after other common words**, which is a comparison between word types.

## Change

- Added **type-level** versions: for the target, the mean start-likeness score of its next-on-line word (same cross-fitted LS or PS score as E1). Reference set: every other word type with at least 30 MID tokens and at least 20 MID next-on-line instances (excluding the target and the marker tokens). p = (1 + number of reference types whose mean is ≥ the target's) / (number of reference types + 1); z against the reference types' mean and sd; rank reported.
  - **E1aT** (LS score), **E1bT** (PS score), **E1cT** (LS, reference = only types ending in `iin`; for controls, ending in the target's last two letters), **E1dT** (`odaiin` role, LS).
- **Family 2 for the labels is now F2T = E1aT, E1bT, E1cT, E1dT, E2, E3, E3b (Holm over 7).** The preregistered token-level F2 (E1a-E1d, E2, E3, E3b) is still computed and reported, with its own Holm, as preregistered.
- Gates for the T tests are those of E1 (PC-PERIOD p ≤ 0.05 on both texts; not Holm-significant on `latin`, `italian`, `subst_latin`, `shuffled_voynich`). The ordinary-word target in PC-PERIOD is also run with E1aT/E1bT.
- Smoke behaviour seen (49 permutations, not results): E1aT/E1bT detect `PER` in PC-PERIOD Latin (rank 1, p 0.0095) and Italian prose (p 0.026, 0.039); the ordinary words (`ad`, `quale`) and the plain Latin/Italian targets do not fire. E1dT did not detect `PAR` in the Italian prose plant.

## Clarifications (no change in intent)

- A1-A4: the G statistic is summed over the slot strata named in the test (slot1 for A1/A2; slot1 x slot2 for A3/A4), on tables pooled across bifolia; the permutation is within bifolium x those strata, as preregistered. Strata with no opener or no comparator are dropped.
- For control corpora without `daiin`/`odaiin` (all language controls and Timm), the `daiin` role is the word type whose total count is closest to 816 and the `odaiin` role the type closest to 58. Voynich-derived corpora use `daiin` and `odaiin`.
- B6 (slot 2 by gallows) fired on plain laid Latin and Italian in the smoke runs: second letters depend on first letters in any language. B6 is kept as preregistered; the gate will decide.
