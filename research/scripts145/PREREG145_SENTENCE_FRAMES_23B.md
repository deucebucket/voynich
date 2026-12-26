> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 145 (23b) — Certified Sentence Frames & Cross-Book Distributional Role Grammar (#158)

**Date:** 2026-11-24  
**Issue:** `source issue #158` (Repairing Round 23's blind scoreboard slot `sentence-frames-vadugwi-roles` — the project owner: [project hypothesis, see Research Questions in the ledger])  
**Scope:** Strictly blind distributional syntax and structural measurements. Zero English word weights, zero decipherment claims, zero assigned meanings.  
**Blind-Control Rule:** All controls on masked Latin (PROIEL), Italian (ISDT), English (EWT), and `NC-BAG-OF-WORDS` MUST pass their preregistered gates BEFORE any Voynich variant is evaluated; any `(U, S)` cell whose control fails is NEVER evaluated on Voynich.

---

## 1. Diagnosis of Round 23 Failure (Why 0/112 Cells Passed Previously)

Round 23 (`scripts23/REPORT23_SENTENCE_FRAMES.md`) established that forward directional role prediction worked on real languages (`z = 6..12`), yet **0/112 cells passed** because of two instrument flaws diagnosed in `REPORT23` lines 74–75:
1. **Order-blind frame completeness (`0/336`):** Checking whether a sentence merely *contains* an entity-like unit and an action-like unit is invariant to permuting words inside the sentence, so it can never beat a within-sentence shuffle (`median z = +0.1`).
2. **Unstable greedy role assignment (`median ARI = 0.04`):** Discrete greedy optimization over hard role maps thrashing across local optima could not reproduce the same word-to-role map across two halves of a 35k-word corpus.

Round 145 (`23b`) repairs both flaws directly while keeping the test **100% blind** (no lexicon, no word weights, no English charges).

---

## 2. Repaired Method (`23b`: Spectral Ward Role Induction + Order-Sensitive Sentence Frames)

### Blind Role Induction (FIT Half Only)
- Take all unit types with `freq >= min_freq` (capped at top `V_max` types: `U1` words `V_max = 300, min_freq = 5`; `U2` glyphs/atomic units `V_max = 60, min_freq = 20`; `U3` word-parts `V_max = 180, min_freq = 10`). All rarer/unseen types map to `<RARE>` (`role = K`), so held-out scoring never drops tokens.
- Build the directional boundary-aware neighbor matrix over `(left-1, right-1)` immediate neighbors inside each sentence (with explicit sentence-start `^` and sentence-end `$` columns, top `C = 150` frequent context units -> up to `302` columns), apply positive PMI (PPMI), extract the top `d = min(12, rank)` singular vectors (`U * S^0.5`), L2-normalize each unit's vector, and cluster deterministically via **Ward hierarchical clustering** into `K = 7` distributional roles (matching Round 23's `R1` 7-role granularity; `K = 12` checked as a secondary sensitivity).
- Estimate the smoothed FIT-half **Order-Sensitive Role-Frame Grammar**:
  - Bigram transition probabilities `P_fit(r_t | r_{t-1})` with Laplace smoothing `alpha = 0.5`, including `^ -> r_1` (sentence-open) and `r_L -> $` (sentence-close).
  - Unigram role probabilities `P_fit(r_t)` with Laplace smoothing `alpha = 0.5`.

### Four Held-Out Metrics (Scored Strictly on Unseen EVAL Half)
1. **Predictive Fit (`ΔH_role`, bits/unit):** Held-out cross-entropy gain `H_unigram(EVAL) - H_bigram(EVAL)` using FIT-estimated parameters on EVAL sequences (`> 0` = role order predicts next role on unseen text).
2. **Order-Sensitive Frame Completeness (`OFC`, 0..1 — repairs Round 23's broken check):** For every EVAL sentence `s = (r_1, ..., r_L)` of length `L >= 4` (or `L >= 3` for `S3` single-word sentences), compare its FIT-grammar ordered log-likelihood `LL(s)` against `20` random within-sentence permutations of the exact same role multiset `{r_1, ..., r_L}`. `OFC` is the mean fraction of permutations strictly beaten by the real written order (ties `0.5`; pure chance = `0.500`).
3. **Cross-Half Role Stability (`ARI_split`, `NMI_split`):** Induce `K = 7` roles independently on FIT and on EVAL using the identical blind Ward algorithm, and compute Adjusted Rand Index (`ARI_split`) and Normalized Mutual Information (`NMI_split`) over all unit types frequent in BOTH halves.
4. **Gold POS Agreement (`NMI_gold`, `ARI_gold`, `U1` word units on UD treebanks only):** Compare the blind `K = 7` FIT-induced roles against collapsed 7-class Universal Dependencies gold UPOS tags (`NOUN/PROPN, VERB/AUX, ADJ, ADV, DET/PRON, ADP/CCONJ/SCONJ, OTHER`) on shared frequent EVAL words.

---

## 3. Multi-Way Compatibility Matrix (Unit × Sentence Boundary × Held-Out Split)

| Cell ID | Unit (`U`) | Sentence (`S`) | Compatible? | Nulls Tested |
|---|---|---|---|---|
| `U1+S1` | Whole word | Line (Voynich line-length skeleton for controls; true lines for Voynich) | YES | Within-line word shuffle (`30` seeds) |
| `U1+S2` | Whole word | Paragraph (Voynich paragraph skeleton / true paragraphs) | YES | Within-paragraph word shuffle (`30` seeds) |
| `U1+S_nat` | Whole word | Natural UD sentence (controls benchmark only) | YES (ctrl) | Within-sentence word shuffle (`30` seeds) |
| `U1+S3` | Whole word | Single word | **NO** | Excluded: single word has length 1 |
| `U2+S1` | Glyph / atomic unit | Line | YES | Both unit shuffle AND **word-preserving shuffle** (`30` seeds) |
| `U2+S3` | Glyph / atomic unit | **Single word** ([project hypothesis, see Research Questions in the ledger]) | YES | Within-word glyph shuffle (`30` seeds) |
| `U3+S1` | Word parts (`prefix / core / suffix`) | Line | YES | Both unit shuffle AND **word-preserving shuffle** (`30` seeds) |
| `U3+S3` | Word parts | **Single word** | YES | Within-word part shuffle (`30` seeds) |

**Held-Out Splits on Voynich (`H1–H4`):**
- `H1`: Interleaved odd vs even pages (whole book, matching random-half split on controls)
- `H2`: Cross-section (Herbal -> Non-Herbal: Stars + Biological + Pharmaceutical)
- `H3`: Cross-dialect (Currier A -> Currier B, and B -> A)
- `H4`: Cross-hand (Hand 2 -> Hand 3, within Currier B)

---

## 4. Blind Controls & Certification Gates (Run BEFORE Any Voynich Evaluation)

**Reference Languages (`N = 35,000` word tokens, masked to integer word IDs for `U1`, exact Voynich line/paragraph lengths):**
- `UD_Latin-PROIEL` (`la_proiel-ud-train.conllu`)
- `UD_Italian-ISDT` (`it_isdt-ud-train.conllu`)
- `UD_English-EWT` (`en_ewt-ud-train.conllu`)

**Negative Controls:**
- **`NC-BAG-OF-WORDS`:** Exact `UD_English-EWT` (`35,000` words) with word order randomized once inside every sentence/line (identical vocabulary, frequencies, sentence lengths, and sentence-level topics; ZERO word-order frame grammar).
- **`NC-TIMM-COPY`:** Synthetic local copy-and-vary line generator (reproduces Voynich-like adjacent near-repeats without sentence grammar).

**Certification Pass Gate (per `(U, S)` cell):**
A `(U, S)` cell is **CERTIFIED** for Voynich evaluation if and only if:
1. In **at least 2 of 3** natural languages (`Latin PROIEL`, `Italian ISDT`, `English EWT`):
   - Predictive Fit `ΔH_role >= 0.04` bits AND `z_fit >= 3.0` vs within-sentence shuffle,
   - Ordered Frame Completeness `OFC >= 0.58` AND `z_ofc >= 3.0` vs within-sentence shuffle,
   - Cross-Half Stability `ARI_split >= 0.15` AND `z_ari >= 3.0` vs within-sentence shuffle,
   - (For `U1` word cells only): Gold POS `NMI_gold >= 0.15` AND `z_gold >= 3.0` vs shuffled-text roles.
   - *(Note on `U2+S1` / `U3+S1`: we also report the word-preserving shuffle diagnostic so any cross-word sentence claim is strictly separated from word-internal spelling!)*
2. `NC-BAG-OF-WORDS` passes null check: `OFC in [0.47, 0.53]`, `|z_fit| < 2.5`, `|z_ofc| < 2.5` (zero false positives).

---

## 5. Pre-Specified Voynich Verdicts (Evaluated ONLY on Certified Cells)

- **Word-Level Sentence Frames (`U1+S1`, `U1+S2`):**
  - `NATURAL_LANGUAGE_SENTENCE_FRAMES`: Voynich meets `OFC >= 0.65`, `ΔH_role >= 0.10` bits, and `ARI_split >= 0.25` (comparable to Latin/Italian/English) across `H1` and transfers across `H2/H3/H4`.
  - `WEAK_LOCAL_LINE_ORDER_BELOW_PROSE`: Voynich beats its own within-line shuffle (`z >= 3.0`) on `H1` (consistent with C10 mild word-to-word structure), yet sits far below all 3 natural languages on `OFC` and `ΔH_role` and/or collapses across sections/dialects (`H2/H3`).
  - `NO_WORD_LEVEL_SENTENCE_FRAMES`: Voynich fails to beat its within-line/within-paragraph shuffle (`z < 3.0` or `OFC < 0.55`).
- **Word-as-Sentence Subword Frames (`U2+S3`, `U3+S3`):**
  - Compare Voynich's `ΔH_role`, `OFC`, and `ARI_split` directly against Latin, Italian, and English under the exact same `U2+S3` / `U3+S3` framing (testing quantitatively the hypothesis the project owner proposed: [project hypothesis, see Research Questions in the ledger]).
