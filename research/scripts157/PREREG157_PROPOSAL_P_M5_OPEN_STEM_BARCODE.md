> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Preregistration: Round 157, Proposal P (Wave 5b)

**The M5 simulator: open stems, medial-aware word order, and an ordered "barcode" (slot-code generator)**

Locked 2026-11-26 before any M5 output was generated or scored. The source is Gemini's Proposal P in `PREREG_OWNER_IDEAS_WAVE5_TEST_PROPOSALS.docx` (Drive). This round builds on Round 154 (`scripts154/`), whose M4c set the simulator record at D = 5.0678.

This round is generative modelling only. It makes no claims about meaning or decipherment. "Facet", "concept" and "stem" are names for parts of the generator, not readings of the text.

## Question

Can a slot-code generator with at most 1,500 FIT parameters get under D = 4.0 on the held-out `voynich_EVAL` half? Round 154 identified three trade-offs that held M4c back. Can M5 resolve all three at once?

1. **Word order vs. slot balance.** M4c steered word order by outer word classes (onset and ending), which fixed C10+ but dropped slot_balance from 0.680 to 0.427.
2. **Closed vocabulary.** The 12×12×12 closed palette kept type-token ratio (ttr) at 0.292; Voynich is 0.449.
3. **The two line-start measures.** A uniform SET/SPELL blend could not get R_ls (0.452) and phi_ex (0.081) right together.

## Infrastructure (unchanged from Round 154, imported)

These pieces are imported from Rounds 107, 119, 150 and 154, not reimplemented:
- the R119 equal-token FIT/EVAL bifolium split (seed 11901);
- the R107_v2 battery with 14 constraints and 26 metrics, plus `R119.eval_against_target` and `sd_half`;
- R150's R121 leaf-turn detector and its R144/R145/R148 cross-battery;
- R154's `split_natural_3slot`, FIT morph tables, leaf/page catalogues, symmetric vertical coupling, label slot-code, and E2/C4 and C9 edges.

## Mechanisms (ablation ladder; each rung adds to the previous one)

- **M5a: medial-class word order.** Round 154's 6-class word role (onset and ending) is replaced in the phrase-transition PMI by a medial class.
  - Each of the 60 most frequent FIT cores (the middle slot of `split_natural_3slot`; if a word has no core, its suffix is used) is assigned to one of 6 classes. The assignment is k-means (seed 157, 50 iterations) on that core's FIT next-word core-class profile, built over the top-20 cores plus "other". Unlisted cores go to class 5.
  - Parameters: 60 for the mapping, 36 for transitions, 18 for position.
  - Everything else is M4c.
- **M5b: open stem bank.** For each balanced core facet f2 and Currier domain, cores come from a Pitman–Yor (Chinese restaurant) bank with parameters θ and d. A new core is minted by a FIT core-internal unit-bigram Markov chain (core bigrams with count ≥ 4, plus FIT core-length probabilities for lengths 0–6). No FIT word is copied.
  - Concept entries draw their 3 core candidates from the bank.
  - Each token, with probability `p_open`, also replaces its core with a fresh bank draw for the same facet.
- **M5c: stem-specific line-start register.** The SET/SPELL blend at line start (`apply_edges_m4` E1) is replaced as follows:
  - The FIT register R is the up-to-12 bare word types (≤ 3 units, first unit not in PFX4 = s/d/t/y, not starting with `l`). Each must have FIT line-start count ≥ 15 and a line-start/mid-line share ratio > 1.2, and is weighted by its excess. Round 127 named `ain`, `or`, `aiin` and `ol` as examples; the list is whatever FIT gives.
  - On each eligible line-start word (R98 `eligible`):
    - with probability `q_reg`, the word is replaced by a draw from R;
    - a line-start word starting with `l` is resampled from R with probability `q_l`;
    - then R98 `spell_any` (FIT-calibrated) is applied with its rates scaled by `s_spell`.
  - SET is not used in M5c.

## FIT-only calibration

M5c is calibrated on a fixed grid of 8 configurations against `voynich_FIT` only. The lowest D_fit is locked, with seed 15799.

| Parameter | Values tried |
|---|---|
| `lam_phrase` | 1.0, 1.2 |
| `p_colloc` | 0.08 |
| (θ, d) | (8, 0.5), (20, 0.6) |
| `p_open` | 0.15, 0.30 |
| `q_reg` | 0.25, 0.40 |
| `q_l` | 0.5 |
| `s_spell` | 0.6, 1.0 |

The 8 configurations are a fixed Latin-square subset, listed in the script. All other knobs are R154's locked values: β 0.62, p_twin 0.12, copy_p 0.075, p_lab_share 0.12.

M5a and M5b use the locked values for their own components. M5a and M5b keep R154's `set_frac` 0.76; M5c replaces it.

## Mandatory blind controls (all must pass before `voynich_EVAL` is generated or scored)

1. **Gate 1, PC-OWN-HALF.** `voynich_FIT` against `voynich_EVAL` meets ≥ 13/14 constraints with D ≤ 1.20. This is the R154 criterion; R154 observed 14/14 and D 0.983.
2. **Gate 2, NC-PROSE and NC-SHUF.** These are R150's certified controls on the same split: Culpeper prose (D 7.17) and shuffled Voynich (D 5.47). Both must fail C10+ and viable_3sd.
3. **Gate 3, NC-ZERO-MEMORIZATION.** On FIT-generated M5c, the word-type Jaccard with FIT minus the Jaccard with EVAL must be ≤ +0.05.
4. **Gate 3b, R121 detector pilot (as R154).** Coupled M5c on FIT gives turn > 1.05 with p ≤ 0.02; uncoupled gives |turn − 1| < 0.05.
5. **Gate 4, NC-FLAT-UNIGRAM.** A flat FIT word bag fails viable_3sd and cpl (R80/82), and has slot_balance < 0.50.
6. **Gate 5, parameter budget.** Active FIT parameters ≤ 1,500.

## Evaluation

Each rung (M5a, M5b, M5c) is scored on `voynich_EVAL` with 4 seeds, using a mean battery vector, as in R154. Also reported:
- R144/R148 slot_balance and R145 order-from-content (seed-0 run);
- the R121 full-book leaf-turn result for M5c, interleaved in true page order;
- mean Herbal Currier A/B separability.

**Blockers (fixed now):**
- **B1:** slot_balance ≥ 0.65 **and** C10+ met in the same arm.
- **B2:** |z_ttr| ≤ 3.
- **B3:** |z_R_ls| ≤ 3 **and** |z_phi_ex| ≤ 3.

## Verdict (judged on M5c)

- **STRONG_BREAKTHROUGH:** all four hold: D < 4.0, B1, B2 and B3.
- **PARTIAL_IMPROVEMENT:** all three hold: D < 5.0678, at least 2 of B1–B3 closed, and no regression. No regression means R121 full-book turn > 1.05 with p ≤ 0.02 and facing p > 0.05, and mean Herbal A/B separability ≥ 0.99.
- **NULL_NO_IMPROVEMENT:** anything else. This includes the case where closing one blocker pushes h2, F1 or slot_balance outside ±3 SD or below 0.65.

Per-rung numbers are reported for every arm whatever the verdict.

## What a null rules out (and doesn't)

A null rules out these M5 mechanisms (medial-class order, a Pitman–Yor open stem bank, a FIT line-start stem register) within this budget and this R154 frame. It does not rule out higher-order lexicalized slot systems or architectures that are not barcodes.

## Files

- `scripts157/1571_m5_open_stem_barcode.py`
- outputs: `results157/controls_157.json` (written before EVAL), `results157/eval_157.json`
- report: `scripts157/REPORT157_PROPOSAL_P_M5.md`
