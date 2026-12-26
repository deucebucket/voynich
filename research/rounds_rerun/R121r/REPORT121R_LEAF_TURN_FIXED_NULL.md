# Report 121r: R121 leaf-turn coupling with an order-independent permutation null (issue #738)

Prereg `rounds_rerun/R121r/PREREG121R_LEAF_TURN_FIXED_NULL.md` (PR #745, merged before any evaluation) and
`ADDENDUM121R_A.md` (PR #751, written after the control stage and before the power stage, assembly and verdicts).
Results `results121r/eval_121r.json` (lib_r10 schema, every permutation draw saved), `results121r/r170_leafturn_fixed.json`,
`results121r/r150_regen.json`. Fixed detector `lib_r10/leafturn.py` (tests `lib_r10/tests/test_leafturn.py`).
Scripts `rounds_rerun/R121r/`. No reading, meaning or decipherment is claimed; everything is numbers against controls.

## Verdict

**Full book: REPLICATES.** With the page list deduplicated, same-leaf page turns (`fNr -> fNv`) carry more
whole-page vocabulary overlap than within-stratum page permutations give, and open facing spreads do not:

- ZL: `turn_whole 1.0741`, z `5.29`, p `0.0002` (5,000 permutations, p_holm `0.0008`); `facing_whole 0.991`, p `0.65`.
- IT `1.0759` (p `0.0005`), RF `1.0805` (p `0.0005`); facings `0.986` / `0.999`.
- Every control gate passes: the within-page shuffled Voynich gives the identical value in 30/30 seeds (full book and
  every hand); the five language controls give turn_p < 0.05 in 0-3 of 30; the Timm generator, which copies from the
  preceding words, is coupled on turns and facings alike (30/30 each, ratios 2.29 / 2.43); planted coupling is
  detected in 1/30 at q = 0, 27/30 at q = 0.08 and 30/30 at q = 0.16 (median planted ratio 1.079).

**Per hand: present in Hand 1; Hands 2 and 3 are descriptive** (their power gate failed, as the prereg anticipated):

| Hand | turns | fixed ratio (p, p_holm) | IT | RF | power at q 0.16 |
|---|---|---|---|---|---|
| 1 | 53 | `1.0797` (`0.0005`, `0.0015`) | `1.0741` (`0.0005`) | `1.0834` (`0.0005`) | 30/30 (gate passes) |
| 2 | 20 | `1.0370` (`0.022`, `0.022`) | `1.0427` (`0.013`) | `1.0358` (`0.061`) | 27/30, but the median planted ratio never reaches 1.0754 (1.043): gate fails |
| 3 | 13 | `1.1301` (`0.0005`, `0.0015`) | `1.1520` (`0.0005`) | `1.1442` (`0.0005`) | 17/30 (median 1.062): gate fails |

Heterogeneity over hands (Cochran Q, parametric; descriptive): ZL `5.81` (p `0.055`), IT `6.56` (p `0.038`), RF `6.27`
(p `0.043`). With Hands 2 and 3 underpowered this cannot be read as a hand difference.

**What changed against the defective function.** Only one ZL page is duplicated in the old page list (`f5v`, two
extra entries; IT and RF have none), so only the full-book and Hand 1 cells move, and they move up:

| Use | Old (scripts150 function) | New (fixed) |
|---|---|---|
| R150 / R154 `voynich_full_r121` (lib10 10b, 300 perms, seed 1500) | `1.0666`, z `4.49`, p `0.0033` | `1.0736`, z `5.26`, p `0.0033` (5,000 perms: `1.0734`, p `0.0002`) |
| ZL full book (lib_r10, 5,000 perms) | `1.0666`, z `4.24` | `1.0741`, z `5.29` |
| AAr Hand 1 (1,000 perms; AA `1.0655` at 300) | `1.0687`, p_holm `0.040` | `1.0793` |
| ZL Hand 1 (2,000 perms) | `1.0677`, p `0.0035` | `1.0797`, p `0.0005` |
| Hands 2 and 3, all IT and RF cells | unchanged | unchanged |
| INV (shuffled Voynich identical; full / H1 / H2 / H3) | 0 / 0 / 15 / 14 of 30 | 30 / 30 / 30 / 30 |

The defect cost power rather than creating the effect: the duplicated page widened the null and lowered the ratio.
No R121-based claim falls because of it.

## Uses restated (issue #738)

- **U1 R150 / R154 Voynich full-book value:** `1.0666 -> 1.0736` (table above).
- **U2 round 121's own statistic:** not affected. `scripts121/1211_controls_pilot.load_voynich_pages_and_meta` gives
  206 unique pages and duplicate-free strata (checked; `eval_121r.json` `u2_r121_own_code`). Its `turn_whole 1.0754`
  (line-based whole-page statistic, 92 turns, 5,000 permutations) stands as published.
- **U3 round 150's simulator values** and **U5 round 170 Arm B:** sections below.
- **U4 rounds 154 / 157 / 157a:** restated in reruns 154r / 157ar (issue #684), which run both functions on every
  regenerated simulator text.
- **U6 AAr's R121 arm:** Hand 1 `1.0687` (p_holm `0.040`) becomes `1.0793` (p_holm here `0.0015`); Hands 2 and 3
  unchanged. AAr's INV-R121 failure is resolved. Its NC-R121 Timm failure was not a defect: Timm couples consecutive
  pages by construction; here it is the TIMM-REF reference and behaves as stated in advance.
- **U8 R161 Proposal T and Wave 6 Z:** they call the scripts150 function on simulator / control texts; not rerun (no
  convergence or ledger claim rests on their R121 values). The defect acts only on pages whose first running tokens
  are one-glyph words.

## U3: round 150's simulator values (regenerated with round 150's own code)

`r150_regen.py` regenerates the texts with round 150's canonical split, FIT tables, generator and published locked
configuration; the original function reproduces every published value exactly, so the comparison is clean:

| R150 value | published = original rerun | fixed |
|---|---|---|
| Gate 3 PC (coupled synthetic) | `1.0752`, p `0.0033` | `1.0752`, p `0.0033` (no duplicated page) |
| Gate 3 NC (uncoupled synthetic) | `0.9942`, p `0.7076` | `0.9942` |
| M3 full-codex check | `1.1662`, p `0.002` | `1.1622`, p `0.002` |
| Voynich full book (`voynich_full_r121`) | `1.0666`, p `0.0033` | `1.0736`, p `0.0033` |

Round 150's gate 3 and its M3 reading are unchanged.

## U5: round 170 Arm B (leaf-turn per hand), rerun with the deduplicated page table

`r170_fixed.py` imports `scripts170/1702_leafturn.py` unchanged and replaces only `page_data` (which also feeds its
`permute_within` control builder); seeds, permutation counts and plants are round 170's. The original-page-table run
reproduces round 170's published real-text values exactly (H1 `1.0657`, H2 `1.0382`, H3 `1.1214`, pooled `1.0642`).

| | round 170 published | fixed |
|---|---|---|
| Hands 1 / 2 / 3 ratio (p) | `1.066` (`0.005`) / `1.038` (`0.016`) / `1.121` (`0.0005`) | `1.079` (`0.0005`) / `1.038` (`0.020`) / `1.120` (`0.0005`) |
| pooled (stratified) | `1.064`, p `0.0005` | `1.072`, p `0.0005` |
| p_Q, verdict | `0.096`, PRESENT_HOMOGENEOUS | `0.069`, PRESENT_HOMOGENEOUS |
| NC-LT pooled false positives (gate <= 3/30) | 0/30 | 0/30 (pass) |
| PC-POOLED-MIX unstratified / stratified (gates >= 24, <= 3) | 30 / 0 | 30 / 0 (pass) |
| PC-LT-ONE heterogeneous (gate >= 24) | 0/30 | 0/30 (fail) |
| PC-LT-ALL homogeneous (gate >= 24) | 13/30 | 9/30 (fail) |
| dose ladder q 0.5 / 0.8: ONE pooled p<0.01; ALL p_Q<=0.05 | 2 and 8 / 30; 30/30 at both | 6 and 13 / 30; 30/30 at both |

Round 170's Arm B conclusion is unchanged: leaf-turn coupling is present in every hand's direction (now Hand 1 at
p `0.0005`), and whether its strength differs between hands stays BLIND (the strength statistic calls an equal plant
heterogeneous at higher doses and misses a one-hand plant).

## Controls (ZL, 30 seeds each, 1,000 permutations)

| Control | full book turn_p < 0.05 | facing_p < 0.05 | mean turn ratio | per hand turn_p < 0.05 (H1 / H2 / H3) |
|---|---|---|---|---|
| Bede | 3 | 0 | 1.007 | 0 / 1 / 2 |
| Caesar | 1 | 1 | 0.998 | 1 / 3 / 1 |
| Dante | 0 | 0 | 0.997 | 0 / 3 / 0 |
| Decameron | 1 | 2 | 1.003 | 0 / 1 / 6 |
| encrypted Latin | 3 | 0 | 1.007 | 0 / 1 / 2 |
| Timm (reference, coupled by construction) | 30 | 30 | 2.288 | 30 / 30 / 24 |
| shuffled Voynich (INV) | identical 30/30 | | 1.0744 | identical 30 / 30 / 30 |

Encrypted Latin equals Bede on every number because a letter substitution preserves exact and one-edit word matches.
Decameron on the Hand 3 skeleton (6/30) is above 5/30; per-hand language rates are reported, not gated.

## Power (planted coupling, ZL, 30 seeds per q; detection = turn_p < 0.05)

| q | full book | Hand 1 | Hand 2 | Hand 3 |
|---|---|---|---|---|
| 0 | 1/30 | 0/30 | 1/30 | 1/30 |
| 0.005 | 0/30 | 1/30 | 2/30 | 2/30 |
| 0.01 | 4/30 | 2/30 | 3/30 | 1/30 |
| 0.02 | 8/30 | 3/30 | 2/30 | 1/30 |
| 0.04 | 12/30 | 9/30 | 6/30 | 2/30 |
| 0.08 | 27/30 | 24/30 | 9/30 | 7/30 |
| 0.16 | 30/30 (median ratio 1.079) | 30/30 (1.089) | 27/30 (1.043) | 17/30 (1.062) |

## Grade and constraint impact

The R121 leaf-turn finding keeps its grade; the full-book value under a valid null is slightly stronger than the
published R150 value. `hypotheses/convergence.md` C11 gets a dated note. Per hand: Hand 1 is Holm-significant under a
valid null; Hands 2 and 3 cannot be tested at hand size (AAr's conclusion stands). Issue #738 is resolved by this
sub-round together with 154r / 157ar (U4).
