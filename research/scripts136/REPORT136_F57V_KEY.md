> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Report 136: `f57v` as a Key — Alphabet-Order Alignment, Cross-Ring Volvelle Structure, Margin Subsequences, and Matching Wheels (`#182`)

- **Issue**: `source issue #182`
- **Preregistration**: [`PREREG136_F57V_KEY.md`](PREREG136_F57V_KEY.md)
- **Scripts**: [`common136.py`](common136.py), [`1361_controls_pilot.py`](1361_controls_pilot.py), [`1362_run_voynich.py`](1362_run_voynich.py)
- **Results**: [`results136/controls_pilot136.json`](../results136/controls_pilot136.json), [`results136/f57v_key136.json`](../results136/f57v_key136.json)
- **Scope**: Purely structural, geometric, and distributional sequence tests. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: `NOT_A_KNOWN_ALPHABET_OR_CROSS_FOLIO_SEQUENCE_KEY (NULL ON ORDER)`

All **`5 / 5`** blind positive and negative controls passed BEFORE any Voynich score was computed (`PC-ALPHA-ORDER`: real sister alphabets `greek_upper|cyrillic` and `latin_upper|greek_upper` both recovered at `p = 0.0020`; `NC-ALPHA-SHUF`: `FPR = 0.070`; `PC-FREQ-ORDER`: Italian `dante` vs Latin `bede` `a..z` order `r = 0.922, p = 0.0005`; `PC-SUBSEQ`: `100%` power on 50%-noise 34-symbol sequences; `NC-SHUF-RING`: `FPR = 0.02 / 0.00`).

Across all **four preregistered Voynich arms**, `f57v` Ring 3's circular order (`SEQ18 = [o, l, d, r, v, x, k, m, f, @169, v, t, r, @170, @171, y, c, @172]`, repeated `4×` around the ring with `f → p` in halves 3–4) is **statistically null on every test (`0 / 5` summary flags significant)**:

1. **Arm 1 — Alphabet-order shape alignment (`30` ordered historical scripts)**: **`0 / 30`** scripts survive Holm correction on either monotonic cognate-similarity DP (`sim_dp`) or contiguous circular windows (`contig_d`). Best raw `p_sim_dp` is `hebrew` at `sim_dp = 1.042` vs `1.005` null (`p = 0.0200, p_holm = 0.5988`) — an order of magnitude below true cognate alphabets (`9.45–10.07`). `latin_lower`, `latin_upper`, `greek_lower`, `greek_upper`, `arabic_abjad`, `cyrillic`, and `gothic` are all at chance (`p_holm = 1.000`).
2. **Arm 2 — Order-only frequency-profile alignment**: **`0 / 4`** languages survive Holm correction (`latin_bede` `max_r = 0.703` vs `0.590` null, `p = 0.0835, p_holm = 0.334`; `italian_dante` `0.592` vs `0.579, p = 0.426`; `greek_std` `0.413, p = 0.990`; `hebrew_std` `0.460, p = 0.848`).
3. **Arm 3 — Cross-ring volvelle order, margin-column order carryover & main-text transitions**:
   - **Cross-ring (`f57v:2, 4, 5`)**: Even `f57v:5`, which shares `13/16` unordered symbol types with Ring 3, shows **zero** order preservation (`exact adj_dir = 0` vs `1.37`, `adj_undir = 1` vs `2.71, p = 0.951`, `lcs_circ = 9` vs `8.91, p = 0.696`; `word_initials p = 0.989`). `f57v:2` is null (`p = 0.147–0.910`). `f57v:4` word-initial `adj_dir = 5` vs `1.40` (`p = 0.0087`) fails Holm across the 6 ring×mode checks (`p_holm = 0.052`) and has zero sustained subsequence (`lcs = 8` vs `7.86, p = 0.705`; exact symbols `adj_dir = 0, p = 1.000`).
   - **Margin columns (`f66r`, `f76r`, `f49v`, `f75v`)**: Although Round 118 established that `f66r`'s 34-symbol margin column shares `11/16` unordered types with `f57v` Ring 3 (`p = 0.0028`, including `@169;` and `@172;`), **none of that overlap preserves Ring 3's circular order** (`adj_dir = 2` vs `0.85, p = 0.200`; `adj_undir = 3` vs `1.71, p = 0.235`; `lcs_circ = 9` vs `8.09, p = 0.232`). `f76r`, `f49v`, and `f75v` are likewise null (`p = 0.30–1.00`).
   - **Main-text transitions**: Consecutive `line_initials` (`fwd = 43` vs `87.1, z = -0.79, p = 0.711`) and consecutive `word_initials` (`fwd = 790` vs `734.0, z = +0.12, p = 0.367`) do not follow Ring 3's adjacencies.
4. **Arm 4 — Matching wheels across all `24` other circular diagram folios (`f67r1`–`fRos`)**: **`0 / 24`** circular folios carry Ring 3's sequence order (best `p_holm_adj = 0.096` on `f69v` with `lcs p_holm = 1.000`; all other 23 folios `p_holm = 1.000`). Word Jaccard with `f57v` peaks at `0.110` (`f70v2`), consisting purely of generic high-frequency Voynich words (`aiin, ar, daiin, dal, dar`).

---

## 1. Blind Controls Pilot (`scripts136/1361_controls_pilot.py`)

| Control | Setup | Observed vs Null | Metric / `p` | Gate | Status |
|---|---|---|---|---|---|
| **`PC-ALPHA-ORDER`** (`greek_upper \| cyrillic`) | 18 ordered Greek letters vs 33 ordered Cyrillic letters (`D_reg` cognate-similarity DP) | `sim_dp = 9.455` vs `6.835` (`contig = 0.314` vs `0.361`) | `p_sim_dp = 0.0020` (`p_contig = 0.022`) | `>= 2/3` pairs `p < 0.01` | **PASS** |
| **`PC-ALPHA-ORDER`** (`latin_upper \| greek_upper`) | 18 ordered Latin letters vs 24 ordered Greek letters | `sim_dp = 10.067` vs `7.325` (`contig = 0.311` vs `0.360`) | `p_sim_dp = 0.0020` (`p_contig = 0.018`) | `>= 2/3` pairs `p < 0.01` | **PASS** |
| **`PC-ALPHA-ORDER`** (`latin_upper \| cyrillic`) | 2-step separated sister pair | `sim_dp = 7.882` vs `6.817` | `p_sim_dp = 0.0499` | (3rd pair) | `2/3` pass |
| **`NC-ALPHA-SHUF`** | `100` random row permutations vs `2,000`-draw null on `latin_upper \| greek_upper` | `7 / 100` at `p < 0.05` | `FPR = 0.070` | `FPR <= 0.10` | **PASS** |
| **`PC-FREQ-ORDER`** | Rotated 18-letter Italian (`dante`) slice vs Latin (`bede`) `a..z` `sqrt(freq)` | `max_r = 0.9218` vs `0.5937` | `p = 0.0005` | `p < 0.005` | **PASS** |
| **`PC-SUBSEQ`** | `30` noisy 34-symbol sequences (50% ordered Ring-3 subsequence + 50% distractors) | `30 / 30` detected at `p < 0.01` | `power = 1.000` | `power >= 0.90` | **PASS** |
| **`NC-SHUF-RING`** | `50` shuffled 34-symbol margin-like sequences | `adj_undir 1/50`, `lcs 0/50` at `p < 0.05` | `FPR = 0.020 / 0.000` | `FPR <= 0.10` | **PASS** |

---

## 2. Real Voynich Results (`scripts136/1362_run_voynich.py`)

### Arm 1: `f57v` Ring 3 Shape-Order Alignment Against `30` Historical Alphabets

| Script | Letters | `sim_dp` (obs / null) | `p_sim_dp` | `p_holm (sim_dp)` | `contig_d` (obs / null) | `p_contig` | `p_holm (contig)` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `hebrew` | 27 | `1.042 / 1.005` | `0.0200` | `0.5988` | `0.510 / 0.506` | `0.6507` | `1.0000` |
| `tibetan` | 33 | `0.877 / 0.817` | `0.0759` | `1.0000` | `0.447 / 0.449` | `0.3932` | `1.0000` |
| `lao` | 33 | `0.476 / 0.460` | `0.0858` | `1.0000` | `0.512 / 0.510` | `0.5449` | `1.0000` |
| `arabic_abjad` | 28 | `0.844 / 0.815` | `0.1437` | `1.0000` | `0.505 / 0.504` | `0.5170` | `1.0000` |
| `latin_upper` | 26 | `0.748 / 0.721` | `0.1776` | `1.0000` | `0.479 / 0.487` | `0.2176` | `1.0000` |
| `greek_lower` | 24 | `0.714 / 0.689` | `0.2794` | `1.0000` | `0.472 / 0.471` | `0.5110` | `1.0000` |
| `syriac` | 28 | `1.007 / 0.983` | `0.3014` | `1.0000` | `0.506 / 0.505` | `0.4830` | `1.0000` |
| `greek_upper` | 24 | `0.531 / 0.547` | `0.6447` | `1.0000` | `0.493 / 0.482` | `0.8763` | `1.0000` |
| `latin_lower` | 26 | `1.209 / 1.235` | `0.6647` | `1.0000` | `0.457 / 0.467` | `0.1577` | `1.0000` |
| `gothic` | 27 | `1.334 / 1.388` | `0.7585` | `1.0000` | `0.480 / 0.479` | `0.4870` | `1.0000` |
| `cyrillic` | 33 | `0.316 / 0.344` | `0.8423` | `1.0000` | `0.480 / 0.487` | `0.1517` | `1.0000` |

### Arm 2: Order-Only Frequency Alignment (`sqrt(freq)` Pearson across `36` circular shifts × linear alphabet windows)

| Reference Language | `obs_max_r` | `null_mean` | `p` | `p_holm` |
|---|---:|---:|---:|---:|
| `latin_bede` | `0.7031` | `0.5899` | `0.0835` | `0.3338` |
| `italian_dante` | `0.5916` | `0.5792` | `0.4263` | `1.0000` |
| `hebrew_std` | `0.4601` | `0.5557` | `0.8481` | `1.0000` |
| `greek_std` | `0.4127` | `0.5757` | `0.9895` | `1.0000` |

### Arm 3: Cross-Ring Volvelle Order, Margin Columns & Main-Text Transitions

| Target Sequence | `n` (shared) | `adj_dir` (obs / null, `p`) | `adj_undir` (obs / null, `p`) | `lcs_circ` (obs / null, `p`) |
|---|---:|---:|---:|---:|
| `f57v:2` (exact symbols) | 54 (16) | `1 / 0.35 (p = 0.300)` | `2 / 0.71 (p = 0.147)` | `8 / 7.07 (p = 0.218)` |
| `f57v:2` (word initials) | 54 (38) | `1 / 1.70 (p = 0.847)` | `2 / 3.37 (p = 0.910)` | `9 / 8.32 (p = 0.355)` |
| `f57v:4` (exact symbols) | 31 (9) | `0 / 0.24 (p = 1.000)` | `1 / 0.46 (p = 0.389)` | `7 / 5.52 (p = 0.046)` |
| `f57v:4` (word initials) | 31 (26) | `5 / 1.40 (p = 0.0087)` | `6 / 2.85 (p = 0.030)` | `8 / 7.86 (p = 0.705)` |
| `f57v:5` (exact symbols) | 35 (24) | `0 / 1.37 (p = 1.000)` | `1 / 2.71 (p = 0.951)` | `9 / 8.91 (p = 0.696)` |
| `f57v:5` (word initials) | 35 (28) | `0 / 2.00 (p = 1.000)` | `1 / 3.94 (p = 0.989)` | `9 / 9.33 (p = 0.895)` |
| **`f66r` margin (34 labels)** | 34 (27) | `2 / 0.85 (p = 0.200)` | `3 / 1.71 (p = 0.235)` | `9 / 8.09 (p = 0.232)` |
| `f76r` margin | 9 (5) | `1 / 0.34 (p = 0.296)` | `1 / 0.67 (p = 0.559)` | `4 / 4.18 (p = 1.000)` |
| `f49v` margin | 26 (13) | `0 / 0.04 (p = 1.000)` | `0 / 0.08 (p = 1.000)` | `6 / 5.29 (p = 0.300)` |
| `f75v` margin | 6 (4) | `0 / 0.34 (p = 1.000)` | `1 / 0.68 (p = 0.613)` | `3 / 3.00 (p = 1.000)` |
| Main-text `line_initials` | — | `43 / 87.1 (z = -0.79, p = 0.711)` | `87 / 174.7 (p = 0.703)` | — |
| Main-text `word_initials` | — | `790 / 734.0 (z = +0.12, p = 0.367)` | `1428 / 1463.3 (p = 0.419)` | — |

- **`f → p` half-ring check**: Single-glyph token rates in half 1 vs half 2 are `0.370` vs `0.370` on `f57v:2`, `0.400` vs `0.250` on `f57v:4`, and `0.941` (`16/17`) vs `0.667` (`12/18`) on `f57v:5` (no clean structural break matching Ring 3's `f → p` switch).

### Arm 4: Matching Wheels Across All `24` Other Circular Diagram Folios

- Tested all `24` other circular-text folios (`f67r1`, `f68r2–3`, `f68v1–3`, `f69v`, `f70r1–2`, `f70v1–2`, `f71r–v`, `f72r1–3`, `f72v1–3`, `f73r–v`, `f85r2`, `f86v4`, `fRos`).
- **`0 / 24`** survive Holm correction on circular adjacency or LCS (`f69v`: `adj_u = 17` vs `9.60, p_holm = 0.096`, `lcs = 5` vs `5.00, p_holm = 1.000`; all remaining 23 folios `p_holm = 1.000`).
- Top word-vocabulary Jaccard vs `f57v` rings is `0.110` (`f70v2`), `0.099` (`f72r2`), `0.091` (`f67r1`) — purely generic high-frequency Voynich words (`aiin, ar, daiin, dal, dar`).

---

## 3. Structural Interpretation

Together with Round 118, the geometry of `f57v` is now cleanly bounded:
1. **`f57v` Ring 3 and `f66r`'s margin column share an unusual *unordered* symbol subset** (`11/16` types, `p = 0.0028`, uniquely sharing `@169;` and `@172;`), and Ring 3 is strongly ordered *within itself* (4× repetition of an 18-symbol cycle).
2. **That circular order does NOT align with any of 30 tested historical alphabets** (by shape or by language letter frequency), **does NOT propagate** into `f57v`'s own companion rings (`f57v:2, 4, 5`), **does NOT propagate** into `f66r`'s margin sequence (or `f76r/f49v/f75v`), **does NOT govern** main-text line/word-initial transitions, and **has no matching wheel** among the manuscript's 24 other circular diagram folios.
