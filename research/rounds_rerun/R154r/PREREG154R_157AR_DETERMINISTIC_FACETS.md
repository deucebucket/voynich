# PREREG 154r / 157ar: rounds 154 and 157a rerun with a deterministic facet hash (issue #684)

Two sub-rounds, one runner. Ids `154r` (round 154, M4 simulator) and `157ar` (round 157a, M5 simulator). Files:
`rounds_rerun/R154r/` (this prereg, runner, assembler, 154r report), `rounds_rerun/R157ar/` (157ar report); results
`results154r/`, `results157ar/` (round keys `154r`, `157ar`). Written 2026-11-29 before any 154r / 157ar run.
scripts154, scripts157, results154, results157 are not edited.

## 1. What is rerun and why

- `scripts154/1541_m4_lexicalized_barcode._balanced_facet_keys` builds its facet parity bits from `hash(str) % 2`,
  which Python salts per process. Every run of round 154 (M4) and round 157 / 157a (M5, which imports it) therefore
  built a different simulator. Round 172 reran both scripts unchanged: M4b -> M4c `slot_balance` 0.680 -> 0.427
  published, reruns 0.640 -> 0.864, 0.442 -> 0.735, 0.660 -> 0.577; M4c D 5.068 published, reruns 4.871 / 4.388 /
  4.801; round 157a verdict NULL_NO_IMPROVEMENT published, PARTIAL_IMPROVEMENT on rerun.
- Scope-review rows (`ALL_ROUNDS_SCOPE_REVIEW.tsv`): 154 "Replace hash(str) with a fixed hash (hashlib) in
  _balanced_facet_keys, then 30+ seeds, per-seed D, several splits"; 157a "Same fix as R154 (deterministic facet
  hash), then 30+ seeds and several splits; no gate on slot_balance".
- Fix: `rounds_rerun/r154_r157a/facet_keys_fixed.patch(M4)` (stable_bit, BLAKE2b) applied to the imported module
  object, which round 157's code also uses. Everything else (tables, generators, battery, `eval_against_target`,
  `eval_r144_r145_r148`, grids, verdict rules) is the original code, imported. A determinism check (same job under
  PYTHONHASHSEED 0 and 1 gives byte-identical generated text and identical battery / slot_balance) is run and its
  result is written into the results file before the main runs start.
- The parity bit a facet tag gets is a fixed but arbitrary choice. The published runs were, in effect, draws over
  that choice; the deterministic hash fixes one draw. A robustness arm (section 3) measures how much the bit
  assignment itself moves the results.

## 2. Design

- Splits: S0 = the published canonical split (`R119.build_equal_token_bifolium_split(seed=11901)`); S1, S2 = round
  168's genuinely random (section x Currier)-stratified bifolium splits (`scripts168/common168.build_random_stratified_split`,
  seeds 154001, 154002). Three splits, because each costs about 1.3 h of CPU at 30 seeds (one generation + battery +
  cross battery about 80 s on the shared machine).
- Yardstick: R119's published `sd_half` (what both rounds used). The EVAL target is the battery of the split's own
  EVAL half (on S0 that is the published target).
- Per split, as in the originals: gates (G1 FIT-vs-EVAL sanity; R121 gate 3 PC / NC on FIT synthetic texts, with
  the original and the fixed (`lib_r10.leafturn`, issue #738) R121 function; flat-bag negative control on 30 draws
  instead of 1 / 3, slot_balance each); the FIT grid (round 154's 6 configurations, round 157's 8) and the locked
  configuration (minimum D_fit) chosen on FIT only; then every arm (M4a, M4b, M4c; M5a, M5b, M5c) on EVAL with
  generator seeds `SEED + 6000 + 13 s` (M4) and `SEED + 7000 + 13 s` (M5), s = 0..29 (s = 0..3 are the published
  seeds). Round 157a keeps its hard-coded `R154_LOCK` base (as published).
- Per generated text: battery, per-seed D, constraints met, `slot_balance` (`eval_r144_r145_r148`, metric seed 1545
  for M4 and 1575 for M5, as published).
- Full-book R121 for M4c and M5c: 5 seeds per split (fit + eval generation interleaved in page order as published),
  with both R121 functions, 500 permutations as published.

## 3. Robustness arm: facet bit assignment

On S0 only, four alternative fixed assignments `stable_bit("salt<j>", tag)`, j = 1..4, x 10 seeds for M4b, M4c and M5c.
Reported as the between-assignment spread of the arm means (descriptive).

## 4. Outputs and how the verdicts are restated

- Per arm and split: per-seed D (30 values), D of the mean vector over seeds 0-3 (the published construction),
  D of the mean vector over all 30, and the distribution of the 4-seed mean-vector D over 1,000 random 4-seed subsets
  (seeded); slot_balance per seed (mean, sd, 2.5 / 97.5 percentiles). D of a mean vector falls as more seeds are
  averaged, so 4-seed and 30-seed values are reported separately and only like is compared with like.
- The M4b -> M4c slot_balance step (round 154's argument): mean difference over the 30 paired seeds per split with a
  sign-flip permutation p (10,000 flips) and a bootstrap 95% interval.
- Verdicts: round 154's and round 157a's own rules (code imported), evaluated (a) with the published construction
  (seeds 0-3) and (b) as the fraction of 1,000 random 4-seed subsets that give each verdict, per split. For 157a's
  `M4C_D` the primary value is 154r's same-split M4c D (same construction); the published constant 5.0678 is also
  reported.
- Outcome wording: a published verdict is **REPRODUCED** if the deterministic rerun gives it on S0 with the published
  construction AND it is the majority verdict over 4-seed subsets on every split; **NOT REPRODUCED** if the S0
  published-construction verdict differs; **UNSTABLE** otherwise (say on which splits / what fraction). Any quoted
  number from rounds 154 / 157a that falls outside the rerun's 95% range over seeds is marked not reproducible.
- Gates are reported per split; a failed gate makes that split's simulator comparison BLIND, as in the originals.

## 5. Not done (stated deviations)

- No new controls beyond the originals' (shuffled Voynich and Culpeper prose from round 150, flat bag, R121 PC / NC):
  these rounds score simulators against the Voynich battery; the seven-control set does not apply to a simulator
  comparison. No Holm family: there are no new p-values on Voynich text.
- The "record D" framing is not restated as a record; the rerun reports distributions only.

## 6. Runtime

About 4-5 h on 4 workers at nice 10 (load-dependent). Jobs are logged to `results154r/work/*.jsonl` (git-ignored) and
resume after an interruption.
