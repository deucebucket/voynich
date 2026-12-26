> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 150 — Wave-4 Proposal L: Markov-Coupled `R2_barcode_2dom` Stress Test (`viable_3sd` & Multi-Battery Convergence)

- **Date:** 2026-11-24
- **Preregistration:** [PREREG150_PROPOSAL_L_MARKOV_BARCODE.md](PREREG150_PROPOSAL_L_MARKOV_BARCODE.md) (`PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx`, Wave-4 Proposal L)
- **Script:** [1501_proposal_l_markov_barcode.py](1501_proposal_l_markov_barcode.py)
- **Results & Figure:** `results150/controls_150.json`, `results150/eval_150.json`, `results150/proposal_l_ablation_150.png`
- **Strict Scope:** Purely structural, distributional, and codicological generative modeling on `corpus10b` under a strict `FIT` (`17,581` tokens) / `EVAL` (`17,489` tokens) bifolium firewall (`993` active FIT parameters, `<= 1,500`). Zero decipherment claims, zero assigned meanings.

---

## Executive Verdict: **`PARTIAL_OR_NO_IMPROVEMENT` (Under Preregistered `D < 3.5` / `viable_3sd` Gate) — New Non-Trivial Simulator Record (`D = 5.4332`, Beating `M0` `6.2081` & `shuffled` `5.4713`) While Isolating Four Exact Remaining Structural Blockers**

Adding four physically verified dossier mechanisms to Round 119's Rank `#1` simulator (`R2_barcode_2dom`) — within-word Boltzmann slot coupling + C4 mid-line `m/g` calibration (`M1`), Round 127's hybrid `C3b` line-start register (`M2`), and Round 121's leaf-turn (`fNr → fNv`) session carryover + calibrated vertical edit coupling (`M3`) — **improves composite `R107_v2` distance monotonically at every step** (`6.2081 → 5.9951 → 5.9356 → 5.4332`), sets a **new dossier record** beating even within-line `shuffled_voynich` (`5.4713`), and **closes `cpl` (`+35.79 → +1.08 SD`), `SPEC` (`4/4` metrics), `C1` (`-0.01 SD`), `R106` (`+1.69 SD`), `80%` of the `h2` gap (`3.114 → 2.718`), `62%` of the `wl` gap (`3.911 → 4.133`), `100%` Herbal A/B separation, matching `C/I/G` shares, and R121 leaf-turn asymmetry (`turn_whole = 1.1662, p = 0.002` vs `facing = 0.9859, p = 0.707`)**.

**Yet `viable_3sd` remains `False` (`4/14` constraints, `11/26` metrics within 2 SD):** the ablation cleanly isolates **four exact structural blockers** that a pure 3-slot Culpeper barcode still fails to explain (`qo_o +26.3 SD`, over-regularized `F1 +17.5 SD`, too-flat within-line order `nwce_pp +10.1 SD / wo_res1 -2.8 SD`, and sub-Voynich medial slot balance `0.419` vs `0.873`).

---

## 1. Blind Control Gates (Run Prior to `voynich_EVAL`)

| Gate | Description | Result | Status |
|---|---|---|---|
| **Gate 1 (`SANITY_R119`)** | `voynich_FIT` (`17,581`) vs `voynich_EVAL` (`17,489`) on R119's 30-split bifolium `sd_half` | **`14/14` constraints**, **`26/26` metrics**, **`D = 0.9829`** | **PASS** |
| **Gate 2 (`NEG_CONTROLS`)** | Running prose (`R2_prose_culpeper`) & `shuffled_voynich` on `voynich_EVAL` | Prose `D = 7.167` (`C10+ = False`, `viable = False`); Shuffled `D = 5.4713` (`C10+ = False`, `cpl = False`, `viable = False`) | **PASS** |
| **Gate 3 (`R121_DETECTOR`)** | Leaf-turn (`fNr ↔ fNv`) vs facing (`fNv ↔ f(N+1)r`) detector on FIT-only synthetic coupled vs uncoupled streams | Planted PC: **`turn = 1.0752` (`p = 0.0033`)**, `facing = 0.9651`; Uncoupled NC: `turn = 0.9942` (`p = 0.7076`) | **PASS** |
| **Param Budget** | Active FIT codebook + internal bigram + C9 label entries | **`993` active parameters** (cap `<= 1,500`) | **PASS** |

*FIT-only hyperparameter selection (zero EVAL peeking):* A 5-point FIT grid selected `beta_inner = 0.65`, `copy_p = 0.095`, `set_frac = 0.45`, `p_persist = 0.20` (`D_fit = 4.565`, `h2 = 2.6305`, `cpl = 1.2261`, `R_ls = 0.4574`).

---

## 2. 4-Step Mechanistic Ablation Ladder on Held-Out `voynich_EVAL` (`4` Seeds/Arm)

| Arm / Target | Constraints | Metrics | Mean `D` | `h2` | `wl` | `cpl` | `R_ls` | `nwce_pp` | `wo_res1` | `slot_bal` (R144) | `K=25 dH2` (R148) | `WP_z` (R145) | `turn / face` (R121) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`voynich_EVAL` Target** | **14 / 14** | **26 / 26** | **0.0000** | **2.614** | **4.269** | **1.196** | **0.452** | **0.976** | **+0.0176** | **0.873** | **−0.0051** | **−0.18** | **1.067 / 0.983** |
| `voynich_FIT` (Sanity) | 14 / 14 | 26 / 26 | 0.9829 | 2.587 | 4.237 | 1.182 | 0.445 | 0.974 | +0.0238 | — | — | — | — |
| `shuffled_voynich` (Neg) | 4 / 14 | 14 / 26 | 5.4713 | 2.687 | 4.269 | 1.028 | 0.452 | 1.000 | 0.0000 | — | — | — | — |
| `R2_prose_culpeper` (Neg) | 2 / 14 | 8 / 26 | 7.1670 | 3.796 | 3.341 | 1.004 | 0.360 | 0.722 | +0.3505 | — | — | — | — |
| `M0_R2_barcode_2dom` (R119) | 3 / 14 | 10 / 26 | 6.2081 | 3.114 | 3.911 | 1.599 | 0.366 | 0.991 | +0.0115 | 0.244 | −0.0614 | −2.0 | 0.984 / 1.016 |
| `M1_slot_coupled_C4` | 3 / 14 | 12 / 26 | 5.9951 | **2.729** | **4.140** | 1.298 | 0.385 | 0.998 | +0.0012 | 0.310 | −0.0496 | −14.5 | 1.001 / 0.996 |
| `M2_plus_R127_C3b` | 2 / 14 | 10 / 26 | 5.9356 | 2.733 | 4.138 | 1.298 | **0.416** | 0.997 | +0.0013 | 0.366 | −0.0618 | −7.5 | 1.002 / 0.999 |
| **`M3_markov_leaf_turn`** | **4 / 14** | 11 / 26 | **5.4332** | **2.718** | **4.133** | **1.208** | **0.413** | 0.997 | −0.0016 | **0.419** | **−0.0257** | **+0.87** | **1.108 / 0.986** |

- **Full-codex R121 check on `M3` (`n_turns = 91`):** **`turn_whole = 1.1662` (`z = +11.24, p = 0.0020`)** vs **`facing_whole = 0.9859` (`z = -0.58, p = 0.7066`)**, cleanly reproducing Voynich's leaf-turn-only coupling (`1.0666` vs `0.9832`).
- **Domain & `C/I/G` invariance on `M3`:** `mean_herbal_ab_acc = 1.0000` (matching Voynich `1.0000`), with `C/I/G` shares `Currier A = (0.687, 0.221, 0.092)` and `Currier B = (0.700, 0.182, 0.119)` matching Voynich EVAL (`0.698, 0.196, 0.106` and `0.710, 0.185, 0.105`).
- **R145 inside-word role order on `M3`:** `U2+S3 OFC = 0.9268`, `dH = 0.5607`, with strict word-boundary cutoff (`WP_z = +0.87`).

---

## 3. Exact Diagnostic: What Closed vs. The Four Remaining Blockers to `viable_3sd`

### Closed or Nearly Closed (`M0 → M3`)
- **`cpl` (`R80/82`):** `+35.79 SD → +1.08 SD` (**PASS**; `1.208` vs `1.196`).
- **`SPEC` (4/4 metrics):** `pd_ed1_across +3.46 → -0.10`, `sp_ed1_lex1 -2.54 → -0.80`, `sp_ed1_tail -0.21`, `sp_lex_tail -0.12` (**PASS**).
- **`C1` (`closure`) & `R106` (`rho_wrap`):** `-0.01 SD` & `+1.69 SD` (**PASS**).
- **`h2` & `wl` & `ttr` (`C5`):** `h2` slashed `80%` (`+18.41 → +3.83 SD`), `wl` slashed `62%` (`-11.81 → -4.48 SD`), `ttr` inside `3 SD` (`-2.27 SD`).
- **`R_ls` & `phi_ex`:** `R_ls` cut more than half (`-15.57 → -7.17 SD`), `phi_ex` reduced (`-18.73 → -11.35 SD`).

### The Four Exact Structural Blockers Blocking `viable_3sd`
1. **Boundary Over-Regularization (`F1 z = +17.48`):** Softmax bigram coupling lowered `h2` (`3.11 → 2.72`) at the cost of making final glyphs *too* word-final exclusive (`F1 ≈ 0.917` vs Voynich `0.854`). Real Voynich achieves `h2 = 2.61` via rigid **word-internal** stereotypy (`keed, ched, aiin`) while keeping ~15% boundary ambiguity.
2. **Prefix-Twin Over-Recombination (`qo_o z = +26.34`, `ch_sh z = +9.62`):** Independent recombination of a small prefix class (`qo, o, ch, sh`) onto shared cores makes almost every `qo-X` word possess an `o-X` twin; real Voynich exhibits partial **stem lexicalization** (`qo_o = 0.517`, `ch_sh = 0.226`).
3. **Too-Flat Within-Line Word Order (`nwce_pp z = +10.05` [`0.997` vs `0.976`], `wo_res1 z = -2.80` [`-0.0016` vs `+0.0176`]):** Unordered attribute sampling (+ weak 1-facet persistence) leaves within-line word transitions nearly as flat as shuffled text (`0.997`). Real Voynich carries a genuine, mild within-line word-to-word ordering (`0.976 / +0.018`) strictly between unordered barcodes (`0.997 / 0.000`) and running prose (`0.722 / +0.351`).
4. **Sub-Voynich Medial-Slot Balance (`slot_balance = 0.419` vs `0.873`; `gain_med = +0.042` vs `+0.088 / +0.101`):** Higher cardinality in Culpeper's `(organ, symptom)` medial pool dilutes medial-slot neighbor prediction relative to initial and final slots, whereas Voynich balances all three slots equally (`I ≈ M ≈ F`).
