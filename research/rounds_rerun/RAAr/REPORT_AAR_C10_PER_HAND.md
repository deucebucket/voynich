# Report AAr: C10 / C10+ and R121 per hand (rule-10 rerun of Wave 6B Proposal AA)

Prereg `rounds_rerun/RAAr/PREREG_AAR_C10_PER_HAND.md` (PR #695, merged before any evaluation). Results
`results_aar/eval_aar.json` (lib_r10 schema, 54 cells, every null draw saved), post-hoc
`results_aar/posthoc_r121_dedup.json`. Scripts in `rounds_rerun/RAAr/` (`c10stat.py`, `r121draws.py`,
`aar_run.py`, `assemble_aar.py`, `posthoc_r121_dedup.py`). No reading, meaning or decipherment is claimed;
everything below is numbers against controls.

## Verdict

**AA's per-hand qualifiers DO NOT REPLICATE, and under the prereg's own rules the per-hand difference gates are BLIND.**

- **AA's "C10+ fails inside Hand 3" was a yardstick artefact.** With 200 distinct page-level splits per hand,
  AA's own gate (full hand text against its own half target) gives Hand 3 `z(wo_res1) = +0.31` (sd `0.0080`,
  not AA's `0.00146` from one split and its mirror). Every hand is within `|z| <= 0.5` on wo_res1 and wo_res2 in
  ZL, IT and RF. Scored half against half on the global size-matched yardstick (G-HAND), all three hands hold
  C10+ in all three transcriptions (ZL `z(wo_res1)` `-0.37 / +0.63 / +0.59`).
- **The per-hand C10+ gate cannot fail, though.** Shuffling the words inside every line of a hand (f = 1.0) moves
  wo_res1 by only `-0.015` to `-0.022`, and G-HAND catches that in **0 of 30** seeds in every hand (the P-HAND gate
  needs `>= 90%`). At half-hand size the C10+ yardstick (sd about `0.010`) is about as wide as the statistic
  itself. So "holds in every hand" is not certified either: **C10+ per hand is BLIND**, not a mixture effect.
- **The hand-interaction test does not separate hands from page layout.** Voynich shows no hand interaction on
  wo_res1 or wo_res2 (Q permutation p `0.43` / `0.86`, 1,000 permutations; IT and RF agree). But language texts
  laid on the same hand skeletons show an "interaction" on wo_res1 (Dante 30/30 seeds, Decameron 30/30,
  Bede 16/30), so NC-INT fails, and power at AA's effect size is `0-33%` (P-INT fails). BLIND.
- **C10 (nwce_pp)** is present in every hand, and the gate can detect its loss (P-HAND C10 `30/30`). The hands
  differ in level (Hand 1 `0.982`, Hand 2 `0.968`, Hand 3 `0.973`; interaction p_holm `0.033`, replicated in
  IT and RF), but the same kind of difference appears in Bede (7/30) and the Timm fake (15/30) laid on the same
  skeleton (NC-INT fails), and Dante fails NC-HAND in two pseudo-hands. So the level difference cannot be
  attributed to the scribes. Within Currier B (Hand 2 vs Hand 3) there is no difference (p `0.16`; IT `0.19`,
  RF `0.055`). C10 per hand: BLIND under the rules; descriptively, every hand carries C10, and only the
  Hand 1 (Currier A) vs Currier B contrast moves its level.
- **What is certified per hand: within-line word structure is present in every hand.** G-PRESENT: wo_res1
  z `+5.3 / +5.6 / +7.0` (Hands 1/2/3, 1,000 constrained-shuffle draws, p_holm `0.019` each) and nwce_pp z
  `-9.1 / -19.3 / -18.9` (p_holm `0.019`). All five language controls detect natural order (30/30 seeds in every
  hand), and the shuffled-Voynich control does not (0, 1, 0 of 30 seeds). IT and RF agree (wo_res1 z `4.4-6.2`).
  wo_res2 is Holm-significant only in Hand 1 (z `3.2`; Hands 2/3 z `2.0 / 2.3`, p_holm `0.19 / 0.13`).
- **R121 "only in Hand 3" does not replicate.** Hand 1 is significant too (turn ratio `1.069`, p `0.004`,
  p_holm `0.040`; Hand 3 `1.131`, p_holm `0.019`; Hand 2 `1.037`, p_holm `0.19`). Heterogeneity is not
  significant (Cochran Q `5.04`, parametric p `0.080`, p_holm `0.48`). Hand 2 (20 turns) and Hand 3 (13 turns)
  cannot reach 90% power for the global effect (`turn_whole 1.0754`) at any planted size (P-R121 fails), so
  Hand 2's non-significance is not evidence of absence. Under the prereg the R121 arm is BLIND because two of
  its control gates failed (below); one of those failures exposed a defect in the R121 function itself.

**Does the `hypotheses/convergence.md` instruction "C10+ and R121 must be stated per hand" stand? No.** It rested
on a Hand 3 sd computed from one split, and on a joint gate that read low power as absence. The rerun finds no
evidence that C10+ or R121 differ by hand, and it shows that the per-hand instruments cannot detect the
differences AA claimed. Recommended replacement: state C10+ and R121 globally, and add "within-line word
structure (wo_res1, nwce_pp) is present inside each of Hands 1-3 (certified, AAr); per-hand level differences
in C10+ and R121 cannot be tested at hand size (AAr: BLIND)".

**Recommended grade for Wave 6B Proposal AA's C10+ / R121 qualifiers: drop from Partial Support to Not
interpretable**, as the scope review recommended. AA's 3-slot and directionality arms were not rerun and are
unaffected.

## Design (as registered)

- Primary ZL (lib_r10 running, glyph, split; 34,977 tokens); robustness IT and RF. Hands come from the page
  headers: Hand 1 has 112 pages and 10,548 tokens (Currier A), Hand 2 46 and 10,832 (B), Hand 3 31 and 11,721
  (28 pages B, 2 A).
- Statistic: the nwce_pp / wo_res1 / wo_res2 lines of `lib107.battery` (`c10stat.c10_reference`). The fast path
  agrees with it to 1e-12, and that agreement is asserted on every full hand text and on control seed 0. On AA's
  corpus the reference reproduces AA's published hand values bit for bit.
- Arm 1: 200 distinct page-level splits per hand (tolerance `max(60, 1%)`, i.e. 105 / 108 / 117 tokens; no
  doubling was needed).
- G-HAND: 200 global page-set pairs, stratified by (Currier x section), at each hand's half size (tolerance 2%).
- G-PRESENT: 1,000 constrained-shuffle draws per hand on ZL, 200 on IT and RF.
- G-INT: token-matched page reassignment, 1,000 permutations on ZL, 200 on IT and RF (stored in `int_robust`).
- R121: a copy of `eval_r121_leaf_turn` that keeps its draws, 1,000 permutations, seed 150. Its summary was
  asserted equal to the original function's on every hand and transcription.
- Holm over 19 ZL p-values (9 presence + 6 interaction + 3 R121 + 1 heterogeneity).

## Results

### Arm 1 (AA's gate repaired; descriptive)

| tr | Hands 1 / 2 / 3: sd(wo_res1) | z_AA(wo_res1) | z_AA(wo_res2) | z_AA(nwce_pp) |
|---|---|---|---|---|
| zl | 0.0101 / 0.0114 / 0.0080 | +0.34 / -0.05 / +0.31 | +0.37 / -0.09 / -0.17 | -0.55 / -0.67 / -0.74 |
| it | 0.0096 / 0.0103 / 0.0078 | +0.33 / +0.06 / -0.24 | +0.06 / +0.01 / -0.10 | -0.50 / -0.84 / -0.91 |
| rf | 0.0072 / 0.0090 / 0.0066 | +0.50 / +0.02 / -0.22 | +0.14 / -0.20 / -0.13 | -0.57 / -1.20 / -0.78 |

AA's published Hand 3 sd (0.00146) is 5.5 times smaller than the 200-split value.

### G-HAND (half against half, global size-matched yardstick)

| tr | z(wo_res1) H1/H2/H3 | z(wo_res2) | z(nwce_pp) | C10+ holds | C10 holds |
|---|---|---|---|---|---|
| zl | -0.37 / +0.63 / +0.59 | -0.01 / +0.24 / +0.18 | +1.01 / -1.97 / -0.78 | all | all |
| it | -0.31 / +0.68 / +0.76 | -0.58 / +0.23 / +0.19 | +1.05 / -2.15 / -0.89 | all | H2 fails |
| rf | -0.01 / +1.00 / +0.25 | +0.20 / +0.17 / -0.19 | +0.40 / -2.14 / -0.59 | all | H2 fails |

Yardstick sd at half-hand size: wo_res1 `0.010-0.011`, wo_res2 `0.008-0.010`, nwce_pp `0.0045-0.0051`.

### G-PRESENT (ZL, 1,000 draws; z against the constrained shuffle)

| Hand | nwce_pp (z, p_holm) | wo_res1 | wo_res2 |
|---|---|---|---|
| 1 | 0.982 (-9.1, 0.019) | 0.0174 (+5.3, 0.019) | 0.0107 (+3.2, 0.024) |
| 2 | 0.968 (-19.3, 0.019) | 0.0238 (+5.6, 0.019) | 0.0083 (+2.0, 0.19) |
| 3 | 0.973 (-18.9, 0.019) | 0.0264 (+7.0, 0.019) | 0.0078 (+2.3, 0.13) |

A p_holm of 0.019 is the floor for 1,000 draws in this family. IT / RF: wo_res1 z `4.5 / 5.4 / 5.7` and
`4.4 / 6.2 / 4.5`, nwce_pp z `-6.8` to `-18.3`, all at the 200-draw floor; wo_res2 is mixed (IT Hand 1 z 1.0).

### G-INT (ZL, Q over hands, 1,000 permutations)

| design | nwce_pp p (Holm) | wo_res1 | wo_res2 | IT p (nwce / wo1 / wo2) | RF p |
|---|---|---|---|---|---|
| Hands 1-3 | 0.003 (0.033) | 0.43 (1.0) | 0.86 (1.0) | 0.005 / 0.49 / 0.38 | 0.005 / 0.36 / 0.63 |
| Currier B, Hand 2 vs 3 | 0.16 (0.80) | 0.53 (1.0) | 0.97 (1.0) | 0.19 / 0.86 / 0.50 | 0.055 / 0.23 / 0.26 |

### R121 per hand (ZL; 1,000 within-stratum page permutations)

| Hand | turns | turn_whole | z | p | p_holm | IT turn_whole (p) | RF turn_whole (p) |
|---|---|---|---|---|---|---|---|
| 1 | 53 | 1.0687 | 3.04 | 0.004 | 0.040 | 1.0736 (0.001) | 1.0827 (0.001) |
| 2 | 20 | 1.0372 | 2.08 | 0.027 | 0.19 | 1.0428 (0.017) | 1.0358 (0.068) |
| 3 | 13 | 1.1308 | 3.35 | 0.001 | 0.019 | 1.1524 (0.001) | 1.1448 (0.001) |

Heterogeneity Q (df 2, parametric): ZL 5.04 (p 0.080, p_holm 0.48), IT 6.45 (p 0.040), RF 6.15 (p 0.046).
AA's joint gate (ratio >= 1.05 and p_holm < 0.01) is now met by no hand.

## Controls (every gate reported; ZL, 30 seeds each)

| Gate | Result |
|---|---|
| PC-PRESENT (Bede, Caesar, Dante, Decameron, encrypted Latin; z(wo_res1) >= 3 in >= 27/30) | **pass**: 30/30 for every control and hand (mean z 6.8-31.8) |
| NC-PRESENT (shuffled Voynich; any \|z\| >= 3 in <= 3/30) | **pass** (0 / 1 / 0) |
| Timm (reference only, no gate) | mean z(wo_res1) 0.2 / 1.1 / 0.9 |
| NC-HAND (G-HAND fails in <= 3/30) | pass in 19 of 21 control x hand cells; **fail**: Dante pseudo-hand 1 (8/30) and pseudo-hand 3 (6/30) |
| NC-INT (p < 0.05 in <= 5/30, per metric) | **fail** on wo_res1 for Bede 16, Caesar 9, Dante 30, Decameron 30, encrypted Latin 12 (Hands 1-3) and Dante 9 (B only); on wo_res2 for Dante 6; on nwce_pp for Bede 7 and Timm 15. All other cells pass, and shuffled Voynich passes everywhere |
| NC-R121 (turn_p < 0.05 in <= 5/30) | pass for the five language texts (0-3/30); **fail** for Timm 30 / 19 / 9 (it copies from the preceding words, which couples consecutive pages, turns and facings alike: mean turn_whole 2.16 / 1.48 / 1.47) |
| INV-R121 (shuffled Voynich identical to Voynich) | **fail**: 0 / 15 / 14 of 30 identical; see the defect below |
| P-HAND C10+ (>= 90% at f = 1.0) | **fail**: 0/30 in every hand |
| P-HAND C10 | pass: 30/30 in every hand |
| P-INT (>= 90% at AA's shift of 0.0054) | **fail**: 0.33 (H1, f 0.4), 0.00 (H2, f 0.2), 0.00 (H3, f 0.2); at f = 1.0: 1.00 / 0.90 / 0.70 |
| P-R121 false positives at q = 0 (<= 5/30) | pass (1/30 each) |
| P-R121 (>= 90% at the q whose median turn_whole reaches 1.0754) | pass for Hand 1 (q 0.16, 100%); **fail** for Hands 2 and 3 (the median never reaches 1.0754: 1.042 and 1.072 at q 0.16; detection 0.90 and 0.57) |

### Two findings about the instruments

1. **At hand size, C10+ is about as wide as its own value.** Shuffling every line of a hand removes 80-90% of
   wo_res1 (Hand 1 `0.0174` to about `0.002`, Hand 3 `0.0264` to about `0.005`), which is about 2 yardstick sd. So
   per-hand level claims on C10+ need either more text than one hand has or a different statistic. The 10-20%
   that survives a full within-line shuffle is line co-occurrence: the constrained null permutes words across the
   whole page.
2. **The R121 function's null depends on word order inside a page (a defect).** `eval_r121_leaf_turn` adds a page
   to its page list again for every leading token until it reaches the page's first word of two or more glyphs
   (it tests `pg not in pg_words`, a defaultdict that only such words fill). Pages that start with one-glyph words
   therefore appear several times in the stratum lists, which changes the permutation null. INV-R121 caught it.
   The observed turn-pair rate is not affected. **Post hoc** (not registered, no verdict weight;
   `posthoc_r121_dedup.py`): with that one line fixed, invariance holds (30/30 identical). ZL Hand 1 becomes
   `1.0793` (p `0.001`), Hand 2 `1.0372` (p `0.027`), Hand 3 `1.1308` (p `0.001`); heterogeneity p is `0.057`
   (IT `0.040`, RF `0.046`). The same defect is in every earlier use of this function (round 150 onward, and AA),
   which should be noted wherever their R121 p-values are quoted.

## Deviations

- The IT / RF interaction permutations are kept outside the cells (`int_robust`, 200 draws as registered).
- The control records on the interaction cells hold the registered 200 control permutations
  (`null_kind control_page_permutation_200`).
- A machine reboot interrupted the control stage, and the shared disk briefly filled up; the run was resumed.
  Before assembly, every job log was validated: complete JSON lines and exactly the registered job sets
  (main 6,499, controls 9,394, power 1,170).
- The post-hoc R121 check is labelled as such and decides nothing.

## Files

`results_aar/eval_aar.json`, `results_aar/posthoc_r121_dedup.json`. The raw job logs are in `results_aar/work/`
(git-ignored; rebuild with `python3 rounds_rerun/RAAr/aar_run.py all`, then `assemble_aar.py`).
