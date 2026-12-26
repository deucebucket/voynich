> **Redacted copy.** In this public copy, quotations of the project owner are replaced by "[project hypothesis, see Research Questions in the ledger]", his name and local paths or private links are removed. Everything else is identical to the source; see `kit_tools/alignment.tsv`.

# Round 131 Report: Label `o`-Register — Layout Spelling Rule vs Lexical Word Class (`#332`)

- **Issue**: `source issue #332` (Review 2, Proposal 9)
- **Preregistration**: `scripts131/PREREG131_LABEL_O_REGISTER.md`
- **Controls Pilot**: `scripts131/1311_controls_pilot.py` → `results131/controls_pilot131.json` (**`ALL CONTROLS PASS: True`**)
- **Voynich Run**: `scripts131/1312_run_voynich.py` → `results131/label_o_register131.json`
- **Scope**: Purely distributional and statistical measurement. **No decipherment claims and no assigned meanings.**

---

## Executive Verdict: **`DISTINCT_WORD_CLASS (NULL)` — Layout Spelling Rule FALSIFIED**

Across all `40` Voynich pages containing BOTH label loci and paragraph loci (`807` label tokens, `47.7%` `o`-initial vs `18.5%` `o`-initial and `19.4%` `qo`-initial across `7,241` paragraph tokens):

1. **Blind controls pass 100%**:
   - **`PC-QO2O`** (`50%` planted `qo → o` respelling, `30` seeds): lifts within-page `P_qo` to **`0.400`** (`min = 0.346`, **`100%` power** at `p_holm < 0.05` against both nulls).
   - **`PC-CH2O`** (`50%` planted `ch → o` respelling, `30` seeds): lifts `P_qo_or_ch` to **`0.437`** (**`100%` power** at `p_holm < 0.05` against both nulls).
   - **`NC-SHUF-PAGES`** (`200` seeds): `any_holm FPR = 0.025` (`cross_page`) and `0.000` (`freq_len`).
   - **`NC-PARA-SPLIT`** (`200` seeds, within-page paragraph split): natural paragraph `o-X` → same-page paragraph `qo-X` co-occurrence is **`0.183 ± 0.018`** (`P_qo_or_ch = 0.191 ± 0.019`, verbatim sharing `0.182`, non-verbatim `P_qo_excl_verbatim = 0.114`).
2. **Real Voynich fails to exceed matched nulls — and sits at LESS THAN HALF the paragraph-to-paragraph baseline**:
   - **Primary (`350` unique `o-X` label types across 40 pages)**:
     - **`P_qo = 0.0800`** (`28 / 350`): vs `NULL_CROSS_PAGE` **`0.0657 ± 0.0070`** (`+0.0143, z = +2.03, p_holm = 0.114`), vs `NULL_FREQ_LEN` **`0.0812 ± 0.0110`** (**`-0.0012, z = -0.11, p_holm = 0.977`**).
     - **`P_qo_or_ch = 0.0829`** (`29 / 350`, only 1 additional `ch-` match): vs `NULL_CROSS_PAGE` **`0.0691 ± 0.0071`** (`+0.0138, p_holm = 0.114`), vs `NULL_FREQ_LEN` **`0.0813 ± 0.0110`** (**`+0.0016, z = +0.15, p_holm = 0.977`**).
     - **`P_rev_qo = 0.0422`** vs `NULL_CROSS_PAGE` **`0.0347 ± 0.0037`** (`p_holm = 0.114`).
   - **Comparison to `NC-PARA-SPLIT` (same-page paragraph baseline)**: Real label-to-paragraph `P_qo` (`0.080`) is **less than half** of natural paragraph-to-paragraph `P_qo` (`0.183`), and non-verbatim `P_qo_excl_verbatim` (`0.050`, `16 / 320` types) is likewise less than half of paragraph-to-paragraph (`0.114`), with at most a tiny `+0.016–+0.019` (`~5–6` word types across all 40 pages) exploratory bump above cross-page/freq-len nulls (`0.031–0.034`).
   - **Within major sections (null in every section)**:
     - Pharmaceutical (`15` pages, `121` `o`-types): `P_qo = 0.058` vs null `0.040` (`p = 0.111`).
     - Biological (`11` pages, `73` `o`-types): `P_qo = 0.274` vs null `0.236` (`p = 0.117`) — elevated base rate purely due to high `qo-` density in biological paragraphs (`qokain`, `qotedy`, `qotol`), not same-page respelling.
     - Herbal (`5` pages, `2` `o`-types): `0.000` vs `0.000`.

**Conclusion**: The label `o`-register (C9) is **NOT** a layout spelling rule that takes the page's paragraph `qo-`/`ch-` words and drops `q`/`ch` in label position. Label `o`-words behave as a **distinct lexical/register class** (untying C9 from line-start alternation C3).

---

## 1. Blind Controls Pilot (`1311_controls_pilot.py`)

| Control | Setup | Result | Gate |
|---|---|---|---|
| **`PC-QO2O`** | `30` seeds; `50%` planted `qo-X → o-X` from each page's own paragraphs | `mean P_qo = 0.400` (`min 0.346`), `power = 1.000` (both nulls, Holm) | **PASS** |
| **`PC-CH2O`** | `30` seeds; `50%` planted `ch-X → o-X` from each page's own paragraphs | `mean P_qo_or_ch = 0.437` (`min 0.374`), `power = 1.000` (both nulls, Holm) | **PASS** |
| **`NC-SHUF-PAGES`** | `200` seeds; labels permuted across pages within `(section, currier)` | `any_holm FPR`: `0.025` (`cross_page`), `0.000` (`freq_len`) | **PASS** |
| **`NC-PARA-SPLIT`** | `200` seeds; within-page paragraph lines split into pseudo-labels vs paragraphs | `P_qo = 0.183 ± 0.018`, `P_qo_or_ch = 0.191 ± 0.019`, `P_exact = 0.182`, `P_qo_excl_verbatim = 0.114` | **Baseline** |

---

## 2. Real Voynich Results (`1312_run_voynich.py`)

### Primary (`40` pages, `350` unique `o-X` label types, `N_null = 2,000`)

| Metric | Observed | `NULL_CROSS_PAGE` (`diff`, `z`, `p_holm`) | `NULL_FREQ_LEN` (`diff`, `z`, `p_holm`) | `NC-PARA-SPLIT` baseline |
|---|---:|---|---|---:|
| **`P_qo`** | **`0.0800`** | `0.0657 ± 0.0070` (`+0.0143`, `+2.03`, `0.114`) | `0.0812 ± 0.0110` (`-0.0012`, `-0.11`, `0.977`) | `0.1831 ± 0.0180` |
| **`P_qo_or_ch`** | **`0.0829`** | `0.0691 ± 0.0071` (`+0.0138`, `+1.95`, `0.114`) | `0.0813 ± 0.0110` (`+0.0016`, `+0.15`, `0.977`) | `0.1907 ± 0.0185` |
| **`P_rev_qo`** | **`0.0422`** | `0.0347 ± 0.0037` (`+0.0075`, `+2.03`, `0.114`) | — | — |
| `P_exact_share` (verbatim `o-X`) | `0.0857` | — | — | `0.1822` |
| `P_qo_excl_verbatim` (`n = 320`) | `0.0500` | `0.0337 ± 0.0084` (`+0.0163`, `+1.93`, `p=0.027`) | `0.0312 ± 0.0083` (`+0.0188`, `+2.26`, `p=0.014`) | `0.1139` |
| `P_qoch_excl_verbatim` (`n = 320`) | `0.0531` | `0.0373 ± 0.0083` (`+0.0158`, `+1.90`, `p=0.021`) | `0.0313 ± 0.0083` (`+0.0218`, `+2.62`, `p=0.008`) | `0.1188` |

### Secondary (`all 367 o-X tokens`) & Section Breakdown

- **Token-level (`n = 367`)**: `P_qo = 0.0845` vs `NULL_CROSS_PAGE 0.0667` (`+0.0178, p_holm = 0.043`) — entirely driven by repeated biological labels, and **NULL against `NULL_FREQ_LEN`** (`0.0802 ± 0.0106`, `diff = +0.0043, z = +0.40, p_holm = 0.587`), while still `< 0.5×` the paragraph-to-paragraph rate (`0.183`).
- **Pharmaceutical (`15` pages, `121` `o`-types)**: `P_qo = 0.058` vs `0.040` (`p = 0.111`); `P_qo_or_ch = 0.066` vs `0.042` (`p = 0.040`).
- **Biological (`11` pages, `73` `o`-types)**: `P_qo = 0.274` vs `0.236` (`p = 0.117`); `P_qo_or_ch = 0.274` vs `0.236` (`p = 0.117`).
- **Herbal (`5` pages, `2` `o`-types)**: `P_qo = 0.000` vs `0.000`.

### Interpretation
Even if a handful (`~5–6` of `320` non-verbatim types, `~1.8%`) of label `o-X` words share a stem with a same-page `qo-X` paragraph word (such as `f77v okain / qokain`, `f77r otol / qotol`, `f101v okol / qokol`), **`~92%` of label `o-X` types have NO `qo-X` or `ch-X` partner on the page**, the overall pair rate matches the frequency-and-length-matched null to three decimal places (`0.0800` vs `0.0812`), and labels share **less than half** as many `o-X ↔ qo-X` partners with a page's paragraphs as two halves of the page's own paragraphs share with each other (`0.080` vs `0.183`). Thus C9 is a **distinct lexical/register class**, not a within-page layout spelling rule.
