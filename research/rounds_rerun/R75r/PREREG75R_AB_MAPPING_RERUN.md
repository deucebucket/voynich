# PREREG75R: Currier A/B rewrite mapping at full scope (rule-10 rerun of round 75)

Registered before any rerun statistic is computed on Voynich text. Never edited after results exist;
changes go in `PREREG75R_ADDENDUM_A.md`. Sub-round id `75r`; files in `rounds_rerun/R75r/`; results in
`results75r/`. No decipherment, no meanings: words are glyph strings.

## 1. What is rerun and why

- Original: `scripts75/PREREG75_AB_MAPPING.md`, `scripts75/REPORT75_AB_MAPPING.md`, `results75/ab_mapping.json`.
  Verdict: "SEPARATE VOCABULARIES FAVORED" — the context tests P3 (neighbours) and P4 (line position) fail
  in pooled and herbal strata although 8 learned edge rules raise held-out coverage (G +0.095).
- Scope review row `75`: rerun_what "1000 label permutations (not 100); >=30 seeds per planted control;
  richer rule families (internal substitutions, >8 rules); v101 and RF transcription"; recommended label
  "no <=8-rule edge rewrite found". Reason: "G +0.095 z 6.5 against only 100 label perms; Delta-rho z 0.90
  on 53 pairs; rules Jaccard 0.33 across splits; verdict label overreaches".
- Constraint served: **C8** ("no context-preserving rewrite with 8 or fewer edge rules links A and B").
- Statistic (reused): `scripts75/common75.py` — `voynich` data rule, `split_blocks` (seed 75), `learn`,
  `apply_rules`, `evaluate` (G, Delta-rho, C_nb, C_pos, partner pools, partner null 1,000 draws), `recovered`,
  `relayer`, `shuffle_within_page`; and `scripts75/750_run.py` text builders (`latin_medieval`,
  `italian_respell`, `pcv_tokens`, `english_words`, `substitution`). The rerun reads tokens from lib_r10.

## 2. Rule families

- **E8** (primary, the original): k = 8 edge rules (prefix/suffix, a 1-3 units, b 0-3 units), greedy
  coverage learning exactly as `common75.learn`.
- **E16**: the same learner with k = 16 (more rules).
- **X16**: edge rules plus **internal substitutions** (a 1-2 units -> b 0-2 units, applied to every
  occurrence strictly inside the word, after the edge rules), k = 16, candidates = the 400 original edge
  candidates + the 200 best-supported internal candidates (pairs of top-300 types sharing >= 1 start unit
  and >= 1 end unit). Learner `r75r_lib.learn_x` = `common75.learn` with a generalised rule index; a
  self-test checks that with internal candidates removed it returns `common75.learn`'s rules exactly.

## 3. Strata, nulls, tests

- Primary transcription ZL (`illegible="strip"`, identical to corpus 10b; the original numbers must
  reproduce). Strata: **pooled** (A vs B) and **herbal** (herbal A vs herbal B; section fixed, hand 1 vs
  hands 2, 3, 5), FIT/HO split by block exactly as the original.
- **Hand held fixed:** the only A/B cell with one hand and one section is hand 3 stars (A: 1 block, 798
  tokens; B: 6 blocks). Too small to learn rules; as in the original, the pooled-FIT rules are applied and
  G, C_nb, C_pos with the partner null reported. **Descriptive** (a label permutation has 7 labelings).
- Nulls: **1,000 block-label permutations** (P1 G, P2 Delta-rho; A/B labels permuted over blocks, rules
  re-learned each draw); partner null 1,000 draws (P3 C_nb, P4 C_pos); within-page shuffle null **200
  seeds** (seeds 7900+) for C_nb and C_pos. Every draw saved.
- Tests per (family, transcription): P1-P4 x pooled, herbal = 8 tests, Holm over the 8 on **empirical**
  p-values (the original used normal-tail p; stated deviation). P3/P4 pass only if Holm rejects on the
  partner null **and** the within-page shuffle condition holds: shuffle z >= 2 and shuffle p_emp < 0.05
  (the original's "above all 30" was p < 1/31).
- Power: the context tests' positive control is the planted curve below (90% target at the original
  plant). Pooled has 53 mapped pairs, herbal 23 (original); PC-Vh certifies herbal power.

## 4. Transcriptions

IT and RF (EVA, glyph) and GC (v101, raw characters) for family E8 (pooled, herbal; label permutations,
shuffle null, partner null). Replication criterion for "no context-preserving rewrite": P3 and P4 fail
in pooled and herbal in **each** of IT and RF (GC exploratory: different alphabet, rules learned on its
own glyphs). CD (41% coverage) and FG are left out. Carvings are not crossed (the scope review asked
for rule families and transcriptions); stated deviation.

## 5. Controls (30 seeds each; detection runs use 30 within-page shuffle seeds each)

| Control | Seeds vary | Expected | Gate |
|---|---|---|---|
| PC-V (cipher on Currier A halves, 4 edge rules) | A-half split seed 7520 + s | recovered (>= 3 of 4 rules, the original detection rule), G > 0, P3 and P4 context pass | detection >= 0.90 (E8) |
| PC-Vh (same, herbal A) | same | same | >= 0.90 (E8) |
| PC-L (Bede, classical vs medieval spelling) | A text offset 1,000 s; B offset 30,000 + 500 s | 2/2 edge rules, G > 0, P3 pass | >= 0.90 (E8) |
| PC-I (Decameron respelled) | A offset 300 s; B offset 30,000 + 300 s | >= 2/3 rules, G > 0, P3 pass | >= 0.90 (E8) |
| PC-V diffuse, e = 0.05, 0.10, 0.25, 0.50 | the PC-V rules applied to a hash-selected share e of word types (`lib_r10.fixhash`) | context detection (P3 pass) rises with e | reported curve (sizes below 10% included), no gate |
| PC-Vi (internal) | A halves; internal o -> a and k -> t | recovered by X16 (both rules, <= 1 unit context), P3 pass | >= 0.90 (X16) |
| NC-U (English Caesar on A vs Decameron on B) | offsets 500 s | no context pass | P3 FPR <= 0.10 and P4 FPR <= 0.10 (E8) |
| NC-T (Timm generator run twice, seeds 7600 + s / 7700 + s) | s = 0..29 | no context pass (seeds with no eligible pair count as not detected; their number is reported) | P3 FPR <= 0.10 and P4 FPR <= 0.10 (E8) |
| NC-R Bede vs Dante; NC-R2 Bede vs Caesar (Latin); S-enc Bede vs encrypted Bede | offsets as PC-L | references (related or same text): no expectation fixed; reported | none (references, as in the original) |
| voynich_shuffled | within-page shuffle, 200 seeds | is the own-shuffle null of P3/P4 | (null) |

The five standard controls enter as: Bede (PC-L, NC-R, NC-R2, S-enc), Caesar (NC-R2), Dante (NC-R),
Decameron (PC-I, NC-U), substitution-encrypted Latin (S-enc), Timm (NC-T), shuffled Voynich (shuffle null).

## 6. Decision rules (GateSet; every run reported)

- **REPLICATES** ("no context-preserving edge or internal rewrite links A and B"): all validity gates pass,
  and P3 and P4 fail in pooled and herbal for E8, E16 and X16 on ZL and for E8 on IT and RF.
- **NARROWER**: P3/P4 fail for E8 but pass in a richer family or a transcription (named).
- **DOES_NOT_REPLICATE**: P3 (or P4) passes for E8 on ZL with gates passing.
- **BLIND**: a validity gate fails (PC-V, PC-Vh, PC-L, PC-I, NC-U, NC-T; PC-Vi for the X16 family only).
- The verdict is about edge/internal rewrites that keep word context; it does not rule out a relation
  between A and B through another mechanism (as the original said).

## 7. Runtime

One label-permutation draw takes about 1-2 s (E8), more for E16/X16; one context detection run about 14 s.
About 2 h on 2-4 workers.

## 8. Deviations

None at registration.
