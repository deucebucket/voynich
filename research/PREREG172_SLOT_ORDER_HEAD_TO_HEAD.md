# Preregistration: Round 172, which slot carries within-line word order (issue #637, lead T1-6)

Locked 2026-11-28, before any new Voynich number in this round. The only numbers computed before this file are the reproductions of the three earlier rounds' own published numbers with their own scripts (section 1). They change nothing below.

No meanings, no decipherment. "Slot" means a positional substring of an EVA unit sequence.

## 0. The question

Three rounds give three answers.

| Round | Answer | Statistic | Slot boundaries | Carving | Null |
|---|---|---|---|---|---|
| 144 (Arm 2) | all three slots equal (atomic: init +0.151, med +0.142, fin +0.144) | held-out ridge cosine gain predicting a word *type's* left+right neighbour PPMI profile (SVD 24) from slot features, each slot alone over a length-only baseline | init = first char + first bigram; fin = last char + last bigram; med = bag of interior chars. Raw EVA chars or atomic regex. Slots overlap (a 2-unit word is identified by both its init and fin bigram) | `data/eva_words.jsonl` paragraph lines, words with `?`/`*` dropped, one flat stream: neighbours cross line, paragraph and page ends | stratified permutation of type labels (length bin x frequency tertile): tests whether slots predict context at all, not order |
| 154 / 157a | order is "NOT driven by outer prefix/suffix transitions" | no direct statistic: inferred because simulator M4c (outer-keyed phrase order) scored R144 slot_balance 0.427 against M4b 0.680, and R157a M5a (medial-class order) 0.690 | R144 instrument on simulator output | simulator text on the R107 skeleton | none for the inference; R157a reports slot_balance sd 0.17-0.23 per arm |
| 159 (A3) | outer slots dominate (pre lag-1 z +50.5, core +16.4) | same-slot MI of adjacent tokens (pre_i;pre_i+1 etc.), lag 1 and 2, excess over within-line shuffle; X = excess / class entropy | `split_natural_3slot` (scripts154) on 10b units; disjoint slots; each slot reduced to top-10 + OTHER | 10b `voynich_running`, pairs within line, `brk` respected | within-line token shuffle (1,000) |

## 1. Reproductions (done before this file; reported, not re-decided)

- R159 A3, rerun with `1591_faceted_tags.axis3` and its own rng sequence: all six (slot, lag) MI and z values match the published file exactly (pre lag-1 MI 0.06426, z +50.54; core 0.02414, z +16.41; suf 0.05856, z +21.12).
- R144 Arm 2, rerun with `144_controls.eval_positional_semantics` and its seeds 300-303: all four Voynich rows match to 4 decimals (atomic 0.1507 / 0.1418 / 0.1443).
- R154 and R157a: their whole scripts are rerun by `scripts172/1720_repro_r154_r157a.py` with only the output folder redirected (`results172/repro154`, `results172/repro157a`). Match is judged on the slot_balance values of M4b, M4c (R154) and M5a-M5c (R157a); results are reported whatever they are.

## 2. Diagnostics of the earlier definitions (new numbers, criteria fixed here)

- **DX-144-ORDER.** R144's own instrument and its own loader, applied to the same tokens shuffled within line (30 seeds) and within page (30 seeds), `n_perm = 50` (the z is not used). If the mean within-line-shuffled gains keep >= 80% of the real gain in each of init, med and fin, R144's equal-weight result is called **ORDER_BLIND** (it does not measure within-line word order). Also run on corpus 10b units (unflattened by line ends ignored; same instrument), real and 30 within-line shuffles.
- **DX-144-PC.** R144's instrument on the planted corpora of section 4 (PC-PRE, PC-CORE, PC-SUF at p = 0.10, 10 seeds each). Reported: whether the planted slot's gain rises above the other two. Descriptive.
- **DX-159-NORM.** The head-to-head is run with R159's statistic exactly (diagonal cells only, raw z) next to the per-bit primary, so the effect of the normalisation is shown on the same data.

## 3. Head-to-head (primary)

- **Corpus:** 10b `voynich_running` (35,070 tokens). Pairs (i, i+d) only within a line with no `brk` in (i, i+d] (the lib10 / R159 adjacency rule).
- **Splitter:** `split_natural_3slot` imported from `scripts154/1541_m4_lexicalized_barcode.py` (not reimplemented).
- **Classes:** each slot reduced to its corpus-own top-10 values + OTHER (K = 11), as R159.
- **Cells:** for every ordered slot pair (a, b) in {pre, core, suf}^2 and lag d in {1, 2}: MI(a_i ; b_i+d) in bits.
- **Null:** within-line token shuffle (whole words move, so within-word slot correlations are kept). 200 seeds for Voynich, 30 for every control run. Reported per cell: null mean, sd, z, ratio.
- **Excess and calibration:** E[a,b,d] = MI - null mean. Per bit: X[a,b,d] = E / sqrt(H_a H_b), H = class entropy of the slot (so the diagonal is R159's X).
- **Slot ablation.** Ablating slot s (shuffling s alone within line) sends every cell that involves s to its null. Its per-bit contribution is therefore A_s(d) = sum of X[a,b,d] over the five cells with a = s or b = s. Literal ablation (shuffle slot s alone, 30 seeds) is run once on pooled Voynich to confirm the identity (descriptive).
- **Differences:** D_pre = A_pre - A_core, D_suf = A_suf - A_core. 95% interval from 200 page-block bootstraps within section (R159 scheme: resample pages within section, 20 within-line null shuffles per bootstrap replicate).
- **Signal gate:** total T(d) = sum of the 9 X cells must exceed its within-line null with z >= 3; otherwise the verdict is **NO_ORDER**.
- **Verdict at each lag:**
  - **OUTER(pre)** / **OUTER(suf)**: at least one of D_pre, D_suf has a lower bound > 0 and neither has an upper bound < 0. The named slot is the larger of A_pre and A_suf.
  - **CORE**: both D_pre and D_suf have upper bound < 0.
  - **BALANCED**: neither interval excludes 0.
  - **MIXED**: one interval above 0 and the other below 0.
- **Primary verdict:** pooled Voynich at lag 1. Lag 2 is secondary.
- **Per hand:** the same procedure inside Hands 1, 2 and 3 (pairs only within the hand's own lines; classes recomputed in the hand). Hands 4 and 5 descriptive. Currier A and B reported.
- **Sensitivity (reported, not decisive):** (i) R144-like boundaries "edge1": pre = first unit, core = interior units, suf = last unit (1-unit word -> suf; 2-unit word -> pre + suf); (ii) K = 21; (iii) raw-bit version (E instead of X) and R159's diagonal-only raw z.

## 4. Controls (run and written before the Voynich head-to-head is read)

**Positive controls, one per slot (gating).** Base: 10b Voynich shuffled within line (seeded; no within-line order). Plant in slot s only: going left to right inside each line, for each token whose pair with the previous token is valid, with probability p replace its slot-s value by the previous token's (already planted) slot-s value; rebuild the word as pre + core + suf and re-split with the same splitter. Levels: p = 0.10 (strong, about R159's Voynich pre X) and p = 0.05 (weak, about R159's core X). Splitter recovery of the planted value is reported.

- **PC-PRE, PC-CORE, PC-SUF at p = 0.10, 30 seeds each:** the verdict must name the planted slot (OUTER(pre), CORE, OUTER(suf) respectively) in >= 27/30 seeds. All three must pass, or the head-to-head is **INSTRUMENT_FAIL** and no Voynich verdict is quoted.
- **At p = 0.05, 30 seeds each:** power reported. If any slot is below 24/30, the Voynich verdict carries the note "not powered at the weak level for slot s".
- **PC-ALL (all three slots planted independently at p = 0.10), 10 seeds:** descriptive.
- **R159's PC-FACET-TAG and PC-WEAK** (imported `synthetic_corpus`, 10 seeds each): descriptive; both plant a prefix carry, so OUTER(pre) is expected.
- **Per-hand power:** PC-PRE / PC-CORE / PC-SUF at p = 0.10, 10 seeds each, inside Hands 1, 2, 3. A hand's verdict is quoted only if all three plants are attributed in >= 8/10 there; otherwise "hand underpowered".
- **edge1 sensitivity:** the same three plants at p = 0.10, 10 seeds each, under edge1.

**Negative controls (gating).**
- **NC-LINE:** 10b Voynich shuffled within line, 30 seeds: verdict NO_ORDER or BALANCED in >= 28/30.
- **NC-PAGE:** within-page shuffled Voynich, 30 seeds: same requirement.

**Standard controls (reported, checked before Voynich).** latin_bede, latin_caesar, italian_dante, italian_prose (lib10 pseudo segmentation: the Voynich line skeleton), substitution-encrypted Bede (`substitution_encrypt` seed 1), Timm-style generated (`scripts23/sf23/nulls.timm_tokens` on the 10b skeleton, seed 8), Gerard 1633 (R159's `prose_stream`), within-page shuffled Voynich (above). Expectation, from R159's raw z: natural prose comes out CORE. This is a stated expectation, not a gate: the per-bit calibration on a Voynich-tuned splitter has never been run on letters. If prose is not CORE, the report says so and drops any "reverse of prose" wording, while the slot attribution stands on the positive controls.

## 5. Reconciliation statements (decided by the numbers above)

- **R144:** if DX-144-ORDER is ORDER_BLIND, R144's equal weights describe neighbour-context (type distribution) predictability, not within-line order, and do not compete with R159 or the head-to-head.
- **R154/157a:** their claim is an inference from simulator slot_balance values whose own sd is 0.17-0.23. It is contradicted if the primary verdict is OUTER and supported if it is CORE.
- **R159:** confirmed if the primary per-bit verdict is OUTER (either slot); "entropy artefact" if per-bit is BALANCED or CORE while raw z ranks outer first.

## 6. Seeds and outputs

Seeds: Voynich null 172000+; bootstrap 172500+; PC base shuffle and plant seeds 1720000 + 1000·slot + seed; NC 1730000+. Script `scripts172/1722_head_to_head.py`; outputs `results172/controls_172.json` (written first) and `results172/eval_172.json`; diagnostics `results172/diag_172.json` from `scripts172/1723_diagnostics.py`. Thresholds above are fixed; any deviation is reported as such in the report.
