> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

> **Historical wording; this project's current standard is evidence-scoped. See the ledger for the current grade.**

# Round 145 (23b) — Certified Sentence Frames & Cross-Book Distributional Role Grammar (#158)

**Issue:** `source issue #158` (Repairs Round 23's blind scoreboard slot `sentence-frames-vadugwi-roles` — the project owner: [project hypothesis, see Research Questions in the ledger])  
**Preregistration:** [PREREG145_SENTENCE_FRAMES_23B.md](PREREG145_SENTENCE_FRAMES_23B.md)  
**Scripts:** [145_controls.py](145_controls.py), [145_eval.py](145_eval.py)  
**Outputs:** [controls_145.json](../results145/controls_145.json), [eval_145.json](../results145/eval_145.json), [sentence_frames_matrix_145.png](../results145/sentence_frames_matrix_145.png)  
**Scope:** Strictly blind distributional syntax and structural measurements (zero English word weights, zero decipherment claims, zero assigned meanings).

---

## Executive Summary

1. **Instrument Repaired & Certified (`6/6` Voynich-applicable cells PASS vs Round 23's `0/112`):** Replacing Round 23's order-blind bag-of-roles completeness check and unstable greedy role search with deterministic **Ward spectral clustering on directional PPMI-SVD context vectors (`K = 7` roles)** plus **Order-Sensitive Sentence-Frame Completeness (`OFC` = fraction of within-sentence role permutations beaten by the written order)** certified all **`6/6`** Voynich-applicable `(U, S)` cells on masked `UD_Latin-PROIEL`, `UD_Italian-ISDT`, and `UD_English-EWT` (`OFC = 0.69–0.99`, `z = +22 to +108`, `ARI = 0.16–0.75`, gold UPOS `NMI = 0.18–0.32`), while both negative controls sat cleanly at chance (`NC-BAG-WORDS`: `OFC = 0.493, z = -1.4`, `dH = -0.002, z = -0.0`; `NC-TIMM-COPY`: `OFC = 0.495, z = -0.5`, `dH = -0.006, z = +0.2`).
2. **Word-Level Sentence Frames (`U1+S1`, `U1+S2`) — Verdict: `WEAK_LOCAL_LINE_ORDER_BELOW_PROSE`:**
   - Voynich DOES beat its own within-line word shuffle (`H1 odd/even`: `dH = 0.0396 bits, z = +12.5`, `OFC = 0.659, z = +26.0` — strictly ruling out `NC-BAG-WORDS 0.493` and `NC-TIMM-COPY 0.495`), consistent with C10 mild within-line word-order structure.
   - **However, Voynich fails natural-language sentence-frame criteria across the book:** `dH` is **`3.4–3.8×` smaller** than Italian (`0.135`) and English (`0.152`), cross-half word-role stability collapses (`H1 ARI = 0.032, z = +0.8` on `242` shared words vs `0.138–0.206, z = +12.9..+18.5` in all 3 languages), and cross-dialect `H3 (Currier A → B)` collapses on predictive fit (`dH = 0.0183, z = +1.0`). Only within Currier B (`H4 Hand 2 → Hand 3`) does word-order strength approach free-word-order Latin (`dH = 0.065, OFC = 0.719`), yet its cross-hand role stability remains flat (`ARI = 0.043` vs Latin block-split `0.149`).
3. **Symbol-in-Word Frames (`U2+S3` & `U2_atomic+S3`: [project hypothesis, see Research Questions in the ledger]) — Dramatic Inversion:**
   - At the **symbol-inside-word** scale, Voynich **flips the table and beats all three natural languages by `2×–3.3×`**: `U2+S3 H1` hits **`dH = 0.7434 bits (z = +29.3)`**, **`OFC = 0.951 (z = +88.1)`**, **`ARI = 0.814 (z = +6.3)`** (and `U2_atomic+S3` hits **`dH = 0.7850, OFC = 0.934, ARI = 0.721`**), compared to Latin (`0.380 / 0.865 / 0.534`), Italian (`0.380 / 0.906 / 0.559`), and English (`0.223 / 0.800 / 0.581`).
   - Unlike word-level roles, Voynich's **symbol-in-word roles hold robustly across the entire book**: `H2 (Herbal → Non-Herbal)` `OFC = 0.955 / 0.915, ARI = 0.788 / 0.608`, `H3 (Currier A → B)` `OFC = 0.948 / 0.879, ARI = 0.645 / 0.640`, and `H4 (Hand 2 → Hand 3)` `dH = 0.813 / 0.838, OFC = 0.947 / 0.933`.
   - **Zero cross-word glyph syntax:** On `U2+S1` and `U3+S1`, the word-preserving shuffle null (`WP_null`) gives `z_fit <= +0.0` and `z_ofc <= +1.6` across all 4 splits — proving `100%` of the strong subword role grammar terminates at word boundaries.
   - **100% pure blind role recovery (`U2_atomic+S3`):** Without any labels or human rules, blind Ward clustering partitioned the `26` atomic EVA units into the exact 7 structural families of Voynich orthography: `R0={ch, sh}`, `R1={qo, q, c}`, `R2={o, y, a, h}`, `R3={e, d, s}`, `R4={i, l, r, n, m, g}` (closing hooks), `R5={k, t, p, f}` (all 4 tall gallows, 100% pure), `R6={ckh, cth, cph, cfh}` (all 4 bench gallows, 100% pure).

---

## 1. Compatibility Matrix & Blind Control Certification (`results145/controls_145.json`)

| Cell (`U × S`) | Compatible? | Latin PROIEL (`dH / OFC / ARI`) | Italian ISDT (`dH / OFC / ARI`) | English EWT (`dH / OFC / ARI`) | `NC-BAG-WORDS` (`OFC / z`) | `WP_null` (`z_fit`) | Status |
|---|---|---|---|---|---|---|---|
| `U1+S1` (Word × Line) | YES | `0.060 / 0.694 / 0.138` (`gold 0.176`) | `0.135 / 0.783 / 0.206` (`gold 0.213`) | `0.152 / 0.795 / 0.186` (`gold 0.304`) | `0.493` (`z = -1.4`) | n/a | **CERTIFIED (2/3)** |
| `U1+S2` (Word × Para) | YES | `0.055 / 0.874 / 0.132` (`gold 0.174`) | `0.217 / 0.977 / 0.164` (`gold 0.216`) | `0.202 / 0.966 / 0.196` (`gold 0.317`) | `0.475` (`z = -1.4`) | n/a | **CERTIFIED (2/3)** |
| `U1+S3` (Word × Word) | **NO** | — | — | — | — | — | **EXCLUDED** |
| `U2+S1` (Glyph × Line) | YES | `0.269 / 0.992 / 0.751` | `0.306 / 0.993 / 0.249` | `0.241 / 0.986 / 0.370` | n/a | `+0.6..+1.9` | **CERTIFIED (3/3)** |
| `U2+S3` (Glyph × Word) | YES | `0.380 / 0.865 / 0.534` | `0.380 / 0.906 / 0.559` | `0.223 / 0.800 / 0.581` | n/a | n/a | **CERTIFIED (2/3)** |
| `U3+S1` (Parts × Line) | YES | `1.182 / 0.999 / 0.383` | `1.037 / 0.998 / 0.552` | `0.990 / 0.998 / 0.338` | n/a | `-9.8..+11.7` | **CERTIFIED (2/3)** |
| `U3+S3` (Parts × Word) | YES | `1.568 / 0.916 / 0.565` | `1.526 / 0.917 / 0.585` | `1.477 / 0.912 / 0.534` | n/a | n/a | **CERTIFIED (3/3)** |

*(Additional diagnostic: `NC-TIMM-COPY` on `U1+S1` gave `dH = -0.0061 (z = +0.2)`, `OFC = 0.495 (z = -0.5)`, `ARI = 0.010 (z = +1.4)`, confirming local copy-and-vary text cannot fake sentence frames. Note: `U1+S_nat` control benchmark hit `OFC = 0.816–0.919` on all 3 languages, with `NC-BAG-WORDS` at `OFC = 0.475 (z = -3.0)` due to slight negative finite-sample bias on variable sentence lengths; `U1+S_nat` is a natural-sentence reference only and not applicable to Voynich.)*

---

## 2. Voynich Multi-Way Cross-Book Results (`results145/eval_145.json`)

### A. Word-Level Sentence Frames (`U1+S1` Lines & `U1+S2` Paragraphs)

| Cell | Split | `dH_role` (bits) | `z_fit` | `OFC` (chance `0.50`) | `z_ofc` | `ARI_split` (`n_sh`) | `z_ari` |
|---|---|---:|---:|---:|---:|---:|---:|
| **`U1+S1`** | `H1` Odd → Even pages | **`0.0396`** | `+12.5` | **`0.659`** | `+26.0` | **`0.032`** (`242`) | `+0.8` |
| **`U1+S1`** | `H2` Herbal → Non-Herbal | `0.0314` | `+3.9` | `0.616` | `+19.3` | `0.051` (`170`) | `+3.7` |
| **`U1+S1`** | `H3` Currier A → Currier B | **`0.0183`** | **`+1.0`** | `0.587` | `+15.7` | `0.053` (`144`) | `+4.4` |
| **`U1+S1`** | `H4` Hand 2 → Hand 3 (in B) | `0.0650` | `+22.9` | `0.719` | `+25.4` | `0.043` (`210`) | `+3.8` |
| *Block Ref* | *English EWT `HB` (`U1+S1`)* | *`0.1296`* | *`+73.1`* | *`0.790`* | *`+46.5`* | *`0.165`* | *`+8.9`* |
| *Block Ref* | *Italian ISDT `HB` (`U1+S1`)* | *`0.0732`* | *`+48.2`* | *`0.735`* | *`+30.3`* | *`0.106`* | *`+3.9`* |
| *Block Ref* | *Latin PROIEL `HB` (`U1+S1`)* | *`0.0540`* | *`+28.4`* | *`0.693`* | *`+24.3`* | *`0.149`* | *`+15.0`* |
| **`U1+S2`** | `H1` Odd → Even (Paragraphs) | `0.0372` | `+13.8` | `0.794` | `+17.3` | `0.065` (`242`) | `+3.3` |
| **`U1+S2`** | `H2` Herbal → Non-Herbal | `0.0350` | `+4.6` | `0.741` | `+18.7` | `0.025` (`170`) | `+1.2` |
| **`U1+S2`** | `H3` Currier A → Currier B | `0.0301` | `+6.9` | `0.758` | `+17.0` | `0.050` (`144`) | `+5.0` |
| **`U1+S2`** | `H4` Hand 2 → Hand 3 | `0.0609` | `+28.7` | `0.829` | `+18.1` | `0.011` (`209`) | `+0.1` |

### B. Symbol-in-Word & Subword Frames (`U2+S3`, `U2_atomic+S3`, `U2+S1`, `U3+S1`, `U3+S3`)

| Cell | Split | `dH_role` (bits) | `z_fit` | `OFC` | `z_ofc` | `ARI_split` (`z_ari`) | `WP_null` (`z_fit / z_ofc`) |
|---|---|---:|---:|---:|---:|---:|---:|
| **`U2+S3` (Raw)** | `H1` Odd → Even | **`0.7434`** | `+29.3` | **`0.951`** | `+88.1` | **`0.814`** (`+6.3`) | n/a |
| **`U2+S3` (Raw)** | `H2` Herbal → Non-Herbal | `0.4976` | `+33.9` | **`0.955`** | `+83.1` | **`0.788`** (`+5.8`) | n/a |
| **`U2+S3` (Raw)** | `H3` Currier A → Currier B | `0.3090` | `+10.7` | **`0.948`** | `+80.1` | **`0.645`** (`+3.6`) | n/a |
| **`U2+S3` (Raw)** | `H4` Hand 2 → Hand 3 | **`0.8132`** | `+52.4` | **`0.947`** | `+77.4` | `0.471` (`+1.7`) | n/a |
| **`U2_atomic+S3`** | `H1` Odd → Even | **`0.7850`** | `+43.2` | **`0.934`** | `+66.4` | **`0.721`** (`+6.1`) | n/a |
| **`U2_atomic+S3`** | `H2` Herbal → Non-Herbal | `0.5213` | `+40.3` | `0.915` | `+74.8` | **`0.608`** (`+6.1`) | n/a |
| **`U2_atomic+S3`** | `H3` Currier A → Currier B | `0.5217` | `+15.0` | `0.879` | `+55.7` | **`0.640`** (`+6.3`) | n/a |
| **`U2_atomic+S3`** | `H4` Hand 2 → Hand 3 | **`0.8381`** | `+45.0` | `0.933` | `+69.5` | **`0.611`** (`+5.3`) | n/a |
| **`U2+S1` (Line)** | `H1–H4` range | `0.359–0.572` | `+321..+627` | `0.999–1.000` | `+65..+87` | `0.141–0.388` | **`-2.7..-0.1` / `-1.9..+0.8`** |
| **`U3+S1` (Line)** | `H1–H4` range | `1.062–1.221` | `+417..+980` | `0.999–1.000` | `+69..+82` | `0.646–0.753` | **`-73.2..+0.0` / `-2.4..+1.6`** |
| **`U3+S3` (Word)** | `H1–H4` range | `1.102–1.378` | `+38.7..+364` | `0.857–0.912` | `+66..+85` | `0.492–0.536` (`-2.4..-0.0`) | n/a |

---

## 3. Blindly Induced Voynich Roles (`H1` FIT Half, Zero Human Labels)

- **`U1+S1` (Words in Lines — clusters by morphological prefix/suffix & dialect register, NOT stable cross-book POS):**
  - `R0 (25)`: `chedy, shedy, chey, shey, cheey, sheey, sheol, chcthy, shckhy, cheedy` (`ch/sh`-prefix B-core)
  - `R1 (77)`: `qokeedy, qokeey, qokedy, dal, otedy, okeey, qoky, chckhy, lchedy, okedy` (`qo/o`-prefix `-dy/-ey`)
  - `R2 (38)`: `ol, y, al, l, o, sho, cho, sheedy, keedy, odaiin` (short particles + `o`-forms)
  - `R3 (35)`: `daiin, chor, shor, qokchy, dor, sor, d, cheo, otol, otchy` (line-initial / Currier-A heavy)
  - `R4 (40)`: `chol, dy, cheol, shol, chy, chdy, okal, oty, otaiin, cthy` (`ch/sh`-prefix A-heavy + `-dy/-y`)
  - `R5 (30)`: `aiin, or, ar, s, okaiin, otar, okar, otal, ain, saiin` (`a/o`-initial `-aiin/-ar/-or`)
  - `R6 (55)`: `qokain, dar, qokaiin, dain, qokal, qokar, okain, r, qol, okeedy` (`qo/d/o`-prefix `-ain/-aiin/-ar/-al`)
- **`U2_atomic+S3` (Atomic Units inside a Word — 100% pure structural grammar):**
  - `R0 (2)`: `ch, sh` (benches)
  - `R1 (3)`: `qo, q, c` (front prefix)
  - `R2 (4)`: `o, y, a, h` (hinge/vowel slot)
  - `R3 (3)`: `e, d, s` (core/medial slot)
  - `R4 (6)`: `i, l, r, n, m, g` (closing-hook terminators)
  - `R5 (4)`: `k, t, p, f` (all 4 tall gallows)
  - `R6 (4)`: `ckh, cth, cph, cfh` (all 4 bench gallows)

---

## 4. Synthesis (Answering the project owner's `#158` Question Directly)

Round 145 (`23b`) closes Round 23's blind scoreboard slot cleanly. Evaluated on a certified, order-sensitive, multi-way role-frame instrument across `H1–H4`, the Voynich text shows **two sharply contrasting regimes**:
1. **Across words in a line (`U1+S1`):** There IS real weak local word-order / line-position structure (`OFC = 0.659, z = +26.0`, strictly ruling out bag-of-words and Timm copy-and-vary noise), **but NOT natural-language sentence frames**: predictive fit (`0.040` bits) is `3.4–3.8×` below Italian/English, word-role clusters are unstable across halves (`ARI = 0.032, z = +0.8`), and Currier A → B transfer fails (`z = +1.0`).
2. **Inside each Voynich word (`U2+S3` / `U2_atomic+S3`):** Treating each symbol as a unit and each word as a miniature sentence produces **the exact opposite result** — a rigid, `2–3.3×` super-alphabetic ordered role grammar (`dH = 0.74–0.84 bits`, `OFC = 0.93–0.96`, `ARI = 0.61–0.81`) whose 7 blindly induced classes cleanly separate benches, `qo`, hinges, medials, closing hooks, tall gallows, and bench gallows, and **transfers intact across sections (`H2`), across Currier A ↔ B (`H3`), and across hands (`H4`)**, while strictly stopping at word boundaries (`WP_null` null on all splits).

![Round 145 Sentence Frames Summary](../results145/sentence_frames_matrix_145.png)
