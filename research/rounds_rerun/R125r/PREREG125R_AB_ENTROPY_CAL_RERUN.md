# PREREG125R: edges vs cores, entropy-calibrated, per edge length and with hand held fixed (rule-10 rerun of round 125)

Registered before any rerun statistic is computed on Voynich text. Never edited after results exist;
changes go in `PREREG125R_ADDENDUM_A.md`. Sub-round id `125r`; files in `rounds_rerun/R125r/`; results in
`results125r/`. No decipherment, no meanings: "edge" and "core" are positional substrings of unit sequences.

## 1. What is rerun and why

- Original: `scripts125/PREREG125_AB_ENTROPY_CAL.md`, `scripts125/REPORT125_AB_ENTROPY_CAL.md`,
  `results125/ab_entropy_cal125.json`, `results125/controls_pilot125.json`. Verdict: Currier A vs B `BOTH`
  at L = 1, 2, 3, pooled and herbal (R_cal 0.44 / 1.05 / 1.62 pooled; 0.46 / 1.24 / 2.36 herbal).
- Scope review row `R125`: rerun_what "30 seeds per control; drop the majority rule and report each edge
  length; set the EDGE/CORE cut-offs from a power analysis; 1,000+ permutations; a within-hand contrast".
  Reason: "R_cal runs 0.44 -> 1.62 (herbal 0.46 -> 2.36) with edge length, so the label is set by the
  carving; the planted BOTH control itself reads CORE at L=1".
- Constraint served: **C8** ("Currier A vs B classifies unanimously (12/12) as BOTH").
- Statistic (reused): `scripts125/1251_controls_pilot.py` — `entropy_bits`, the R_cal definition
  `(E_IF / H(IF)) / (E_C / H(C))`, the significance rule `differs(X)` (z >= 3, p_perm < 0.05, Holm over the
  5 components I, F, IF, C, EC on normal and permutation p), `make_r74_dec_for_L` (Round-74 inventory rule,
  thr 0.70, nmin 100), `common84.BlockCounts`, `common84.plant_edges / plant_core / decorate`. The rerun
  wrapper `r125r_lib.analysis` is `calibrated_component_analysis` with every null draw kept and the two
  label cut-offs as parameters; `--selftest` checks that with cut-offs (1/3, 3) and the same seed it returns
  the original function's R_cal, z values and labels.

## 2. Changes asked by the scope review (fixed now)

1. **No majority rule.** Each edge length L = 1, 2, 3 is a separate result. (D74 reported for zl as reference.)
2. **Cut-offs from a power analysis, per L.** Calibration seeds s = 0..29 of the original planted controls
   on Voynich Currier A halves (halves seed 7520 + s; core-plant salt `pc84|s`):
   c_CORE(L) = 95th percentile of R_cal under PC-C (cores respelled, phi 0.5);
   c_EDGE(L) = 5th percentile of R_cal under PC-E (edges respelled).
   Labels at L: EDGE if differs(IF) and (not differs(C) or R_cal >= c_EDGE); CORE if differs(C) and
   (not differs(IF) or R_cal <= c_CORE); BOTH if both differ and c_CORE < R_cal < c_EDGE; NONE otherwise.
   If c_CORE(L) >= c_EDGE(L), length L does not discriminate and is BLIND.
   Gate seeds s = 30..59 (disjoint from calibration): at each L, PC-E -> EDGE, PC-C -> CORE, PC-B -> BOTH,
   each in >= 90% of seeds; NC-AA and NC-BB (unplanted A halves, B halves) -> NONE in >= 90% (FPR <= 0.10).
3. **Permutations:** 2,000 block-label permutations per Voynich cell; 1,000 per control run. Every draw saved.
4. **30 seeds per control** (section 4).
5. **Within-hand contrasts** (section 3).

## 3. Strata, power and Holm

Primary transcription ZL (`illegible="strip"`, identical to corpus 10b), carving glyph, spaces split.
Inventories derived on the pooled Voynich of each transcription (as the original).

| Stratum | Contrast | Blocks | Floor | Role |
|---|---|---|---|---|
| S1 pooled | Currier A vs B | 28 / 21 | < 0.0005 | primary |
| S2 herbal | herbal A vs herbal B (section fixed; hand 1 vs hands 2, 3, 5) | 24 / 8 | < 0.0005 | primary |
| S3 hand 1 | herbal A vs pharmaceutical A (hand and language fixed, section differs) | 24 / 3 | 1/2925 | secondary |
| S4 hand 2 | herbal B vs biological B (hand and language fixed, section differs) | 5 / 5 | 2/252 = 0.008 | secondary (floor-limited) |
| S5 hand 3 stars | stars A vs stars B (hand and section fixed) | 1 / 6 | 1/7 | descriptive (cannot reach 0.05) |
| S6 herbal B scribes | herbal B hand 2 vs hands 3 + 5 (section and language fixed, hand differs) | 5 / 2 | 1/21 | descriptive (cannot reach 0.05) |

Power: the original E_IF and E_C excesses in S1/S2 have z = +8.5 to +24.3 on 32-49 blocks, far above the
90% requirement. S3/S4 have no prior effect; their simulated power is given by a within-stratum planted
control (PC-B planted on stratum halves is not possible with 3 or 5 blocks per side), so S3/S4 are
**secondary**: their labels are reported and used only as the descriptive answer to the hand question,
unless both IF and C pass their own Holm (below), in which case the label is quoted with its floor.

Holm families (empirical p from the permutation draws, component excess JS one-sided):
- Primary: S1, S2 x L = 1, 2, 3 x {IF, C} on ZL = 12 cells.
- Secondary: one family per stratum S3, S4 (6 cells each: L x {IF, C}).
- The label's own differs() keeps the original within-run Holm over 5 components.

Transcriptions (robustness): IT and RF (glyph) for S1-S4; GC (v101, raw units, inventory from GC itself)
exploratory. Replication criterion for a label: the same label at that L in **both** IT and RF.
Carvings other than glyph are not crossed (the edge-length axis is the decomposition axis the scope
review asked about); stated deviation.

## 4. Controls (30 seeds each)

| Control | Built by | Expected | Gate |
|---|---|---|---|
| PC-E, PC-C, PC-B | original plants on Currier A halves (seeds above) | EDGE / CORE / BOTH | >= 90% on gate seeds, each L |
| NC-AA, NC-BB | unplanted A halves / B halves | NONE | FPR <= 0.10, each L |
| PC-B size curve e = 0.05, 0.10, 0.25, 0.50 | edges swapped on a share e of planted-half tokens and core plant phi = e | BOTH rate rises with e | reported (min detectable size), no gate |
| NC-L bede, caesar, dante, decameron, encrypted bede | one text laid over the A/B block skeleton in block order (block-order seed 84 + s, text offset 500 s), Latin endings / Italian endings decomposition (`common84.make_decL`) | NONE | FPR <= 0.10, each |
| PC-LE, PC-LC, PC-LS | original language plants (Bede endings respelled / stems enciphered; Bede vs Caesar), seeds as above, original cut-offs (1/3, 3) | EDGE / CORE / CORE | >= 90%, each |
| timm_generated | lib_r10 Timm generator on the A+B Voynich tokens, seed 8 + s, Voynich inventories | single generator; drift along the manuscript is possible | FPR (label not NONE) <= 0.10 at each L |
| voynich_shuffled | within-page shuffle | block counts unchanged, statistic identical by construction | identity check on one seed (stated now) |

## 5. Decision rules

- Per (stratum, L): label with calibrated cut-offs. A/B claim (S1, S2): **REPLICATES** if every calibrated L
  reads BOTH in S1 and S2 on ZL, IT and RF, all gates passing; **NARROWER** if BOTH holds only at some L or
  some strata (named); **DOES_NOT_REPLICATE** if a calibrated L reads EDGE or CORE in S1 or S2 on ZL with gates
  passing; **BLIND** if a validity gate fails (any NC, any PC gate at that L) — per L.
- The hand question (S3, S4): the labels and IF / C excess per L are reported; "survives within hand" is said
  only for a component whose secondary Holm passes.

## 6. Runtime

One 1,000-permutation run takes about 4-8 s. About 2,500 runs in total: about 1 h on 2-4 workers.

## 7. Deviations

None at registration.
