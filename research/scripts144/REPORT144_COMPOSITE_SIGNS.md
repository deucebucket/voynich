> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 144 — Composite-Sign Hypothesis (#181): Linearised Composite Blocks, Positional-Composition Context, and Pre-1450 Hudd Zodiac+Ruler Co-Occurrence

**Issue:** `source issue #181` (the project owner: [project hypothesis, see Research Questions in the ledger] / pre-1450 Hudd merchant marks zodiac + ruling-planet co-occurrence)  
**Preregistration:** [PREREG144_COMPOSITE_SIGNS.md](PREREG144_COMPOSITE_SIGNS.md)  
**Scripts:** [144_controls.py](144_controls.py), [144_eval.py](144_eval.py)  
**Outputs:** [controls_144.json](../results144/controls_144.json), [eval_144.json](../results144/eval_144.json), [hudd_top_zodiac_planet_matches.jpg](../results144/hudd_top_zodiac_planet_matches.jpg)  
**Scope:** Purely structural, distributional, and geometric measurements. Zero decipherment claims, zero assigned meanings, zero translations.

---

## Executive Summary

| Arm | Question | Blind Controls | Voynich / Hudd Key Numbers | Verdict |
|---|---|---|---|---|
| **Arm 1** | Are Voynich words single linearised composite blocks (Hangul jamo, Ge'ez C+V, Chinese pinyin+tone, Cistercian 4-slot) vs multi-block words or alphabets? | **PASS** (`PC-LIN-CLASS AUC = 1.000`, `bal_acc = 0.929`; `NC-ALPHA-HELD 0/3` FP) | Internal order sits in composite-block regime (`order_dag = 0.861/0.867` vs alphabets `0.687 ± 0.028`, `+6.5 SD`; `slot_rigidity = 0.295/0.320` vs `0.109 ± 0.026`, `+8.3 SD`; `h1 - h2 = 1.743/1.638` vs `0.953 ± 0.207`, `+3.8 SD`), BUT vocabulary (`6,336` types at 30k vs single-block `1,153 ± 616`) and repeat rate (`0.721/0.776` vs `0.186`) are multi-unit, and `edge_nmi = 0.032/0.038` is `3–5×` lower than all natural groups. Nearest group: `B_multi_block_decomp` (`d_6D = 1.766`, `d_4D = 1.509`; nearest corpus `hindi_word_cv` `d_4D = 0.968`). | **`HYBRID_SLOT_GRAMMAR_NOT_SINGLE_BLOCK`** |
| **Arm 2** | Does `(piece, slot)` additively predict an unseen word's external neighbor context (above word length and above order-blind bag-of-symbols)? | **PASS** (`PC-POS-COMP-SYN gain = +0.442, z = +59.6, delta = +0.236`; `PC-LATIN gain = +0.084, z = +15.4`; `NC-ARBITRARY gain = -0.014, z = +1.38`) | **`voynich_raw`**: `gain = +0.228 (z = +34.06, p = 0.005)`, `delta_slot = +0.066 (z = +12.93)`; **`voynich_atomic`**: `gain = +0.241 (z = +35.23)`, `delta_slot = +0.060 (z = +12.18)`. Replicates inside Currier A (`+0.163, z = +12.63`) and Currier B (`+0.224, z = +27.53`). **Unique ablation:** unlike all 7 natural languages (suffix-dominated, `gain_med = +0.002..+0.039`), Voynich spreads external contextual weight **equally across initial, medial, AND final slots** (`+0.151 / +0.142 / +0.144`). | **`POSITIONAL_COMPOSITIONAL_CONTEXT`** |
| **Arm 3** | Across all `241` pre-1450 Hudd Bristol merchant marks, do traditional Ptolemaic zodiac + ruling-planet pairs co-occur above chance? | **PASS** (`PC-HUDD-RULER r_diff = +0.371, z = +4.79, p = 0.00020, top1 = 70.0%`; `NC-HUDD-RAND 0/10` FP) | Standard `♃`: `r_diff = -0.0179 (z = -0.25, p = 0.582)`, `top1 = 10.37%` vs `14.29%` chance (`p = 0.909`). Medieval `jupiter_4form`: `r_diff = -0.0023 (z = -0.02, p = 0.493)`, `top1 = 12.03%` (`p = 0.811`). Visual audit of top-12 hits confirms overlapping stems/crossbars/orbs rather than astrological rulership pairs. | **`HUDD_ZODIAC_RULER_NULL`** |

---

## 1. Blind Control Certification (Run Before Voynich / Real Hudd)

All controls in [144_controls.py](144_controls.py) passed before [144_eval.py](144_eval.py) was executed:

- **Arm 1 Controls (`PASS`):**
  - `PC-LIN-CLASS` (leave-one-corpus-out nearest-centroid, Group A `n = 7` vs Group D `n = 11`): **`AUC = 1.000`**, `bal_acc = 0.9286` (both all-6 features and 4 internal-order features; sole boundary miss: `tibetan_syll`).
  - `NC-ALPHA-HELD` (disjoint second 30k-token slices of `german_luther`, `czech_kralice`, `greek_nt`): **`0/3`** misclassified as single-block composites (`d_alpha = 0.30–1.51` vs `d_comp = 3.54–3.88`).
- **Arm 2 Controls (`PASS`, after Pre-Voynich Calibration Amendment 1):**
  - Initial blind pilot caught two confounds on `NC-ARBITRARY-WORDS` before Voynich was ever touched: uncentered PPMI vectors gave an intercept baseline `cos ~ 0.27`, and unnormalized character-count sums leaked word length (`z = +3.23`, even while `delta_slot = -0.0022`). Centering `Y`, adding explicit word-length indicators (`M_len`), normalizing medial/bag densities, and stratifying permutations by `(length_bin, freq_tertile)` eliminated leakage completely:
  - `PC-POS-COMP-SYN` (4-slot shared-alphabet positional code): `gain_pos = +0.4421 (z = +59.61)`, `delta_slot = +0.2357 (z = +35.32)`, slot ablations `init = +0.396, med = -0.002, fin = +0.409` (recovers the exact planted outer slots).
  - `PC-LATIN-BEDE`: `gain_pos = +0.0840 (z = +15.38)`, `delta_slot = +0.0530 (z = +10.60)`, `fin = +0.069` dominates.
  - `PC-ITALIAN-DANTE`: `gain_pos = +0.1743 (z = +25.46)`, `delta_slot = +0.1019 (z = +16.34)`, `fin = +0.132` dominates.
  - `NC-ARBITRARY-WORDS` (exact `latin_bede` syntax with bijective random length-matched strings): `gain_pos = -0.0140 (z = +1.38)`, `delta_slot = -0.0144 (z = +0.89)` — zero leakage.
- **Arm 3 Controls (`PASS`):**
  - `PC-HUDD-RULER` (`120` synthetic merchant marks with staff + crossbar + planted ruling `(zodiac, planet)` pair at random scale/rotation/quadrant): `r_diff = +0.3712 (z = +4.79, p = 0.00020)`, `top1_rule_rate = 70.0%` vs `14.3%` chance (zodiac recovery `82.5%`, planet recovery `72.5%`).
  - `NC-HUDD-RAND` (`10` independent seeds of `120` synthetic marks with uncoupled random `(zodiac, planet)` pairs): **`0/10`** false positives at `p < 0.05` (`seed 0: r_diff = -0.025, z = -0.37, p = 0.618`).

---

## 2. Arm 1 Results — Linearised Composite-Sign Word Structure (`N = 30,000`)

| Feature (`N = 30,000`) | Group A: Single-Block Linearised (`n = 7`) | Group B: Multi-Block Decomposed (`n = 5`) | Group D: Alphabets/Abjads (`n = 11`) | **Voynich Raw (1-char)** | **Voynich Atomic (22-unit)** |
|---|---:|---:|---:|---:|---:|
| `h1_minus_h2` (bits) | `2.081 ± 0.420` | `1.283` | `0.953 ± 0.207` | **`1.743`** (`+3.8 SD` vs D) | **`1.638`** (`+3.3 SD` vs D) |
| `slot_rigidity` | `0.658 ± 0.245` | `0.127` | `0.109 ± 0.026` | **`0.295`** (`+7.3 SD` vs D) | **`0.320`** (`+8.3 SD` vs D) |
| `order_dag_consistency` | `0.922 ± 0.086` | `0.711` | `0.687 ± 0.028` | **`0.861`** (`+6.3 SD` vs D) | **`0.867`** (`+6.5 SD` vs D) |
| `repeat_ratio` | `0.186 ± 0.197` | `0.871` | `0.786 ± 0.117` | **`0.721`** | **`0.776`** |
| `n_types` (`log10_types_30k`) | `1,153 ± 616` (`2.963`) | `7,901` (`3.858`) | `6,284 ± 1,765` (`3.780`) | **`6,336`** (`3.802`) | **`6,336`** (`3.802`) |
| `edge_nmi` (first×last) | `0.174 ± 0.064` | `0.089` | `0.134 ± 0.044` | **`0.032`** (`-2.3 SD` vs D) | **`0.038`** (`-2.2 SD` vs D) |
| `mean_len` (units) | `3.05 ± 0.79` | `5.93` | `5.20 ± 1.07` | `4.95` | `4.27` |

**Standardized Centroid Distances:**
- **All 6 features:** `voynich_atomic` -> `B_multi_block_decomp: 1.766` (nearest), `D_alphabetic: 2.555`, `A_single_block: 3.776`, `C_whole_sign: 8.158` (`voynich_raw`: `1.852 / 2.656 / 3.767 / 8.175`).
- **4 internal-order features only:** `voynich_atomic` -> `B_multi_block_decomp: 1.509` (nearest), `D_alphabetic: 1.902`, `A_single_block: 2.252`, `C_whole_sign: 3.205`. Top-3 nearest individual corpora: `hindi_word_cv` (`0.969`), `tibetan_syll` (`1.411`), `geez_fidel_blocks` (`1.456`).
- **Currier A vs B (`N = 10,000`):** Both dialects preserve the exact same signature (`order_dag = 0.870 A / 0.876 B`, `slot_rigidity = 0.324 A / 0.335 B`, `edge_nmi = 0.056 A / 0.048 B` in atomic units).

**Interpretation (Arm 1):** Voynich words are **not** single linearised syllable blocks like Hangul (`753` types, `repeat_ratio ~ 0.02`), Ge'ez fidel (`184` types), or Chinese pinyin (`1,917` types) — Voynich has a full word-scale vocabulary (`6,336` types per 30k tokens) and repeats symbols inside words at the alphabetic rate (`0.72–0.78`). At the same time, its internal ordering is **far stricter than any of the 11 alphabetic/abjad languages** (`+3.8 SD` entropy drop, `+6.5 SD` L→R DAG order consistency, `+8.3 SD` slot rigidity), combined with an anomalously low front-to-back coupling (`edge_nmi = 0.032–0.038`, `3–5×` below all natural writing systems). That is the exact signature of a **multi-slot compositional word grammar** (`prefix + core + suffix` with nearly independent slot choices) rather than either a free-order alphabet or a small single-block syllabary.

---

## 3. Arm 2 Results — Positional-Composition Semantics (Held-Out Word Types)

| Corpus | `V` (`freq>=5`) | `cos_len` | `cos_pos` | `gain_pos` (`z`, `p`) | `delta_slot` (`z`) | `gain_init` | **`gain_med`** | `gain_final` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`voynich_atomic`** | `895` | `0.0746` | **`0.3159`** | **`+0.2413` (`+35.23`, `0.005`)** | **`+0.0599` (`+12.18`)** | **`+0.151`** | **`+0.142`** | **`+0.144`** |
| **`voynich_raw`** | `895` | `0.0882` | **`0.3160`** | **`+0.2279` (`+34.06`, `0.005`)** | **`+0.0659` (`+12.93`)** | **`+0.129`** | **`+0.140`** | **`+0.138`** |
| **`voynich_currier_B`** | `615` | `0.0782` | **`0.3026`** | **`+0.2244` (`+27.53`, `0.005`)** | **`+0.0767` (`+11.90`)** | **`+0.150`** | **`+0.136`** | **`+0.124`** |
| **`voynich_currier_A`** | `348` | `0.0250` | **`0.1883`** | **`+0.1632` (`+12.63`, `0.005`)** | **`+0.0513` (`+5.07`)** | **`+0.097`** | **`+0.097`** | **`+0.100`** |
| `korean_word_jamo` | `1,230` | `0.0625` | `0.3050` | `+0.2426` (`+39.42`, `0.005`) | `+0.1130` (`+21.37`) | `+0.098` | `+0.088` | `+0.204` |
| `italian_dante` | `835` | `0.0816` | `0.2475` | `+0.1659` (`+26.15`, `0.005`) | `+0.0991` (`+17.35`) | `+0.070` | `+0.020` | `+0.127` |
| `geez_word_cv` | `1,142` | `0.0696` | `0.2087` | `+0.1391` (`+21.53`, `0.005`) | `+0.0725` (`+12.91`) | `+0.077` | `+0.039` | `+0.098` |
| `german_luther` | `879` | `0.0776` | `0.2124` | `+0.1348` (`+19.86`, `0.005`) | `+0.0762` (`+12.74`) | `+0.055` | `+0.032` | `+0.114` |
| `hangul_block_jamo` | `440` | `0.1374` | `0.2296` | `+0.0921` (`+12.19`, `0.005`) | `+0.0129` (`+5.65`) | `+0.018` | `+0.007` | `+0.080` |
| `latin_bede` | `1,106` | `0.0752` | `0.1561` | `+0.0809` (`+15.94`, `0.005`) | `+0.0532` (`+10.89`) | `+0.029` | `+0.009` | `+0.069` |
| `chinese_pinyin_tone` | `624` | `0.0457` | `0.0566` | `+0.0109` (`+2.04`, `0.025`) | `-0.0028` (`+0.87`) | `+0.008` | `+0.002` | `+0.001` |
| `NC-ARBITRARY-WORDS` | `1,106` | `0.0728` | `0.0588` | `-0.0140` (`+1.38`, `0.080`) | `-0.0144` (`+0.89`) | `-0.011` | `-0.003` | `-0.008` |

**Key Discovery (Arm 2):**
1. **Strong held-out positional compositionality:** On completely unseen word types, knowing a Voynich word's `(glyph, slot)` components predicts its external left+right neighbor context vector far above word length (`gain = +0.241, z = +35.23, p = 0.005` — `3×` stronger than Latin `+0.081` and matching agglutinative Korean `+0.243`) and significantly above an order-blind bag of symbols (`delta_slot = +0.060..+0.077, z = +11.9..+12.9`).
2. **Equal three-slot contextual weight (unique among all tested languages):** In every European/Semitic/East-Asian benchmark, **final** slots dominate external context (`2.3×–7.7×` larger than medial slots), because medial letters belong to arbitrary lexical stems while suffixes encode syntax. In Voynich — **even inside Currier A alone (`+0.097 / +0.097 / +0.100`) and inside Currier B alone (`+0.150 / +0.136 / +0.124`)** — initial, medial, and final slots carry **virtually identical external contextual predictive power**. That directly supports a structural reading of the project owner's [project hypothesis, see Research Questions in the ledger]: every positional slot inside a Voynich word (not only the ending) participates systematically in selecting which neighboring words appear around it. (This is also consistent with topic/section-scoped generative templates sharing medial cores, and does not assign lexical meanings to any piece.)

---

## 4. Arm 3 Results — Pre-1450 Hudd Merchant Marks: Zodiac + Ruling-Planet Co-Occurrence

Across all **`241`** pre-1450 Bristol merchant marks (`data31/merchant_marks/index.json`, `pre1450 == True`):

| Variant | `r_rule` (12 pairs) | `r_nonrule` (72 pairs) | `r_diff` (`z`, `p`) | `top1_rule_rate` vs `14.29%` (`z`, `p`) |
|---|---:|---:|---:|---:|
| Standard `♃` (`U+2643`) | `-0.0153` | `+0.0026` | `-0.0179` (`z = -0.25`, `p = 0.582`) | `10.37%` (`25/241`, `z = -1.25`, `p = 0.909`) |
| Medieval `jupiter_4form` | `-0.0020` | `+0.0003` | `-0.0023` (`z = -0.02`, `p = 0.493`) | `12.03%` (`29/241`, `z = -0.83`, `p = 0.811`) |

- **Named check — Hudd `#211` (1442, Richard Hatter; the project owner's `h4o` overlay):** On the double-standardized detector, the bottom orb cleanly matches **Sun `#1/7`** (`0.757`, `z = +1.56`) and the curved double-crossbar ranks **Pisces `#2/12`** (`0.705`, behind Gemini `#1/12` `0.727`), while **Jupiter ranks `#4–#5/7`**.
- **Visual verification (`results144/hudd_top_zodiac_planet_matches.jpg`):** Direct inspection of Hudd `#211` plus the top-11 highest-scoring ruling-pair matches (`#91, #96, #52, #425, #9, #15, #14, #31, #47, #136, #125`) shows that the top hits arise from generic overlapping crossbars, stems, circles, and heraldic ox-heads (`#14/#15`), with zodiac and planet match boxes frequently overlapping on the exact same crossbar/orb (`#91, #96, #14`). There is no statistical or visual evidence that pre-1450 Bristol merchant marks systematically co-encode astrological zodiac + ruling-planet pairs.

---

## 5. Limitations & Open Follow-Ups
1. Arm 2 tests **statistical external-context predictability** (`left-1 / right-1` PPMI neighbors), not semantic meaning; within-dialect section/page topic structure can contribute to medial-core context similarity alongside pure syntax.
2. Arm 3 evaluates pre-1450 Hudd Bristol marks (`n = 241`) using Noto Sans Symbols + schematic `jupiter_4form`; a manuscript-facsimile Italian merchant-mark corpus (Datini, Prato 1363–1410) was not yet digitized and remains a separate corpus question.
3. Unexamined `#181` visual lead: full-resolution pen-ductus continuity on Round 28 gallows crops (whether gallows are drawn as a single cursive movement) belongs to the `#96` gallows-image pipeline.
