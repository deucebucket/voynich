# PREREG134R: section omnibus contrast with hand held fixed (rule-10 rerun of round 134 / 77b)

Registered before any rerun statistic is computed on Voynich text. Never edited after results exist;
changes go in `PREREG134R_ADDENDUM_A.md`. Sub-round id `134r`; files in `rounds_rerun/R134r/`; results in
`results134r/` (the ledger reads only `results*/`). No decipherment, no meanings: numbers against controls.

## 1. What is rerun and why

- Original: `scripts134/PREREG134_SECTION_OMNIBUS.md`, `scripts134/REPORT134_SECTION_OMNIBUS.md`,
  `results77b/voynich_omnibus77b.json`, `results77b/controls_pilot77b.json`. Verdict there:
  `SECTION_CONTENT_OR_REGISTER_DIFFERS` (all 3 large-cell pairs at N = 5000 pass Holm at b = 1 and b = 2;
  herbal_A|herbal_B at N = 1000).
- Scope review (`var/reviews/rounds/ALL_ROUNDS_SCOPE_REVIEW.tsv`, rows `77b (R134)` and `R134`): rerun_what
  "R>=2000 permutations, plant controls on >=30 independent streams, v101/RF transcription,
  within-Currier/hand-matched pairs, plants of realistic size (0.25 vocab/form shifts)" and "2,000+
  permutations; 30 seeds per control; make NC-VHALF a gate; within-hand pairs only (hand 2 herbal B vs
  biological B, hand 3 herbal B vs stars B); second transcription". Reason: "p_holm 0.0060 is the floor of
  R=500 with 3 pairs; controls from single stream each; stars_B only 6 bifolia = 3 blocks at b=2;
  herbal_A|stars_B confounded with Currier A/B", "herbal A = hand 1, biological B = hand 2, stars B = hand 3".
- Constraint served: **C8** (section/register contrasts certified at bifolium-block scale). Key question of
  this rerun: **once scribal hand is held fixed, does a section contrast survive?**
- Statistic (reused, not reimplemented): `scripts134/common134.py` — `cell_metrics_vec`,
  `unit_metrics_table`, `studentized_hotelling` (ridge 0.10 as in the code), `common77.block_perm_labels`,
  `d_win = 6`, `min_neff = 250`, the 9 metrics of `common77.metrics`. The rerun driver
  `rounds_rerun/R134r/r134r_lib.py::omnibus` repeats `common134.analyze_omnibus` step for step but keeps
  every null draw; a self-test (`--selftest`) checks that it returns the same `T`, `z_M` and `p_emp` as
  `analyze_omnibus` for the same seed before any run is used.
- Hypothesis is not the owner's (no quote).

## 2. Data, strata and the structural floors (computed before registration; no statistic involved)

Units: bifolium blocks (ZL `$Q$B`), manuscript order of lib10 corpus 10b, cell = majority section x Currier
(`common77.voynich_units` rule; `rounds_rerun/c8_shared/c8.py::units`, which reproduces
`voynich_units` exactly on ZL with `illegible="strip"`). Within-hand units split each bifolium by hand
(hand is page-level). Only the two cells of a pair enter a within-hand permutation.

| Arm | Hand | Pair | Units | Tokens (zl) | Distinct labelings b=1 / b=2 | Exact floor b=1 / b=2 |
|---|---|---|---|---|---|---|
| H2 | 2 | herbal_B vs biological_B | 5 + 5 (order AAAAABBBBB) | 2,361 / 6,820 | 252 / 41 | 2/252 = 0.008 / 2/41 = 0.049 |
| H1 | 1 | herbal_A vs pharmaceutical_A | 24 + 3 | 8,244 / 2,339 | 2,918 / 222 | 0.0003 / 0.0045 |
| H3a | 3 | stars_B vs herbal_B | 6 + 1 | 10,429 / 535 | 7 / 3 | not computable (a one-unit cell has no within-cell covariance; every null draw is degenerate) |
| H3b | 3 | stars_A vs stars_B | 1 + 6 | 798 / 10,429 | 7 / 3 | not computable (same) |

(The statistic is symmetric in the two labels, so with equal group sizes the observed labelling and its
complement give the same value: floor 2 / labelings.) IT and RF give the same unit counts and orders.

Hand 2's herbal_B units all precede its biological_B units in manuscript order, so at b = 1 a hand-2
contrast cannot be told apart from writing-order drift, and b = 2 (the drift check) has a floor of 0.049.

## 3. Cells, power and the Holm family

Primary transcription ZL (`illegible="strip"`, identical to corpus 10b), carving glyph, spaces split,
running view. R = 2,000 block permutations per Voynich cell, every draw saved.

**Primary family (Holm over 9 cells, empirical p):**
- `H2-b1`: hand 2 herbal_B|biological_B, N = 1000, b = 1 (the hand-fixed test).
- Pooled replication of the original claim (hand-confounded): N = 5000, b = 1 and b = 2, pairs
  herbal_A|stars_B, biological_B|herbal_A, biological_B|stars_B (6 cells); N = 1000, b = 1 and b = 2,
  herbal_A|herbal_B (2 cells). Pooled units are all 51 bifolia, as in the original.

Holm is step-down, so H2-b1 (floor 0.008) can pass only if it is not the smallest p of the family that
fails; this is stated now and not changed.

**Power (rule 10, 90% target, one-sided alpha 0.05).** `lib_r10.power.n_for_power_from_pilot` with the
original effects:
- H2: pilot = original biological_B|herbal_B (N1000 b1) z = 3.76 on 12 units -> n = 8 units needed; 10
  available -> powered.
- H1: pilot = original herbal_A|pharmaceutical_A (N1000 b1, cells identical to hand 1) z = 2.16 on 27 units
  -> n = 50 units needed; 27 available (power about 0.70) -> **H1 is labelled descriptive in advance.**
- Pooled pairs: original z 3.2 to 6.8 on 51 units -> powered.
- Simulated power from the planted curves (section 4) is reported next to these.

**Descriptive (outside the family, reported with p_emp and floor):** H2-b2 (floor 0.049); H1 b = 1 and
b = 2 (underpowered); H3a and H3b at bifolium scale (not computable, reported as such); and a
**page-unit sensitivity arm** (pages as units, R = 1,000, N = 500, b = 1) for H1, H2, H3a, H3b — liberal
(pages of one bifolium are not independent), exploratory, never graded.

**Transcriptions (preregistered robustness):** IT (Takahashi) and RF, glyph carving, for all 9 primary
cells. Replication criterion: same sign of z_M and p_emp < 0.05 in **both** IT and RF. GC (v101), CD and FG
are left out: the `prefix` and `mg` metrics and the f1 model are defined on EVA glyph units
(prefix set {s, d, t, o, sh}, line-final m/g), CD covers 41% of lines. Carvings and space policies are
not crossed (same reason; the scope review did not ask for them). Stated deviation from the template.

## 4. Controls (each on >= 30 independent seeds, R_det = 200 permutations per seed)

Configurations: `H2` (pair herbal_B|biological_B, hand-2 units, N = 1000, b = 1) and `POOL-b1`,
`POOL-b2` (pair herbal_A|stars_B, 51 bifolia, N = 5000, b = 1 / b = 2, the original pilot pair).
Detection for every control run: p_emp < 0.05 for the tested pair.

| Control | Built by | Expected | Gate |
|---|---|---|---|
| PC-LE e (e = 0.05, 0.10, 0.25, 0.50, 1.00) | `common134.make_single_table_stream(seed, plant_cell, drop_prob=e)`; target cell herbal_B (H2) / stars_B (POOL). e = 1.0 and 0.5 are the original 4X and 2X | detection rises with e | e = 1.00 and e = 0.50: rate >= 0.90 (method validity) |
| PC-VOC e (e = 0.05, 0.10, 0.25) | same stream; a share e of target-cell tokens replaced by the same-position token of an independent single-table stream (own grille table): a vocabulary/form shift | detection rises with e | e = 0.25: rate >= 0.90 (power gate; needed only for a DOES_NOT_REPLICATE call) |
| effect 0 (NC-SINGLE-TABLE) | unplanted single-table stream | no contrast | false-positive rate <= 0.10 |
| NC-TIMM-SKELETON | original timm_mode stream | no contrast | FPR <= 0.10 |
| latin_bede, latin_caesar, italian_dante, italian_prose | `lib_r10` `lay_on_skeleton` with page-order seed 13410000 + s (cells from the Voynich page each text page sits on) | page order random w.r.t. cells: no contrast | FPR <= 0.10, each |
| latin_encrypted | Bede (seed as above) under the lib_r10 key (seed 1) | as Bede | FPR <= 0.10 |
| timm_generated | `lib_r10` Timm generator on the Voynich tokens, seed 8 + s | single generator; drift possible | FPR <= 0.10 |
| voynich_shuffled | within-page shuffle, seed 20261117 + s | keeps page vocabularies (most of what the 9 metrics see): should reproduce the Voynich decision | diagnostic only (stated now): reported, not a validity gate |
| NC-VHALF | contiguous halves (by tokens, `1341_controls_pilot.halves_units`) of herbal_A (h1), herbal_B (h2), biological_B (h2), stars_B (h3); also pooled biological_B, stars_B; N = 1000, b = 1 and b = 2, R = 2,000 | no contrast | **gate**: p_emp >= 0.05 per cell and b. Floors: 5- and 6-unit cells have floor >= 0.10, so their gate cannot fail and is uninformative (said now). A failing cell makes every pair with that cell BLIND |

The plant streams are generated for the whole manuscript skeleton and regrouped into hand units by page.

## 5. Decision rules (GateSet; no k-of-n, no best run; every run reported)

- **Hand-fixed (H2-b1):** REPLICATES-within-hand if p_holm < 0.05, IT and RF criterion holds, and every
  H2 validity gate passes (all NC FPR gates, PC-LE 1.0 / 0.5, NC-VHALF). DOES_NOT_REPLICATE if p_holm >= 0.05
  with the H2 power gate (PC-VOC 0.25) passing. BLIND otherwise.
- **Pooled:** REPLICATES if all 8 pooled cells pass Holm and IT/RF, with POOL gates passing; NARROWER if only
  some cells pass (named); DOES_NOT_REPLICATE if none pass with the POOL power gate passing; BLIND if a POOL
  validity gate fails.
- **Round verdict:** REPLICATES if pooled and H2 both replicate; NARROWER if pooled replicates and H2 does
  not (or is blind) — then the C8 wording must say the contrast is certified only hand-confounded; BLIND
  if pooled is blind; DOES_NOT_REPLICATE if pooled does not replicate.
- Wording: a hand-2 result is "herbal vs biological within hand 2, at b = 1, not separable from writing
  order" whatever its sign.

## 6. Runtime

Measured cost of one pair evaluation 0.04-0.09 s. About 300,000 control evaluations plus about 60,000
Voynich evaluations: about 2 h on 2-4 worker processes (nice 10; at most 4 workers, shared CPU).

## 7. Deviations

None at registration.
