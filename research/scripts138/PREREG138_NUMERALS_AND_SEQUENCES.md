> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 138: "Where Are the Numbers?" — Closed-Class Quantity Slots, `daiin` Within-Dialect Profile, Zodiac 30-Label Sequences, Margin Sequences, and Quire-Order Gallows (`#170`)

- **Issue**: `source issue #170` (the project owner's question on numerals, number words, `daiin`, zodiac 30-figure day numbers, margin sequences `f49v/f66r/f75v/f76r`, and paragraph-opener gallows as diary/account numbers)
- **Date**: 2026-11-24
- **Scope**: Purely distributional, structural, and sequential measurements. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive and negative controls (`scripts138/1381_controls_pilot.py`) are executed and verified (`all_controls_pass == True`) BEFORE running any real Voynich numeral test (`scripts138/1382_run_voynich.py`).

---

## 1. Five Preregistered Arms

### Arm 1 — Closed-Class Quantity / Number-Word Slot Search (`#170` Test 1)
- **Model**: A closed class of small cardinals (`1..6` or `i..vi`) in recipe/chronicle prose forms a tight right-context substitutable cluster of `k = 6` words (`freq >= 15`) that:
  1. Share a **high mean pairwise TF-IDF right-neighbour cosine** (`mean_cos_R`) because they precede the same repeated unit/measure/noun words (`uncias, partes, dies, annos, ...`),
  2. Have **high right-neighbour concentration** (top-10 right neighbours cover a large fraction `top10_R` of their tokens), AND
  3. **Avoid intra-cluster bigrams** (`intra_ratio = observed / independent_expected <= 0.50`, since `"two three"` is rare compared to `"two ounces"`).
- **Primary score**: `num_slot_score(C) = mean_cos_R(C) * mean_top10_R(C)` maximized over greedy `6`-word clusters satisfying `intra_ratio <= 0.50` among the top `250` words (`freq >= 15`), tested against `N = 200` word-order-shuffled nulls of the same token stream.
- **Evaluated on**: Voynich running text (all), `stars` (recipes, `11,643` tokens), `herbal + pharmaceutical`, AND Latin `bede` (which contains real Latin/Roman numerals as a real-text benchmark).

### Arm 2 — `daiin` as Candidate Number / Quantity Word (`#170` Comment 1)
1. **Within-Currier-A and within-Currier-B section enrichment**: Remove the Currier A/B dialect confound completely by testing `daiin` per 1k words across sections strictly within Currier A pages (`herbal` vs `pharmaceutical` vs `text_only` vs `cosmological`) and strictly within Currier B pages (`herbal` vs `biological` vs `stars` vs `cosmological`) against `N = 5,000` within-dialect page-label permutations (chi-square / range test).
2. **`i`-stroke family (`dan, dain, daiin, daiiin, daiiiin`)**: Check whether `daiin > dain` (non-monotonic peak at `ii`, opposite to `1 > 2 > 3 > 4` small numerals) holds inside EVERY section and EVERY Davis hand.
3. **`daiin` vs Blind Plant Counts (`results59/counts.json`, `119` herbal pages)**: Spearman correlation of per-page `daiin` count AND `daiin` rate (per 100 words, controlling for page length) against all primary blind plant counts (`leaves`, `flowers`, `roots`, `stems`, etc.), Holm-corrected across features.

### Arm 3 — Zodiac 30-Figure Ring Labels as Incrementing Day Numbers (`1..30`) (`#170` Test 3)
- Across all `12` zodiac folios (`f70v1`–`f73v`, `350` labels) and the `6` full ~30-label folios (`f72r2`, `f72v1–3`, `f73r–v`):
  1. **Sequential smoothness (`adj_edit_dist`)**: Mean normalized Levenshtein distance between consecutive labels `(w_i, w_{i+1})` around each wheel (smaller = smooth incrementing series like `i, ii, iii, ...` or `a1, a2, a3, ...`).
  2. **Periodic decade/pentad repetition (`lag10_sim`, `lag5_sim`)**: Mean 2-char suffix match rate at lag `10` and lag `5` (as positional numerals `1/11/21` share units digits).
  3. **Cross-folio rotational prefix/suffix alignment (`cross_folio_rot_sim`)**: Mean best-rotation 2-char prefix+suffix match across all `6` full ~30-label folios.
- **Null (`N = 2,000`)**: Independent within-folio random permutations of each wheel's label order.

### Arm 4 — Margin Sequences (`f49v`, `f66r`, `f75v`, `f76r`) & Facing-Page Alignment (`#170` Comments 7–10)
1. **Facing-page `f75v` (`s l l o r s`) vs `f76r` (`s d q s o l k r s`)**: Exact permutation test (`N = 5,000`) of LCS length and shared boundary (`start == end`) across all `6` pairs of `{f49v, f66r, f75v, f76r}`.
2. **Line alignment on `f49v` (`26` marks), `f76r` (`9` marks), and `f75v` (`6` marks)**:
   - On `f49v` (1 margin mark per paragraph line): does the margin glyph equal the adjacent line's first glyph, occur inside the first word, or couple to the line's initial glyph class (mutual information) beyond `N = 5,000` row permutations?
   - On `f76r` (`9` marks) and `f75v` (`6` marks): do marked lines have unusual spacing regularity (`CV` of line-index gaps vs random `k`-subsets), paragraph-start enrichment, or line-initial glyph match vs `N = 5,000` random line subsets?
3. **`f66r` left-margin `15` short words (`rary..raral`)**: Main-text recurrence counts, section concentration (chi-square vs main-text word totals), and page clustering.

### Arm 5 — Paragraph-Opener Gallows Sequence in Quire Order (`#170` Comment 5)
1. **Within-quire sequential structure**: Over all `740+` paragraphs ordered within their physical quires (`A..T`), test lag-1 successor MI (`MI(g_t, g_{t+1})`), lag-1 match rate, and periodicities (`lag = 7, 12`) against `N = 3,000` within-quire permutations.
2. **Ledger-style topic/vocabulary coupling**: Within each `(section, currier_language)` stratum, test whether paragraphs sharing the same opener gallows (`p, f, t, k, none`) have higher mean pairwise word Jaccard than paragraphs with different opener gallows (`N = 2,000` within-stratum opener permutations).

---

## 2. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-NUM-SLOT`** | Plant `6` synthetic quantity words (`q1..q6`, Zipfian counts, avoiding `q_i q_j` pairs) before `8` repeated unit nouns at `3%` token rate into shuffled Voynich (`20` seeds) | Detector recovers `>= 5/6` planted numerals (`recall >= 0.83`) and beats null at `p < 0.01` in `>= 90%` of seeds |
| **`NC-NUM-SHUF`** | `30` pure word-order-shuffled Voynich corpora (no planted numerals) | FPR at `alpha = 0.05` `<= 0.10` |
| **`PC-ZOD-NUM`** | `12` wheels labeled with rotated Roman numerals (`i..xxx`) AND `12` wheels labeled with noisy positional base-10 strings (`a1..c0`) | Both pass `p < 0.005` on `adj_edit_dist` or `lag10_sim` |
| **`NC-ZOD-SHUF`** | `50` shuffled copies of the real zodiac label wheels | FPR at `alpha = 0.05` `<= 0.10` |
| **`PC-QUIRE-SEQ`** | Synthetic quire-ordered paragraph openers with a noisy `7`-cycle (`70%` faithful) + ledger-topic vocabulary coupling | Both `MI/lag-7` and ledger coupling pass `p < 0.01` (`>= 95%` power across `20` seeds) |
