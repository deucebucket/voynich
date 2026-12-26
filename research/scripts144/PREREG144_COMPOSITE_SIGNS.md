> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 144 — Composite-Sign Hypothesis (#181)

**Date:** 2026-11-24  
**Issue:** `source issue #181` (the project owner: [project hypothesis, see Research Questions in the ledger] / pre-1450 Hudd zodiac + ruling-planet co-occurrence)  
**Scope:** Strictly structural, distributional, and geometric measurements. Zero decipherment claims, zero assigned word meanings, zero translations.  
**Blind-Control Rule:** All positive and negative controls in `scripts144/144_controls.py` MUST be run and pass their preregistered gates BEFORE any Voynich or real pre-1450 Hudd evaluation is computed.

---

## Arm 1 — Linearised Composite-Sign Word Structure vs Natural Alphabets & Syllabaries

### Question
Does a Voynich word's internal structure (entropy drop, positional slot rigidity, directional ordering, repeat avoidance, vocabulary size, slot recombination) sit closer to **single linearised composite signs** (e.g., Hangul syllable blocks decomposed into jamo, Ge'ez fidel decomposed into C+V, Chinese pinyin+tone syllables, Vietnamese/Tibetan syllables, Cistercian 4-slot numerals) or **multi-block decomposed composite words** (Korean jamo words, Ge'ez/Indic C+V words), rather than **alphabetic/abjad languages**?

### Corpora (matched at `N = 30,000` tokens per corpus)
- **Group A — Single-Block Linearised Composites (7):**
  1. `hangul_block_jamo` (Hangul single syllables from `korean_bible__syllable.json` decomposed via Unicode NFD into explicit positional `(L, V, [T])` jamo)
  2. `hangul_block_shared` (same Hangul single syllables, mapping phonetically shared onset/coda consonants to a shared consonant inventory)
  3. `geez_block_cv` (single Ge'ez fidels from `geez__fidel.json` decomposed into `(C, V)`)
  4. `chinese_pinyin_tone` (`data15/corpora/chinese_classical.json`)
  5. `vietnamese_syll` (`data15/corpora/vietnamese_bible.json`)
  6. `tibetan_syll` (`data15/corpora/tibetan_classical.json`)
  7. `cistercian_4slot` (synthetic Zipfian stream of 4-slot Cistercian numerals `1..9999`, 2–4 active slots per token)
- **Group B — Multi-Block Decomposed Composite Words (5):**
  `korean_word_jamo`, `geez_word_cv`, `hindi_word_cv`, `sanskrit_word_cv`, `kannada_word_cv`
- **Group C — Whole-Sign Syllabaries / Logograms (3):**
  `korean_syllable_blocks`, `geez_fidel_blocks`, `chinese_hanzi`
- **Group D — Alphabetic & Abjad Languages (11):**
  `latin_bede`, `latin_caesar`, `italian_dante`, `italian_prose`, `german_luther`, `old_french`, `greek_nt`, `czech_kralice`, `armenian_classical`, `hebrew_biblical`, `arabic_quran`

### Six Intrinsic Word-Structure Features (Zero Layout/Line-Position Confound)
1. `h1_minus_h2`: `H(c) - H(c_t | c_{t-1})` computed over word sequences padded with `^` and `$`.
2. `slot_rigidity`: `1 - sum_c p(c) H(q | c) / log2(4)` where `q in {0,1,2,3}` is the normalized character position quartile inside tokens of length `>= 2`.
3. `order_dag_consistency`: token-weighted mean of `max(n(a<b), n(b<a)) / (n(a<b) + n(b<a))` across all distinct symbol pairs `(a, b)` co-occurring within the same token at least `20` times.
4. `repeat_ratio`: fraction of tokens (length `>= 2`) containing at least one repeated symbol, divided by the mean over `20` length-matched random-draw nulls from the corpus's own character unigram distribution.
5. `log10_types_30k`: `log10` of distinct word types in the `30,000`-token slice.
6. `edge_nmi`: normalized mutual information `I(first_char; last_char) / sqrt(H(first) * H(last))` on tokens of length `>= 2` (measures edge coupling vs free recombination).

### Blind Controls & Gates (Arm 1)
- **`PC-LIN-CLASS`**: Leave-one-corpus-out nearest-centroid classification (standardized on Group A ∪ Group D) separating Group A (Single-Block Linearised Composites, `n = 7`) from Group D (Alphabets, `n = 11`).
  - **Pass gate:** Balanced accuracy `>= 0.85` AND `ROC-AUC >= 0.90` on the composite-vs-alphabet discriminant axis (defined on the 4 purely internal-order features `h1_minus_h2, slot_rigidity, order_dag_consistency, repeat_ratio` as well as all 6 features).
- **`NC-ALPHA-HELD`**: Held-out second 30k-token slices of `german_luther`, `czech_kralice`, `greek_nt` (and second half of `italian_dante`/`latin_bede` at 15k) classified against the Group A vs Group D centroids.
  - **Pass gate:** `0` alphabetic held-out slices misclassified as Single-Block Linearised Composites.

### Voynich Evaluation (Arm 1 — Only After Controls Pass)
Evaluate `voynich_raw` (1-char EVA), `voynich_atomic` (22-unit EVA: `qo, ch, sh, cth, ckh, cph, cfh, ...` + single chars), `voynich_currier_A`, and `voynich_currier_B` (matched at `N = 30,000` for full, `N = 10,000` for A/B with matched-N reference centroids). Report standardized Euclidean distance to every group centroid AND per-feature z-scores relative to Group A and Group D.

---

## Arm 2 — Positional-Composition Semantics (`(piece, slot) -> external context` on Held-Out Word Types)

### Question
Does placing a symbol in a specific word slot (`init`, `medial`, `final`) additively predict the word's **external neighbor context** across **unseen word types** (as in compositional slot systems and productive affixation), AND does slot-aware coding beat an order-blind bag-of-symbols model?

### Method (Pre-Voynich Calibration Amendment 1)
*Blind pilot finding before Voynich evaluation:* Uncentered PPMI SVD vectors share a positive first singular vector (giving intercept-only `cos ~ 0.27`), and raw character-count sums leak word length (function words are shorter than content words, giving `z_pos = +3.23` on `NC-ARBITRARY-WORDS` even when `delta_slot = -0.0022`). Therefore, BEFORE touching Voynich, we standardize Arm 2 as follows:
- Restrict to word types occurring `>= 5` times in the corpus.
- Build an external context matrix over the top `200` most frequent words (`left-1` and `right-1` neighbor counts -> `400` columns), apply positive PMI (PPMI), extract the top `d = 24` singular vectors (`U * S^0.5`), **center each column (`Y <- Y - mean(Y)`)**, and L2-normalize each word type's centered context vector `y_w` (so a mean-only predictor scores `0.000`).
- Evaluate via **5-fold cross-validation over WORD TYPES** (strictly OOV test words; zero word-identity overlap between train and test folds!):
  - **`M_len`**: Ridge regression on word-length one-hot indicators (`L = 1..10+`) ONLY (length baseline).
  - **`M_bag`**: Ridge regression on order-blind unigram character counts (L1-normalized to unit sum so length is separated) + word-length indicators.
  - **`M_pos`**: Ridge regression on positional features `(char, slot)` for `slot in {init, med, final}` (medial L1-normalized) + edge bigrams `(init_bg, final_bg)` + word-length indicators.
  - **Slot ablations**: `M_init_only`, `M_med_only`, `M_final_only` (each paired with word-length indicators, reporting gain above `M_len`).
- Primary metrics:
  - `gain_pos = cos(M_pos) - cos(M_len)`: pure subword positional predictive gain above word length.
  - `delta_slot = cos(M_pos) - cos(M_bag)`: pure slot-order gain above order-blind bag-of-symbols.
  - `z_gain`, `p_gain`, `z_delta`, `p_delta`: exact permutation test (`200` permutations permuting word-string-to-context mappings within `(length_bin, freq_quintile)` strata).

### Blind Controls & Gates (Arm 2)
- **`PC-POS-COMP-SYN`**: Synthetic 4-slot positional-composition corpus (`35,000` tokens, `~1,800` word types) where each word is drawn from 4 positional slots `(S0, S1, S2, S3)` sharing the same 12-symbol alphabet, and the `(symbol, slot)` pair additively determines which of 6 syntactic classes the word belongs to (driving left/right Markov transitions).
  - **Pass gate:** `gain_pos >= 0.25`, `z_gain >= 5.0` (`p <= 0.01`), AND `delta_slot >= 0.10` (`z_delta >= 5.0`, `p <= 0.01`).
- **`PC-POS-NAT`**: Natural inflected languages (`latin_bede`, `italian_dante`) — expected positive `gain_pos` (`z_gain >= 5.0`) and `delta_slot > 0` (`z_delta >= 3.0`).
- **`NC-ARBITRARY-WORDS`**: Exact `latin_bede` text with every distinct word type bijectively replaced by a random length-matched string drawn from Latin character unigrams (identical syntax, identical word frequencies, identical word lengths, zero subword positional semantics).
  - **Pass gate:** `|z_gain| < 2.5` (`p_gain >= 0.02`), `|z_delta| < 2.5` (`p_delta >= 0.02`), and `gain_pos <= 0.03`.

### Voynich Evaluation (Arm 2 — Only After Controls Pass)
Run on `voynich_running` (full, Currier A, Currier B; both `eva_raw` and `eva_atomic`), reporting `cos_pos`, `cos_bag`, `delta_slot`, `z_perm`, and the `init / med / final` slot ablation profile alongside `latin_bede`, `italian_dante`, `korean_word_jamo`, and `hangul_block_jamo`.

---

## Arm 3 — Pre-1450 Hudd Merchant Marks: Zodiac + Ruling-Planet Co-Occurrence

### Question
Across pre-1450 Bristol merchant marks (`data31/merchant_marks/`, `n = 241`), do traditional Ptolemaic zodiac + ruling-planet pairs (`Aries-Mars, Taurus-Venus, Gemini-Mercury, Cancer-Moon, Leo-Sun, Virgo-Mercury, Libra-Venus, Scorpio-Mars, Sagittarius-Jupiter, Capricorn-Saturn, Aquarius-Saturn, Pisces-Jupiter`) co-occur as visual sub-components inside the same mark more often than non-ruling zodiac×planet pairs?

### Method (Oriented-Stroke Sub-Component Template Matching)
- Load all RGBA PNGs (`alpha > 128` ink mask!) for the 12 zodiac signs and 7 classical planets (+ medieval `jupiter_4form` tested both as alternative and pooled max with `♃`) from `data32/planetary_zodiac/png/` and all pre-1450 marks from `data31/merchant_marks/marks/`.
- Extract 4-orientation stroke edge maps (`0°, 45°, 90°, 135°` via Sobel gradient magnitude binned into 4 orientation channels, dilated slightly via Gaussian/distance transform on a `64×64` canvas) so dense marks cannot trivially match every template.
- For each `(mark M, template T)`, compute the best **oriented-stroke sub-component match score** `S(M, T)` over scales `s in {0.32, 0.44, 0.58}` and translations `(dx, dy)` inside the mark bounding box via normalized 4-channel cross-correlation on skeletonized/edge-thinned maps (fast FFT / `cv2.matchTemplate` per orientation channel, summed and normalized by template stroke energy!).
- Remove mark-density and template-complexity confounds by **double standardization**:
  1. Within each mark `M`, z-score the 12 zodiac scores -> `Z_z(M, z)` and the 7 planet scores -> `Z_p(M, p)`.
  2. Across marks, z-score each template column so no single generic shape (e.g., simple circle/cross) dominates.
- **Rulership Co-Occurrence Statistic**:
  - Primary `R_corr`: mean Pearson correlation `corr_M(Z_z(M, z), Z_p(M, p))` across the `12` ruling `(z, p)` pairs MINUS mean across the `72` non-ruling `(z, p)` pairs.
  - Secondary `R_top1`: fraction of marks whose top-1 zodiac `z*(M)` and top-1 planet `p*(M)` form a ruling pair (null expectation `12 / 84 = 14.29%`).
  - Significance: exact `5,000`-permutation test permuting the zodiac-to-planet rulership assignment across the 12 signs (preserving the `2,2,2,2,2,1,1` planet-rulership multiplicities).

### Blind Controls & Gates (Arm 3)
- **`PC-HUDD-RULER`**: `120` synthetic merchant marks (central vertical staff + 1 random crossbar/hook distractor + **1 planted ruling `(zodiac, planet)` pair** from `data32/planetary_zodiac/png/` placed at random scale `0.34..0.56`, slight `±6°` jitter, and distinct attachment positions on the staff).
  - **Pass gate:** `R_corr` permutation `p <= 0.005` (`z >= 3.5`) AND `R_top1 >= 0.45` (vs `0.143` chance).
- **`NC-HUDD-RAND`**: `120` synthetic merchant marks with the exact same staff+distractor construction, but `(zodiac, planet)` drawn **independently at random** (zero rulership coupling), repeated across `10` independent seeds.
  - **Pass gate:** `<= 1/10` seeds false-positive at `p < 0.05` (and seed-0 `p >= 0.05`).

### Real Pre-1450 Hudd Evaluation (Arm 3 — Only After Controls Pass)
Run on all `241` pre-1450 Hudd marks (`pre1450 == True` in `data31/merchant_marks/index.json`), testing BOTH `jupiter_u2643` and `jupiter_4form` (and reporting Hudd `#211` specifically as a named check!), plus visually inspect a contact sheet (`results144/hudd_top_zodiac_planet_matches.jpg`) showing the top-12 matched marks with bounding-box overlays.

---

## Pre-Specified Verdicts
- **Arm 1:** `LINEARISED_COMPOSITE_MATCH` (Voynich closer to Group A than Group D AND within Group A 95% radius on all 6 features), `HYBRID_SLOT_GRAMMAR_NOT_SINGLE_BLOCK` (Voynich matches Group A on internal order/rigidity/entropy drop but diverges sharply on vocabulary size / multi-unit recombinatorics), or `ALPHABETIC_MATCH`.
- **Arm 2:** `POSITIONAL_COMPOSITIONAL_CONTEXT` (`z_perm >= 3.0`, `delta_slot > 0` at `p < 0.01` on held-out word types) vs `NON_POSITIONAL_OR_WORD_ARBITRARY`.
- **Arm 3:** `HUDD_ZODIAC_RULER_ENRICHED` (`p <= 0.01` on `R_corr` AND visual audit confirms real matched shapes) vs `HUDD_ZODIAC_RULER_NULL`.
