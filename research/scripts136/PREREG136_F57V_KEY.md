> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Preregistration 136: `f57v` as a Key — Alphabet-Order Alignment, Cross-Ring Volvelle Structure, Margin Subsequences, and Matching Wheels (`#182`)

- **Issue**: `source issue #182` (the project owner's question on `f57v`'s 4-repeat 18-symbol Ring 3 as a key, Lullian/volvelle wheel, or cross-folio sequence)
- **Date**: 2026-11-24
- **Scope**: Purely structural, sequential, and geometric measurement. **No decipherment claims and no assigned meanings.**
- **Blind rule**: All positive (`PC-ALPHA-ORDER`: Greek vs Cyrillic & Latin vs Greek in true alphabet order; `PC-FREQ-ORDER`: Italian `dante` frequencies aligned to Latin `bede` alphabet order; `PC-SUBSEQ`: noisy 50%-signal subsequences of Ring 3) and negative (`NC-SHUF-RING`: shuffled Ring-3 orders) controls (`scripts136/1361_controls_pilot.py`) are executed and audited BEFORE computing real Voynich `f57v` alignment scores (`scripts136/1362_run_voynich.py`).

---

## 1. Motivation & Exact `f57v` Ring-3 Sequence

Folio `f57v` (`results26/f57v_symbols/positions.json`) has `4` concentric rings (`f57v:2..5`); Ring 3 (`f57v:3`) carries an 18-symbol canonical sequence repeated `4` times around the circle:
`SEQ18 = ['o', 'l', 'd', 'r', 'v', 'x', 'k', 'm', 'f', '@169', 'v', 't', 'r', '@170', '@171', 'y', 'c', '@172']`
(with `f` in repeats 1–2 and `p` in repeats 3–4, `16` distinct glyph types; `r` and `v` occur twice). Round 118 Arm 2 established that `f57v` Ring 3 and `f66r`'s margin column share `11/16` unordered symbol types (`p = 0.0028`, the only two folios carrying `@169;` and `@172;`). Round 136 tests all four structural questions in `#182`:

---

## 2. Four Preregistered Arms

### Arm 1 — Alphabet-Order Shape Alignment (`#182` Test 1a)
- Using all ordered historical alphabets with `>= 12` distinct letters from `scripts45`'s rendered `letter_pool()` (Latin, Greek, Hebrew, Arabic abjad, Cyrillic, Glagolitic, Gothic, Armenian, Georgian, Coptic, Runic, Ogham, Phoenician, etc.), compute the `18 × L` pairwise registered shape-distance matrix `D_reg(Ring3[i], Alpha[j])` (using Round 130's certified fixed-orientation `D_reg` on `f57v` Ring-3 crops from `results26/f57v_symbols/crops.npz` / Font v3 SVGs vs alphabet masks).
- Score each alphabet over all `18` circular rotations × `2` directions (clockwise & counter-clockwise) by:
  1. **Primary (`sim_dp`)**: Monotonic cognate-similarity subsequence alignment (`S_ij = exp(-(D_reg(i, j) / 0.18)^2)`, allowing non-cognate skips in both ring and alphabet, maximizing total ordered cognate similarity — handles real historical insertions/deletions like Cyrillic `Б/Ж/Й` or Latin `J/Q/W`).
  2. **Secondary (`contig_d`)**: Minimum mean `D_reg` over contiguous circular alphabet windows of length `18`.
- **Null (`N = 500`)**: Randomly permute the **order** of Ring 3's 18 symbols (holding the exact 18 Voynich shapes and the exact alphabet fixed — strictly isolating **alphabetical order** from generic shape overlap!). Holm-corrected across all `30` tested alphabets.

### Arm 2 — Order-Only Frequency-Profile Alignment (`#182` Test 1b)
- Without using shapes at all: assign each slot `i` of `SEQ18` its Voynich main-text unigram frequency `f_voy(SEQ18[i])`, and align (across all `18 × 2 = 36` circular shifts & directions) against linear contiguous 18-letter windows of traditional alphabet-order letter-frequency profiles of Latin (`bede`), Italian (`dante`), German (`herbarium`), French, English, Occitan, Greek, and Hebrew (using Pearson `r` on `sqrt(freq)` so both common and rare letters contribute cleanly without wraparound distortion).
- **Null (`N = 2,000`)**: Random permutations of `SEQ18`'s circular order; Holm-corrected across languages.

### Arm 3 — Cross-Ring Volvelle Structure, Margin-Column Order Carryover & Main-Text Transitions (`#182` Tests 2 & 3)
- **(3a) `f57v` Ring 3 vs `f57v` Rings 2, 4, 5**: Test whether `f57v:5` (which shares `13/16` symbol types with Ring 3!), `f57v:2`, or `f57v:4` preserve Ring 3's **circular order** via (i) circular directed & undirected adjacent-bigram hit count (`ADJ_circ`) and (ii) circular Longest Common Subsequence (`LCS_circ`, best over all 18 rotations × 2 directions), against `N = 5,000` random permutations of each target sequence! Also check whether the `f → p` switch between halves `(repeats 1–2 vs 3–4)` of Ring 3 aligns with a vocabulary/symbol-rate break between the two halves of Rings 2, 4, or 5.
- **(3b) `f57v` Ring 3 vs Margin Columns (`f66r`, `f76r`, `f49v`, `f75v`)**: Test whether `f66r`'s 34-symbol margin column (including `f, @169;` and `c, @172;`) and `f76r`/`f49v`/`f75v` preserve Ring 3's **sequential order** (`ADJ_circ`, `LCS_circ`) beyond `N = 5,000` random permutations of each margin column's own symbols!
- **(3c) `f57v` Ring 3 vs Main-Text Word-Initial & Line-Initial Transitions**: Test whether circularly adjacent Ring-3 pairs `(s_i -> s_{i+1})` are enriched as consecutive line-initial or word-initial glyph transitions in Voynich running text vs `N = 2,000` random permutations of `SEQ18`.

### Arm 4 — Matching Wheels Across All Circular Diagrams (`#182` Comment 1)
- Compare `f57v`'s rings (`f57v:2..5`) against every other circular/ring diagram folio (`f67r1, f67r2, f68r1–3, f68v1–3, f69r, f69v, f70r1–2, zodiac f70v–f73v, rosettes f85–86`) on (a) unordered symbol/word-initial Jaccard and (b) forward & reversed circular LCS, against `N = 2,000` shuffled-circle nulls (Holm-corrected across all target wheels).

---

## 3. Blind Controls & Gates (Piloted Before Voynich)

| Control | Setup | Gate |
|---|---|---|
| **`PC-ALPHA-ORDER`** | Pair true sister alphabets in historical order (Greek ↔ Cyrillic, Latin ↔ Greek, Latin ↔ Cyrillic) via the exact Arm-1 `D_reg` circular alignment vs `1,000` order permutations | At least `2 / 3` true historical sister pairs pass `p < 0.01` |
| **`PC-FREQ-ORDER`** | Italian (`dante`) letter frequencies aligned to Latin (`bede`) traditional `a..z` order via Arm-2 circular Spearman vs `2,000` permutations | `p < 0.005` |
| **`PC-SUBSEQ`** | `30` seeds: noisy 34-symbol sequence combining `50%` order-preserving Ring-3 subsequence + `50%` random distractor symbols (matching `f66r` length) | Power `>= 0.90` at `p < 0.01` on `ADJ_circ` or `LCS_circ` |
| **`NC-SHUF-RING`** | `50` random permutations of Ring-3 order tested across Arm 1 & Arm 3 | FPR at `alpha = 0.05` `<= 0.10` |
