> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 148 — Wave-4 Proposals J & K: Equal 3-Slot Mechanism Test & Compression vs. Verbose Expansion Word-Cluster Entropy

**Date:** 2026-11-24  
**Source:** `PREREG_OWNER_IDEAS_WAVE3_TEST_PROPOSALS.docx` (Wave-4 Proposals J & K, post-R146)  
**Scope:** Purely structural, information-theoretic, and mechanistic simulation measurements. Zero decipherment claims, zero assigned meanings, zero translations.  
**Blind-Control Rule:** All mechanistic generators (`M1` Compressed Phrase Shorthand, `M2` Faceted 3-Attribute Slot Code, `M3` Verbose/Template Cipher) plus natural-language (`Latin PROIEL`, `Italian ISDT`, `English EWT`) and `NC-BAG-WORDS` controls MUST pass their separation gates BEFORE Voynich is evaluated on Proposal K's `K = 15..35` Ward-cluster entropy battery.

---

## 1. Competing Generative Mechanisms (Matched at `N = 35,000` Tokens on Exact Voynich Line-Length Skeleton)

All three mechanistic models emit **Voynich-shaped slotted tokens** over the same `prefix + medial + suffix` character inventory so word-length and surface orthography are matched:

1. **`M1_COMPRESSED_SHORTHAND` ("Longer Book" — Compressed Multi-Word Phrase Shorthand):**
   - Source: `UD_Latin-PROIEL` (`M1_latin`) and `UD_Italian-ISDT` (`M1_italian`).
   - Mechanism: Group every `2` consecutive natural-language words `(w_a, w_b)` into **1 compressed slotted token** `[P(w_a_head) + M(w_a_stem/w_b_head) + S(w_b_tail)]` where each slot encodes deterministic morphological/lexical features of its constituent word using disjoint slot alphabets (producing `~4,500–8,000` distinct slotted types per `30k` tokens).
2. **`M2_FACETED_BARCODE` (Faceted 3-Attribute Slot Code — "Barcode"):**
   - Mechanism: Each token encodes `3` domain attributes `(a_init, a_med, a_fin)` mapped deterministically to 3 ordered slot strings (`init` ∈ 12 prefixes, `med` ∈ 18 cores, `fin` ∈ 14 endings -> up to `3,024` base combos, expanded via sub-slot modifiers to `~5,500–6,500` types per `30k` tokens).
   - Two variants:
     - **`M2a_BARCODE_TOPIC`**: All 3 attributes `(a_init, a_med, a_fin)` are drawn from a page/line-scoped latent topic mixture (`8` topics transitioning slowly across lines) + mild within-line lag-1 Markov coupling across neighboring tokens (resetting at line breaks).
     - **`M2b_BARCODE_MARKOV`**: Each attribute slot `(a_init, a_med, a_fin)` obeys a mild within-line lag-1 Markov transition (`P(slot_t | slot_{t-1})`) resetting at line breaks (zero page-level topic drift).
3. **`M3_VERBOSE_CIPHER` ("Shorter Book" — Verbose / Template Cipher, Naibbe-Style):**
   - Source: `UD_Latin-PROIEL` (`M3_char_latin`) and `UD_Italian-ISDT` (`M3_char_italian`), plus bigram/syllable expansion (`M3_bigram_italian`).
   - Mechanism:
     - **`M3a_VERBOSE_CHAR`:** Each single plaintext character `c` (24-letter alphabet, word spaces stripped or mapped to a space-word) is expanded homophonically (`1–4` slotted Voynich-like codewords per letter, drawn from a rigid prefix-core-suffix template) into **1 whole Voynich-shaped word** (`~60–100` types for pure homophonic; ALSO test **`M3a_VERBOSE_POLY`** with `300` homophones + context-conditioned slot inflection so vocabulary scales up to `~1,500–3,000` types!).
     - **`M3b_VERBOSE_BIGRAM`:** Each plaintext 2-letter bigram (top `400` Italian bigrams + rare fallback) is mapped homophonically (`1–5` slotted codewords) to **1 whole Voynich-shaped word** (`~1,200–2,000` types).

---

## 2. Proposal J — Equal 3-Slot (`init ≈ med ≈ fin`) Context-Prediction Mechanism Test

Run the exact certified Round 144 Arm 2 protocol (`eval_positional_semantics` from `scripts144/144_controls.py`: centered PPMI SVD-24, word-length baseline `M_len`, order-blind `M_bag`, slot-aware `M_pos`, single-slot ablations `gain_init, gain_med, gain_fin`, `(len, freq)` stratified permutations) AND Round 145 `U2+S1 WP_null` + `U2+S3 OFC` on every mechanistic corpus (`M1`, `M2a`, `M2b`, `M3a`, `M3b`).

### Metrics & Pass/Falsification Gate (Proposal J)
- **`slot_balance = min(gain_init, gain_med, gain_fin) / max(gain_init, gain_med, gain_fin)`** (defined when all 3 single-slot gains `> 0.01`; Voynich observed: `0.142 / 0.151 = 0.940` atomic, `0.129 / 0.140 = 0.921` raw; all 7 natural languages observed in R144: `0.015–0.431`).
- **`WP_null` (`U2+S1` word-preserving shuffle `z_fit`):** Strict word-boundary cutoff requires `WP_null z_fit <= +2.0` (Voynich observed: `-1.7` to `-0.1`).
- **Mechanism Discrimination Gate:** A generative mechanism is compatible with Voynich's R144 + R145 profile if and only if it simultaneously achieves:
  1. `gain_pos >= 0.12` (`z_gain >= 5.0`),
  2. **`slot_balance >= 0.75`** (equal 3-slot contextual weight),
  3. `U2+S3 OFC >= 0.88` (strict internal slot order), AND
  4. `U2+S1 WP_null z_fit <= +2.0` (strict word-boundary cutoff).

---

## 3. Proposal K — Compression ("Longer Book") vs. Verbose Expansion ("Shorter Book") Word-Cluster Entropy Test

Using Round 145's deterministic directional PPMI-SVD Ward clustering (`induce_roles_ward` from `scripts145/145_controls.py`), cluster word types (`freq >= 5`, top `V_max = 400`) on the **FIT half** (even lines/pages) into **`K in {15, 20, 25, 30, 35}`** distributional equivalence classes, and score on the **unseen EVAL half** (odd lines/pages):
- **`dH_2(K)`** (bits/word): held-out class-bigram cross-entropy reduction `H_uni(EVAL) - H_bi(EVAL)` using FIT-estimated smoothed class transitions (`alpha = 0.5`).
- **`dH_3(K)`** (bits/word): held-out class-trigram cross-entropy reduction `H_uni(EVAL) - H_tri(EVAL)` (interpolated `0.6 * P_tri + 0.4 * P_bi`).
- **`ARI_split(K)`**: cross-half stability of the `K` Ward word clusters across shared frequent words.
- **Null:** `30`-seed within-line word-order shuffle (re-inducing `K` clusters from scratch on every shuffle!).

### Blind Separation Controls & Gates (Proposal K — Run BEFORE Voynich `K = 15..35` Evaluation)
1. **`PC-VERBOSE-SEPARATION`**: Both `M3a_VERBOSE_CHAR` (`latin` & `italian`, 1 plaintext letter -> 1 slotted word) MUST yield **HIGH `dH_2(K=25) >= 0.25 bits`** (`z >= 10.0`), cleanly separating verbose 1-letter expansion from `M1_COMPRESSED_SHORTHAND` and `M2_FACETED_BARCODE`!
2. **`PC-COMPRESSED-LOW-DH`**: `M1_COMPRESSED_SHORTHAND` and `M2_FACETED_BARCODE` MUST yield **LOW `dH_2(K=25) <= 0.12 bits`** (clean gap `>= 0.15 bits` below `M3a_VERBOSE_CHAR`!).
3. **`NC-BAG-WORDS`**: Shuffled English EWT MUST yield `dH_2(K=25) <= 0.01 bits` (`|z| < 2.5`) across all `K in {15, 20, 25, 30, 35}`.

### Pre-Specified Voynich Verdicts (Proposal K — Full, Currier A, Currier B)
- **`VERBOSE_CHAR_EXPANSION_COMPATIBLE`**: Voynich `dH_2(K=25) >= 0.20 bits` (sits in the `M3` verbose-expansion band).
- **`COMPRESSED_OR_FACETED_LOW_CLUSTER_ENTROPY`**: Voynich `dH_2(K=25) <= 0.08 bits` paired with high type inventory (`~6,336` types/30k) and `slot_balance >= 0.75` (ruling out 1-letter-per-word verbose expansion and locating Voynich in the compressed-shorthand / faceted-slot-code regime).
- **`INTERMEDIATE_PROSE_OR_BIGRAM_REGIME`**: Voynich `dH_2(K=25) in (0.08, 0.20)` bits.
