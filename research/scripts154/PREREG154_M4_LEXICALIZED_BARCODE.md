> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 154 Preregistration: `M4_lexicalized_ordered_barcode` — Testing the Four Isolated Blockers to `viable_3sd`

**Date:** 2026-11-24  
**Branch:** `round-154-m4-lexicalized-barcode`  
**Parent rounds:** Round 119 (`R107_v2`), Round 144 (equal 3-slot context), Round 145 (`U1+S1/U2+S3`), Round 148 (Proposals J & K), Round 150 (Proposal L — `M3_markov_leaf_turn`, current simulator record `D = 5.4332`).  
**Scope & Ethics:** Purely structural, statistical, and generative-modeling test. **Zero decipherment claims, zero assigned meanings, zero translations.**

---

## 1. Scientific Question

Round 150 (`M3_markov_leaf_turn`) achieved a new non-trivial simulator record (`D = 5.4332`, beating `shuffled_voynich = 5.4713`) and simultaneously reproduced `C1`, `R80/82` (`cpl = 1.208`), `SPEC (4/4)`, `R106`, `100%` Herbal A/B split, matching `C/I/G` stroke shares, and `R121` leaf-turn (`r->v`) vs facing-spread (`v->r`) asymmetry (`turn = 1.166, p = 0.002` vs `facing = 0.986, p = 0.707`).

Crucially, Round 150 isolated **four exact remaining structural blockers** separating `M3` from full `viable_3sd` parity (`|z| <= 3.0` on all 14 core constraints of `R107_v2`) and `R144/R148` equal 3-slot context balance:

1. **Boundary over-regularization vs internal stereotypy (`F1 +17.5 SD`, `h2 +3.8 SD`, `wl -4.5 SD`, `D_lang -7.9 SD`):** `M3`'s rigid 1-unit prefix + arbitrary middle + 1-unit suffix restricted closing hooks to word-final positions only (`F1 = 0.917` vs Voynich `0.854`), while failing to capture multi-unit internal morphs (`aiin`, `edy`, `qo`, `ok`, `ot`, `ol`, `or`).
2. **Cartesian prefix-twin over-pairing (`qo_o +26.3 SD`, `ch_sh +9.6 SD`, `later_rarer +7.2 SD`):** `M3` emitted every attribute tuple as a `4 × 3 × 4` Cartesian cross-product of prefix/core/suffix bags, forcing almost every core to appear with both `qo-` and `o-` (`0.899` vs `0.517`) and both `ch` and `sh` (`0.491` vs `0.226`).
3. **Flat within-line word order (`nwce_pp +10.1 SD`, `wo_res1 -2.8 SD`) + under-calibrated `R127` `SET` line-start & `C9` label separation (`R_ls -7.2 SD`, `phi_ex -11.3 SD`, `lab_att +5.3 SD`):** `M3` had zero within-line word-class ordering and under-weighted `R127`'s `SET` line-start register (`set_frac = 0.45`).
4. **Unequal 3-slot facet entropy (`R144/R148 slot_balance = 0.419` vs Voynich `0.873`):** `M3` mapped high-cardinality `(organ, symptom)` pairs into the middle slot while mapping low-cardinality `humoral` and `prep` facets into outer slots, starving medial-slot context prediction.

**Preregistered Hypothesis:** Adding four physically grounded, low-parameter FIT-only mechanisms onto `M3` — (A) natural 3-slot FIT morpho-phonotactic templates with balanced 3-facet cardinality (`M4a`), (B) partial stem lexicalization with symmetric variant ordering (`M4b`), and (C) a 54-parameter 6-class within-line phrase-transition chain plus `R127` `SET`-dominant edge & `C9` label separation (`M4c`) — while staying strictly within `<= 1,500` FIT parameters and zero `voynich_EVAL` peeking, will substantially lower `D` below Round 150's record (`5.4332`) and test whether a structured faceted barcode can cross **`D < 3.5` / `viable_3sd = True`**.

---

## 2. Strict FIT/EVAL Firewall & Parameter Budget

- Uses Round 119's exact canonical equal-token stratified bifolium split (`SEED = 11901`: `voynich_FIT = 17,507` tokens, `voynich_EVAL = 17,563` tokens) and 30-split `sd_half`.
- **Every** morph inventory (`Pre`, `Core`, `Suf`), within-word unit bigram table (`bi_logp`), 6-class phrase transition matrix (`36` params) + 3-bin position prior (`18` params), edge calibration (`L107.calib()`), and hyperparameter selection is learned **strictly on `voynich_FIT`**.
- **Strict parameter cap:** Total active FIT parameters MUST be **`<= 1,500`** (audited programmatically before evaluation).
- **4-Step Locked Ablation Ladder on `voynich_EVAL` (`4` seeds each):**
  1. `M3_baseline`: Round 150 record reference (`D = 5.4332`, reloaded/verified).
  2. `M4a_morph_3slot`: Natural FIT 3-slot morpho-phonotactic templates + balanced 3-facet cardinality (`humoral_group`, `organ_category`, `prep_category`) + FIT-calibrated C4 mid-line `m/g`.
  3. `M4b_plus_lexicalization`: `M4a` + partial stem lexicalization (1 canonical form per concept tuple + calibrated morphological twin rate `p_twin` instead of Cartesian cross-product) + symmetric undirected leaf/neighbor variant emission.
  4. `M4c_plus_phrase_order`: `M4b` + 54-parameter 6-class within-line phrase transition chain & mild canonical facet collocation + `R127` `SET`-dominant line-start register & FIT-calibrated `C9` label sharing.

---

## 3. Mandatory Blind Control Gates (ALL Must Pass Before Touching `voynich_EVAL`)

1. **Gate 1 — `voynich_FIT` vs `voynich_EVAL` Sanity:** `>= 13/14` constraints met and `D <= 1.20`.
2. **Gate 2 — Negative Controls (`R2_prose_culpeper`, `shuffled_voynich`):** Both must fail `viable_3sd` and `C10+`.
3. **Gate 3 — `R121` Leaf-Turn Detector Blind Pilot on FIT:** Coupled `turn_whole > 1.05, turn_p <= 0.02`; uncoupled `|turn_whole - 1.0| < 0.05`.
4. **Gate 4 — Anti-Memorization & Flat-Bag Necessity Control:**
   - **Gate 4a (Zero FIT-Word Memorization):** Type-level Jaccard overlap between `M4c` (run on FIT skeleton) and `voynich_FIT` must NOT exceed its Jaccard overlap with `voynich_EVAL` by more than `+0.05` (`J(M4c, FIT) - J(M4c, EVAL) <= 0.05`), proving `M4c` generates via its low-parameter 3-slot morph grammar rather than memorizing FIT strings.
   - **Gate 4b (Flat Unigram Bag Negative Control):** Drawing real FIT words i.i.d. without 3-slot facet coding or phrase order must fail `viable_3sd`, `C10+`, and `R80/82` (`cpl`).
5. **Gate 5 — Parameter Budget:** Active FIT parameters `<= 1,500`.

---

## 4. Preregistered Decision Criteria on `voynich_EVAL`

- **`VIABLE_3SD_BREAKTHROUGH`:** `M4c` passes `viable_3sd = True` (`max |z| <= 3.0` on core constraints or `D < 2.5`), clears `>= 10/14` constraints, beats `M3` (`D < 5.4332`), reproduces `R121` leaf-turn (`turn > 1.05, p <= 0.02`, facing null), and lifts `R144/R148 slot_balance >= 0.65`.
- **`MAJOR_STRUCTURAL_CONVERGENCE`:** `M4c` strictly beats `M3` (`D < 4.0`, `>= 8/14` constraints met, monotonic improvement over `M4a -> M4b -> M4c`, `R121` PASS, `slot_balance > M3`), while isolating any remaining structural gap to `viable_3sd`.
- **`PARTIAL_OR_NO_IMPROVEMENT`:** `M4c` fails to drop below `D = 4.0` or does not improve monotonically over `M3`.
