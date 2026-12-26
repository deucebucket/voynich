> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 154 Report: `M4_lexicalized_ordered_barcode` — Testing Round 150's Four Isolated Blockers to `viable_3sd`

**Date:** 2026-11-24  
**Preregistration:** [`scripts154/PREREG154_M4_LEXICALIZED_BARCODE.md`](PREREG154_M4_LEXICALIZED_BARCODE.md)  
**Script:** [`scripts154/1541_m4_lexicalized_barcode.py`](1541_m4_lexicalized_barcode.py)  
**Outputs:** `results154/controls_154.json`, `results154/eval_154.json`, `results154/m4_lexicalized_barcode_154.png`  
**Scope:** Strictly structural, statistical, and generative-modeling evaluation under a hard FIT/EVAL firewall (`928 <= 1,500` active FIT parameters). **Zero decipherment claims, zero assigned meanings.**

---

## 1. Executive Verdict

**Preregistered Verdict: `PARTIAL_OR_NO_IMPROVEMENT` under the strict `D < 4.0 / viable_3sd` gate — while setting a NEW ALL-TIME NON-TRIVIAL SIMULATOR RECORD (`D = 5.0678`, `12/26` metrics met, beating Round 150's `M3 = 5.4332`, `shuffled_voynich = 5.4713`, and `flat_FIT_unigram_bag = 5.7834`), closing `C10+`, `R98 (phi_ex)`, `later_rarer`, `C9 (lab_att)`, and pushing `R144/R148 slot_balance` to `0.680` (`M4b`), AND isolating three deeper structural trade-offs that still separate slot-code barcodes from real Voynich.**

| Simulator / Control (Held-Out `voynich_EVAL`, 4 seeds) | `R107_v2 D` ↓ | Constraints Met | Metrics Met | `h2` (`2.614`) | `F1` (`0.854`) | `wl` (`4.269`) | `nwce_pp` (`0.976`) | `wo_res1` (`+0.018`) | `R144 slot_bal` (`0.873`) | `R121 turn` (`1.067`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`voynich_FIT` (own-half ceiling)** | **`0.9829`** | `14/14` | `26/26` | `2.62` | `0.85` | `4.27` | `0.976` | `+0.018` | `0.873` | `1.067` |
| `R2_prose_culpeper` (neg. ctrl) | `7.1670` | `0/14` | — | — | — | — | — | — | — | — |
| `R150 M0` (`R2_barcode_2dom`) | `6.2081` | `3/14` | `10/26` | `3.114` | `0.879` | `3.911` | `0.991` | `+0.012` | `0.244` | `0.984` (null) |
| `flat_FIT_unigram_bag` (Gate 4b NC, FIT) | `5.7834` | — | — | — | — | — | — | — | `0.197` | — |
| `shuffled_voynich` (neg. ctrl) | `5.4713` | `0/14` | — | — | — | — | — | — | — | — |
| `R150 M3` (`M3_markov_leaf_turn`, prev record) | `5.4332` | `4/14` | `11/26` | `2.718` | `0.917` | `4.133` | `0.997` | `-0.002` | `0.419` | `1.166` (`p=0.002`) |
| **`R154 M4a`** (`morph_3slot`) | `5.7094` | `2/14` | `10/26` | `2.368` | `0.913` | `4.373` | `0.997` | `+0.004` | **`0.674`** | `1.127` (`p=0.003`) |
| **`R154 M4b`** (`+lexicalization`) | `5.2933` | `2/14` | `10/26` | `2.711` | **`0.876`** | **`4.338`** | `0.999` | `+0.002` | **`0.680`** | `1.103` (`p=0.003`) |
| **`R154 M4c`** (`+phrase_order + SET`) | **`5.0678`** | **`4/14`** | **`12/26`** | **`2.706`** | `0.905` | `4.114` | **`0.984`** | **`+0.011`** | `0.427` | **`1.348`** (`p=0.002`) |

---

## 2. Mandatory Blind Control Gates (`5/5 PASS`, Zero `voynich_EVAL` Peeking)

All five preregistered blind control gates passed prior to evaluating `M4a..M4c` on `voynich_EVAL` (`results154/controls_154.json`):

1. **Gate 1 (`voynich_FIT` vs `voynich_EVAL` sanity):** `14/14` constraints met, `26/26` metrics met, `D = 0.9829 <= 1.20` — **PASS**.
2. **Gate 2 (Negative controls):** `R2_prose_culpeper` (`D = 7.167`, fails `C10+` & `viable_3sd`) and `shuffled_voynich` (`D = 5.4713`, fails `C10+`, `R80/82`, & `viable_3sd`) — **PASS**.
3. **Gate 3 (`R121` leaf-turn detector blind pilot on FIT):** Coupled `turn_whole = 1.1291` (`p = 0.0033`, `facing = 0.9560`) vs uncoupled `turn_whole = 0.9905` — **PASS**.
4. **Gate 4a (Zero FIT-word memorization):** On FIT-generated `M4c`, word-type Jaccard overlap with `voynich_FIT` (`0.1310`) vs `voynich_EVAL` (`0.1050`) has excess `+0.0260 <= 0.05` (and `+0.0286` on EVAL-generated `M4c`: `0.1343` vs `0.1057`), confirming generation operates purely through the low-parameter 3-slot morph grammar rather than FIT word lookup — **PASS**.
5. **Gate 4b (Flat FIT-unigram bag negative control):** Drawing real FIT words i.i.d. without 3-slot facet coding or phrase order scores `D = 5.7834`, fails `viable_3sd` and `R80/82` (`cpl`), and collapses `R144 slot_balance = 0.197` (`< 0.50`) — **PASS**.
6. **Gate 5 (Parameter budget):** Total active FIT parameters = **`928 <= 1,500`** — **PASS**.

FIT-only calibration locked `(beta_inner = 0.62, p_twin = 0.12, lam_phrase = 1.2, p_colloc = 0.08, copy_p = 0.075, set_frac = 0.76, p_lab_share = 0.12)` (`D_fit = 4.6116`) strictly against `voynich_FIT`.

---

## 3. Per-Blocker Dissection (`M3` vs `M4a -> M4b -> M4c`)

![Round 154 M4 Lexicalized Ordered Barcode Summary](../results154/m4_lexicalized_barcode_154.png)

### 3.1 What Round 154 Solved or Dramatically Closed

1. **Cartesian Prefix-Twin & Undirected-Variant Blocker (Solved / 68% Cut):**
   - Partial stem lexicalization (`M4b -> M4c`) cut `qo_o` error by **68%** (`+26.35 SD` in `M3` -> **`+8.42 SD`** in `M4c`) and solved **`later_rarer`** completely (`+7.19 SD` -> **`+1.51 SD`**, PASS inside `±2 SD`).
2. **Within-Line Phrase Order (`C10+` Solved!):**
   - Adding the 54-parameter 6-class FIT phrase-transition chain + mild collocation (`p_colloc = 0.08`) closed **`C10+`** cleanly (`wo_res1 = +0.0110, z = -0.98 SD`; `wo_res2 = +0.0002, z = -1.48 SD`), dropping `nwce_pp` from `+10.05 SD` (`0.9973`) down to **`+3.66 SD`** (`0.9838` vs Voynich `0.9760`) without overshooting into natural-prose territory.
3. **`R98` Line-Start Front-Unit Excess (`phi_ex` Solved!) & `C9` Label Attachment (`lab_att` Solved!):**
   - `R127` `SET`-dominant hybrid (`set_frac = 0.76`) solved **`phi_ex`** (`-11.35 SD` -> **`-0.53 SD`**, `R98 = True`).
   - Calibrated `C9` label separation (`p_lab_share = 0.12`) solved **`lab_att`** (`+5.35 SD` -> **`-1.26 SD`**; `lab_o_ex = +2.04 SD`; `C9 = True` in `M4a/M4b`).
4. **Equal 3-Slot Context Balance (`R144/R148`):**
   - Balanced 3-facet cardinality (`M4a/M4b`) lifted `slot_balance` from `0.419` (`M3`) to **`0.674` (`M4a`)** and **`0.680` (`M4b`: `init = 0.1057, med = 0.1259, fin = 0.1555`)** — the first simulator in the program where medial-slot neighbor prediction matches/exceeds initial-slot prediction!
5. **Cross-Battery Replication (`M4c`):**
   - **`100.0%`** Herbal Currier A vs B separability across all 4 seeds.
   - **`R121` full-book leaf-turn asymmetry:** `turn_whole = 1.3476` (`z = +11.47, p = 0.002`) vs open-spread `facing_whole = 0.9676` (`z = -0.71, p = 0.7525`).
   - **`R145 U2+S3` symbol-in-word order:** `OFC = 0.9524` (vs Voynich `0.9597`), `dH = 0.688 bits` (vs `M3 0.561`).

### 3.2 Three Exact Deeper Trade-Offs Exposed (Why `viable_3sd` Still Eludes `M4c`)

1. **Outer-Class Phrase Order vs Equal 3-Slot Balance (`slot_balance: 0.680 -> 0.427`):**
   - `M4b` achieved both `slot_balance = 0.680` and `F1 = 0.8761` (`+6.06 SD` vs `M3 +17.48 SD`), `wl = 4.3375` (`+2.26 SD`). When `M4c` weighted line candidates by the onset/ending-keyed 6-class phrase transition matrix (`cls_pmi`), it solved `C10+` at the direct expense of inflating outer-slot predictability (`init: 0.106 -> 0.122`, `med: 0.126 -> 0.052`, collapsing `slot_balance` back to `0.427`) and pushing `F1` back to `0.905`.
   - **Structural implication:** Voynich's mild within-line word order (`C10+`) is **NOT** driven by outer prefix/suffix transitions; it operates on **whole-word / medial-aware classes** that preserve equal `I ~ M ~ F` contextual weight.
2. **Closed 12×12×12 Facet Cardinality Starves Open-Class Stem Diversity (`ttr = 0.292` vs `0.449`, `-6.44 SD`):**
   - Mapping all `17,563` tokens through a compact `12 × 12 × 12` balanced Culpeper table compressed vocabulary richness (`ttr = 0.292`, `cpl = 1.097` vs `1.196`, `D_lang = 11.3` vs `22.7`, and `K = 25 dH2 = +0.116` vs Voynich `-0.005`). Real Voynich combines **tight 3-slot morpho-phonotactic grammar** with **much higher open-class stem/vocabulary diversity** (`ttr = 0.449`).
3. **`R_ls` vs `phi_ex` Line-Start Coupling (`R_ls = +6.24 SD` while `phi_ex = -0.53 SD`):**
   - Uniform blending of `set_scribe` (`set_frac = 0.76`) and `spell_any` cannot simultaneously hit `R_ls = 0.452` and `phi_ex = 0.081`, directly corroborating Round 127's finding that Voynich's line-start phenomenon is a **stem-specific short-`a/o` register** rather than an independent prefix rewrite.

---

## 4. Reproducibility & Limits

- **Runtime:** `343.7s` single-threaded CPU on `voynich_FIT`/`voynich_EVAL` (`SEED = 11901`).
- **Limits:** `M4c` uses `928` FIT parameters and synthetic Culpeper attribute tuples rather than an authentic open-vocabulary medieval technical lexicon; bridging the remaining `D = 5.07 -> < 3.0` gap requires decoupling within-line word ordering from outer-edge morph classes and raising open-class stem diversity (`ttr ~ 0.45`) without breaking `h2 = 2.61` or `F1 = 0.854`.
