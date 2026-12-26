> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 171 Report: does the line-break step (C1) exist in Currier A on the collider-immune statistic?

**Issue:** `source issue #634` (lead T1-3, `docs/leads/LEADS_2026-11-28.md`).
**Preregistration:** `scripts171/PREREG171_CURRIER_A_STEP.md`, committed (5881e3b4) before any round-171 number was computed.
**Scripts:** `common171.py` (engine), `1711_controls_power.py` -> `results171/controls_power171.json` (reproduction gate, controls, planted-step power), `1712_run_voynich.py` -> `results171/currier_a_step171.json`, `1713_summary.py` -> `results171/summary171.json`, `1714_linecomp_fixed.py` -> `results171/linecomp171.json`.
**Scope:** numbers against controls only. No decipherment, no meanings.

## Verdict

**`P_STEP_NOT_SHOWN_IN_A__B_SIZED_STEP_EXCLUDED`, with a W step present in A.**

1. **On the collider-immune statistic P, Currier A (Hand 1) shows no step by the preregistered rule in either arm.** Step = in-line excess minus line-break excess. Arm 1 (round-126's exact 90-page junctions): -0.009 bits, 95% interval [-0.069, +0.052]. Arm 2 (all pages, text only): +0.028 [-0.015, +0.071]. Both fail "lower bound above 0".
2. **The instrument is not blind to a B-sized step in A.** A step planted at Currier B's in-line size (0.122 bits) is detected in 95% (Arm 1, 2,972 in-line / 744 break junctions) and 97.5% (Arm 2, 8,359 / 1,319) of 40 seeds, with 0% false positives. So the PASS/FAIL gate of the prereg (power gate at B size) is met, and a step as large as B's (+0.092 to +0.097 in Arm 2) is excluded for A: B minus A is +0.069 +- 0.028 (z +2.4) against B/Hand 2 and +0.051 +- 0.027 (z +1.9) against B/Hand 3.
3. **The instrument IS blind to a step scaled to A's own in-line dependence.** A's in-line P excess is only +0.035 bits (z +10.8 in Arm 2), a third of B's (+0.112 Hand 2, +0.092 Hand 3). A planted step at A's in-line size is detected in only 15% (Arm 1) and 22.5% (Arm 2). The observed Arm 2 step (+0.028) is 79% of A's in-line level, against 86% (B/Hand 2) and 85% (B/Hand 3): A's break sits at its own null (+0.0075, p 0.278) just as B's does. So A is consistent with a closure scaled to its weaker in-line dependence, and also with no closure; this statistic cannot tell them apart. The lead's own gate ("planted step at Currier A's in-line effect size detected in at least 80%") fails: `instrument blind for A` at that size.
4. **The attestation statistic W does show a step in Currier A.** Arm 2 (Hand 1): in-line +0.0346, break -0.0003, step +0.035 [+0.023, +0.047], own-shuffle z +5.3; Arm 1: step +0.022 [+0.009, +0.035] (z +2.4). W step in B is larger in Arm 2 (+0.067, Hand 2; +0.055, Hand 3). So A's line closure has support on W even though P cannot resolve it. This contradicts the lead's premise that W was "flat in-line and zero at breaks pooled"; pooled over A, W in-line is positive (z +3.8 in Arm 1, own permutation test) and zero at breaks.
5. **Currier A Hand 3 (753 tokens, stars, 78 breaks) is BLIND** (power 30% at B size); descriptive only.

Net for the lead's question: C1 on P is *not demonstrated* in Currier A and a B-sized form of it is *ruled out*; the A-sized form is untestable with this statistic. C1 in A rests on W (present) and, from round 126, on G (A break G -0.007).

## 1. Method (statistics reused from round 126)

- **P** = `mi_int` of (penultimate unit of the left word, second unit of the right word) over junctions, minus the mean of the same MI after a within-page permutation of the right-hand words (`_` for words shorter than two units), as in `scripts126/common126.py`.
- **W** = leave-one-page-out attestation of the (left word, right word) pair among ordinary in-line pairs, minus its exact within-page-permutation expectation (per page, trace minus matrix sum over k; verified against a 499-permutation test).
- **Step** = excess(in-line pool) - excess(break pool). Quintiles are pooled (the quintile curve is flat in round 126), which is what gives A its power.
- **Arm 1** = round 126's records rebuilt from `common126.load_or_build_cache` (certain non-joined spaces, BRK). **Arm 2** = text-only extension to every page of `voynich_running` (corpus 10b): in-line = adjacent tokens in one line with certain space, break = last token of a line and first of the next on the same page. Arm 2 is not round 126's page set; it is the lead's "text-only for all pages" arm.
- **Interval.** Prereg said a page-cluster bootstrap with replacement. Tested first and rejected: duplicated pages inflate the plug-in MI above what a within-page permutation null can reproduce (the bootstrap means sat 0.05-0.10 bits off the observed values). Replaced, still before any Voynich result, by **half-sampling of pages without replacement** (600 replicates, 12 null permutations each), interval = observed step +- 1.96 x sd of the half-sample steps (finite-population factor makes that sd the full-sample SE for m = n/2). Half-sample means match the observed values (A: -0.010 vs -0.010 on Arm 1). Deviation from prereg, disclosed here.
- **Rule** (as prereg): STEP if step lower bound > 0 and break excess within its own null (upper-tail p >= 0.05) and in-line excess above its own null (p < 0.05).

## 2. Controls (run before the Voynich numbers; all pass)

| Check | Result |
|---|---|
| Reproduction gate: Arm 1 B in-line P vs round 126 | +0.122 (R126 Q1-Q5 mean +0.123), break -0.050 (R126 -0.048), step +0.172: pass. A in-line +0.029 (R126 mean +0.025), A break +0.038 (R126 +0.039): pass. |
| Shuffled Voynich (within page, seed 20261117), full and 30 A-sized draws | in-line -0.002, break -0.009, step +0.008 [-0.010, +0.025]; 0/30 draws flag a step; in-line p < 0.05 in 0/30. |
| Bede Latin, Dante Italian (poured over the Voynich line skeleton) | no step: Latin step -0.003 [-0.019, +0.013], Italian -0.013 [-0.032, +0.007]; 0/30 A-sized draws flag a step each. In-line P is real (Latin +0.013, Italian +0.065, in-line p < 0.05 in 30/30 draws) and continues across the break. |
| Substitution-encrypted Bede | identical to Bede to every digit: MI is invariant to a unit bijection, so this control adds nothing for P/W (stated, not hidden). |
| Timm-style generated (seed 8) | step -0.003 [-0.023, +0.017]; 0/30 flag. |
| Corrected line-composed controls (`1714`, lines keep their words, line order shuffled within page) | Dante: in-line +0.065, break +0.003, step +0.062, step flagged in 93% of A-sized draws. Bede: in-line +0.013, step +0.014, flagged 0% (in-line P too small, consistent with the A-size blindness). W step flagged in 100% of Bede and Dante draws. |
| Invalid control, disclosed | The `linecomp` in `1711` re-chunked shuffled lines onto the original skeleton, so most breaks still fell inside a source line (all three line-composed rows in `controls_power171.json` show no step for that reason). It is replaced by `1714`; the `1711` rows should be read as a bug, not a result. |
| False-positive rate on unplanted shuffles of the A strata (40 seeds) | P 0.0% (Arm 1), 0.0% (Arm 2 Hand 1), 2.5% (Arm 2 Hand 3); W 2.5% / 0.0% / 0.0%. All <= 10%. |

## 3. Planted-step power (positive control), Currier A strata

Right words shuffled within page (in-line and break separately), dependence planted in the in-line set only (right word redrawn from the B conditional of second unit given penultimate unit; q calibrated to the target), break left unplanted, the same decision rule as the real data, 40 seeds per cell.

| Stratum | n in-line / break | planted in-line P | detected (P rule) |
|---|---:|---|---:|
| Arm 1 Currier A (Hand 1) | 2,972 / 744 | 0.029 (A observed) | 15% |
| | | 0.061 (half B) | 57.5% |
| | | **0.122 (B size)** | **95%** |
| | | 0.171 (B step) | 95% |
| Arm 2 A / Hand 1 | 8,359 / 1,319 | 0.029 | 22.5% |
| | | 0.061 | 95% |
| | | **0.122** (q = 0.92) | **97.5%** |
| | | 0.171 (q capped at 1.0, achieved 0.138) | 97.5% |
| Arm 2 A / Hand 3 | 611 / 78 | 0.122 (q capped at 1.0, achieved 0.098) | 30% (BLIND) |
| Arm 2 A pooled (Hand 1 + 3) | 8,970 / 1,397 | 0.122 | 90% |

W plant (pair redrawn from a real in-line pair of another page): Arm 1 A detects a B-size W excess (+0.017) in 70% (below 80%: the W gate fails in Arm 1), Arm 2 A/Hand 1 in 85%; at twice B size 97.5% / 95%.

## 4. Voynich, per stratum (Arm 2 = text-only all pages; Arm 1 = round 126 junctions)

Excess in bits (P) or rate (W); step interval from half-sampling; "shuf z" = observed step against 40 own-shuffle steps.

| Arm | Stratum | n in-line / break | in-line P (z) | break P (p) | step P [95%] | shuf z | W step [95%] | P verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Currier A (Hand 1) | 2,972 / 744 | +0.029 (+4.9) | +0.038 (0.022) | -0.009 [-0.069, +0.052] | -0.3 | +0.022 [+0.009, +0.035] | NO_STEP_POWERED at B size; blind at A size |
| 1 | Currier B | 2,492 / 407 | +0.122 (+18.4) | -0.050 (0.982) | +0.172 [+0.101, +0.243] | +8.0 | +0.009 [-0.006, +0.023] | STEP |
| 1 | B / Hand 2 | 1,776 / 291 | +0.142 | -0.053 | +0.195 [+0.095, +0.295] | +6.1 | +0.004 | STEP |
| 1 | B / Hand 3 | 536 / 89 | +0.133 | -0.097 | +0.230 [+0.094, +0.366] | +2.6 | +0.023 [+0.018, +0.027] | STEP |
| 1 | B / Hand 5 | 180 / 27 | n/a | n/a | n/a | | | fewer than 30 breaks |
| 2 | A, Hand 1 | 8,359 / 1,319 | +0.035 (+10.8) | +0.0075 (0.278) | +0.028 [-0.015, +0.071] | +2.1 | +0.035 [+0.023, +0.047] | NO_STEP_POWERED at B size; blind at A size |
| 2 | A, Hand 3 | 611 / 78 | +0.039 (+1.9) | +0.157 (0.022) | -0.117 [-0.346, +0.111] | -1.8 | +0.022 [+0.000, +0.044] | BLIND |
| 2 | A pooled (1+3) | 8,970 / 1,397 | +0.036 (+11.4) | +0.012 (0.178) | +0.025 [-0.011, +0.060] | +2.3 | +0.034 [+0.022, +0.047] | NO_STEP_POWERED at B size |
| 2 | B pooled | 19,072 / 2,374 | +0.095 (+73.2) | +0.003 (0.324) | +0.092 [+0.071, +0.113] | +13.6 | +0.059 [+0.050, +0.067] | STEP |
| 2 | B / Hand 2 | 8,880 / 1,162 | +0.112 (+42.6) | +0.015 (0.118) | +0.097 [+0.061, +0.132] | +8.1 | +0.067 [+0.055, +0.078] | STEP |
| 2 | B / Hand 3 | 9,059 / 1,072 | +0.092 (+39.1) | +0.014 (0.098) | +0.078 [+0.048, +0.109] | +5.9 | +0.055 [+0.041, +0.068] | STEP |

B reproduces its step on the text-only arm (the instrument sees the certified fact), at about half the Arm 1 size because Arm 1's B break is -0.050 below its null (a 407-junction sample), whereas Arm 2's B break is at its null.

Currier A is Hand 1 on all 90 round-126 pages; A/Hand 3 exists only in the full text (the 753-token star section). No A hand other than 1 and 3 occurs.

**A vs B step difference (P, normal approximation from the half-sample SEs):** Arm 1 +0.180 +- 0.048 (z +3.8); Arm 2 Hand 1 vs Hand 2 +0.069 +- 0.028 (z +2.4); vs Hand 3 +0.051 +- 0.027 (z +1.9); pooled A vs pooled B +0.068 +- 0.021 (z +3.2). **Same for W:** A's W step is smaller than B's in Arm 2 (B/Hand 2 minus A +0.032 +- 0.009, z +3.7) and not larger in Arm 1 (z -1.4).

## 5. Limits and what is open

- **P cannot decide the A-sized step.** A's in-line dependence is 0.035 bits; the planted-step detection at that size is 15-22.5%. A proportional step (79% of in-line) is the observed point estimate. Sharper evidence needs a statistic with more power at A's effect size (the line-composed Dante control shows P detects a +0.062 step in 93% of draws, so the instrument works once in-line dependence is about twice A's), or more A text (not available).
- **Arm disagreement on A's break.** Arm 1's A break P is +0.038 (p 0.022, so "break within its own null" fails); Arm 2's A break is +0.0075 (p 0.278). Arm 1's 744 break junctions are a 66-page subset; the larger text-only arm is the better estimate. Both arms agree that the step interval contains 0.
- **W gate.** Arm 1 W power at B size is 70% (<80%), so Arm 1 W is not authoritative for nulls; its positive A result stands (a positive does not need power) and Arm 2 (W power 85% at B size) agrees. Arm 1 B's W step is not detected (+0.009) while Arm 2 B's is +0.059, which also shows Arm 1 W was underpowered.
- **Correlation of the two statistics is not tested.** P and W are different views of the same junctions; the report does not claim they are independent evidence.
- **The anchored drawing-gap arm was not run** (round 126: fewer than 30 anchored junctions); G at A was not rerun.
- **Substitution-encrypted control is identical to Latin by construction** for these statistics.
- **Deviations from prereg:** interval by half-sampling instead of with-replacement bootstrap (reason above, decided before any Voynich result); invalid `1711` line-composed control superseded by `1714`.
